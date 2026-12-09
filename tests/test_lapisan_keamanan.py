from __future__ import annotations

import asyncio
import contextlib
import re
import sys

import pytest

from konftes import AKAR

sys.path.insert(0, str(AKAR))

NGINX = (AKAR / "infrastructure" / "nginx" / "hendrokuswantoro.conf").read_text(encoding="utf-8")
ALUR = {p.name: p.read_text(encoding="utf-8") for p in (AKAR / ".github" / "workflows").glob("*.yml")}
CI = ALUR["ci.yml"]


def test_pembatas_laju_menjawab_429_bukan_503():
    assert "limit_req_status 429;" in NGINX and "limit_conn_status 429;" in NGINX, (
        "503 membuat pemantau dan pemindai mengira servernya rusak"
    )


def test_host_yang_diteruskan_ke_aplikasi_ditulis_tetap():
    assert "proxy_set_header Host $host;" not in NGINX
    assert NGINX.count("proxy_set_header Host $server_name;") == NGINX.count("proxy_pass http://hk_api;")


def test_dashboard_terisolasi_dari_asal_lain():
    blok = NGINX[NGINX.index("location ^~ /admin {"):]
    blok = blok[:blok.index("\n    }")]
    assert 'add_header Cross-Origin-Embedder-Policy "require-corp" always;' in blok


@pytest.mark.parametrize("nama", sorted(ALUR))
def test_action_dikunci_ke_commit_bukan_ke_tag(nama):
    for pakai in re.findall(r"uses:\s*(\S+)", ALUR[nama]):
        assert re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}", pakai), (
            f"{nama}: {pakai} memakai tag yang bisa dipindah pemiliknya ke kode lain"
        )


def test_dependabot_menjaga_ketiga_ekosistem():
    isi = (AKAR / ".github" / "dependabot.yml").read_text(encoding="utf-8")
    for ekosistem in ("github-actions", "pip", "npm"):
        assert f"package-ecosystem: {ekosistem}" in isi, ekosistem


def test_ci_memindai_rahasia_dan_celah_kode():
    assert "zricethezav/gitleaks:v8.30.1" in CI and "--config /repo/.gitleaks.toml" in CI
    assert "fetch-depth: 0" in CI[CI.index("name: Security Scan"):CI.index("name: No secret anywhere")]
    assert "bandit -r backend tools -q -lll" in CI
    aturan = (AKAR / ".gitleaks.toml").read_text(encoding="utf-8")
    assert "useDefault = true" in aturan
    assert "'''^[A-Z][A-Z0-9_]*=$'''" in aturan, "pengecualian gitleaks melebar melampaui baris kosong"


def test_tiruan_produksi_tidak_membaca_env_asli():
    tumpukan = (AKAR / "infrastructure" / "uji-keamanan" / "compose.yml").read_text(encoding="utf-8")
    assert "/srv/hendrokuswantoro/app/.env:ro" in tumpukan, "tiruan bisa membaca SMTP asli dan mengirim surat sungguhan"
    assert "../..:/srv/hendrokuswantoro/app:ro" in tumpukan
    alat = (AKAR / "tools" / "uji_keamanan.sh").read_text(encoding="utf-8")
    assert "down -v" in alat and "trap bersihkan EXIT" in alat
    assert "--rmi local" in alat, "image api tiruan tertinggal tiap putaran dan disk Docker membengkak"
    assert "--rmi all" not in alat, "--rmi all ikut membuang image postgis yang dipakai hk_db"
    assert "zap-api-scan.py" in alat and "Bearer" in alat, "pemindaian API tidak masuk sebagai admin"


