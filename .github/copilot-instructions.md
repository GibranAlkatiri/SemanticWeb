Baca dan patuhi seluruh aturan di `AGENTS.md` (folder akar repositori) sebelum
menyarankan atau mengubah kode, dan jalankan bagian 0 ("Mulai di sini") di awal sesi. Ringkasnya:
- Ubah HANYA file di area anggota yang sedang dibantu (`.github/kepemilikan.json`).
- Jangan ubah file inti: `app.py`, `config.py`, `core/`, `routes/__init__.py`, `routes/utama.py`,
  template dasar, `static/style.css`, `data/`, `ontologi/`, `.github/`, `requirements*.txt`.
- SPARQL hanya di file `.rq`; jalankan via `core.sparql.jalankan(nama, inferensi, **bindings)`.
  Dilarang f-string/format untuk menyusun kueri.
- Route baru = file baru `routes/<area>_<topik>.py` dengan Blueprint `bp` dan daftar `FITUR`.
- Setiap halaman hasil menampilkan `{{ m.kotak_kueri(hasil) }}`.
- `python -m pytest -q` harus lulus sebelum commit. Jangan push ke main.
