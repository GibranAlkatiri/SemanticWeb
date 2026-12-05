"""Tes kueri pemeriksaan kualitas data dan route /kualitas (pemilik: Aldias)."""
import pytest

from core import graph, helpers, sparql


@pytest.mark.parametrize(
    ("kueri", "kolom_diharapkan"),
    [
        ("kualitas/kualitas_01_tanpa_nama", ["individu"]),
        ("kualitas/kualitas_02_resep_tidak_lengkap", ["resep"]),
        ("kualitas/kualitas_03_pedas_di_luar_skala", ["resep", "pedas"]),
        ("kualitas/kualitas_04_bahan_tidak_dipakai", ["bahan"]),
        ("kualitas/kualitas_05_resep_tanpa_bahan", ["resep"]),
    ],
)
def test_kueri_kualitas_valid_dan_kolom_sesuai(kueri, kolom_diharapkan):
    hasil = sparql.jalankan(kueri, inferensi=True)
    assert hasil.kolom == kolom_diharapkan
    kolom_entitas = kolom_diharapkan[0]
    assert all(helpers.adalah_domain(v) for v in hasil.nilai(kolom_entitas))


def test_kualitas_dasar_ontologi_bersih():
    """Aturan kelengkapan & rentang nilai wajib tidak boleh dilanggar pada ontologi v1.0."""
    for nama in (
        "kualitas/kualitas_01_tanpa_nama",
        "kualitas/kualitas_02_resep_tidak_lengkap",
        "kualitas/kualitas_03_pedas_di_luar_skala",
        "kualitas/kualitas_05_resep_tanpa_bahan",
    ):
        assert len(sparql.jalankan(nama, inferensi=False)) == 0


def test_kualitas_04_bahan_tidak_dipakai_konsisten_dengan_graf():
    """Setiap bahan yang dilaporkan Q4 memang tidak memiliki relasi mengandung masuk."""
    hasil = sparql.jalankan("kualitas/kualitas_04_bahan_tidak_dipakai", inferensi=True)
    g = graph.graf_inferensi()
    for bahan in hasil.nilai("bahan"):
        assert (None, graph.K.mengandung, bahan) not in g


def test_route_kualitas_tampil_dan_memuat_semua_kueri(client):
    r = client.get("/kualitas")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Pemeriksaan Kualitas Data" in html
    for nama in (
        "kualitas_01_tanpa_nama.rq",
        "kualitas_02_resep_tidak_lengkap.rq",
        "kualitas_03_pedas_di_luar_skala.rq",
        "kualitas_04_bahan_tidak_dipakai.rq",
        "kualitas_05_resep_tanpa_bahan.rq",
    ):
        assert nama in html


def test_kartu_kualitas_muncul_di_halaman_utama(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"/kualitas" in r.data
