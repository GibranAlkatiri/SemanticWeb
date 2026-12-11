"""Menjalankan kueri SPARQL dari file .rq dengan prepareQuery + initBindings (pemilik: Gibran).

ATURAN PROYEK: tidak boleh ada f-string / format string untuk menyusun SPARQL dari
input pengguna. Semua kueri disimpan sebagai file .rq di folder queries/ dan
dijalankan lewat fungsi di modul ini.

Contoh pemakaian di route:

    from core import sparql, helpers
    penulis = helpers.entitas_dari_input(request.args.get("id"), kelas="Penulis")
    hasil = sparql.jalankan("cq/cq04_karya_penulis", inferensi=True, penulis=penulis)
    # hasil.baris  -> list[dict]  (kunci = nama variabel tanpa '?')
    # hasil.tampilan -> teks kueri lengkap (PREFIX + isi + binding) untuk ditampilkan

File .rq TIDAK perlu menulis PREFIX untuk pustaka/rdf/rdfs/owl/xsd; prefix itu
disuntikkan otomatis lewat initNs (lihat PREFIXES).
"""
import re
from dataclasses import dataclass, field
from functools import lru_cache

from rdflib import Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, XSD
from rdflib.plugins.sparql import prepareQuery

import config
from core.graph import K, get_graph

PREFIXES = {config.PREFIX: K, "rdf": RDF, "rdfs": RDFS, "owl": OWL, "xsd": XSD}

_NAMA_KUERI = re.compile(r"^[a-z0-9_]+(/[a-z0-9_]+)*$")


@dataclass(frozen=True)
class Kueri:
    nama: str
    teks: str
    prepared: object

    @property
    def teks_prefix(self) -> str:
        baris = [f"PREFIX {p}: <{ns}>" for p, ns in PREFIXES.items()]
        return "\n".join(baris) + "\n\n" + self.teks.strip()


@dataclass
class Hasil:
    kueri: Kueri
    inferensi: bool
    kolom: list
    baris: list
    bindings: dict = field(default_factory=dict)

    @property
    def tampilan(self) -> str:
        """Teks yang wajib ditampilkan di halaman hasil (kueri + nilai binding)."""
        teks = self.kueri.teks_prefix
        if self.bindings:
            teks += "\n\n# initBindings (nilai parameter, bukan f-string):"
            for k, v in self.bindings.items():
                teks += f"\n#   ?{k} = {_tampil_term(v)}"
        teks += f"\n# Graf: {'DENGAN' if self.inferensi else 'TANPA'} reasoning OWL 2 RL"
        return teks

    def __len__(self):
        return len(self.baris)

    def nilai(self, kolom: str) -> list:
        """Daftar nilai satu kolom (berguna untuk perbandingan himpunan)."""
        return [b.get(kolom) for b in self.baris]


def _tampil_term(v) -> str:
    if isinstance(v, URIRef) and str(v).startswith(config.NAMESPACE):
        return f"{config.PREFIX}:{str(v)[len(config.NAMESPACE):]}"
    if isinstance(v, URIRef):
        return f"<{v}>"
    return v.n3() if hasattr(v, "n3") else repr(v)


@lru_cache(maxsize=None)
def muat(nama: str) -> Kueri:
    """Muat queries/<nama>.rq. `nama` boleh memuat subfolder, mis. 'cq/cq01_x'."""
    if not _NAMA_KUERI.match(nama):
        raise ValueError(f"Nama kueri tidak valid: {nama!r}")
    path = config.QUERY_DIR / f"{nama}.rq"
    teks = path.read_text(encoding="utf-8")
    return Kueri(nama=nama, teks=teks, prepared=prepareQuery(teks, initNs=PREFIXES))


def jalankan(nama: str, inferensi: bool = True, **bindings) -> Hasil:
    """Jalankan kueri bernama pada graf asli/inferensi.

    bindings: nama variabel (tanpa '?') -> rdflib term (URIRef/Literal).
    Nilai None diabaikan (variabel dibiarkan bebas).
    """
    k = muat(nama)
    init = {key: _ke_term(v) for key, v in bindings.items() if v is not None}
    res = get_graph(inferensi).query(k.prepared, initBindings=init)
    kolom = [str(v) for v in res.vars] if res.vars else []
    baris = [{c: row[c] for c in kolom} for row in res] if kolom else []
    return Hasil(kueri=k, inferensi=inferensi, kolom=kolom, baris=baris, bindings=init)


def bandingkan(nama: str, kolom: str | None = None, **bindings) -> dict:
    """Jalankan kueri yang sama tanpa dan dengan reasoning.

    Mengembalikan dict: tanpa, dengan (Hasil), serta himpunan nilai kolom kunci:
    hanya_inferensi (muncul setelah reasoning saja) dan sama (muncul di keduanya).
    """
    tanpa = jalankan(nama, inferensi=False, **bindings)
    dengan = jalankan(nama, inferensi=True, **bindings)
    kolom = kolom or (dengan.kolom[0] if dengan.kolom else None)
    a = set(tanpa.nilai(kolom)) if kolom else set()
    b = set(dengan.nilai(kolom)) if kolom else set()
    return {"tanpa": tanpa, "dengan": dengan, "kolom": kolom,
            "hanya_inferensi": b - a, "sama": a & b}


def _ke_term(v):
    if isinstance(v, (URIRef, Literal)):
        return v
    if isinstance(v, bool):
        return Literal(v)
    if isinstance(v, int):
        return Literal(v, datatype=XSD.integer)
    if isinstance(v, str):
        return Literal(v)
    raise TypeError(f"Nilai binding tidak didukung: {v!r}")


def semua_kueri() -> list[str]:
    """Nama semua file .rq di queries/ (dipakai oleh tes otomatis)."""
    return sorted(
        p.relative_to(config.QUERY_DIR).with_suffix("").as_posix()
        for p in config.QUERY_DIR.rglob("*.rq")
    )
