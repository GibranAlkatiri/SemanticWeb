"""Pendaftaran route otomatis (pemilik: Gibran).

Setiap modul di folder routes/ yang punya variabel `bp` (flask.Blueprint) akan
didaftarkan otomatis. Jadi anggota TIDAK PERLU mengubah app.py atau index.html
untuk menambah fitur: cukup buat file baru milik sendiri, misalnya
routes/web_resep.py, berisi:

    from flask import Blueprint
    bp = Blueprint("web_resep", __name__)

    FITUR = [{
        "judul": "Resep yang memakai bahan",       # judul kartu di halaman utama
        "deskripsi": "Cari resep berdasarkan bahan, termasuk bahan tidak langsung.",
        "endpoint": "web_resep.resep_per_bahan",   # <nama blueprint>.<nama fungsi>
        "pilihan": "Bahan",                        # kelas untuk isi dropdown (None = tanpa dropdown)
        "param": "id",                             # nama parameter URL dari dropdown
        "inferensi": True,                         # tampilkan lencana "memakai reasoning"
        "urutan": 20,                              # posisi kartu (kecil = lebih dulu)
        "pemilik": "Russell",
    }]

    @bp.route("/resep-per-bahan")
    def resep_per_bahan(): ...

Modul yang gagal di-import TIDAK merusak aplikasi: modul itu dilewati, namanya
tampil sebagai peringatan di halaman utama, dan tes CI akan gagal.
"""
import importlib
import pkgutil
import traceback

KUNCI_FITUR = {"judul", "deskripsi", "endpoint"}


def daftarkan_semua(app):
    app.config.setdefault("FITUR", [])
    app.config.setdefault("MODUL_GAGAL", [])
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
        if info.name.startswith("_"):
            continue
        nama_modul = f"{__name__}.{info.name}"
        try:
            modul = importlib.import_module(nama_modul)
            bp = getattr(modul, "bp", None)
            if bp is not None:
                app.register_blueprint(bp)
            for f in getattr(modul, "FITUR", []):
                kurang = KUNCI_FITUR - set(f)
                if kurang:
                    raise ValueError(f"FITUR di {nama_modul} kurang kunci {sorted(kurang)}")
                app.config["FITUR"].append({
                    "pilihan": None, "param": "id", "inferensi": False,
                    "urutan": 100, "pemilik": "", "modul": info.name, **f,
                })
        except Exception:  # noqa: BLE001 - sengaja: satu modul rusak tidak boleh menjatuhkan app
            app.config["MODUL_GAGAL"].append((info.name, traceback.format_exc()))
            app.logger.error("Gagal memuat %s:\n%s", nama_modul, traceback.format_exc())
    app.config["FITUR"].sort(key=lambda f: (f["urutan"], f["judul"]))
