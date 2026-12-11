"""Route pencarian buku berdasarkan tahun terbit & jumlah halaman (pemilik: Russell)."""
from flask import Blueprint, render_template, request

from core import sparql

bp = Blueprint("web_cari", __name__)

FITUR = [{
    "judul": "Cari buku (tahun & tebal)",
    "deskripsi": (
        "Saring koleksi berdasarkan tahun terbit minimal dan jumlah halaman maksimal "
        "menggunakan SPARQL FILTER dengan parameter opsional."
    ),
    "endpoint": "web_cari.cari",
    "pilihan": None,
    "inferensi": False,
    "urutan": 55,
    "pemilik": "Russell",
    "tombol": "Cari buku",
}]

TAHUN_MIN, TAHUN_MAKS = 1450, 2026

CONTOH_FILTER = [
    {"judul": "Semua buku", "min_tahun": None, "maks_halaman": None},
    {"judul": "Terbit ≥ 2010 & ≤ 450 halaman", "min_tahun": 2010, "maks_halaman": 450},
    {"judul": "Terbit ≥ 2000", "min_tahun": 2000, "maks_halaman": None},
    {"judul": "Tipis (≤ 300 halaman)", "min_tahun": None, "maks_halaman": 300},
    {"judul": "Terbit ≥ 2009 & ≤ 600 halaman", "min_tahun": 2009, "maks_halaman": 600},
]


def _parse_int_opsional(teks: str | None, nama: str, minimum: int, maksimum: int | None = None):
    """Ubah string parameter angka menjadi int opsional dengan validasi rentang."""
    if teks is None:
        return None, None
    bersih = teks.strip()
    if not bersih:
        return None, None
    try:
        nilai = int(bersih)
    except (ValueError, TypeError):
        return None, f"{nama} harus berupa bilangan bulat (diterima: '{bersih}')."
    if nilai < minimum:
        return None, f"{nama} tidak boleh kurang dari {minimum}."
    if maksimum is not None and nilai > maksimum:
        return None, f"{nama} harus berada di antara {minimum} sampai {maksimum}."
    return nilai, None


@bp.route("/cari")
def cari():
    min_tahun_raw = request.args.get("min_tahun", "")
    maks_halaman_raw = request.args.get("maks_halaman", "")

    min_tahun, galat_tahun = _parse_int_opsional(
        min_tahun_raw, "Tahun terbit minimal", minimum=TAHUN_MIN, maksimum=TAHUN_MAKS
    )
    maks_halaman, galat_halaman = _parse_int_opsional(
        maks_halaman_raw, "Jumlah halaman maksimal", minimum=1
    )

    peringatan = [g for g in (galat_tahun, galat_halaman) if g]
    hasil = None
    baris_tampil = []

    if not peringatan:
        hasil = sparql.jalankan(
            "cq/cq06_cari_buku",
            inferensi=False,
            minTahun=min_tahun,
            maksHalaman=maks_halaman,
        )
        for b in hasil.baris:
            baris_tampil.append({
                "buku": b["buku"],
                "tahun": int(b["tahun"]),
                "halaman": int(b["halaman"]),
            })

    return render_template(
        "web/cari.html",
        contoh_filter=CONTOH_FILTER,
        tahun_min=TAHUN_MIN,
        tahun_maks=TAHUN_MAKS,
        min_tahun=min_tahun,
        maks_halaman=maks_halaman,
        min_tahun_raw=min_tahun_raw.strip(),
        maks_halaman_raw=maks_halaman_raw.strip(),
        peringatan=peringatan,
        hasil=hasil,
        baris_tampil=baris_tampil,
    )
