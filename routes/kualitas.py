"""Route pemeriksaan kualitas data ontologi (pemilik: Aldias)."""
from flask import Blueprint, render_template

from core import sparql

bp = Blueprint("kualitas", __name__)

FITUR = [{
    "judul": "Pemeriksaan kualitas data",
    "deskripsi": "Menjalankan 6 kueri pemeriksaan kelengkapan, nilai ganda, keterhubungan "
                 "penulis-buku, dan konsistensi tanggal peminjaman.",
    "endpoint": "kualitas.laporan",
    "pilihan": None,
    "inferensi": True,
    "urutan": 70,
    "pemilik": "Aldias",
    "tombol": "Periksa kualitas",
}]

DAFTAR_PEMERIKSAAN = [
    {
        "kode": "Q1",
        "judul": "Individu tanpa nama",
        "deskripsi": "Individu domain (owl:NamedIndividual) yang belum memiliki pustaka:nama.",
        "kueri": "kualitas/kualitas_01_tanpa_nama",
        "inferensi": False,
    },
    {
        "kode": "Q2",
        "judul": "Buku tidak lengkap",
        "deskripsi": "Buku tanpa tahunTerbit, jumlahHalaman, jumlahEksemplar, deskripsi, atau penerbit.",
        "kueri": "kualitas/kualitas_02_buku_tidak_lengkap",
        "inferensi": False,
    },
    {
        "kode": "Q3",
        "judul": "Buku dengan nilai ganda",
        "deskripsi": "Buku yang memiliki lebih dari satu tahunTerbit, jumlahHalaman, atau penerbit "
                     "(agregasi COUNT + GROUP BY + HAVING).",
        "kueri": "kualitas/kualitas_03_nilai_ganda",
        "inferensi": False,
    },
    {
        "kode": "Q4",
        "judul": "Penulis tanpa karya",
        "deskripsi": "Penulis yang tidak menulis satu pun buku di koleksi. Memakai properti invers "
                     "menulis, jadi WAJIB dijalankan pada graf inferensi.",
        "kueri": "kualitas/kualitas_04_penulis_tanpa_karya",
        "inferensi": True,
    },
    {
        "kode": "Q5",
        "judul": "Buku tanpa penulis",
        "deskripsi": "Buku yang belum memiliki relasi ditulisOleh ke penulis mana pun.",
        "kueri": "kualitas/kualitas_05_buku_tanpa_penulis",
        "inferensi": False,
    },
    {
        "kode": "Q6",
        "judul": "Tanggal peminjaman tidak konsisten",
        "deskripsi": "Peminjaman yang batas kembali atau tanggal kembalinya lebih awal dari tanggal pinjam.",
        "kueri": "kualitas/kualitas_06_tanggal_tidak_konsisten",
        "inferensi": False,
    },
]


@bp.route("/kualitas")
def laporan():
    pemeriksaan = []
    for item in DAFTAR_PEMERIKSAAN:
        hasil = sparql.jalankan(item["kueri"], inferensi=item["inferensi"])
        pemeriksaan.append({
            **item,
            "hasil": hasil,
            "jumlah": len(hasil),
        })
    total_temuan = sum(p["jumlah"] for p in pemeriksaan)
    jumlah_bersih = sum(1 for p in pemeriksaan if p["jumlah"] == 0)
    return render_template(
        "kualitas/laporan.html",
        pemeriksaan=pemeriksaan,
        total_temuan=total_temuan,
        jumlah_bersih=jumlah_bersih,
    )
