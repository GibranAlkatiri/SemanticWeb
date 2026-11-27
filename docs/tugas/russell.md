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

## Persiapan (± 15 menit)

```bash
git clone https://github.com/GibranAlkatiri/SemanticWeb.git
cd SemanticWeb
pip install -r requirements-dev.txt
python -m pytest -q          # harus lulus
python app.py                # buka http://127.0.0.1:5000
git switch -c russell/route-resep
```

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
RANCANGAN bagian 4. Sambil menunggu, kerjakan route 5–7 lebih dulu, atau buat sementara
kueri di `queries/web/` lalu ganti ke `cq/` setelah PR Aldias masuk.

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
- [ ] Screenshot tiap halaman di deskripsi PR (dipakai Aldias untuk laporan)
- [ ] Siap menjelaskan route & fitur graf saat presentasi

## Jadwal

| Kapan | Target |
|---|---|
| s.d. Sel 1 Des | PR #1: route 1–4 (`russell/route-resep`) |
| s.d. Jum 4 Des | PR #2: `/perbandingan` + `/cari`; PR #3: `/graf` |
| Sab 5 – Min 6 Des | Perbaikan dari hasil uji Aldias |
