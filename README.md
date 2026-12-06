# Kuliner Manado: Aplikasi Web Semantik

Proyek UAS mata kuliah **Semantic Web**, Program Studi Teknik Informatika, Universitas Sam Ratulangi, 2026. **Kelompok 2.**

Aplikasi ini memodelkan resep, bahan, teknik masak, dan daerah asal kuliner khas Manado sebagai
ontologi OWL. Reasoner OWL 2 RL menurunkan fakta baru dari aksioma ontologi, lalu hasil kueri
SPARQL ditampilkan lewat web, **berdampingan antara tanpa dan dengan reasoning**.

Contoh: di ontologi tidak pernah ditulis bahwa *Nasi jaha* mengandung kelapa. Yang ditulis hanya
"nasi jaha mengandung santan" dan "santan mengandung kelapa". Karena properti `mengandung` bersifat
**transitif**, reasoner menyimpulkan bahwa nasi jaha juga mengandung kelapa. Akibatnya, kueri
"resep apa saja yang memakai kelapa" menghasilkan **1 resep tanpa reasoning** dan **7 resep dengan
reasoning**.

## Alur kerja aplikasi

```
ontologi/model.py ──bangun.py──► data/kuliner_manado.owl   (RDF/XML, dibuka juga di Protégé)
                                          │
                                          ▼
                                 RDFLib: graf asli (693 triple)
                                          │  owlrl (OWL 2 RL), sekali saat start, di-cache
                                          ▼
                                 graf inferensi (1.972 triple)
                                          │
                 queries/**/*.rq ─────────┤  SPARQL: prepareQuery + initBindings
                                          ▼
                                 Flask: routes/*.py  ──►  templates/  ──►  browser
```

1. **Ontologi** ditulis sebagai data Python di `ontologi/model.py` (satu sumber kebenaran), lalu
   `python ontologi/bangun.py` menghasilkan `data/kuliner_manado.owl`. File OWL ini konsisten
   menurut reasoner HermiT di Protégé (bukti di [`docs/protege/`](docs/protege/)).
2. **Reasoning**: saat aplikasi dijalankan, `core/graph.py` memuat OWL dengan RDFLib, menjalankan
   reasoning OWL 2 RL dengan `owlrl`, dan menyimpan dua graf: **graf asli** dan **graf inferensi**.
   Setiap triple yang hanya ada di graf inferensi ditandai sebagai fakta hasil reasoning.
3. **SPARQL**: semua kueri berada di file `.rq` di folder `queries/`, tidak ada SPARQL di kode
   Python. `core/sparql.py` menjalankan kueri pada graf asli atau graf inferensi. Input dari
   pengguna dimasukkan lewat `prepareQuery` + `initBindings`, tidak disambung sebagai teks,
   sehingga aman dari injeksi SPARQL. Prefix `kuliner:` disuntikkan otomatis.
4. **Web**: setiap fitur adalah satu file di `routes/` yang terdaftar otomatis dan muncul sebagai
   kartu di halaman utama. Setiap halaman hasil menampilkan kueri SPARQL yang dijalankan.

## Ontologi

![Diagram kelas](docs/diagram/diagram_kelas.png)

| Komponen | Jumlah | Isi |
|---|---|---|
| Kelas | 19 | `ItemKuliner` (`Resep`, `Bahan`), `TeknikMasak`, `Daerah`, hierarki hingga 3 tingkat (`ItemKuliner > Bahan > BahanNabati > Sayuran`) |
| Object property | 8 | `mengandung`, `digunakanDalam`, `dimasakDengan`, `diterapkanPada`, `berasalDari`, `memilikiKulinerKhas`, `cocokDisajikanDengan`, `dapatDigantiDengan` |
| Datatype property | 5 | `nama`, `deskripsi`, `waktuMasakMenit`, `tingkatPedas` (0–5), `hargaPerkiraan` (Rp) |
| Individu | 78 | 23 resep, 41 bahan (7 bahan olahan), 9 teknik masak, 5 daerah |

