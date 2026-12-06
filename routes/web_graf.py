"""Route visualisasi graf pengetahuan dengan vis-network (pemilik: Russell - fitur pilihan)."""
from flask import Blueprint, render_template, request, url_for
from rdflib.namespace import RDF

from core import graph, helpers, sparql
from core.graph import K

bp = Blueprint("web_graf", __name__)

FITUR = [{
    "judul": "Visualisasi graf pengetahuan",
    "deskripsi": (
        "Jelajahi jejaring entitas dan relasi Kuliner Manado secara interaktif (vis-network). "
        "Tepi eksplisit dan hasil inferensi OWL 2 RL dibedakan warna dan dapat ditampilkan/disembunyikan."
    ),
    "endpoint": "web_graf.graf",
    "pilihan": None,
    "inferensi": True,
    "urutan": 60,
    "pemilik": "Russell",
    "tombol": "Buka graf",
}]

KELOMPOK_KATEGORI = [
    ("Resep", "Resep"),
    ("BahanOlahan", "Bahan olahan"),
    ("Bahan", "Bahan"),
    ("TeknikMasak", "Teknik masak"),
    ("Daerah", "Daerah"),
]
LABEL_KATEGORI = dict(KELOMPOK_KATEGORI)

CONTOH_FOKUS = [
    {"id": "", "judul": "Seluruh ontologi"},
    {"id": "NasiJaha", "judul": "Nasi Jaha (transitif)"},
    {"id": "Kelapa", "judul": "Kelapa (transitif + invers)"},
    {"id": "SambalRoa", "judul": "Sambal Roa (simetris + transitif)"},
    {"id": "Tinutuan", "judul": "Tinutuan"},
    {"id": "KotaManado", "judul": "Kota Manado (invers)"},
    {"id": "Direbus", "judul": "Direbus (invers)"},
]


def _kategori_simpul(entitas) -> str:
    """Tentukan kategori visual untuk satu individu (hanya baca graf cache)."""
    g = graph.graf_inferensi()
    if (entitas, RDF.type, K.Resep) in g:
        return "Resep"
    if (entitas, RDF.type, K.BahanOlahan) in g:
        return "BahanOlahan"
    if (entitas, RDF.type, K.Bahan) in g:
        return "Bahan"
    if (entitas, RDF.type, K.TeknikMasak) in g:
        return "TeknikMasak"
    if (entitas, RDF.type, K.Daerah) in g:
        return "Daerah"
    return "Lainnya"


def _opsi_fokus_berkelompok() -> tuple[list[dict], set[str]]:
    """Kelompokkan semua individu domain untuk dropdown fokus entitas."""
    resep = helpers.daftar_individu("Resep")
    bahan_olahan = helpers.daftar_individu("BahanOlahan")
    id_olahan = {oid for oid, _ in bahan_olahan}
    bahan_lain = [(oid, lbl) for oid, lbl in helpers.daftar_individu("Bahan") if oid not in id_olahan]
    teknik = helpers.daftar_individu("TeknikMasak")
    daerah = helpers.daftar_individu("Daerah")

    kelompok = [
        {"grup": "Resep", "opsi": resep},
        {"grup": "Bahan olahan", "opsi": bahan_olahan},
        {"grup": "Bahan dasar", "opsi": bahan_lain},
        {"grup": "Teknik masak", "opsi": teknik},
        {"grup": "Daerah", "opsi": daerah},
    ]
    valid_ids = {oid for g in kelompok for oid, _ in g["opsi"]}
    return kelompok, valid_ids


def _bangun_data_graf(baris: list[dict], fokus_uri=None) -> dict:
    """Konversi hasil kueri web/graf_relasi menjadi payload simpul & tepi untuk vis-network."""
    fokus_id = helpers.local_name(fokus_uri) if fokus_uri is not None else None
    simpul_map: dict[str, dict] = {}
    edges: list[dict] = []
    hitung_pred: dict[str, dict] = {}

    def pastikan_simpul(uri_term) -> str:
        sid = helpers.local_name(uri_term)
        if sid not in simpul_map:
            kat = _kategori_simpul(uri_term)
            simpul_map[sid] = {
                "id": sid,
                "label": helpers.label(uri_term),
                "kategori": kat,
                "kategori_label": LABEL_KATEGORI.get(kat, kat),
                "url": url_for("utama.entitas", nama=sid),
                "fokus_url": url_for("web_graf.graf", fokus=sid),
                "eks_count": 0,
                "inf_count": 0,
                "is_fokus": sid == fokus_id,
            }
        return sid

    if fokus_uri is not None:
        pastikan_simpul(fokus_uri)

    for idx, b in enumerate(baris):
        s, p, o = b["s"], b["p"], b["o"]
        if not (helpers.adalah_domain(s) and helpers.adalah_domain(p) and helpers.adalah_domain(o)):
            continue
        sid = pastikan_simpul(s)
        oid = pastikan_simpul(o)
        pred_id = helpers.local_name(p)
        pred_label = helpers.label(p)
        inf = graph.adalah_inferensi(s, p, o)

        edges.append({
            "id": f"e{idx}",
            "from": sid,
            "to": oid,
            "predikat": pred_id,
            "label": pred_label,
            "inferensi": inf,
        })

        kunci_hitung = "inf_count" if inf else "eks_count"
        simpul_map[sid][kunci_hitung] += 1
        simpul_map[oid][kunci_hitung] += 1

        stat_p = hitung_pred.setdefault(pred_id, {"id": pred_id, "label": pred_label, "eks": 0, "inf": 0})
        stat_p["inf" if inf else "eks"] += 1

    nodes = sorted(simpul_map.values(), key=lambda n: (not n["is_fokus"], n["label"].lower()))
    properti = sorted(hitung_pred.values(), key=lambda x: x["id"])
    jml_inf = sum(1 for e in edges if e["inferensi"])
    jml_eks = len(edges) - jml_inf

    return {
        "nodes": nodes,
        "edges": edges,
        "properti": properti,
        "fokus_id": fokus_id,
        "ringkasan": {
            "simpul": len(nodes),
            "tepi_total": len(edges),
            "tepi_eksplisit": jml_eks,
            "tepi_inferensi": jml_inf,
        },
    }


@bp.route("/graf")
def graf():
    fokus_raw = (request.args.get("fokus") or "").strip()
    kelompok_fokus, valid_ids = _opsi_fokus_berkelompok()
    peringatan = None
    fokus_uri = None

    if fokus_raw:
        kandidat = helpers.entitas_dari_input(fokus_raw)
        if kandidat is None or helpers.local_name(kandidat) not in valid_ids:
            peringatan = (
                f"Entitas '{fokus_raw}' tidak ditemukan sebagai individu dalam ontologi. "
                "Silakan pilih entitas dari daftar atau tampilkan seluruh ontologi."
            )
        else:
            fokus_uri = kandidat

    hasil = None
    graf_data = None
    if not peringatan:
        hasil = sparql.jalankan("web/graf_relasi", inferensi=True, fokus=fokus_uri)
        graf_data = _bangun_data_graf(hasil.baris, fokus_uri=fokus_uri)

    return render_template(
        "web/graf.html",
        contoh_fokus=CONTOH_FOKUS,
        kelompok_fokus=kelompok_fokus,
        kelompok_kategori=KELOMPOK_KATEGORI,
        fokus_raw=fokus_raw,
        fokus_uri=fokus_uri,
        peringatan=peringatan,
        hasil=hasil,
        graf_data=graf_data,
    )
