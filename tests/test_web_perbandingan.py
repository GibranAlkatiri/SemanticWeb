"""Tes otomatis untuk halaman perbandingan tanpa vs dengan reasoning (pemilik: Russell)."""
import pytest


def test_kartu_perbandingan_terdaftar_di_beranda(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert 'action="/perbandingan"' in html
    assert "Perbandingan tanpa vs dengan reasoning" in html


def test_perbandingan_default_menampilkan_cq1_kelapa(client):
    r = client.get("/perbandingan")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Tanpa reasoning OWL 2 RL" in html
    assert "Dengan reasoning OWL 2 RL" in html
    assert "Klappertaart" in html
    assert "Nasi jaha" in html
    assert 'class="row-inf"' in html
    assert "owl:TransitiveProperty" in html
    assert "SPARQL yang dijalankan" in html
    assert "cq/cq01_resep_per_bahan.rq" in html


@pytest.mark.parametrize(
    "cq,param,aksioma,harus_ada,file_cq",
    [
        ("cq1", "Kelapa", "owl:TransitiveProperty", ["Klappertaart", "Nasi jaha", "Ayam tuturuga"], "cq/cq01_resep_per_bahan.rq"),
        ("cq2", "NasiJaha", "owl:TransitiveProperty", ["Santan", "Kelapa"], "cq/cq02_bahan_per_resep.rq"),
        ("cq3", "BahanNabati", "rdfs:subClassOf", ["Cabai rawit", "Kelapa"], "cq/cq03_anggota_kelas.rq"),
        ("cq4", "Direbus", "owl:inverseOf", ["Tinutuan", "Brenebon"], "cq/cq04_resep_per_teknik.rq"),
        ("cq7", "KotaManado", "owl:inverseOf", ["Tinutuan", "Nasi goreng roa"], "cq/cq07_kuliner_per_daerah.rq"),
        ("cq8", "SambalRoa", "owl:SymmetricProperty", ["Tinutuan", "Pisang goroho goreng"], "cq/cq08_pasangan_sajian.rq"),
    ],
)
def test_semua_cq_perbandingan_menunjukkan_inferensi(client, cq, param, aksioma, harus_ada, file_cq):
    r = client.get(f"/perbandingan?cq={cq}&param={param}")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert aksioma in html
    assert 'class="row-inf"' in html
    assert "hasil inferensi" in html
    assert "SPARQL yang dijalankan" in html
    assert file_cq in html
    for teks in harus_ada:
        assert teks in html


def test_perbandingan_tanpa_param_memakai_default_cq(client):
    r = client.get("/perbandingan?cq=cq4")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Direbus" in html
    assert "Tinutuan" in html
    assert "owl:inverseOf" in html


def test_perbandingan_tanpa_tambahan_inferensi(client):
    r = client.get("/perbandingan?cq=cq1&param=Kangkung")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Tidak ada tambahan" in html
    assert 'class="row-inf"' not in html
    assert "SPARQL yang dijalankan" in html


@pytest.mark.parametrize(
    "url",
    [
        "/perbandingan?cq=tidakada",
        "/perbandingan?cq=cq6&param=Kelapa",
        "/perbandingan?cq=cq1&param=TidakAda",
        "/perbandingan?cq=cq1&param=Direbus",
        "/perbandingan?cq=cq1&param=Kelapa%20}%20DROP",
        "/perbandingan?cq=cq3&param=Tinutuan",
        "/perbandingan?cq=cq7&param=Kelapa",
        "/perbandingan?cq=cq8&param=TidakAda",
    ],
)
def test_input_tidak_valid_menampilkan_peringatan_bukan_500(client, url):
    r = client.get(url)
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "warning-box" in html
    assert "Input tidak valid" in html
