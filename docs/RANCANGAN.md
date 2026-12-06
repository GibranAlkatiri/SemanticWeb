# Rancangan Teknis: Aplikasi Web Semantik Kuliner Manado

Kelompok 2, Semantic Web, Teknik Informatika UNSRAT 2026.
Dokumen ini merinci skema ontologi, pertanyaan kompetensi, route, dan arsitektur kode.
Gambaran umum dan cara menjalankan ada di [`README.md`](../README.md).

## 1. Ringkasan keputusan

| Butir | Keputusan |
|---|---|
| Domain | Kuliner Manado (baris ke-2 tabel tema domain, sesuai nomor kelompok) |
| Namespace | `http://kelompok-2.org/kulinermanado#`, diatur di `config.py` |
| Prefix | `kuliner:` (disuntikkan otomatis ke semua kueri) |
| Dasar | Starter project `dirkor/starter_project_semanticweb_ontology` (riwayat commit starter dipertahankan) |
| Alur | OWL (Protégé, RDF/XML) → RDFLib → owlrl OWL 2 RL → SPARQL → Flask |
| Linked Data | `rdfs:seeAlso` ke Wikidata (bukan `owl:sameAs`, lihat 2.6) |
| Fitur pilihan | Tautan Linked Data (Wikidata) · Visualisasi graf (vis-network) · Validasi SHACL (pySHACL) |
| Tampilan | CSS starter, dirapikan seperlunya, tanpa framework |

## 2. Skema ontologi

Sumber tunggal: `ontologi/model.py` → `python ontologi/bangun.py` → `data/kuliner_manado.owl`.

### 2.1 Kelas (19) dan hierarki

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

### 2.2 Object property (8)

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

### 2.3 Datatype property (5)

| Properti | Domain | Range | Keterangan |
|---|---|---|---|
| `nama` | owl:Thing | xsd:string | Nama tampilan, **wajib** untuk semua individu |
| `deskripsi` | Resep | xsd:string | Keterangan singkat |
| `waktuMasakMenit` | Resep | xsd:integer | Lama memasak (menit) |
| `tingkatPedas` | Resep | xsd:integer | Skala 0–5 |
| `hargaPerkiraan` | Resep | xsd:integer | Rupiah per porsi |

### 2.4 Individu (78 pada v1.1)

23 resep (11 makanan utama, 7 kudapan, 3 minuman, 2 hidangan pendamping), 41 bahan
(7 di antaranya bahan olahan), 9 teknik masak, 5 daerah (4 kota, 1 kabupaten).
Konvensi: individu hanya diberi **kelas paling
spesifik**, dan properti invers **tidak ditulis**, supaya reasoning terlihat jelas.

### 2.5 Aksioma dan inferensi yang diharapkan (sudah diuji)

| Aksioma | Contoh fakta eksplisit | Fakta baru setelah reasoning |
|---|---|---|
| `rdfs:subClassOf` | `Tinutuan a MakananUtama` | `Tinutuan a Resep`, `a ItemKuliner` |
| `mengandung` transitif | `NasiJaha mengandung Santan`, `Santan mengandung Kelapa` | `NasiJaha mengandung Kelapa` |
| `owl:inverseOf` | `IkanBakarDabuDabu dimasakDengan Dibakar` | `Dibakar diterapkanPada IkanBakarDabuDabu` |
| transitif + invers | `IkanBakarDabuDabu mengandung DabuDabu`, `DabuDabu mengandung CabaiRawit` | `CabaiRawit digunakanDalam IkanBakarDabuDabu` |
| Symmetric | `Tinutuan cocokDisajikanDengan SambalRoa` | `SambalRoa cocokDisajikanDengan Tinutuan` |

Angka v1.1: 693 triple eksplisit → 1.972 triple setelah reasoning. Contoh perbedaan (CQ1): "resep yang memakai kelapa" tanpa
reasoning hanya 1 (Klappertaart), dengan reasoning 7 resep; "resep yang memakai ikan
cakalang" 1 → 5; "resep yang memakai ikan roa" 0 → 1 (lewat `IkanRoaAsap`).

### 2.6 Linked Data dan diagram kelas

- 56 individu punya `rdfs:seeAlso` ke item Wikidata (`ontologi/model.py`, `SEE_ALSO`),
  semua QID diverifikasi lewat API Wikidata. Ditampilkan di `/entitas/<id>`.
- **Kenapa bukan `owl:sameAs`:** di OWL 2 RL, `owl:sameAs` memicu aturan `eq-rep`
  yang menyalin semua fakta individu ke IRI Wikidata. IRI Wikidata ikut bertipe
  `Resep`, sehingga hasil kueri dengan reasoning berlipat (diuji: 15 resep menjadi 16).
  Tes `test_linked_data_seealso_tidak_mencemari_reasoning` menjaga hal ini.
