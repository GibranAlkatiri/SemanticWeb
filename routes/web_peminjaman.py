"""Route fitur peminjaman: riwayat pinjam anggota dan status pengembalian (pemilik: Gibran)."""
from datetime import date

from flask import Blueprint, redirect, render_template, request, url_for

from core import helpers, sparql

bp = Blueprint("web_peminjaman", __name__)

FITUR = [
    {
        "judul": "Riwayat pinjam anggota",
        "deskripsi": "Buku yang pernah dipinjam seorang anggota, diturunkan reasoner dari rantai "
                     "properti melakukanPeminjaman lalu bukuDipinjam.",
        "endpoint": "web_peminjaman.riwayat_anggota",
        "pilihan": "Anggota",
        "param": "id",
        "inferensi": True,
        "urutan": 45,
        "pemilik": "Gibran",
    },
    {
        "judul": "Daftar & status peminjaman",
        "deskripsi": "Semua transaksi peminjaman dengan status pengembalian, plus kueri peminjaman "
                     "yang dikembalikan terlambat (FILTER tanggal).",
        "endpoint": "web_peminjaman.daftar",
        "pilihan": None,
        "inferensi": False,
        "urutan": 58,
        "pemilik": "Gibran",
        "tombol": "Lihat peminjaman",
    },
]


@bp.route("/riwayat-anggota")
def riwayat_anggota():
    anggota = helpers.entitas_dari_input(request.args.get("id"), kelas="Anggota")
    if anggota is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq08_riwayat_pinjam_anggota", inferensi=True, anggota=anggota)
    return render_template(
        "hasil.html",
        judul=f"Buku yang pernah dipinjam {helpers.label(anggota)}",
        keterangan=(
            "pernahMeminjam tidak pernah ditulis di file .owl. Reasoner menurunkannya dari "
            "owl:propertyChainAxiom (melakukanPeminjaman, bukuDipinjam): anggota melakukan "
            "peminjaman P dan P meminjam buku B, maka anggota pernah meminjam B."
        ),
        hasil=hasil,
    )


def _status(b, hari_ini: date) -> tuple[str, str]:
    batas = b["batas"].toPython().date()
    if b["kembali"] is None:
        if batas < hari_ini:
            return "Belum kembali, lewat batas", "status-telat"
        return "Sedang dipinjam", "status-pinjam"
    kembali = b["kembali"].toPython().date()
    if kembali > batas:
        return f"Terlambat {(kembali - batas).days} hari", "status-telat"
    return "Tepat waktu", "status-ok"


@bp.route("/peminjaman")
def daftar():
    anggota = helpers.entitas_dari_input(request.args.get("anggota"), kelas="Anggota")
    semua = sparql.jalankan("peminjaman/daftar_peminjaman", inferensi=False, anggota=anggota)
    terlambat = sparql.jalankan("cq/cq10_peminjaman_terlambat", inferensi=False)
    hari_ini = date.today()
    baris = []
    for b in semua.baris:
        teks, kelas = _status(b, hari_ini)
        baris.append({**b, "status": teks, "kelas_status": kelas})
    return render_template(
        "web/peminjaman.html",
        semua=semua,
        baris=baris,
        terlambat=terlambat,
        anggota=anggota,
        opsi_anggota=helpers.daftar_individu("Anggota"),
        hari_ini=helpers.tanggal(hari_ini),
    )
