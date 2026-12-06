"""Route halaman perbandingan hasil tanpa vs dengan reasoning (pemilik: Russell)."""
from flask import Blueprint, render_template, request

from core import helpers, sparql

bp = Blueprint("web_perbandingan", __name__)

FITUR = [{
    "judul": "Perbandingan tanpa vs dengan reasoning",
    "deskripsi": (
        "Bandingkan hasil SPARQL sebelum dan sesudah reasoning OWL 2 RL "
        "(CQ1, CQ2, CQ3, CQ4, CQ7, CQ8) beserta aksioma penyebab perbedaannya."
    ),
    "endpoint": "web_perbandingan.perbandingan",
    "pilihan": None,
    "inferensi": True,
    "urutan": 50,
    "pemilik": "Russell",
    "tombol": "Buka perbandingan",
}]

DAFTAR_CQ = [
    {
        "id": "cq1",
        "kode": "CQ1",
        "judul": "CQ1 — Resep yang memakai bahan X",
        "pertanyaan": "Resep apa saja yang memakai bahan X (termasuk lewat bahan olahan)?",
        "kueri": "cq/cq01_resep_per_bahan",
        "binding": "bahan",
        "kolom": "resep",
        "label_param": "Pilih bahan",
        "label_kolom": "Resep",
        "jenis": "individu",
        "kelas": "Bahan",
        "default": "Kelapa",
        "contoh_singkat": "Kelapa (transitif)",
        "aksioma_kode": "owl:TransitiveProperty",
        "aksioma_judul": "Properti transitif (owl:TransitiveProperty)",
        "aksioma_penjelasan": (
            "Properti kuliner:mengandung dideklarasikan sebagai owl:TransitiveProperty "
            "(aturan OWL 2 RL prp-trp). Jika sebuah resep mengandung bahan olahan "
            "(misalnya Santan atau Dabu-dabu) dan bahan olahan itu mengandung bahan dasar "
            "(misalnya Kelapa atau Cabai rawit), reasoner menyimpulkan bahwa resep tersebut "
            "juga mengandung bahan dasar secara tidak langsung."
        ),
    },
    {
        "id": "cq2",
        "kode": "CQ2",
        "judul": "CQ2 — Bahan yang dibutuhkan resep Y",
        "pertanyaan": "Bahan apa saja yang dibutuhkan resep Y, langsung maupun tidak langsung?",
        "kueri": "cq/cq02_bahan_per_resep",
        "binding": "resep",
        "kolom": "bahan",
        "label_param": "Pilih resep",
        "label_kolom": "Bahan",
        "jenis": "individu",
        "kelas": "Resep",
        "default": "NasiJaha",
        "contoh_singkat": "Nasi Jaha (transitif)",
        "aksioma_kode": "owl:TransitiveProperty",
        "aksioma_judul": "Properti transitif (owl:TransitiveProperty)",
        "aksioma_penjelasan": (
            "Properti kuliner:mengandung bersifat transitif (owl:TransitiveProperty, "
            "aturan prp-trp). Tanpa reasoning, hanya bahan yang tertulis langsung pada resep "
            "di file .owl yang muncul. Setelah reasoning, bahan penyusun dari bahan olahan "
            "ikut diturunkan (misalnya Nasi jaha mengandung Santan, Santan mengandung Kelapa)."
        ),
    },
    {
        "id": "cq3",
        "kode": "CQ3",
        "judul": "CQ3 — Anggota suatu kelas K",
        "pertanyaan": "Item apa saja yang termasuk kelas K (termasuk lewat subkelas)?",
        "kueri": "cq/cq03_anggota_kelas",
        "binding": "kelas",
        "kolom": "item",
        "label_param": "Pilih kelas",
        "label_kolom": "Item",
        "jenis": "kelas",
        "kelas": None,
        "default": "BahanNabati",
        "contoh_singkat": "Bahan Nabati (subClassOf)",
        "aksioma_kode": "rdfs:subClassOf",
        "aksioma_judul": "Hierarki kelas (rdfs:subClassOf)",
        "aksioma_penjelasan": (
            "Aksioma rdfs:subClassOf (aturan OWL 2 RL cax-sco) mewariskan keanggotaan dari "
            "subkelas ke kelas induknya. Di ontologi, setiap individu hanya diberi kelas paling "
            "spesifik (misalnya Sayuran, Rempah, BahanPokok), sehingga kueri pada kelas induk "
            "(misalnya BahanNabati atau Resep) kosong tanpa reasoning dan baru terisi penuh "
            "setelah reasoning."
        ),
    },
    {
        "id": "cq4",
        "kode": "CQ4",
        "judul": "CQ4 — Resep per teknik masak T",
        "pertanyaan": "Resep apa saja yang dimasak dengan teknik T?",
        "kueri": "cq/cq04_resep_per_teknik",
        "binding": "teknik",
        "kolom": "resep",
        "label_param": "Pilih teknik masak",
        "label_kolom": "Resep",
        "jenis": "individu",
        "kelas": "TeknikMasak",
        "default": "Direbus",
        "contoh_singkat": "Direbus (invers)",
        "aksioma_kode": "owl:inverseOf",
        "aksioma_judul": "Properti invers (owl:inverseOf)",
        "aksioma_penjelasan": (
            "Properti kuliner:diterapkanPada adalah invers (owl:inverseOf, aturan OWL 2 RL "
            "prp-inv1/prp-inv2) dari kuliner:dimasakDengan. Di file .owl hanya arah "
            "Resep dimasakDengan TeknikMasak yang ditulis eksplisit, sehingga kueri memakai "
            "diterapkanPada mengembalikan 0 baris tanpa reasoning dan baru muncul setelah reasoning."
        ),
    },
    {
        "id": "cq7",
        "kode": "CQ7",
        "judul": "CQ7 — Kuliner khas dari daerah D",
        "pertanyaan": "Kuliner khas apa saja dari daerah D?",
        "kueri": "cq/cq07_kuliner_per_daerah",
        "binding": "daerah",
        "kolom": "resep",
        "label_param": "Pilih daerah",
        "label_kolom": "Resep",
        "jenis": "individu",
        "kelas": "Daerah",
        "default": "KotaManado",
        "contoh_singkat": "Kota Manado (invers)",
        "aksioma_kode": "owl:inverseOf",
        "aksioma_judul": "Properti invers (owl:inverseOf)",
        "aksioma_penjelasan": (
            "Properti kuliner:memilikiKulinerKhas dideklarasikan sebagai invers "
            "(owl:inverseOf, aturan OWL 2 RL prp-inv1/prp-inv2) dari kuliner:berasalDari. "
            "Karena file .owl hanya mencatat arah Resep berasalDari Daerah, kueri memakai "
            "memilikiKulinerKhas menghasilkan 0 baris tanpa reasoning dan baru terisi setelah reasoning."
        ),
    },
    {
        "id": "cq8",
        "kode": "CQ8",
        "judul": "CQ8 — Pasangan sajian untuk X",
        "pertanyaan": "Sajian apa yang cocok dipadukan dengan X?",
        "kueri": "cq/cq08_pasangan_sajian",
        "binding": "item",
        "kolom": "pasangan",
        "label_param": "Pilih item kuliner",
        "label_kolom": "Pasangan sajian",
        "jenis": "individu",
        "kelas": "ItemKuliner",
        "default": "SambalRoa",
        "contoh_singkat": "Sambal Roa (simetris)",
        "aksioma_kode": "owl:SymmetricProperty",
        "aksioma_judul": "Properti simetris (owl:SymmetricProperty)",
        "aksioma_penjelasan": (
            "Properti kuliner:cocokDisajikanDengan bersifat simetris (owl:SymmetricProperty, "
            "aturan OWL 2 RL prp-symp). Fakta di file .owl ditulis satu arah (misalnya "
            "Tinutuan cocokDisajikanDengan SambalRoa), sehingga pencarian dari arah sebaliknya "
            "(SambalRoa) hanya ditemukan setelah reasoning menurunkan pasangan kebalikannya."
        ),
    },
]

