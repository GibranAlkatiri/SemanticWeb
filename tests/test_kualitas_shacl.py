"""Tes validasi SHACL dan route /validasi (pemilik: Aldias)."""
from rdflib import Graph, Literal
from rdflib.namespace import OWL, RDF, RDFS, XSD

import config
from core import graph
from routes.kualitas_shacl import jalankan_validasi


def test_shapes_file_ada_dan_validasi_ontologi_lulus():
    """Ontologi v1.0 memenuhi seluruh aturan SHACL dan graf cache tidak termodifikasi."""
    assert config.SHAPES_PATH.exists()
    jumlah_sebelum = len(graph.graf_asli())
    hasil = jalankan_validasi()
    assert hasil["conforms"] is True
    assert hasil["pelanggaran"] == []
    assert len(graph.graf_asli()) == jumlah_sebelum


def test_shacl_mendeteksi_pelanggaran_pada_graf_rusak():
    """Shape benar-benar menangkap pelanggaran (nama hilang, pedas > 5, harga <= 0, tanpa bahan)."""
    K = graph.K
    g = Graph()
    g.add((K.MakananUtama, RDFS.subClassOf, K.Resep))
    g.add((K.ResepRusak, RDF.type, OWL.NamedIndividual))
    g.add((K.ResepRusak, RDF.type, K.MakananUtama))
    g.add((K.ResepRusak, K.tingkatPedas, Literal(9, datatype=XSD.integer)))
    g.add((K.ResepRusak, K.hargaPerkiraan, Literal(0, datatype=XSD.integer)))

    hasil = jalankan_validasi(data_graph=g)
    assert hasil["conforms"] is False
    path_pelanggaran = {p["path"] for p in hasil["pelanggaran"]}
    assert {"nama", "mengandung", "tingkatPedas", "hargaPerkiraan"}.issubset(path_pelanggaran)


def test_route_validasi_tampil_dan_menampilkan_shapes(client):
    r = client.get("/validasi")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Validasi SHACL" in html
    assert "VALID (True)" in html
    assert "kuliner:ResepShape" in html
    assert "shapes/kuliner_shapes.ttl" in html


def test_kartu_validasi_muncul_di_halaman_utama(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"/validasi" in r.data
