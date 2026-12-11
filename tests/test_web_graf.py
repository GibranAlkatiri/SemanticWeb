"""Tes otomatis untuk route visualisasi graf pengetahuan /graf (pemilik: Russell)."""
import json
import re

import pytest

from core import graph, sparql


def _ekstrak_graf_json(html: str) -> dict:
    m = re.search(
        r'<script id="graf-data" type="application/json">(.*?)</script>',
        html,
        flags=re.DOTALL,
    )
    assert m is not None, "Payload JSON #graf-data tidak ditemukan di halaman /graf"
    return json.loads(m.group(1))


def test_kartu_graf_dan_semua_route_russell_terdaftar_di_beranda(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    for path in (
        "/seri",
        "/seri/inferensi",
        "/pendahulu",
        "/karya-penulis",
        "/terbitan",
        "/perbandingan",
        "/cari",
        "/graf",
    ):
        assert f'action="{path}"' in html


def test_graf_seluruh_ontologi_membedakan_eksplisit_dan_inferensi(client):
    r = client.get("/graf")
    assert r.status_code == 200
    html = r.data.decode("utf-8")

    assert "vis-network" in html
    assert "Sembunyikan inferensi" in html
    assert "Eksplisit (.owl)" in html
    assert "Inferensi (OWL 2 RL)" in html
    assert "SPARQL yang dijalankan" in html
    assert "web/graf_relasi.rq" in html

    data = _ekstrak_graf_json(html)
    assert data["fokus_id"] is None
    assert data["ringkasan"]["simpul"] == 76
    assert data["ringkasan"]["tepi_eksplisit"] == 105
    assert data["ringkasan"]["tepi_inferensi"] == 136
    assert data["ringkasan"]["tepi_total"] == 241

    tepi_map = {(e["from"], e["predikat"], e["to"]): e["inferensi"] for e in data["edges"]}
    assert tepi_map[("Edensor", "lanjutanDari", "SangPemimpi")] is False
    assert tepi_map[("Edensor", "lanjutanDari", "LaskarPelangi")] is True
    assert tepi_map[("AndreaHirata", "menulis", "Edensor")] is True
    assert tepi_map[("RinaWowor", "pernahMeminjam", "Edensor")] is True
    assert tepi_map[("SemanticWebWorkingOntologist", "berkaitanDengan", "SemanticWebPrimer")] is True


def test_graf_fokus_entitas_menampilkan_tepi_eksplisit_dan_inferensi(client):
    r = client.get("/graf?fokus=Edensor")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "SPARQL yang dijalankan" in html

    data = _ekstrak_graf_json(html)
    assert data["fokus_id"] == "Edensor"
    assert data["ringkasan"]["tepi_eksplisit"] > 0
    assert data["ringkasan"]["tepi_inferensi"] > 0

    tepi_map = {(e["from"], e["predikat"], e["to"]): e["inferensi"] for e in data["edges"]}
    assert tepi_map[("Edensor", "lanjutanDari", "SangPemimpi")] is False
    assert tepi_map[("Edensor", "dilanjutkanOleh", "MaryamahKarpov")] is True


def test_graf_fokus_simetris_dan_invers(client):
    r_sym = client.get("/graf?fokus=SemanticWebWorkingOntologist")
    assert r_sym.status_code == 200
    data_sym = _ekstrak_graf_json(r_sym.data.decode("utf-8"))
    tepi_sym = {(e["from"], e["predikat"], e["to"]): e["inferensi"] for e in data_sym["edges"]}
    assert tepi_sym[("SemanticWebPrimer", "berkaitanDengan", "SemanticWebWorkingOntologist")] is False
    assert tepi_sym[("SemanticWebWorkingOntologist", "berkaitanDengan", "SemanticWebPrimer")] is True

    r_inv = client.get("/graf?fokus=RinaWowor")
    assert r_inv.status_code == 200
    data_inv = _ekstrak_graf_json(r_inv.data.decode("utf-8"))
    tepi_inv = {(e["from"], e["predikat"], e["to"]): e["inferensi"] for e in data_inv["edges"]}
    assert tepi_inv[("PJ001", "peminjam", "RinaWowor")] is False
    assert tepi_inv[("RinaWowor", "melakukanPeminjaman", "PJ001")] is True
    assert tepi_inv[("RinaWowor", "pernahMeminjam", "LaskarPelangi")] is True


def test_kueri_graf_relasi_dan_graf_cache_tidak_termodifikasi():
    jumlah_awal_asli = len(graph.graf_asli())
    jumlah_awal_inf = len(graph.graf_inferensi())

    tanpa = sparql.jalankan("web/graf_relasi", inferensi=False)
    dengan = sparql.jalankan("web/graf_relasi", inferensi=True)
    assert len(dengan) > len(tanpa)

    assert len(graph.graf_asli()) == jumlah_awal_asli
    assert len(graph.graf_inferensi()) == jumlah_awal_inf


@pytest.mark.parametrize(
    "url",
    [
        "/graf?fokus=TidakAda",
        "/graf?fokus=Buku",
        "/graf?fokus=BukuFiksi",
        "/graf?fokus=Edensor%20}%20DROP",
    ],
)
def test_graf_fokus_tidak_valid_menampilkan_peringatan_bukan_500(client, url):
    r = client.get(url)
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "warning-box" in html
    assert "Input tidak valid" in html
