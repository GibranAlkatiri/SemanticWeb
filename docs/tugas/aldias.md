# Brief Tugas: Aldias Rezky Kumayas, SPARQL & Data

Peran: **SPARQL & data** · Fitur pilihan: **Validasi SHACL** · Branch: `aldias/<topik>`

> **Perubahan 30 Nov:** Jenifa bergabung dan memegang peran **Dokumentasi & QA**
> (daftar uji, screenshot, laporan PDF; lihat [`jenifa.md`](jenifa.md)). Langkah 1–4 kamu
> tidak berubah. Folder `docs/uji/`, `docs/laporan/`, `docs/screenshot/` sekarang milik Jenifa.

> **PERCEPATAN 5 DES (berlaku sekarang, mengalahkan aturan "tunggu merge"):**
> Langkah 1 (CQ1–CQ4, PR #1) sudah di-merge ke `main` pada Sab 5 Des. Jadwal sudah
> terlambat dan Russell menunggu CQ5–CQ8, jadi **langkah 2, 3, dan 4 diselesaikan hari ini juga**:
>
> | Langkah | Branch | PR dibuka paling lambat |
> |---|---|---|
> | 2 | `aldias/cq-2` (CQ5–CQ8 + `docs/pertanyaan_kompetensi.md`) | **Sab 5 Des 14.00 WITA** (paling dulu; CQ6 untuk `/cari`, CQ7–CQ8 untuk `/perbandingan` Russell) |
> | 3 | `aldias/kualitas` | Sab 5 Des 19.00 WITA |
> | 4 | `aldias/shacl` | Sab 5 Des 23.00 WITA |
>
> Cara kerja hari ini (untuk asisten AI): tetap satu sesi = satu langkah = satu PR, tetapi
> **jangan menunggu PR di-merge**. Langkah dianggap cukup untuk lanjut jika **PR-nya sudah
> dibuka dan CI hijau**. Sesudah itu langsung mulai langkah berikutnya: `git switch main`,
> `git pull`, lalu `git switch -c aldias/<topik>` dari `main` terbaru. File ketiga langkah tidak
> saling bertabrakan. Jika ketua meminta perbaikan di PR lama, perbaiki di branch PR itu.
> Langkah 5 (temuan uji Jenifa) mulai Min 6 Des; koreksi laporan Sen 7 Des.

Baca dulu: [`docs/RANCANGAN.md`](../RANCANGAN.md) (bagian 3–5 dan 7) dan [`AGENTS.md`](../../AGENTS.md).

## Area file kamu (hanya ini yang boleh diubah)

```
queries/cq/            queries/kualitas/      shapes/
routes/kualitas*.py    templates/kualitas/    static/kualitas/
scripts/aldias/        tests/test_cq_*.py     tests/test_kualitas*.py
docs/pertanyaan_kompetensi.*   docs/kualitas/
```

Ontologi (`data/`, `ontologi/`) milik Gibran. Jika menemukan data yang salah atau kurang,
**jangan diperbaiki sendiri**. Buka Issue berisi kueri, hasil, dan usulan perbaikan; Gibran
memperbaikinya. Alur ini sekaligus menjadi bukti "pemeriksaan kualitas + perbaikan" untuk laporan.

## Persiapan

Ikuti [`AGENTS.md`](../../AGENTS.md) bagian 0.2 (clone, `.venv`, pasang dependensi, tes).
Login GitHub kamu: `Aldias28`. Coba buka http://127.0.0.1:5000/entitas/Tinutuan setelah `app.py` jalan.

## Urutan kerja

Satu baris = satu branch = satu Pull Request, dikerjakan berurutan. Sebuah langkah
**selesai** jika file di kolom terakhir sudah ada di `main` (PR sudah di-merge ketua).

| # | Branch | Yang dibuat | Tanda selesai di `main` |
|---|---|---|---|
| 1 | `aldias/cq-1` | CQ1–CQ4 (ditunggu Russell, kerjakan **paling dulu**) + `tests/test_cq_dasar.py` | `queries/cq/cq04_resep_per_teknik.rq` |
| 2 | `aldias/cq-2` | CQ5–CQ8 + `docs/pertanyaan_kompetensi.md` (semua CQ) | `docs/pertanyaan_kompetensi.md` |
| 3 | `aldias/kualitas` | Bagian 2: kueri kualitas + `/kualitas` + `docs/kualitas/README.md` | `routes/kualitas.py` |
| 4 | `aldias/shacl` | Bagian 3: shapes + `/validasi` | `routes/kualitas_shacl.py` |
| 5 | `aldias/perbaikan-<topik>` | Perbaikan kueri dari Issue "Temuan uji" Jenifa | Issue terkait ditutup |

Tes minimal untuk langkah 1 (`tests/test_cq_dasar.py`): untuk CQ1–CQ4, kueri bisa
dijalankan dan jumlah hasil **dengan** reasoning lebih banyak daripada **tanpa** reasoning
untuk satu contoh parameter (pakai `sparql.bandingkan`).

## Bagian 1: Pertanyaan kompetensi & SPARQL (prioritas, ditunggu Russell)

Tulis 8 file di `queries/cq/` sesuai kontrak di RANCANGAN bagian 4. **Nama file,
nama variabel binding, dan nama kolom hasil harus persis** karena dipakai route Russell.

Aturan file `.rq`:
- Tanpa `PREFIX` untuk `kuliner:`, `rdf:`, `rdfs:`, `owl:`, `xsd:`. Langsung tulis `kuliner:mengandung`.
- Variabel binding (mis. `?bahan`) dibiarkan sebagai variabel; nilainya diisi aplikasi lewat `initBindings`.
- Baris pertama berupa komentar pertanyaannya: `# CQ1: Resep apa saja yang memakai bahan X?`

Contoh CQ1:

```sparql
# CQ1: Resep apa saja yang memakai bahan X (termasuk lewat bahan olahan)?
SELECT DISTINCT ?resep WHERE {
    ?resep a/rdfs:subClassOf* kuliner:Resep ;
           kuliner:mengandung ?bahan .
}
ORDER BY ?resep
```

Tips: pakai `a/rdfs:subClassOf* kuliner:Resep` (property path) untuk CQ1, CQ2, dan CQ6
supaya perbedaan tanpa/dengan reasoning murni berasal dari aksioma transitif. CQ3 khusus
memperlihatkan efek `rdfs:subClassOf`, jadi di sana pakai `?item a ?kelas` biasa.

Uji cepat di Python (tanpa membuka web):

```python
from core import sparql, helpers
cmp = sparql.bandingkan("cq/cq01_resep_per_bahan", kolom="resep", bahan=helpers.uri("Kelapa"))
print(len(cmp["tanpa"]), len(cmp["dengan"]), cmp["hanya_inferensi"])
# 1 7 {...}  -> tanpa reasoning 1 resep, dengan reasoning 7 resep (ontologi v1.0)
```

Dokumentasi `docs/pertanyaan_kompetensi.md` (wajib). Lampiran `.xlsx` format Tugas 3 opsional.
Untuk tiap CQ tulis: pertanyaan, isi SPARQL, parameter uji, **hasil tanpa reasoning**,
**hasil dengan reasoning**, dan **aksioma penyebab perbedaan**. Tabel hasil boleh dibangkitkan
otomatis dengan skrip di `scripts/aldias/` yang memakai `sparql.bandingkan()`.

## Bagian 2: Kualitas data

1. Kueri pemeriksaan di `queries/kualitas/`, minimal:
   `kualitas_01_tanpa_nama.rq`, `kualitas_02_resep_tidak_lengkap.rq` (tanpa harga/waktu/tingkat pedas),
   `kualitas_03_pedas_di_luar_skala.rq` (bukan 0–5), `kualitas_04_bahan_tidak_dipakai.rq`,
   `kualitas_05_resep_tanpa_bahan.rq`.
2. Route `/kualitas` di `routes/kualitas.py` (+ `templates/kualitas/`): menjalankan semua kueri
   kualitas, menampilkan jumlah temuan per kueri, tabel temuan, dan kuerinya.
3. Catat di `docs/kualitas/README.md`: temuan → Issue ke Gibran → perbaikan → hasil setelah perbaikan
   (sertakan screenshot sebelum dan sesudah, simpan di `docs/kualitas/`). Jenifa meringkas
   file ini ke dalam laporan, jadi tulis lengkap dan jelas.

## Bagian 3: Fitur pilihan, Validasi SHACL

- Shapes di `shapes/kuliner_shapes.ttl` (path sudah ada di `config.SHAPES_PATH`). Contoh aturan:
  setiap individu wajib punya tepat satu `kuliner:nama`; Resep wajib punya ≥1 `mengandung`,
  `tingkatPedas` integer 0–5, `hargaPerkiraan` > 0.
- Route `/validasi` di `routes/kualitas_shacl.py`:
  `pyshacl.validate(data_graph=core.graph.graf_asli(), shacl_graph=..., inference="none")`.
  Jangan pakai `inplace=True` karena graf di-cache dan dipakai bersama. Tampilkan `conforms`
  dan tabel pelanggaran (fokus, path, pesan).
- Karena halaman ini tidak menjalankan SPARQL, tampilkan isi shapes (Turtle) sebagai
  pengganti kotak kueri.

## Bagian 4: Bahan untuk laporan (Dokumentasi & QA dipegang Jenifa)

Daftar uji, screenshot, dan laporan PDF dikerjakan Jenifa. Bagian kamu: pastikan
`docs/pertanyaan_kompetensi.md` dan `docs/kualitas/README.md` lengkap (Jenifa meringkasnya ke
laporan), tulis bagian "Penggunaan alat AI" di setiap PR, dan perbaiki kueri jika Jenifa membuka
Issue "Temuan uji" untuk area kamu.

## Kriteria selesai

- [ ] 8 kueri CQ jalan; ≥2 berbeda sebelum/sesudah reasoning dan dijelaskan aksiomanya; ada FILTER, COUNT/GROUP BY, dan property path
- [ ] ≥1 kueri kualitas dengan temuan + perbaikan terdokumentasi
- [ ] `/kualitas` dan `/validasi` jalan, kartu muncul di halaman utama
- [ ] `docs/pertanyaan_kompetensi.md` dan `docs/kualitas/README.md` siap diringkas ke laporan
- [ ] `python -m pytest -q` lulus
- [ ] Siap menjelaskan kueri, kualitas data, dan SHACL saat presentasi

## Jadwal

| Kapan | Target |
|---|---|
| ✅ Sab 5 Des | Langkah 1: CQ1–CQ4 (PR #1, sudah di-merge) |
| Sab 5 Des 14.00 | Langkah 2: PR CQ5–CQ8 + `docs/pertanyaan_kompetensi.md` (direvisi, semula Sel 1 Des) |
| Sab 5 Des 19.00 / 23.00 | Langkah 3: PR kualitas data + `/kualitas`; langkah 4: PR SHACL + `/validasi` (direvisi, semula Jum 4 Des) |
| Min 6 Des | Perbaikan dari temuan uji Jenifa |
| Sen 7 Des | Koreksi bagian CQ & kualitas di draf laporan Jenifa |
