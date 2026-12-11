# Pertanyaan Kompetensi (Competency Questions) & Kueri SPARQL

Dokumentasi 10 pertanyaan kompetensi (**CQ1–CQ10**) untuk aplikasi Web Semantik **Perpustakaan** (Kelompok 3, TI UNSRAT 2026) pada ontologi v1.1 (`data/perpustakaan.owl`).

> Dokumen ini dibangkitkan otomatis dengan `python scripts/aldias/bangkitkan_cq.py` menggunakan `core.sparql.bandingkan()` agar angka dan daftar hasil selalu sinkron dengan ontologi aktif.

## Ringkasan perbandingan tanpa vs dengan reasoning OWL 2 RL

| ID | File `queries/cq/` | Parameter uji | Tanpa reasoning | Dengan reasoning | Beda? | Teknik / aksioma utama |
|---|---|---|---|---|---|---|
| CQ1 | `cq01_buku_satu_seri.rq` | `?acuan = pustaka:Edensor` | 1 | 3 | **Ya** | `owl:TransitiveProperty` (`lanjutanDari`) + `owl:inverseOf` (`dilanjutkanOleh`) (alternatif path dua properti) |
| CQ2 | `cq02_buku_pendahulu.rq` | `?buku = pustaka:RumahKaca` | 1 | 3 | **Ya** | `owl:TransitiveProperty` (`lanjutanDari`) + `COUNT` + `GROUP BY` + `OPTIONAL` |
| CQ3 | `cq03_anggota_kelas.rq` | `?kelas = pustaka:BukuFiksi` | 0 | 17 | **Ya** | Hierarki kelas (`rdfs:subClassOf`) |
| CQ4 | `cq04_karya_penulis.rq` | `?penulis = pustaka:PramoedyaAnantaToer` | 0 | 4 | **Ya** | Properti invers (`owl:inverseOf`) |
| CQ5 | `cq05_statistik_penerbit.rq` | *(tanpa parameter)* | 8 | 8 | Tidak | Agregasi `COUNT(DISTINCT ?buku)` + `SUM(?eksemplar)` + `GROUP BY` |
| CQ6 | `cq06_cari_buku.rq` | `?minTahun = 2010`, `?maksHalaman = 450` | 7 | 7 | Tidak | Property path (`a/rdfs:subClassOf*`) + `FILTER` numerik opsional (`>=`, `<=`, `BOUND`) |
| CQ7 | `cq07_terbitan_penerbit.rq` | `?penerbit = pustaka:GramediaPustakaUtama` | 0 | 9 | **Ya** | Properti invers (`owl:inverseOf`) |
| CQ8 | `cq08_riwayat_pinjam_anggota.rq` | `?anggota = pustaka:RinaWowor` | 0 | 3 | **Ya** | Rantai properti (`owl:propertyChainAxiom`) + `owl:inverseOf` |
| CQ9 | `cq09_buku_berkaitan.rq` | `?acuan = pustaka:SemanticWebWorkingOntologist` | 1 | 2 | **Ya** | Properti simetris (`owl:SymmetricProperty`) |
| CQ10 | `cq10_peminjaman_terlambat.rq` | *(tanpa parameter)* | 3 | 3 | Tidak | `FILTER(?kembali > ?batas)` pada nilai `xsd:dateTime` |

Dari 10 pertanyaan kompetensi, **7 kueri (CQ1, CQ2, CQ3, CQ4, CQ7, CQ8, CQ9)** menunjukkan perbedaan nyata sebelum dan sesudah reasoning OWL 2 RL (mencakup `owl:TransitiveProperty`, `rdfs:subClassOf`, `owl:inverseOf`, `owl:propertyChainAxiom`, dan `owl:SymmetricProperty`), sementara **CQ5** menampilkan agregasi `COUNT` + `SUM` + `GROUP BY`, **CQ6** `FILTER` numerik serta property path, dan **CQ10** `FILTER` pada tanggal.

---

## CQ1: Buku apa saja yang berada dalam satu seri dengan buku X?

- **File kueri:** `queries/cq/cq01_buku_satu_seri.rq`
- **Kolom hasil:** `?buku`
- **Parameter uji:** `?acuan = pustaka:Edensor`
- **Teknik / aksioma:** `owl:TransitiveProperty` (`lanjutanDari`) + `owl:inverseOf` (`dilanjutkanOleh`) (alternatif path dua properti)

### Kueri SPARQL

