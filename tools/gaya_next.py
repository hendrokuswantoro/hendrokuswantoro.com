"""Membangkitkan `next/app/globals.css` dari `assets/css/style.css`.

    python tools/gaya_next.py            # tulis ulang
    python tools/gaya_next.py --periksa  # hanya periksa, untuk CI

Dua salinan sistem desain adalah dua tempat yang harus diubah tiap kali satu
warna bergeser, dan yang kedua selalu tertinggal. Itu sudah terjadi: port
Next.js masih memakai palet abu abu kebiruan yang lama berhari hari setelah
versi HTML pindah ke abu abu netral Uber.

Bedanya dengan berkas induk ada dua, dan keduanya memang harus berbeda:

1. `next/font` memuat Plus Jakarta Sans sendiri dan mengekspornya sebagai
   variabel CSS `--font-jakarta`, sehingga situs hasil ekspor tidak meminta
   apa pun ke Google saat dijalankan. Jadi tiap
   `font-family: "Plus Jakarta Sans",` diganti `font-family: var(--font-jakarta),`.
2. Blok `@font-face` yang ditulis `tools/ambil_font.py` dibuang seluruhnya.
   Berkasnya ada di `/assets/fonts/`, alamat yang tidak eksis di dalam hasil
   ekspor Next, jadi membawanya ikut berarti permintaan yang pasti dijawab
   404 sekaligus dua deklarasi font yang saling bertengkar.

Tidak ada perbedaan lain, dan `tests/test_gaya.py` yang memastikannya.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

AKAR = pathlib.Path(__file__).resolve().parent.parent
SUMBER = AKAR / "assets" / "css" / "style.css"
TUJUAN = AKAR / "next" / "app" / "globals.css"

DARI = 'font-family: "Plus Jakarta Sans",'
JADI = "font-family: var(--font-jakarta),"

BLOK_FONT = re.compile(r"\A(?:@font-face \{[^}]*\}\n)+")

KEPALA = ""


def tanpa_font_face(teks: str) -> str:
    cocok = BLOK_FONT.match(teks)
    if not cocok:
        sys.exit(
            f"{SUMBER.name} tidak diawali blok @font-face. "
            "Jalankan: python tools/ambil_font.py"
        )
    return teks[cocok.end():].lstrip("\n")


def bangkitkan() -> str:
    teks = SUMBER.read_text(encoding="utf-8")
    if DARI not in teks:
        sys.exit(f"tidak menemukan {DARI!r} di {SUMBER.name}; pola fontnya berubah?")
    return KEPALA + tanpa_font_face(teks).replace(DARI, JADI)


def main() -> int:
    alasan = argparse.ArgumentParser(description=__doc__)
    alasan.add_argument("--periksa", action="store_true",
                        help="keluar 1 kalau berkasnya tidak sama dengan yang seharusnya")
    pilihan = alasan.parse_args()

    harus = bangkitkan()
    ada = TUJUAN.read_text(encoding="utf-8") if TUJUAN.exists() else ""

    if pilihan.periksa:
        if ada == harus:
            print(f"cocok: {TUJUAN.relative_to(AKAR)} sama dengan sumbernya")
            return 0
        print(f"BEDA: {TUJUAN.relative_to(AKAR)} tertinggal dari {SUMBER.relative_to(AKAR)}")
        print("Jalankan: python tools/gaya_next.py")
        return 1

    TUJUAN.write_text(harus, encoding="utf-8")
    print(f"ditulis: {TUJUAN.relative_to(AKAR)}, {len(harus)} bita, "
          f"{harus.count(JADI)} tempat memakai --font-jakarta")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
