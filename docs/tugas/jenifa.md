# Brief Tugas: Jenifa Vilia Ribka Maringka, Dokumentasi & QA

Peran: **Dokumentasi & QA** · Fitur pilihan: **API JSON** · Branch: `jenifa/<topik>`

Baca dulu: [`docs/RANCANGAN.md`](../RANCANGAN.md) (bagian 1–5 dan 7) dan [`AGENTS.md`](../../AGENTS.md).

Kamu bergabung 30 Nov. Peran Dokumentasi & QA sebelumnya dirangkap Aldias; sekarang
kamu yang memegangnya penuh, ditambah satu fitur pilihan (API JSON) sebagai bukti commit kode
dan nilai bonus kelompok.

## Area file kamu (hanya ini yang boleh diubah)

```
docs/uji/              docs/laporan/          docs/screenshot/       docs/api/
routes/api*.py         templates/api/         static/api/            queries/api/
tests/test_api*.py     scripts/jenifa/
```

Ontologi (`data/`, `ontologi/`) dan file inti milik Gibran, route `web_*` milik Russell, kueri
`cq/` dan `kualitas/` milik Aldias. Menemukan galat atau data salah saat menguji?
**Jangan diperbaiki sendiri.** Buka Issue dengan template "Temuan uji" (langkah, hasil yang
diharapkan, hasil nyata, screenshot) dan sebutkan pemilik filenya. Alur temuan → Issue → perbaikan
ini justru bahan laporan bagian pengujian.

## Persiapan

Ikuti [`AGENTS.md`](../../AGENTS.md) bagian 0.2 (clone, `.venv`, pasang dependensi, tes).
Repositori publik, jadi clone dan kerja lokal bisa langsung. **Push** baru bisa setelah kamu
menerima undangan kolaborator dari email GitHub. Belum ada undangan? Tetap kerjakan dan commit
di komputer, lalu push setelah undangan diterima.

Login GitHub kamu: **menyusul** (Gibran mengisinya di `.github/kepemilikan.json` setelah
undangan diterima). Sebelum itu, cek kepemilikan file di CI akan menolak PR kamu, jadi kabari
Gibran begitu undangan sudah diterima. Untuk `git config user.email` sementara boleh pakai
email GitHub kamu sendiri.

Coba buka http://127.0.0.1:5000 dan http://127.0.0.1:5000/entitas/Tinutuan setelah `app.py` jalan.

## Urutan kerja

Satu baris = satu branch = satu Pull Request, dikerjakan berurutan. Sebuah langkah
**selesai** jika file di kolom terakhir sudah ada di `main` (PR sudah di-merge ketua).

| # | Branch | Yang dibuat | Tanda selesai di `main` |
|---|---|---|---|
| 1 | `jenifa/kerangka` | Bagian 1: kerangka laporan + draf daftar uji (bisa mulai malam ini) | `docs/laporan/LAPORAN.md` |
| 2 | `jenifa/api` | Bagian 2: fitur API JSON + tes + dokumentasi API | `routes/api.py` |
| 3 | `jenifa/uji` | Bagian 3: jalankan semua uji, isi hasil, screenshot (mulai setelah route Russell dan Aldias masuk, target Jum 4 Des) | `docs/uji/ringkasan_uji.md` |
| 4 | `jenifa/laporan` | Bagian 4: laporan lengkap + PDF | `docs/laporan/Laporan_Kelompok2.pdf` |

## Bagian 1: Kerangka laporan dan draf daftar uji

`docs/laporan/LAPORAN.md`, judul bab mengikuti isi wajib laporan di soal UAS
(maks. 10 halaman setelah jadi PDF):

1. Domain dan tujuan aplikasi
2. Anggota dan pembagian kerja (tabel dari RANCANGAN bagian 2)
3. Ontologi: kelas, properti, individu, **diagram kelas** (`docs/diagram/`, dari Gibran)
4. Aksioma dan inferensinya (RANCANGAN bagian 3.5)
5. Pertanyaan kompetensi dan kueri SPARQL (ringkasan dari `docs/pertanyaan_kompetensi.md` milik Aldias)
6. Fitur aplikasi dan route (RANCANGAN bagian 5), termasuk perbandingan tanpa vs dengan reasoning
7. Pemeriksaan kualitas data dan perbaikannya (dari `docs/kualitas/README.md` milik Aldias)
8. Pengujian (ringkasan `docs/uji/`)
9. **Penggunaan alat AI** (wajib menurut soal; dikumpulkan dari bagian "Penggunaan alat AI" setiap PR)
10. Kesimpulan

Malam ini isi yang sudah pasti (bab 1, 2, 4, rencana bab 6) dan beri tanda `> TODO:` pada bagian
yang menunggu anggota lain. Jangan menyalin teks utuh dari file anggota lain; ringkas dan tautkan.

`docs/uji/daftar_uji.md`: satu tabel per route di RANCANGAN bagian 5 dengan kolom
`ID | Route | Langkah | Input | Hasil yang diharapkan | Hasil nyata | Lulus/Gagal`.
Minimal tiga kasus per route: input normal, input kosong, input tidak valid
(mis. `?id=TidakAda` harus memberi halaman kosong/peringatan, bukan error 500).
Untuk route perbandingan, tulis juga hasil yang diharapkan tanpa vs dengan reasoning
(contoh angka di RANCANGAN 3.5: resep yang memakai kelapa 1 → 6). Kolom hasil nyata dibiarkan
kosong sampai langkah 3.

## Bagian 2: Fitur pilihan, API JSON

