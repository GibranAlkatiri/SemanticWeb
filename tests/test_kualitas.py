"""Tes kueri pemeriksaan kualitas data dan route /kualitas (pemilik: Aldias)."""
import pytest

from core import graph, helpers, sparql

KUERI_KUALITAS = [
    ("kualitas/kualitas_01_tanpa_nama", ["individu"]),
    ("kualitas/kualitas_02_buku_tidak_lengkap", ["buku"]),
    ("kualitas/kualitas_03_nilai_ganda", ["buku", "jumlahTahun", "jumlahPenerbit"]),
    ("kualitas/kualitas_04_penulis_tanpa_karya", ["penulis"]),
    ("kualitas/kualitas_05_buku_tanpa_penulis", ["buku"]),
    ("kualitas/kualitas_06_tanggal_tidak_konsisten", ["peminjaman", "pinjam"]),
]


@pytest.mark.parametrize(("kueri", "kolom_diharapkan"), KUERI_KUALITAS)
def test_kueri_kualitas_valid_dan_kolom_sesuai(kueri, kolom_diharapkan):
    hasil = sparql.jalankan(kueri, inferensi=True)
    assert hasil.kolom == kolom_diharapkan
    assert all(helpers.adalah_domain(v) for v in hasil.nilai(kolom_diharapkan[0]))


@pytest.mark.parametrize(("kueri", "_kolom"), KUERI_KUALITAS)
def test_ontologi_v11_bersih(kueri, _kolom):
    """Setelah perbaikan v1.1, keenam pemeriksaan pada graf inferensi tidak menemukan masalah."""
    assert len(sparql.jalankan(kueri, inferensi=True)) == 0


def test_q4_wajib_graf_inferensi():
    """Tanpa reasoning, properti invers menulis belum ada: semua 21 penulis tampak tanpa karya."""
    tanpa = sparql.jalankan("kualitas/kualitas_04_penulis_tanpa_karya", inferensi=False)
    assert len(tanpa) == 21
    g = graph.graf_inferensi()
    for penulis in tanpa.nilai("penulis"):
        assert (penulis, graph.K.menulis, None) in g


def test_route_kualitas_tampil_dan_memuat_semua_kueri(client):
    r = client.get("/kualitas")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Pemeriksaan Kualitas Data" in html
    for nama, _ in KUERI_KUALITAS:
        assert nama.split("/")[1] + ".rq" in html


def test_kartu_kualitas_muncul_di_halaman_utama(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"/kualitas" in r.data
