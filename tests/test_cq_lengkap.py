"""Tes kueri pertanyaan kompetensi CQ5-CQ10 dan dokumentasi CQ (pemilik: Aldias)."""
from pathlib import Path

import pytest

from core import helpers, sparql

ROOT = Path(__file__).resolve().parent.parent
U = helpers.uri


def test_cq5_statistik_penerbit_count_sum_group_by():
    """CQ5 menghitung judul dan total eksemplar per penerbit (8 penerbit, 24 judul)."""
    cmp = sparql.bandingkan("cq/cq05_statistik_penerbit", kolom="penerbit")
    assert cmp["dengan"].kolom == ["penerbit", "jumlahJudul", "totalEksemplar"]
    assert len(cmp["tanpa"]) == len(cmp["dengan"]) == 8
    ringkas = {helpers.local_name(b["penerbit"]): (int(b["jumlahJudul"]), int(b["totalEksemplar"]))
               for b in cmp["dengan"].baris}
    assert ringkas["GramediaPustakaUtama"] == (9, 25)
    assert ringkas["BentangPustaka"] == (4, 15)
    assert sum(j for j, _ in ringkas.values()) == 24
    assert helpers.local_name(cmp["dengan"].baris[0]["penerbit"]) == "GramediaPustakaUtama"


def test_cq6_cari_buku_filter_tahun_dan_halaman():
    hasil = sparql.jalankan("cq/cq06_cari_buku", inferensi=True, minTahun=2010, maksHalaman=450)
    assert hasil.kolom == ["buku", "tahun", "halaman"]
    assert len(hasil) == 7
    for b in hasil.baris:
        assert int(b["tahun"]) >= 2010
        assert int(b["halaman"]) <= 450


def test_cq6_filter_opsional_tanpa_binding_mengembalikan_semua_buku():
    assert len(sparql.jalankan("cq/cq06_cari_buku", inferensi=True)) == 24
    assert len(sparql.jalankan("cq/cq06_cari_buku", inferensi=False)) == 24


@pytest.mark.parametrize(
    ("kueri", "kolom", "bindings", "contoh_inferensi", "jumlah_tanpa", "jumlah_dengan"),
    [
        ("cq/cq07_terbitan_penerbit", "buku", {"penerbit": U("GramediaPustakaUtama")}, U("Negeri5Menara"), 0, 9),
        ("cq/cq08_riwayat_pinjam_anggota", "buku", {"anggota": U("KevinLumowa")}, U("KnowledgeGraphs"), 0, 3),
        ("cq/cq09_buku_berkaitan", "terkait", {"acuan": U("SemanticWebWorkingOntologist")},
         U("SemanticWebPrimer"), 1, 2),
    ],
)
def test_cq7_cq8_cq9_berbeda_dengan_reasoning(kueri, kolom, bindings, contoh_inferensi,
                                               jumlah_tanpa, jumlah_dengan):
    """CQ7 (inverseOf), CQ8 (propertyChainAxiom), CQ9 (SymmetricProperty) bertambah setelah reasoning."""
    cmp = sparql.bandingkan(kueri, kolom=kolom, **bindings)
    assert cmp["dengan"].kolom == [kolom]
    assert len(cmp["tanpa"]) == jumlah_tanpa
    assert len(cmp["dengan"]) == jumlah_dengan
    assert contoh_inferensi in cmp["hanya_inferensi"]


def test_cq10_peminjaman_terlambat_filter_tanggal():
    cmp = sparql.bandingkan("cq/cq10_peminjaman_terlambat", kolom="peminjaman")
    kode = [helpers.local_name(v) for v in cmp["dengan"].nilai("peminjaman")]
    assert kode == ["PJ002", "PJ005", "PJ009"]
    assert len(cmp["tanpa"]) == len(cmp["dengan"])
    for b in cmp["dengan"].baris:
        assert b["kembali"].toPython() > b["batas"].toPython()


def test_semua_10_cq_dan_dokumentasi_lengkap():
    """Semua 10 file CQ ada dan docs/pertanyaan_kompetensi.md memuat CQ1-CQ10."""
    kueri_cq = [k for k in sparql.semua_kueri() if k.startswith("cq/")]
    assert len(kueri_cq) == 10

    doc = ROOT / "docs" / "pertanyaan_kompetensi.md"
    teks = doc.read_text(encoding="utf-8")
    for nomor in range(1, 11):
        assert f"## CQ{nomor}:" in teks


def test_dokumen_cq_sinkron_dengan_ontologi():
    """docs/pertanyaan_kompetensi.md harus sama dengan hasil scripts/aldias/bangkitkan_cq.py."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("bangkitkan_cq", ROOT / "scripts" / "aldias" / "bangkitkan_cq.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    assert (ROOT / "docs" / "pertanyaan_kompetensi.md").read_text(encoding="utf-8") == modul.bangun_markdown(), \
        "Dokumen CQ usang. Jalankan: python scripts/aldias/bangkitkan_cq.py"
