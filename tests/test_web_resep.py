"""Tes otomatis untuk route resep, bahan, dan teknik masak (pemilik: Russell)."""
import pytest


def test_kartu_fitur_resep_terdaftar_di_beranda(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    for path in (
        "/resep-per-bahan",
        "/bahan-resep",
        "/bahan-resep/inferensi",
        "/resep-per-teknik",
    ):
        assert f'action="{path}"' in html


def test_resep_per_bahan_tanpa_reasoning(client):
    r = client.get("/resep-per-bahan?id=Kelapa")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Klappertaart" in html
    assert "Nasi jaha" not in html
    assert "SPARQL yang dijalankan" in html
    assert "TANPA reasoning OWL 2 RL" in html


def test_bahan_resep_tanpa_vs_dengan_inferensi(client):
    r_tanpa = client.get("/bahan-resep?id=NasiJaha")
    assert r_tanpa.status_code == 200
    html_tanpa = r_tanpa.data.decode("utf-8")
    assert "Santan" in html_tanpa
    assert "Kelapa" not in html_tanpa
    assert "SPARQL yang dijalankan" in html_tanpa

    r_inf = client.get("/bahan-resep/inferensi?id=NasiJaha")
    assert r_inf.status_code == 200
    html_inf = r_inf.data.decode("utf-8")
    assert "Santan" in html_inf
    assert "Kelapa" in html_inf
    assert "DENGAN reasoning OWL 2 RL" in html_inf
    assert "SPARQL yang dijalankan" in html_inf


def test_resep_per_teknik_pakai_invers(client):
    r = client.get("/resep-per-teknik?id=Dibakar")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Ikan bakar dabu-dabu" in html
    assert "Lalampa" in html
    assert "SPARQL yang dijalankan" in html
    assert "DENGAN reasoning OWL 2 RL" in html


@pytest.mark.parametrize(
    "url",
    [
        "/resep-per-bahan",
        "/resep-per-bahan?id=TidakAda",
        "/resep-per-bahan?id=Tinutuan",
        "/resep-per-bahan?id=Kelapa%20}%20DROP",
        "/bahan-resep",
        "/bahan-resep?id=Kelapa",
        "/bahan-resep/inferensi",
        "/bahan-resep/inferensi?id=TidakAda",
        "/resep-per-teknik",
        "/resep-per-teknik?id=Tinutuan",
    ],
)
def test_input_tidak_valid_dialihkan_ke_beranda(client, url):
    r = client.get(url)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/")