```sparql
# CQ1: Buku apa saja yang berada dalam satu seri dengan buku X?
SELECT DISTINCT ?buku WHERE {
    ?acuan pustaka:lanjutanDari|pustaka:dilanjutkanOleh ?buku .
    FILTER(?buku != ?acuan)
}
ORDER BY ?buku
```

### Hasil tanpa reasoning (1 baris)

Sang Pemimpi (`SangPemimpi`)

### Hasil dengan reasoning (3 baris)

Laskar Pelangi (`LaskarPelangi`) **[inferensi]**, Maryamah Karpov (`MaryamahKarpov`) **[inferensi]**, Sang Pemimpi (`SangPemimpi`)

### Aksioma penyebab perbedaan

`pustaka:lanjutanDari` dideklarasikan **`owl:TransitiveProperty`** (aturan OWL 2 RL `prp-trp`) dan `pustaka:dilanjutkanOleh` adalah **`owl:inverseOf`**-nya (`prp-inv1`/`prp-inv2`). Di file `.owl` setiap buku hanya menyebut pendahulu langsungnya, jadi tanpa reasoning `Edensor` hanya terhubung ke `SangPemimpi`. Setelah reasoning, `Edensor lanjutanDari LaskarPelangi` (transitif) dan `Edensor dilanjutkanOleh MaryamahKarpov` (invers) diturunkan, sehingga seluruh anggota Tetralogi Laskar Pelangi ditemukan.

## CQ2: Buku apa saja yang perlu dibaca lebih dulu sebelum buku Y, dan dalam urutan apa?

- **File kueri:** `queries/cq/cq02_buku_pendahulu.rq`
- **Kolom hasil:** `?pendahulu`, `?tahun`, `?urutan`
- **Parameter uji:** `?buku = pustaka:RumahKaca`
- **Teknik / aksioma:** `owl:TransitiveProperty` (`lanjutanDari`) + `COUNT` + `GROUP BY` + `OPTIONAL`

### Kueri SPARQL

```sparql
# CQ2: Buku apa saja yang perlu dibaca lebih dulu sebelum buku Y, dan dalam urutan apa?
# ?urutan = 1 + banyaknya pendahulu dari buku pendahulu itu sendiri (buku pertama seri = 1).
SELECT ?pendahulu ?tahun ((COUNT(DISTINCT ?sebelumnya) + 1) AS ?urutan) WHERE {
    ?buku pustaka:lanjutanDari ?pendahulu .
    ?pendahulu pustaka:tahunTerbit ?tahun .
    OPTIONAL { ?pendahulu pustaka:lanjutanDari ?sebelumnya }
}
GROUP BY ?pendahulu ?tahun
ORDER BY ?urutan ?tahun
```

### Hasil tanpa reasoning (1 baris)

| pendahulu | tahun | urutan |
| --- | --- | --- |
| Jejak Langkah (`JejakLangkah`) | 1985 | 2 |

### Hasil dengan reasoning (3 baris)

| pendahulu | tahun | urutan |
| --- | --- | --- |
| Bumi Manusia (`BumiManusia`) **[inferensi]** | 1980 | 1 |
| Anak Semua Bangsa (`AnakSemuaBangsa`) **[inferensi]** | 1980 | 2 |
| Jejak Langkah (`JejakLangkah`) | 1985 | 3 |

### Aksioma penyebab perbedaan

`pustaka:lanjutanDari` bersifat **`owl:TransitiveProperty`** (`prp-trp`). Secara eksplisit `RumahKaca` hanya lanjutan dari `JejakLangkah`; setelah reasoning, `AnakSemuaBangsa` dan `BumiManusia` ikut menjadi pendahulunya. Kolom `?urutan` dihitung dari banyaknya pendahulu tiap buku (juga hasil transitif), sehingga urutan baca tetap benar walaupun `BumiManusia` dan `AnakSemuaBangsa` sama-sama terbit tahun 1980.

## CQ3: Individu apa saja yang termasuk kelas K (mis. BukuFiksi atau Orang)?

- **File kueri:** `queries/cq/cq03_anggota_kelas.rq`
- **Kolom hasil:** `?item`
- **Parameter uji:** `?kelas = pustaka:BukuFiksi`
- **Teknik / aksioma:** Hierarki kelas (`rdfs:subClassOf`)

### Kueri SPARQL

```sparql
# CQ3: Individu apa saja yang termasuk kelas K (mis. Buku atau Anggota)?
SELECT DISTINCT ?item WHERE {
    ?item a ?kelas .
}
ORDER BY ?item
```

