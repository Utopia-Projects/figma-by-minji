#!/usr/bin/env python3
"""Sensus geometri kanvas buat dump node FigCraft (format figcraft-node-dump/1).

Menutup temuan roast 1 dan 2: sensus ini memeriksa SEMUA pasangan layar di
halaman yang sama (lintas section), jarak minimum, dan frame di luar section.
Versi lama di SKILL.md cuma memasangkan frame dalam section yang sama, jadi
tabrakan lintas section dan celah 40 px lolos.

Aturan (dari SKILL.md bagian 1, kini dieksekusi, bukan cuma ditulis):
- Irisan kotak antar layar: dilarang, kecuali pasangan overlay bernama yang
  dinyatakan di "overlay_exceptions" pada berkas dump, dengan alasan dan
  batas rasio irisan. Overlay yang menimpa layar selain pasangan namanya
  tetap pelanggaran.
- Jarak antar layar dalam section yang sama: minimal 80 px mendatar dan
  120 px menurun. Tepi bersentuhan (jarak 0) adalah pelanggaran.
- Jarak antar section: minimal 240 px.
- Layar wajib sepenuhnya di dalam kotak section. Cover dan FLOW MAP bukan
  layar dan hidup di tingkat halaman.
- Koordinat x dan y adalah koordinat absolut halaman (sudah dinormalisasi
  saat dump dibuat, lihat docs/konversi-fig-ke-json.md).

Kode keluar:
- 0: LOLOS.
- 1: GAGAL, ada pelanggaran geometri.
- 2: KESALAHAN: skema asing, dump kosong, geometri wajib tak terbaca, atau
  cakupan tidak cocok dengan "expected" di dump (sensus cakupan nol atau
  menyusut tidak boleh kelihatan bersih).

Pemakaian:
  python3 tools/census.py fixtures/halaman-bersih.json
  python3 tools/census.py dump.json --keluar hasil-sensus.json
"""
import argparse
import json
import re
import sys

FORMAT = "figcraft-node-dump/1"
SCREEN_RE = re.compile(r"^([SM]\d{2}[A-Z]?|Splash)\b")
GAP_H = 80
GAP_V = 120
GAP_SECTION = 240


def is_screen(node):
    if node.get("role") == "screen":
        return True
    if node.get("type") == "FRAME" and not node.get("role"):
        return bool(SCREEN_RE.match(node.get("name", "")))
    return False


def box(n):
    return (n["x"], n["y"], n["x"] + n["width"], n["y"] + n["height"])


def overlap_area(a, b):
    ax1, ay1, ax2, ay2 = box(a)
    bx1, by1, bx2, by2 = box(b)
    w = min(ax2, bx2) - max(ax1, bx1)
    h = min(ay2, by2) - max(ay1, by1)
    if w <= 0 or h <= 0:
        return 0
    return w * h


