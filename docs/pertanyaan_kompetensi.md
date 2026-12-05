# Pertanyaan Kompetensi (Competency Questions) & Kueri SPARQL

Dokumentasi 8 pertanyaan kompetensi (**CQ1–CQ8**) untuk aplikasi Web Semantik **Kuliner Manado** (Kelompok 2, TI UNSRAT 2026) pada ontologi v1.0 (`data/kuliner_manado.owl`).

> Dokumen ini dibangkitkan otomatis dengan `python scripts/aldias/bangkitkan_cq.py` menggunakan `core.sparql.bandingkan()` agar angka dan daftar hasil selalu sinkron dengan ontologi aktif.

## Ringkasan perbandingan tanpa vs dengan reasoning OWL 2 RL

| ID | File `queries/cq/` | Parameter uji | Tanpa reasoning | Dengan reasoning | Beda? | Teknik / aksioma utama |
|---|---|---|---|---|---|---|
| CQ1 | `cq01_resep_per_bahan.rq` | `?bahan = kuliner:Kelapa` | 1 | 7 | **Ya** | Property path (`a/rdfs:subClassOf*`), `owl:TransitiveProperty` (`mengandung`) |
| CQ2 | `cq02_bahan_per_resep.rq` | `?resep = kuliner:NasiJaha` | 3 | 4 | **Ya** | Property path (`a/rdfs:subClassOf*`), `owl:TransitiveProperty` (`mengandung`) |
| CQ3 | `cq03_anggota_kelas.rq` | `?kelas = kuliner:BahanNabati` | 0 | 28 | **Ya** | Hierarki kelas (`rdfs:subClassOf`) |
| CQ4 | `cq04_resep_per_teknik.rq` | `?teknik = kuliner:Direbus` | 0 | 7 | **Ya** | Properti invers (`owl:inverseOf`) |
| CQ5 | `cq05_jumlah_per_kategori.rq` | *(tanpa parameter)* | 4 | 4 | Tidak | Agregasi `COUNT(DISTINCT ?resep)` + `GROUP BY` + `FILTER` |
| CQ6 | `cq06_cari_resep.rq` | `?minPedas = 2`, `?maksHarga = 35000` | 7 | 7 | Tidak | Property path (`a/rdfs:subClassOf*`) + `FILTER` numerik (`>=`, `<=`, `BOUND`) |
| CQ7 | `cq07_kuliner_per_daerah.rq` | `?daerah = kuliner:KotaManado` | 0 | 12 | **Ya** | Properti invers (`owl:inverseOf`) |
| CQ8 | `cq08_pasangan_sajian.rq` | `?item = kuliner:SambalRoa` | 0 | 2 | **Ya** | Properti simetris (`owl:SymmetricProperty`) |

Dari 8 pertanyaan kompetensi, **6 kueri (CQ1, CQ2, CQ3, CQ4, CQ7, CQ8)** menunjukkan perbedaan nyata sebelum dan sesudah reasoning OWL 2 RL (mencakup `owl:TransitiveProperty`, `rdfs:subClassOf`, `owl:inverseOf`, dan `owl:SymmetricProperty`), sementara **CQ5** menampilkan agregasi `COUNT` + `GROUP BY` dan **CQ6** menampilkan `FILTER` numerik serta property path.

---

## CQ1: Resep apa saja yang memakai bahan X (termasuk lewat bahan olahan)?

- **File kueri:** `queries/cq/cq01_resep_per_bahan.rq`
- **Kolom hasil:** `?resep`
- **Parameter uji:** `?bahan = kuliner:Kelapa`
- **Teknik / aksioma:** Property path (`a/rdfs:subClassOf*`), `owl:TransitiveProperty` (`mengandung`)

### Kueri SPARQL

```sparql
# CQ1: Resep apa saja yang memakai bahan X (termasuk lewat bahan olahan)?
SELECT DISTINCT ?resep WHERE {
    ?resep a/rdfs:subClassOf* kuliner:Resep ;
           kuliner:mengandung ?bahan .
}
ORDER BY ?resep
```

### Hasil tanpa reasoning (1 baris)

