# Dokumentasi Pemeriksaan Kualitas Data Ontologi

Bagian ini mendokumentasikan pemeriksaan kualitas data pada ontologi **Perpustakaan**
(`data/perpustakaan.owl`): temuan pada draf v1.0, perbaikannya di v1.1, dan hasil akhirnya.

Halaman web hasil audit tersedia di route **`/kualitas`** (`routes/kualitas.py`), dan validasi
bentuk data dengan SHACL di **`/validasi`** (`shapes/perpustakaan_shapes.ttl`).

---

## 1. Daftar kueri pemeriksaan (`queries/kualitas/`)

| Kode | File kueri | Yang diperiksa | Graf | v1.0 | v1.1 |
|---|---|---|---|---|---|
| Q1 | `kualitas_01_tanpa_nama.rq` | Individu (`owl:NamedIndividual`) tanpa `pustaka:nama` | Eksplisit | 0 | 0 |
| **Q2** | `kualitas_02_buku_tidak_lengkap.rq` | Buku tanpa `tahunTerbit`, `jumlahHalaman`, `jumlahEksemplar`, `deskripsi`, atau penerbit | Eksplisit | **16** | 0 |
| **Q3** | `kualitas_03_nilai_ganda.rq` | Buku dengan lebih dari satu tahun terbit atau penerbit (`GROUP BY` + `HAVING`) | Eksplisit | **3** | 0 |
| Q4 | `kualitas_04_penulis_tanpa_karya.rq` | Penulis yang tidak menulis buku apa pun (memakai `menulis`, invers `ditulisOleh`) | Inferensi | 0 | 0 |
| Q5 | `kualitas_05_buku_tanpa_penulis.rq` | Buku tanpa `ditulisOleh` | Eksplisit | 0 | 0 |
| Q6 | `kualitas_06_tanggal_tidak_konsisten.rq` | Peminjaman dengan batas atau tanggal kembali lebih awal dari tanggal pinjam | Eksplisit | 0 | 0 |

Kolom v1.0 dapat diulang dengan `python scripts/aldias/draf_v10_wikidata.py`, yang membangun
kembali draf v1.0 dari model lalu menjalankan keenam kueri.

---

## 2. Temuan pada draf v1.0

Pada draf v1.0, tahun terbit (Wikidata P577), penerbit (P123), dan jumlah halaman (P1104) setiap
buku diisi **apa adanya** dari Wikidata (diambil 11 Des 2026).

### Temuan Q2: 16 dari 24 buku tidak lengkap

Wikidata menyimpan data pada tingkat *karya*, bukan edisi, sehingga banyak properti edisi kosong:
hanya 2 buku yang punya jumlah halaman, dan 9 buku tidak punya penerbit (misalnya trilogi
Negeri 5 Menara, *Ayat-Ayat Cinta*, *Rumah Kaca*). Buku yang tidak lengkap: AnakSemuaBangsa,
ArtificialIntelligenceAModernApproach, AyatAyatCinta, Edensor, IntroductionToAlgorithms,
JejakLangkah, KnowledgeGraphs, LaskarPelangi, MaryamahKarpov, Negeri5Menara, Ranah3Warna,
Rantau1Muara, RobohnyaSurauKami, RumahKaca, SangPemimpi, SemanticWebPrimer.

### Temuan Q3: 3 buku punya nilai ganda

| Buku | Tahun | Penerbit | Penyebab |
|---|---|---|---|
| `AnakSemuaBangsa` | 1980 **dan** 1981 | Penguin Books | Wikidata mencatat dua tanggal terbit |
| `BumiManusia` | 1980 | Hasta Mitra **dan** Lentera Dipantara | Penerbit pertama dan penerbit cetak ulang |
| `IntroductionToAlgorithms` | 2009 **dan** 1990 | – | Edisi 1 (1990) dan edisi 3 (2009) tercampur |

Selain itu tercatat beberapa nilai yang bukan milik edisi di koleksi: *Edensor* dengan penerbit
Malaysia (PTS), *Anak Semua Bangsa* dengan Penguin (terjemahan Inggris), dan *Artificial
Intelligence: A Modern Approach* dengan Prentice Hall 1995 (edisi 1), padahal koleksi memakai
edisi 3 (2009).

### Catatan Q4: kueri yang bergantung pada reasoning

Pada graf **tanpa** reasoning, Q4 melaporkan ke-21 penulis sebagai "tanpa karya". Ini bukan
masalah data: arah `Penulis menulis Buku` memang tidak ditulis, hanya diturunkan reasoner dari
`owl:inverseOf`. Pada graf inferensi hasilnya 0, sehingga Q4 dijalankan pada graf inferensi.

---

## 3. Perbaikan (v1.1)

Perbaikan dilakukan di `ontologi/model.py`, lalu `data/perpustakaan.owl` dibangun ulang:

1. **Satu edisi per buku.** Setiap buku memakai tahun dan penerbit dari edisi yang ada di koleksi
   perpustakaan (mis. *Bumi Manusia* Hasta Mitra 1980, *Anak Semua Bangsa* Hasta Mitra 1980,
   *Introduction to Algorithms* MIT Press 2009, *Edensor* Bentang Pustaka 2007).
2. **Data yang hilang dilengkapi.** Jumlah halaman dilengkapi dari katalog (nilai perkiraan) dan
   jumlah eksemplar diisi sesuai koleksi contoh. Penerbit yang tidak lagi dipakai dihapus.
3. **Aturan dijaga SHACL.** `pustaka:BukuShape` mewajibkan tepat satu `tahunTerbit`
   (`sh:maxCount 1`) dan `jumlahHalaman` ≥ 1, sehingga nilai ganda tidak bisa masuk lagi tanpa
   terdeteksi di `/validasi`.

## 4. Hasil setelah perbaikan

Pada ontologi v1.1 keenam pemeriksaan menghasilkan **0 temuan** (Q2: 16 → 0, Q3: 3 → 0), dan
validasi SHACL di `/validasi` menghasilkan **conforms = True** tanpa pelanggaran.
Tes otomatis (`tests/test_kualitas.py`, `tests/test_kualitas_shacl.py`) menjaga kondisi ini dan
memastikan SHACL tetap menangkap nama hilang, buku tanpa penulis, tahun ganda, halaman ≤ 0,
dan tanggal peminjaman terbalik pada graf uji yang sengaja dirusak.
