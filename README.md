# hendrokuswantoro.com

Situs pribadi Hendro Kuswantoro. HTML, CSS, dan JavaScript biasa, tanpa build
step dan tanpa dependensi. Empat menu: Home, About, Project, Blog.

- Tata letaknya mengikuti pola aplikasi Gojek: kartu, tombol pil, kisi ikon
  layanan, dan tab bar di bawah layar pada ponsel.
- **Warnanya mengikuti aplikasi Uber**: hitam, putih, abu abu, dengan satu
  aksen biru `#276ef1` untuk tautan dan keadaan aktif.
- **Hurufnya Plus Jakarta Sans** sejak 9 Desember 2026, sebelumnya Poppins.
  Font variabel rancangan Tokotype, berlisensi OFL. Dua berkas woff2-nya disimpan di
  `assets/fonts`, bukan dipanggil dari Google: tidak ada satu pun permintaan
  ke luar asal situs ini, dan huruf pertama tidak lagi menunggu dua jabat
  tangan TLS ke dua alamat lain. Lihat [docs/ringan.md](docs/ringan.md).
- Bahasanya sengaja sederhana. Kalimat pendek, tanpa tanda strip dan titik dua.
  Itu berlaku di dashboard admin juga, sejak 13 September 2026: sebelumnya
  halaman keamanannya menjelaskan alasan di balik tiap lapisan dalam paragraf
  panjang, dan yang membacanya jadi membaca dokumen, bukan memakai aplikasi.
  Alasannya sekarang tinggal di `docs/`, layarnya cukup menyebut apa yang
  terjadi dan apa yang perlu Anda tahu.
- **Satu skala huruf untuk keduanya.** `--fs-xs` sampai `--fs-xl` di `:root`,
  dipakai situs dan dashboard. Sebelumnya masing masing punya skalanya sendiri
  dan melesetnya ke dua arah sekaligus: teks isi di dashboard 13,6 px sedangkan
  di situs 15 px, tetapi tombolnya justru 16 px sedangkan di situs 15 px.
  Dijaga `tests/test_gaya.py`, yang menolak ukuran huruf yang diketik langsung
  di CSS dashboard.
- Dwibahasa Inggris dan Indonesia lewat tombol EN/ID.
- **Tidak ada bagian kontak.** Ini disengaja.
- Halaman Proyek memuat peta karya, MapLibre di atas ubin vektor Mapbox
  Streets, yang dimuat sendiri begitu bagian petanya mendekati layar. Tidak
  ada tombol yang harus ditekan.

## Warna dan kontras

Abu abunya **netral**, mengikuti Uber Base: `#f6f6f6`, `#eeeeee`, `#e2e2e2`,
`#cbcbcb`, tanpa rona sama sekali. Yang sebelumnya sedikit lebih dingin
(`#f2f3f5`, `#e9ebee`) dan terbaca samar kebiruan di sebelah kartu putih,
yaitu persis hal yang dihindari palet Uber.

Halamannya berlatar putih keabuan dan kartunya putih bersih, supaya kartu
terangkat dari latar dan layarnya tidak menyilaukan.

| Token | Terang | Gelap | Dipakai untuk |
| --- | --- | --- | --- |
| `--bg` | `#f6f6f6` | `#17181a` | latar halaman |
| `--card` | `#ffffff` | `#1f2124` | kartu, panel, tombol putih |
| `--surface` | `#eeeeee` | `#202225` | pita seksi |
| `--surface-2` | `#ececec` | `#26292d` | pil, tag, ikon |
| `--line` | `#e2e2e2` | `#303438` | garis pemisah |
| `--ink` | `#000000` | `#f5f5f5` | judul dan tombol |
| `--ink-2` | `#545454` | `#c7c7c7` | teks isi |
| `--ink-3` | `#666666` | `#9a9a9a` | keterangan |
| `--accent` | `#1f63e0` | `#6f9dff` | tautan dan keadaan aktif |

Pasangan terendah di seluruh palet terang adalah `--accent` di atas
`--surface-2`, 4,54:1; di palet gelap `--ink-3` di atas `--surface-2`, 5,19:1.
Ambang WCAG AA untuk teks biasa 4,5:1.