class _Kursor:
    def __init__(self, catat):
        self.catat = catat
        self.rowcount = 1

    async def execute(self, sql, param=None):
        self.catat.append((sql, param))

    async def fetchone(self):
        return {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class _Sesi:
    def __init__(self, catat):
        self.catat = catat

    def cursor(self):
        return _Kursor(self.catat)


def _palsu(catat):
    @contextlib.asynccontextmanager
    async def koneksi():
        yield _Sesi(catat)
    return koneksi


JAHAT = "judul_en = 'x', status = 'terbit' --"


def test_nama_kolom_jahat_tidak_pernah_sampai_ke_sql_tulisan(monkeypatch):
    pytest.importorskip("psycopg")
    from backend.repositori import tulis

    catat = []
    monkeypatch.setattr(tulis, "koneksi", _palsu(catat))
    asyncio.run(tulis.ubah("slug", {JAHAT: "a", "judul_en": "Judul"}))
    sql, param = catat[0]
    assert JAHAT not in sql and "status" not in sql.split("WHERE")[0]
    assert "judul_en = %s" in sql and param == ["Judul", "slug"]

    catat.clear()
    assert asyncio.run(tulis.ubah("slug", {JAHAT: "a"})) is None
    assert not catat, "permintaan tanpa kolom sah tetap menyentuh basis data"


def test_nama_kolom_jahat_tidak_pernah_sampai_ke_sql_setelan(monkeypatch):
    pytest.importorskip("psycopg")
    from backend.repositori import keamanan

    catat = []
    monkeypatch.setattr(keamanan, "koneksi", _palsu(catat))
    asyncio.run(keamanan.simpan_setelan("id", {JAHAT: True, "kabar_masuk": False}))
    sql, param = catat[0]
    assert JAHAT not in sql and "kabar_masuk = %s" in sql
    assert param == (False, "id")


def test_ci_menjalankan_linter_keamanan_workflow_shell_dan_nginx():
    assert "zizmor==1.30.1" in CI and "zizmor --offline .github/workflows" in CI
    assert "shellcheck -S style" in CI
    assert "gixy-ng==0.2.55" in CI and "gixy -ll" in CI
    aturan = (AKAR / ".github" / "zizmor.yml").read_text(encoding="utf-8")
    assert set(re.findall(r"^\s+- (\S+)$", aturan, re.M)) == {"kesehatan.yml", "vps.yml"}, (
        "pengecualian zizmor melebar ke workflow yang tidak dijaga syarat workflow_run"
    )


@pytest.mark.parametrize("nama", sorted(ALUR))
def test_checkout_tidak_meninggalkan_token_di_folder_kerja(nama):
    isi = ALUR[nama]
    for awal in [m.start() for m in re.finditer(r"uses: actions/checkout@", isi)]:
        blok = isi[awal:isi.find("\n      - ", awal + 1)]
        assert "persist-credentials: false" in blok, f"{nama}: checkout menyimpan token di .git/config"


@pytest.mark.parametrize("nama", sorted(ALUR))
def test_nilai_dari_luar_tidak_disisipkan_ke_skrip_shell(nama):
    for blok in re.findall(r"run: \|\n((?:\s{10,}.*\n|\n)+)", ALUR[nama]):
        for ungkapan in re.findall(r"\$\{\{\s*([^}]+?)\s*\}\}", blok):
            assert not ungkapan.startswith(("vars.", "steps.", "github.event", "inputs.")), (
                f"{nama}: {ungkapan} disisipkan ke shell; lewatkan melalui env"
            )


@pytest.mark.parametrize("nama", ["kesehatan.yml", "vps.yml"])
def test_workflow_run_hanya_dari_push_ke_repositori_ini(nama):
    isi = ALUR[nama]
    assert "branches: [main]" in isi[isi.index("workflow_run:"):isi.index("permissions:")]
    assert isi.count("github.event.workflow_run.event == 'push'") >= 1
    assert isi.count("github.event.workflow_run.head_repository.full_name == github.repository") >= 1


def test_deploy_mengirim_commit_yang_diuji_ci():
    vps = ALUR["vps.yml"]
    assert "ref: ${{ github.event.workflow_run.head_sha || github.sha }}" in vps, (
        "pada workflow_run, checkout bawaan mengambil ujung main, bukan commit yang baru lolos CI"
    )


def test_izin_menulis_isu_hanya_untuk_job_yang_membutuhkannya():
    isi = ALUR["kesehatan.yml"]
    atas = isi[isi.index("permissions:"):isi.index("jobs:")]
    assert "issues: write" not in atas


def test_dependabot_menunggu_rilis_baru_mengendap():
    isi = (AKAR / ".github" / "dependabot.yml").read_text(encoding="utf-8")
    assert isi.count("package-ecosystem:") == isi.count("default-days: 7"), (
        "paket yang baru dirilis, termasuk yang dibajak, langsung diusulkan"
    )


def test_nginx_tidak_menyebut_versinya_dan_membatasi_sandi_tls():
    atas = NGINX[:NGINX.index("server {")]
    assert "server_tokens off;" in atas
    assert re.search(r"^ssl_ciphers (ECDHE-[A-Z0-9-]+:)*ECDHE-[A-Z0-9-]+;$", atas, re.M)
    assert "CBC" not in atas and "SHA256:AES" not in atas


def test_nginx_tidak_mengirim_cache_control_dua_kali():
    assert not re.search(r"^\s*expires ", NGINX, re.M), (
        "expires menambah Cache-Control kedua di samping add_header"
    )


def test_nama_tanpa_www_mengirim_hsts():
    blok = NGINX[NGINX.index("server_name hendrokuswantoro.com;"):]
    blok = blok[:blok.index("\n}")]
    assert 'add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;' in blok


def test_halaman_html_divalidasi_ulang():
    assert "add_header Cache-Control $cache_halaman always;" in NGINX
    assert '    default       "public, max-age=0, must-revalidate";' in NGINX
    assert r"location ~* \.html$" not in NGINX, "blok ini tidak pernah tercapai dan membuang header keamanan"


def test_tiruan_produksi_tidak_berjalan_sebagai_root():
    isi = (AKAR / "infrastructure" / "uji-keamanan" / "Dockerfile").read_text(encoding="utf-8")
    assert re.search(r"^USER (?!root)\w+$", isi, re.M)


def test_pemeriksaan_malam_menjaga_syarat_preload():
    isi = ALUR["kesehatan.yml"]
    langkah = isi[isi.index("The bare domain still meets the HSTS preload requirements"):]
    langkah = langkah[:langkah.index("- name:", 10)]
    assert "https://hendrokuswantoro.com/" in langkah
    assert "31536000" in langkah and "includesubdomains" in langkah and "preload" in langkah


class _RedisTiruan:
    def __init__(self):
        self.isi = {}

    async def incr(self, kunci):
        self.isi[kunci] = self.isi.get(kunci, 0) + 1
        return self.isi[kunci]

    async def expire(self, _kunci, _detik):
        return True


def test_jalur_masuk_punya_batas_sendiri_di_aplikasi(monkeypatch):
    pytest.importorskip("httpx")
    pytest.importorskip("starlette")
    pytest.importorskip("pydantic_settings")
    from types import SimpleNamespace

    from starlette.applications import Starlette
    from starlette.responses import PlainTextResponse
    from starlette.routing import Route
    from starlette.testclient import TestClient

    from backend.core import laju

    async def jawab(_permintaan):
        return PlainTextResponse("ok")

    monkeypatch.setattr(laju, "pengaturan", lambda: SimpleNamespace(
        laju_jumlah=1000, laju_jendela_detik=60, laju_masuk_jumlah=3))
    monkeypatch.setattr(laju, "_redis", _RedisTiruan())
    app = Starlette(routes=[Route("/api/v1/auth/masuk", jawab, methods=["POST"]),
                            Route("/api/v1/blog", jawab)])
    app.add_middleware(laju.BatasiLaju)
    klien = TestClient(app)

    assert [klien.post("/api/v1/auth/masuk").status_code for _ in range(4)] == [200, 200, 200, 429], (
        "lewat terowongan tidak ada nginx, jadi batas masuk sepuluh kali per menit hanya ada di sini"
    )
    assert [klien.get("/api/v1/blog").status_code for _ in range(10)] == [200] * 10


def test_sidik_migrasi_yang_ditandai_ulang_sama_dengan_berkasnya():
    import hashlib
    import importlib.util

    pytest.importorskip("psycopg")
    spesifikasi = importlib.util.spec_from_file_location("migrasi_uji", AKAR / "backend" / "db" / "migrasi.py")
    migrasi = importlib.util.module_from_spec(spesifikasi)
    spesifikasi.loader.exec_module(migrasi)

    for nama, (lama, baru) in migrasi.SIDIK_TANPA_KOMENTAR.items():
        isi = (migrasi.MIGRASI / nama).read_text(encoding="utf-8")
        assert hashlib.sha256(isi.encode("utf-8")).hexdigest() == baru, (
            f"{nama} berubah lagi sesudah komentarnya dipindah; migrasi yang sudah jalan tidak boleh disunting"
        )
        assert lama != baru


def test_tiruan_produksi_bisa_menyala_tanpa_env():
    skrip = (AKAR / "tools" / "uji_keamanan.sh").read_text(encoding="utf-8")
    assert "if [ ! -e .env ]; then\n  : > .env\n  ENV_SEMENTARA=1" in skrip, (
        "tanpa .env, Docker tidak bisa membuat titik pasang di folder hanya-baca dan tiruan produksi gagal menyala di CI"
    )
    assert 'if [ "$ENV_SEMENTARA" = "1" ] && [ ! -s .env ]; then rm -f .env; fi' in skrip
    assert skrip.index("trap bersihkan") < skrip.index(": > .env")


def test_audit_python_memakai_versi_python_aplikasinya():
    keamanan = CI[CI.index("name: Security Scan"):CI.index("  basisdata:")]
    audit = keamanan.index("pip-audit -r backend/requirements.txt")
    sebelum = keamanan[:audit]
    assert "actions/setup-python@" in sebelum and "python-version: '3.12'" in sebelum, (
        "tanpa setup-python, pip-audit memakai Python bawaan runner dan gagal memasang wheel yang tidak ada"
    )
    assert "python:3.12-slim" in (AKAR / "infrastructure" / "uji-keamanan" / "Dockerfile").read_text(encoding="utf-8")
