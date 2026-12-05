"""Tes kueri pertanyaan kompetensi CQ5-CQ8 dan dokumentasi CQ (pemilik: Aldias)."""
from pathlib import Path

import pytest

from core import helpers, sparql

ROOT = Path(__file__).resolve().parent.parent


def test_cq5_jumlah_per_kategori_count_group_by():
    """CQ5 menghitung jumlah resep per kategori (4 kategori, total 22 resep)."""
    cmp = sparql.bandingkan("cq/cq05_jumlah_per_kategori", kolom="kategori")
    assert cmp["dengan"].kolom == ["kategori", "jumlah"]
    assert len(cmp["tanpa"]) == 4
    assert len(cmp["dengan"]) == 4

    ringkas = {
        helpers.local_name(b["kategori"]): int(b["jumlah"])
        for b in cmp["dengan"].baris
    }
    assert ringkas == {
        "MakananUtama": 10,
        "Kudapan": 7,
        "Minuman": 3,
        "HidanganPendamping": 2,
    }
    assert sum(ringkas.values()) == 22


def test_cq6_cari_resep_filter_pedas_dan_harga():
    """CQ6 menyaring resep berdasarkan tingkatPedas >= minPedas dan hargaPerkiraan <= maksHarga."""
    hasil = sparql.jalankan(
        "cq/cq06_cari_resep",
        inferensi=True,
        minPedas=2,
        maksHarga=35000,
    )
    assert hasil.kolom == ["resep", "pedas", "harga"]
    assert len(hasil) == 6
    for b in hasil.baris:
        assert int(b["pedas"]) >= 2
        assert int(b["harga"]) <= 35000


def test_cq6_filter_opsional_tanpa_binding_mengembalikan_semua_resep():
    """CQ6 tanpa binding tetap aman dijalankan dan mengembalikan seluruh 22 resep."""
    hasil = sparql.jalankan("cq/cq06_cari_resep", inferensi=True)
    assert len(hasil) == 22


@pytest.mark.parametrize(
    ("kueri", "kolom", "bindings", "contoh_inferensi", "jumlah_dengan"),
    [
        (
            "cq/cq07_kuliner_per_daerah",
            "resep",
            {"daerah": helpers.uri("KotaManado")},
            helpers.uri("Tinutuan"),
            11,
        ),
        (
            "cq/cq08_pasangan_sajian",
            "pasangan",
            {"item": helpers.uri("SambalRoa")},
            helpers.uri("Tinutuan"),
            2,
        ),
    ],
)
def test_cq7_dan_cq8_berbeda_dengan_reasoning(
    kueri, kolom, bindings, contoh_inferensi, jumlah_dengan
):
    """CQ7 (inverseOf) dan CQ8 (SymmetricProperty) bertambah setelah reasoning."""
    cmp = sparql.bandingkan(kueri, kolom=kolom, **bindings)
    assert cmp["dengan"].kolom == [kolom]
    assert len(cmp["tanpa"]) == 0
    assert len(cmp["dengan"]) == jumlah_dengan
    assert contoh_inferensi in cmp["hanya_inferensi"]


def test_semua_8_cq_dan_dokumentasi_lengkap():
    """Semua 8 file CQ ada dan docs/pertanyaan_kompetensi.md memuat CQ1-CQ8."""
    kueri_cq = [k for k in sparql.semua_kueri() if k.startswith("cq/")]
    assert len(kueri_cq) == 8

    doc = ROOT / "docs" / "pertanyaan_kompetensi.md"
    assert doc.exists()
    teks = doc.read_text(encoding="utf-8")
    for nomor in range(1, 9):
        assert f"## CQ{nomor}:" in teks