Klappertaart (`Klappertaart`)

### Hasil dengan reasoning (7 baris)

Ayam tuturuga (`AyamTuturuga`) **[inferensi]**, Es brenebon (`EsBrenebon`) **[inferensi]**, Klappertaart (`Klappertaart`), Lalampa (`Lalampa`) **[inferensi]**, Nasi jaha (`NasiJaha`) **[inferensi]**, Nasi kuning Manado (`NasiKuningManado`) **[inferensi]**, Saraba (`Saraba`) **[inferensi]**

### Aksioma penyebab perbedaan

`kuliner:mengandung` dideklarasikan sebagai **`owl:TransitiveProperty`** (aturan OWL 2 RL `prp-trp`). Pada graf eksplisit, hanya `Klappertaart` yang langsung ditulis mengandung `Kelapa`. Namun `Santan` mengandung `Kelapa`, dan 6 resep lain (`AyamTuturuga`, `EsBrenebon`, `Lalampa`, `NasiJaha`, `NasiKuningManado`, `Saraba`) mengandung `Santan`. Setelah reasoning, reasoner menyimpulkan keenam resep tersebut juga `mengandung Kelapa`. Property path `a/rdfs:subClassOf* kuliner:Resep` dipakai agar perbedaan tanpa vs dengan reasoning murni berasal dari sifat transitif.

## CQ2: Bahan apa saja yang dibutuhkan resep Y, langsung maupun tidak langsung?

- **File kueri:** `queries/cq/cq02_bahan_per_resep.rq`
- **Kolom hasil:** `?bahan`
- **Parameter uji:** `?resep = kuliner:NasiJaha`
- **Teknik / aksioma:** Property path (`a/rdfs:subClassOf*`), `owl:TransitiveProperty` (`mengandung`)

### Kueri SPARQL

```sparql
# CQ2: Bahan apa saja yang dibutuhkan resep Y, langsung maupun tidak langsung?
SELECT DISTINCT ?bahan WHERE {
    ?resep a/rdfs:subClassOf* kuliner:Resep ;
           kuliner:mengandung ?bahan .
}
ORDER BY ?bahan
```

### Hasil tanpa reasoning (3 baris)

Jahe (`Jahe`), Ketan putih (`KetanPutih`), Santan (`Santan`)

### Hasil dengan reasoning (4 baris)

Jahe (`Jahe`), Kelapa (`Kelapa`) **[inferensi]**, Ketan putih (`KetanPutih`), Santan (`Santan`)

### Aksioma penyebab perbedaan

`kuliner:mengandung` bersifat **`owl:TransitiveProperty`** (`prp-trp`). Secara eksplisit `NasiJaha` hanya mengandung `Jahe`, `KetanPutih`, dan `Santan`. Karena `Santan` mengandung `Kelapa`, reasoning menurunkan triple baru `kuliner:NasiJaha kuliner:mengandung kuliner:Kelapa`, sehingga bahan yang ditemukan bertambah dari 3 menjadi 4.

## CQ3: Item apa saja yang termasuk kelas K (mis. BahanNabati)?

- **File kueri:** `queries/cq/cq03_anggota_kelas.rq`
- **Kolom hasil:** `?item`
- **Parameter uji:** `?kelas = kuliner:BahanNabati`
- **Teknik / aksioma:** Hierarki kelas (`rdfs:subClassOf`)

### Kueri SPARQL

```sparql
# CQ3: Item apa saja yang termasuk kelas K (mis. BahanNabati)?
SELECT DISTINCT ?item WHERE {
    ?item a ?kelas .
}
ORDER BY ?item
```

### Hasil tanpa reasoning (0 baris)

*(0 hasil — tidak ada baris)*

### Hasil dengan reasoning (28 baris)

