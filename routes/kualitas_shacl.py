"""Route validasi SHACL dengan pySHACL (pemilik: Aldias - fitur pilihan)."""
from flask import Blueprint, render_template
from pyshacl import validate
from rdflib import Graph
from rdflib.namespace import RDF, SH

import config
from core import graph, helpers

bp = Blueprint("kualitas_shacl", __name__)

FITUR = [{
    "judul": "Validasi SHACL",
    "deskripsi": "Validasi bentuk data ontologi terhadap aturan SHACL (kelengkapan atribut, tipe data, dan rentang nilai).",
    "endpoint": "kualitas_shacl.validasi",
    "pilihan": None,
    "inferensi": False,
    "urutan": 75,
    "pemilik": "Aldias",
    "tombol": "Jalankan validasi",
}]

ATURAN_RINGKAS = [
    ("IndividuShape", "Setiap individu bernama wajib punya tepat 1 pustaka:nama (string tak kosong)."),
    ("BukuShape", "Setiap Buku wajib punya >=1 ditulisOleh (Penulis), tepat 1 diterbitkanOleh (Penerbit), "
                  "deskripsi, tahunTerbit 1450–2026, jumlahHalaman > 0, dan jumlahEksemplar >= 1."),
    ("AnggotaShape", "Setiap Anggota wajib punya tepat 1 nomorAnggota."),
    ("PeminjamanShape", "Setiap Peminjaman wajib punya tepat 1 peminjam dan 1 buku, tanggalPinjam dan "
                        "batasKembali bertipe xsd:dateTime; tanggalPinjam tidak boleh setelah batasKembali "
                        "maupun tanggalKembali (sh:lessThanOrEquals)."),
]


def jalankan_validasi(data_graph: Graph | None = None) -> dict:
    """Jalankan pyshacl.validate tanpa inplace agar graf cache tidak termodifikasi."""
    teks_shapes = config.SHAPES_PATH.read_text(encoding="utf-8")
    shacl_graph = Graph()
    shacl_graph.parse(data=teks_shapes, format="turtle")

    graf_target = graph.graf_asli() if data_graph is None else data_graph
    conforms, results_graph, results_text = validate(
        data_graph=graf_target,
        shacl_graph=shacl_graph,
        inference="none",
    )

    pelanggaran = []
    for res in results_graph.subjects(RDF.type, SH.ValidationResult):
        fokus = results_graph.value(res, SH.focusNode)
        path = results_graph.value(res, SH.resultPath)
        nilai = results_graph.value(res, SH.value)
        pesan = results_graph.value(res, SH.resultMessage)
        keparahan = results_graph.value(res, SH.resultSeverity)
        pelanggaran.append({
            "fokus": fokus,
            "path": helpers.local_name(path) if path is not None else "-",
            "nilai": nilai,
            "pesan": str(pesan) if pesan is not None else "-",
            "keparahan": helpers.local_name(keparahan) if keparahan is not None else "Violation",
        })
    pelanggaran.sort(key=lambda item: (str(item["fokus"]), item["path"], item["pesan"]))

    return {
        "conforms": bool(conforms),
        "pelanggaran": pelanggaran,
        "laporan_teks": results_text,
        "teks_shapes": teks_shapes,
    }


@bp.route("/validasi")
def validasi():
    hasil = jalankan_validasi()
    return render_template(
        "kualitas/validasi.html",
        conforms=hasil["conforms"],
        pelanggaran=hasil["pelanggaran"],
        laporan_teks=hasil["laporan_teks"],
        teks_shapes=hasil["teks_shapes"],
        aturan=ATURAN_RINGKAS,
    )
