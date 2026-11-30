"""Halaman utama dan halaman detail entitas (pemilik: Gibran)."""
from flask import Blueprint, abort, current_app, redirect, render_template, request, url_for
from rdflib import URIRef
from rdflib.namespace import OWL, RDF, RDFS

from core import graph, helpers, sparql

bp = Blueprint("utama", __name__)

FITUR = [{
    "judul": "Detail entitas & Linked Data",
    "deskripsi": "Semua fakta tentang satu resep/bahan, fakta hasil inferensi ditandai, "
                 "plus tautan Linked Data (rdfs:seeAlso) ke Wikidata.",
    "endpoint": "utama.jelajah",
    "pilihan": "ItemKuliner",
    "inferensi": True,
    "urutan": 90,
    "pemilik": "Gibran",
    "tombol": "Buka detail",
}]

# Predikat non-domain yang tetap ditampilkan di halaman entitas
PREDIKAT_UMUM = {RDF.type, OWL.sameAs, RDFS.seeAlso}
TAUTAN_LUAR = {OWL.sameAs, RDFS.seeAlso}


@bp.route("/")
def index():
    kartu = []
    for f in current_app.config["FITUR"]:
        opsi = helpers.daftar_individu(f["pilihan"]) if f["pilihan"] else []
        kartu.append({**f, "opsi": opsi})
    return render_template(
        "index.html",
        kartu=kartu,
        modul_gagal=current_app.config["MODUL_GAGAL"],
        statistik={
            "triple_asli": len(graph.graf_asli()),
            "triple_inferensi": len(graph.graf_inferensi()),
            "inferensi_domain": len(graph.triple_inferensi()),
        },
    )


def _relevan(p, o) -> bool:
    if p == RDF.type:
        return helpers.adalah_domain(o)
    if p in TAUTAN_LUAR:
        return isinstance(o, URIRef) and o != p
    return helpers.adalah_domain(p)


@bp.route("/jelajah")
def jelajah():
    """Dari dropdown halaman utama (?id=...) ke /entitas/<id>."""
    s = helpers.entitas_dari_input(request.args.get("id"))
    if s is None:
        return redirect(url_for("utama.index"))
    return redirect(url_for("utama.entitas", nama=helpers.local_name(s)))


@bp.route("/entitas/<nama>")
def entitas(nama):
    s = helpers.entitas_dari_input(nama)
    if s is None:
        abort(404)
    keluar = sparql.jalankan("inti/entitas_keluar", inferensi=True, s=s)
    masuk = sparql.jalankan("inti/entitas_masuk", inferensi=True, o=s)

    def tandai(baris, subj=None, obj=None):
        hasil = []
        for b in baris:
            ss = subj if subj is not None else b["s"]
            oo = obj if obj is not None else b["o"]
            if not _relevan(b["p"], oo if subj is not None else ss):
                continue
            hasil.append({**b, "inferensi": graph.adalah_inferensi(ss, b["p"], oo)})
        return hasil

    keluar_rows = tandai(keluar.baris, subj=s)
    masuk_rows = [b for b in tandai(masuk.baris, obj=s) if b["p"] not in TAUTAN_LUAR]
    tautan = [b["o"] for b in keluar_rows
              if b["p"] in TAUTAN_LUAR and not helpers.adalah_domain(b["o"])]
    return render_template(
        "entitas.html",
        s=s,
        keluar=[b for b in keluar_rows if b["p"] not in TAUTAN_LUAR],
        masuk=masuk_rows,
        tautan=tautan,
        hasil_keluar=keluar,
        hasil_masuk=masuk,
    )
