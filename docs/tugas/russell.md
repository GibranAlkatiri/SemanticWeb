# Brief Tugas: Russell Imanuel Ruru, Pengembang Web

Peran: **Pengembang web** · Fitur pilihan: **Visualisasi graf** · Branch: `russell/<topik>`

Baca dulu: [`docs/RANCANGAN.md`](../RANCANGAN.md) (bagian 3–7) dan [`AGENTS.md`](../../AGENTS.md).

## Area file kamu (hanya ini yang boleh diubah)

```
routes/web_*.py        templates/web/        static/web/
queries/web/           tests/test_web_*.py   docs/web/
```

File inti (`core/`, `app.py`, `templates/base.html`, `_macros.html`, `index.html`, `static/style.css`, …)
**cukup dipakai, jangan diubah**. Butuh sesuatu di sana? Buka Issue untuk Gibran.

## Persiapan

Ikuti [`AGENTS.md`](../../AGENTS.md) bagian 0.2 (clone, `.venv`, pasang dependensi, tes).
Login GitHub kamu: `raselimanuel`.

## PR FINAL 7 DES (berlaku sekarang, mengalahkan tabel "Urutan kerja" di bawah)

> Langkah 1 (`/resep-per-bahan`, `/bahan-resep`, `/bahan-resep/inferensi`,
> `/resep-per-teknik`) sudah di-merge ke `main` lewat PR #6. Langkah 5 juga sudah selesai
> (kueri sementara `queries/web/cq*.rq` sudah dihapus). Code freeze Selasa 8 Des 21.00 WITA,
> jadi **semua sisa pekerjaan Russell dikirim dalam SATU Pull Request terakhir**.
>
> **Batas: PR dibuka paling lambat Selasa 8 Des 12.00 WITA.**
>
> | Isi PR final | Route | File | Kueri |
> |---|---|---|---|
> | Langkah 2 (sudah ada di branch `russell/perbandingan`) | `/perbandingan` | `routes/web_perbandingan.py`, `templates/web/perbandingan.html`, `static/web/perbandingan.*` | CQ1, 2, 3, 4, 7, 8 lewat `sparql.bandingkan()` |
> | Langkah 3 | `/cari` | `routes/web_cari.py` (+ template di `templates/web/` jika perlu) | `cq/cq06_cari_resep` (binding `minPedas`, `maksHarga`; kolom `resep`, `pedas`, `harga`) |
> | Langkah 4 (fitur pilihan) | `/graf` | `routes/web_graf.py`, `templates/web/graf.html`, `static/web/graf.*` | `queries/web/graf_relasi.rq` (buatan kamu) |
> | Tes | | `tests/test_web_perbandingan.py` (sudah ada), `tests/test_web_cari.py`, `tests/test_web_graf.py` | |
>
> **Cara kerja (untuk asisten AI):**
>
> 1. `git fetch origin` lalu `git switch -c russell/final origin/russell/perbandingan`
>    (branch baru yang **melanjutkan** isi `russell/perbandingan`, jangan mulai dari nol),
>    lalu `git merge origin/main`.
> 2. Tambahkan `/cari` dan `/graf` sesuai tabel "Yang harus dibuat" dan "Pola kode" di bawah.
>    Boleh beberapa commit, tetapi **semuanya di branch `russell/final`**.
> 3. Sebelum push: `PY -m pytest -q` lulus, `PY app.py` lalu buka ketiga halaman
>    (`/perbandingan`, `/cari`, `/graf`), dan cek kepemilikan file (AGENTS.md 0.4 langkah 4)
>    dengan `PR_AUTHOR=raselimanuel`.
> 4. `git push -u origin russell/final`, lalu buka **satu** PR:
>    `https://github.com/GibranAlkatiri/SemanticWeb/compare/main...russell/final?expand=1`.
>    Isi template PR lengkap, termasuk bagian "Penggunaan alat AI". Screenshot tidak wajib
>    (Jenifa yang mengambil screenshot untuk laporan).
> 5. Branch `russell/perbandingan` tidak perlu dibuatkan PR sendiri; isinya ikut di `russell/final`.
>
> Setelah PR final di-merge, pekerjaan kode Russell **selesai**. Yang tersisa hanya siap
> menjelaskan route & fitur graf saat presentasi. Langkah 6 (perbaikan dari temuan uji
> Jenifa) hanya dikerjakan jika ketua memintanya.

## Urutan kerja

Satu baris = satu branch = satu Pull Request, dikerjakan berurutan. Sebuah langkah
**selesai** jika file di kolom terakhir sudah ada di `main` (PR sudah di-merge ketua).

| # | Branch | Yang dibuat | Tanda selesai di `main` |
|---|---|---|---|
| 1 | `russell/route-resep` | Route 1–4 (tabel di bawah) | `routes/web_resep.py` |
| 2 | `russell/perbandingan` | Route 5 `/perbandingan` | `routes/web_perbandingan.py` |
| 3 | `russell/cari` | Route 6 `/cari` | `routes/web_cari.py` |
| 4 | `russell/graf` | Route 7 `/graf` (fitur pilihan) | `routes/web_graf.py` |
| 5 | `russell/pakai-cq` | Hanya jika langkah 1–3 memakai kueri sementara: ganti ke `cq/…` milik Aldias dan hapus kueri sementara | tidak ada lagi file `queries/web/cq*.rq` |
| 6 | `russell/perbaikan-<topik>` | Perbaikan dari Issue "Temuan uji" Jenifa (QA) | Issue terkait ditutup |

