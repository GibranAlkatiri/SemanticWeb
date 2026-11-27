"""Fungsi bantu umum untuk route dan template (pemilik: Gibran)."""
import re

from rdflib import Literal, URIRef
from rdflib.namespace import RDF

import config
from core.graph import K, get_graph

_ID_AMAN = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,80}$")


def local_name(term) -> str:
    t = str(term)
    if "#" in t:
        return t.rsplit("#", 1)[-1]
    return t.rstrip("/").rsplit("/", 1)[-1]


def uri(local: str) -> URIRef:
    return K[local]


def adalah_domain(term) -> bool:
    return isinstance(term, URIRef) and str(term).startswith(config.NAMESPACE)


def label(term) -> str:
    """Nama tampilan: nilai kuliner:nama, jika tidak ada pakai rdfs:label, lalu nama lokal."""
    if isinstance(term, Literal):
        return str(term)
    if term is None:
        return ""
    g = get_graph(True)
    nama = g.value(term, K.nama)
    if nama is None:
        from rdflib.namespace import RDFS
        nama = g.value(term, RDFS.label)
    return str(nama) if nama is not None else local_name(term)


def entitas_dari_input(teks, kelas: str | None = None):
    """Ubah input URL (mis. ?id=CabaiRawit) menjadi URIRef yang PASTI ada di ontologi.

    Mengembalikan None bila kosong, tidak valid, tidak ada di graf, atau bukan
    anggota `kelas` (diperiksa pada graf inferensi, jadi subkelas ikut dihitung).
    """
    if not teks:
        return None
    teks = str(teks).strip()
    if not _ID_AMAN.match(teks):
        return None
    s = K[teks]
    g = get_graph(True)
    if kelas is None:
        return s if (s, None, None) in g else None
    return s if (s, RDF.type, K[kelas]) in g else None


def daftar_individu(kelas: str, inferensi: bool = True) -> list[tuple[str, str]]:
    """[(id, label)] semua individu bertipe `kelas`, urut label. Untuk dropdown."""
    g = get_graph(inferensi)
    hasil = {(local_name(s), label(s)) for s in g.subjects(RDF.type, K[kelas])
             if adalah_domain(s)}
    return sorted(hasil, key=lambda x: x[1].lower())


def daftar_kelas() -> list[tuple[str, str]]:
    """[(id, label)] semua kelas domain (owl:Class di namespace kuliner)."""
    from rdflib.namespace import OWL
    g = get_graph(False)
    return sorted(((local_name(c), label(c)) for c in g.subjects(RDF.type, OWL.Class)
                   if adalah_domain(c)), key=lambda x: x[1].lower())
