"""Tolak PR yang mengubah file di luar area penulisnya (dipakai GitHub Actions).

Env: PR_AUTHOR (login GitHub penulis PR), BASE_REF (branch tujuan, mis. main).
Jalankan lokal:  PR_AUTHOR=<login> BASE_REF=main python .github/scripts/cek_kepemilikan.py
"""
import fnmatch
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
peta = json.loads((ROOT / ".github" / "kepemilikan.json").read_text(encoding="utf-8"))["anggota"]
login = os.environ.get("PR_AUTHOR", "")
base = os.environ.get("BASE_REF", "main")

if login not in peta:
    print(f"::error::Login '{login}' belum terdaftar di .github/kepemilikan.json. Hubungi ketua.")
    sys.exit(1)

diff = subprocess.run(
    ["git", "diff", "--name-only", f"origin/{base}...HEAD"],
    cwd=ROOT, capture_output=True, text=True, check=True,
).stdout.split()

area = peta[login]["area"]
pelanggaran = [f for f in diff if not any(fnmatch.fnmatch(f, pola) for pola in area)]

print(f"Penulis : {peta[login]['nama']} ({peta[login]['peran']})")
print(f"Diubah  : {len(diff)} file")
if pelanggaran:
    print("::error::PR ini mengubah file di luar area Anda:")
    for f in pelanggaran:
        print(f"  - {f}")
    print("Kembalikan perubahan pada file tersebut (git checkout origin/main -- <file>),")
    print("lalu minta perubahan itu ke pemilik area lewat Issue. Area Anda:")
    for pola in area:
        print(f"  + {pola}")
    sys.exit(1)
print("OK: semua perubahan berada di area Anda.")