Bawang merah (`BawangMerah`) **[inferensi]**, Bawang putih (`BawangPutih`) **[inferensi]**, Bayam (`Bayam`) **[inferensi]**, Beras (`Beras`) **[inferensi]**, Bunga pepaya (`BungaPepaya`) **[inferensi]**, Cabai rawit (`CabaiRawit`) **[inferensi]**, Cengkih (`Cengkih`) **[inferensi]**, Daun gedi (`DaunGedi`) **[inferensi]**, Daun jeruk (`DaunJeruk`) **[inferensi]**, Gula aren (`GulaAren`) **[inferensi]**, Jagung (`Jagung`) **[inferensi]**, Jahe (`Jahe`) **[inferensi]**, Kacang merah (`KacangMerah`) **[inferensi]**, Kangkung (`Kangkung`) **[inferensi]**, Kelapa (`Kelapa`) **[inferensi]**, Kemangi (`Kemangi`) **[inferensi]**, Ketan putih (`KetanPutih`) **[inferensi]**, Kopi bubuk (`Kopi`) **[inferensi]**, Kunyit (`Kunyit`) **[inferensi]**, Labu kuning (`LabuKuning`) **[inferensi]**, Lemon cui (`LemonCui`) **[inferensi]**, Mie kuning (`MieKuning`) **[inferensi]**, Pala (`Pala`) **[inferensi]**, Pepaya muda (`PepayaMuda`) **[inferensi]**, Pisang goroho (`PisangGoroho`) **[inferensi]**, Serai (`Serai`) **[inferensi]**, Tepung terigu (`TepungTerigu`) **[inferensi]**, Tomat (`Tomat`) **[inferensi]**

### Aksioma penyebab perbedaan

Aksioma **`rdfs:subClassOf`** (aturan OWL 2 RL `cax-sco`): `Sayuran`, `Rempah`, dan `BahanPokok` adalah subkelas dari `BahanNabati`. Sesuai konvensi ontologi, setiap individu hanya diberi kelas paling spesifik sehingga tidak ada individu yang ditulis langsung bertipe `BahanNabati` (hasil tanpa reasoning = 0). Setelah reasoning, seluruh 28 individu dari ketiga subkelas tersebut disimpulkan bertipe `kuliner:BahanNabati`.

## CQ4: Resep apa saja yang dimasak dengan teknik T?

- **File kueri:** `queries/cq/cq04_resep_per_teknik.rq`
- **Kolom hasil:** `?resep`
- **Parameter uji:** `?teknik = kuliner:Direbus`
- **Teknik / aksioma:** Properti invers (`owl:inverseOf`)

### Kueri SPARQL

```sparql
# CQ4: Resep apa saja yang dimasak dengan teknik T?
SELECT DISTINCT ?resep WHERE {
    ?teknik kuliner:diterapkanPada ?resep .
}
ORDER BY ?resep
```

### Hasil tanpa reasoning (0 baris)

*(0 hasil — tidak ada baris)*

### Hasil dengan reasoning (7 baris)

Ayam tuturuga (`AyamTuturuga`) **[inferensi]**, Brenebon (`Brenebon`) **[inferensi]**, Es brenebon (`EsBrenebon`) **[inferensi]**, Ikan kuah asam (`IkanKuahAsam`) **[inferensi]**, Mie cakalang (`MieCakalang`) **[inferensi]**, Saraba (`Saraba`) **[inferensi]**, Tinutuan (Bubur Manado) (`Tinutuan`) **[inferensi]**

### Aksioma penyebab perbedaan

`kuliner:diterapkanPada` dideklarasikan sebagai **`owl:inverseOf`** `kuliner:dimasakDengan` (aturan OWL 2 RL `prp-inv1`/`prp-inv2`). Di file `.owl`, hanya arah `Resep dimasakDengan TeknikMasak` yang ditulis eksplisit sehingga kueri tanpa reasoning mengembalikan 0 hasil. Setelah reasoning, semua pasangan terbalik `Direbus diterapkanPada <Resep>` diturunkan otomatis (7 resep).

## CQ5: Berapa jumlah resep di setiap kategori?

- **File kueri:** `queries/cq/cq05_jumlah_per_kategori.rq`
- **Kolom hasil:** `?kategori`, `?jumlah`
- **Parameter uji:** *(tanpa parameter)*
- **Teknik / aksioma:** Agregasi `COUNT(DISTINCT ?resep)` + `GROUP BY` + `FILTER`

### Kueri SPARQL

