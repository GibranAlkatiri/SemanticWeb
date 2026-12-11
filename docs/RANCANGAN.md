# Rancangan Teknis: Aplikasi Web Semantik Perpustakaan

Kelompok 3, Semantic Web, Teknik Informatika UNSRAT 2026.
Dokumen ini merinci skema ontologi, pertanyaan kompetensi, route, dan arsitektur kode.
Gambaran umum dan cara menjalankan ada di [`README.md`](../README.md).

## 1. Ringkasan keputusan

| Butir | Keputusan |
|---|---|
| Domain | Perpustakaan (baris ke-3 tabel tema domain, sesuai nomor kelompok) |
| Namespace | `http://kelompok-3.org/perpustakaan#`, diatur di `config.py` |
| Prefix | `pustaka:` (disuntikkan otomatis ke semua kueri) |
| Dasar | Starter project `dirkor/starter_project_semanticweb_ontology` (riwayat commit starter dipertahankan) |
| Alur | OWL (RDF/XML, dapat dibuka di Protégé) → RDFLib → owlrl OWL 2 RL → SPARQL → Flask |
| Linked Data | `rdfs:seeAlso` ke Wikidata (bukan `owl:sameAs`, lihat 2.6) |
| Fitur pilihan | Tautan Linked Data (Wikidata) · Visualisasi graf (vis-network) · Validasi SHACL (pySHACL) |
| Tampilan | CSS starter, dirapikan seperlunya, tanpa framework |

## 2. Skema ontologi

Sumber tunggal: `ontologi/model.py` → `python ontologi/bangun.py` → `data/perpustakaan.owl`.

### 2.1 Kelas (14) dan hierarki

```
Buku
├── BukuFiksi
│   ├── Novel
│   └── KumpulanCerpen
└── BukuNonFiksi
    ├── BukuTeks
    └── BukuReferensi
Orang
├── Penulis
└── Anggota
    ├── AnggotaMahasiswa
    └── AnggotaDosen
Penerbit
Peminjaman
```

Hierarki terdalam 3 tingkat (`Buku > BukuFiksi > Novel`, `Orang > Anggota > AnggotaMahasiswa`).

### 2.2 Object property (12)

| Properti | Domain → Range | Karakteristik | Keterangan |
|---|---|---|---|
| `ditulisOleh` | Buku → Penulis | | Ditulis eksplisit |
| `menulis` | Penulis → Buku | **inverseOf** `ditulisOleh` | Hanya hasil inferensi |
| `diterbitkanOleh` | Buku → Penerbit | | Penerbit edisi yang ada di koleksi |
| `menerbitkan` | Penerbit → Buku | **inverseOf** `diterbitkanOleh` | Hanya hasil inferensi |
| `lanjutanDari` | Buku → Buku | **Transitive** | Buku sesudahnya dalam satu seri |
| `dilanjutkanOleh` | Buku → Buku | **inverseOf** `lanjutanDari` | Hanya hasil inferensi |
| `berkaitanDengan` | Buku → Buku | **Symmetric** | Buku bertopik serupa |
| `peminjam` | Peminjaman → Anggota | | Anggota yang meminjam |
| `melakukanPeminjaman` | Anggota → Peminjaman | **inverseOf** `peminjam` | Hanya hasil inferensi |
| `bukuDipinjam` | Peminjaman → Buku | | Buku yang dipinjam |
| `pernahMeminjam` | Anggota → Buku | **propertyChainAxiom** (`melakukanPeminjaman` ∘ `bukuDipinjam`) | Hanya hasil inferensi |
| `dipinjamOleh` | Buku → Anggota | **inverseOf** `pernahMeminjam` | Hanya hasil inferensi |

### 2.3 Datatype property (9)

