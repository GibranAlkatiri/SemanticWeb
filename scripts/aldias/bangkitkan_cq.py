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

KELUARAN = ROOT / "docs" / "pertanyaan_kompetensi.md"

DAFTAR_CQ = [
    {
        "id": "CQ1",
        "judul": "Resep apa saja yang memakai bahan X (termasuk lewat bahan olahan)?",
        "kueri": "cq/cq01_resep_per_bahan",
        "kolom": "resep",
        "bindings": {"bahan": helpers.uri("Kelapa")},
        "param_teks": "`?bahan = kuliner:Kelapa`",
        "teknik": "Property path (`a/rdfs:subClassOf*`), `owl:TransitiveProperty` (`mengandung`)",
        "aksioma": (
            "`kuliner:mengandung` dideklarasikan sebagai **`owl:TransitiveProperty`** "
            "(aturan OWL 2 RL `prp-trp`). Pada graf eksplisit, hanya `Klappertaart` yang "
            "langsung ditulis mengandung `Kelapa`. Namun `Santan` mengandung `Kelapa`, "
            "dan 6 resep lain (`AyamTuturuga`, `EsBrenebon`, `Lalampa`, `NasiJaha`, "
            "`NasiKuningManado`, `Saraba`) mengandung `Santan`. Setelah reasoning, "
            "reasoner menyimpulkan keenam resep tersebut juga `mengandung Kelapa`. "
            "Property path `a/rdfs:subClassOf* kuliner:Resep` dipakai agar perbedaan "
            "tanpa vs dengan reasoning murni berasal dari sifat transitif."
        ),
    },
    {
        "id": "CQ2",
        "judul": "Bahan apa saja yang dibutuhkan resep Y, langsung maupun tidak langsung?",
        "kueri": "cq/cq02_bahan_per_resep",
        "kolom": "bahan",
        "bindings": {"resep": helpers.uri("NasiJaha")},
        "param_teks": "`?resep = kuliner:NasiJaha`",
        "teknik": "Property path (`a/rdfs:subClassOf*`), `owl:TransitiveProperty` (`mengandung`)",
        "aksioma": (
            "`kuliner:mengandung` bersifat **`owl:TransitiveProperty`** (`prp-trp`). "
            "Secara eksplisit `NasiJaha` hanya mengandung `Jahe`, `KetanPutih`, dan `Santan`. "
            "Karena `Santan` mengandung `Kelapa`, reasoning menurunkan triple baru "
            "`kuliner:NasiJaha kuliner:mengandung kuliner:Kelapa`, sehingga bahan yang "
            "ditemukan bertambah dari 3 menjadi 4."
        ),
    },
    {
        "id": "CQ3",
        "judul": "Item apa saja yang termasuk kelas K (mis. BahanNabati)?",
        "kueri": "cq/cq03_anggota_kelas",
        "kolom": "item",
        "bindings": {"kelas": helpers.uri("BahanNabati")},
        "param_teks": "`?kelas = kuliner:BahanNabati`",
        "teknik": "Hierarki kelas (`rdfs:subClassOf`)",
        "aksioma": (
            "Aksioma **`rdfs:subClassOf`** (aturan OWL 2 RL `cax-sco`): `Sayuran`, `Rempah`, "
            "dan `BahanPokok` adalah subkelas dari `BahanNabati`. Sesuai konvensi ontologi, "
            "setiap individu hanya diberi kelas paling spesifik sehingga tidak ada individu "
            "yang ditulis langsung bertipe `BahanNabati` (hasil tanpa reasoning = 0). "
            "Setelah reasoning, seluruh 28 individu dari ketiga subkelas tersebut disimpulkan "
            "bertipe `kuliner:BahanNabati`."
        ),
    },
    {
        "id": "CQ4",
        "judul": "Resep apa saja yang dimasak dengan teknik T?",
        "kueri": "cq/cq04_resep_per_teknik",
        "kolom": "resep",
        "bindings": {"teknik": helpers.uri("Direbus")},
        "param_teks": "`?teknik = kuliner:Direbus`",
        "teknik": "Properti invers (`owl:inverseOf`)",
        "aksioma": (
            "`kuliner:diterapkanPada` dideklarasikan sebagai **`owl:inverseOf`** "
            "`kuliner:dimasakDengan` (aturan OWL 2 RL `prp-inv1`/`prp-inv2`). Di file `.owl`, "
            "hanya arah `Resep dimasakDengan TeknikMasak` yang ditulis eksplisit sehingga "
            "kueri tanpa reasoning mengembalikan 0 hasil. Setelah reasoning, semua pasangan "
            "terbalik `Direbus diterapkanPada <Resep>` diturunkan otomatis (7 resep)."
        ),
    },
    {
        "id": "CQ5",
        "judul": "Berapa jumlah resep di setiap kategori?",
        "kueri": "cq/cq05_jumlah_per_kategori",
        "kolom": "kategori",
        "bindings": {},
        "param_teks": "*(tanpa parameter)*",
        "teknik": "Agregasi `COUNT(DISTINCT ?resep)` + `GROUP BY` + `FILTER`",
        "aksioma": (
            "Tidak ada perbedaan jumlah hasil (sama-sama 4 kategori dengan total 23 resep) "
            "karena setiap resep sudah ditulis langsung pada subkelas kategori spesifiknya "
            "(`MakananUtama`, `Kudapan`, `Minuman`, `HidanganPendamping`). Klausa "
            "`FILTER(?kategori != kuliner:Resep && ?kategori != owl:Nothing)` menjaga agar "
            "inferensi refleksif `Resep rdfs:subClassOf Resep` pada OWL 2 RL tidak ikut "
            "terhitung sebagai kategori tersendiri."
        ),
    },
    {
        "id": "CQ6",
        "judul": "Resep mana yang tingkat pedasnya >= P dan harganya <= H?",
        "kueri": "cq/cq06_cari_resep",
        "kolom": "resep",
        "bindings": {"minPedas": 2, "maksHarga": 35000},
        "param_teks": "`?minPedas = 2`, `?maksHarga = 35000`",
        "teknik": "Property path (`a/rdfs:subClassOf*`) + `FILTER` numerik (`>=`, `<=`, `BOUND`)",
        "aksioma": (
            "Tidak ada perbedaan antara tanpa dan dengan reasoning (sama-sama 6 resep) "
            "karena sifat datatype property (`tingkatPedas`, `hargaPerkiraan`) sudah eksplisit "
            "dan kueri memakai property path `a/rdfs:subClassOf* kuliner:Resep`. Klausa "
            "`!BOUND(...)` memungkinkan parameter opsional sehingga kueri aman dijalankan "
            "meski hanya salah satu atau tidak ada filter yang diisi."
        ),
    },
    {
        "id": "CQ7",
        "judul": "Kuliner khas apa saja dari daerah D?",
        "kueri": "cq/cq07_kuliner_per_daerah",
        "kolom": "resep",
        "bindings": {"daerah": helpers.uri("KotaManado")},
        "param_teks": "`?daerah = kuliner:KotaManado`",
        "teknik": "Properti invers (`owl:inverseOf`)",
        "aksioma": (
            "`kuliner:memilikiKulinerKhas` dideklarasikan sebagai **`owl:inverseOf`** "
            "`kuliner:berasalDari` (aturan OWL 2 RL `prp-inv1`/`prp-inv2`). Karena hanya "
            "`Resep berasalDari Daerah` yang ditulis eksplisit, kueri tanpa reasoning "
            "menghasilkan 0 baris. Setelah reasoning, 11 resep khas Kota Manado disimpulkan "
            "melalui `KotaManado memilikiKulinerKhas <Resep>`."
        ),
    },
    {
        "id": "CQ8",
        "judul": "Sajian apa yang cocok dipadukan dengan X?",
        "kueri": "cq/cq08_pasangan_sajian",
        "kolom": "pasangan",
        "bindings": {"item": helpers.uri("SambalRoa")},
        "param_teks": "`?item = kuliner:SambalRoa`",
        "teknik": "Properti simetris (`owl:SymmetricProperty`)",
        "aksioma": (
            "`kuliner:cocokDisajikanDengan` dideklarasikan sebagai **`owl:SymmetricProperty`** "
            "(aturan OWL 2 RL `prp-symp`). Di ontologi, fakta ditulis satu arah: "
            "`Tinutuan cocokDisajikanDengan SambalRoa` dan "
            "`PisangGorohoGoreng cocokDisajikanDengan SambalRoa`. Tanpa reasoning, mencari "
            "pasangan untuk `SambalRoa` menghasilkan 0 baris; setelah reasoning, arah "
            "sebaliknya disimpulkan sehingga 2 pasangan ditemukan."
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
                t = str(v)
            if k == kolom_utama and v in hanya_inferensi:
                t += " **[inferensi]**"
            sel.append(t)
        rows.append("| " + " | ".join(sel) + " |")
    return "\n".join([header, sep, *rows])


def bangun_markdown() -> str:
    bagian = [
        "# Pertanyaan Kompetensi (Competency Questions) & Kueri SPARQL",
        "",
        "Dokumentasi 8 pertanyaan kompetensi (**CQ1–CQ8**) untuk aplikasi Web Semantik "
        "**Kuliner Manado** (Kelompok 2, TI UNSRAT 2026) pada ontologi v1.0 "
        "(`data/kuliner_manado.owl`).",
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
        "Dari 8 pertanyaan kompetensi, **6 kueri (CQ1, CQ2, CQ3, CQ4, CQ7, CQ8)** "
        "menunjukkan perbedaan nyata sebelum dan sesudah reasoning OWL 2 RL (mencakup "
        "`owl:TransitiveProperty`, `rdfs:subClassOf`, `owl:inverseOf`, dan "
        "`owl:SymmetricProperty`), sementara **CQ5** menampilkan agregasi `COUNT` + "
        "`GROUP BY` dan **CQ6** menampilkan `FILTER` numerik serta property path.",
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
