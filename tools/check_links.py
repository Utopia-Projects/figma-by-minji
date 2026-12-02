#!/usr/bin/env python3
"""Pemeriksa link relatif repo.

Menutup sebagian temuan roast 17: peta repo lama memuat rujukan putus
(figma-snippets/... yang seharusnya snippets/..., nama playbook lama, dan
jalur workspace yang tidak ikut disalin). Pemeriksa ini menelusuri semua
berkas *.md, mengambil link relatif [teks](jalur) dan rujukan berkas dalam
backtick yang diawali folder repo (snippets/, knowledge/, tools/,
fixtures/, docs/, arsip/) atau diakhiri .md, lalu memastikan targetnya ada.

Pemakaian: python3 tools/check_links.py [folder]
Kode keluar: 0 semua target ada, 1 ada yang putus.
"""
import pathlib
import re
import sys

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")
CODE_RE = re.compile(r"`((?:snippets|knowledge|tools|fixtures|docs|arsip)/[^`\s]+|"
                     r"[A-Za-z0-9_./-]+\.md)`")

# Rujukan luar yang dikenal: berkas-berkas ini tidak pernah disalin ke repo
# dan memang hidup di workspace Minji. Mereka dicatat di sini dan di
# arsip/README.md dengan alasannya, bukan dihitung putus. Menambah entri
# baru ke daftar ini wajib disertai catatan di arsip/README.md.
RUJUKAN_LUAR = {
    "roadmap-study-2026-11-02.md": "dokumen studi di workspace Minji, tidak disalin ke repo",
    "audit-perbaikan-snugcall-2026-11-16.md":
        "laporan audit kerja nyata di folder figcraft-artcraft workspace Minji",
    "figma-execution-2026-11-02.md": "log eksekusi sesi di workspace Minji, tidak disalin ke repo",
    "gate-senada-desktop/kritik-ui-senada-desktop-2026-11-18.md":
        "dokumen proyek Senada di folder proyeknya sendiri",
}


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    broken = []
    luar = []
    checked = 0
    for md in sorted(root.rglob("*.md")):
        if "bukti" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        targets = [m.group(1) for m in LINK_RE.finditer(text)]
        targets += [m.group(1) for m in CODE_RE.finditer(text)]
        for t in targets:
            if t.startswith(("http://", "https://", "mailto:", "/")):
                continue
            if t in RUJUKAN_LUAR:
                luar.append(f"{md.relative_to(root)}: {t} ({RUJUKAN_LUAR[t]})")
                continue
            checked += 1
            if not (md.parent / t).resolve().exists() and not (root / t).exists():
                broken.append(f"{md.relative_to(root)}: {t}")
    for b in broken:
        print("PUTUS:", b)
    for l in luar:
        print("LUAR (dikenal):", l)
    print(f"diperiksa: {checked}, putus: {len(broken)}, luar dikenal: {len(luar)}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