### Hasil tanpa reasoning (0 baris)

*(0 hasil — tidak ada baris)*

### Hasil dengan reasoning (17 baris)

Anak Semua Bangsa (`AnakSemuaBangsa`) **[inferensi]**, Ayat-Ayat Cinta (`AyatAyatCinta`) **[inferensi]**, Ayat-Ayat Cinta 2 (`AyatAyatCinta2`) **[inferensi]**, Bulan (`Bulan`) **[inferensi]**, Bumi (`Bumi`) **[inferensi]**, Bumi Manusia (`BumiManusia`) **[inferensi]**, Edensor (`Edensor`) **[inferensi]**, Jejak Langkah (`JejakLangkah`) **[inferensi]**, Laskar Pelangi (`LaskarPelangi`) **[inferensi]**, Maryamah Karpov (`MaryamahKarpov`) **[inferensi]**, Matahari (`Matahari`) **[inferensi]**, Negeri 5 Menara (`Negeri5Menara`) **[inferensi]**, Ranah 3 Warna (`Ranah3Warna`) **[inferensi]**, Rantau 1 Muara (`Rantau1Muara`) **[inferensi]**, Robohnya Surau Kami (`RobohnyaSurauKami`) **[inferensi]**, Rumah Kaca (`RumahKaca`) **[inferensi]**, Sang Pemimpi (`SangPemimpi`) **[inferensi]**

### Aksioma penyebab perbedaan

Aksioma **`rdfs:subClassOf`** (aturan OWL 2 RL `cax-sco`): `Novel` dan `KumpulanCerpen` adalah subkelas `BukuFiksi`. Setiap individu hanya diberi kelas paling spesifik, sehingga tidak ada yang ditulis langsung bertipe `BukuFiksi` (tanpa reasoning = 0). Setelah reasoning ke-17 buku fiksi disimpulkan bertipe `pustaka:BukuFiksi` (dan juga `pustaka:Buku`).

## CQ4: Buku apa saja yang ditulis oleh penulis P?

- **File kueri:** `queries/cq/cq04_karya_penulis.rq`
- **Kolom hasil:** `?buku`
- **Parameter uji:** `?penulis = pustaka:PramoedyaAnantaToer`
- **Teknik / aksioma:** Properti invers (`owl:inverseOf`)

### Kueri SPARQL

```sparql
# CQ4: Buku apa saja yang ditulis oleh penulis P?
SELECT DISTINCT ?buku WHERE {
    ?penulis pustaka:menulis ?buku .
}
ORDER BY ?buku
```

### Hasil tanpa reasoning (0 baris)

*(0 hasil — tidak ada baris)*

### Hasil dengan reasoning (4 baris)

Anak Semua Bangsa (`AnakSemuaBangsa`) **[inferensi]**, Bumi Manusia (`BumiManusia`) **[inferensi]**, Jejak Langkah (`JejakLangkah`) **[inferensi]**, Rumah Kaca (`RumahKaca`) **[inferensi]**

### Aksioma penyebab perbedaan

`pustaka:menulis` dideklarasikan **`owl:inverseOf`** `pustaka:ditulisOleh` (aturan OWL 2 RL `prp-inv1`/`prp-inv2`). Di file `.owl` hanya arah `Buku ditulisOleh Penulis` yang ditulis, sehingga kueri tanpa reasoning mengembalikan 0 hasil. Setelah reasoning, keempat novel Tetralogi Buru diturunkan sebagai karya Pramoedya Ananta Toer.

## CQ5: Berapa jumlah judul dan total eksemplar buku dari setiap penerbit?

- **File kueri:** `queries/cq/cq05_statistik_penerbit.rq`
- **Kolom hasil:** `?penerbit`, `?jumlahJudul`, `?totalEksemplar`
- **Parameter uji:** *(tanpa parameter)*
- **Teknik / aksioma:** Agregasi `COUNT(DISTINCT ?buku)` + `SUM(?eksemplar)` + `GROUP BY`

### Kueri SPARQL

```sparql
# CQ5: Berapa jumlah judul dan total eksemplar buku dari setiap penerbit?
SELECT ?penerbit (COUNT(DISTINCT ?buku) AS ?jumlahJudul) (SUM(?eksemplar) AS ?totalEksemplar) WHERE {
    ?buku pustaka:diterbitkanOleh ?penerbit ;
          pustaka:jumlahEksemplar ?eksemplar .
}
GROUP BY ?penerbit
ORDER BY DESC(?jumlahJudul) ?penerbit
```

