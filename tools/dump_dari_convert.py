#!/usr/bin/env python3
"""Pembangkit dump: JSON hasil `figcraft-cli convert x.fig x.json` menjadi
dump skema figcraft-node-dump/1 yang dibaca census, token_audit, cta_check,
mover, dan gate.

Kenapa pembangkit, bukan alat yang membaca JSON convert langsung: JSON
convert adalah pohon FigCraft (transform relatif per induk, tanpa konsep
role, cakupan, atau observasi spacing). Semua alat di repo ini memutuskan
atas satu skema datar berkoordinat absolut halaman. Aturan penurunan ada di
satu tempat (berkas ini), bisa diuji, dan dicantumkan di
docs/konversi-fig-ke-json.md. Alat ukur tidak perlu tahu bentuk internal
FigCraft yang bisa berubah antar versi.

Aturan penurunan (deterministik):
- x, y, width, height: kotak batas absolut halaman. Transform affine
  [a, b, c, d, tx, ty] tiap node dikomposisi sepanjang rantai induk;
  node tanpa transform dianggap identitas. Bila ada rotasi, kotak yang
  dicatat adalah bounding box dan node diberi "rotasi": true.
- Node yang dibawa: halaman, anak langsung halaman, dan anak langsung tiap
  section. Isi layar tidak dibawa sebagai node, hanya diringkas di "anak".
- role: SECTION -> section. FRAME bernama COVER* -> cover; FLOW MAP* ->
  flowmap; GARIS - Legenda* -> legend. GROUP bernama GARIS* ->
  connector-group. FRAME bernama pola layar kanonis (regex di
  tools/dumplib.py) di dalam section -> screen. FRAME lain tidak diberi
  role (census melaporkannya sebagai frame-tanpa-peran, tidak disembunyikan).
- visible: dari field visible node (default true).
- children_count: jumlah anak langsung.
- anak: ringkasan anak langsung layar (nama, tipe, x, y, w, h relatif ke
  layar; untuk teks: teks_len dan teks_sha8 dari characters, supaya isi
  berubah tertangkap tanpa menyalin teks antarmuka ke repo).
- cta/ctas: instance komponen yang main-nya bernama "Button / Primary" atau
  "Button / Secondary" (varian Disabled ikut), ukuran = ukuran instance.
  CTA bertipe CUSTOM tidak bisa diturunkan dari data ini dan tidak
  dibangkitkan (batas).
- observasi_spacing: untuk tiap frame ber-auto-layout di dalam layar:
  properti gap (konteks "grup", path = layar > ... > frame). Padding dan
  konteks kartu tidak diturunkan (batas): pemetaan token produk belum ada.
- expected: dari --ekspektasi (berkas kunci yang dipegang manusia) bila
  diberikan; bila tidak, diturunkan dari berkas itu sendiri dan dicatat di
  "meta.ekspektasi_sumber" sebagai "turunan" (kunci yang tautologis, hanya
  layak untuk membuat baseline pertama).
- Konektor (anak grup GARIS) tidak dibawa; uji rute konektor di mover tidak
  berlaku untuk dump nyata (batas).

Kode keluar: 0 berhasil, 2 masukan tidak sah (format, halaman tak ada).

Pemakaian:
  python3 tools/dump_dari_convert.py kerja.json --halaman 01_Flows --keluar dump.json
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dumplib as L  # noqa: E402

BUTTON_RE = re.compile(r"^Button\s*/\s*(Primary|Secondary)", re.I)
IDENT = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
EM_DASH = chr(0x2014)


def compose(parent, child):
    """Matriks parent (lokal ke dunia) dikali child (lokal ke parent)."""
    a1, b1, c1, d1, e1, f1 = parent
    a2, b2, c2, d2, e2, f2 = child
    return [a1 * a2 + c1 * b2, b1 * a2 + d1 * b2,
            a1 * c2 + c1 * d2, b1 * c2 + d1 * d2,
            a1 * e2 + c1 * f2 + e1, b1 * e2 + d1 * f2 + f1]


def bbox(m, w, h):
    pts = [(0, 0), (w, 0), (0, h), (w, h)]
    xs, ys = [], []
    for x, y in pts:
        xs.append(m[0] * x + m[2] * y + m[4])
        ys.append(m[1] * x + m[3] * y + m[5])
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def r(v):
    v = round(float(v), 3)
    return int(v) if v == int(v) else v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("convert_json")
    ap.add_argument("--halaman", default="01_Flows")
    ap.add_argument("--ekspektasi")
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--sumber", default="",
                    help="catatan asal: perintah dan versi figcraft-cli yang dipakai")
    ap.add_argument("--bersihkan-emdash", action="store_true",
                    help="ganti U+2014 pada nama node dengan ' - ' (aturan teks repo)")
    args = ap.parse_args()

    raw = Path(args.convert_json).read_bytes()
    try:
        d = json.loads(raw.decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"putusan": "KESALAHAN", "alasan": f"JSON tidak terbaca: {e}"}))
        return 2
    if d.get("format") != "figcraft" or not isinstance(d.get("nodes"), dict):
        print(json.dumps({"putusan": "KESALAHAN",
                          "alasan": "bukan keluaran figcraft-cli convert (format figcraft)"}))
        return 2
    N = {int(k): v for k, v in d["nodes"].items()}
    page = next((N[p] for p in d.get("pages", []) if p in N and N[p].get("name") == args.halaman), None)
    if page is None:
        print(json.dumps({"putusan": "KESALAHAN",
                          "alasan": f"halaman {args.halaman} tidak ada",
                          "halaman_ada": [N[p].get("name") for p in d.get("pages", []) if p in N]}))
        return 2

    def nm(n):
        s = n.get("name", "")
        return s.replace(EM_DASH, " - ") if args.bersihkan_emdash else s

    abs_cache = {}

    def world(i):
        if i in abs_cache:
            return abs_cache[i]
        n = N[i]
        p = n.get("parent")
        base = world(p) if p in N and N[p].get("type") != "page" else IDENT
        abs_cache[i] = compose(base, n.get("transform") or IDENT)
        return abs_cache[i]

    def node_rec(i, parent_sid, role=None, extra=None):
        n = N[i]
        x, y, w, h = bbox(world(i), n.get("width", 0.0), n.get("height", 0.0))
        rec = {"id": str(i), "name": nm(n), "type": n["type"].upper(),
               "parent": parent_sid, "x": r(x), "y": r(y), "width": r(w), "height": r(h)}
        if role:
            rec["role"] = role
        if n.get("visible") is False:
            rec["visible"] = False
        m = world(i)
        if abs(m[1]) > 1e-9 or abs(m[2]) > 1e-9:
            rec["rotasi"] = True
        if extra:
            rec.update(extra)
        return rec

    def child_summary(screen_id):
        sx, sy, _, _ = bbox(world(screen_id), 0, 0)
        out = []
        for c in N[screen_id].get("children", []):
            cn = N[c]
            x, y, w, h = bbox(world(c), cn.get("width", 0.0), cn.get("height", 0.0))
            e = {"nama": nm(cn), "tipe": cn["type"], "x": r(x - sx), "y": r(y - sy),
                 "w": r(w), "h": r(h)}
            if cn["type"] == "text":
                chars = cn.get("characters", "") or ""
                e["teks_len"] = len(chars)
                e["teks_sha8"] = hashlib.sha256(chars.encode("utf-8")).hexdigest()[:8]
            out.append(e)
        return out

    def descendants(i):
        for c in N[i].get("children", []):
            yield c
            for x in descendants(c):
                yield x

    def ctas_of(screen_id):
        out = []
        for c in descendants(screen_id):
            cn = N[c]
            comp = cn.get("component")
            if comp in N:
                m = BUTTON_RE.match(N[comp].get("name", ""))
                if m:
                    _, _, w, h = bbox(world(c), cn.get("width", 0.0), cn.get("height", 0.0))
                    out.append({"kind": m.group(1).capitalize(), "w": r(w), "h": r(h)})
        return out

    def observasi_of(screen_id, screen_name):
        out = []

        def walk(i, path):
            for c in N[i].get("children", []):
                cn = N[c]
                p = path + [nm(cn)]
                lay = cn.get("layout")
                if lay and lay.get("mode") in ("horizontal", "vertical") \
                        and isinstance(lay.get("gap"), (int, float)):
                    out.append({"path": " > ".join(p), "konteks": "grup", "properti": "gap",
                                "nilai": r(lay["gap"]), "unit": "px"})
                walk(c, p)
        walk(screen_id, [screen_name])
        return out

    nodes = [{"id": str(page["id"]), "name": nm(page), "type": "PAGE",
              "x": 0, "y": 0, "width": 0, "height": 0}]
    pid = str(page["id"])
    observasi = []
    skipped = {}
    for c in page.get("children", []):
        n = N[c]
        t = n["type"]
        name = nm(n)
        if t == "section":
            nodes.append(node_rec(c, pid, "section"))
            for sc in n.get("children", []):
                cn = N[sc]
                if cn["type"] == "frame":
                    if L.SCREEN_RE.match(nm(cn)):
                        cl = ctas_of(sc)
                        extra = {"children_count": len(cn.get("children", [])),
                                 "anak": child_summary(sc)}
                        if cl:
                            extra["cta"] = cl[0]
                            extra["ctas"] = cl
                        nodes.append(node_rec(sc, str(c), "screen", extra))
                        observasi.extend(observasi_of(sc, nm(cn)))
                    else:
                        nodes.append(node_rec(sc, str(c)))
                else:
                    skipped[cn["type"]] = skipped.get(cn["type"], 0) + 1
        elif t == "frame":
            role = None
            if name.startswith("COVER"):
                role = "cover"
            elif name.startswith("FLOW MAP"):
                role = "flowmap"
            elif name.startswith("GARIS - Legenda"):
                role = "legend"
            nodes.append(node_rec(c, pid, role))
        elif t == "group":
            nodes.append(node_rec(c, pid, "connector-group" if name.startswith("GARIS") else None))
        else:
            skipped[t] = skipped.get(t, 0) + 1

    screens = [n for n in nodes if n.get("role") == "screen"]
    flows = {}
    for s in screens:
        sec = next(n for n in nodes if n["id"] == s["parent"])
        flows[sec["name"]] = flows.get(sec["name"], 0) + 1
    if args.ekspektasi:
        expected = json.loads(Path(args.ekspektasi).read_text(encoding="utf-8"))
        src = f"berkas kunci {Path(args.ekspektasi).name}"
    else:
        expected = {"screens": len(screens), "flows": flows}
        src = "turunan"

    doc = {
        "format": L.FORMAT,
        "page": {"id": pid, "name": nm(page)},
        "expected": expected,
        "observasi_spacing": observasi,
        "nodes": nodes,
        "meta": {
            "pembangkit": "tools/dump_dari_convert.py",
            "sha256_masukan": hashlib.sha256(raw).hexdigest(),
            "nama_berkas_masukan": Path(args.convert_json).name,
            "sumber": args.sumber,
            "ekspektasi_sumber": src,
            "dilewati_tipe": skipped,
            "batas": ["konektor tidak dibawa", "CTA CUSTOM tidak diturunkan",
                      "observasi hanya gap auto-layout (konteks grup)"],
        },
    }
    if args.bersihkan_emdash:
        doc["meta"]["emdash_diganti"] = True
    Path(args.keluar).write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"hasil": "OK", "halaman": doc["page"]["name"], "node_dump": len(nodes),
                      "layar": len(screens), "alur": flows, "observasi": len(observasi),
                      "ekspektasi_sumber": src, "dilewati": skipped}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