| Properti | Domain | Range | Keterangan |
|---|---|---|---|
| `nama` | owl:Thing | xsd:string | Nama tampilan, **wajib** untuk semua individu |
| `deskripsi` | Buku | xsd:string | Keterangan singkat |
| `tahunTerbit` | Buku | xsd:integer | Tahun terbit edisi di koleksi |
| `jumlahHalaman` | Buku | xsd:integer | Tebal buku |
| `jumlahEksemplar` | Buku | xsd:integer | Banyaknya eksemplar di perpustakaan |
| `nomorAnggota` | Anggota | xsd:string | Mis. `M-2201` (mahasiswa), `D-0101` (dosen) |
| `tanggalPinjam` | Peminjaman | xsd:dateTime | Tanggal buku dipinjam |
| `batasKembali` | Peminjaman | xsd:dateTime | Batas waktu pengembalian |
| `tanggalKembali` | Peminjaman | xsd:dateTime | Tidak ada jika buku belum dikembalikan |

Tanggal memakai `xsd:dateTime` (jam 00:00) karena `xsd:date` tidak termasuk datatype OWL 2.

### 2.4 Individu (76 pada v1.1)

24 buku (16 novel, 1 kumpulan cerpen, 5 buku teks, 2 buku referensi), 21 penulis, 8 penerbit,
8 anggota (6 mahasiswa, 2 dosen), dan 15 peminjaman (Sep–Des 2026).
Konvensi: individu hanya diberi **kelas paling spesifik**, dan properti invers **tidak ditulis**,
supaya efek reasoning terlihat jelas. Dalam seri, setiap buku hanya menyebut pendahulu langsungnya.

Sumber data: judul, penulis, tahun, dan penerbit buku dicocokkan dengan Wikidata. Penerbit dan
tahun adalah milik edisi yang ada di koleksi; jumlah halaman dan eksemplar adalah nilai contoh
(perkiraan). Anggota dan peminjaman adalah data fiktif.

### 2.5 Aksioma dan inferensi yang diharapkan (sudah diuji)

| Aksioma | Contoh fakta eksplisit | Fakta baru setelah reasoning |
|---|---|---|
| `rdfs:subClassOf` | `LaskarPelangi a Novel` | `LaskarPelangi a BukuFiksi`, `a Buku` |
| `lanjutanDari` transitif | `Edensor lanjutanDari SangPemimpi`, `SangPemimpi lanjutanDari LaskarPelangi` | `Edensor lanjutanDari LaskarPelangi` |
| `owl:inverseOf` | `Edensor ditulisOleh AndreaHirata` | `AndreaHirata menulis Edensor` |
| transitif + invers | `MaryamahKarpov lanjutanDari Edensor` | `LaskarPelangi dilanjutkanOleh MaryamahKarpov` |
| `owl:propertyChainAxiom` | `PJ003 peminjam RinaWowor`, `PJ003 bukuDipinjam Edensor` | `RinaWowor pernahMeminjam Edensor`, `Edensor dipinjamOleh RinaWowor` |
| Symmetric | `SemanticWebPrimer berkaitanDengan SemanticWebWorkingOntologist` | arah sebaliknya |

Angka v1.1: 698 triple eksplisit → 1.923 triple setelah reasoning (234 di antaranya fakta baru
tentang individu domain). Contoh perbedaan: CQ1 "buku satu seri dengan Edensor" 1 → 3;
CQ8 "buku yang pernah dipinjam Rina Wowor" 0 → 3.

Rantai properti diproses owlrl lewat aturan OWL 2 RL `prp-spo2`. Hasil reasoning juga dicocokkan
dengan HermiT 1.4 (reasoner bawaan Protégé): ontologi konsisten dan fakta di atas ikut diturunkan
(lihat [`protege/README.md`](protege/README.md)).

### 2.6 Linked Data dan diagram kelas

- 46 individu (18 buku, 20 penulis, 8 penerbit) punya `rdfs:seeAlso` ke item Wikidata
  (`ontologi/model.py`, `SEE_ALSO`), semua QID diverifikasi lewat API Wikidata. Ditampilkan di
  `/entitas/<id>`. Kamus dan seri Bumi sengaja tidak ditautkan karena item Wikidata yang cocok
  dengan edisinya tidak ditemukan.
