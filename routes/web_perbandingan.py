"""Route halaman perbandingan hasil tanpa vs dengan reasoning (pemilik: Russell)."""
from flask import Blueprint, render_template, request

from core import helpers, sparql

bp = Blueprint("web_perbandingan", __name__)

FITUR = [{
    "judul": "Perbandingan tanpa vs dengan reasoning",
    "deskripsi": (
        "Bandingkan hasil SPARQL sebelum dan sesudah reasoning OWL 2 RL "
        "(CQ1, CQ2, CQ3, CQ4, CQ7, CQ8, CQ9) beserta aksioma penyebab perbedaannya."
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
        "judul": "CQ1 — Buku dalam satu seri dengan X",
        "pertanyaan": "Buku apa saja yang berada dalam satu seri dengan buku X?",
        "kueri": "cq/cq01_buku_satu_seri",
        "binding": "acuan",
        "kolom": "buku",
        "label_param": "Pilih buku",
        "label_kolom": "Buku",
        "jenis": "individu",
        "kelas": "Buku",
        "default": "Edensor",
        "contoh_singkat": "Edensor (transitif + invers)",
        "aksioma_kode": "owl:TransitiveProperty + owl:inverseOf",
        "aksioma_judul": "Properti transitif dan inversnya",
        "aksioma_penjelasan": (
            "Properti pustaka:lanjutanDari dideklarasikan sebagai owl:TransitiveProperty "
            "(aturan OWL 2 RL prp-trp) dan pustaka:dilanjutkanOleh adalah inversnya "
            "(owl:inverseOf, prp-inv1/prp-inv2). Di file .owl setiap buku hanya menyebut "
            "pendahulu langsungnya (Edensor lanjutanDari Sang Pemimpi). Reasoner menurunkan "
            "Edensor lanjutanDari Laskar Pelangi (transitif) dan Edensor dilanjutkanOleh "
            "Maryamah Karpov (invers), sehingga seluruh anggota seri ditemukan."
        ),
    },
    {
        "id": "cq2",
        "kode": "CQ2",
        "judul": "CQ2 — Pendahulu buku Y",
        "pertanyaan": "Buku apa saja yang perlu dibaca lebih dulu sebelum buku Y?",
        "kueri": "cq/cq02_buku_pendahulu",
        "binding": "buku",
        "kolom": "pendahulu",
        "label_param": "Pilih buku",
        "label_kolom": "Buku pendahulu",
        "jenis": "individu",
        "kelas": "Buku",
        "default": "RumahKaca",
        "contoh_singkat": "Rumah Kaca (transitif)",
        "aksioma_kode": "owl:TransitiveProperty",
        "aksioma_judul": "Properti transitif (owl:TransitiveProperty)",
        "aksioma_penjelasan": (
            "Properti pustaka:lanjutanDari bersifat transitif (aturan prp-trp). Tanpa reasoning "
            "hanya pendahulu langsung yang muncul (Rumah Kaca lanjutanDari Jejak Langkah). "
            "Setelah reasoning, rantai Jejak Langkah → Anak Semua Bangsa → Bumi Manusia ikut "
            "diturunkan sehingga seluruh urutan baca Tetralogi Buru tampil."
        ),
    },
    {
        "id": "cq3",
        "kode": "CQ3",
        "judul": "CQ3 — Anggota suatu kelas K",
        "pertanyaan": "Individu apa saja yang termasuk kelas K (termasuk lewat subkelas)?",
        "kueri": "cq/cq03_anggota_kelas",
        "binding": "kelas",
        "kolom": "item",
        "label_param": "Pilih kelas",
        "label_kolom": "Individu",
        "jenis": "kelas",
        "kelas": None,
        "default": "BukuFiksi",
        "contoh_singkat": "Buku Fiksi (subClassOf)",
        "aksioma_kode": "rdfs:subClassOf",
        "aksioma_judul": "Hierarki kelas (rdfs:subClassOf)",
        "aksioma_penjelasan": (
            "Aksioma rdfs:subClassOf (aturan OWL 2 RL cax-sco) mewariskan keanggotaan dari "
            "subkelas ke kelas induknya. Setiap individu hanya diberi kelas paling spesifik "
            "(Novel, KumpulanCerpen, BukuTeks, AnggotaMahasiswa, dan seterusnya), sehingga kueri "
            "pada kelas induk (BukuFiksi, Buku, Anggota, Orang) kosong tanpa reasoning dan baru "
            "terisi setelah reasoning."
        ),
    },
    {
        "id": "cq4",
        "kode": "CQ4",
        "judul": "CQ4 — Karya penulis P",
        "pertanyaan": "Buku apa saja yang ditulis oleh penulis P?",
        "kueri": "cq/cq04_karya_penulis",
        "binding": "penulis",
        "kolom": "buku",
        "label_param": "Pilih penulis",
        "label_kolom": "Buku",
        "jenis": "individu",
        "kelas": "Penulis",
        "default": "AndreaHirata",
        "contoh_singkat": "Andrea Hirata (invers)",
        "aksioma_kode": "owl:inverseOf",
        "aksioma_judul": "Properti invers (owl:inverseOf)",
        "aksioma_penjelasan": (
            "Properti pustaka:menulis adalah invers (owl:inverseOf, aturan OWL 2 RL "
            "prp-inv1/prp-inv2) dari pustaka:ditulisOleh. Di file .owl hanya arah "
            "Buku ditulisOleh Penulis yang ditulis, sehingga kueri memakai menulis "
            "mengembalikan 0 baris tanpa reasoning dan baru terisi setelah reasoning."
        ),
    },
    {
        "id": "cq7",
        "kode": "CQ7",
        "judul": "CQ7 — Terbitan penerbit X",
        "pertanyaan": "Buku apa saja yang diterbitkan oleh penerbit X?",
        "kueri": "cq/cq07_terbitan_penerbit",
        "binding": "penerbit",
        "kolom": "buku",
        "label_param": "Pilih penerbit",
        "label_kolom": "Buku",
        "jenis": "individu",
        "kelas": "Penerbit",
        "default": "GramediaPustakaUtama",
        "contoh_singkat": "Gramedia (invers)",
        "aksioma_kode": "owl:inverseOf",
        "aksioma_judul": "Properti invers (owl:inverseOf)",
        "aksioma_penjelasan": (
            "Properti pustaka:menerbitkan dideklarasikan sebagai invers (owl:inverseOf, aturan "
            "OWL 2 RL prp-inv1/prp-inv2) dari pustaka:diterbitkanOleh. Karena file .owl hanya "
            "mencatat arah Buku diterbitkanOleh Penerbit, kueri memakai menerbitkan menghasilkan "
            "0 baris tanpa reasoning."
        ),
    },
    {
        "id": "cq8",
        "kode": "CQ8",
        "judul": "CQ8 — Riwayat pinjam anggota A",
        "pertanyaan": "Buku apa saja yang pernah dipinjam oleh anggota A?",
        "kueri": "cq/cq08_riwayat_pinjam_anggota",
        "binding": "anggota",
        "kolom": "buku",
        "label_param": "Pilih anggota",
        "label_kolom": "Buku",
        "jenis": "individu",
        "kelas": "Anggota",
        "default": "RinaWowor",
        "contoh_singkat": "Rina Wowor (rantai properti)",
        "aksioma_kode": "owl:propertyChainAxiom",
        "aksioma_judul": "Rantai properti (owl:propertyChainAxiom)",
        "aksioma_penjelasan": (
            "pustaka:pernahMeminjam didefinisikan dengan owl:propertyChainAxiom "
            "(melakukanPeminjaman, bukuDipinjam), aturan OWL 2 RL prp-spo2. Peminjaman "
            "ditulis sebagai individu tersendiri (Peminjaman peminjam Anggota, Peminjaman "
            "bukuDipinjam Buku). Reasoner lebih dulu membalik peminjam menjadi "
            "melakukanPeminjaman (invers), lalu merangkai keduanya menjadi Anggota "
            "pernahMeminjam Buku. Tanpa reasoning hasilnya 0 baris."
        ),
    },
    {
        "id": "cq9",
        "kode": "CQ9",
        "judul": "CQ9 — Buku berkaitan dengan X",
        "pertanyaan": "Buku apa saja yang berkaitan (bertopik serupa) dengan buku X?",
        "kueri": "cq/cq09_buku_berkaitan",
        "binding": "acuan",
        "kolom": "terkait",
        "label_param": "Pilih buku",
        "label_kolom": "Buku terkait",
        "jenis": "individu",
        "kelas": "Buku",
        "default": "SemanticWebWorkingOntologist",
        "contoh_singkat": "Working Ontologist (simetris)",
        "aksioma_kode": "owl:SymmetricProperty",
        "aksioma_judul": "Properti simetris (owl:SymmetricProperty)",
        "aksioma_penjelasan": (
            "Properti pustaka:berkaitanDengan bersifat simetris (owl:SymmetricProperty, aturan "
            "OWL 2 RL prp-symp). Fakta ditulis satu arah (A Semantic Web Primer berkaitanDengan "
            "Semantic Web for the Working Ontologist), sehingga dari arah sebaliknya pasangan itu "
            "baru ditemukan setelah reasoning menurunkan triple kebalikannya."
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
            "Silakan pilih salah satu dari CQ1, CQ2, CQ3, CQ4, CQ7, CQ8, atau CQ9."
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