- Diagram kelas: `docs/diagram/diagram_kelas.svg` (+ `.png` untuk laporan), dibangkitkan
  dari model dengan `python ontologi/diagram.py`; tes memastikan diagram tidak usang.

## 3. Pertanyaan kompetensi

Setiap CQ adalah satu file `.rq`. Variabel binding diisi aplikasi lewat `initBindings`.
Hasil lengkap tanpa vs dengan reasoning: [`pertanyaan_kompetensi.md`](pertanyaan_kompetensi.md).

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

Pemeriksaan kualitas data (`queries/kualitas/`): individu tanpa `nama`,
resep tanpa harga/waktu/tingkat pedas, `tingkatPedas` di luar 0–5, bahan yang
tidak pernah dipakai, resep tanpa bahan.

## 4. Route

Starter project punya 4 route; aplikasi akhir punya 11 route halaman.
**Baru** = tidak ada padanannya di starter.

| Route | File | Isi | Jenis |
|---|---|---|---|
| `/` | `routes/utama.py` | Halaman utama, dropdown dari graf inferensi | adaptasi |
| `/entitas/<id>`, `/jelajah` | `routes/utama.py` | Detail entitas, fakta inferensi ditandai, tautan Wikidata | **baru** + fitur pilihan |
| `/resep-per-bahan` | `routes/web_resep.py` | CQ1 tanpa reasoning (padanan `/lecturer`) | adaptasi |
| `/bahan-resep` | `routes/web_resep.py` | CQ2 tanpa reasoning (padanan `/prerequisite`) | adaptasi |
| `/bahan-resep/inferensi` | `routes/web_resep.py` | CQ2 dengan reasoning (padanan `/inferred_prerequisite`) | adaptasi |
| `/resep-per-teknik` | `routes/web_resep.py` | CQ4 (padanan `/semester`) | adaptasi |
| `/perbandingan` | `routes/web_perbandingan.py` | Pilih CQ + parameter → tabel tanpa vs dengan reasoning + aksioma penyebab | **baru** (wajib) |
| `/cari` | `routes/web_cari.py` | Form filter pedas & harga (CQ6) | **baru** |
| `/graf` | `routes/web_graf.py` | Visualisasi graf, warna eksplisit vs inferensi | **baru** + fitur pilihan |
| `/kualitas` | `routes/kualitas.py` | Hasil semua kueri pemeriksaan kualitas | **baru** |
| `/validasi` | `routes/kualitas_shacl.py` | Laporan validasi SHACL | **baru** + fitur pilihan |

## 5. Arsitektur kode

```
app.py                  create_app(): daftarkan route otomatis, hangatkan cache reasoning
config.py               path ontologi, NAMESPACE, PREFIX (satu-satunya tempat namespace)
core/graph.py           graf_asli(), graf_inferensi() (di-cache), triple_inferensi()
core/sparql.py          jalankan(nama, inferensi, **bindings), bandingkan(...)  ← prepareQuery + initBindings
core/helpers.py         label(), entitas_dari_input(), daftar_individu() untuk dropdown
routes/__init__.py      auto-discovery Blueprint + FITUR (kartu halaman utama)
routes/<area>_*.py      satu file per fitur
queries/<area>/*.rq     semua SPARQL ada di sini, tanpa PREFIX domain
templates/base.html     kerangka; templates/_macros.html: tabel, kotak_kueri, lencana
ontologi/model.py       sumber data ontologi → ontologi/bangun.py → data/kuliner_manado.owl
tests/                  tes otomatis (dijalankan GitHub Actions setiap push)
```

Prinsip rancangan:
1. **Satu fitur, satu file.** Menambah fitur = menambah file baru di `routes/` (terdaftar otomatis,
   kartu halaman utama dari `FITUR`), tanpa mengubah file inti.
2. **SPARQL hanya di file `.rq`.** Tidak ada teks kueri di Python; input pengguna masuk lewat
   `initBindings`, tidak pernah disambung sebagai teks (dicek oleh tes).
3. **Graf inferensi dibangun sekali dan di-cache**, tidak pernah diubah oleh route.
4. **Tes otomatis** memeriksa ontologi, setiap kueri, setiap route (tanpa error 500), perbedaan
   tanpa/dengan reasoning, sinkronnya diagram kelas, dan validasi SHACL.

## 6. Riwayat versi ontologi

| Versi | Perubahan |
|---|---|
| v0.1 | 18 kelas, 8 object property, 5 datatype property, 62 individu |
| v1.0 | +1 kelas (`HidanganPendamping`), +15 individu, `SambalRoa` mengandung `IkanRoaAsap`, Linked Data `rdfs:seeAlso` ke Wikidata, diagram kelas dibangkitkan dari model |
| v1.1 | +1 resep `NasiGorengRoa` (memakai `SambalRoa`) sebagai perbaikan temuan kualitas data Q4 (Issue #5); tidak ada nama yang berubah |
