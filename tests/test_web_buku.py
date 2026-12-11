"""Tes otomatis untuk route seri, pendahulu, karya penulis, dan terbitan (pemilik: Russell)."""
import pytest

PATH_BUKU = ("/seri", "/seri/inferensi", "/pendahulu", "/karya-penulis", "/terbitan")


def test_kartu_fitur_buku_terdaftar_di_beranda(client):
    html = client.get("/").data.decode("utf-8")
    for path in PATH_BUKU:
        assert f'action="{path}"' in html


def test_seri_tanpa_vs_dengan_inferensi(client):
    html_tanpa = client.get("/seri?id=Edensor").data.decode("utf-8")
    assert "Sang Pemimpi" in html_tanpa
    assert "Laskar Pelangi" not in html_tanpa
    assert "Maryamah Karpov" not in html_tanpa
    assert "TANPA reasoning OWL 2 RL" in html_tanpa
    assert "SPARQL yang dijalankan" in html_tanpa

    html_inf = client.get("/seri/inferensi?id=Edensor").data.decode("utf-8")
    for judul in ("Laskar Pelangi", "Sang Pemimpi", "Maryamah Karpov"):
        assert judul in html_inf
    assert "DENGAN reasoning OWL 2 RL" in html_inf


def test_pendahulu_rumah_kaca(client):
    html = client.get("/pendahulu?id=RumahKaca").data.decode("utf-8")
    posisi = [html.index(j) for j in ("Bumi Manusia", "Anak Semua Bangsa", "Jejak Langkah")]
    assert posisi == sorted(posisi), "urutan baca harus Bumi Manusia, Anak Semua Bangsa, Jejak Langkah"
    assert "SPARQL yang dijalankan" in html


def test_karya_penulis_dan_terbitan_pakai_invers(client):
    html = client.get("/karya-penulis?id=AhmadFuadi").data.decode("utf-8")
    for judul in ("Negeri 5 Menara", "Ranah 3 Warna", "Rantau 1 Muara"):
        assert judul in html
    assert "DENGAN reasoning OWL 2 RL" in html

    html = client.get("/terbitan?id=HastaMitra").data.decode("utf-8")
    for judul in ("Bumi Manusia", "Rumah Kaca"):
        assert judul in html
    assert "Laskar Pelangi" not in html


@pytest.mark.parametrize(
    "url",
    [
        "/seri",
        "/seri?id=TidakAda",
        "/seri?id=AndreaHirata",
        "/seri?id=Edensor%20}%20DROP",
        "/seri/inferensi?id=Penerbit",
        "/pendahulu?id=RinaWowor",
        "/karya-penulis",
        "/karya-penulis?id=LaskarPelangi",
        "/terbitan?id=AndreaHirata",
    ],
)
def test_input_tidak_valid_dialihkan_ke_beranda(client, url):
    r = client.get(url)
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/")
