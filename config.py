"""Konfigurasi terpusat (pemilik: Gibran). Anggota lain cukup MEMBACA nilai di sini."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

ONTOLOGY_PATH = BASE_DIR / "data" / "perpustakaan.owl"
SHAPES_PATH = BASE_DIR / "shapes" / "perpustakaan_shapes.ttl"
QUERY_DIR = BASE_DIR / "queries"

# Namespace ontologi Kelompok 3 (domain Perpustakaan).
# Mengubahnya cukup di baris ini, lalu jalankan `python ontologi/bangun.py`.
# File .rq tidak perlu diubah karena prefix disuntikkan otomatis oleh core.sparql.
NAMESPACE = "http://kelompok-3.org/perpustakaan#"
PREFIX = "pustaka"

APP_TITLE = "Perpustakaan - Aplikasi Web Semantik"
