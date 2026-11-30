# Kuliner Manado: Aplikasi Web Semantik

Proyek UAS mata kuliah **Semantic Web**, Program Studi Teknik Informatika, Universitas Sam Ratulangi, 2026. **Kelompok 2.**

Aplikasi ini memodelkan resep, bahan, teknik masak, dan daerah asal kuliner khas Manado sebagai ontologi OWL. Reasoning OWL 2 RL dijalankan untuk menurunkan fakta baru, dan hasil kueri SPARQL disajikan lewat web. Contohnya: *Nasi jaha* tidak pernah ditulis "mengandung kelapa". Tetapi karena nasi jaha mengandung santan dan santan mengandung kelapa, reasoner menyimpulkannya lewat sifat transitif `mengandung`.

> Status: **landasan (v0.1)**. README ini dilengkapi menjelang pengumpulan; isinya akan sama dengan laporan.

## Anggota dan peran

| Nama | NIM | Peran |
|---|---|---|
| M. Gibran Alkatiri | 220211060093 | Ketua/integrator, Ontology engineer |
| Russell Imanuel Ruru | 220212060374 | Pengembang web |
| Aldias Rezky Kumayas | 220211060349 | SPARQL & data |
| Jenifa Vilia Ribka Maringka | 220211060138 | Dokumentasi & QA |

## Cara menjalankan

```bash
pip install -r requirements.txt
python app.py
# buka http://127.0.0.1:5000
```

Jalankan tes: `pip install -r requirements-dev.txt && python -m pytest -q`

Ontologi dibangkitkan dari `ontologi/model.py`: `python ontologi/bangun.py` → `data/kuliner_manado.owl`.

## Struktur

| Path | Isi |
|---|---|
| `app.py`, `config.py` | Aplikasi Flask dan konfigurasi (namespace, path) |
| `core/` | Muat graf, reasoning owlrl (di-cache), eksekusi SPARQL dengan `prepareQuery` + `initBindings` |
| `routes/` | Route fitur, satu file per fitur, terdaftar otomatis |
| `queries/` | Semua kueri SPARQL (`.rq`) |
| `templates/`, `static/` | Tampilan |
| `data/kuliner_manado.owl` | Ontologi (RDF/XML) |
| `docs/` | Rancangan, pertanyaan kompetensi, laporan, screenshot |

## Daftar fitur dan route

Lihat [`docs/RANCANGAN.md`](docs/RANCANGAN.md) bagian 5 (diperbarui saat fitur selesai).

## Kontribusi tim

Anggota baru: terima undangan kolaborator di email, clone repo ini, lalu ikuti
[`AGENTS.md`](AGENTS.md) bagian 0 (persiapan, alur branch dan Pull Request).
Brief dan urutan kerja per anggota: [`docs/tugas/`](docs/tugas/).

## Sumber dan atribusi

- Dikembangkan dari starter project **starter_project_semanticweb_ontology** oleh
  Dirko G. S. Ruindungan, S.T., M.Eng. (<https://github.com/dirkor/starter_project_semanticweb_ontology>).
- Pustaka: Flask, RDFLib, OWL-RL (owlrl), pySHACL.
- Penggunaan alat bantu AI dicatat di laporan sesuai kebijakan mata kuliah.