Namespace: `http://kelompok-2.org/kulinermanado#` (prefix `kuliner:`).
Individu hanya diberi kelas paling spesifik, dan arah invers properti tidak ditulis, supaya efek
reasoning terlihat jelas.

### Aksioma dan fakta yang diturunkan reasoner

| Aksioma | Fakta yang ditulis | Fakta baru setelah reasoning |
|---|---|---|
| `rdfs:subClassOf` | `Tinutuan a MakananUtama` | `Tinutuan a Resep`, `Tinutuan a ItemKuliner` |
| `owl:TransitiveProperty` (`mengandung`) | `NasiJaha mengandung Santan`, `Santan mengandung Kelapa` | `NasiJaha mengandung Kelapa` |
| `owl:inverseOf` (`diterapkanPada` ↔ `dimasakDengan`) | `IkanBakarDabuDabu dimasakDengan Dibakar` | `Dibakar diterapkanPada IkanBakarDabuDabu` |
| transitif + invers (`digunakanDalam`) | `IkanBakarDabuDabu mengandung DabuDabu`, `DabuDabu mengandung CabaiRawit` | `CabaiRawit digunakanDalam IkanBakarDabuDabu` |
| `owl:SymmetricProperty` (`cocokDisajikanDengan`) | `Tinutuan cocokDisajikanDengan SambalRoa` | `SambalRoa cocokDisajikanDengan Tinutuan` |

### Linked Data

56 individu ditautkan ke item Wikidata dengan `rdfs:seeAlso` (semua QID diverifikasi) dan
ditampilkan di halaman detail entitas. `owl:sameAs` sengaja tidak dipakai: di OWL 2 RL, `sameAs`
menyalin semua fakta ke IRI Wikidata sehingga IRI itu ikut terhitung sebagai `Resep` dan hasil
kueri berlipat. Tes otomatis menjaga hal ini.

## Pertanyaan kompetensi

Delapan pertanyaan kompetensi dijawab oleh kueri di `queries/cq/`. Rincian lengkap (SPARQL,
parameter uji, hasil, dan aksioma penyebab perbedaan) ada di
[`docs/pertanyaan_kompetensi.md`](docs/pertanyaan_kompetensi.md).

| ID | Pertanyaan | Tanpa → dengan reasoning (contoh) | Teknik |
|---|---|---|---|
| CQ1 | Resep apa saja yang memakai bahan X? | Kelapa: 1 → 7 | transitif, property path |
| CQ2 | Bahan apa saja yang dibutuhkan resep Y? | Nasi jaha: 3 → 4 | transitif |
| CQ3 | Item apa saja yang termasuk kelas K? | BahanNabati: 0 → 28 | `rdfs:subClassOf` |
| CQ4 | Resep apa saja yang dimasak dengan teknik T? | Direbus: 0 → 7 | `owl:inverseOf` |
| CQ5 | Berapa jumlah resep di setiap kategori? | | COUNT + GROUP BY |
| CQ6 | Resep mana yang pedasnya ≥ P dan harganya ≤ H? | | FILTER |
| CQ7 | Kuliner khas apa saja dari daerah D? | Kota Manado: 0 → 12 | `owl:inverseOf` |
| CQ8 | Sajian apa yang cocok dipadukan dengan X? | | `owl:SymmetricProperty` |

## Fitur dan route

