#!/usr/bin/env python3
"""Pemeriksa teks repo: em dash wajib nol.

Glob yang dicakup: semua berkas *.md, *.py, dan *.jsonl di repo ini,
kecuali folder bukti hasil generate (bukti/) yang isinya keluaran alat.
Tes ini yang dimaksud SKILL.md bagian 8 butir 5, kini bisa diulang:
mengembalikan kode 1 bila ada satu pun karakter chr(0x2014).

Pemakaian: python3 tools/check_text.py [folder]
"""
import pathlib
import sys

EM_DASH = chr(0x2014)


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    total = 0
    for pat in ("**/*.md", "**/*.py", "**/*.jsonl"):
        for p in sorted(root.glob(pat)):
            if "bukti" in p.parts:
                continue
            n = p.read_text(encoding="utf-8").count(EM_DASH)
            if n:
                print(f"{p}: {n}")
                total += n
    print(f"total em dash: {total}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
