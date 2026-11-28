# Brief Tugas: Aldias Rezky Kumayas, SPARQL & Data + Dokumentasi & QA

Peran: **SPARQL & data** + **Dokumentasi & QA** · Fitur pilihan: **Validasi SHACL** · Branch: `aldias/<topik>`

Baca dulu: [`docs/RANCANGAN.md`](../RANCANGAN.md) (bagian 3–5 dan 7) dan [`AGENTS.md`](../../AGENTS.md).

## Area file kamu (hanya ini yang boleh diubah)

```
queries/cq/            queries/kualitas/      shapes/
routes/kualitas*.py    templates/kualitas/    static/kualitas/
scripts/aldias/        tests/test_cq_*.py     tests/test_kualitas*.py
docs/pertanyaan_kompetensi.*   docs/kualitas/   docs/uji/   docs/laporan/   docs/screenshot/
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
| 5 | `aldias/uji` | Bagian 4: daftar uji + screenshot (mulai setelah route Russell masuk) | `docs/uji/daftar_uji.md` |
| 6 | `aldias/laporan` | Bagian 4: laporan + PDF | `docs/laporan/Laporan_Kelompok2.pdf` |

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
# 1 6 {...}  -> tanpa reasoning 1 resep, dengan reasoning 6 resep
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
   (sertakan screenshot sebelum dan sesudah).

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

## Bagian 4: Dokumentasi & QA (mulai Jum 4 Des)

- `docs/uji/daftar_uji.md`: tabel uji tiap route (langkah, input, hasil yang diharapkan, hasil nyata, lulus/gagal).
- `docs/screenshot/`: screenshot setiap fitur, termasuk perbandingan tanpa vs dengan reasoning.
  Nama file: `01-beranda.png`, `02-resep-per-bahan.png`, …
- `docs/laporan/LAPORAN.md` → ekspor PDF **maks. 10 halaman** `docs/laporan/Laporan_Kelompok2.pdf`.
  Isi: domain & pertanyaan kompetensi, diagram kelas (dari Gibran: `docs/diagram/`), aksioma dan
  inferensinya, fitur, pemeriksaan kualitas, pembagian kerja, **penggunaan alat AI**
  (ambil dari bagian "Penggunaan alat AI" di setiap PR).

## Kriteria selesai

- [ ] 8 kueri CQ jalan; ≥2 berbeda sebelum/sesudah reasoning dan dijelaskan aksiomanya; ada FILTER, COUNT/GROUP BY, dan property path
- [ ] ≥1 kueri kualitas dengan temuan + perbaikan terdokumentasi
- [ ] `/kualitas` dan `/validasi` jalan, kartu muncul di halaman utama
- [ ] Daftar uji, screenshot, laporan PDF ≤10 halaman
- [ ] `python -m pytest -q` lulus
- [ ] Siap menjelaskan kueri, kualitas data, dan SHACL saat presentasi

## Jadwal

| Kapan | Target |
|---|---|
| s.d. Sel 1 Des | PR #1: CQ1–CQ8 + `docs/pertanyaan_kompetensi.md` (**checkpoint 1**) |
| s.d. Jum 4 Des | PR #2: kualitas data + `/kualitas`; PR #3: SHACL + `/validasi` |
| Sab 5 – Min 6 Des | Uji semua fitur, screenshot, daftar uji |
| Sen 7 Des | Laporan PDF |