CQ_MAP = {item["id"]: item for item in DAFTAR_CQ}


def _opsi_untuk(spec: dict) -> list[tuple[str, str]]:
    if spec["jenis"] == "kelas":
        return helpers.daftar_kelas()
    return helpers.daftar_individu(spec["kelas"])


def _resolusi_param(spec: dict, teks: str):
    """Ubah input URL menjadi URIRef valid hanya lewat helpers.entitas_dari_input."""
    if spec["jenis"] == "kelas":
        entitas = helpers.entitas_dari_input(teks, kelas=None)
        if entitas is None:
            return None
        kelas_valid = {cid for cid, _ in helpers.daftar_kelas()}
        return entitas if helpers.local_name(entitas) in kelas_valid else None
    return helpers.entitas_dari_input(teks, kelas=spec["kelas"])


@bp.route("/perbandingan")
def perbandingan():
    cq_id_raw = (request.args.get("cq") or "").strip().lower()
    param_raw = request.args.get("param")
    peringatan = None

    if not cq_id_raw:
        cq_id = "cq1"
    elif cq_id_raw in CQ_MAP:
        cq_id = cq_id_raw
    else:
        peringatan = (
            f"Pilihan pertanyaan kompetensi '{cq_id_raw}' tidak dikenal. "
            "Silakan pilih salah satu dari CQ1, CQ2, CQ3, CQ4, CQ7, atau CQ8."
        )
        cq_id = "cq1"

    spec = CQ_MAP[cq_id]

    opsi_per_cq = {}
    for item in DAFTAR_CQ:
        opsi = _opsi_untuk(item)
        opsi_per_cq[item["id"]] = {
            "label_param": item["label_param"],
            "default": item["default"],
            "opsi": [[oid, olabel] for oid, olabel in opsi],
        }

    opsi_aktif = _opsi_untuk(spec)
    default_label = next(
        (olabel for oid, olabel in opsi_aktif if oid == spec["default"]),
        spec["default"],
    )

    if peringatan:
        param_terpilih = spec["default"]
        nilai_param = None
        cmp = None
    elif param_raw is None or not param_raw.strip():
        param_terpilih = spec["default"]
        nilai_param = _resolusi_param(spec, param_terpilih)
        cmp = None
    else:
        param_terpilih = param_raw.strip()
        nilai_param = _resolusi_param(spec, param_terpilih)
        cmp = None
        if nilai_param is None:
            peringatan = (
                f"Parameter '{param_terpilih}' tidak ditemukan atau bukan pilihan yang valid "
                f"untuk {spec['kode']}. Silakan pilih nilai yang tersedia pada daftar."
            )

    if nilai_param is not None:
        cmp = sparql.bandingkan(
            spec["kueri"],
            kolom=spec["kolom"],
            **{spec["binding"]: nilai_param},
        )

    return render_template(
        "web/perbandingan.html",
        daftar_cq=DAFTAR_CQ,
        spec=spec,
        opsi_aktif=opsi_aktif,
        opsi_per_cq=opsi_per_cq,
        param_terpilih=param_terpilih,
        default_label=default_label,
        nilai_param=nilai_param,
        cmp=cmp,
        peringatan=peringatan,
    )