```sparql
# CQ5: Berapa jumlah resep di setiap kategori?
SELECT ?kategori (COUNT(DISTINCT ?resep) AS ?jumlah) WHERE {
    ?kategori rdfs:subClassOf kuliner:Resep .
    FILTER(?kategori != kuliner:Resep && ?kategori != owl:Nothing)
    ?resep a ?kategori .
}
GROUP BY ?kategori
ORDER BY DESC(?jumlah) ?kategori
```

### Hasil tanpa reasoning (4 baris)

| kategori | jumlah |
| --- | --- |
| Makanan Utama (`MakananUtama`) | 11 |
| Kudapan (`Kudapan`) | 7 |
| Minuman (`Minuman`) | 3 |
| Hidangan Pendamping (`HidanganPendamping`) | 2 |

### Hasil dengan reasoning (4 baris)

| kategori | jumlah |
| --- | --- |
| Makanan Utama (`MakananUtama`) | 11 |
| Kudapan (`Kudapan`) | 7 |
| Minuman (`Minuman`) | 3 |
| Hidangan Pendamping (`HidanganPendamping`) | 2 |

### Aksioma penyebab perbedaan

Tidak ada perbedaan jumlah hasil (sama-sama 4 kategori dengan total 23 resep) karena setiap resep sudah ditulis langsung pada subkelas kategori spesifiknya (`MakananUtama`, `Kudapan`, `Minuman`, `HidanganPendamping`). Klausa `FILTER(?kategori != kuliner:Resep && ?kategori != owl:Nothing)` menjaga agar inferensi refleksif `Resep rdfs:subClassOf Resep` pada OWL 2 RL tidak ikut terhitung sebagai kategori tersendiri.

## CQ6: Resep mana yang tingkat pedasnya >= P dan harganya <= H?

- **File kueri:** `queries/cq/cq06_cari_resep.rq`
- **Kolom hasil:** `?resep`, `?pedas`, `?harga`
- **Parameter uji:** `?minPedas = 2`, `?maksHarga = 35000`
- **Teknik / aksioma:** Property path (`a/rdfs:subClassOf*`) + `FILTER` numerik (`>=`, `<=`, `BOUND`)

### Kueri SPARQL

```sparql
# CQ6: Resep mana yang tingkat pedasnya >= P dan harganya <= H?
SELECT DISTINCT ?resep ?pedas ?harga WHERE {
    ?resep a/rdfs:subClassOf* kuliner:Resep ;
           kuliner:tingkatPedas ?pedas ;
           kuliner:hargaPerkiraan ?harga .
    FILTER(!BOUND(?minPedas) || ?pedas >= ?minPedas)
    FILTER(!BOUND(?maksHarga) || ?harga <= ?maksHarga)
}
ORDER BY ?harga DESC(?pedas) ?resep
```

### Hasil tanpa reasoning (7 baris)

| resep | pedas | harga |
| --- | --- | --- |
| Panada (`Panada`) | 2 | 5000 |
| Gohu (`Gohu`) | 3 | 10000 |
| Tumis bunga pepaya (`TumisBungaPepaya`) | 2 | 15000 |
| Nasi goreng roa (`NasiGorengRoa`) | 2 | 25000 |
| Nasi kuning Manado (`NasiKuningManado`) | 2 | 25000 |
| Cakalang rica-rica (`CakalangRicaRica`) | 4 | 35000 |
| Ikan kuah asam (`IkanKuahAsam`) | 2 | 35000 |

### Hasil dengan reasoning (7 baris)

| resep | pedas | harga |
| --- | --- | --- |
| Panada (`Panada`) | 2 | 5000 |
| Gohu (`Gohu`) | 3 | 10000 |
| Tumis bunga pepaya (`TumisBungaPepaya`) | 2 | 15000 |
| Nasi goreng roa (`NasiGorengRoa`) | 2 | 25000 |
| Nasi kuning Manado (`NasiKuningManado`) | 2 | 25000 |
| Cakalang rica-rica (`CakalangRicaRica`) | 4 | 35000 |
| Ikan kuah asam (`IkanKuahAsam`) | 2 | 35000 |