### Hasil tanpa reasoning (8 baris)

| penerbit | jumlahJudul | totalEksemplar |
| --- | --- | --- |
| Gramedia Pustaka Utama (`GramediaPustakaUtama`) | 9 | 25 |
| Bentang Pustaka (`BentangPustaka`) | 4 | 15 |
| Hasta Mitra (`HastaMitra`) | 4 | 12 |
| The MIT Press (`MITPress`) | 2 | 5 |
| Republika Penerbit (`PenerbitRepublika`) | 2 | 5 |
| Morgan Kaufmann (`MorganKaufmann`) | 1 | 2 |
| Pearson Education (`PearsonEducation`) | 1 | 3 |
| Springer (`Springer`) | 1 | 1 |

### Hasil dengan reasoning (8 baris)

| penerbit | jumlahJudul | totalEksemplar |
| --- | --- | --- |
| Gramedia Pustaka Utama (`GramediaPustakaUtama`) | 9 | 25 |
| Bentang Pustaka (`BentangPustaka`) | 4 | 15 |
| Hasta Mitra (`HastaMitra`) | 4 | 12 |
| The MIT Press (`MITPress`) | 2 | 5 |
| Republika Penerbit (`PenerbitRepublika`) | 2 | 5 |
| Morgan Kaufmann (`MorganKaufmann`) | 1 | 2 |
| Pearson Education (`PearsonEducation`) | 1 | 3 |
| Springer (`Springer`) | 1 | 1 |

### Aksioma penyebab perbedaan

Tidak ada perbedaan hasil (8 penerbit, total 24 judul) karena kueri memakai arah `diterbitkanOleh` dan `jumlahEksemplar` yang tertulis eksplisit. Kueri ini memenuhi syarat kueri dengan agregasi.

## CQ6: Buku mana yang terbit sejak tahun T dan tebalnya paling banyak H halaman?

- **File kueri:** `queries/cq/cq06_cari_buku.rq`
- **Kolom hasil:** `?buku`, `?tahun`, `?halaman`
- **Parameter uji:** `?minTahun = 2010`, `?maksHalaman = 450`
- **Teknik / aksioma:** Property path (`a/rdfs:subClassOf*`) + `FILTER` numerik opsional (`>=`, `<=`, `BOUND`)

### Kueri SPARQL

```sparql
# CQ6: Buku mana yang terbit sejak tahun T dan tebalnya paling banyak H halaman?
SELECT DISTINCT ?buku ?tahun ?halaman WHERE {
    ?buku a/rdfs:subClassOf* pustaka:Buku ;
          pustaka:tahunTerbit ?tahun ;
          pustaka:jumlahHalaman ?halaman .
    FILTER(!BOUND(?minTahun) || ?tahun >= ?minTahun)
    FILTER(!BOUND(?maksHalaman) || ?halaman <= ?maksHalaman)
}
ORDER BY ?tahun ?buku
```

### Hasil tanpa reasoning (7 baris)

| buku | tahun | halaman |
| --- | --- | --- |
| Semantic Web for the Working Ontologist (2nd ed.) (`SemanticWebWorkingOntologist`) | 2011 | 384 |
| A Semantic Web Primer (3rd ed.) (`SemanticWebPrimer`) | 2012 | 288 |
| Rantau 1 Muara (`Rantau1Muara`) | 2013 | 407 |
| Bumi (`Bumi`) | 2014 | 440 |
| Bulan (`Bulan`) | 2015 | 400 |
| Matahari (`Matahari`) | 2016 | 400 |
| Knowledge Graphs: Methodology, Tools and Selected Use Cases (`KnowledgeGraphs`) | 2020 | 147 |

### Hasil dengan reasoning (7 baris)

| buku | tahun | halaman |
| --- | --- | --- |
| Semantic Web for the Working Ontologist (2nd ed.) (`SemanticWebWorkingOntologist`) | 2011 | 384 |
| A Semantic Web Primer (3rd ed.) (`SemanticWebPrimer`) | 2012 | 288 |
| Rantau 1 Muara (`Rantau1Muara`) | 2013 | 407 |
| Bumi (`Bumi`) | 2014 | 440 |
| Bulan (`Bulan`) | 2015 | 400 |
| Matahari (`Matahari`) | 2016 | 400 |
| Knowledge Graphs: Methodology, Tools and Selected Use Cases (`KnowledgeGraphs`) | 2020 | 147 |

### Aksioma penyebab perbedaan

