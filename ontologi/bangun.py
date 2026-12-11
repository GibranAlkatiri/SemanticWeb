"""Bangkitkan data/perpustakaan.owl (RDF/XML) dari ontologi/model.py.

Pemakaian (dari folder akar repo):
    python ontologi/bangun.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rdflib import BNode, Graph, Literal, Namespace, URIRef  # noqa: E402
from rdflib.collection import Collection  # noqa: E402
from rdflib.namespace import OWL, RDF, RDFS, XSD  # noqa: E402

import config  # noqa: E402
from ontologi import model as m  # noqa: E402

K = Namespace(config.NAMESPACE)
ONTO_IRI = URIRef(config.NAMESPACE.rstrip("#/"))


def kelas_iri(nama):
    return OWL.Thing if nama == "Thing" else K[nama]


def _tanggal(teks: str) -> Literal:
    """'2026-11-02' -> xsd:dateTime 2026-11-02T00:00:00 (xsd:date tidak ada di OWL 2)."""
    return Literal(f"{teks}T00:00:00", datatype=XSD.dateTime)


def bangun() -> Graph:
    g = Graph()
    g.bind(config.PREFIX, K)
    g.bind("owl", OWL)

    g.add((ONTO_IRI, RDF.type, OWL.Ontology))
    g.add((ONTO_IRI, RDFS.label, Literal("Ontologi Perpustakaan", lang="id")))
    g.add((ONTO_IRI, RDFS.comment, Literal(
        "Ontologi koleksi buku, penulis, penerbit, seri buku, anggota, dan peminjaman "
        "perpustakaan. Proyek UAS Semantic Web Kelompok 3, Teknik Informatika UNSRAT 2026.",
        lang="id")))
    g.add((ONTO_IRI, OWL.versionInfo, Literal(m.VERSI)))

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

    for nama, rantai in m.RANTAI_PROPERTI.items():
        daftar = BNode()
        Collection(g, daftar, [K[p] for p in rantai])
        g.add((K[nama], OWL.propertyChainAxiom, daftar))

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

    for iid, nama in m.PENERBIT:
        individu(iid, "Penerbit", nama)
    for iid, nama in m.PENULIS:
        individu(iid, "Penulis", nama)
    for (iid, kelas, nama, desk, tahun, halaman, eksemplar,
         penulis, penerbit, lanjutan) in m.BUKU:
        s = individu(iid, kelas, nama)
        g.add((s, K.deskripsi, Literal(desk, datatype=XSD.string)))
        g.add((s, K.tahunTerbit, Literal(tahun, datatype=XSD.integer)))
        g.add((s, K.jumlahHalaman, Literal(halaman, datatype=XSD.integer)))
        g.add((s, K.jumlahEksemplar, Literal(eksemplar, datatype=XSD.integer)))
        for p in penulis:
            g.add((s, K.ditulisOleh, K[p]))
        g.add((s, K.diterbitkanOleh, K[penerbit]))
        if lanjutan:
            g.add((s, K.lanjutanDari, K[lanjutan]))
    for iid, kelas, nama, nomor in m.ANGGOTA:
        s = individu(iid, kelas, nama)
        g.add((s, K.nomorAnggota, Literal(nomor, datatype=XSD.string)))

    nama_buku = {b[0]: b[2] for b in m.BUKU}
    nama_anggota = {a[0]: a[2] for a in m.ANGGOTA}
    for iid, anggota, buku, pinjam, batas, kembali in m.PEMINJAMAN:
        s = individu(iid, "Peminjaman",
                     f"{iid}: {nama_buku[buku]} oleh {nama_anggota[anggota]}")
        g.add((s, K.peminjam, K[anggota]))
        g.add((s, K.bukuDipinjam, K[buku]))
        g.add((s, K.tanggalPinjam, _tanggal(pinjam)))
        g.add((s, K.batasKembali, _tanggal(batas)))
        if kembali:
            g.add((s, K.tanggalKembali, _tanggal(kembali)))

    for a, b in m.BERKAITAN:
        g.add((K[a], K.berkaitanDengan, K[b]))
    individu_ada = set(g.subjects(RDF.type, OWL.NamedIndividual))
    for iid, uri in m.SEE_ALSO.items():
        if K[iid] not in individu_ada:
            raise ValueError(f"SEE_ALSO merujuk individu yang tidak ada: {iid}")
        g.add((K[iid], RDFS.seeAlso, URIRef(uri)))

    _periksa_referensi(g)
    return g


def _periksa_referensi(g: Graph):
    """Gagal cepat jika ada individu yang dirujuk tapi tidak didefinisikan."""
    terdefinisi = set(g.subjects(RDF.type, OWL.NamedIndividual))
    for s, p, o in g:
        if p in (RDF.type, RDFS.subClassOf, RDFS.domain, RDFS.range, OWL.inverseOf):
            continue
        if str(p).startswith(config.NAMESPACE) and isinstance(o, URIRef) \
                and str(o).startswith(config.NAMESPACE) and o not in terdefinisi:
            raise ValueError(f"{s} {p} merujuk {o} yang belum didefinisikan")


if __name__ == "__main__":
    graf = bangun()
    config.ONTOLOGY_PATH.parent.mkdir(exist_ok=True)
    graf.serialize(config.ONTOLOGY_PATH, format="pretty-xml")
    print(f"Tersimpan {config.ONTOLOGY_PATH} ({len(graf)} triple)")
