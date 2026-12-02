#!/usr/bin/env python3
"""Pemeriksa teks repo: em dash (U+2014) wajib nol.

Menegakkan SKILL.md bagian 10 (Aturan teks). Glob yang dicakup: semua
berkas *.md, *.py, *.js, *.json, *.jsonl, dan *.svg di seluruh folder repo,
TERMASUK folder bukti/ (keluaran alat ikut diperiksa). Dilewati hanya
.git dan __pycache__. Berkas yang tidak terbaca sebagai UTF-8 dihitung
gagal (tidak boleh lolos diam-diam).

Kode keluar 1 bila ada satu pun chr(0x2014) atau berkas tak terbaca.

Pemakaian: python3 tools/check_text.py [folder]
"""
import pathlib
import sys

EM_DASH = chr(0x2014)
PATTERNS = ("*.md", "*.py", "*.js", "*.json", "*.jsonl", "*.svg")
SKIP = {".git", "__pycache__"}


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    total = 0
    unreadable = 0
    files = 0
    seen = set()
    for pat in PATTERNS:
        for p in sorted(root.rglob(pat)):
            if SKIP & set(p.parts) or p in seen:
                continue
            seen.add(p)
            files += 1
            try:
                n = p.read_text(encoding="utf-8").count(EM_DASH)
            except (UnicodeDecodeError, OSError) as e:
                print(f"{p}: TIDAK TERBACA ({type(e).__name__})")
                unreadable += 1
                continue
            if n:
                print(f"{p}: {n}")
                total += n
    print(f"berkas diperiksa: {files}, tidak terbaca: {unreadable}, total em dash: {total}")
    return 1 if (total or unreadable) else 0


if __name__ == "__main__":
    sys.exit(main())
