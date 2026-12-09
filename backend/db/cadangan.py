"""Cadangan dan pemulihan basis data. Bab 15.18.

    python backend/db/cadangan.py buat
    python backend/db/cadangan.py daftar
    python backend/db/cadangan.py pulihkan cadangan/hk-2026-09-12-1530.sql.gz.enc
    python backend/db/cadangan.py uji-pulih
    python backend/db/cadangan.py pulihkan-unggahan [nama-berkas]

`buat` juga menyalin tiap berkas unggahan yang belum punya cadangan, dikunci
satu per satu, ke `unggahan/` di folder cadangan. `uji-pulih` juga memeriksa
bahwa tiap unggahan punya cadangan dan membuka beberapa di antaranya.
`pulihkan-unggahan` hanya mengembalikan berkas yang HILANG; berkas yang masih
ada tidak pernah ditimpa. Folder cadangan dibaca dari CADANGAN_FOLDER, folder
unggahan dari UNGGAHAN_DIR; jalur relatif dihitung dari akar repositori.

`uji-pulih` yang paling penting. Cadangan yang belum pernah dipulihkan belum
terbukti apa apa, dan pemulihan pertama tidak boleh dicoba pada hari datanya
benar benar hilang. Perintah itu memulihkan cadangan ke basis data sementara,
menghitung isinya, lalu membuang basis data sementara itu.

pg_dump dan psql dipakai langsung kalau kliennya ada di mesin ini dan versi
mayornya sama dengan server. Kalau tidak ada, atau versinya berbeda, keduanya
dijalankan di dalam kontainer basis datanya sendiri (CADANGAN_WADAH, bawaannya
hk_db), sehingga mesin pengembangan tidak perlu memasang klien PostgreSQL sama
sekali dan versi klien dijamin sama dengan servernya. pg_dump yang lebih baru
menulis perintah yang tidak dikenal server lama, dan pemulihannya gagal.

**Enkripsi.** Kalau CADANGAN_KUNCI ada di environment, cadangannya dikunci
dengan AES-256-GCM dan namanya berakhiran `.enc`; lihat `enkripsi.py`. Kalau
tidak ada, cadangannya dibuat apa adanya dan perintahnya mengatakan begitu,
bukan gagal: cadangan yang tidak jadi dibuat karena kuncinya belum disiapkan
lebih buruk daripada cadangan yang belum terenkripsi di mesin sendiri.

Yang berubah begitu cadangannya keluar dari mesin ini: `kirim.sh` dan unit
systemd di `infrastructure/` menolak mengirim berkas yang tidak berakhiran
`.enc`, sebab di sanalah enkripsi itu benar benar berarti.

Membuka kembali cadangan lama tidak perlu perintah khusus. `pulihkan` dan
`uji-pulih` mengenali sendiri mana yang terenkripsi dari penanda di awal
berkas, jadi berkas lama yang dibuat sebelum ada enkripsi tetap bisa
dipulihkan.
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import gzip
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.parse

AKAR = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(AKAR / "tools"))

from muat_env import muat

muat()

import os

sys.path.insert(0, str(AKAR))

from backend.db import enkripsi
from backend.db import unggahan_cadangan


def _folder(nama_env: str, bawaan: str) -> pathlib.Path:
    jalur = pathlib.Path(os.environ.get(nama_env) or bawaan)
    return jalur if jalur.is_absolute() else AKAR / jalur


CADANGAN = _folder("CADANGAN_FOLDER", "cadangan")
UNGGAHAN = _folder("UNGGAHAN_DIR", "unggahan")
CADANGAN_UNGGAHAN = CADANGAN / "unggahan"
WADAH = os.environ.get("CADANGAN_WADAH") or "hk_db"

SIMPAN_TERAKHIR = 14


def bagian_dsn() -> dict[str, str]:
    alamat = os.environ.get("DSN")
    if not alamat:
        sys.exit("DSN belum diisi")
    pecah = urllib.parse.urlparse(alamat)
    return {
        "pengguna": pecah.username or "",
        "basis": (pecah.path or "/").lstrip("/"),
    }


def _jalankan(penuh: list[str], masukan: bytes | None = None) -> bytes:
    hasil = subprocess.run(penuh, input=masukan, capture_output=True)
    if hasil.returncode != 0:
        pesan = hasil.stderr.decode("utf-8", "replace").strip()
        sys.exit(f"gagal: {' '.join(penuh[:2])}\n{pesan[:800]}")
    return hasil.stdout


def versi_mayor(teks: str) -> int | None:
    cocok = re.search(r"\d+", teks)
    return int(cocok.group()) if cocok else None


def _versi_server() -> int | None:
    bagian_dsn()
    nomor = _jalankan(["psql", "-X", "-t", "-A", "-c", "SHOW server_version_num", os.environ["DSN"]])
    angka = versi_mayor(nomor.decode("utf-8", "replace"))
    return angka // 10000 if angka else None


@functools.lru_cache(maxsize=1)
def punya_klien() -> bool:
    if shutil.which("pg_dump") is None or shutil.which("psql") is None:
        return False
    klien = versi_mayor(_jalankan(["pg_dump", "--version"]).decode("utf-8", "replace"))
    server = _versi_server()
    if klien == server:
        return True
    print(
        f"pg_dump {klien} tidak sama dengan server PostgreSQL {server}, "
        f"jadi dipakai pg_dump di dalam wadah {WADAH}",
        file=sys.stderr,
    )
    return False


def _basis_sasaran(perintah: list[str]) -> str:
    for i, bagian in enumerate(perintah):
        if bagian == "-d" and i + 1 < len(perintah):
            return perintah[i + 1]
    return bagian_dsn()["basis"]


def _dsn_untuk(basis: str) -> str:
    pecah = urllib.parse.urlparse(os.environ["DSN"])
    return urllib.parse.urlunparse(pecah._replace(path="/" + basis))


def di_wadah(perintah: list[str], masukan: bytes | None = None) -> bytes:
    if punya_klien():
        bersih, lewati = [perintah[0]], False
        for bagian in perintah[1:]:
            if lewati:
                lewati = False
                continue
            if bagian in ("-U", "-d"):
                lewati = True
                continue
            bersih.append(bagian)
        penuh = [*bersih, _dsn_untuk(_basis_sasaran(perintah))]
    else:
        penuh = ["docker", "exec", "-i", WADAH, *perintah]

    return _jalankan(penuh, masukan)


def buat() -> pathlib.Path:
    d = bagian_dsn()
    CADANGAN.mkdir(exist_ok=True)
    cap = dt.datetime.now().strftime("%Y-%m-%d-%H%M")

    isi = di_wadah(["pg_dump", "-U", d["pengguna"], "-d", d["basis"], "--clean", "--if-exists"])
    padat = gzip.compress(isi, 6)

    kunci = enkripsi.kunci_dari_env(wajib=False)
    if kunci is None:
        tujuan = CADANGAN / f"hk-{cap}.sql.gz"
        tujuan.write_bytes(padat)
        print(f"cadangan dibuat TANPA enkripsi: {tujuan.name}, "
              f"{tujuan.stat().st_size // 1024} KB")
        print(f"  Isi {enkripsi.NAMA_ENV} di .env sebelum cadangan ini dikirim keluar "
              f"dari mesin ini.")
        print("  Buat kuncinya dengan: python backend/db/enkripsi.py kunci")
    else:
        tujuan = CADANGAN / f"hk-{cap}.sql.gz.enc"
        tujuan.write_bytes(enkripsi.kunci(padat, kunci))
        print(f"cadangan dibuat, terenkripsi: {tujuan.name}, "
              f"{tujuan.stat().st_size // 1024} KB")

    pangkas()
    return tujuan


def cadangkan_unggahan() -> int:
    if not UNGGAHAN.is_dir():
        print(f"unggahan: folder {UNGGAHAN} belum ada, dilewati")
        return 0
    kunci = enkripsi.kunci_dari_env(wajib=False)
    try:
        laporan = unggahan_cadangan.salin(UNGGAHAN, CADANGAN_UNGGAHAN, kunci)
    except unggahan_cadangan.Salah as galat:
        print(f"GAGAL unggahan: {galat}")
        return 1
    print(f"unggahan: {len(laporan.baru)} baru dicadangkan"
          f"{'' if kunci else ' TANPA enkripsi'}, "
          f"{len(laporan.dipindah)} dipindah ke {unggahan_cadangan.TERHAPUS}/, "
          f"{len(laporan.dibuang)} hari lewat retensi dibuang")
    for nama in laporan.rusak:
        print(f"  GAGAL: cadangan {nama} tidak sama dengan aslinya, dibuang")
    return 1 if laporan.rusak else 0


def uji_unggahan() -> int:
    if not UNGGAHAN.is_dir():
        print("unggahan: folder belum ada, tidak ada yang diuji")
        return 0
    kunci = enkripsi.kunci_dari_env(wajib=False)
    masalah = unggahan_cadangan.periksa(UNGGAHAN, CADANGAN_UNGGAHAN, kunci)
    for baris in masalah:
        print(f"  {baris}")
    if masalah:
        print(f"GAGAL: {len(masalah)} masalah di cadangan unggahan")
        return 1
    print("BERHASIL: tiap unggahan punya cadangan, dan contohnya terbuka utuh")
    return 0


def pulihkan_unggahan(nama: str | None) -> int:
    kunci = enkripsi.kunci_dari_env(wajib=False)
    try:
        kembali = unggahan_cadangan.pulihkan(CADANGAN_UNGGAHAN, UNGGAHAN, kunci, nama)
    except (unggahan_cadangan.Salah, enkripsi.TidakBisaDibuka) as galat:
        print(f"GAGAL: {galat}")
        return 1
    for berkas in kembali:
        print(f"  dikembalikan: {berkas}")
    print(f"{len(kembali)} berkas dikembalikan ke {UNGGAHAN}; yang masih ada tidak disentuh")
    return 0


def semua_cadangan() -> list[pathlib.Path]:
    if not CADANGAN.exists():
        return []
    return sorted(
        [*CADANGAN.glob("hk-*.sql.gz"), *CADANGAN.glob("hk-*.sql.gz.enc")],
        key=lambda p: p.name.replace(".enc", ""),
    )


def pangkas() -> None:
    semua = semua_cadangan()
    buang = semua[:-SIMPAN_TERAKHIR] if len(semua) > SIMPAN_TERAKHIR else []
    for berkas in buang:
        berkas.unlink()
        print(f"  dibuang, di luar retensi {SIMPAN_TERAKHIR}: {berkas.name}")


def daftar() -> None:
    semua = semua_cadangan()
    if not semua:
        print("belum ada cadangan")
        return

    polos = 0
    for berkas in semua:
        ukuran = berkas.stat().st_size // 1024
        aman = enkripsi.terenkripsi(berkas.read_bytes()[:8])
        polos += 0 if aman else 1
        print(f"  {berkas.name}  {ukuran} KB  {'terkunci' if aman else 'TANPA ENKRIPSI'}")

    print(f"\n{len(semua)} cadangan, retensi {SIMPAN_TERAKHIR} terakhir")
    tersimpan = [p for p in CADANGAN_UNGGAHAN.glob("*") if p.is_file()]
    if tersimpan:
        ukuran = sum(p.stat().st_size for p in tersimpan) // (1024 * 1024)
        print(f"{len(tersimpan)} berkas unggahan tercadangkan, {ukuran} MB")
    if polos:
        print(f"{polos} di antaranya belum terenkripsi dan tidak boleh dikirim "
              f"keluar dari mesin ini.")


def _isi_polos(berkas: pathlib.Path) -> bytes:
    mentah = berkas.read_bytes()
    if not enkripsi.terenkripsi(mentah):
        return gzip.decompress(mentah)

    try:
        kunci = enkripsi.kunci_dari_env(wajib=True)
    except enkripsi.KunciTidakAda as galat:
        sys.exit(str(galat))
    try:
        return gzip.decompress(enkripsi.buka(mentah, kunci))
    except enkripsi.TidakBisaDibuka as galat:
        sys.exit(str(galat))


def _pulihkan_ke(berkas: pathlib.Path, basis: str) -> None:
    d = bagian_dsn()
    isi = _isi_polos(berkas)
    di_wadah(["psql", "-U", d["pengguna"], "-d", basis, "-v", "ON_ERROR_STOP=1", "-q"], isi)


def pulihkan(berkas: pathlib.Path) -> None:
    if not berkas.exists():
        sys.exit(f"tidak ada: {berkas}")
    d = bagian_dsn()
    jawab = input(
        f"Memulihkan {berkas.name} ke basis data {d['basis']}.\n"
        "Isi yang sekarang akan tertimpa. Ketik PULIHKAN untuk lanjut: "
    )
    if jawab.strip() != "PULIHKAN":
        sys.exit("dibatalkan")
    _pulihkan_ke(berkas, d["basis"])
    print("selesai dipulihkan")


def hitung(basis: str) -> dict[str, int]:
    d = bagian_dsn()
    keluar = di_wadah([
        "psql", "-U", d["pengguna"], "-d", basis, "-t", "-A", "-F", ",", "-c",
        "SELECT (SELECT count(*) FROM blog_posts), (SELECT count(*) FROM projects), "
        "(SELECT count(*) FROM users), (SELECT count(*) FROM skema_migrasi)",
    ])
    a, b, c, e = keluar.decode().strip().split(",")
    return {"tulisan": int(a), "proyek": int(b), "pengguna": int(c), "migrasi": int(e)}


def uji_pulih() -> int:
    d = bagian_dsn()
    semua = semua_cadangan()
    if not semua:
        sys.exit("belum ada cadangan. Jalankan: python backend/db/cadangan.py buat")

    terbaru = semua[-1]
    sementara = "hk_uji_pulih"

    asli = hitung(d["basis"])
    print(f"asli      : {asli}")

    di_wadah(["psql", "-U", d["pengguna"], "-d", "postgres", "-q", "-c",
              f'DROP DATABASE IF EXISTS {sementara}'])
    di_wadah(["psql", "-U", d["pengguna"], "-d", "postgres", "-q", "-c",
              f'CREATE DATABASE {sementara}'])
    try:
        _pulihkan_ke(terbaru, sementara)
        dipulihkan = hitung(sementara)
        print(f"dipulihkan: {dipulihkan}")
    finally:
        di_wadah(["psql", "-U", d["pengguna"], "-d", "postgres", "-q", "-c",
                  f'DROP DATABASE IF EXISTS {sementara}'])

    if dipulihkan != asli:
        print(f"\nGAGAL: isi cadangan {terbaru.name} tidak sama dengan yang asli")
        return 1

    print(f"\nBERHASIL: {terbaru.name} pulih utuh, seluruh jumlah baris cocok")
    return 0


def main() -> int:
    alasan = argparse.ArgumentParser(description=__doc__)
    alasan.add_argument(
        "perintah", choices=["buat", "daftar", "pulihkan", "uji-pulih", "pulihkan-unggahan"]
    )
    alasan.add_argument("berkas", nargs="?")
    pilihan = alasan.parse_args()

    if pilihan.perintah == "buat":
        buat()
        return cadangkan_unggahan()
    elif pilihan.perintah == "daftar":
        daftar()
    elif pilihan.perintah == "pulihkan":
        if not pilihan.berkas:
            sys.exit("sebutkan berkas cadangannya")
        pulihkan(pathlib.Path(pilihan.berkas))
    elif pilihan.perintah == "pulihkan-unggahan":
        return pulihkan_unggahan(pilihan.berkas)
    else:
        return max(uji_pulih(), uji_unggahan())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
