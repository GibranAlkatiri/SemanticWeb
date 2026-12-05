"""Route pemeriksaan kualitas data ontologi (pemilik: Aldias)."""
from flask import Blueprint, render_template

from core import sparql

bp = Blueprint("kualitas", __name__)

FITUR = [{
    "judul": "Pemeriksaan kualitas data",
    "deskripsi": "Menjalankan 5 kueri pemeriksaan kelengkapan atribut, skala pedas, dan pemakaian bahan pada ontologi.",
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
        "deskripsi": "Memeriksa apakah ada individu domain (owl:NamedIndividual) yang belum memiliki kuliner:nama.",
        "kueri": "kualitas/kualitas_01_tanpa_nama",
        "inferensi": False,
    },
    {
        "kode": "Q2",
        "judul": "Resep tidak lengkap",
        "deskripsi": "Memeriksa resep yang belum memiliki hargaPerkiraan, waktuMasakMenit, tingkatPedas, atau deskripsi.",
        "kueri": "kualitas/kualitas_02_resep_tidak_lengkap",
        "inferensi": False,
    },
    {
        "kode": "Q3",
        "judul": "Tingkat pedas di luar skala (0–5)",
        "deskripsi": "Memeriksa resep yang memiliki nilai tingkatPedas kurang dari 0 atau lebih dari 5.",
        "kueri": "kualitas/kualitas_03_pedas_di_luar_skala",
        "inferensi": False,
    },
    {
        "kode": "Q4",
        "judul": "Bahan tidak pernah dipakai",
        "deskripsi": "Memeriksa bahan yang tidak pernah digunakan (relasi mengandung) oleh item kuliner mana pun.",
        "kueri": "kualitas/kualitas_04_bahan_tidak_dipakai",
        "inferensi": True,
    },
    {
        "kode": "Q5",
        "judul": "Resep tanpa bahan",
        "deskripsi": "Memeriksa resep yang belum memiliki relasi mengandung ke bahan mana pun.",
        "kueri": "kualitas/kualitas_05_resep_tanpa_bahan",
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
