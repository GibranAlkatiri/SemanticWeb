# Brief Tugas: M. Gibran Alkatiri, Ketua/Integrator + Ontology Engineer

Fitur pilihan: **Tautan Linked Data (Wikidata)** · Branch: `gibran/<topik>`

## Sudah selesai (landasan, 28 Nov)

- [x] Repo dari starter project (riwayat commit starter dipertahankan)
- [x] Rancangan: `docs/RANCANGAN.md`, brief anggota di `docs/tugas/`
- [x] Ontologi v0.1 (18 kelas, 8 object property, 5 datatype property, 62 individu) dari `ontologi/model.py`
- [x] Inti aplikasi: cache reasoning, `prepareQuery` + `initBindings`, auto-registrasi route, dropdown dari graf inferensi
- [x] Halaman `/entitas/<id>` (fakta inferensi ditandai) sebagai dasar fitur Linked Data
- [x] Pagar tim: tes otomatis, CI, cek kepemilikan file, CODEOWNERS, template PR, `AGENTS.md` untuk alat AI

## Pengaturan GitHub (sekali, di web)

1. [x] Settings → Collaborators → undang Russell dan Aldias (role **Write**), dikirim 28 Nov lewat email.
2. [x] Username di `.github/kepemilikan.json`: Russell = `raselimanuel`, Aldias = `Aldias28`.
3. [x] Ruleset "Proteksi main" aktif (28 Nov):
   - Require a pull request before merging (Require review from Code Owners)
   - Require status checks to pass: `Tes aplikasi & ontologi`, `Cek kepemilikan file`
   - Block force pushes, restrict deletions
   - Ketua (admin) boleh bypass untuk merge PR sendiri
4. **Anggota ke-4 (30 Nov): Jenifa Vilia Ribka Maringka, 220211060138.**
   - [ ] Undang sebagai kolaborator (role **Write**) lewat email GitHub-nya (menunggu email).
   - [ ] Setelah undangan diterima: ganti kunci `LOGIN_JENIFA_MENYUSUL` di `.github/kepemilikan.json`
         dengan login GitHub-nya (peka huruf besar/kecil), commit ke `main`.
5. Minta anggota menerima undangan di email dan clone repo. Sisanya dipandu
   `AGENTS.md` bagian 0 (dibaca otomatis oleh alat AI mereka) dan "Urutan kerja" di brief.

## Sisa pekerjaan

| Kapan | Pekerjaan |
|---|---|
| ~~Min 29 Nov~~ | ~~Putuskan namespace final~~ selesai 28 Nov: `http://kelompok-2.org/kulinermanado#` |
| ~~Min 29 Nov~~ | ~~Ontologi v1~~ selesai 30 Nov: v1.0, 19 kelas, 77 individu (RANCANGAN 3.4) |
| ~~Min 29 Nov~~ | ~~Diagram kelas~~ selesai 30 Nov: `docs/diagram/diagram_kelas.svg/.png` (`python ontologi/diagram.py`) |
| ~~Min 29 Nov~~ | ~~Linked Data~~ selesai 30 Nov: `SEE_ALSO` (56 QID terverifikasi, `rdfs:seeAlso`), tampil di `/entitas/<id>` |
| Sel 1 Des | Buka `data/kuliner_manado.owl` di Protégé, jalankan reasoner (HermiT), screenshot kelas, properti, individu, dan inferensi ke `docs/protege/` |
| Terus-menerus | Tinjau dan merge PR, jaga `main` tetap hijau, perbaiki data dari Issue QA |
| Jum 4 Des | Checkpoint 2: naikkan batas tes `test_minimal_5_fitur...` menjadi ≥5 |
| Sen 7 Des | README final (isi = laporan), video demo ≤5 menit |
