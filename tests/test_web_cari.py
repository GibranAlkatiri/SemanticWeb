"""Tes otomatis untuk route pencarian resep /cari (pemilik: Russell)."""
import pytest


def test_kartu_cari_terdaftar_di_beranda(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert 'action="/cari"' in html
    assert "Cari resep (pedas &amp; harga)" in html


def test_cari_tanpa_filter_menampilkan_semua_resep(client):
    r = client.get("/cari")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "23 resep ditemukan" in html
    assert "Tinutuan" in html
    assert "Klappertaart" in html
    assert "SPARQL yang dijalankan" in html
    assert "cq/cq06_cari_resep.rq" in html


def test_cari_dengan_filter_pedas_dan_harga(client):
    r = client.get("/cari?min_pedas=2&maks_harga=35000")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "7 resep ditemukan" in html
    assert "Panada" in html
    assert "Gohu" in html
    assert "Nasi goreng roa" in html
    assert "Cakalang rica-rica" in html
    assert "Klappertaart" not in html
    assert "SPARQL yang dijalankan" in html


def test_cari_satu_filter_saja(client):
    r_pedas = client.get("/cari?min_pedas=4")
    assert r_pedas.status_code == 200
    html_pedas = r_pedas.data.decode("utf-8")
    assert "Cakalang rica-rica" in html_pedas
    assert "Klappertaart" not in html_pedas
    assert "SPARQL yang dijalankan" in html_pedas

    r_harga = client.get("/cari?maks_harga=10000")
    assert r_harga.status_code == 200
    html_harga = r_harga.data.decode("utf-8")
    assert "Panada" in html_harga
    assert "Gohu" in html_harga
    assert "SPARQL yang dijalankan" in html_harga


def test_cari_hasil_kosong_tetap_aman(client):
    r = client.get("/cari?min_pedas=5&maks_harga=1000")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "0 resep ditemukan" in html
    assert "Tidak ada resep yang memenuhi kriteria" in html
    assert "SPARQL yang dijalankan" in html


@pytest.mark.parametrize(
    "url",
    [
        "/cari?min_pedas=abc",
        "/cari?min_pedas=-1",
        "/cari?min_pedas=9",
        "/cari?maks_harga=mahal",
        "/cari?maks_harga=-5000",
        "/cari?min_pedas=2%20}%20DROP&maks_harga=30000",
    ],
)
def test_cari_input_tidak_valid_menampilkan_peringatan_bukan_500(client, url):
    r = client.get(url)
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "warning-box" in html
    assert "Input tidak valid" in html
