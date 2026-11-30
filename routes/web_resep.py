"""Route fitur resep, bahan, dan teknik masak (pemilik: Russell).

Sementara memakai kueri di queries/web/ sesuai kontrak RANCANGAN bagian 4
sambil menunggu queries/cq/ milik Aldias masuk ke main.
"""
from flask import Blueprint, redirect, render_template, request, url_for

from core import helpers, sparql

bp = Blueprint("web_resep", __name__)

FITUR = [
    {
        "judul": "Resep yang memakai bahan",
        "deskripsi": "Cari resep yang memakai suatu bahan secara langsung (tanpa reasoning).",
        "endpoint": "web_resep.resep_per_bahan",
        "pilihan": "Bahan",
        "param": "id",
        "inferensi": False,
        "urutan": 10,
        "pemilik": "Russell",
    },
    {
        "judul": "Bahan langsung resep",
        "deskripsi": "Daftar bahan yang tertulis langsung pada resep di file .owl (tanpa reasoning).",
        "endpoint": "web_resep.bahan_resep",
        "pilihan": "Resep",
        "param": "id",
        "inferensi": False,
        "urutan": 20,
        "pemilik": "Russell",
    },
    {
        "judul": "Bahan resep (dengan inferensi)",
        "deskripsi": "Bahan langsung maupun tidak langsung lewat bahan olahan (transitif mengandung).",
        "endpoint": "web_resep.bahan_resep_inferensi",
        "pilihan": "Resep",
        "param": "id",
        "inferensi": True,
        "urutan": 30,
        "pemilik": "Russell",
    },
    {
        "judul": "Resep per teknik masak",
        "deskripsi": "Daftar resep berdasarkan teknik masaknya lewat properti invers diterapkanPada.",
        "endpoint": "web_resep.resep_per_teknik",
        "pilihan": "TeknikMasak",
        "param": "id",
        "inferensi": True,
        "urutan": 40,
        "pemilik": "Russell",
    },
]


@bp.route("/resep-per-bahan")
def resep_per_bahan():
    bahan = helpers.entitas_dari_input(request.args.get("id"), kelas="Bahan")
    if bahan is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("web/cq01_resep_per_bahan", inferensi=False, bahan=bahan)
    return render_template(
        "hasil.html",
        judul=f"Resep yang memakai {helpers.label(bahan)}",
        keterangan=(
            "Hanya fakta eksplisit di file .owl (tanpa reasoning). "
            "Resep yang memakai bahan ini lewat bahan olahan belum muncul di sini."
        ),
        hasil=hasil,
    )


@bp.route("/bahan-resep")
def bahan_resep():
    resep = helpers.entitas_dari_input(request.args.get("id"), kelas="Resep")
    if resep is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("web/cq02_bahan_per_resep", inferensi=False, resep=resep)
    return render_template(
        "hasil.html",
        judul=f"Bahan langsung untuk {helpers.label(resep)}",
        keterangan=(
            "Hanya bahan yang tertulis langsung pada resep di file .owl "
            "(tanpa reasoning OWL 2 RL)."
        ),
        hasil=hasil,
    )


@bp.route("/bahan-resep/inferensi")
def bahan_resep_inferensi():
    resep = helpers.entitas_dari_input(request.args.get("id"), kelas="Resep")
    if resep is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("web/cq02_bahan_per_resep", inferensi=True, resep=resep)
    return render_template(
        "hasil.html",
        judul=f"Semua bahan untuk {helpers.label(resep)} (dengan inferensi)",
        keterangan=(
            "Mencakup bahan langsung dan bahan tidak langsung (lewat bahan olahan) "
            "hasil inferensi sifat transitif properti mengandung."
        ),
        hasil=hasil,
    )


@bp.route("/resep-per-teknik")
def resep_per_teknik():
    teknik = helpers.entitas_dari_input(request.args.get("id"), kelas="TeknikMasak")
    if teknik is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("web/cq04_resep_per_teknik", inferensi=True, teknik=teknik)
    return render_template(
        "hasil.html",
        judul=f"Resep dengan teknik masak {helpers.label(teknik)}",
        keterangan=(
            "Diperoleh melalui properti invers diterapkanPada "
            "(kebalikan dari dimasakDengan) hasil reasoning OWL 2 RL."
        ),
        hasil=hasil,
    )
