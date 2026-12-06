# Screenshot Protégé (ontologi v1.0)

`data/kuliner_manado.owl` dibuka di **Protégé 5.6.9**, reasoner **HermiT 1.4.3** dijalankan
(Reasoner → Start reasoner) tanpa galat, artinya ontologi **konsisten**. Diambil 30 Nov 2026.
Latar kuning di Protégé menandai fakta hasil inferensi reasoner.

> Screenshot diambil pada ontologi v1.0 (77 individu). Versi akhir v1.1 menambah satu resep,
> `NasiGorengRoa`, sebagai perbaikan temuan kualitas data, sehingga jumlahnya menjadi 78 individu.
> Kelas, properti, dan aksioma tidak berubah.

| File | Isi | Butir yang dibuktikan |
|---|---|---|
| `01-metrik-ontologi.png` | Active ontology: 20 kelas (19 + owl:Thing), 8 object property, 5 data property, 77 individu | Spesifikasi A (jumlah minimal) |
| `02-hierarki-kelas.png` | Hierarki kelas lengkap, kedalaman 3 tingkat (`ItemKuliner > Bahan > BahanNabati > Sayuran`) | Hierarki subkelas ≥ 2 tingkat |
| `03-object-property-mengandung.png` | `mengandung`: Transitive, inverseOf `digunakanDalam`, domain `ItemKuliner`, range `Bahan` | Aksioma transitif + invers, domain/range |
| `04-data-property-tingkatPedas.png` | `tingkatPedas`: domain `Resep`, range `xsd:integer` | Datatype property dengan domain/range |
| `05-individu-inferensi-transitif.png` | `AyamTuturuga mengandung Kelapa` (kuning) diturunkan dari `mengandung Santan` + `Santan mengandung Kelapa`; anotasi `rdfs:seeAlso` ke Wikidata | Inferensi transitif, Linked Data |
| `06-individu-inferensi-invers.png` | `Kelapa digunakanDalam …` 8 fakta, semuanya hasil inferensi (invers + transitif) | Inferensi `owl:inverseOf` |
| `07-dl-query-resep-kelapa.png` | DL Query `kuliner:Resep and kuliner:mengandung value kuliner:Kelapa` → 7 resep | Hasil HermiT = hasil SPARQL + owlrl di aplikasi (CQ1, 1 → 7) |
