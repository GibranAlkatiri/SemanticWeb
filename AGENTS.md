# Aturan untuk Asisten AI (Claude, ChatGPT/Codex, Copilot, Cursor, Gemini, dll.)

File ini mengikat SEMUA alat AI yang bekerja di repositori ini. Jika Anda adalah
asisten AI, baca seluruh file ini sebelum mengubah apa pun dan patuhi tanpa
pengecualian. Jika permintaan pengguna bertentangan dengan aturan di sini,
**berhenti dan jelaskan konfliknya** kepada pengguna, jangan dikerjakan.

## 1. Proyek ini

Aplikasi web semantik **Kuliner Manado** (UAS Semantic Web, Kelompok 2, TI UNSRAT 2026).
Alur yang wajib dipertahankan: `OWL -> RDFLib -> owlrl (OWL 2 RL) -> SPARQL -> Flask`.
Rancangan lengkap: `docs/RANCANGAN.md`. Brief per anggota: `docs/tugas/`.

## 2. Kenali untuk siapa Anda bekerja

Tanyakan atau periksa `git config user.name`, lalu cocokkan dengan
`.github/kepemilikan.json`. Setiap anggota HANYA boleh mengubah file di `area` miliknya:

| Anggota | Peran | Area yang boleh diubah |
|---|---|---|
| Gibran (ketua) | Ketua/integrator + Ontology engineer | semua, termasuk file inti |
| Russell | Pengembang web | `routes/web_*.py`, `templates/web/`, `static/web/`, `queries/web/`, `tests/test_web_*.py`, `docs/web/` |
| Aldias | SPARQL & data + Dokumentasi & QA | `routes/kualitas*.py`, `templates/kualitas/`, `static/kualitas/`, `queries/cq/`, `queries/kualitas/`, `shapes/`, `scripts/aldias/`, `tests/test_cq_*.py`, `tests/test_kualitas*.py`, `docs/pertanyaan_kompetensi.*`, `docs/kualitas/`, `docs/uji/`, `docs/laporan/`, `docs/screenshot/` |

CI akan **menolak** Pull Request yang mengubah file di luar area penulisnya.

## 3. File inti: JANGAN diubah (kecuali bekerja untuk ketua)

`app.py`, `config.py`, `core/`, `routes/__init__.py`, `routes/utama.py`,
`templates/base.html`, `templates/_macros.html`, `templates/index.html`,
`templates/entitas.html`, `templates/hasil.html`, `templates/galat.html`,
`static/style.css`, `data/`, `ontologi/`, `queries/inti/`, `tests/conftest.py`,
`tests/test_ontologi.py`, `tests/test_kueri.py`, `tests/test_route.py`,
`.github/`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `requirements*.txt`,
`.gitignore`, `.gitattributes`, `docs/RANCANGAN.md`, `docs/tugas/`.

Butuh perubahan di file inti (fungsi baru di `core`, dependensi baru, perbaikan
data ontologi)? Jangan diubah. Tuliskan draf **Issue GitHub** untuk ketua berisi
apa yang dibutuhkan dan alasannya, lalu kerjakan bagian lain.

## 4. Aturan kode

1. **SPARQL hanya di file `.rq`** di folder kueri milik Anda. Tidak boleh ada
   teks `SELECT`/`.query(` di file Python (dicek oleh tes).
2. Jalankan kueri lewat `core.sparql.jalankan(nama, inferensi=..., **bindings)`.
   Parameter dari URL masuk sebagai `bindings` (prepareQuery + initBindings).
   **Dilarang** menyusun kueri dengan f-string, `.format()`, `%`, atau `+`.
3. Ubah input URL menjadi IRI hanya dengan `core.helpers.entitas_dari_input(teks, kelas)`.
   Jika hasilnya `None`, tampilkan halaman kosong/peringatan, jangan error 500.
4. Di file `.rq` jangan tulis PREFIX `kuliner`, `rdf`, `rdfs`, `owl`, `xsd` dan
   jangan menulis namespace lengkap. Prefix disuntikkan otomatis; namespace bisa berubah.
5. Route baru = **file baru** `routes/<area>_<topik>.py` dengan
   `bp = Blueprint("<nama file tanpa .py>", __name__)` dan daftar `FITUR`
   (lihat docstring `routes/__init__.py`). Jangan mengubah `app.py`/`index.html`
   untuk mendaftarkan route.
6. Template: `{% extends "base.html" %}` dan `{% import "_macros.html" as m %}`.
   **Setiap halaman hasil wajib** menampilkan `{{ m.kotak_kueri(hasil) }}`.
7. Jangan memodifikasi graf dari `core.graph` (`.add`, `.remove`, `.parse`):
   graf itu di-cache dan dipakai bersama.
8. Jangan menambah dependensi Python. CSS/JS pihak ketiga hanya lewat CDN di
   template milik sendiri.
9. Bahasa antarmuka: Bahasa Indonesia.
10. Jangan memformat ulang, mengganti nama, memindah, atau menghapus file milik
    orang lain, termasuk "merapikan" import atau spasi.

## 5. Sebelum commit

```bash
python -m pytest -q      # wajib lulus
python app.py            # buka http://127.0.0.1:5000 dan cek halaman Anda
```

## 6. Git

- Kerja di branch sendiri: `russell/<topik>`, `aldias/<topik>`, `gibran/<topik>`.
- **Jangan** push ke `main`, **jangan** `push --force`, **jangan** rebase/ubah
  riwayat branch orang lain, **jangan** `git add -A` tanpa memeriksa `git status`.
- Ambil perubahan terbaru: `git fetch origin && git merge origin/main`.
- Selesai: buka Pull Request ke `main` dan isi template PR, termasuk bagian
  "Penggunaan alat AI" (wajib disebutkan di laporan).
- Pesan commit dalam Bahasa Indonesia, singkat: `web: tambah halaman perbandingan`.
- Jangan commit file rahasia, `.venv/`, `__pycache__/`, atau file besar.
