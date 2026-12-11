"""Tes validasi SHACL dan route /validasi (pemilik: Aldias)."""
from rdflib import Graph, Literal
from rdflib.namespace import OWL, RDF, RDFS, XSD

import config
from core import graph
from routes.kualitas_shacl import jalankan_validasi


def test_shapes_file_ada_dan_validasi_ontologi_lulus():
    """Ontologi v1.1 memenuhi seluruh aturan SHACL dan graf cache tidak termodifikasi."""
    assert config.SHAPES_PATH.exists()
    jumlah_sebelum = len(graph.graf_asli())
    hasil = jalankan_validasi()
    assert hasil["conforms"] is True
    assert hasil["pelanggaran"] == []
    assert len(graph.graf_asli()) == jumlah_sebelum


def test_shacl_mendeteksi_pelanggaran_pada_graf_rusak():
    """Shape menangkap nama hilang, tanpa penulis, dua tahun terbit, halaman <= 0, dan tanggal terbalik."""
    K = graph.K
    g = Graph()
    g.add((K.Novel, RDFS.subClassOf, K.Buku))
    g.add((K.BukuRusak, RDF.type, OWL.NamedIndividual))
    g.add((K.BukuRusak, RDF.type, K.Novel))
    g.add((K.BukuRusak, K.tahunTerbit, Literal(1980, datatype=XSD.integer)))
    g.add((K.BukuRusak, K.tahunTerbit, Literal(1981, datatype=XSD.integer)))
    g.add((K.BukuRusak, K.jumlahHalaman, Literal(0, datatype=XSD.integer)))
    g.add((K.PinjamRusak, RDF.type, K.Peminjaman))
    g.add((K.PinjamRusak, K.tanggalPinjam, Literal("2026-11-10T00:00:00", datatype=XSD.dateTime)))
    g.add((K.PinjamRusak, K.batasKembali, Literal("2026-11-01T00:00:00", datatype=XSD.dateTime)))

    hasil = jalankan_validasi(data_graph=g)
    assert hasil["conforms"] is False
    path_pelanggaran = {p["path"] for p in hasil["pelanggaran"]}
    assert {"nama", "ditulisOleh", "tahunTerbit", "jumlahHalaman", "tanggalPinjam"}.issubset(path_pelanggaran)


def test_route_validasi_tampil_dan_menampilkan_shapes(client):
    r = client.get("/validasi")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "Validasi SHACL" in html
    assert "VALID (True)" in html
    assert "pustaka:BukuShape" in html
    assert "pustaka:PeminjamanShape" in html
    assert "shapes/perpustakaan_shapes.ttl" in html


def test_kartu_validasi_muncul_di_halaman_utama(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"/validasi" in r.data
