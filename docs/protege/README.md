# Pemeriksaan Ontologi dengan Reasoner HermiT (Protégé)

`data/perpustakaan.owl` berformat RDF/XML dan dapat dibuka langsung di **Protégé 5.6.9**
(File → Open). Konsistensinya diperiksa dengan reasoner **HermiT** yang dibundel Protégé
(plugin `org.semanticweb.hermit-1.4.3.456.jar`, versi internal 1.4.1.432) melalui OWLAPI yang
sama dengan yang dipakai Protégé. Skrip pemeriksaannya ada di
[`scripts/gibran/cek_hermit.js`](../../scripts/gibran/cek_hermit.js) agar bisa diulang.

## Hasil pada ontologi v1.1 (11 Des 2026)

```
Aksioma: 690, kelas: 15, object property: 12, data property: 9, individu: 76
Konsisten (HermiT 1.4.1.432): true
Kelas tak terpenuhi (selain owl:Nothing): 0
Edensor lanjutanDari: LaskarPelangi, SangPemimpi
Edensor dilanjutkanOleh: MaryamahKarpov
AndreaHirata menulis: Edensor, LaskarPelangi, MaryamahKarpov, SangPemimpi
RinaWowor pernahMeminjam: Edensor, LaskarPelangi, SangPemimpi
SemanticWebWorkingOntologist berkaitanDengan: KnowledgeGraphs, SemanticWebPrimer
Instans BukuFiksi: 17, instans Orang: 29
```

Jumlah kelas 15 = 14 kelas domain + `owl:Thing`.

## Kesimpulan

| Butir | Hasil |
|---|---|
| Konsistensi ontologi | Konsisten, tidak ada kelas yang tak terpenuhi |
| `owl:TransitiveProperty` + `owl:inverseOf` (`lanjutanDari`) | HermiT menurunkan `Edensor lanjutanDari LaskarPelangi` dan `Edensor dilanjutkanOleh MaryamahKarpov` |
| `owl:inverseOf` (`menulis`) | 4 karya Andrea Hirata, sama dengan CQ4 di aplikasi |
| `owl:propertyChainAxiom` (`pernahMeminjam`) | 3 buku Rina Wowor, sama dengan CQ8 di aplikasi |
| `owl:SymmetricProperty` (`berkaitanDengan`) | 2 buku terkait, sama dengan CQ9 di aplikasi |
| `rdfs:subClassOf` | 17 buku fiksi dan 29 orang, sama dengan CQ3 di aplikasi |

Hasil HermiT (OWL 2 DL) sama dengan hasil owlrl (OWL 2 RL) yang dipakai aplikasi untuk semua
fakta di atas.
