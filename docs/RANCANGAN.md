# Rancangan Proyek: Aplikasi Web Semantik Kuliner Manado

Kelompok 2, Semantic Web, Teknik Informatika UNSRAT 2026.
Dokumen ini adalah **kontrak kerja** tim: nama kelas, properti, kueri, route, dan
pembagian file di sini menjadi acuan semua anggota. Perubahan rancangan diputuskan
ketua lalu dicatat di bagian [Riwayat keputusan](#9-riwayat-keputusan).

## 1. Ringkasan keputusan

| Butir | Keputusan |
|---|---|
| Domain | Kuliner Manado (baris ke-2 tabel tema domain, sesuai nomor kelompok) |
| Namespace | `http://kelompok-2.org/kulinermanado#`, diatur di `config.py` |
| Prefix | `kuliner:` (disuntikkan otomatis ke semua kueri) |
| Dasar | Fork `dirkor/starter_project_semanticweb_ontology` (riwayat commit starter dipertahankan) |
| Alur | OWL (Protégé, RDF/XML) → RDFLib → owlrl OWL 2 RL → SPARQL → Flask |
| Linked Data | `rdfs:seeAlso` ke Wikidata (bukan `owl:sameAs`, lihat 3.6) |
| Fitur pilihan | Gibran: Tautan Linked Data · Russell: Visualisasi graf · Aldias: Validasi SHACL · Jenifa: API JSON |
| Tampilan | CSS starter, dirapikan seperlunya, tanpa framework |

## 2. Tim dan peran

| Anggota | NIM | Peran | Luaran yang dipegang | Fitur pilihan |
|---|---|---|---|---|
| M. Gibran Alkatiri | 220211060093 | Ketua/integrator + Ontology engineer | Repositori, inti aplikasi, ontologi `.owl`, diagram kelas, README, video demo | Tautan Linked Data (Wikidata) |
| Russell Imanuel Ruru | 220212060374 | Pengembang web | Route fitur, halaman perbandingan reasoning, template & static fitur | Visualisasi graf (vis-network) |
| Aldias Rezky Kumayas | 220211060349 | SPARQL & data | Pertanyaan kompetensi + kueri, pemeriksaan kualitas data | Validasi SHACL (pySHACL) |
| Jenifa Vilia Ribka Maringka | 220211060138 | Dokumentasi & QA | Daftar uji, screenshot, laporan PDF, dokumentasi API | API JSON |

Brief rinci: [`docs/tugas/russell.md`](tugas/russell.md), [`docs/tugas/aldias.md`](tugas/aldias.md),
[`docs/tugas/jenifa.md`](tugas/jenifa.md), [`docs/tugas/gibran.md`](tugas/gibran.md).

## 3. Skema ontologi

Sumber tunggal: `ontologi/model.py` → `python ontologi/bangun.py` → `data/kuliner_manado.owl`.

### 3.1 Kelas (19) dan hierarki

```
ItemKuliner
├── Resep
│   ├── MakananUtama
│   ├── Kudapan
│   ├── Minuman
│   └── HidanganPendamping   (tumisan/sayur pendamping, v1)
└── Bahan
    ├── BahanNabati
    │   ├── Sayuran
    │   ├── Rempah
    │   └── BahanPokok
    ├── BahanHewani
    │   ├── Ikan
    │   └── Unggas
    └── BahanOlahan          (sambal, bumbu dasar, ikan asap, santan)
TeknikMasak
Daerah
├── Kota
└── Kabupaten
```

Hierarki terdalam 3 tingkat (`ItemKuliner > Bahan > BahanNabati > Sayuran`).

### 3.2 Object property (8)

| Properti | Domain → Range | Karakteristik | Keterangan |
|---|---|---|---|
| `mengandung` | ItemKuliner → Bahan | **Transitive** | Resep/bahan olahan tersusun dari bahan |
| `digunakanDalam` | Bahan → ItemKuliner | **inverseOf** `mengandung` | Hanya hasil inferensi |
| `dimasakDengan` | Resep → TeknikMasak | | Teknik masak utama |
| `diterapkanPada` | TeknikMasak → Resep | **inverseOf** `dimasakDengan` | Hanya hasil inferensi |
| `berasalDari` | Resep → Daerah | | Daerah asal |
| `memilikiKulinerKhas` | Daerah → Resep | **inverseOf** `berasalDari` | Hanya hasil inferensi |
| `cocokDisajikanDengan` | ItemKuliner → ItemKuliner | Symmetric | Pasangan sajian |
| `dapatDigantiDengan` | Bahan → Bahan | Symmetric | Bahan pengganti |

### 3.3 Datatype property (5)

| Properti | Domain | Range | Keterangan |
|---|---|---|---|
| `nama` | owl:Thing | xsd:string | Nama tampilan, **wajib** untuk semua individu |
| `deskripsi` | Resep | xsd:string | Keterangan singkat |
| `waktuMasakMenit` | Resep | xsd:integer | Lama memasak (menit) |
| `tingkatPedas` | Resep | xsd:integer | Skala 0–5 |
| `hargaPerkiraan` | Resep | xsd:integer | Rupiah per porsi |

### 3.4 Individu (78 pada v1.1)

23 resep (11 makanan utama, 7 kudapan, 3 minuman, 2 hidangan pendamping), 41 bahan
(7 di antaranya bahan olahan), 9 teknik masak, 5 daerah (4 kota, 1 kabupaten).
v1.0 hanya **menambah** individu dan fakta; tidak ada nama kelas, properti, atau
individu v0.1 yang diganti. Satu-satunya fakta yang diubah: `SambalRoa` sekarang
mengandung `IkanRoaAsap` (yang mengandung `IkanRoa`), sehingga rantai transitifnya
lebih panjang. Konvensi: individu hanya diberi **kelas paling
spesifik**, dan properti invers **tidak ditulis**, supaya reasoning terlihat jelas.

### 3.5 Aksioma dan inferensi yang diharapkan (sudah diuji)

| Aksioma | Contoh fakta eksplisit | Fakta baru setelah reasoning |
|---|---|---|
| `rdfs:subClassOf` | `Tinutuan a MakananUtama` | `Tinutuan a Resep`, `a ItemKuliner` |
| `mengandung` transitif | `NasiJaha mengandung Santan`, `Santan mengandung Kelapa` | `NasiJaha mengandung Kelapa` |
| `owl:inverseOf` | `IkanBakarDabuDabu dimasakDengan Dibakar` | `Dibakar diterapkanPada IkanBakarDabuDabu` |
| transitif + invers | `IkanBakarDabuDabu mengandung DabuDabu`, `DabuDabu mengandung CabaiRawit` | `CabaiRawit digunakanDalam IkanBakarDabuDabu` |
| Symmetric | `Tinutuan cocokDisajikanDengan SambalRoa` | `SambalRoa cocokDisajikanDengan Tinutuan` |

Angka v1.0: 680 triple eksplisit → 1.939 triple setelah reasoning (420 inferensi
bermakna untuk domain). Contoh perbedaan (CQ1): "resep yang memakai kelapa" tanpa
reasoning hanya 1 (Klappertaart), dengan reasoning 7 resep; "resep yang memakai ikan
cakalang" 1 → 5; "resep yang memakai ikan roa" 0 → 1 (lewat `IkanRoaAsap`).

### 3.6 Linked Data dan diagram kelas

- 56 individu punya `rdfs:seeAlso` ke item Wikidata (`ontologi/model.py`, `SEE_ALSO`),
  semua QID diverifikasi lewat API Wikidata pada 30 Nov. Ditampilkan di `/entitas/<id>`.
- **Kenapa bukan `owl:sameAs`:** di OWL 2 RL, `owl:sameAs` memicu aturan `eq-rep`
  yang menyalin semua fakta individu ke IRI Wikidata. IRI Wikidata ikut bertipe
  `Resep`, sehingga hasil kueri dengan reasoning berlipat (diuji: 15 resep menjadi 16).
  Tes `test_linked_data_seealso_tidak_mencemari_reasoning` menjaga hal ini.
- Diagram kelas: `docs/diagram/diagram_kelas.svg` (+ `.png` untuk laporan), dibangkitkan
  dari model dengan `python ontologi/diagram.py`; tes memastikan diagram tidak usang.

## 4. Pertanyaan kompetensi (draf, difinalkan Aldias)

Kontrak untuk Russell: **nama file, nama variabel binding, dan kolom hasil**
tidak boleh berubah tanpa memberi tahu Russell. Isi SPARQL ditulis Aldias.

| ID | Pertanyaan | File `queries/cq/` | Binding (input) | Kolom hasil | Pembeda / teknik |
|---|---|---|---|---|---|
| CQ1 | Resep apa saja yang memakai bahan X (termasuk lewat bahan olahan)? | `cq01_resep_per_bahan.rq` | `?bahan` | `?resep` | transitif + subClassOf (**beda**) |
| CQ2 | Bahan apa saja yang dibutuhkan resep Y, langsung maupun tidak langsung? | `cq02_bahan_per_resep.rq` | `?resep` | `?bahan` | transitif (**beda**) |
| CQ3 | Item apa saja yang termasuk kelas K (mis. BahanNabati)? | `cq03_anggota_kelas.rq` | `?kelas` | `?item` | subClassOf (**beda**) |
| CQ4 | Resep apa saja yang dimasak dengan teknik T? | `cq04_resep_per_teknik.rq` | `?teknik` | `?resep` | inverse `diterapkanPada` (**beda**) |
| CQ5 | Berapa jumlah resep di setiap kategori? | `cq05_jumlah_per_kategori.rq` | – | `?kategori ?jumlah` | COUNT + GROUP BY |
| CQ6 | Resep mana yang tingkat pedasnya ≥ P dan harganya ≤ H? | `cq06_cari_resep.rq` | `?minPedas ?maksHarga` | `?resep ?pedas ?harga` | FILTER |
| CQ7 | Kuliner khas apa saja dari daerah D? | `cq07_kuliner_per_daerah.rq` | `?daerah` | `?resep` | inverse `memilikiKulinerKhas` (**beda**) |
| CQ8 | Sajian apa yang cocok dipadukan dengan X? | `cq08_pasangan_sajian.rq` | `?item` | `?pasangan` | Symmetric (**beda**) |

Pemeriksaan kualitas data (`queries/kualitas/`, Aldias): individu tanpa `nama`,
resep tanpa harga/waktu/tingkat pedas, `tingkatPedas` di luar 0–5, bahan yang
tidak pernah dipakai, resep tanpa bahan.

## 5. Rencana route

Starter project punya 4 route; aplikasi akhir menargetkan 11 route halaman ditambah 5 endpoint API.
**Baru** = tidak ada padanannya di starter.

| Route | Pemilik | File | Isi | Jenis |
|---|---|---|---|---|
| `/` | Gibran | `routes/utama.py` | Halaman utama, dropdown dari graf inferensi | adaptasi |
| `/entitas/<id>`, `/jelajah` | Gibran | `routes/utama.py` | Detail entitas, fakta inferensi ditandai, tautan Wikidata | **baru** + fitur pilihan |
| `/resep-per-bahan` | Russell | `routes/web_resep.py` | CQ1 tanpa reasoning (padanan `/lecturer`) | adaptasi |
| `/bahan-resep` | Russell | `routes/web_resep.py` | CQ2 tanpa reasoning (padanan `/prerequisite`) | adaptasi |
| `/bahan-resep/inferensi` | Russell | `routes/web_resep.py` | CQ2 dengan reasoning (padanan `/inferred_prerequisite`) | adaptasi |
| `/resep-per-teknik` | Russell | `routes/web_resep.py` | CQ4 (padanan `/semester`) | adaptasi |
| `/perbandingan` | Russell | `routes/web_perbandingan.py` | Pilih CQ + parameter → tabel tanpa vs dengan reasoning + aksioma penyebab | **baru** (wajib) |
| `/cari` | Russell | `routes/web_cari.py` | Form filter pedas & harga (CQ6) | **baru** |
| `/graf` | Russell | `routes/web_graf.py` | Visualisasi graf, warna eksplisit vs inferensi | **baru** + fitur pilihan |
| `/kualitas` | Aldias | `routes/kualitas.py` | Hasil semua kueri pemeriksaan kualitas | **baru** |
| `/validasi` | Aldias | `routes/kualitas_shacl.py` | Laporan validasi SHACL | **baru** + fitur pilihan |
| `/api` | Jenifa | `routes/api.py` | Dokumentasi API (HTML) + contoh request | **baru** + fitur pilihan |
| `/api/entitas/<id>`, `/api/kueri`, `/api/kueri/<cq>`, `/api/bandingkan/<cq>` | Jenifa | `routes/api.py` | Hasil kueri/perbandingan sebagai JSON | **baru** + fitur pilihan |

## 6. Arsitektur kode

```
app.py                  create_app(): daftarkan route otomatis, hangatkan cache reasoning
config.py               path ontologi, NAMESPACE, PREFIX (satu-satunya tempat namespace)
core/graph.py           graf_asli(), graf_inferensi() (di-cache), triple_inferensi()
core/sparql.py          jalankan(nama, inferensi, **bindings), bandingkan(...)  ← prepareQuery + initBindings
core/helpers.py         label(), entitas_dari_input(), daftar_individu() untuk dropdown
routes/__init__.py      auto-discovery Blueprint + FITUR (kartu halaman utama)
routes/<area>_*.py      satu file per fitur, satu pemilik per file
queries/<area>/*.rq     semua SPARQL ada di sini, tanpa PREFIX domain
templates/base.html     kerangka; templates/_macros.html: tabel, kotak_kueri, lencana
ontologi/model.py       sumber data ontologi → ontologi/bangun.py → data/kuliner_manado.owl
tests/                  tes otomatis spesifikasi A & C (dijalankan CI di setiap PR)
```

Prinsip anti-bentrok saat merge:
1. **Satu file, satu pemilik.** Menambah fitur = menambah file baru, bukan
   mengedit file bersama (route terdaftar otomatis, kartu halaman utama dari `FITUR`).
2. **Kontrak tertulis** (bagian 4 dan 5): nama file kueri, variabel, dan route disepakati di sini.
3. **Pagar otomatis**: CI menjalankan tes dan cek kepemilikan file di setiap PR;
   `main` diproteksi; semua PR ditinjau ketua (CODEOWNERS).
4. **Pagar untuk AI**: `AGENTS.md` (+ `CLAUDE.md`, `GEMINI.md`,
   `.github/copilot-instructions.md`) memuat aturan yang otomatis dibaca alat AI anggota.

## 7. Alur Git

```
main (diproteksi; hanya lewat PR, CI hijau, ditinjau ketua)
 ├── gibran/ontologi, gibran/inti, gibran/linked-data
 ├── russell/route-resep, russell/perbandingan, russell/graf, ...
 ├── aldias/cq-1, aldias/cq-2, aldias/kualitas, aldias/shacl, ...
 └── jenifa/kerangka, jenifa/api, jenifa/uji, jenifa/laporan
```

1. `git switch main && git pull` → `git switch -c <nama>/<topik>`
2. Kerjakan, `python -m pytest -q`, commit kecil-kecil dengan pesan jelas.
3. `git push -u origin <nama>/<topik>` → buka PR ke `main`, isi template.
4. Ketua meninjau dan merge. Branch dihapus setelah merge.

## 8. Jadwal (target internal, lebih cepat dari batas dosen)

| Tanggal | Gibran | Russell | Aldias | Jenifa |
|---|---|---|---|---|
| Sab 28 Nov | Rancangan + landasan repo ✅ | – | – | – |
| Min 29 Nov | Ontologi v1 lengkap (Protégé, diagram kelas, Wikidata) | Baca brief, setup, coba aplikasi | Baca brief, setup, mulai CQ1–CQ4 | – |
| Sen 30 Nov – Sel 1 Des | Review PR, inti | Route resep (4 route) | CQ1–CQ8 selesai + `docs/pertanyaan_kompetensi.md` | Bergabung 30 Nov: setup, kerangka laporan + draf daftar uji |
| **Sel 1 Des** | **Checkpoint 1**: ontologi lengkap + 6 kueri jalan | | | |
| Rab 2 – Jum 4 Des | Integrasi, linked data | Perbandingan, cari, graf | Kualitas data, SHACL | API JSON (s.d. Kam 3 Des) |
| **Jum 4 Des** | **Checkpoint 2**: semua route jalan tanpa error | | | |
| Sab 5 – Min 6 Des | Perbaikan data dari temuan QA | Perbaikan UI dari temuan QA | Perbaikan kueri dari temuan QA | Uji semua fitur, screenshot, Issue temuan |
| Sen 7 Des | README final, video demo | Bantu demo | Koreksi bagian CQ & kualitas di laporan | Laporan PDF (draf ke grup siang) |
| Sel 8 Des 21.00 | **Code freeze** | | | |
| Rab 9 Des | Kumpul 09.00 WITA · presentasi 16.00 WITA (semua anggota siap menjelaskan fiturnya) | | | |

## 9. Riwayat keputusan

| Tanggal | Keputusan |
|---|---|
| 28 Nov 2026 | Domain Kuliner Manado; 1 fitur pilihan per orang; peran seperti bagian 2; tampilan CSS starter |
| 28 Nov 2026 | Namespace final `http://kelompok-2.org/kulinermanado#` (OWL dibangun ulang) |
| 30 Nov 2026 | Ontologi v1.0: +1 kelas (`HidanganPendamping`), +15 individu, Linked Data memakai `rdfs:seeAlso` (bukan `owl:sameAs`), diagram kelas dibangkitkan dari model. Nama lama tidak berubah. |
| 30 Nov 2026 | Anggota ke-4 Jenifa Vilia Ribka Maringka (220211060138) memegang Dokumentasi & QA (dipisah dari Aldias) + fitur pilihan API JSON. Kontrak CQ, route Russell, dan langkah 1–4 Aldias tidak berubah. |
| 5 Des 2026 | PR #1 Aldias (CQ1–CQ4) di-merge. Percepatan: langkah 2–4 Aldias diselesaikan Sab 5 Des (PR berikutnya boleh dibuka tanpa menunggu merge, lihat kotak PERCEPATAN di `docs/tugas/aldias.md`). Russell beralih ke `queries/cq/` (langkah 5 briefnya). |
| 5 Des 2026 | Ontologi v1.1: +1 resep `NasiGorengRoa` (memakai `SambalRoa`) sebagai perbaikan temuan kualitas Q4 dari Aldias (Issue #5). Hanya menambah 13 triple, tidak ada nama yang berubah; angka di `tests/test_cq_lengkap.py` dan `docs/pertanyaan_kompetensi.md` disesuaikan. |
| 7 Des 2026 | PR #6 Russell (route 1–4, memakai `queries/cq/`) di-merge. PR #7 (`/perbandingan`) juga di-merge. Sisa pekerjaan Russell (`/cari` yang sudah ada di `russell/cari` + `/graf`) digabung dalam satu PR final dari branch `russell/final` paling lambat Sel 8 Des 12.00 WITA (kotak PR FINAL di `docs/tugas/russell.md`, pengecualian di AGENTS.md 0.3). |
