"""Bangkitkan data/kuliner_manado.owl (RDF/XML) dari ontologi/model.py.

Pemakaian (dari folder akar repo):
    python ontologi/bangun.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rdflib import Graph, Literal, Namespace, URIRef  # noqa: E402
from rdflib.namespace import OWL, RDF, RDFS, XSD  # noqa: E402

import config  # noqa: E402
from ontologi import model as m  # noqa: E402

K = Namespace(config.NAMESPACE)
ONTO_IRI = URIRef(config.NAMESPACE.rstrip("#/"))


def kelas_iri(nama):
    return OWL.Thing if nama == "Thing" else K[nama]


def bangun() -> Graph:
    g = Graph()
    g.bind(config.PREFIX, K)
    g.bind("owl", OWL)

    g.add((ONTO_IRI, RDF.type, OWL.Ontology))
    g.add((ONTO_IRI, RDFS.label, Literal("Ontologi Kuliner Manado", lang="id")))
    g.add((ONTO_IRI, RDFS.comment, Literal(
        "Ontologi resep, bahan, teknik masak, dan daerah asal kuliner khas Manado. "
        "Proyek UAS Semantic Web Kelompok 2, Teknik Informatika UNSRAT 2026.", lang="id")))
    g.add((ONTO_IRI, OWL.versionInfo, Literal("1.0")))

    for nama, induk, label, komentar in m.KELAS:
        g.add((K[nama], RDF.type, OWL.Class))
        g.add((K[nama], RDFS.label, Literal(label, lang="id")))
        g.add((K[nama], RDFS.comment, Literal(komentar, lang="id")))
        if induk:
            g.add((K[nama], RDFS.subClassOf, K[induk]))

    for nama, dom, rng, karakter, invers, label, komentar in m.OBJECT_PROPS:
        p = K[nama]
        g.add((p, RDF.type, OWL.ObjectProperty))
        for k in karakter:
            g.add((p, RDF.type, OWL[f"{k}Property"]))
        g.add((p, RDFS.domain, kelas_iri(dom)))
        g.add((p, RDFS.range, kelas_iri(rng)))
        g.add((p, RDFS.label, Literal(label, lang="id")))
        g.add((p, RDFS.comment, Literal(komentar, lang="id")))
        if invers:
            g.add((p, OWL.inverseOf, K[invers]))

    for nama, dom, rng, label, komentar in m.DATA_PROPS:
        p = K[nama]
        g.add((p, RDF.type, OWL.DatatypeProperty))
        g.add((p, RDFS.domain, kelas_iri(dom)))
        g.add((p, RDFS.range, XSD[rng]))
        g.add((p, RDFS.label, Literal(label, lang="id")))
        g.add((p, RDFS.comment, Literal(komentar, lang="id")))

    def individu(iid, kelas, nama):
        s = K[iid]
        g.add((s, RDF.type, OWL.NamedIndividual))
        g.add((s, RDF.type, K[kelas]))
        g.add((s, K.nama, Literal(nama, datatype=XSD.string)))
        return s

    for iid, kelas, nama in m.DAERAH:
        individu(iid, kelas, nama)
    for iid, nama in m.TEKNIK:
        individu(iid, "TeknikMasak", nama)
    for iid, kelas, nama, isi in m.BAHAN:
        s = individu(iid, kelas, nama)
        for b in isi:
            g.add((s, K.mengandung, K[b]))
    for (iid, kelas, nama, desk, waktu, pedas, harga, isi, teknik, daerah) in m.RESEP:
        s = individu(iid, kelas, nama)
        g.add((s, K.deskripsi, Literal(desk, datatype=XSD.string)))
        g.add((s, K.waktuMasakMenit, Literal(waktu, datatype=XSD.integer)))
        g.add((s, K.tingkatPedas, Literal(pedas, datatype=XSD.integer)))
        g.add((s, K.hargaPerkiraan, Literal(harga, datatype=XSD.integer)))
        for b in isi:
            g.add((s, K.mengandung, K[b]))
        g.add((s, K.dimasakDengan, K[teknik]))
        g.add((s, K.berasalDari, K[daerah]))

    for a, b in m.COCOK_DISAJIKAN:
        g.add((K[a], K.cocokDisajikanDengan, K[b]))
    for a, b in m.DAPAT_DIGANTI:
        g.add((K[a], K.dapatDigantiDengan, K[b]))
    individu_ada = set(g.subjects(RDF.type, OWL.NamedIndividual))
    for iid, uri in m.SEE_ALSO.items():
        if K[iid] not in individu_ada:
            raise ValueError(f"SEE_ALSO merujuk individu yang tidak ada: {iid}")
        g.add((K[iid], RDFS.seeAlso, URIRef(uri)))

    _periksa_referensi(g)
    return g


def _periksa_referensi(g: Graph):
    """Gagal cepat jika ada individu/kelas yang dirujuk tapi tidak didefinisikan."""
    terdefinisi = set(g.subjects(RDF.type, OWL.NamedIndividual))
    for s, p, o in g:
        if str(p).startswith(config.NAMESPACE) and isinstance(o, URIRef) \
                and str(o).startswith(config.NAMESPACE) and o not in terdefinisi:
            raise ValueError(f"{s} {p} merujuk {o} yang belum didefinisikan")


if __name__ == "__main__":
    graf = bangun()
    config.ONTOLOGY_PATH.parent.mkdir(exist_ok=True)
    graf.serialize(config.ONTOLOGY_PATH, format="pretty-xml")
    print(f"Tersimpan {config.ONTOLOGY_PATH} ({len(graf)} triple)")
