"""Aplikasi Web Semantik Kuliner Manado (pemilik: Gibran - integrator).

Alur (dipertahankan dari starter project):
    OWL (Protégé) -> RDFLib -> owlrl (OWL 2 RL) -> SPARQL -> Flask

Route TIDAK didaftarkan di sini. Lihat routes/__init__.py: setiap file di routes/
yang punya Blueprint `bp` terdaftar otomatis.
"""
from flask import Flask, render_template

import config
from core import graph, helpers
from routes import daftarkan_semua


def create_app() -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False

    daftarkan_semua(app)

    app.add_template_filter(helpers.label, "label")
    app.add_template_filter(helpers.local_name, "id")
    app.add_template_filter(helpers.adalah_domain, "is_domain")

    @app.context_processor
    def konteks_global():
        return {
            "APP_TITLE": config.APP_TITLE,
            "ONTOLOGY_FILE": config.ONTOLOGY_PATH.name,
            "SEMUA_FITUR": app.config["FITUR"],
        }

    @app.errorhandler(404)
    def tidak_ditemukan(e):
        return render_template("galat.html", kode=404, pesan="Halaman tidak ditemukan."), 404

    @app.errorhandler(500)
    def galat_server(e):
        return render_template("galat.html", kode=500, pesan="Terjadi kesalahan di server."), 500

    # Hangatkan cache: reasoning dijalankan sekali saat start, bukan per request.
    graph.graf_inferensi()
    graph.triple_inferensi()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
