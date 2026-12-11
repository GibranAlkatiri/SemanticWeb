"""Tes otomatis untuk route riwayat anggota dan daftar peminjaman (pemilik: Gibran)."""
import pytest


def test_kartu_peminjaman_terdaftar_di_beranda(client):
    html = client.get("/").data.decode("utf-8")
    assert 'action="/riwayat-anggota"' in html
    assert 'action="/peminjaman"' in html


def test_riwayat_anggota_dari_rantai_properti(client):
    html = client.get("/riwayat-anggota?id=RinaWowor").data.decode("utf-8")
    for judul in ("Laskar Pelangi", "Sang Pemimpi", "Edensor"):
        assert judul in html
    assert "propertyChainAxiom" in html
    assert "DENGAN reasoning OWL 2 RL" in html
    assert "cq/cq08_riwayat_pinjam_anggota" in html


def test_daftar_peminjaman_dan_status(client):
    html = client.get("/peminjaman").data.decode("utf-8")
    assert "15 peminjaman" in html
    assert "Terlambat 3 hari" in html          # PJ002: batas 27 Okt, kembali 30 Okt
    assert "Terlambat 7 hari" in html          # PJ005 dan PJ009
    assert "Tepat waktu" in html
    assert "3 peminjaman terlambat" in html
    assert "cq/cq10_peminjaman_terlambat" in html
    assert "peminjaman/daftar_peminjaman" in html


def test_daftar_peminjaman_disaring_per_anggota(client):
    html = client.get("/peminjaman?anggota=KevinLumowa").data.decode("utf-8")
    assert "3 peminjaman" in html
    assert "Rina Wowor" not in html.split("CQ10")[0].split("</select>")[1]


@pytest.mark.parametrize("url", ["/riwayat-anggota", "/riwayat-anggota?id=LaskarPelangi",
                                 "/riwayat-anggota?id=x%20}%20DROP"])
def test_riwayat_input_tidak_valid_dialihkan(client, url):
    r = client.get(url)
    assert r.status_code == 302


def test_peminjaman_anggota_tidak_valid_tampil_semua(client):
    r = client.get("/peminjaman?anggota=Bumi%20}%20DROP")
    assert r.status_code == 200
    assert "15 peminjaman" in r.data.decode("utf-8")