`--accent` satu langkah lebih gelap daripada biru Uber `#276ef1`, sebab ia
membawa teks tautan dan `#276ef1` hanya mencapai 4,24:1 di atas `#f6f6f6`.
Titik di logo tetap `#276ef1`: ia grafis, dan ambangnya 3:1.

**Jangan mengubah satu warna pun tanpa menghitung ulang seluruh matriksnya:**

```bash
python tools/kontras.py
```

Angkanya dibaca langsung dari `style.css`, bukan diketik ulang, dan
`tests/test_gaya.py` menggagalkan uji kalau angka yang tercatat di uji tidak
lagi sama dengan angka yang dihitung.

## Mode gelap

**Bawaannya terang, dan gelap adalah pilihan pembaca.** Saklarnya di sebelah
saklar bahasa.

Dulu palet gelap menempel pada `prefers-color-scheme`. Akibatnya pembaca yang
laptopnya gelap tidak pernah melihat palet terang sama sekali, dan tidak punya
cara memintanya. Aplikasi Uber sendiri terbuka terang dan menyimpan saklar;
situs ini sekarang begitu juga.

Pilihannya disimpan di `localStorage["hk-tema"]`. Yang memasangnya sebelum
bingkai pertama adalah tiga baris skrip di dalam `<head>`, bukan `app.js`:
`app.js` dimuat dengan `defer`, jadi kalau temanya baru dipasang dari sana,
pembaca yang memilih gelap akan melihat satu bingkai putih lebih dulu.

Skrip sebaris itu diizinkan CSP lewat **hash sha256**, bukan lewat
`'unsafe-inline'`. Bedanya besar: `'unsafe-inline'` membuka seluruh skrip
sebaris, termasuk yang disuntikkan lewat XSS. Harganya, tiap kali skripnya
berubah satu byte pun hashnya wajib dihitung ulang:

```bash
python tools/hash_skrip.py
```

Dua hal sengaja tidak ikut berbalik. Panel ajakan tetap gelap dengan teks
putih di kedua tema, dan penanda di peta tetap hitam bergaris putih, sebab
peta dasarnya selalu terang.

## Peta karya

`assets/js/peta.js` menggambar tujuh titik karya di peta Indonesia. Pustaka
MapLibre disimpan sendiri di `assets/vendor/maplibre/`, bukan dari CDN, dan
baru diunduh ketika bagian petanya mendekati layar.

**Satu peta dasar, Mapbox.** Gayanya ditulis sendiri di berkas itu, bukan
diambil dari URL gaya Mapbox. Gaya Mapbox menunjuk sumbernya dengan alamat
`mapbox://` yang tidak bisa dibaca MapLibre, sedangkan versi rasternya tidak
membawa tinggi bangunan sama sekali. Itulah sebabnya bangunan 3D dulu tidak
pernah muncul. Membaca ubin vektornya langsung menyelesaikan keduanya.

**Bangunan 3D sungguhan.** Lapisan `building` pada Mapbox Streets menyimpan
tinggi tiap bangunan, jadi tombol 3D menegakkan bangunan dengan tinggi
aslinya, bukan tinggi tebakan. Di Jakarta terhitung 4.950 bangunan tergambar
dengan menara tertinggi 383 meter.

**Apa saja yang digambar.** Tampilannya meniru Google Maps. Gayanya punya
38 lapisan, disusun begini:

| Kelompok | Lapisan | Muncul mulai zoom |
| --- | --- | --- |
| Dasar | latar, citra satelit, bayangan bukit, kawasan, ruang hijau, air, sungai, kontur | 0, kontur 11 |
| Batas | kabupaten, provinsi, negara | 7, 0, 0 |
| Jalan | tol, arteri, tertiary, jalan kecil, masing-masing garis tepi lalu isinya | 4, 7, 10, 13 |
| Lain | apron dan landasan bandara, rel kereta beserta palangnya | 10 |
| Bangunan | tapak 2D, dan `gedung3d` yang menggantikannya saat tombol 3D ditekan | 14 |
| Tanda | panah jalan satu arah, angka kontur | 16, 12 |
| Nama | POI berikon, stasiun, bandara, gunung, alam, kelurahan, kota, jalan, provinsi, negara | 3 sampai 14,5 |