### Aksioma penyebab perbedaan

Tidak ada perbedaan antara tanpa dan dengan reasoning (sama-sama 6 resep) karena sifat datatype property (`tingkatPedas`, `hargaPerkiraan`) sudah eksplisit dan kueri memakai property path `a/rdfs:subClassOf* kuliner:Resep`. Klausa `!BOUND(...)` memungkinkan parameter opsional sehingga kueri aman dijalankan meski hanya salah satu atau tidak ada filter yang diisi.

## CQ7: Kuliner khas apa saja dari daerah D?

- **File kueri:** `queries/cq/cq07_kuliner_per_daerah.rq`
- **Kolom hasil:** `?resep`
- **Parameter uji:** `?daerah = kuliner:KotaManado`
- **Teknik / aksioma:** Properti invers (`owl:inverseOf`)

### Kueri SPARQL

```sparql
# CQ7: Kuliner khas apa saja dari daerah D?
SELECT DISTINCT ?resep WHERE {
    ?daerah kuliner:memilikiKulinerKhas ?resep .
}
ORDER BY ?resep
```

### Hasil tanpa reasoning (0 baris)

*(0 hasil — tidak ada baris)*

### Hasil dengan reasoning (12 baris)

Ayam tuturuga (`AyamTuturuga`) **[inferensi]**, Es brenebon (`EsBrenebon`) **[inferensi]**, Gohu (`Gohu`) **[inferensi]**, Klappertaart (`Klappertaart`) **[inferensi]**, Mie cakalang (`MieCakalang`) **[inferensi]**, Nasi goreng roa (`NasiGorengRoa`) **[inferensi]**, Nasi kuning Manado (`NasiKuningManado`) **[inferensi]**, Panada (`Panada`) **[inferensi]**, Pisang goroho goreng (`PisangGorohoGoreng`) **[inferensi]**, Saraba (`Saraba`) **[inferensi]**, Tinutuan (Bubur Manado) (`Tinutuan`) **[inferensi]**, Tumis kangkung (`TumisKangkung`) **[inferensi]**

### Aksioma penyebab perbedaan

`kuliner:memilikiKulinerKhas` dideklarasikan sebagai **`owl:inverseOf`** `kuliner:berasalDari` (aturan OWL 2 RL `prp-inv1`/`prp-inv2`). Karena hanya `Resep berasalDari Daerah` yang ditulis eksplisit, kueri tanpa reasoning menghasilkan 0 baris. Setelah reasoning, 11 resep khas Kota Manado disimpulkan melalui `KotaManado memilikiKulinerKhas <Resep>`.

## CQ8: Sajian apa yang cocok dipadukan dengan X?

- **File kueri:** `queries/cq/cq08_pasangan_sajian.rq`
- **Kolom hasil:** `?pasangan`
- **Parameter uji:** `?item = kuliner:SambalRoa`
- **Teknik / aksioma:** Properti simetris (`owl:SymmetricProperty`)

### Kueri SPARQL

```sparql
# CQ8: Sajian apa yang cocok dipadukan dengan X?
SELECT DISTINCT ?pasangan WHERE {
    ?item kuliner:cocokDisajikanDengan ?pasangan .
}
ORDER BY ?pasangan
```

### Hasil tanpa reasoning (0 baris)

*(0 hasil — tidak ada baris)*

### Hasil dengan reasoning (2 baris)

Pisang goroho goreng (`PisangGorohoGoreng`) **[inferensi]**, Tinutuan (Bubur Manado) (`Tinutuan`) **[inferensi]**

### Aksioma penyebab perbedaan

`kuliner:cocokDisajikanDengan` dideklarasikan sebagai **`owl:SymmetricProperty`** (aturan OWL 2 RL `prp-symp`). Di ontologi, fakta ditulis satu arah: `Tinutuan cocokDisajikanDengan SambalRoa` dan `PisangGorohoGoreng cocokDisajikanDengan SambalRoa`. Tanpa reasoning, mencari pasangan untuk `SambalRoa` menghasilkan 0 baris; setelah reasoning, arah sebaliknya disimpulkan sehingga 2 pasangan ditemukan.
