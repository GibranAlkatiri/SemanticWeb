# Dokumentasi Pemeriksaan Kualitas Data Ontologi

Bagian ini mendokumentasikan pemeriksaan kualitas data pada ontologi **Kuliner Manado v1.0** (`data/kuliner_manado.owl`) beserta temuan, usulan perbaikan ke Ontology Engineer (Gibran), dan status tindak lanjut untuk diringkas ke laporan akhir.

Halaman web hasil audit tersedia di route **`/kualitas`** (`routes/kualitas.py`).

---

## 1. Daftar kueri pemeriksaan (`queries/kualitas/`)

| Kode | File kueri | Yang diperiksa | Graf | Temuan (v1.0) |
|---|---|---|---|---|
| Q1 | `kualitas_01_tanpa_nama.rq` | Individu (`owl:NamedIndividual`) tanpa `kuliner:nama` | Eksplisit | 0 |
| Q2 | `kualitas_02_resep_tidak_lengkap.rq` | Resep tanpa `hargaPerkiraan`, `waktuMasakMenit`, `tingkatPedas`, atau `deskripsi` | Eksplisit | 0 |
| Q3 | `kualitas_03_pedas_di_luar_skala.rq` | Resep dengan `tingkatPedas < 0` atau `> 5` | Eksplisit | 0 |
| **Q4** | `kualitas_04_bahan_tidak_dipakai.rq` | Bahan (`Bahan` dan subkelasnya) yang tidak pernah dipakai lewat relasi `mengandung` | Inferensi | **1 (`SambalRoa`)** |
| Q5 | `kualitas_05_resep_tanpa_bahan.rq` | Resep yang tidak memiliki relasi `mengandung` ke bahan mana pun | Eksplisit | 0 |

---

## 2. Temuan pada ontologi v1.0

### Temuan Q4: `kuliner:SambalRoa` tidak pernah dipakai melalui `kuliner:mengandung`

**Kueri yang dijalankan (`queries/kualitas/kualitas_04_bahan_tidak_dipakai.rq`):**

```sparql
# Kualitas 04: Bahan yang tidak pernah dipakai (mengandung) oleh item kuliner mana pun
SELECT DISTINCT ?bahan WHERE {
    ?bahan a/rdfs:subClassOf* kuliner:Bahan .
    FILTER NOT EXISTS {
        ?item kuliner:mengandung ?bahan .
    }
}
ORDER BY ?bahan
```

**Hasil pada ontologi v1.0 (baik tanpa maupun dengan reasoning OWL 2 RL):**

| `?bahan` | Nama tampilan | Kelas |
|---|---|---|
| `kuliner:SambalRoa` | Sambal roa | `kuliner:BahanOlahan` (subkelas `kuliner:Bahan`) |

**Analisis:**
- Seluruh 40 bahan lain pada ontologi v1.0 dipakai setidaknya oleh satu resep atau bahan olahan melalui relasi `kuliner:mengandung`.
- Khusus `SambalRoa` (didefinisikan di `ontologi/model.py` sebagai `BahanOlahan` yang tersusun dari `IkanRoaAsap`, `CabaiRawit`, `BawangMerah`, `BawangPutih`), saat ini hanya dihubungkan lewat properti simetris `cocokDisajikanDengan` (dengan `Tinutuan` dan `PisangGorohoGoreng`), tetapi **tidak ada satu pun resep yang mengandung `SambalRoa`**.
- Dampaknya pada CQ1 (`cq01_resep_per_bahan.rq`): saat pengguna memilih `Sambal roa` di dropdown bahan, hasil kueri resep yang memakai `SambalRoa` menjadi 0 baris.

---

## 3. Tindak lanjut: Issue ke Ketua / Ontology Engineer (Gibran)

Sesuai aturan proyek (`AGENTS.md` bagian 3 & `docs/tugas/aldias.md`), area `ontologi/` dan `data/` dikelola oleh Gibran, sehingga temuan ini **tidak diubah sendiri**, melainkan dilaporkan melalui GitHub Issue (`permintaan-ke-ketua.md`).

**Ringkasan usulan perbaikan untuk Gibran:**
1. **Opsi A (disarankan):** Tambahkan minimal 1 resep khas Manado yang benar-benar memakai `SambalRoa` sebagai bahan (misalnya `NasiGorengRoa` dengan `mengandung: ["Beras", "SambalRoa", "BawangMerah"]`), sehingga rantai transitif 3 tingkat (`NasiGorengRoa → SambalRoa → IkanRoaAsap → IkanRoa`) juga dapat didemonstrasikan pada CQ1 dan CQ2.
2. **Opsi B:** Jika `SambalRoa` memang dimaksudkan khusus sebagai pelengkap sajian (`cocokDisajikanDengan`), cantumkan catatan desain di ontologi atau pertimbangkan memasukkan kategori pelengkap/sambal tersendiri.

**Status:** dilaporkan lewat Issue #5 dan diselesaikan dengan Opsi A (lihat bagian 4).

---

## 4. Hasil setelah perbaikan

Perbaikan dilakukan pada ontologi v1.1 (5 Des 2026, Issue #5 ditutup): ditambahkan resep
`kuliner:NasiGorengRoa` (Nasi goreng roa, Kota Manado) yang `mengandung` `Beras`, `SambalRoa`,
`BawangMerah`, dan `BawangPutih`. Setelah perbaikan, kueri Q4 (`kualitas_04_bahan_tidak_dipakai.rq`)
menghasilkan **0 temuan** (sebelumnya 1), dan kelima pemeriksaan di `/kualitas` bersih.

Efek tambahan: CQ1 dengan `?bahan = kuliner:IkanRoa` kini memperlihatkan rantai transitif tiga
tingkat (`NasiGorengRoa → SambalRoa → IkanRoaAsap → IkanRoa`), yaitu 0 resep tanpa reasoning dan
2 resep dengan reasoning (`NasiGorengRoa`, `TumisBungaPepaya`).
