"""Pustaka bersama perkakas figma-by-minji (skema figcraft-node-dump/1).

Satu definisi untuk hal yang dulu tersebar dan bisa berbeda antar alat:
regex layar kanonis, penentuan layar, identitas node by jalur nama, dan
pembacaan berkas JSON dengan kesalahan yang bersih.
"""
import hashlib
import json
import re
from pathlib import Path

FORMAT = "figcraft-node-dump/1"
# Regex layar kanonis (versi live 7 Nov 2026). Satu-satunya definisi di repo
# untuk kode Python; snippet JS dan dokumen memakai bentuk yang sama dan
# dikunci oleh tests/run_tests.py.
SCREEN_PATTERN = r"^([SM]\d{2}[A-Z]?|Splash)\b"
SCREEN_RE = re.compile(SCREEN_PATTERN)


def is_screen(node):
    """Layar = node ber-role screen, atau FRAME tanpa role bernama pola layar."""
    if node.get("role") == "screen":
        return True
    if node.get("type") == "FRAME" and not node.get("role"):
        return bool(SCREEN_RE.match(node.get("name", "")))
    return False


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def by_id(doc):
    return {n["id"]: n for n in doc["nodes"]}


def ancestors(node, index):
    out = []
    p = index.get(node.get("parent"))
    seen = 0
    while p is not None and seen < 1000:
        out.append(p)
        p = index.get(p.get("parent"))
        seen += 1
    return out


def nearest_section(node, index):
    for a in ancestors(node, index):
        if a.get("type") == "SECTION":
            return a
    return None


def identity(doc):
    """Peta identitas by jalur nama leluhur + nama. Id tidak dipakai karena
    ekspor .fig menomori ulang id. Mengembalikan (peta, daftar_kunci_ganda)."""
    index = by_id(doc)
    out = {}
    dupes = []
    for n in doc["nodes"]:
        chain = [a["name"] for a in ancestors(n, index)]
        key = " > ".join(reversed(chain)) + " > " + n["name"]
        if key in out:
            dupes.append(key)
        out[key] = n
    return out, dupes


def box(n):
    return (n["x"], n["y"], n["x"] + n["width"], n["y"] + n["height"])
