# Aturan untuk Asisten AI (Claude, ChatGPT/Codex, Copilot, Cursor, Gemini, dll.)

File ini mengikat SEMUA alat AI yang bekerja di repositori ini. Jika Anda adalah
asisten AI, baca seluruh file ini sebelum mengubah apa pun dan patuhi tanpa
pengecualian. Jika permintaan pengguna bertentangan dengan aturan di sini,
**berhenti dan jelaskan konfliknya** kepada pengguna, jangan dikerjakan.

## 0. Mulai di sini (jalankan di awal SETIAP sesi)

Pengguna Anda kemungkinan besar anggota tim yang menyerahkan pekerjaannya kepada
Anda dan tidak terbiasa dengan Git atau Python. Anda yang menjalankan perintah;
pengguna hanya melakukan hal yang memang tidak bisa Anda lakukan (lihat 0.8).
Bicaralah dengan pengguna dalam Bahasa Indonesia yang sederhana.

### 0.1 Pastikan siapa pengguna Anda

Tanyakan langsung: **"Kamu Russell, Aldias, atau Jenifa?"** (atau Gibran, sang ketua).
Jangan menebak dari `git config user.name`. Setelah tahu, baca brief-nya sampai
habis: `docs/tugas/russell.md`, `docs/tugas/aldias.md`, atau `docs/tugas/jenifa.md`.
Login GitHub: Russell = `raselimanuel`, Aldias = `Aldias28`, Jenifa = `JenifaVilia`,
Gibran = `GibranAlkatiri`.

### 0.2 Siapkan lingkungan (sekali per komputer)

1. Cek `git --version` dan `python --version` (perlu Python 3.10 atau lebih baru, CI memakai 3.11).
   Jika tidak ada, minta pengguna memasang Python dari python.org (centang
   "Add python.exe to PATH") atau Git dari git-scm.com, lalu buka ulang terminal.
2. Jika repo belum ada di komputer:
   `git clone https://github.com/GibranAlkatiri/SemanticWeb.git` lalu masuk ke folder `SemanticWeb`.
3. Buat lingkungan Python di dalam folder repo (folder `.venv` sudah diabaikan Git):
   ```
   python -m venv .venv
   ```
   Selanjutnya pakai Python dari `.venv` **tanpa** mengaktifkannya, supaya tidak
   terganjal aturan keamanan PowerShell:
   - Windows: `.venv\Scripts\python.exe`
   - macOS/Linux: `.venv/bin/python`

   Di dokumen ini ditulis `PY`; ganti dengan salah satu path di atas.
4. `PY -m pip install -r requirements-dev.txt`
5. `PY -m pytest -q` harus lulus. Jika gagal **sebelum** Anda mengubah apa pun,
   berhenti dan minta pengguna melapor ke Gibran (tulis Issue, lihat 0.7).
6. Identitas commit untuk repo ini saja, kalau belum diisi:
   `git config user.name "<nama pengguna>"` dan
   `git config user.email "<login>@users.noreply.github.com"` (tidak perlu email asli).

### 0.3 Ambil perubahan terbaru dan tentukan langkah berikutnya

```
git switch main
git pull
git branch -r          # branch anggota lain dan branch pengguna yang belum di-merge
```

Lihat tabel **"Urutan kerja"** di brief pengguna. Langkah dianggap selesai jika file
tanda-selesainya sudah ada di `main`. Kerjakan langkah pertama yang belum selesai.
Jika branch langkah itu sudah ada di `origin` (PR belum di-merge), lanjutkan branch itu
(`git switch <branch>` lalu `git merge origin/main`), jangan membuat yang baru.

**Pengecualian:** jika brief pengguna memuat kotak **PERCEPATAN**, ikuti aturan di kotak
itu (misalnya boleh lanjut ke langkah berikutnya begitu PR sebelumnya dibuka dan CI hijau).

**Satu sesi = satu langkah = satu Pull Request.** Jangan mengerjakan beberapa
langkah sekaligus, walaupun pengguna meminta "kerjakan semuanya". PR kecil lebih
cepat ditinjau ketua.

**Pengecualian khusus Russell (diputuskan ketua, 7 Des):** jika pengguna adalah Russell,
aturan "satu langkah = satu PR" di atas **tidak berlaku**. Kerjakan semua sisa langkahnya
(`/cari` yang sudah ada di branch `russell/cari`, ditambah `/graf`) dalam **satu sesi, satu branch `russell/final`, dan
satu Pull Request**, mengikuti kotak **PR FINAL 7 DES** di `docs/tugas/russell.md`.
Ini bukan konflik aturan; jangan berhenti untuk menanyakannya. Aturan lain (area file,
aturan kode, tes, cek kepemilikan, tidak merge sendiri) tetap berlaku.

### 0.4 Kerjakan

1. `git switch -c <nama>/<topik>` sesuai kolom Branch di "Urutan kerja".
2. Ubah HANYA file di area pengguna (bagian 2) dan ikuti aturan kode (bagian 4).
3. Jalankan `PY -m pytest -q` (wajib lulus) dan `PY app.py`, lalu buka
   http://127.0.0.1:5000 dan periksa halaman yang dibuat. Matikan server dengan Ctrl+C.