- **Kenapa bukan `owl:sameAs`:** di OWL 2 RL, `owl:sameAs` memicu aturan `eq-rep` yang menyalin
  semua fakta individu ke IRI Wikidata. IRI Wikidata ikut bertipe `Buku`, sehingga hasil kueri
  dengan reasoning berlipat (diuji: 24 buku menjadi 42). Tes
  `test_linked_data_seealso_tidak_mencemari_reasoning` menjaga hal ini.
- Diagram kelas: `docs/diagram/diagram_kelas.svg` (+ `.png` untuk laporan), dibangkitkan dari
  model dengan `python ontologi/diagram.py`; tes memastikan diagram tidak usang.

## 3. Pertanyaan kompetensi

Setiap CQ adalah satu file `.rq`. Variabel binding diisi aplikasi lewat `initBindings`.
Hasil lengkap tanpa vs dengan reasoning: [`pertanyaan_kompetensi.md`](pertanyaan_kompetensi.md).

| ID | Pertanyaan | File `queries/cq/` | Binding (input) | Kolom hasil | Pembeda / teknik |
|---|---|---|---|---|---|
| CQ1 | Buku apa saja yang berada dalam satu seri dengan buku X? | `cq01_buku_satu_seri.rq` | `?acuan` | `?buku` | transitif + invers (**beda**) |
| CQ2 | Buku apa yang perlu dibaca lebih dulu sebelum buku Y, dan urutannya? | `cq02_buku_pendahulu.rq` | `?buku` | `?pendahulu ?tahun ?urutan` | transitif, COUNT (**beda**) |
| CQ3 | Individu apa saja yang termasuk kelas K? | `cq03_anggota_kelas.rq` | `?kelas` | `?item` | subClassOf (**beda**) |
| CQ4 | Buku apa saja yang ditulis penulis P? | `cq04_karya_penulis.rq` | `?penulis` | `?buku` | inverse `menulis` (**beda**) |
| CQ5 | Berapa judul dan total eksemplar dari setiap penerbit? | `cq05_statistik_penerbit.rq` | – | `?penerbit ?jumlahJudul ?totalEksemplar` | COUNT + SUM + GROUP BY |
| CQ6 | Buku mana yang terbit sejak tahun T dan tebalnya ≤ H halaman? | `cq06_cari_buku.rq` | `?minTahun ?maksHalaman` (opsional) | `?buku ?tahun ?halaman` | FILTER + property path |
| CQ7 | Buku apa saja yang diterbitkan penerbit X? | `cq07_terbitan_penerbit.rq` | `?penerbit` | `?buku` | inverse `menerbitkan` (**beda**) |
| CQ8 | Buku apa saja yang pernah dipinjam anggota A? | `cq08_riwayat_pinjam_anggota.rq` | `?anggota` | `?buku` | rantai properti (**beda**) |
| CQ9 | Buku apa saja yang berkaitan dengan buku X? | `cq09_buku_berkaitan.rq` | `?acuan` | `?terkait` | Symmetric (**beda**) |
| CQ10 | Peminjaman mana yang dikembalikan melewati batas? | `cq10_peminjaman_terlambat.rq` | – | `?peminjaman ?anggota ?buku ?batas ?kembali` | FILTER tanggal |

Pemeriksaan kualitas data (`queries/kualitas/`): individu tanpa `nama`, buku tanpa tahun,
halaman, eksemplar, penerbit, atau deskripsi, buku dengan nilai tahun/penerbit ganda, penulis
tanpa karya, buku tanpa penulis, dan peminjaman dengan tanggal tidak konsisten. Rincian di
[`kualitas/README.md`](kualitas/README.md).

## 4. Route

Starter project punya 4 route; aplikasi akhir punya 14 route halaman.
**Baru** = tidak ada padanannya di starter.

