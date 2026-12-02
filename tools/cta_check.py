#!/usr/bin/env python3
"""Cek nama layar dan CTA atas dump node (format figcraft-node-dump/1).

Menutup temuan roast 3 dan 11. Dua perbaikan dari cuplikan lama yang terbit
di snippets/audit-all-flows-cta.md:

1. Regex layar memakai versi live yang benar-benar jalan di sesi 7 Nov 2026
   (~/workspace/minji/cta-audit-all.js baris 13):
   /^([SM]\\d{2}[A-Z]?|Splash)\\b/
   Cuplikan repo lama masih /^[SM]\\d{2}(\\s|\\/|$)/ sehingga Splash Dark dan
   nama bersufiks seperti S04B lolos dari hitungan.
2. Hasil cek ini BUKAN putusan kelayakan desain. Skrip plugin lama menulis
   toast "AUDIT OK" bahkan ketika log memuat FRAME-COUNT-MISMATCH dan file
   memuat frame yang menimpa frame lain persis. Di sini pesan cek CTA dan
   putusan gerbang dipisah: gerbangnya tools/gate.py, yang menggabungkan
   cek ini dengan sensus geometri dan audit token.

Aturan deviasi yang diperiksa dari field "cta" tiap layar:
- D1: lebar CTA wajib 312.
- D3: Primary tinggi 56, Secondary tinggi 48.
- D4: CTA CUSTOM selalu dicatat sebagai deviasi bernama.
Cakupan dibandingkan ke "expected" pada dump (total layar dan per alur).
Baseline SnugCall berversi: Alur 1 = 13 frame sebelum Splash Dark masuk,
14 sesudahnya; total file 57. Angka baseline wajib menyebut versinya.

Kode keluar: 0 cocok dan tanpa deviasi, 1 ada deviasi atau cakupan tidak
cocok, 2 skema asing.
"""
import argparse
import json
import re
import sys

FORMAT = "figcraft-node-dump/1"
SCREEN_RE = re.compile(r"^([SM]\d{2}[A-Z]?|Splash)\b")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump")
    ap.add_argument("--keluar")
    args = ap.parse_args()
    try:
        doc = json.load(open(args.dump, encoding="utf-8"))
    except Exception as e:
        print(json.dumps({"putusan": "KESALAHAN", "alasan": str(e)}))
        return 2
    if doc.get("format") != FORMAT or not doc.get("nodes"):
        print(json.dumps({"putusan": "KESALAHAN", "alasan": "skema asing atau dump kosong"}))
        return 2

    by_id = {n["id"]: n for n in doc["nodes"]}

    def flow_of(node):
        p = by_id.get(node.get("parent"))
        while p is not None:
            if p.get("type") == "SECTION":
                return p["name"]
            p = by_id.get(p.get("parent"))
        return "LUAR-SECTION"

    frames = [n for n in doc["nodes"]
              if n.get("type") == "FRAME" and n.get("role") in (None, "screen")
              and SCREEN_RE.match(n.get("name", ""))]
    per_flow = {}
    deviations = []
    total_cta = 0
    for f in frames:
        flow = flow_of(f)
        per_flow[flow] = per_flow.get(flow, 0) + 1
        cta = f.get("cta")
        if not cta:
            continue
        total_cta += 1
        flags = []
        if cta.get("w") != 312:
            flags.append(f"D1-w:{cta.get('w')}")
        if cta.get("kind") == "Primary" and cta.get("h") != 56:
            flags.append(f"D3-h:{cta.get('h')}")
        if cta.get("kind") == "Secondary" and cta.get("h") != 48:
            flags.append(f"D3-h:{cta.get('h')}")
        if cta.get("kind") == "CUSTOM":
            flags.append("D4-custom")
        if flags:
            deviations.append({"frame": f["name"], "alur": flow, "tanda": flags})

    expected = doc.get("expected") or {}
    problems = []
    if expected.get("screens") is not None and expected["screens"] != len(frames):
        problems.append(
            f"FRAME-COUNT-MISMATCH: dapat {len(frames)}, harapan {expected['screens']}")
    for flow, want in (expected.get("flows") or {}).items():
        got = per_flow.get(flow, 0)
        if got != want:
            problems.append(f"FLOW-COUNT-MISMATCH {flow}: dapat {got}, harapan {want}")

    ok = not deviations and not problems
    result = {
        "alat": "tools/cta_check.py",
        "cek": "nama layar dan CTA (bukan putusan kelayakan desain)",
        "jumlah_frame_layar": len(frames),
        "per_alur": per_flow,
        "jumlah_cta_terdata": total_cta,
        "deviasi": deviations,
        "masalah_cakupan": problems,
        "hasil": "LOLOS" if ok else "GAGAL",
        "catatan": "Cek ini lolos tidak berarti desain layak. Putusan ada di tools/gate.py.",
    }
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.keluar:
        open(args.keluar, "w", encoding="utf-8").write(text + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