Tidak ada perbedaan (sama-sama 7 buku) karena nilai `tahunTerbit` dan `jumlahHalaman` eksplisit dan property path `a/rdfs:subClassOf* pustaka:Buku` sudah menjangkau subkelas tanpa reasoning. Klausa `!BOUND(...)` membuat kedua parameter opsional.

## CQ7: Buku apa saja yang diterbitkan oleh penerbit X?

- **File kueri:** `queries/cq/cq07_terbitan_penerbit.rq`
- **Kolom hasil:** `?buku`
- **Parameter uji:** `?penerbit = pustaka:GramediaPustakaUtama`
- **Teknik / aksioma:** Properti invers (`owl:inverseOf`)

### Kueri SPARQL

```sparql
# CQ7: Buku apa saja yang diterbitkan oleh penerbit X?
SELECT DISTINCT ?buku WHERE {
    ?penerbit pustaka:menerbitkan ?buku .
}
ORDER BY ?buku
```

### Hasil tanpa reasoning (0 baris)

*(0 hasil — tidak ada baris)*

### Hasil dengan reasoning (9 baris)

Bulan (`Bulan`) **[inferensi]**, Bumi (`Bumi`) **[inferensi]**, Kamus Indonesia-Inggris (`KamusIndonesiaInggris`) **[inferensi]**, Kamus Inggris-Indonesia (`KamusInggrisIndonesia`) **[inferensi]**, Matahari (`Matahari`) **[inferensi]**, Negeri 5 Menara (`Negeri5Menara`) **[inferensi]**, Ranah 3 Warna (`Ranah3Warna`) **[inferensi]**, Rantau 1 Muara (`Rantau1Muara`) **[inferensi]**, Robohnya Surau Kami (`RobohnyaSurauKami`) **[inferensi]**

### Aksioma penyebab perbedaan

`pustaka:menerbitkan` dideklarasikan **`owl:inverseOf`** `pustaka:diterbitkanOleh` (`prp-inv1`/`prp-inv2`). Karena hanya `Buku diterbitkanOleh Penerbit` yang ditulis eksplisit, kueri tanpa reasoning menghasilkan 0 baris; setelah reasoning 9 buku terbitan Gramedia Pustaka Utama ditemukan.

## CQ8: Buku apa saja yang pernah dipinjam oleh anggota A?

- **File kueri:** `queries/cq/cq08_riwayat_pinjam_anggota.rq`
- **Kolom hasil:** `?buku`
- **Parameter uji:** `?anggota = pustaka:RinaWowor`
- **Teknik / aksioma:** Rantai properti (`owl:propertyChainAxiom`) + `owl:inverseOf`

### Kueri SPARQL

```sparql
# CQ8: Buku apa saja yang pernah dipinjam oleh anggota A?
SELECT DISTINCT ?buku WHERE {
    ?anggota pustaka:pernahMeminjam ?buku .
}
ORDER BY ?buku
```

### Hasil tanpa reasoning (0 baris)

*(0 hasil — tidak ada baris)*

### Hasil dengan reasoning (3 baris)

Edensor (`Edensor`) **[inferensi]**, Laskar Pelangi (`LaskarPelangi`) **[inferensi]**, Sang Pemimpi (`SangPemimpi`) **[inferensi]**

### Aksioma penyebab perbedaan

`pustaka:pernahMeminjam` didefinisikan dengan **`owl:propertyChainAxiom`** (`melakukanPeminjaman`, `bukuDipinjam`), aturan OWL 2 RL `prp-spo2`. Peminjaman ditulis sebagai individu tersendiri (`PJ001 peminjam RinaWowor`, `PJ001 bukuDipinjam LaskarPelangi`). Reasoner membalik `peminjam` menjadi `melakukanPeminjaman` (invers), lalu merangkainya dengan `bukuDipinjam` sehingga `RinaWowor pernahMeminjam LaskarPelangi`. Tanpa reasoning 0 baris.

## CQ9: Buku apa saja yang berkaitan (bertopik serupa) dengan buku X?

- **File kueri:** `queries/cq/cq09_buku_berkaitan.rq`
- **Kolom hasil:** `?terkait`
- **Parameter uji:** `?acuan = pustaka:SemanticWebWorkingOntologist`
- **Teknik / aksioma:** Properti simetris (`owl:SymmetricProperty`)

### Kueri SPARQL