Warnanya mengikuti Google Maps: tanah abu terang, air biru, taman hijau mint,
tol kuning oranye, jalan nasional kuning pucat, dan jalan lain putih bertepi
abu. Kawasan permukiman, rumah sakit, sekolah, dan bandara diberi warna
tipisnya sendiri. Jalan di dalam terowongan dibuat pudar. Nama tempat memakai
Roboto dari layanan huruf Mapbox.

**Tiga tampilan dari tombol Lapisan** di kiri bawah: Peta, Satelit (citra
Mapbox dengan nama putih berbingkai gelap), dan Medan (bayangan bukit lebih
tebal, garis kontur, dan angka ketinggian). Tombol 3D di kanan bawah bisa
digabung dengan ketiganya dan menambahkan langit di cakrawala. Pilihan
lapisan disimpan di `localStorage["hk-peta-lapisan"]`. Tema gelap situs
membawa peta gelapnya sendiri.

**Urutan lapisan nama itu disengaja.** MapLibre menempatkan simbol dari
tumpukan paling atas ke bawah, jadi lapisan yang ditulis paling akhir yang
menang saat berebut tempat. Karena itu namanya disusun dari yang paling kecil
ke yang paling besar. Sebelum diurutkan begitu, 959 label permukiman pada zoom
4 menutup nama negara sampai tidak satu pun tergambar. Jumlah permukiman juga
disaring memakai `filterrank` bawaan Mapbox seiring peta ditarik menjauh.

**Nama provinsi dibawa sendiri.** Lapisan `place_label` Mapbox punya kelas
`state`, tetapi untuk Indonesia isinya kosong, sudah diperiksa dari zoom 4
sampai 9 (negara bagian Australia muncul, provinsi Indonesia tidak). Karena
itu 38 nama provinsi ditulis di `PROVINSI_ID` di dalam `peta.js`.
**Koordinatnya adalah titik untuk menggantungkan label, bukan titik pusat
resmi dan bukan batas.** Garis batasnya sendiri tetap datang dari lapisan
`admin` Mapbox.

**Panah satu arah tidak ikut antre.** Lapisannya disetel
`text-allow-overlap` dan `text-ignore-placement`, jadi panahnya tidak pernah
mengambil tempat yang sedang diperebutkan nama jalan.

**Relief dan bayangan bukit.** Peta memakai DEM Mapbox untuk relief 3D dan
lapisan hillshade yang tetap terlihat di tampilan 2D.

**Jelajah.** Tombol Jelajah menerbangkan peta dari satu karya ke karya
berikutnya tiap tujuh detik, dan berhenti begitu tangan menyentuh peta.
Mengklik penanda juga menerbangkan peta ke karya itu pada perbesaran 15.

**Kolom cari dan chip kategori** ada di kiri atas, seperti Google Maps. Kolom
cari mencocokkan judul, tempat, dan jenis karya dalam dua bahasa, bisa
dipakai dengan panah dan Enter, dan saat kosong menampilkan karya yang sedang
terlihat. Angka di tiap chip menghitung penanda yang benar benar berada di
layar dan berubah selama peta digeser. Klik satu chip untuk menyaring satu
jenis karya.

**Tiap karya punya kartu tempat**: gambar karyanya, jenis dan lokasinya,
koordinat dalam format bahasa yang dipilih, tombol ke kartu proyeknya, dan
tombol untuk menyalin tautan `#peta-<id>`. Di layar sempit gambarnya
disembunyikan supaya kartu tidak menutupi peta.

**Tombol rumah** mengembalikan tampilan seperti saat peta pertama dibuka.

**Pin yang bertumpuk digabung.** Di zoom jauh, dua karya Yogyakarta jatuh di
titik yang sama; yang terlihat satu pin dengan lencana angka, dan memilihnya
memperbesar peta sampai keduanya terpisah.

