"""Route pencarian resep berdasarkan tingkat pedas & harga (pemilik: Russell)."""
from flask import Blueprint, render_template, request

from core import sparql

bp = Blueprint("web_cari", __name__)

FITUR = [{
    "judul": "Cari resep (pedas & harga)",
    "deskripsi": (
        "Saring resep Kuliner Manado berdasarkan tingkat pedas minimal (0–5) "
        "dan harga perkiraan maksimal (Rupiah) menggunakan SPARQL FILTER."
    ),
    "endpoint": "web_cari.cari",
    "pilihan": None,
    "inferensi": False,
    "urutan": 55,
    "pemilik": "Russell",
    "tombol": "Cari resep",
}]

SKALA_PEDAS = [
    (0, "Tidak pedas"),
    (1, "Pedas ringan"),
    (2, "Pedas sedang"),
    (3, "Pedas"),
    (4, "Sangat pedas"),
    (5, "Ekstra pedas"),
]
LABEL_PEDAS = dict(SKALA_PEDAS)

CONTOH_FILTER = [
    {"judul": "Semua resep", "min_pedas": None, "maks_harga": None},
    {"judul": "Pedas ≥ 2 & ≤ Rp 35.000", "min_pedas": 2, "maks_harga": 35000},
    {"judul": "Pedas ≥ 3 & ≤ Rp 30.000", "min_pedas": 3, "maks_harga": 30000},
    {"judul": "Sangat pedas (≥ 4)", "min_pedas": 4, "maks_harga": None},
    {"judul": "Hemat (≤ Rp 15.000)", "min_pedas": None, "maks_harga": 15000},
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


def _format_rupiah(angka) -> str:
    try:
        return f"Rp {int(angka):,}".replace(",", ".")
    except (ValueError, TypeError):
        return str(angka)


@bp.route("/cari")
def cari():
    min_pedas_raw = request.args.get("min_pedas", "")
    maks_harga_raw = request.args.get("maks_harga", "")

    min_pedas, galat_pedas = _parse_int_opsional(
        min_pedas_raw, "Tingkat pedas minimal", minimum=0, maksimum=5
    )
    maks_harga, galat_harga = _parse_int_opsional(
        maks_harga_raw, "Harga maksimal", minimum=0
    )

    peringatan = [g for g in (galat_pedas, galat_harga) if g]
    hasil = None
    baris_tampil = []

    if not peringatan:
        hasil = sparql.jalankan(
            "cq/cq06_cari_resep",
            inferensi=False,
            minPedas=min_pedas,
            maksHarga=maks_harga,
        )
        for b in hasil.baris:
            pedas_int = int(b["pedas"])
            baris_tampil.append({
                "resep": b["resep"],
                "pedas": pedas_int,
                "label_pedas": LABEL_PEDAS.get(pedas_int, str(pedas_int)),
                "harga": int(b["harga"]),
                "harga_teks": _format_rupiah(b["harga"]),
            })

    return render_template(
        "web/cari.html",
        skala_pedas=SKALA_PEDAS,
        contoh_filter=CONTOH_FILTER,
        min_pedas=min_pedas,
        maks_harga=maks_harga,
        min_pedas_raw=min_pedas_raw.strip(),
        maks_harga_raw=maks_harga_raw.strip(),
        maks_harga_teks=_format_rupiah(maks_harga) if maks_harga is not None else None,
        peringatan=peringatan,
        hasil=hasil,
        baris_tampil=baris_tampil,
    )
