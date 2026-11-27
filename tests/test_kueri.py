"""Setiap file queries/**/*.rq harus valid dan bisa dijalankan (pemilik: Gibran)."""
import pytest

from core import sparql


@pytest.mark.parametrize("nama", sparql.semua_kueri())
@pytest.mark.parametrize("inferensi", [False, True])
def test_kueri_bisa_dijalankan(nama, inferensi):
    sparql.jalankan(nama, inferensi=inferensi)


def test_nama_kueri_tidak_valid_ditolak():
    with pytest.raises(ValueError):
        sparql.muat("../config")