Tanpa token Mapbox, peta jatuh ke OpenFreeMap tanpa kunci dan tetap jalan,
tetapi yang hilang bukan cuma bangunan 3D: batas provinsi dan kabupaten,
tingkatan jalan, nama jalan, nama tempat, rel, dan titik POI semuanya dibaca
dari ubin vektor Mapbox Streets, jadi ketiganya ikut hilang bersamaan.

### Token Mapbox

Token ada di `assets/js/konfigurasi.js`, yang **tidak ikut masuk git**.
Contohnya ada di `konfigurasi.contoh.js`. Token `pk.` memang dirancang tampil
di sumber halaman, tetapi tetap batasi pemakaiannya: di console.mapbox.com,
bagian Tokens, isi URL restriction dengan `https://www.hendrokuswantoro.com/*`
supaya kuota Anda tidak dipakai situs lain.

Kalau berkas itu hilang atau tokennya kosong, petanya tetap jalan dengan
sumber yang tidak butuh kunci.

Berkas `_headers` memuat pengecualian yang diperlukan peta: alamat
OpenFreeMap di `img-src` dan `connect-src`, serta `worker-src blob:` karena
MapLibre membuat pekerjanya sendiri saat berjalan. **Uji perubahan aturan itu
dengan menyajikan situs beserta tajuknya**, jangan hanya dengan `python -m
http.server`, sebab galat CSP tidak muncul tanpa tajuk aslinya.

## Menjalankan secara lokal

Situs ini memakai jalur absolut (`/assets/...`), jadi bukalah lewat server
kecil, bukan klik ganda berkasnya.

```bash
cd "D:/Projects/personal web"
python -m http.server 8080
```

Lalu buka `http://localhost:8080`.

## Pengujian dan CI

```bash
pip install -r tests/requirements.txt
python -m pytest
```

**945 uji.** 860 di antaranya jalan tanpa peramban dan tanpa jaringan, selesai
dalam hitungan detik; 48 sisanya menjalankan Chromium sungguhan dan dipisah
lewat tanda `peramban` supaya tidak memperlambat putaran biasa.

```bash
python -m pytest                 # 860, cepat
python -m pytest -m peramban     # 85, Chromium
sh tools/verifikasi.sh           # seluruhnya, berurutan
pip-audit -r backend/requirements.txt --strict
```

Rinciannya di [docs/pengujian.md](docs/pengujian.md).

Tiap `git push` ke `main` menjalankan `.github/workflows/ci.yml`:

```
Lint -> Type Check -> Test -> Security Scan -> Build
```

Deploy sengaja tidak ada di pipeline itu. Cloudflare membangun dan
menerbitkan sendiri ketika `main` bergerak, jadi menaruh deploy kedua di
GitHub Actions berarti memberi situs ini dua tuan. Yang dikerjakan pipeline
itu adalah menolak membiarkan sebuah push sampai ke sana dalam keadaan rusak
tanpa ketahuan.

`Type Check` menjalankan `npm ci`, `tsc --noEmit`, lalu `npm run build` pada
port Next.js. Sejak Node 24 terpasang di mesin pengembangan, ketiganya juga
bisa dijalankan sendiri di `next/`, jadi runner GitHub bukan lagi satu satunya
tempat port kedua pernah diperiksa.

`Lint` ikut memeriksa empat hal yang mudah bergeser diam diam: seluruh
pasangan warna masih lolos WCAG, hash CSP masih cocok dengan skrip sebarisnya,
salinan CSS di port Next.js belum tertinggal, dan konfigurasi nginx lolos
`nginx -t` di dalam kontainer nginx sungguhan.

Health Check terpisah di `.github/workflows/kesehatan.yml`, jalan tiap hari
dan sesudah CI. Isinya memeriksa situs yang sudah terbit, bukan salinan
kerja: sepuluh halaman menjawab 200, halaman yang tidak ada menjawab 404,
kelima header keamanan masih terkirim, umpan RSS terbaca, dan token petanya
benar benar sampai. Alamat yang diperiksa `https://www.hendrokuswantoro.com`;
variabel repositori `SITUS`, kalau diisi, menimpanya tanpa perlu menyunting
berkasnya.

## Dokumentasi