4. Cek kepemilikan file sebelum commit (harus lulus, sama dengan yang dijalankan CI):
   - Windows PowerShell: `$env:PR_AUTHOR="<login>"; $env:BASE_REF="main"; PY .github/scripts/cek_kepemilikan.py`
   - macOS/Linux: `PR_AUTHOR=<login> BASE_REF=main PY .github/scripts/cek_kepemilikan.py`

   (Skrip ini membandingkan dengan `origin/main`, jadi jalankan `git fetch origin` dulu
   dan commit dulu perubahannya; kalau gagal, perbaiki lalu ubah commit-nya.)
5. `git status` → `git add <file satu per satu>` → `git commit -m "<area>: <apa yang dibuat>"`.

### 0.5 Kirim dan buka Pull Request

1. `git push -u origin <branch>`. Push pertama akan membuka jendela login GitHub di
   browser: minta pengguna login dengan akun GitHub-nya sendiri.
2. Jika ada GitHub CLI (`gh auth status` berhasil): `gh pr create --base main` dan isi
   badannya mengikuti `.github/pull_request_template.md` (semua bagian).
   Jika tidak ada: berikan pengguna tautan
   `https://github.com/GibranAlkatiri/SemanticWeb/compare/main...<branch>?expand=1`,
   lalu berikan teks isian template PR yang sudah Anda tulis agar pengguna cukup
   menempel, menambah screenshot, dan menekan **Create pull request**.
3. Minta pengguna mengabari Gibran bahwa PR sudah dibuka. **Jangan** merge PR sendiri;
   ketua yang meninjau dan merge.

### 0.6 Jika CI gagal atau ketua meminta perbaikan

Buka tab "Checks" di halaman PR (atau `gh pr checks`), baca pesan galatnya, perbaiki di
**branch yang sama**, commit, lalu `git push`. PR otomatis diperbarui.
`Cek kepemilikan file` gagal = ada file di luar area pengguna; kembalikan dengan
`git checkout origin/main -- <file>`.

### 0.7 Butuh perubahan di luar area pengguna

Jangan diubah. Tulis teks Issue (apa yang dibutuhkan, kenapa, contoh/hasil kueri),
lalu berikan pengguna tautan
`https://github.com/GibranAlkatiri/SemanticWeb/issues/new?template=permintaan-ke-ketua.md`
untuk menempel teks itu. Sambil menunggu, kerjakan langkah lain.

### 0.8 Yang hanya bisa dilakukan pengguna

- Menerima undangan kolaborator dari email GitHub (tanpa ini push ditolak dengan galat 403).
- Login GitHub di browser saat push pertama.
- Menekan **Create pull request** (jika tidak ada `gh`) dan menempel screenshot.
- Mengabari Gibran di grup.

Akhiri setiap sesi dengan ringkasan singkat untuk pengguna: apa yang selesai,
tautan PR, dan apa yang harus pengguna lakukan sekarang.

## 1. Proyek ini

Aplikasi web semantik **Kuliner Manado** (UAS Semantic Web, Kelompok 2, TI UNSRAT 2026).
Alur yang wajib dipertahankan: `OWL -> RDFLib -> owlrl (OWL 2 RL) -> SPARQL -> Flask`.
Rancangan lengkap: `docs/RANCANGAN.md`. Brief per anggota: `docs/tugas/`.

## 2. Kenali untuk siapa Anda bekerja

Lihat 0.1. Peta resminya ada di `.github/kepemilikan.json` (dibaca CI).
Setiap anggota HANYA boleh mengubah file di `area` miliknya:

| Anggota | Peran | Area yang boleh diubah |
|---|---|---|
| Gibran (ketua) | Ketua/integrator + Ontology engineer | semua, termasuk file inti |
| Russell | Pengembang web | `routes/web_*.py`, `templates/web/`, `static/web/`, `queries/web/`, `tests/test_web_*.py`, `docs/web/` |
| Aldias | SPARQL & data | `routes/kualitas*.py`, `templates/kualitas/`, `static/kualitas/`, `queries/cq/`, `queries/kualitas/`, `shapes/`, `scripts/aldias/`, `tests/test_cq_*.py`, `tests/test_kualitas*.py`, `docs/pertanyaan_kompetensi.*`, `docs/kualitas/` |
| Jenifa | Dokumentasi & QA | `routes/api*.py`, `templates/api/`, `static/api/`, `queries/api/`, `scripts/jenifa/`, `tests/test_api*.py`, `docs/api/`, `docs/uji/`, `docs/laporan/`, `docs/screenshot/` |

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

```
PY -m pytest -q          # wajib lulus
PY app.py                # buka http://127.0.0.1:5000 dan cek halaman Anda
```

ditambah cek kepemilikan file (0.4 langkah 4).

## 6. Git

- Kerja di branch sendiri: `russell/<topik>`, `aldias/<topik>`, `jenifa/<topik>`, `gibran/<topik>`.
- **Jangan** push ke `main`, **jangan** `push --force`, **jangan** rebase/ubah
  riwayat branch orang lain, **jangan** `git add -A` tanpa memeriksa `git status`.
- Ambil perubahan terbaru: `git fetch origin` lalu `git merge origin/main`.
- Selesai: buka Pull Request ke `main` (0.5) dan isi semua bagian template PR.
- `main` diproteksi: push langsung, force push, dan merge tanpa persetujuan ketua
  akan ditolak GitHub. Itu disengaja, jangan dicari jalan pintasnya.
- Pesan commit dalam Bahasa Indonesia, singkat: `web: tambah halaman perbandingan`.
- Jangan commit file rahasia, `.venv/`, `__pycache__/`, atau file besar.