**Kueri `cq/` belum ada di `main`?** Jangan menunggu. Buat kueri sementara di
`queries/web/` dengan nama, variabel binding, dan kolom hasil **persis** seperti
kontrak RANCANGAN bagian 4 (mis. `queries/web/cq01_resep_per_bahan.rq`), panggil
`sparql.jalankan("web/cq01_resep_per_bahan", ...)`, dan tulis di deskripsi PR bahwa
kueri itu sementara. Setelah PR Aldias masuk, kerjakan langkah 5.

## Yang harus dibuat

| # | Route | File | Isi | Kueri |
|---|---|---|---|---|
| 1 | `/resep-per-bahan?id=<Bahan>` | `routes/web_resep.py` | Resep yang memakai bahan, **tanpa** reasoning | `cq/cq01_resep_per_bahan` |
| 2 | `/bahan-resep?id=<Resep>` | `routes/web_resep.py` | Bahan langsung sebuah resep, **tanpa** reasoning | `cq/cq02_bahan_per_resep` |
| 3 | `/bahan-resep/inferensi?id=<Resep>` | `routes/web_resep.py` | Bahan langsung + tidak langsung, **dengan** reasoning | `cq/cq02_bahan_per_resep` |
| 4 | `/resep-per-teknik?id=<TeknikMasak>` | `routes/web_resep.py` | Resep per teknik masak (memakai invers `diterapkanPada`) | `cq/cq04_resep_per_teknik` |
| 5 | `/perbandingan` | `routes/web_perbandingan.py` | **Wajib.** Pilih CQ + parameter → dua kolom: tanpa vs dengan reasoning. Baris yang hanya muncul setelah reasoning diberi warna/lencana inferensi. Tampilkan aksioma penyebabnya (subClassOf / transitif / inverse / symmetric). | CQ1, 2, 3, 4, 7, 8 lewat `sparql.bandingkan()` |
| 6 | `/cari` | `routes/web_cari.py` | Form: tingkat pedas minimal + harga maksimal → tabel resep | `cq/cq06_cari_resep` |
| 7 | `/graf` | `routes/web_graf.py` | **Fitur pilihan.** Graf entitas & relasi dengan vis-network (CDN). Warna tepi eksplisit ≠ inferensi, ada legenda dan tombol tampilkan/sembunyikan inferensi. | `queries/web/graf_relasi.rq` (buatan kamu) |

Kueri `cq/*` ditulis Aldias. Kontraknya (nama file, variabel binding, kolom hasil) ada di
RANCANGAN bagian 4. Jika belum ada di `main`, pakai kueri sementara (lihat "Urutan kerja").

## Pola kode (salin dan sesuaikan)

```python
# routes/web_resep.py
from flask import Blueprint, redirect, render_template, request, url_for
from core import helpers, sparql

bp = Blueprint("web_resep", __name__)      # nama = nama file

FITUR = [{
    "judul": "Resep yang memakai bahan",
    "deskripsi": "Cari resep berdasarkan bahan (fakta eksplisit).",
    "endpoint": "web_resep.resep_per_bahan",
    "pilihan": "Bahan",                     # dropdown otomatis diisi dari graf inferensi
    "param": "id",
    "inferensi": False,
    "urutan": 10,
    "pemilik": "Russell",
}]

@bp.route("/resep-per-bahan")
def resep_per_bahan():
    bahan = helpers.entitas_dari_input(request.args.get("id"), kelas="Bahan")
    if bahan is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq01_resep_per_bahan", inferensi=False, bahan=bahan)
    return render_template("hasil.html",
                           judul=f"Resep yang memakai {helpers.label(bahan)}",
                           keterangan="Hanya fakta eksplisit di file .owl.",
                           hasil=hasil)
```

- `f"..."` boleh untuk **judul halaman**, tetapi **tidak boleh** untuk menyusun SPARQL.
- Untuk tampilan khusus buat `templates/web/<nama>.html`:

```jinja
{% extends "base.html" %}
{% import "_macros.html" as m %}
{% block isi %}
  <h1>{{ judul }}</h1>
  {{ m.tabel(hasil) }}
  {{ m.kotak_kueri(hasil) }}     {# WAJIB di setiap halaman hasil #}
{% endblock %}
```

- Perbandingan: `cmp = sparql.bandingkan("cq/cq01_resep_per_bahan", kolom="resep", bahan=x)`
  memberi `cmp["tanpa"]`, `cmp["dengan"]`, `cmp["hanya_inferensi"]` (himpunan nilai baru).
- Graf: tanda inferensi per triple ada di `core.graph.adalah_inferensi(s, p, o)`.
  Kirim data ke JS dengan `{{ data | tojson }}`. Jangan memodifikasi graf.
- Parameter angka (`/cari`): ubah dengan `int(...)` di dalam `try/except`, lalu kirim ke
  `sparql.jalankan(..., minPedas=3, maksHarga=30000)`. Angka otomatis menjadi `xsd:integer`.

## Kriteria selesai

- [ ] 7 route di atas jalan, tiap route punya kartu di halaman utama (`FITUR`)
- [ ] Setiap halaman hasil menampilkan kueri SPARQL (`m.kotak_kueri`)
- [ ] Halaman perbandingan menjelaskan aksioma penyebab perbedaan
- [ ] Graf membedakan warna triple eksplisit vs inferensi
- [ ] `python -m pytest -q` lulus; opsional tambah `tests/test_web_*.py`
- [ ] Screenshot tiap halaman di deskripsi PR (dipakai Jenifa untuk laporan)
- [ ] Siap menjelaskan route & fitur graf saat presentasi

## Jadwal

| Kapan | Target |
|---|---|
| s.d. Sel 1 Des | PR #1: route 1–4 (`russell/route-resep`) |
| s.d. Jum 4 Des | PR #2: `/perbandingan` + `/cari`; PR #3: `/graf` |
| Sab 5 – Min 6 Des | Perbaikan dari hasil uji Jenifa |
