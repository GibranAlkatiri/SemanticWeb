"""Uji asap semua route + aturan proyek (pemilik: Gibran).

Tes ini otomatis mencakup route BARU milik anggota: setiap fitur di FITUR
dipanggil dengan opsi dropdown pertama, dan setiap route GET tanpa parameter
dipanggil tanpa argumen. Tidak boleh ada yang menghasilkan error 500.
"""
import re
from pathlib import Path

import pytest

from core import helpers

ROOT = Path(__file__).resolve().parent.parent


def test_tidak_ada_modul_route_yang_gagal(app):
    gagal = app.config["MODUL_GAGAL"]
    assert not gagal, "\n\n".join(tb for _, tb in gagal)


def test_minimal_5_fitur_terdaftar_atau_rancangan(app):
    # Saat kerangka: baru 1 fitur. Batas 5 diaktifkan menjelang checkpoint 2.
    assert len(app.config["FITUR"]) >= 1


def test_halaman_utama(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"<select" in r.data


def _route_get_tanpa_argumen(app):
    for rule in app.url_map.iter_rules():
        if "GET" in rule.methods and not rule.arguments and rule.endpoint != "static":
            yield rule.rule


def test_semua_route_tanpa_argumen_tidak_error(app, client):
    for url in _route_get_tanpa_argumen(app):
        r = client.get(url)
        assert r.status_code < 500, f"{url} -> {r.status_code}"


def test_setiap_fitur_dengan_opsi_pertama(app, client):
    with app.test_request_context():
        from flask import url_for
        for f in app.config["FITUR"]:
            url = url_for(f["endpoint"])
            params = {}
            if f["pilihan"]:
                opsi = helpers.daftar_individu(f["pilihan"])
                assert opsi, f"dropdown {f['pilihan']} kosong untuk {f['judul']}"
                params[f["param"]] = opsi[0][0]
            r = client.get(url, query_string=params, follow_redirects=True)
            assert r.status_code == 200, f"{f['judul']} -> {r.status_code}"


def test_input_berbahaya_tidak_error(client):
    r = client.get("/entitas/x%20}%20DROP")
    assert r.status_code == 404


@pytest.mark.parametrize("py", sorted((ROOT / "routes").glob("*.py")), ids=lambda p: p.name)
def test_tidak_ada_sparql_di_kode_python(py):
    """Kueri wajib di file .rq dan dijalankan via core.sparql (prepareQuery+initBindings)."""
    teks = py.read_text(encoding="utf-8")
    kode = re.sub(r'"""[\s\S]*?"""', "", teks)  # abaikan docstring
    assert not re.search(r"\bSELECT\b|\bASK\s*\{|\bCONSTRUCT\b", kode), \
        f"{py.name}: pindahkan SPARQL ke queries/*.rq"
    assert ".query(" not in kode, f"{py.name}: gunakan core.sparql.jalankan, bukan graph.query"
