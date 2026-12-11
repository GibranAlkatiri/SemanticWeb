"""Tes otomatis untuk halaman perbandingan tanpa vs dengan reasoning (pemilik: Russell)."""
import pytest


def test_kartu_perbandingan_terdaftar_di_beranda(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert 'action="/perbandingan"' in html
    assert "Perbandingan tanpa vs dengan reasoning" in html


def test_perbandingan_default_menampilkan_cq1_edensor(client):
    r = client.get("/perbandingan")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Tanpa reasoning OWL 2 RL" in html
    assert "Dengan reasoning OWL 2 RL" in html
    assert "Sang Pemimpi" in html
    assert "Maryamah Karpov" in html
    assert 'class="row-inf"' in html
    assert "owl:TransitiveProperty" in html
    assert "SPARQL yang dijalankan" in html
    assert "cq/cq01_buku_satu_seri.rq" in html


@pytest.mark.parametrize(
    "cq,param,aksioma,harus_ada,file_cq",
    [
        ("cq1", "Edensor", "owl:TransitiveProperty", ["Laskar Pelangi", "Maryamah Karpov"], "cq/cq01_buku_satu_seri.rq"),
        ("cq2", "RumahKaca", "owl:TransitiveProperty", ["Bumi Manusia", "Jejak Langkah"], "cq/cq02_buku_pendahulu.rq"),
        ("cq3", "BukuFiksi", "rdfs:subClassOf", ["Laskar Pelangi", "Robohnya Surau Kami"], "cq/cq03_anggota_kelas.rq"),
        ("cq4", "AndreaHirata", "owl:inverseOf", ["Edensor", "Laskar Pelangi"], "cq/cq04_karya_penulis.rq"),
        ("cq7", "GramediaPustakaUtama", "owl:inverseOf", ["Negeri 5 Menara", "Bumi"], "cq/cq07_terbitan_penerbit.rq"),
        ("cq8", "RinaWowor", "owl:propertyChainAxiom", ["Laskar Pelangi", "Edensor"], "cq/cq08_riwayat_pinjam_anggota.rq"),
        ("cq9", "SemanticWebWorkingOntologist", "owl:SymmetricProperty", ["A Semantic Web Primer"], "cq/cq09_buku_berkaitan.rq"),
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
    assert "Andrea Hirata" in html
    assert "Laskar Pelangi" in html
    assert "owl:inverseOf" in html


def test_perbandingan_tanpa_tambahan_inferensi(client):
    r = client.get("/perbandingan?cq=cq1&param=KnowledgeGraphs")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Tidak ada tambahan" in html
    assert 'class="row-inf"' not in html
    assert "SPARQL yang dijalankan" in html


@pytest.mark.parametrize(
    "url",
    [
        "/perbandingan?cq=tidakada",
        "/perbandingan?cq=cq6&param=Edensor",
        "/perbandingan?cq=cq1&param=TidakAda",
        "/perbandingan?cq=cq1&param=AndreaHirata",
        "/perbandingan?cq=cq1&param=Edensor%20}%20DROP",
        "/perbandingan?cq=cq3&param=LaskarPelangi",
        "/perbandingan?cq=cq7&param=Edensor",
        "/perbandingan?cq=cq8&param=LaskarPelangi",
        "/perbandingan?cq=cq9&param=TidakAda",
    ],
)
def test_input_tidak_valid_menampilkan_peringatan_bukan_500(client, url):
    r = client.get(url)
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "warning-box" in html
    assert "Input tidak valid" in html