- [docs/arsitektur.md](docs/arsitektur.md) - bentuk sistemnya, dan kenapa
  tidak ada basis data
- [docs/pengujian.md](docs/pengujian.md) - apa yang dijaga tiap uji
- [docs/ringan.md](docs/ringan.md) - berat tiap halaman, dua hal yang
  dikerjakan untuk meringankannya, dan empat yang diukur lalu sengaja tidak
- [docs/cadangan.md](docs/cadangan.md) - RPO, RTO, retensi, dan uji
  pemulihan yang benar benar dijalankan
- [docs/api.md](docs/api.md) - menjalankan API, bentuk lapisannya, dan
  keputusan yang tidak bisa dibangkitkan OpenAPI
- [docs/basis-data.md](docs/basis-data.md) - cara menjalankan PostGIS,
  skemanya, dan kenapa batasannya begitu
- [docs/menulis.md](docs/menulis.md) - cara menulis tulisan blog baru, satu
  berkas Markdown, sisanya dibangkitkan
- [docs/rancangan-platform.md](docs/rancangan-platform.md) - rancangan
  gabungan kedua spesifikasi: basis data, API, keamanan, fase, dan biayanya
- [docs/status.md](docs/status.md) - pemeriksaan baris demi baris terhadap
  spesifikasi: apa yang sudah, apa yang tidak berlaku, apa yang belum
- [docs/keamanan-akun.md](docs/keamanan-akun.md) - lapisan jalan masuk
  dashboard: sidik jari, TOTP, kode pemulihan, verifikasi wajah, dan
  sejauh mana masing masing benar benar menahan
- [docs/keamanan.md](docs/keamanan.md) - apa yang menahan apa, dan satu
  temuan yang belum selesai beserta alasannya
- [docs/pemecahan-masalah.md](docs/pemecahan-masalah.md) - yang sudah pernah
  rusak, sebabnya, dan cara mengenalinya lagi
- [docs/vps.md](docs/vps.md) - nginx, systemd, deploy otomatis, cadangan
  terjadwal, biayanya, dan alasan kenapa VPS itu mungkin belum perlu
- [docs/audit-keamanan.md](docs/audit-keamanan.md) - penyisiran 13 September
  2026: apa yang ditemukan, apa yang ditutup, dan apa yang tidak bisa ditutup

## Susunan berkas

```
index.html                 Home
about.html                 About
project.html               Project
blog/index.html            daftar tulisan
blog/*.html                tulisan blog, satu berkas satu tulisan
404.html                   halaman tidak ditemukan
assets/css/style.css       seluruh gaya, token warna ada di :root
assets/js/app.js           bahasa, filter proyek, header, animasi, tahun hak cipta
assets/img/                favicon, ikon aplikasi, gambar pratayang
tools/build_og.py          pembangkit assets/img/og-cover.png
tools/build_icons.py       pembangkit ikon PNG
tools/build_feed.py        pembangkit feed.xml, membaca berkas di blog/
tools/bangun_situs.sh      pembangun dist/, dipakai Cloudflare saat build
tools/konfigurasi.sh       penulis token dari MAPBOX_TOKEN, dipanggil di atas
tools/ambil_font.py        pengunduh Plus Jakarta Sans, penulis @font-face, --periksa luring
tools/periksa_alur.py      pemeriksa berkas .github/workflows sebelum CI menjalankannya
assets/fonts/              dua woff2 Plus Jakarta Sans plus OFL.txt dan sumber.json
assets/js/peta.js          peta karya, 38 lapisan di atas ubin vektor Mapbox
assets/vendor/maplibre/    MapLibre GL JS, disimpan sendiri, bukan dari CDN
tests/                     860 uji tanpa peramban, 85 dengan Chromium
docs/                      arsitektur, panduan uji, pemecahan masalah
.github/workflows/ci.yml   lint, type check, test, security scan, build
.github/workflows/kesehatan.yml  health check terhadap situs yang sudah terbit
wrangler.toml              menunjuk ./dist, dibaca alur Workers
robots.txt                 mengizinkan perayap, menunjuk ke sitemap
sitemap.xml                tujuh alamat, termasuk tiap tulisan blog
feed.xml                   umpan RSS, dibangkitkan, jangan disunting tangan
site.webmanifest           nama, warna, ikon untuk pemasangan di ponsel
_headers                   tajuk keamanan dan cache, dibaca Workers dan Pages
CNAME                      domain untuk GitHub Pages
```

