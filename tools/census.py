#!/usr/bin/env python3
"""Sensus geometri kanvas atas dump node FigCraft (figcraft-node-dump/1).

Aturan (SKILL.md bagian 1), semuanya dieksekusi:
- Irisan kotak antar layar dan overlay di halaman yang sama (lintas
  section): dilarang. Layar tersembunyi (visible:false) TIDAK dikecualikan.
- Pengecualian irisan hanya sah dari berkas pengecualian terpisah
  (--pengecualian), untuk pasangan yang salah satunya ber-role overlay,
  dengan alasan non-kosong dan batas rasio. Daftar "overlay_exceptions" di
  dalam dump yang diaudit diabaikan dan dilaporkan: pihak yang diaudit tidak
  boleh memberi dirinya sendiri pengecualian.
- Jarak antar layar mana pun di halaman: celah mendatar minimal 80 px dan
  menurun minimal 120 px. Dihitung di dua sumbu, jadi susunan bertangga,
  sudut yang bersentuhan, dan layar beda parent ikut tertangkap. Sepasang
  layar melanggar bila celah sumbu x di bawah 80 DAN celah sumbu y di bawah
  120 (celah negatif = tumpang pada sumbu itu).
- Section: tidak boleh saling menimpa; celah antar section minimal 240 px
  (aturan dua sumbu yang sama).
- Layar dan overlay wajib sepenuhnya di dalam section; bila punya section
  leluhur, wajib di dalam kotak section leluhur itu.
- FRAME tanpa role dan tanpa nama pola layar di tingkat halaman atau di
  dalam section adalah pelanggaran "frame-tanpa-peran" (tidak boleh ada
  frame yang lolos dari cakupan karena tidak dikenali).
- Nama layar ganda pada jalur yang sama adalah pelanggaran "nama-ganda".
- Cakupan: "expected" WAJIB ada di dump (screens bilangan bulat >= 1, dan
  flows bila ada), jumlah layar nyata (termasuk yang tersembunyi) wajib sama.
  Nol layar tidak pernah lolos.

Kode keluar: 0 LOLOS, 1 GAGAL (pelanggaran geometri), 2 KESALAHAN (skema
asing, dump kosong, geometri tak terbaca, expected hilang atau tidak cocok,
nol layar, berkas pengecualian tidak sah).

Pemakaian:
  python3 tools/census.py dump.json [--pengecualian pengecualian.json] [--keluar hasil.json]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dumplib as L  # noqa: E402

GAP_H = 80
GAP_V = 120
GAP_SECTION = 240


def overlap_area(a, b):
    ax1, ay1, ax2, ay2 = L.box(a)
    bx1, by1, bx2, by2 = L.box(b)
    w = min(ax2, bx2) - max(ax1, bx1)
    h = min(ay2, by2) - max(ay1, by1)
    if w <= 0 or h <= 0:
        return 0
    return w * h


def clearance(a, b):
    """Celah per sumbu; negatif berarti tumpang pada sumbu itu."""
    ax1, ay1, ax2, ay2 = L.box(a)
    bx1, by1, bx2, by2 = L.box(b)
    sx = max(bx1 - ax2, ax1 - bx2)
    sy = max(by1 - ay2, ay1 - by2)
    return sx, sy


def gap_violation(a, b, min_h, min_v):
    """Kembalikan (jenis, celah) bila pasangan tidak tumpang tetapi terlalu
    dekat di kedua sumbu. Tumpang ditangani oleh pemeriksa irisan."""
    sx, sy = clearance(a, b)
    if sx < 0 and sy < 0:
        return None
    if sx < min_h and sy < min_v:
        if sy < 0:
            return ("jarak-mendatar", sx)
        if sx < 0:
            return ("jarak-menurun", sy)
        return ("jarak-diagonal", min(sx, sy))
    return None


def inside(inner, outer):
    ix1, iy1, ix2, iy2 = L.box(inner)
    ox1, oy1, ox2, oy2 = L.box(outer)
    return ix1 >= ox1 and iy1 >= oy1 and ix2 <= ox2 and iy2 <= oy2


def err(alasan):
    print(json.dumps({"putusan": "KESALAHAN", "alasan": alasan}, ensure_ascii=False))
    return 2


def load_exceptions(path, nodes_by_name):
    """Baca dan validasi berkas pengecualian. Mengembalikan (peta, kesalahan,
    daftar pasangan yang tidak berlaku pada dump ini). Pasangan yang node-nya
    tidak ada di dump ini (mis. dump sebelum) dilewati dan dicatat; itu gagal
    tertutup: tanpa pengecualian, irisan tetap pelanggaran."""
    if not path:
        return {}, None, []
    try:
        doc = L.load_json(path)
    except Exception as e:  # noqa: BLE001
        return None, f"berkas pengecualian tidak terbaca: {e}", []
    items = doc.get("irisan") if isinstance(doc, dict) else None
    if not isinstance(items, list):
        return None, "berkas pengecualian wajib objek dengan daftar 'irisan'", []
    pairs = {}
    skipped = []
    for i, e in enumerate(items):
        if not isinstance(e, dict):
            return None, f"pengecualian #{i}: bukan objek", []
        a, b = e.get("a"), e.get("b")
        alasan = e.get("alasan")
        ratio = e.get("max_overlap_ratio")
        if not (isinstance(a, str) and a and isinstance(b, str) and b):
            return None, f"pengecualian #{i}: a dan b wajib nama non-kosong", []
        if not (isinstance(alasan, str) and alasan.strip()):
            return None, f"pengecualian #{i}: alasan wajib non-kosong", []
        if not (isinstance(ratio, (int, float)) and 0 < ratio <= 1):
            return None, f"pengecualian #{i}: max_overlap_ratio wajib di (0, 1]", []
        na, nb = nodes_by_name.get(a), nodes_by_name.get(b)
        if na is None or nb is None:
            skipped.append({"a": a, "b": b, "alasan": "node tidak ada di dump ini"})
            continue
        if "overlay" not in (na.get("role"), nb.get("role")):
            return None, (f"pengecualian #{i}: tidak sah, salah satu pasangan "
                          f"wajib ber-role overlay ({a} / {b})"), []
        pairs[frozenset((a, b))] = e
    return pairs, None, skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump")
    ap.add_argument("--pengecualian")
    ap.add_argument("--keluar")
    args = ap.parse_args()

    try:
        doc = L.load_json(args.dump)
    except Exception as e:  # noqa: BLE001
        return err(f"tidak bisa dibaca: {e}")
    if not isinstance(doc, dict) or doc.get("format") != L.FORMAT or not doc.get("nodes"):
        return err("skema asing atau dump kosong; sensus tidak dijalankan")

    nodes = doc["nodes"]
    index = L.by_id(doc)
    for n in nodes:
        if L.is_screen(n) or n.get("type") == "SECTION" or n.get("role") == "overlay":
            for k in ("x", "y", "width", "height"):
                if not isinstance(n.get(k), (int, float)) or isinstance(n.get(k), bool):
                    return err(f"geometri wajib tak terbaca pada node {n.get('name')}")

    screens = [n for n in nodes if L.is_screen(n)]
    hidden = [n for n in screens if n.get("visible", True) is False]
    overlays = [n for n in nodes if n.get("role") == "overlay"]
    sections = [n for n in nodes if n.get("type") == "SECTION"]

    expected = doc.get("expected")
    if not isinstance(expected, dict) or not isinstance(expected.get("screens"), int) \
            or isinstance(expected.get("screens"), bool) or expected["screens"] < 1:
        return err("expected wajib ada: objek dengan screens bilangan bulat >= 1 "
                   "(cakupan tidak boleh kosong atau tak terkunci)")
    if not screens:
        return err("nol layar terbaca; sensus cakupan nol tidak sah")
    if expected["screens"] != len(screens):
        return err(f"cakupan tidak cocok: dapat {len(screens)} layar, harapan {expected['screens']}")
    flows_expected = expected.get("flows")
    if flows_expected is not None:
        got = {}
        for s in screens:
            sec = L.nearest_section(s, index)
            got[sec["name"] if sec else "LUAR-SECTION"] = got.get(
                sec["name"] if sec else "LUAR-SECTION", 0) + 1
        for flow, want in flows_expected.items():
            if got.get(flow, 0) != want:
                return err(f"cakupan alur tidak cocok: {flow} dapat {got.get(flow, 0)}, harapan {want}")

    nodes_by_name = {}
    for n in screens + overlays:
        nodes_by_name.setdefault(n["name"], n)
    pairs, e, skipped_exc = load_exceptions(args.pengecualian, nodes_by_name)
    if e:
        return err(e)
    ignored = len(doc.get("overlay_exceptions") or [])

    violations = []
    applied = []

    # Irisan: semua pasangan layar dan overlay, lintas section, termasuk tersembunyi.
    pool = screens + overlays
    for i in range(len(pool)):
        for j in range(i + 1, len(pool)):
            a, b = pool[i], pool[j]
            area = overlap_area(a, b)
            if area <= 0:
                continue
            exc = pairs.get(frozenset((a["name"], b["name"])))
            smaller = min(a["width"] * a["height"], b["width"] * b["height"])
            ratio = area / smaller if smaller else 0
            if exc and ratio <= exc["max_overlap_ratio"]:
                applied.append({"a": a["name"], "b": b["name"],
                                "alasan": exc["alasan"], "rasio": round(ratio, 3)})
            else:
                v = {"jenis": "irisan", "a": a["name"], "b": b["name"],
                     "luas_px2": area, "rasio_terhadap_yang_kecil": round(ratio, 3)}
                if a.get("visible", True) is False or b.get("visible", True) is False:
                    v["catatan"] = "salah satu layar visible:false; tersembunyi tidak membebaskan"
                violations.append(v)

    # Jarak antar layar mana pun (dua sumbu, lintas parent dan section).
    for i in range(len(screens)):
        for j in range(i + 1, len(screens)):
            r = gap_violation(screens[i], screens[j], GAP_H, GAP_V)
            if r:
                violations.append({"jenis": r[0], "a": screens[i]["name"],
                                   "b": screens[j]["name"], "jarak_px": r[1],
                                   "minimum_px": GAP_H if r[0] == "jarak-mendatar"
                                   else GAP_V if r[0] == "jarak-menurun" else "mendatar 80 atau menurun 120"})

    # Section: irisan dan jarak.
    for i in range(len(sections)):
        for j in range(i + 1, len(sections)):
            a, b = sections[i], sections[j]
            if a.get("parent") != b.get("parent"):
                continue
            if overlap_area(a, b) > 0:
                violations.append({"jenis": "irisan-section", "a": a["name"], "b": b["name"],
                                   "luas_px2": overlap_area(a, b)})
                continue
            r = gap_violation(a, b, GAP_SECTION, GAP_SECTION)
            if r:
                violations.append({"jenis": "jarak-section", "a": a["name"], "b": b["name"],
                                   "jarak_px": r[1], "minimum_px": GAP_SECTION})

    # Layar dan overlay wajib di dalam section (dan di dalam section leluhurnya).
    for s in screens + overlays:
        anc = L.nearest_section(s, index)
        in_any = any(inside(s, sec) for sec in sections)
        if not in_any:
            violations.append({"jenis": "di-luar-section", "a": s["name"], "b": None,
                               "peran": s.get("role", "screen"),
                               "detail": "tidak sepenuhnya di dalam section mana pun"})
        elif anc is not None and not inside(s, anc):
            violations.append({"jenis": "keluar-dari-section-induk", "a": s["name"],
                               "b": anc["name"], "peran": s.get("role", "screen"),
                               "detail": "tidak sepenuhnya di dalam section leluhurnya"})
        elif anc is None and s.get("role") == "overlay":
            violations.append({"jenis": "overlay-tanpa-section", "a": s["name"], "b": None,
                               "detail": "overlay tidak punya section leluhur"})

    # Frame yang lolos dari cakupan: bukan layar, tanpa role, di halaman atau section.
    for n in nodes:
        if n.get("type") != "FRAME" or n.get("role") or L.is_screen(n):
            continue
        parent = index.get(n.get("parent"))
        if parent is None or parent.get("type") in ("PAGE", "SECTION"):
            violations.append({"jenis": "frame-tanpa-peran", "a": n["name"], "b": None,
                               "detail": "FRAME tanpa role dan bukan pola layar; beri role atau perbaiki nama"})

    # Nama layar ganda pada jalur yang sama.
    _, dupes = L.identity(doc)
    screen_keys = set()
    for s in screens:
        chain = [a["name"] for a in L.ancestors(s, index)]
        screen_keys.add(" > ".join(reversed(chain)) + " > " + s["name"])
    for k in sorted(set(d for d in dupes if d in screen_keys)):
        violations.append({"jenis": "nama-ganda", "a": k, "b": None,
                           "detail": "dua layar dengan jalur dan nama sama; identitas tidak unik"})

    result = {
        "alat": "tools/census.py",
        "halaman": (doc.get("page") or {}).get("name"),
        "cakupan": {"layar": len(screens), "layar_tersembunyi_termasuk": len(hidden),
                    "section": len(sections), "overlay": len(overlays)},
        "pengecualian_terpakai": applied,
        "pengecualian_dalam_dump_diabaikan": ignored,
        "pengecualian_tidak_berlaku_di_dump_ini": skipped_exc,
        "pelanggaran": violations,
        "putusan": "LOLOS" if not violations else "GAGAL",
    }
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.keluar:
        Path(args.keluar).write_text(text + "\n", encoding="utf-8")
    return 0 if not violations else 1


if __name__ == "__main__":
    sys.exit(main())
