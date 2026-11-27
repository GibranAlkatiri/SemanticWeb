"""Pemuatan graf dan reasoning OWL 2 RL, di-cache (pemilik: Gibran).

Dua graf tersedia:
- graf_asli()      : isi file .owl apa adanya (fakta eksplisit)
- graf_inferensi() : graf asli + hasil owlrl.DeductiveClosure(OWLRL_Semantics)

Keduanya dihitung SEKALI lalu disimpan (lru_cache), tidak dihitung ulang per request.
PERINGATAN: graf yang dikembalikan dipakai bersama; JANGAN di-.add()/.remove().
"""
from functools import lru_cache

import owlrl
from rdflib import Graph, Namespace

import config

K = Namespace(config.NAMESPACE)


def _parse() -> Graph:
    g = Graph()
    g.parse(config.ONTOLOGY_PATH, format="xml")
    g.bind(config.PREFIX, K)
    return g


@lru_cache(maxsize=1)
def graf_asli() -> Graph:
    return _parse()


@lru_cache(maxsize=1)
def graf_inferensi() -> Graph:
    g = _parse()
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    return g


def get_graph(inferensi: bool = True) -> Graph:
    return graf_inferensi() if inferensi else graf_asli()


@lru_cache(maxsize=1)
def triple_inferensi() -> frozenset:
    """Triple yang HANYA ada setelah reasoning dan menyangkut namespace domain.

    Triple aksiomatik bawaan owlrl (mis. owl:Thing, rdfs:Resource) disaring supaya
    yang tersisa hanya inferensi yang bermakna bagi domain.
    """
    asli = graf_asli()
    ns = config.NAMESPACE
    return frozenset(
        t for t in graf_inferensi()
        if t not in asli and t[0] != t[2] and str(t[0]).startswith(ns)
        and (str(t[1]).startswith(ns) or str(t[2]).startswith(ns))
    )


def adalah_inferensi(s, p, o) -> bool:
    return (s, p, o) in triple_inferensi()


def muat_ulang():
    """Kosongkan cache (dipakai tes atau setelah file .owl diganti)."""
    for f in (graf_asli, graf_inferensi, triple_inferensi):
        f.cache_clear()