| Route | Fitur | Reasoning |
|---|---|---|
| `/` | Halaman utama: kartu semua fitur, dropdown diisi dari graf inferensi | |
| `/entitas/<id>` | Detail entitas: semua fakta keluar/masuk, fakta hasil inferensi ditandai, tautan Wikidata | dengan |
| `/resep-per-bahan?id=` | Resep yang memakai suatu bahan (CQ1) | tanpa |
| `/bahan-resep?id=` | Bahan yang tertulis langsung pada resep (CQ2) | tanpa |
| `/bahan-resep/inferensi?id=` | Bahan langsung + tidak langsung lewat bahan olahan (CQ2) | dengan |
| `/resep-per-teknik?id=` | Resep per teknik masak lewat properti invers (CQ4) | dengan |
| `/perbandingan` | Pilih CQ dan parameter, tampil dua kolom tanpa vs dengan reasoning, baris hasil inferensi diberi tanda, beserta aksioma penyebabnya | keduanya |
| `/cari` | Form tingkat pedas minimal dan harga maksimal (CQ6) | tanpa |
| `/graf` | Visualisasi graf entitas dan relasi (vis-network); warna tepi eksplisit berbeda dengan inferensi, bisa disembunyikan | keduanya |
| `/kualitas` | Lima pemeriksaan kualitas data (individu tanpa nama, resep tidak lengkap, pedas di luar 0–5, bahan tidak dipakai, resep tanpa bahan) | keduanya |
| `/validasi` | Validasi SHACL dengan pySHACL terhadap `shapes/kuliner_shapes.ttl` | tanpa |

Fitur pilihan yang diimplementasikan: **Linked Data (Wikidata)**, **visualisasi graf**, dan
**validasi SHACL**.

### Kualitas data

Pemeriksaan kualitas menemukan bahwa `SambalRoa` tidak dipakai oleh resep mana pun. Temuan dicatat
sebagai Issue #5, lalu ontologi diperbaiki (v1.1) dengan menambah resep `NasiGorengRoa`. Setelah
perbaikan, kelima pemeriksaan bersih. Rincian di [`docs/kualitas/README.md`](docs/kualitas/README.md).

## Cara menjalankan

Perlu Python 3.10 atau lebih baru.

```bash
pip install -r requirements.txt
python app.py
# buka http://127.0.0.1:5000
```

Reasoning dijalankan sekali saat aplikasi mulai (beberapa detik), lalu disimpan di memori.

Tes otomatis (134 tes: ontologi, kueri, semua route, perbandingan reasoning, kualitas, SHACL):

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Membangun ulang ontologi dan diagram kelas dari `ontologi/model.py`:

```bash
python ontologi/bangun.py      # -> data/kuliner_manado.owl
python ontologi/diagram.py     # -> docs/diagram/diagram_kelas.svg/.png
```

## Struktur repositori

| Path | Isi |
|---|---|
| `app.py`, `config.py` | Aplikasi Flask; konfigurasi namespace dan path |
| `core/` | `graph.py` (muat OWL, reasoning, cache), `sparql.py` (jalankan/bandingkan kueri), `helpers.py` |
| `ontologi/` | Model ontologi, pembangun file OWL, pembangkit diagram kelas |
| `data/kuliner_manado.owl` | Ontologi (RDF/XML) |
| `queries/` | Semua SPARQL: `cq/` (pertanyaan kompetensi), `kualitas/`, `inti/`, `web/` |
| `shapes/` | Shapes SHACL |
| `routes/` | Satu file per fitur, terdaftar otomatis |
| `templates/`, `static/` | Tampilan |
| `tests/` | Tes otomatis (dijalankan GitHub Actions setiap push) |
| `docs/` | Rancangan teknis, pertanyaan kompetensi, kualitas data, diagram kelas, screenshot Protégé |

## Anggota

| Nama | NIM | Tugas |
|---|---|---|
| M. Gibran Alkatiri | 220211060093 | Ketua, ontologi, inti aplikasi, Linked Data |
| Russell Imanuel Ruru | 220212060374 | Pengembang web, perbandingan reasoning, visualisasi graf |
| Aldias Rezky Kumayas | 220211060349 | Pertanyaan kompetensi & SPARQL, kualitas data, SHACL |
| Jenifa Vilia Ribka Maringka | 220211060138 | Dokumentasi dan laporan |

## Sumber dan atribusi

- Dikembangkan dari starter project **starter_project_semanticweb_ontology** oleh
  Dirko G. S. Ruindungan, S.T., M.Eng. (<https://github.com/dirkor/starter_project_semanticweb_ontology>).
- Pustaka: Flask, RDFLib, OWL-RL (owlrl), pySHACL, vis-network.
- Penggunaan alat bantu AI dicatat di laporan sesuai kebijakan mata kuliah.
