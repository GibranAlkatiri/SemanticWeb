"""Bangkitkan dokumentasi docs/pertanyaan_kompetensi.md dari ontologi aktif (pemilik: Aldias).

Jalankan dari akar repositori:
    python scripts/aldias/bangkitkan_cq.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import helpers, sparql  # noqa: E402
from ontologi import model  # noqa: E402

KELUARAN = ROOT / "docs" / "pertanyaan_kompetensi.md"

U = helpers.uri

DAFTAR_CQ = [
    {
        "id": "CQ1",
        "judul": "Buku apa saja yang berada dalam satu seri dengan buku X?",
        "kueri": "cq/cq01_buku_satu_seri",
        "kolom": "buku",
        "bindings": {"acuan": U("Edensor")},
        "param_teks": "`?acuan = pustaka:Edensor`",
        "teknik": "`owl:TransitiveProperty` (`lanjutanDari`) + `owl:inverseOf` (`dilanjutkanOleh`) (alternatif path dua properti)",
        "aksioma": (
            "`pustaka:lanjutanDari` dideklarasikan **`owl:TransitiveProperty`** (aturan OWL 2 RL "
            "`prp-trp`) dan `pustaka:dilanjutkanOleh` adalah **`owl:inverseOf`**-nya (`prp-inv1`/`prp-inv2`). "
            "Di file `.owl` setiap buku hanya menyebut pendahulu langsungnya, jadi tanpa reasoning "
            "`Edensor` hanya terhubung ke `SangPemimpi`. Setelah reasoning, `Edensor lanjutanDari "
            "LaskarPelangi` (transitif) dan `Edensor dilanjutkanOleh MaryamahKarpov` (invers) "
            "diturunkan, sehingga seluruh anggota Tetralogi Laskar Pelangi ditemukan."
        ),
    },
    {
        "id": "CQ2",
        "judul": "Buku apa saja yang perlu dibaca lebih dulu sebelum buku Y, dan dalam urutan apa?",
        "kueri": "cq/cq02_buku_pendahulu",
        "kolom": "pendahulu",
        "bindings": {"buku": U("RumahKaca")},
        "param_teks": "`?buku = pustaka:RumahKaca`",
        "teknik": "`owl:TransitiveProperty` (`lanjutanDari`) + `COUNT` + `GROUP BY` + `OPTIONAL`",
        "aksioma": (
            "`pustaka:lanjutanDari` bersifat **`owl:TransitiveProperty`** (`prp-trp`). Secara eksplisit "
            "`RumahKaca` hanya lanjutan dari `JejakLangkah`; setelah reasoning, `AnakSemuaBangsa` dan "
            "`BumiManusia` ikut menjadi pendahulunya. Kolom `?urutan` dihitung dari banyaknya pendahulu "
            "tiap buku (juga hasil transitif), sehingga urutan baca tetap benar walaupun `BumiManusia` "
            "dan `AnakSemuaBangsa` sama-sama terbit tahun 1980."
        ),
    },
    {
        "id": "CQ3",
        "judul": "Individu apa saja yang termasuk kelas K (mis. BukuFiksi atau Orang)?",
        "kueri": "cq/cq03_anggota_kelas",
        "kolom": "item",
        "bindings": {"kelas": U("BukuFiksi")},
        "param_teks": "`?kelas = pustaka:BukuFiksi`",
        "teknik": "Hierarki kelas (`rdfs:subClassOf`)",
        "aksioma": (
            "Aksioma **`rdfs:subClassOf`** (aturan OWL 2 RL `cax-sco`): `Novel` dan `KumpulanCerpen` "
            "adalah subkelas `BukuFiksi`. Setiap individu hanya diberi kelas paling spesifik, sehingga "
            "tidak ada yang ditulis langsung bertipe `BukuFiksi` (tanpa reasoning = 0). Setelah reasoning "
            "ke-17 buku fiksi disimpulkan bertipe `pustaka:BukuFiksi` (dan juga `pustaka:Buku`)."
        ),
    },
    {
        "id": "CQ4",
        "judul": "Buku apa saja yang ditulis oleh penulis P?",
        "kueri": "cq/cq04_karya_penulis",
        "kolom": "buku",
        "bindings": {"penulis": U("PramoedyaAnantaToer")},
        "param_teks": "`?penulis = pustaka:PramoedyaAnantaToer`",
        "teknik": "Properti invers (`owl:inverseOf`)",
        "aksioma": (
            "`pustaka:menulis` dideklarasikan **`owl:inverseOf`** `pustaka:ditulisOleh` (aturan OWL 2 RL "
            "`prp-inv1`/`prp-inv2`). Di file `.owl` hanya arah `Buku ditulisOleh Penulis` yang ditulis, "
            "sehingga kueri tanpa reasoning mengembalikan 0 hasil. Setelah reasoning, keempat novel "
            "Tetralogi Buru diturunkan sebagai karya Pramoedya Ananta Toer."
        ),
    },
    {
        "id": "CQ5",
        "judul": "Berapa jumlah judul dan total eksemplar buku dari setiap penerbit?",
        "kueri": "cq/cq05_statistik_penerbit",
        "kolom": "penerbit",
        "bindings": {},
        "param_teks": "*(tanpa parameter)*",
        "teknik": "Agregasi `COUNT(DISTINCT ?buku)` + `SUM(?eksemplar)` + `GROUP BY`",
        "aksioma": (
            "Tidak ada perbedaan hasil (8 penerbit, total 24 judul) karena kueri memakai arah "
            "`diterbitkanOleh` dan `jumlahEksemplar` yang tertulis eksplisit. Kueri ini memenuhi "
            "syarat kueri dengan agregasi."
        ),
    },
    {
        "id": "CQ6",
        "judul": "Buku mana yang terbit sejak tahun T dan tebalnya paling banyak H halaman?",
        "kueri": "cq/cq06_cari_buku",
        "kolom": "buku",
        "bindings": {"minTahun": 2010, "maksHalaman": 450},
        "param_teks": "`?minTahun = 2010`, `?maksHalaman = 450`",
        "teknik": "Property path (`a/rdfs:subClassOf*`) + `FILTER` numerik opsional (`>=`, `<=`, `BOUND`)",
        "aksioma": (
            "Tidak ada perbedaan (sama-sama 7 buku) karena nilai `tahunTerbit` dan `jumlahHalaman` "
            "eksplisit dan property path `a/rdfs:subClassOf* pustaka:Buku` sudah menjangkau subkelas "
            "tanpa reasoning. Klausa `!BOUND(...)` membuat kedua parameter opsional."
        ),
    },
    {
        "id": "CQ7",
        "judul": "Buku apa saja yang diterbitkan oleh penerbit X?",
        "kueri": "cq/cq07_terbitan_penerbit",
        "kolom": "buku",
        "bindings": {"penerbit": U("GramediaPustakaUtama")},
        "param_teks": "`?penerbit = pustaka:GramediaPustakaUtama`",
        "teknik": "Properti invers (`owl:inverseOf`)",
        "aksioma": (
            "`pustaka:menerbitkan` dideklarasikan **`owl:inverseOf`** `pustaka:diterbitkanOleh` "
            "(`prp-inv1`/`prp-inv2`). Karena hanya `Buku diterbitkanOleh Penerbit` yang ditulis "
            "eksplisit, kueri tanpa reasoning menghasilkan 0 baris; setelah reasoning 9 buku terbitan "
            "Gramedia Pustaka Utama ditemukan."
        ),
    },
    {
        "id": "CQ8",
        "judul": "Buku apa saja yang pernah dipinjam oleh anggota A?",
        "kueri": "cq/cq08_riwayat_pinjam_anggota",
        "kolom": "buku",
        "bindings": {"anggota": U("RinaWowor")},
        "param_teks": "`?anggota = pustaka:RinaWowor`",
        "teknik": "Rantai properti (`owl:propertyChainAxiom`) + `owl:inverseOf`",
        "aksioma": (
            "`pustaka:pernahMeminjam` didefinisikan dengan **`owl:propertyChainAxiom`** "
            "(`melakukanPeminjaman`, `bukuDipinjam`), aturan OWL 2 RL `prp-spo2`. Peminjaman ditulis "
            "sebagai individu tersendiri (`PJ001 peminjam RinaWowor`, `PJ001 bukuDipinjam LaskarPelangi`). "
            "Reasoner membalik `peminjam` menjadi `melakukanPeminjaman` (invers), lalu merangkainya dengan "
            "`bukuDipinjam` sehingga `RinaWowor pernahMeminjam LaskarPelangi`. Tanpa reasoning 0 baris."
        ),
    },
    {
        "id": "CQ9",
        "judul": "Buku apa saja yang berkaitan (bertopik serupa) dengan buku X?",
        "kueri": "cq/cq09_buku_berkaitan",
        "kolom": "terkait",
        "bindings": {"acuan": U("SemanticWebWorkingOntologist")},
        "param_teks": "`?acuan = pustaka:SemanticWebWorkingOntologist`",
        "teknik": "Properti simetris (`owl:SymmetricProperty`)",
        "aksioma": (
            "`pustaka:berkaitanDengan` dideklarasikan **`owl:SymmetricProperty`** (aturan OWL 2 RL "
            "`prp-symp`). Fakta ditulis satu arah: `SemanticWebPrimer berkaitanDengan "
            "SemanticWebWorkingOntologist` dan `SemanticWebWorkingOntologist berkaitanDengan "
            "KnowledgeGraphs`. Dari sisi Working Ontologist, tanpa reasoning hanya `KnowledgeGraphs` "
            "yang ditemukan; setelah reasoning `SemanticWebPrimer` ikut muncul."
        ),
    },
    {
        "id": "CQ10",
        "judul": "Peminjaman mana yang dikembalikan melewati batas waktu?",
        "kueri": "cq/cq10_peminjaman_terlambat",
        "kolom": "peminjaman",
        "bindings": {},
        "param_teks": "*(tanpa parameter)*",
        "teknik": "`FILTER(?kembali > ?batas)` pada nilai `xsd:dateTime`",
        "aksioma": (
            "Tidak ada perbedaan (3 peminjaman) karena semua tanggal tertulis eksplisit. Peminjaman "
            "yang belum dikembalikan tidak punya `tanggalKembali` sehingga tidak ikut terhitung."
        ),
    },
]


def _format_baris(hasil, hanya_inferensi: set, kolom_utama: str) -> str:
    if not hasil.baris:
        return "*(0 hasil — tidak ada baris)*"
    if len(hasil.kolom) == 1:
        k = hasil.kolom[0]
        item = []
        for b in hasil.baris:
            v = b[k]
            teks = f"{helpers.label(v)} (`{helpers.local_name(v)}`)"
            if v in hanya_inferensi:
                teks += " **[inferensi]**"
            item.append(teks)
        return ", ".join(item)
    header = "| " + " | ".join(hasil.kolom) + " |"
    sep = "| " + " | ".join("---" for _ in hasil.kolom) + " |"
    rows = []
    for b in hasil.baris:
        sel = []
        for k in hasil.kolom:
            v = b[k]
            if helpers.adalah_domain(v):
                t = f"{helpers.label(v)} (`{helpers.local_name(v)}`)"
            else:
                t = helpers.label(v)
            if k == kolom_utama and v in hanya_inferensi:
                t += " **[inferensi]**"
            sel.append(t)
        rows.append("| " + " | ".join(sel) + " |")
    return "\n".join([header, sep, *rows])


def bangun_markdown() -> str:
    bagian = [
        "# Pertanyaan Kompetensi (Competency Questions) & Kueri SPARQL",
        "",
        "Dokumentasi 10 pertanyaan kompetensi (**CQ1–CQ10**) untuk aplikasi Web Semantik "
        "**Perpustakaan** (Kelompok 3, TI UNSRAT 2026) pada ontologi "
        f"v{model.VERSI} (`data/perpustakaan.owl`).",
        "",
        "> Dokumen ini dibangkitkan otomatis dengan `python scripts/aldias/bangkitkan_cq.py` "
        "menggunakan `core.sparql.bandingkan()` agar angka dan daftar hasil selalu sinkron "
        "dengan ontologi aktif.",
        "",
        "## Ringkasan perbandingan tanpa vs dengan reasoning OWL 2 RL",
        "",
        "| ID | File `queries/cq/` | Parameter uji | Tanpa reasoning | Dengan reasoning | Beda? | Teknik / aksioma utama |",
        "|---|---|---|---|---|---|---|",
    ]

    detail = []
    for item in DAFTAR_CQ:
        cmp = sparql.bandingkan(item["kueri"], kolom=item["kolom"], **item["bindings"])
        n_tanpa = len(cmp["tanpa"])
        n_dengan = len(cmp["dengan"])
        beda = "**Ya**" if n_dengan != n_tanpa else "Tidak"
        nama_file = f"`{item['kueri'].split('/', 1)[1]}.rq`"
        bagian.append(
            f"| {item['id']} | {nama_file} | {item['param_teks']} | {n_tanpa} | {n_dengan} | {beda} | {item['teknik']} |"
        )

        kueri_obj = sparql.muat(item["kueri"])
        hanya_inf = cmp["hanya_inferensi"]
        detail.extend([
            f"## {item['id']}: {item['judul']}",
            "",
            f"- **File kueri:** `queries/{item['kueri']}.rq`",
            f"- **Kolom hasil:** " + ", ".join(f"`?{c}`" for c in cmp["dengan"].kolom),
            f"- **Parameter uji:** {item['param_teks']}",
            f"- **Teknik / aksioma:** {item['teknik']}",
            "",
            "### Kueri SPARQL",
            "",
            "```sparql",
            kueri_obj.teks.strip(),
            "```",
            "",
            f"### Hasil tanpa reasoning ({n_tanpa} baris)",
            "",
            _format_baris(cmp["tanpa"], set(), item["kolom"]),
            "",
            f"### Hasil dengan reasoning ({n_dengan} baris)",
            "",
            _format_baris(cmp["dengan"], hanya_inf, item["kolom"]),
            "",
            "### Aksioma penyebab perbedaan",
            "",
            item["aksioma"],
            "",
        ])

    bagian.extend([
        "",
        "Dari 10 pertanyaan kompetensi, **7 kueri (CQ1, CQ2, CQ3, CQ4, CQ7, CQ8, CQ9)** "
        "menunjukkan perbedaan nyata sebelum dan sesudah reasoning OWL 2 RL (mencakup "
        "`owl:TransitiveProperty`, `rdfs:subClassOf`, `owl:inverseOf`, "
        "`owl:propertyChainAxiom`, dan `owl:SymmetricProperty`), sementara **CQ5** menampilkan "
        "agregasi `COUNT` + `SUM` + `GROUP BY`, **CQ6** `FILTER` numerik serta property path, dan "
        "**CQ10** `FILTER` pada tanggal.",
        "",
        "---",
        "",
        *detail,
    ])
    return "\n".join(bagian).rstrip() + "\n"


def main():
    isi = bangun_markdown()
    KELUARAN.write_text(isi, encoding="utf-8")
    print(f"Berhasil menulis {KELUARAN.relative_to(ROOT)} ({len(isi)} karakter).")


if __name__ == "__main__":
    main()
