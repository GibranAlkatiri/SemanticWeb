# Perpustakaan: Aplikasi Web Semantik

Proyek UAS mata kuliah **Semantic Web**, Program Studi Teknik Informatika, Universitas Sam Ratulangi, 2026. **Kelompok 3.**

| Luaran | Tautan |
|---|---|
| Video demo (4 menit 9 detik) | [Tonton di bawah](#video-demo) · [file MP4](docs/video/Video_Demo_Kelompok3_Perpustakaan.mp4) |
| Laporan (PDF, 10 halaman) | [Buka laporan](docs/laporan/Laporan_Kelompok3_Perpustakaan.pdf) |
| Ontologi (Protégé, RDF/XML) | [`data/perpustakaan.owl`](data/perpustakaan.owl) · [diagram kelas](docs/diagram/diagram_kelas.png) |
| Pertanyaan kompetensi (10 CQ, hasil tanpa vs dengan reasoning) | [`docs/pertanyaan_kompetensi.md`](docs/pertanyaan_kompetensi.md) |
| Pemeriksaan kualitas data | [`docs/kualitas/README.md`](docs/kualitas/README.md) |
| Screenshot setiap fitur | [`docs/screenshot/`](docs/screenshot/) |

## Video demo

https://github.com/user-attachments/assets/89b6d981-a770-4b9b-9f35-02611540c547

Video menjalankan aplikasi dan menunjukkan inferensi: aksioma ontologi, fakta eksplisit vs
inferensi di halaman detail, perbandingan tanpa vs dengan reasoning (CQ1: 1 → 3, CQ8: 0 → 3),
kueri berparameter, visualisasi graf, kualitas data, dan validasi SHACL. Jika pemutar tidak
tampil, buka [file MP4](docs/video/Video_Demo_Kelompok3_Perpustakaan.mp4).

## Ringkasan proyek

Aplikasi ini memodelkan koleksi perpustakaan, yaitu buku, penulis, penerbit, seri buku, anggota,
dan peminjaman, sebagai ontologi OWL. Reasoner OWL 2 RL menurunkan fakta baru dari aksioma ontologi,
lalu hasil kueri SPARQL ditampilkan lewat web, **berdampingan antara tanpa dan dengan reasoning**.

Contoh: di ontologi setiap buku dalam seri hanya menyebut pendahulu langsungnya, misalnya "Edensor
lanjutan dari Sang Pemimpi" dan "Sang Pemimpi lanjutan dari Laskar Pelangi". Karena `lanjutanDari`
bersifat **transitif** dan punya **invers** `dilanjutkanOleh`, reasoner menyimpulkan bahwa Edensor
juga lanjutan dari Laskar Pelangi dan dilanjutkan oleh Maryamah Karpov. Akibatnya kueri "buku apa
saja yang satu seri dengan Edensor" menghasilkan **1 buku tanpa reasoning** dan **3 buku dengan
reasoning**.

> **Catatan migrasi domain.** Versi awal repositori ini memakai domain Kuliner Manado. Itu
> kekeliruan kami: domain Kuliner Manado milik Kelompok 2, sedangkan domain Kelompok 3 adalah
> **Perpustakaan**. Sebelum pengumpulan, seluruh ontologi, data, kueri SPARQL, route, tes, dan
> dokumen sudah diganti ke domain Perpustakaan dalam satu commit. Kerangka aplikasi (alur OWL →
> RDFLib → owlrl → SPARQL → Flask, cache reasoning, kueri berparameter, auto-registrasi route)
> tetap sama. Riwayat lengkapnya tetap terlihat di Git.

## Alur kerja aplikasi

```
ontologi/model.py ──bangun.py──► data/perpustakaan.owl   (RDF/XML, dapat dibuka di Protégé)
                                          │
                                          ▼
                                 RDFLib: graf asli (698 triple)
                                          │  owlrl (OWL 2 RL), sekali saat start, di-cache
                                          ▼
                                 graf inferensi (1.923 triple)
                                          │
                 queries/**/*.rq ─────────┤  SPARQL: prepareQuery + initBindings
                                          ▼
                                 Flask: routes/*.py  ──►  templates/  ──►  browser
```

1. **Ontologi** ditulis sebagai data Python di `ontologi/model.py` (satu sumber kebenaran), lalu
   `python ontologi/bangun.py` menghasilkan `data/perpustakaan.owl`. File OWL ini konsisten
   menurut reasoner HermiT bawaan Protégé (bukti di [`docs/protege/`](docs/protege/)).
2. **Reasoning**: saat aplikasi dijalankan, `core/graph.py` memuat OWL dengan RDFLib, menjalankan
   reasoning OWL 2 RL dengan `owlrl`, dan menyimpan dua graf: **graf asli** dan **graf inferensi**.
   Setiap triple yang hanya ada di graf inferensi ditandai sebagai fakta hasil reasoning.
3. **SPARQL**: semua kueri berada di file `.rq` di folder `queries/`, tidak ada SPARQL di kode
   Python. `core/sparql.py` menjalankan kueri pada graf asli atau graf inferensi. Input dari
   pengguna dimasukkan lewat `prepareQuery` + `initBindings`, tidak disambung sebagai teks,
   sehingga aman dari injeksi SPARQL. Prefix `pustaka:` disuntikkan otomatis.
4. **Web**: setiap fitur adalah satu file di `routes/` yang terdaftar otomatis dan muncul sebagai
   kartu di halaman utama. Setiap halaman hasil menampilkan kueri SPARQL yang dijalankan.

## Ontologi

![Diagram kelas](docs/diagram/diagram_kelas.png)

| Komponen | Jumlah | Isi |
|---|---|---|
| Kelas | 14 | `Buku` (`BukuFiksi` > `Novel`, `KumpulanCerpen`; `BukuNonFiksi` > `BukuTeks`, `BukuReferensi`), `Orang` (`Penulis`, `Anggota` > `AnggotaMahasiswa`, `AnggotaDosen`), `Penerbit`, `Peminjaman`; hierarki 3 tingkat |
| Object property | 12 | `ditulisOleh`/`menulis`, `diterbitkanOleh`/`menerbitkan`, `lanjutanDari`/`dilanjutkanOleh`, `berkaitanDengan`, `peminjam`/`melakukanPeminjaman`, `bukuDipinjam`, `pernahMeminjam`/`dipinjamOleh` |
| Datatype property | 9 | `nama`, `deskripsi`, `tahunTerbit`, `jumlahHalaman`, `jumlahEksemplar`, `nomorAnggota`, `tanggalPinjam`, `batasKembali`, `tanggalKembali` (`xsd:dateTime`) |
| Individu | 76 | 24 buku, 21 penulis, 8 penerbit, 8 anggota, 15 peminjaman |

Namespace: `http://kelompok-3.org/perpustakaan#` (prefix `pustaka:`).
Individu hanya diberi kelas paling spesifik, dan arah invers properti tidak ditulis, supaya efek
reasoning terlihat jelas.

### Aksioma dan fakta yang diturunkan reasoner

| Aksioma | Fakta yang ditulis | Fakta baru setelah reasoning |
|---|---|---|
| `rdfs:subClassOf` | `LaskarPelangi a Novel` | `LaskarPelangi a BukuFiksi`, `LaskarPelangi a Buku` |
| `owl:TransitiveProperty` (`lanjutanDari`) | `Edensor lanjutanDari SangPemimpi`, `SangPemimpi lanjutanDari LaskarPelangi` | `Edensor lanjutanDari LaskarPelangi` |
| `owl:inverseOf` (`menulis` ↔ `ditulisOleh`) | `Edensor ditulisOleh AndreaHirata` | `AndreaHirata menulis Edensor` |
| `owl:propertyChainAxiom` (`pernahMeminjam`) | `PJ003 peminjam RinaWowor`, `PJ003 bukuDipinjam Edensor` | `RinaWowor pernahMeminjam Edensor` |
| `owl:SymmetricProperty` (`berkaitanDengan`) | `SemanticWebPrimer berkaitanDengan SemanticWebWorkingOntologist` | `SemanticWebWorkingOntologist berkaitanDengan SemanticWebPrimer` |

Rantai properti bekerja bersama invers: reasoner lebih dulu membalik `peminjam` menjadi
`melakukanPeminjaman`, lalu merangkainya dengan `bukuDipinjam` (aturan OWL 2 RL `prp-spo2`).

### Data dan Linked Data

Judul, penulis, tahun, dan penerbit buku dicocokkan dengan Wikidata. Penerbit dan tahun mengikuti
edisi yang ada di koleksi; jumlah halaman dan eksemplar adalah nilai contoh (perkiraan). **Data
anggota dan peminjaman adalah fiktif.**

46 individu (18 buku, 20 penulis, 8 penerbit) ditautkan ke item Wikidata dengan `rdfs:seeAlso`
(semua QID diverifikasi) dan ditampilkan di halaman detail entitas. `owl:sameAs` sengaja tidak
dipakai: di OWL 2 RL, `sameAs` menyalin semua fakta ke IRI Wikidata sehingga IRI itu ikut terhitung
sebagai `Buku` (diuji: 24 buku menjadi 42). Tes otomatis menjaga hal ini.

## Pertanyaan kompetensi

Sepuluh pertanyaan kompetensi dijawab oleh kueri di `queries/cq/`. Rincian lengkap (SPARQL,
parameter uji, hasil, dan aksioma penyebab perbedaan) ada di
[`docs/pertanyaan_kompetensi.md`](docs/pertanyaan_kompetensi.md), yang dibangkitkan otomatis dari
ontologi aktif.

| ID | Pertanyaan | Tanpa → dengan reasoning (contoh) | Teknik |
|---|---|---|---|
| CQ1 | Buku apa saja yang berada dalam satu seri dengan buku X? | Edensor: 1 → 3 | transitif + invers |
| CQ2 | Buku apa yang perlu dibaca lebih dulu sebelum buku Y, dan urutannya? | Rumah Kaca: 1 → 3 | transitif, COUNT |
| CQ3 | Individu apa saja yang termasuk kelas K? | BukuFiksi: 0 → 17 | `rdfs:subClassOf` |
| CQ4 | Buku apa saja yang ditulis penulis P? | Pramoedya: 0 → 4 | `owl:inverseOf` |
| CQ5 | Berapa judul dan total eksemplar dari setiap penerbit? | | COUNT + SUM + GROUP BY |
| CQ6 | Buku mana yang terbit sejak tahun T dan tebalnya ≤ H halaman? | | FILTER, property path |
| CQ7 | Buku apa saja yang diterbitkan penerbit X? | Gramedia: 0 → 9 | `owl:inverseOf` |
| CQ8 | Buku apa saja yang pernah dipinjam anggota A? | Rina Wowor: 0 → 3 | `owl:propertyChainAxiom` |
| CQ9 | Buku apa saja yang berkaitan dengan buku X? | Working Ontologist: 1 → 2 | `owl:SymmetricProperty` |
| CQ10 | Peminjaman mana yang dikembalikan melewati batas? | | FILTER tanggal |

## Fitur dan route

| Route | Fitur | Reasoning |
|---|---|---|
| `/` | Halaman utama: kartu semua fitur, dropdown diisi dari graf inferensi | |
| `/entitas/<id>` | Detail entitas: semua fakta keluar/masuk, fakta hasil inferensi ditandai, tautan Wikidata | dengan |
| `/seri?id=` | Buku dalam satu seri, hanya fakta eksplisit (CQ1) | tanpa |
| `/seri/inferensi?id=` | Seluruh anggota seri lewat transitif + invers (CQ1) | dengan |
| `/pendahulu?id=` | Urutan baca buku pendahulu (CQ2) | dengan |
| `/karya-penulis?id=` | Karya seorang penulis lewat properti invers (CQ4) | dengan |
| `/terbitan?id=` | Buku terbitan suatu penerbit lewat properti invers (CQ7) | dengan |
| `/riwayat-anggota?id=` | Buku yang pernah dipinjam anggota, dari rantai properti (CQ8) | dengan |
| `/peminjaman` | Daftar dan status peminjaman (tepat waktu, terlambat, sedang dipinjam) + CQ10 | tanpa |
| `/perbandingan` | Pilih CQ dan parameter, tampil dua kolom tanpa vs dengan reasoning, baris hasil inferensi diberi tanda, beserta aksioma penyebabnya | keduanya |
| `/cari` | Form tahun terbit minimal dan jumlah halaman maksimal (CQ6) | tanpa |
| `/graf` | Visualisasi graf entitas dan relasi (vis-network); warna tepi eksplisit berbeda dengan inferensi, bisa disembunyikan | keduanya |
| `/kualitas` | Enam pemeriksaan kualitas data | keduanya |
| `/validasi` | Validasi SHACL dengan pySHACL terhadap `shapes/perpustakaan_shapes.ttl` | tanpa |

Fitur pilihan yang diimplementasikan: **Linked Data (Wikidata)**, **visualisasi graf**, dan
**validasi SHACL**.

### Screenshot

Semua screenshot ada di [`docs/screenshot/`](docs/screenshot/) (beranda, detail entitas, setiap
route, graf, kualitas, dan SHACL). Dua contoh:

| Perbandingan tanpa vs dengan reasoning (CQ1) | Visualisasi graf (fokus Edensor) |
|---|---|
| ![Perbandingan](docs/screenshot/10-perbandingan-cq1.png) | ![Graf](docs/screenshot/13-graf.png) |

| Seri tanpa reasoning | Seri dengan reasoning |
|---|---|
| ![Seri tanpa](docs/screenshot/03-seri-tanpa-reasoning.png) | ![Seri dengan](docs/screenshot/04-seri-dengan-reasoning.png) |

### Kualitas data

Pada draf v1.0, data bibliografi diisi apa adanya dari Wikidata. Pemeriksaan kualitas menemukan
16 buku tidak lengkap (jumlah halaman atau penerbit kosong) dan 3 buku dengan nilai ganda
(dua tahun terbit atau dua penerbit karena edisi tercampur). Ontologi diperbaiki (v1.1) dengan
memakai satu edisi per buku dan melengkapi datanya; setelah itu keenam pemeriksaan bersih dan
validasi SHACL lulus. Rincian di [`docs/kualitas/README.md`](docs/kualitas/README.md).

## Cara menjalankan

Perlu Python 3.10 atau lebih baru.

```bash
pip install -r requirements.txt
python app.py
# buka http://127.0.0.1:5000
```

Reasoning dijalankan sekali saat aplikasi mulai (beberapa detik), lalu disimpan di memori.

Tes otomatis (164 tes: ontologi, kueri, semua route, perbandingan reasoning, kualitas, SHACL):

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Membangun ulang ontologi, diagram kelas, dan dokumen CQ dari `ontologi/model.py`:

```bash
python ontologi/bangun.py               # -> data/perpustakaan.owl
python ontologi/diagram.py              # -> docs/diagram/diagram_kelas.svg
python scripts/aldias/bangkitkan_cq.py  # -> docs/pertanyaan_kompetensi.md
```

## Struktur repositori

| Path | Isi |
|---|---|
| `app.py`, `config.py` | Aplikasi Flask; konfigurasi namespace dan path |
| `core/` | `graph.py` (muat OWL, reasoning, cache), `sparql.py` (jalankan/bandingkan kueri), `helpers.py` |
| `ontologi/` | Model ontologi, pembangun file OWL, pembangkit diagram kelas |
| `data/perpustakaan.owl` | Ontologi (RDF/XML) |
| `queries/` | Semua SPARQL: `cq/` (pertanyaan kompetensi), `kualitas/`, `peminjaman/`, `inti/`, `web/` |
| `shapes/` | Shapes SHACL |
| `routes/` | Satu file per fitur, terdaftar otomatis |
| `templates/`, `static/` | Tampilan |
| `scripts/` | Pembangkit dokumen CQ, rekonstruksi draf v1.0, pemeriksaan HermiT |
| `tests/` | Tes otomatis (dijalankan GitHub Actions setiap push) |
| `docs/` | Rancangan teknis, pertanyaan kompetensi, kualitas data, diagram kelas, screenshot, pemeriksaan HermiT, laporan PDF, video demo |

Dokumen lain: [rancangan teknis](docs/RANCANGAN.md) · [laporan PDF](docs/laporan/Laporan_Kelompok3_Perpustakaan.pdf).

## Anggota

| Nama | NIM | Tugas |
|---|---|---|
| M. Gibran Alkatiri | 220211060093 | Ketua, ontologi, inti aplikasi, Linked Data, fitur peminjaman |
| Russell Imanuel Ruru | 220212060374 | Pengembang web, perbandingan reasoning, visualisasi graf, pencarian |
| Aldias Rezky Kumayas | 220211060349 | Pertanyaan kompetensi & SPARQL, kualitas data, SHACL |
| Jenifa Vilia Ribka Maringka | 220211060138 | Dokumentasi dan laporan |

## Sumber dan atribusi

- Dikembangkan dari starter project **starter_project_semanticweb_ontology** oleh
  Dirko G. S. Ruindungan, S.T., M.Eng. (<https://github.com/dirkor/starter_project_semanticweb_ontology>).
- Pustaka: Flask, RDFLib, OWL-RL (owlrl), pySHACL, vis-network; data bibliografi dan tautan dari
  Wikidata.
- Penggunaan alat bantu AI: kelompok menggunakan asisten AI generatif (antara lain Claude dari
  Anthropic) untuk membantu menulis dan meninjau kode, menyusun kueri dan kasus uji, serta menyusun
  dokumentasi, termasuk migrasi domain ke Perpustakaan, serta untuk membantu menyunting video
  demo (animasi, teks berjalan, dan musik latar sintetis). Narasi video dibacakan oleh anggota
  kelompok, dan cuplikan aplikasi di video diambil dari aplikasi yang dijalankan. Semua keluaran
  diperiksa, dijalankan, dan diuji oleh anggota kelompok. Rincian ada di laporan.