def relation_gap(a, b, min_h, min_v):
    """Kembalikan (jenis, nilai) bila pasangan sebaris atau sekolom dan
    jaraknya di bawah minimum. Irisan ditangani terpisah."""
    ax1, ay1, ax2, ay2 = box(a)
    bx1, by1, bx2, by2 = box(b)
    y_over = min(ay2, by2) - max(ay1, by1)
    x_over = min(ax2, bx2) - max(ax1, bx1)
    if y_over > 0.5 * min(a["height"], b["height"]) and x_over <= 0:
        gap = max(bx1 - ax2, ax1 - bx2)
        if gap < min_h:
            return ("jarak-mendatar", gap)
    if x_over > 0.5 * min(a["width"], b["width"]) and y_over <= 0:
        gap = max(by1 - ay2, ay1 - by2)
        if gap < min_v:
            return ("jarak-menurun", gap)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump")
    ap.add_argument("--keluar")
    args = ap.parse_args()

    try:
        doc = json.load(open(args.dump, encoding="utf-8"))
    except Exception as e:
        print(json.dumps({"putusan": "KESALAHAN", "alasan": f"tidak bisa dibaca: {e}"}))
        return 2
    if doc.get("format") != FORMAT or not doc.get("nodes"):
        print(json.dumps({"putusan": "KESALAHAN",
                          "alasan": "skema asing atau dump kosong; sensus tidak dijalankan"}))
        return 2

    nodes = doc["nodes"]
    by_id = {n["id"]: n for n in nodes}
    for n in nodes:
        if is_screen(n) or n.get("type") == "SECTION":
            for k in ("x", "y", "width", "height"):
                if not isinstance(n.get(k), (int, float)):
                    print(json.dumps({"putusan": "KESALAHAN",
                                      "alasan": f"geometri wajib tak terbaca pada node {n.get('name')}"}))
                    return 2

    screens = [n for n in nodes if is_screen(n) and n.get("visible", True)]
    hidden = [n for n in nodes if is_screen(n) and not n.get("visible", True)]
    overlays = [n for n in nodes if n.get("role") == "overlay" and n.get("visible", True)]
    sections = [n for n in nodes if n.get("type") == "SECTION"]

    expected = (doc.get("expected") or {}).get("screens")
    if expected is not None and expected != len(screens) + len(hidden):
        print(json.dumps({"putusan": "KESALAHAN",
                          "alasan": f"cakupan tidak cocok: dapat {len(screens) + len(hidden)} layar, harapan {expected}"}))
        return 2

    exceptions = doc.get("overlay_exceptions") or []
    exc_pairs = {}
    for e in exceptions:
        exc_pairs[frozenset((e["a"], e["b"]))] = e

    violations = []
    applied = []

    # Irisan: semua pasangan layar + overlay, lintas section.
    pool = screens + overlays
    for i in range(len(pool)):
        for j in range(i + 1, len(pool)):
            a, b = pool[i], pool[j]
            area = overlap_area(a, b)
            if area <= 0:
                continue
            key = frozenset((a["name"], b["name"]))
            exc = exc_pairs.get(key)
            smaller = min(a["width"] * a["height"], b["width"] * b["height"])
            ratio = area / smaller if smaller else 0
            if exc and ratio <= exc.get("max_overlap_ratio", 0):
                applied.append({"a": a["name"], "b": b["name"],
                                "alasan": exc.get("alasan", ""), "rasio": round(ratio, 3)})
            else:
                violations.append({"jenis": "irisan", "a": a["name"], "b": b["name"],
                                   "luas_px2": area, "rasio_terhadap_yang_kecil": round(ratio, 3)})

    # Jarak antar layar dalam section yang sama (induk sama).
    by_parent = {}
    for s in screens:
        by_parent.setdefault(s.get("parent"), []).append(s)
    for group in by_parent.values():
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                r = relation_gap(group[i], group[j], GAP_H, GAP_V)
                if r:
                    violations.append({"jenis": r[0], "a": group[i]["name"],
                                       "b": group[j]["name"], "jarak_px": r[1],
                                       "minimum_px": GAP_H if r[0] == "jarak-mendatar" else GAP_V})

    # Jarak antar section.
    for i in range(len(sections)):
        for j in range(i + 1, len(sections)):
            r = relation_gap(sections[i], sections[j], GAP_SECTION, GAP_SECTION)
            if r:
                violations.append({"jenis": "jarak-section", "a": sections[i]["name"],
                                   "b": sections[j]["name"], "jarak_px": r[1],
                                   "minimum_px": GAP_SECTION})

    # Frame liar: layar tidak sepenuhnya di dalam section mana pun.
    for s in screens:
        sx1, sy1, sx2, sy2 = box(s)
        inside = False
        for sec in sections:
            cx1, cy1, cx2, cy2 = box(sec)
            if sx1 >= cx1 and sy1 >= cy1 and sx2 <= cx2 and sy2 <= cy2:
                inside = True
                break
        if not inside:
            violations.append({"jenis": "di-luar-section", "a": s["name"],
                               "b": None, "detail": "layar tidak sepenuhnya di dalam section mana pun"})

    result = {
        "alat": "tools/census.py",
        "halaman": (doc.get("page") or {}).get("name"),
        "cakupan": {"layar": len(screens), "layar_tersembunyi_dikecualikan": len(hidden),
                    "section": len(sections), "overlay": len(overlays)},
        "pengecualian_terpakai": applied,
        "pelanggaran": violations,
        "putusan": "LOLOS" if not violations else "GAGAL",
    }
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.keluar:
        open(args.keluar, "w", encoding="utf-8").write(text + "\n")
    return 0 if not violations else 1


if __name__ == "__main__":
    sys.exit(main())