| Route | File | Isi | Jenis |
|---|---|---|---|
| `/` | `routes/utama.py` | Halaman utama, dropdown dari graf inferensi | adaptasi |
| `/entitas/<id>`, `/jelajah` | `routes/utama.py` | Detail entitas, fakta inferensi ditandai, tautan Wikidata | **baru** + fitur pilihan |
| `/seri` | `routes/web_buku.py` | CQ1 tanpa reasoning (padanan `/prerequisite`) | adaptasi |
| `/seri/inferensi` | `routes/web_buku.py` | CQ1 dengan reasoning (padanan `/inferred_prerequisite`) | adaptasi |
| `/pendahulu` | `routes/web_buku.py` | CQ2: urutan baca buku pendahulu | **baru** |
| `/karya-penulis` | `routes/web_buku.py` | CQ4 (padanan `/lecturer`) | adaptasi |
| `/terbitan` | `routes/web_buku.py` | CQ7 (padanan `/semester`) | adaptasi |
| `/riwayat-anggota` | `routes/web_peminjaman.py` | CQ8: riwayat pinjam lewat rantai properti | **baru** |
| `/peminjaman` | `routes/web_peminjaman.py` | Daftar dan status peminjaman + CQ10 | **baru** |
| `/perbandingan` | `routes/web_perbandingan.py` | Pilih CQ + parameter → tabel tanpa vs dengan reasoning + aksioma penyebab | **baru** (wajib) |
| `/cari` | `routes/web_cari.py` | Form filter tahun & halaman (CQ6) | **baru** |
| `/graf` | `routes/web_graf.py` | Visualisasi graf, warna eksplisit vs inferensi | **baru** + fitur pilihan |
| `/kualitas` | `routes/kualitas.py` | Hasil semua kueri pemeriksaan kualitas | **baru** |
| `/validasi` | `routes/kualitas_shacl.py` | Laporan validasi SHACL | **baru** + fitur pilihan |

## 5. Arsitektur kode

```
app.py                  create_app(): daftarkan route otomatis, hangatkan cache reasoning
config.py               path ontologi, NAMESPACE, PREFIX (satu-satunya tempat namespace)
core/graph.py           graf_asli(), graf_inferensi() (di-cache), triple_inferensi()
core/sparql.py          jalankan(nama, inferensi, **bindings), bandingkan(...)  ← prepareQuery + initBindings
core/helpers.py         label(), tanggal(), entitas_dari_input(), daftar_individu() untuk dropdown
routes/__init__.py      auto-discovery Blueprint + FITUR (kartu halaman utama)
routes/<area>_*.py      satu file per fitur
queries/<area>/*.rq     semua SPARQL ada di sini, tanpa PREFIX domain
templates/base.html     kerangka; templates/_macros.html: tabel, kotak_kueri, lencana
ontologi/model.py       sumber data ontologi → ontologi/bangun.py → data/perpustakaan.owl
tests/                  tes otomatis (dijalankan GitHub Actions setiap push)
```

Prinsip rancangan:
1. **Satu fitur, satu file.** Menambah fitur = menambah file baru di `routes/` (terdaftar otomatis,
   kartu halaman utama dari `FITUR`), tanpa mengubah file inti.
2. **SPARQL hanya di file `.rq`.** Tidak ada teks kueri di Python; input pengguna masuk lewat
   `initBindings`, tidak pernah disambung sebagai teks (dicek oleh tes).
3. **Graf inferensi dibangun sekali dan di-cache**, tidak pernah diubah oleh route.
4. **Tes otomatis** memeriksa ontologi, setiap kueri, setiap route (tanpa error 500), perbedaan
   tanpa/dengan reasoning, sinkronnya diagram kelas dan dokumen CQ, serta validasi SHACL.

## 6. Riwayat versi ontologi

| Versi | Perubahan |
|---|---|
| v1.0 | Ontologi Perpustakaan pertama: 14 kelas, 12 object property, 9 datatype property; data bibliografi diisi apa adanya dari Wikidata |
| v1.1 | Perbaikan temuan kualitas data (lihat `kualitas/README.md`): satu tahun dan satu penerbit per buku sesuai edisi di koleksi, jumlah halaman dilengkapi; semua pemeriksaan bersih |

Catatan: sebelum v1.0, repositori ini sempat berisi ontologi domain Kuliner Manado karena
kekeliruan pengambilan domain (domain itu milik Kelompok 2). Seluruh ontologi, kueri, route,
tes, dan dokumen sudah diganti ke domain Perpustakaan; riwayat lengkapnya tetap terlihat di Git.