## Mengubah isi

Seluruh teks ada langsung di dalam berkas HTML. Tidak ada CMS dan tidak ada
berkas data terpisah, jadi yang Anda sunting adalah yang tampil.

### Dwibahasa

Teks Inggris ditulis sebagai isi elemen, terjemahan Indonesianya menumpang di
atribut `data-ind` pada elemen yang sama:

```html
<h2 data-ind="Tiga yang terbaru">Three recent ones</h2>
```

Mesin pencari tetap membaca teks sungguhan, bukan halaman kosong yang diisi
JavaScript. Saat pengunjung menekan ID, `app.js` menukar isinya dan menyimpan
pilihannya di `localStorage`. Pengunjung berbahasa Indonesia mendapat versi ID
otomatis pada kunjungan pertama.

Untuk teks pada atribut seperti `aria-label`, pakai `data-ind-label`.

**Elemen tanpa `data-ind` tidak akan pernah berubah bahasa.**

### Menulis tulisan blog baru

1. Salin salah satu berkas di `blog/`, misalnya `blog/kapan-peta-diam.html`,
   beri nama baru memakai tanda hubung, tanpa spasi.
2. Ganti isi `<title>`, `<meta name="description">`, `<link rel="canonical">`,
   seluruh tag `og:` dan `twitter:`, serta blok `application/ld+json` di
   bagian kepala. Tiga tempat memuat alamat halamannya, jangan ada yang
   tertinggal.
3. Ganti tanggal di dua tempat: `datePublished` pada blok JSON dan
   `<time datetime="...">` di badan tulisan.
4. Tulis isinya. Satu `<h2>` per bagian, `<blockquote>` untuk kalimat yang
   ingin ditonjolkan.
5. Tambahkan satu kartu `<a class="post">` di `blog/index.html`, paling atas,
   supaya yang terbaru ada di urutan pertama.
6. Tambahkan satu baris `<url>` di `sitemap.xml`.
7. Tambahkan judul tulisan baru ke blok `rail__lain` di tiap tulisan lain,
   dan salin blok `<aside class="rail">` ke tulisan yang baru. Daftar isinya
   tidak perlu ditulis: `app.js` menyusunnya sendiri dari `<h2>` yang ada.
8. Jalankan `python tools/build_feed.py` supaya `feed.xml` ikut terbarui.

Gaya bahasanya jaga tetap sederhana: kalimat pendek, kata sehari-hari,
satu gagasan per paragraf.

### Gambar karya

Gambar di kartu proyek dibangkitkan dari peta asli di `D:/Projects/Portfolio Kerja`,
yang berukuran 0,4 sampai 4,7 MB per berkas. Terlalu berat untuk peramban, jadi:

```bash
python tools/build_work_images.py
```

Hasilnya `assets/img/work/*.webp`, masing masing sekitar 40 KB, dengan seluruh
lembar peta tetap terlihat utuh. Tidak ada yang dipotong, sebab peta yang
legendanya terpotong sudah jadi dokumen lain. Kalau ada karya baru, tambahkan
satu baris di kamus `WORK` dalam berkas itu.

Gambarnya ditulis ulang di alamat yang sama, sedangkan `/assets/img/*`
disajikan immutable selama setahun. Karena itu tiap sebutannya membawa
`?v=` dari sidik berkasnya. Sesudah membangkitkan gambar, jalankan:

```bash
python tools/versi_aset.py
```

### Gambar dan ikon

Gambar pratayang media sosial dan ikon aplikasi dibangkitkan dari kode:

```bash
python tools/build_og.py
python tools/build_icons.py
```

Warna di kedua berkas itu harus sama dengan `assets/css/style.css`.

## Menerbitkan ke Cloudflare Pages

Situs ini tidak punya proses build, jadi yang diunggah adalah berkasnya apa
adanya. Ada dua jalan.

