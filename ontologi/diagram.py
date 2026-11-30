"""Bangkitkan diagram kelas (SVG) dari ontologi/model.py (pemilik: Gibran).

Pemakaian (dari folder akar repo):
    python ontologi/diagram.py      ->  docs/diagram/diagram_kelas.svg

Diagram dibangkitkan dari model yang sama dengan file .owl, jadi selalu sinkron.
Bagian A: hierarki kelas (rdfs:subClassOf) + datatype property di kotak kelas domainnya.
Bagian B: object property sebagai panah domain -> range, lengkap dengan karakteristik
dan properti inversnya.
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
from ontologi import model as m  # noqa: E402

KELUARAN = config.BASE_DIR / "docs" / "diagram" / "diagram_kelas.svg"

W = 830
BW, BH = 175, 28          # lebar & tinggi kotak kelas
COLW = 210                # jarak antar kolom kedalaman
ROWH = 36                 # jarak antar baris daun
ATTR_H = 15               # tinggi satu baris atribut
FONT = "Segoe UI, Helvetica, Arial, sans-serif"
MONO = "Consolas, Menlo, monospace"
WARNA = {
    "mengandung": "#c2410c",
    "dimasakDengan": "#1d4ed8",
    "berasalDari": "#15803d",
    "cocokDisajikanDengan": "#7e22ce",
    "dapatDigantiDengan": "#be123c",
}
KARAKTER_ID = {"Transitive": "transitif", "Symmetric": "simetris", "Functional": "fungsional"}


def t(x, y, teks, size=12, weight="normal", anchor="start", fill="#0f172a", font=FONT, italic=False):
    gaya = ' font-style="italic"' if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}"{gaya}>{escape(teks)}</text>')


# ---------------------------------------------------------------------------
# Bagian A: hierarki kelas, tata letak kiri -> kanan
# ---------------------------------------------------------------------------
def _hierarki(y0):
    anak = {}
    akar = []
    for nama, induk, _label, _kom in m.KELAS:
        (anak.setdefault(induk, []) if induk else akar).append(nama)
    atribut = {}
    for nama, dom, rng, _label, _kom in m.DATA_PROPS:
        if dom != "Thing":
            atribut.setdefault(dom, []).append(f"{nama} : {rng}")

    pos = {}
    baris = [0.0]

    def tata(nama, kedalaman):
        kids = anak.get(nama, [])
        if not kids:
            cy = y0 + baris[0] * ROWH
            baris[0] += 1
        else:
            pusat = [tata(k, kedalaman + 1) for k in kids]
            cy = (pusat[0] + pusat[-1]) / 2
        h = BH + ATTR_H * len(atribut.get(nama, []))
        pos[nama] = (20 + kedalaman * COLW, cy - h / 2, h)
        return cy

    for i, r in enumerate(akar):
        if i:
            baris[0] += 0.5
        tata(r, 0)

    out = []
    # konektor subClassOf: bus vertikal di kanan induk
    for induk, kids in anak.items():
        px, py, ph = pos[induk]
        pcy = py + ph / 2
        bus = px + BW + 20
        ys = [pos[k][1] + pos[k][2] / 2 for k in kids]
        out.append(f'<path d="M{bus},{min(ys + [pcy])} V{max(ys + [pcy])}" stroke="#64748b" fill="none"/>')
        for k, ky in zip(kids, ys):
            out.append(f'<path d="M{bus},{ky} H{pos[k][0]}" stroke="#64748b" fill="none"/>')
        tx = px + BW
        out.append(f'<path d="M{tx + 12},{pcy} H{bus}" stroke="#64748b" fill="none"/>')
        out.append(f'<polygon points="{tx},{pcy} {tx + 12},{pcy - 6} {tx + 12},{pcy + 6}" '
                   f'fill="#ffffff" stroke="#64748b"/>')
    # kotak kelas
    for nama, induk, _label, _kom in m.KELAS:
        x, y, h = pos[nama]
        isi = "#e0e7ff" if induk is None else "#f8fafc"
        out.append(f'<rect x="{x}" y="{y:.1f}" width="{BW}" height="{h}" rx="4" fill="{isi}" stroke="#334155"/>')
        out.append(t(x + BW / 2, y + 18, nama, 12.5, "bold", "middle"))
        attrs = atribut.get(nama, [])
        if attrs:
            out.append(f'<path d="M{x},{y + BH:.1f} H{x + BW}" stroke="#334155"/>')
            for i, a in enumerate(attrs):
                out.append(t(x + 8, y + BH + 12 + i * ATTR_H, a, 10.5, font=MONO, fill="#334155"))
    bawah = max(y + h for _x, y, h in pos.values())
    return out, bawah


# ---------------------------------------------------------------------------
# Bagian B: object property (domain -> range)
# ---------------------------------------------------------------------------
NODE_B = {  # posisi tengah kotak, relatif terhadap y0
    "ItemKuliner": (400, 60),
    "Resep": (230, 180),
    "Bahan": (545, 180),
    "Daerah": (95, 310),
    "TeknikMasak": (365, 310),
}


def _label_properti(nama):
    _n, _d, _r, karakter, _inv, _l, _k = next(p for p in m.OBJECT_PROPS if p[0] == nama)
    inv = [p[0] for p in m.OBJECT_PROPS if p[4] == nama]
    sifat = ", ".join(KARAKTER_ID[k] for k in sorted(karakter))
    baris1 = nama + (f" [{sifat}]" if sifat else "")
    return [baris1] + [f"invers: {i}" for i in inv]


def _properti(y0):
    out = []
    kotak = {}
    for nama, (cx, cy) in NODE_B.items():
        x, y = cx - 75, y0 + cy - 15
        kotak[nama] = (x, y, 150, 30)
        out.append(f'<rect x="{x}" y="{y}" width="150" height="30" rx="4" fill="#e0e7ff" stroke="#334155"/>')
        out.append(t(cx, y + 20, nama, 12.5, "bold", "middle"))

    def tepi(nama, sisi, geser=0):
        x, y, w, h = kotak[nama]
        return {"atas": (x + w / 2 + geser, y), "bawah": (x + w / 2 + geser, y + h),
                "kiri": (x, y + h / 2 + geser), "kanan": (x + w, y + h / 2 + geser)}[sisi]

    def label(x, y, nama, anchor="start"):
        for i, s in enumerate(_label_properti(nama)):
            out.append(t(x, y + i * 14, s, 11 if i else 11.5, "bold" if not i else "normal",
                         anchor, WARNA[nama], italic=bool(i)))

    def panah(nama, d):
        out.append(f'<path d="{d}" stroke="{WARNA[nama]}" stroke-width="1.8" fill="none" '
                   f'marker-end="url(#panah-{nama})"/>')

    # subClassOf (abu-abu, segitiga kosong)
    for anak in ("Resep", "Bahan"):
        ax, ay = tepi(anak, "atas")
        bx, by = tepi("ItemKuliner", "bawah", -30 if anak == "Resep" else 30)
        out.append(f'<path d="M{ax},{ay} L{bx},{by + 11}" stroke="#64748b" stroke-dasharray="5 3" fill="none"/>')
        out.append(f'<polygon points="{bx},{by} {bx - 6},{by + 11} {bx + 6},{by + 11}" fill="#fff" stroke="#64748b"/>')

    # mengandung: ItemKuliner -> Bahan (melengkung di kanan)
    sx, sy = tepi("ItemKuliner", "kanan")
    ex, ey = tepi("Bahan", "atas", 45)
    panah("mengandung", f"M{sx},{sy} C{sx + 120},{sy} {ex},{ey - 70} {ex},{ey - 2}")
    label(sx + 112, sy - 8, "mengandung")
    # cocokDisajikanDengan: loop di atas ItemKuliner
    lx, ly = tepi("ItemKuliner", "atas", -40)
    rx, _ry = tepi("ItemKuliner", "atas", 40)
    panah("cocokDisajikanDengan", f"M{lx},{ly} C{lx - 10},{ly - 45} {rx + 10},{ly - 45} {rx},{ly - 2}")
    label(rx + 18, ly - 26, "cocokDisajikanDengan")
    # dapatDigantiDengan: loop di kanan Bahan
    ax, ay = tepi("Bahan", "kanan", -8)
    bx, by = tepi("Bahan", "kanan", 8)
    panah("dapatDigantiDengan", f"M{ax},{ay} C{ax + 50},{ay - 25} {bx + 50},{by + 25} {bx + 2},{by}")
    _x, _y, _w, _h = kotak["Bahan"]
    label(_x + 10, _y + _h + 18, "dapatDigantiDengan")
    # dimasakDengan: Resep -> TeknikMasak
    ax, ay = tepi("Resep", "bawah", 35)
    bx, by = tepi("TeknikMasak", "atas")
    panah("dimasakDengan", f"M{ax},{ay} C{ax},{ay + 45} {bx},{by - 45} {bx},{by - 2}")
    label(bx + 30, ay + 40, "dimasakDengan")
    # berasalDari: Resep -> Daerah
    ax, ay = tepi("Resep", "bawah", -35)
    bx, by = tepi("Daerah", "atas")
    panah("berasalDari", f"M{ax},{ay} C{ax},{ay + 45} {bx},{by - 45} {bx},{by - 2}")
    label(bx - 70, ay + 28, "berasalDari", "start")
    return out, y0 + 340


def bangun_svg() -> str:
    isi = [t(20, 30, "Diagram Kelas Ontologi Kuliner Manado", 18, "bold"),
           t(20, 50, f"Kelompok 2 · namespace {config.NAMESPACE} · {len(m.KELAS)} kelas, "
                     f"{len(m.OBJECT_PROPS)} object property, {len(m.DATA_PROPS)} datatype property",
             11.5, fill="#475569"),
           t(20, 82, "A. Hierarki kelas (rdfs:subClassOf) dan datatype property", 13.5, "bold", fill="#334155")]
    hier, bawah = _hierarki(110)
    isi += hier
    yb = bawah + 40
    isi.append(t(20, yb, "B. Object property (domain → range)", 13.5, "bold", fill="#334155"))
    prop, bawah = _properti(yb + 20)
    isi += prop

    yl = bawah + 15
    isi.append(f'<path d="M20,{yl} H{W - 20}" stroke="#cbd5e1"/>')
    yl += 22
    isi.append(f'<polygon points="20,{yl - 4} 32,{yl - 10} 32,{yl + 2}" fill="#fff" stroke="#64748b"/>')
    isi.append(f'<path d="M32,{yl - 4} H52" stroke="#64748b"/>')
    isi.append(t(58, yl, "rdfs:subClassOf (segitiga di sisi kelas induk)", 11))
    isi.append(f'<path d="M340,{yl - 4} H372" stroke="#334155" stroke-width="1.8" marker-end="url(#panah-umum)"/>')
    isi.append(t(380, yl, "object property: domain → range; [sifat]; invers = hasil inferensi", 11))
    yl += 20
    isi.append(t(20, yl, "nama : string berlaku untuk semua individu (domain owl:Thing). "
                         "Individu hanya diberi kelas paling spesifik; kelas induk dan properti invers "
                         "diturunkan reasoner.", 10.5, fill="#475569"))
    tinggi = yl + 20

    defs = ["<defs>"]
    for nama, warna in list(WARNA.items()) + [("umum", "#334155")]:
        defs.append(f'<marker id="panah-{nama}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" '
                    f'markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
                    f'fill="{warna}"/></marker>')
    defs.append("</defs>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{tinggi:.0f}" '
            f'viewBox="0 0 {W} {tinggi:.0f}">\n'
            f'<rect width="100%" height="100%" fill="#ffffff"/>\n'
            + "\n".join(defs + isi) + "\n</svg>\n")


if __name__ == "__main__":
    KELUARAN.parent.mkdir(parents=True, exist_ok=True)
    KELUARAN.write_text(bangun_svg(), encoding="utf-8", newline="\n")
    print(f"Tersimpan {KELUARAN}")