```sparql
# CQ9: Buku apa saja yang berkaitan (bertopik serupa) dengan buku X?
SELECT DISTINCT ?terkait WHERE {
    ?acuan pustaka:berkaitanDengan ?terkait .
}
ORDER BY ?terkait
```

### Hasil tanpa reasoning (1 baris)

Knowledge Graphs: Methodology, Tools and Selected Use Cases (`KnowledgeGraphs`)

### Hasil dengan reasoning (2 baris)

Knowledge Graphs: Methodology, Tools and Selected Use Cases (`KnowledgeGraphs`), A Semantic Web Primer (3rd ed.) (`SemanticWebPrimer`) **[inferensi]**

### Aksioma penyebab perbedaan

`pustaka:berkaitanDengan` dideklarasikan **`owl:SymmetricProperty`** (aturan OWL 2 RL `prp-symp`). Fakta ditulis satu arah: `SemanticWebPrimer berkaitanDengan SemanticWebWorkingOntologist` dan `SemanticWebWorkingOntologist berkaitanDengan KnowledgeGraphs`. Dari sisi Working Ontologist, tanpa reasoning hanya `KnowledgeGraphs` yang ditemukan; setelah reasoning `SemanticWebPrimer` ikut muncul.

## CQ10: Peminjaman mana yang dikembalikan melewati batas waktu?

- **File kueri:** `queries/cq/cq10_peminjaman_terlambat.rq`
- **Kolom hasil:** `?peminjaman`, `?anggota`, `?buku`, `?batas`, `?kembali`
- **Parameter uji:** *(tanpa parameter)*
- **Teknik / aksioma:** `FILTER(?kembali > ?batas)` pada nilai `xsd:dateTime`

### Kueri SPARQL

```sparql
# CQ10: Peminjaman mana yang dikembalikan melewati batas waktu?
SELECT ?peminjaman ?anggota ?buku ?batas ?kembali WHERE {
    ?peminjaman a pustaka:Peminjaman ;
                pustaka:peminjam ?anggota ;
                pustaka:bukuDipinjam ?buku ;
                pustaka:batasKembali ?batas ;
                pustaka:tanggalKembali ?kembali .
    FILTER(?kembali > ?batas)
}
ORDER BY ?peminjaman
```

### Hasil tanpa reasoning (3 baris)

| peminjaman | anggota | buku | batas | kembali |
| --- | --- | --- | --- | --- |
| PJ002: Sang Pemimpi oleh Rina Wowor (`PJ002`) | Rina Wowor (`RinaWowor`) | Sang Pemimpi (`SangPemimpi`) | 27 Okt 2026 | 30 Okt 2026 |
| PJ005: Semantic Web for the Working Ontologist (2nd ed.) oleh Kevin Lumowa (`PJ005`) | Kevin Lumowa (`KevinLumowa`) | Semantic Web for the Working Ontologist (2nd ed.) (`SemanticWebWorkingOntologist`) | 3 Nov 2026 | 10 Nov 2026 |
| PJ009: Introduction to Algorithms (3rd ed.) oleh Dimas Saputra (`PJ009`) | Dimas Saputra (`DimasSaputra`) | Introduction to Algorithms (3rd ed.) (`IntroductionToAlgorithms`) | 17 Nov 2026 | 24 Nov 2026 |

### Hasil dengan reasoning (3 baris)

| peminjaman | anggota | buku | batas | kembali |
| --- | --- | --- | --- | --- |
| PJ002: Sang Pemimpi oleh Rina Wowor (`PJ002`) | Rina Wowor (`RinaWowor`) | Sang Pemimpi (`SangPemimpi`) | 27 Okt 2026 | 30 Okt 2026 |
| PJ005: Semantic Web for the Working Ontologist (2nd ed.) oleh Kevin Lumowa (`PJ005`) | Kevin Lumowa (`KevinLumowa`) | Semantic Web for the Working Ontologist (2nd ed.) (`SemanticWebWorkingOntologist`) | 3 Nov 2026 | 10 Nov 2026 |
| PJ009: Introduction to Algorithms (3rd ed.) oleh Dimas Saputra (`PJ009`) | Dimas Saputra (`DimasSaputra`) | Introduction to Algorithms (3rd ed.) (`IntroductionToAlgorithms`) | 17 Nov 2026 | 24 Nov 2026 |

### Aksioma penyebab perbedaan

Tidak ada perbedaan (3 peminjaman) karena semua tanggal tertulis eksplisit. Peminjaman yang belum dikembalikan tidak punya `tanggalKembali` sehingga tidak ikut terhitung.