Soal UAS: "route yang mengembalikan hasil kueri sebagai JSON, dokumentasikan contoh request".
Semua di file baru `routes/api.py` (`bp = Blueprint("api", __name__)`), memakai fungsi inti yang
sudah ada. **Tidak ada SPARQL baru di Python** dan tidak ada dependensi baru (`flask.jsonify` cukup).

| Route | Isi |
|---|---|
| `/api` | Halaman HTML dokumentasi (template `templates/api/index.html`): daftar endpoint, contoh request yang bisa diklik, contoh respons. Kartu `FITUR` mengarah ke sini. |
| `/api/entitas/<id>` | JSON fakta tentang satu entitas (pakai kueri `inti/entitas_keluar` lewat `sparql.jalankan`, binding `s`), tiap fakta diberi `"inferensi": true/false` dari `core.graph.adalah_inferensi`. Bisa dikerjakan sekarang, tidak menunggu siapa pun. |
| `/api/kueri` | JSON daftar kueri CQ yang tersedia (dari `sparql.semua_kueri()` yang diawali `cq/`): nama, pertanyaan (baris komentar pertama file `.rq`). |
| `/api/kueri/<nama>?inferensi=1&<variabel>=<Id>` | JSON hasil satu CQ: `kueri`, `inferensi`, `bindings`, `kolom`, `jumlah`, `baris`, `sparql` (teks `hasil.tampilan`). |
| `/api/bandingkan/<nama>?<variabel>=<Id>` | JSON perbandingan `sparql.bandingkan()`: `tanpa`, `dengan`, `hanya_inferensi`. |

Aturan keamanan (dicek saat review):
- `<nama>` hanya boleh nama yang ada di `sparql.semua_kueri()` dengan awalan `cq/`; selain itu 404 JSON.
- Nilai parameter: angka (`int(...)` dalam `try/except`) atau ID entitas lewat
  `helpers.entitas_dari_input(nilai)`; jika `None` → 400 JSON `{"galat": "..."}`. Nama parameter
  hanya huruf/angka/garis bawah. Tidak ada f-string untuk menyusun kueri.
- Galat apa pun dikembalikan sebagai JSON dengan status 4xx, bukan halaman 500.
- Setiap nilai IRI di JSON ditulis lengkap (`iri`) beserta `label` dari `helpers.label()`.

Selama kueri `cq/` milik Aldias belum masuk `main`, `/api/kueri` cukup mengembalikan daftar kosong;
jangan membuat salinan kueri CQ sendiri. Tes `tests/test_api.py` minimal: `/api` 200,
`/api/entitas/Tinutuan` berisi fakta dengan `inferensi: true`, nama kueri asing → 404,
ID tidak valid → 400, dan (jika `cq/` sudah ada) satu CQ mengembalikan JSON yang benar.

`docs/api/README.md`: tiap endpoint dengan contoh request (`curl` atau URL browser) dan potongan
respons. Gibran menyalinnya ke README utama saat finalisasi.

## Bagian 3: Pengujian dan screenshot (mulai Jum 4 Des)

1. Tarik `main` terbaru, jalankan aplikasi, kerjakan setiap baris `docs/uji/daftar_uji.md`, isi hasil nyata.
2. Screenshot setiap fitur ke `docs/screenshot/`, termasuk perbandingan tanpa vs dengan reasoning.
   Nama file: `01-beranda.png`, `02-resep-per-bahan.png`, … (lebar layar wajar, tanpa data pribadi).
3. Setiap kasus gagal → Issue "Temuan uji" ke pemilik file; setelah diperbaiki, uji ulang dan catat.
4. `docs/uji/ringkasan_uji.md`: jumlah kasus, lulus, gagal, daftar Issue dan statusnya.

## Bagian 4: Laporan dan PDF (Sen 7 Des)

Lengkapi semua `TODO` di `LAPORAN.md`, sisipkan screenshot dan diagram kelas, lalu ekspor menjadi
`docs/laporan/Laporan_Kelompok2.pdf` **maks. 10 halaman** (cara bebas: ekstensi Markdown PDF
di VS Code, Pandoc, atau salin ke Word/Google Docs lalu Save as PDF). Kirim draf ke grup paling
lambat Sen 7 Des siang agar anggota sempat mengoreksi bagiannya. Isi README akhir sama dengan
laporan; Gibran yang menyalinnya ke `README.md`.

## Kriteria selesai

- [ ] `LAPORAN.md` dan PDF ≤10 halaman memuat semua bab di Bagian 1, termasuk penggunaan alat AI
- [ ] Daftar uji mencakup semua route, hasil nyata terisi, temuan tercatat sebagai Issue
- [ ] Screenshot setiap fitur di `docs/screenshot/`
- [ ] `/api` dan endpoint JSON jalan, kartu muncul di halaman utama, `docs/api/README.md` ada
- [ ] `python -m pytest -q` lulus
- [ ] Siap menjelaskan aplikasi secara umum, alur pengujian, dan fitur API JSON saat presentasi

## Jadwal

| Kapan | Target |
|---|---|
| Sen 30 Nov (malam) | Setup, baca rancangan, mulai langkah 1 |
| s.d. Sel 1 Des | PR #1: kerangka laporan + draf daftar uji |
| s.d. Kam 3 Des | PR #2: API JSON |
| Jum 4 – Min 6 Des | Uji semua fitur, screenshot, Issue temuan, uji ulang |
| Sen 7 Des | Laporan PDF (draf ke grup siang hari) |