### A. Unggah langsung, paling cepat, tanpa GitHub

`dist-hendrokuswantoro.zip` di folder ini berisi 21 berkas yang perlu
disajikan, tanpa README, tanpa `tools/`, tanpa folder `next/`. Bangkitkan
ulang kapan saja dengan `python tools/build_dist.py`.

1. Buka `dash.cloudflare.com`, pilih **Workers & Pages**, lalu **Create**.
2. Pindah ke tab **Pages**, pilih **Upload assets**.
3. Beri nama proyek, misalnya `hendrokuswantoro`, lalu seret berkas zip itu
   ke kotak unggahan. Cloudflare membongkarnya sendiri.
4. Tekan **Deploy site**. Beberapa detik kemudian situsnya hidup di alamat
   `nama-proyek.pages.dev`.

### B. Lewat Git, supaya tiap perubahan terbit sendiri

Repositori git-nya sudah ada di folder ini. Dorong ke GitHub, lalu di
Cloudflare pilih **Connect to Git** dan arahkan ke repositori itu.

Ada dua alur di Cloudflare, dan keduanya sudah disiapkan.

**Alur Workers yang baru** membaca `wrangler.toml` di akar repositori. Berkas
itu sudah ada, isinya cuma menunjuk `./dist` sebagai folder yang disajikan.
Tanpa berkas itu, alur ini berhenti dengan pesan *There was a problem parsing
the Wrangler configuration file*.

**Alur Pages yang lama** tidak membaca `wrangler.toml` sama sekali, cukup diisi
manual. Masuk lewat tautan **Continue to Pages**.

Isiannya sama untuk keduanya:

| Isian | Nilai |
| --- | --- |
| Framework preset | None |
| Build command | `sh tools/bangun_situs.sh` |
| Build output directory | `dist` |
| Environment variable | `MAPBOX_TOKEN` = token `pk.` Anda |

`tools/bangun_situs.sh` mengerjakan dua hal: menulis tokennya lewat
`tools/konfigurasi.sh`, lalu menyalin hanya berkas yang pantas disajikan ke
`dist/`. README, `tools/`, dan versi Next.js tidak ikut, sama persis dengan
isi zip yang dibuat `tools/build_dist.py`. Keduanya menghasilkan 60 berkas,
naik dari 34 sejak delapan berkas font dan empat belas gambar karya
berukuran tambahan ikut masuk.

**Kenapa ada build command padahal situsnya statis.** Token Mapbox disimpan di
`assets/js/konfigurasi.js`, dan berkas itu tidak pernah ikut di-commit, lihat
`.gitignore`. Jadi salinan yang ada di GitHub tidak punya token, dan tanpa
token peta jatuh ke OpenFreeMap. `tools/konfigurasi.sh` menulis berkas itu
saat build dari variabel lingkungan `MAPBOX_TOKEN`, sehingga tokennya cukup
disimpan sekali di Cloudflare dan repositorinya boleh publik.

Kalau variabelnya lupa diisi, build-nya tetap berhasil dan situsnya tetap
terbit, hanya petanya yang turun ke OpenFreeMap. Cari baris
`konfigurasi.sh: MAPBOX_TOKEN is not set` di log build.

Untuk versi Next.js, root directory diisi `next`, build command
`npm run build`, output `out`, dan variabelnya bernama
`NEXT_PUBLIC_MAPBOX_TOKEN`.

### Mendorong ke GitHub pertama kali

Buat repositori kosong di <https://github.com/new>, tanpa README, tanpa
`.gitignore`, tanpa lisensi. Lalu dari folder ini:

```bash
git remote add origin https://github.com/hendrokuswantoro/NAMA-REPO.git
git push -u origin main
```

Git akan meminta izin lewat peramban sekali saja. Sesudah itu tiap perubahan
cukup `git push`.

### Memasang domainnya

Sudah terpasang sejak 28 September 2026. Yang tertulis di bawah adalah cara
memasangnya kalau suatu saat harus diulang.

1. Kedua nama ditulis di `wrangler.toml` sebagai `routes` dengan
   `custom_domain = true`, **di atas** tabel `[assets]`. Terbitan berikutnya
   memasangnya dan membuat catatan DNS-nya sendiri, asal domainnya berada di
   akun Cloudflare yang sama.
