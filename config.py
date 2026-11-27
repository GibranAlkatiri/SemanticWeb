"""Konfigurasi terpusat (pemilik: Gibran). Anggota lain cukup MEMBACA nilai di sini."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

ONTOLOGY_PATH = BASE_DIR / "data" / "kuliner_manado.owl"
SHAPES_PATH = BASE_DIR / "shapes" / "kuliner_shapes.ttl"
QUERY_DIR = BASE_DIR / "queries"

# Namespace ontologi. MASIH SEMENTARA, final setelah diskusi kelompok.
# Mengubahnya cukup di baris ini, lalu jalankan `python ontologi/bangun.py`.
# File .rq tidak perlu diubah karena prefix disuntikkan otomatis oleh core.sparql.
NAMESPACE = "http://example.org/kulinermanado#"
PREFIX = "kuliner"

APP_TITLE = "Kuliner Manado - Aplikasi Web Semantik"
