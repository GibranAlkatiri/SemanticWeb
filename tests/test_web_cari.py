"""Tes otomatis untuk route pencarian buku /cari (pemilik: Russell)."""
import pytest


def test_kartu_cari_terdaftar_di_beranda(client):
    html = client.get("/").data.decode("utf-8")
    assert 'action="/cari"' in html
    assert "Cari buku (tahun &amp; tebal)" in html


def test_cari_tanpa_filter_menampilkan_semua_buku(client):
    html = client.get("/cari").data.decode("utf-8")
    assert "24 buku ditemukan" in html
    assert "Laskar Pelangi" in html
    assert "Robohnya Surau Kami" in html
    assert "SPARQL yang dijalankan" in html
    assert "cq/cq06_cari_buku.rq" in html


def test_cari_dengan_filter_tahun_dan_halaman(client):
    html = client.get("/cari?min_tahun=2010&maks_halaman=450").data.decode("utf-8")
    assert "7 buku ditemukan" in html
    assert "Rantau 1 Muara" in html
    assert "Matahari" in html
    assert "Laskar Pelangi" not in html
    assert "Ayat-Ayat Cinta 2" not in html


def test_cari_satu_filter_saja(client):
    html = client.get("/cari?maks_halaman=300").data.decode("utf-8")
    assert "5 buku ditemukan" in html
    assert "Robohnya Surau Kami" in html
    assert "Introduction to Algorithms" not in html

    html = client.get("/cari?min_tahun=2000").data.decode("utf-8")
    assert "17 buku ditemukan" in html
    assert "Bumi Manusia" not in html


def test_cari_hasil_kosong_tetap_aman(client):
    html = client.get("/cari?min_tahun=2026&maks_halaman=10").data.decode("utf-8")
    assert "0 buku ditemukan" in html
    assert "Tidak ada buku yang memenuhi kriteria" in html
    assert "SPARQL yang dijalankan" in html


@pytest.mark.parametrize(
    "url",
    [
        "/cari?min_tahun=abc",
        "/cari?min_tahun=1000",
        "/cari?min_tahun=3000",
        "/cari?maks_halaman=tebal",
        "/cari?maks_halaman=0",
        "/cari?min_tahun=2010%20}%20DROP&maks_halaman=300",
    ],
)
def test_cari_input_tidak_valid_menampilkan_peringatan_bukan_500(client, url):
    r = client.get(url)
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "warning-box" in html
    assert "Input tidak valid" in html