2. `workers_dev = true` wajib ikut ditulis. Tanpa itu Wrangler mematikan
   alamat `workers.dev` begitu `routes` diisi.
3. Untuk Pages, caranya lewat **Custom domains → Set up a custom domain**,
   satu kali untuk tiap nama.
4. Pengalihan dari tanpa www ke dengan www **tidak** memakai berkas
   `_redirects`. Berkas itu dulu ada dan sudah dihapus: Cloudflare Workers
   menolaknya dengan `Only relative URLs are allowed [code: 100324]`, sebab
   di Workers `_redirects` hanya boleh memuat jalur relatif, tidak boleh
   pindah host. Yang dipakai sekarang adalah **Redirect Rule** di dashboard,
   yang jalan di Workers maupun Pages:

   Dashboard domain `hendrokuswantoro.com` → **Rules** → **Redirect Rules** →
   **Create rule**. Kondisinya `Hostname` `equals` `hendrokuswantoro.com`,
   lalu **Dynamic redirect** ke
   `concat("https://www.hendrokuswantoro.com", http.request.uri.path)`
   dengan status **301** dan **Preserve query string** dinyalakan.

Berkas `_headers` ikut terbaca otomatis, termasuk Content Security Policy dan
HSTS, jadi HSTS **jangan** dinyalakan lagi di dasbor. Sertifikat TLS diterbitkan
Cloudflare sendiri. Di **SSL/TLS → Edge Certificates** nyalakan Always Use
HTTPS dan setel Minimum TLS Version ke 1.2; DNSSEC dinyalakan di
**DNS → Settings**.

## Sesudah terbit, periksa ini

- [ ] `https://www.hendrokuswantoro.com` tampil dan `http://` dialihkan ke `https://`
- [ ] `hendrokuswantoro.com` tanpa www dialihkan ke dengan www
- [ ] Empat menu jalan di ponsel dan desktop, termasuk `/blog/`
- [ ] Tombol EN/ID mengubah seluruh teks dan pilihannya bertahan saat halaman dimuat ulang
- [ ] Filter di halaman Project menyaring kartu dengan benar
- [ ] `/sitemap.xml`, `/robots.txt` dan `/feed.xml` dapat dibuka
- [ ] Pratayang tautan di WhatsApp atau LinkedIn menampilkan `og-cover.png`

## Yang sebaiknya Anda sunting sendiri

Isi situs disusun dari berkas proyek Anda di `D:/Projects`. Bagian berikut
adalah klaim tentang diri Anda, jadi mohon diperiksa:

1. Daftar keahlian dan perkakas di `about.html`. Isinya saya susun dari
   berkas proyek Anda, jadi tambah atau kurangi sesuai kenyataan.
2. Deskripsi enam proyek di `project.html`. Tidak ada nama klien, tanggal,
   maupun angka capaian, karena tidak dapat diverifikasi dari berkas yang ada.
3. Tiga tulisan blog beserta tanggalnya. Isinya saya susun dari cara kerja
   yang tampak pada proyek Anda, tetapi tulisan atas nama Anda sebaiknya
   Anda baca ulang dan akui sendiri kalimatnya.

## Dua versi dalam satu repositori

| Folder | Isi | Status |
| --- | --- | --- |
| akar repositori | HTML, CSS, JavaScript biasa | sudah teruji, ini yang terbit |
| `next/` | Next.js 15 + TypeScript, static export | sudah dibangun dan lolos `tsc`, **tidak diterbitkan** |

Keduanya menghasilkan situs yang sama. Yang berbeda hanya cara membangunnya,
dan bentuk alamatnya: versi akar memakai `/about.html`, versi Next memakai
`/about/`. Pakai salah satu, jangan keduanya sekaligus, dan pasang pengalihan
alamat kalau suatu saat berpindah.

Petunjuk lengkap versi Next ada di `next/README.md`. Ringkasnya:

```bash
cd next
npm install
npm run typecheck
npm run build      # menghasilkan next/out/
```
