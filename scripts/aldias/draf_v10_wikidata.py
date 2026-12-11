"""Rekonstruksi draf ontologi v1.0 dan pemeriksaan kualitasnya (pemilik: Aldias).

Pada draf v1.0, tahun terbit, penerbit, dan jumlah halaman buku diisi apa adanya dari Wikidata
(P577, P123, P1104; diambil 11 Des 2026). Skrip ini membangun ulang draf tersebut dari model v1.1,
lalu menjalankan semua kueri di queries/kualitas/ pada graf tanpa dan dengan reasoning.
Hasilnya didokumentasikan di docs/kualitas/README.md.

    python scripts/aldias/draf_v10_wikidata.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import owlrl
from rdflib import Literal
from rdflib.namespace import XSD, OWL, RDF
from ontologi.bangun import bangun
from core.graph import K
from core import sparql, helpers

# Nilai mentah Wikidata (P577 tahun, P123 penerbit, P1104 halaman); [] = tidak ada di Wikidata
MENTAH = {
    "LaskarPelangi": ([2005], ["BentangPustaka"], []),
    "SangPemimpi": ([2006], [], []),
    "Edensor": ([2007], ["PTSPublications"], []),
    "MaryamahKarpov": ([2008], ["BentangPustaka"], []),
    "BumiManusia": ([1980], ["HastaMitra", "LenteraDipantara"], [535]),
    "AnakSemuaBangsa": ([1980, 1981], ["PenguinBooks"], []),
    "JejakLangkah": ([1985], ["HastaMitra"], []),
    "RumahKaca": ([1988], [], []),
    "Negeri5Menara": ([2009], [], []),
    "Ranah3Warna": ([2011], [], []),
    "Rantau1Muara": ([2013], [], []),
    "AyatAyatCinta": ([2004], [], []),
    "RobohnyaSurauKami": ([1955], ["GramediaPustakaUtama"], []),
    "ArtificialIntelligenceAModernApproach": ([1995], ["PrenticeHall"], []),
    "IntroductionToAlgorithms": ([2009, 1990], [], []),
    "SemanticWebPrimer": ([], [], []),
    "SemanticWebWorkingOntologist": ([2011], ["MorganKaufmann"], [384]),
    "KnowledgeGraphs": ([2020], ["SpringerNatureSwitzerland"], []),
}
PENERBIT_BARU = {"PTSPublications": "PTS Publications & Distributors", "LenteraDipantara": "Lentera Dipantara",
                 "PenguinBooks": "Penguin Books", "PrenticeHall": "Prentice Hall",
                 "SpringerNatureSwitzerland": "Springer Nature Switzerland AG"}
g = bangun()
for pid, nama in PENERBIT_BARU.items():
    g.add((K[pid], RDF.type, OWL.NamedIndividual))
    g.add((K[pid], RDF.type, K.Penerbit))
    g.add((K[pid], K.nama, Literal(nama, datatype=XSD.string)))
for bid, (tahun, penerbit, halaman) in MENTAH.items():
    s = K[bid]
    for p in (K.tahunTerbit, K.diterbitkanOleh, K.jumlahHalaman):
        g.remove((s, p, None))
    for t in tahun:
        g.add((s, K.tahunTerbit, Literal(t, datatype=XSD.integer)))
    for p in penerbit:
        g.add((s, K.diterbitkanOleh, K[p]))
    for h in halaman:
        g.add((s, K.jumlahHalaman, Literal(h, datatype=XSD.integer)))
gi = g.__class__()
for triple in g:
    gi.add(triple)
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(gi)
print(f"Draf v1.0: {len(g)} triple eksplisit")
for nama in sparql.semua_kueri():
    if not nama.startswith("kualitas/"):
        continue
    k = sparql.muat(nama)
    for label, graf in (("tanpa", g), ("dengan", gi)):
        res = list(graf.query(k.prepared))
        isi = [", ".join(helpers.local_name(v) if str(v).startswith("http") else str(v) for v in r) for r in res]
        print(f"{nama} [{label}] {len(res)}: {isi}")
