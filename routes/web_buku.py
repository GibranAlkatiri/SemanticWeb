"""Route fitur buku: seri, pendahulu, karya penulis, dan terbitan penerbit (pemilik: Russell).

Memakai kueri kompetensi (CQ) di queries/cq/.
"""
from flask import Blueprint, redirect, render_template, request, url_for

from core import helpers, sparql

bp = Blueprint("web_buku", __name__)

FITUR = [
    {
        "judul": "Buku dalam satu seri",
        "deskripsi": "Buku yang terhubung langsung lewat lanjutanDari, hanya fakta eksplisit (tanpa reasoning).",
        "endpoint": "web_buku.seri",
        "pilihan": "Buku",
        "param": "id",
        "inferensi": False,
        "urutan": 10,
        "pemilik": "Russell",
    },
    {
        "judul": "Buku dalam satu seri (dengan inferensi)",
        "deskripsi": "Seluruh anggota seri lewat sifat transitif lanjutanDari dan inversnya dilanjutkanOleh.",
        "endpoint": "web_buku.seri_inferensi",
        "pilihan": "Buku",
        "param": "id",
        "inferensi": True,
        "urutan": 20,
        "pemilik": "Russell",
    },
    {
        "judul": "Urutan baca (buku pendahulu)",
        "deskripsi": "Buku yang perlu dibaca lebih dulu sebelum buku pilihan, lengkap dengan urutan bacanya.",
        "endpoint": "web_buku.pendahulu",
        "pilihan": "Buku",
        "param": "id",
        "inferensi": True,
        "urutan": 25,
        "pemilik": "Russell",
    },
    {
        "judul": "Karya seorang penulis",
        "deskripsi": "Daftar buku karya penulis lewat properti invers menulis (kebalikan ditulisOleh).",
        "endpoint": "web_buku.karya_penulis",
        "pilihan": "Penulis",
        "param": "id",
        "inferensi": True,
        "urutan": 30,
        "pemilik": "Russell",
    },
    {
        "judul": "Buku terbitan penerbit",
        "deskripsi": "Daftar buku sebuah penerbit lewat properti invers menerbitkan (kebalikan diterbitkanOleh).",
        "endpoint": "web_buku.terbitan",
        "pilihan": "Penerbit",
        "param": "id",
        "inferensi": True,
        "urutan": 40,
        "pemilik": "Russell",
    },
]


def _ambil(kelas):
    return helpers.entitas_dari_input(request.args.get("id"), kelas=kelas)


@bp.route("/seri")
def seri():
    buku = _ambil("Buku")
    if buku is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq01_buku_satu_seri", inferensi=False, acuan=buku)
    return render_template(
        "hasil.html",
        judul=f"Buku satu seri dengan {helpers.label(buku)}",
        keterangan=(
            "Hanya fakta eksplisit di file .owl (tanpa reasoning): buku yang langsung "
            "disebut sebagai pendahulunya. Anggota seri yang lebih jauh belum muncul di sini."
        ),
        hasil=hasil,
    )


@bp.route("/seri/inferensi")
def seri_inferensi():
    buku = _ambil("Buku")
    if buku is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq01_buku_satu_seri", inferensi=True, acuan=buku)
    return render_template(
        "hasil.html",
        judul=f"Semua buku satu seri dengan {helpers.label(buku)} (dengan inferensi)",
        keterangan=(
            "lanjutanDari bersifat transitif dan dilanjutkanOleh adalah inversnya, sehingga "
            "reasoner menemukan seluruh pendahulu dan lanjutan dalam seri yang sama."
        ),
        hasil=hasil,
    )


@bp.route("/pendahulu")
def pendahulu():
    buku = _ambil("Buku")
    if buku is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq02_buku_pendahulu", inferensi=True, buku=buku)
    return render_template(
        "hasil.html",
        judul=f"Buku yang perlu dibaca sebelum {helpers.label(buku)}",
        keterangan=(
            "Pendahulu langsung tertulis di .owl; pendahulu tidak langsung diturunkan dari "
            "sifat transitif lanjutanDari. Kolom urutan dihitung dari banyaknya pendahulu "
            "tiap buku, jadi urutan baca tetap benar walau dua buku terbit di tahun yang sama."
        ),
        hasil=hasil,
    )


@bp.route("/karya-penulis")
def karya_penulis():
    penulis = _ambil("Penulis")
    if penulis is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq04_karya_penulis", inferensi=True, penulis=penulis)
    return render_template(
        "hasil.html",
        judul=f"Buku karya {helpers.label(penulis)}",
        keterangan=(
            "Diperoleh melalui properti invers menulis (kebalikan dari ditulisOleh) "
            "hasil reasoning OWL 2 RL; di file .owl hanya arah Buku ditulisOleh Penulis yang ditulis."
        ),
        hasil=hasil,
    )


@bp.route("/terbitan")
def terbitan():
    penerbit = _ambil("Penerbit")
    if penerbit is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq07_terbitan_penerbit", inferensi=True, penerbit=penerbit)
    return render_template(
        "hasil.html",
        judul=f"Buku terbitan {helpers.label(penerbit)}",
        keterangan=(
            "Diperoleh melalui properti invers menerbitkan (kebalikan dari diterbitkanOleh) "
            "hasil reasoning OWL 2 RL."
        ),
        hasil=hasil,
    )
