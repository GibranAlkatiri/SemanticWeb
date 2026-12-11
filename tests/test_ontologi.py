"""Spesifikasi wajib A (ontologi) diperiksa otomatis (pemilik: Gibran)."""
from rdflib.namespace import OWL, RDF, RDFS

import config
from core.graph import graf_asli, graf_inferensi

NS = config.NAMESPACE


def _domain(xs):
    return {x for x in xs if str(x).startswith(NS)}


def test_namespace_milik_kelompok():
    assert NS.startswith("http") and NS.endswith(("#", "/"))
    assert "akademik" not in NS


def test_minimal_8_kelas_dan_hierarki_2_tingkat():
    g = graf_asli()
    kelas = _domain(g.subjects(RDF.type, OWL.Class))
    assert len(kelas) >= 8
    induk = {c: g.value(c, RDFS.subClassOf) for c in kelas}

    def kedalaman(c):
        d = 0
        while induk.get(c) is not None and d < 20:
            c, d = induk[c], d + 1
        return d
    assert max(kedalaman(c) for c in kelas) >= 2


def test_properti_minimal_dan_punya_domain_range():
    g = graf_asli()
    obj = _domain(g.subjects(RDF.type, OWL.ObjectProperty))
    dat = _domain(g.subjects(RDF.type, OWL.DatatypeProperty))
    assert len(obj) >= 6, "minimal 6 object property"
    assert len(dat) >= 3, "minimal 3 datatype property"
    for p in obj | dat:
        assert g.value(p, RDFS.domain) is not None, f"{p} tanpa domain"
        assert g.value(p, RDFS.range) is not None, f"{p} tanpa range"


def test_aksioma_inferensi_ada():
    g = graf_asli()
    assert any(True for _ in g.triples((None, RDFS.subClassOf, None)))
    assert _domain(g.subjects(RDF.type, OWL.TransitiveProperty))
    assert any(True for _ in g.triples((None, OWL.inverseOf, None)))


def test_rantai_properti_menurunkan_pernah_meminjam():
    """owl:propertyChainAxiom: Anggota melakukanPeminjaman P, P bukuDipinjam B => pernahMeminjam B."""
    from core.graph import K
    g = graf_asli()
    assert (None, OWL.propertyChainAxiom, None) in g
    assert (K.RinaWowor, K.pernahMeminjam, K.Edensor) not in g
    assert (K.RinaWowor, K.pernahMeminjam, K.Edensor) in graf_inferensi()
    assert (K.Edensor, K.dipinjamOleh, K.RinaWowor) in graf_inferensi()


def test_minimal_30_individu_dengan_nama():
    g = graf_asli()
    individu = _domain(g.subjects(RDF.type, OWL.NamedIndividual))
    assert len(individu) >= 30
    nama = g.namespace_manager.expand_curie(f"{config.PREFIX}:nama")
    tanpa_nama = [i for i in individu if g.value(i, nama) is None]
    assert not tanpa_nama, f"individu tanpa nama: {tanpa_nama}"


def test_reasoning_menambah_fakta():
    assert len(graf_inferensi()) > len(graf_asli())


def test_file_owl_sinkron_dengan_model():
    """data/*.owl harus sama dengan hasil `python ontologi/bangun.py` (tidak diedit tangan)."""
    from rdflib import Graph
    from rdflib.compare import isomorphic

    from ontologi.bangun import bangun
    dari_file = Graph().parse(config.ONTOLOGY_PATH, format="xml")
    assert isomorphic(bangun(), dari_file), \
        "File .owl tidak sinkron dengan ontologi/model.py. Jalankan: python ontologi/bangun.py"


def test_linked_data_seealso_tidak_mencemari_reasoning():
    """Tautan Wikidata memakai rdfs:seeAlso; IRI Wikidata tidak boleh ikut bertipe kelas domain."""
    tautan = set(graf_asli().objects(None, RDFS.seeAlso))
    assert len(tautan) >= 10, "minimal 10 tautan Linked Data"
    assert all(str(t).startswith("http://www.wikidata.org/entity/Q") for t in tautan)
    gi = graf_inferensi()
    for t in tautan:
        bertipe = _domain(gi.objects(t, RDF.type))
        assert not bertipe, f"{t} ikut bertipe {bertipe}: jangan pakai owl:sameAs"


def test_diagram_kelas_sinkron_dengan_model():
    """docs/diagram/diagram_kelas.svg harus sama dengan hasil `python ontologi/diagram.py`."""
    from ontologi.diagram import KELUARAN, bangun_svg
    assert KELUARAN.read_text(encoding="utf-8") == bangun_svg(), \
        "Diagram kelas usang. Jalankan: python ontologi/diagram.py"
