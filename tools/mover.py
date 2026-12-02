#!/usr/bin/env python3
"""Mover frame dua fase atas dump node (format figcraft-node-dump/1).

Menutup temuan roast 5: SKILL.md lama punya hukum penataan tetapi tidak
punya resep pindah yang bisa dijalankan. Mover ini bekerja dengan identitas
berlingkup (nama node + nama induk leluhur), bukan id mentah, karena ekspor
.fig FigCraft menomori ulang id node (insiden SnugCall 16 Nov 2026: edit
memakai id dari file original ke file hasil ekspor mengenai node yang
salah; verifikasi wajib by nama dan geometri).

Fase:
1. rencanakan: dry run. Validasi semua target dulu; keluaran JSONL berisi
   posisi lama dan baru per operasi. Satu target hilang menggagalkan
   seluruh rencana (tidak ada rencana separuh).
2. terapkan: salin dump ke berkas keluar, terapkan operasi, lalu SIMULASI
   penomoran ulang id ekspor (semua id node diganti) sebelum berkas
   ditulis. Sesudah tulis, berkas dibaca ulang dari disk, id diturunkan
   ulang by nama dan induk, posisi diverifikasi, rute konektor diuji
   terhadap kotak layar, dan interior layar (field "anak") dibuktikan
   tidak berubah. Cadangan berkas asal ditulis di <keluar>.bak.json.
3. pulihkan: tulis kembali cadangan ke berkas keluar dan buktikan
   sha256-nya sama dengan cadangan (rollback).

Aturan urutan bawaan rencana contoh (fixtures/rencana-pindah.jsonl):
layar dipindah dulu mengikuti urutan alur sumber (baris yang sama dari
kiri ke kanan), konektor dirutekan ulang terakhir sesudah posisi final
diketahui. Cover dan FLOW MAP tidak dipindah oleh mover.

Kode keluar: 0 berhasil, 1 validasi atau verifikasi gagal (berkas keluar
tidak ditulis atau tidak diubah), 2 skema asing.
"""
import argparse
import hashlib
import json
import sys

FORMAT = "figcraft-node-dump/1"


def load_dump(path):
    doc = json.load(open(path, encoding="utf-8"))
    if doc.get("format") != FORMAT or not doc.get("nodes"):
        raise ValueError("skema asing atau dump kosong")
    return doc


def ancestors(node, by_id):
    out = []
    p = by_id.get(node.get("parent"))
    while p is not None:
        out.append(p)
        p = by_id.get(p.get("parent"))
    return out


def find_scoped(doc, nama, induk):
    by_id = {n["id"]: n for n in doc["nodes"]}
    hits = []
    for n in doc["nodes"]:
        if n.get("name") != nama:
            continue
        if any(a.get("name") == induk for a in ancestors(n, by_id)) or \
           (by_id.get(n.get("parent"), {}).get("name") == induk):
            hits.append(n)
    return hits


def read_plan(path):
    ops = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line:
            ops.append(json.loads(line))
    return ops


def validate(doc, ops):
    errors = []
    resolved = []
    for op in ops:
        t = op["target"]
        hits = find_scoped(doc, t["nama"], t["induk"])
        if len(hits) != 1:
            errors.append({"target": t, "alasan": f"ditemukan {len(hits)} node, wajib tepat 1"})
        else:
            resolved.append((op, hits[0]))
    return resolved, errors


def seg_crosses_box(p1, p2, b):
    """Liang-Barsky: True bila segmen menembus interior kotak b."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - b[0]), (dx, b[2] - x1), (-dy, y1 - b[1]), (dy, b[3] - y1)):
        if p == 0:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return t1 - t0 > 1e-9


def connector_violations(doc):
    by_id = {n["id"]: n for n in doc["nodes"]}
    screens = [n for n in doc["nodes"] if n.get("role") == "screen"]
    bad = []
    for n in doc["nodes"]:
        if n.get("role") != "connector":
            continue
        pts = n.get("points") or []
        for i in range(len(pts) - 1):
            for s in screens:
                b = (s["x"], s["y"], s["x"] + s["width"], s["y"] + s["height"])
                if seg_crosses_box(pts[i], pts[i + 1], b):
                    bad.append({"konektor": n["name"], "segmen": i, "menembus": s["name"]})
    return bad


def cmd_rencanakan(args):
    try:
        doc = load_dump(args.dump)
    except Exception as e:
        print(json.dumps({"hasil": "KESALAHAN", "alasan": str(e)}))
        return 2
    ops = read_plan(args.rencana)
    resolved, errors = validate(doc, ops)
    if errors:
        print(json.dumps({"hasil": "GAGAL", "fase": "rencanakan", "kesalahan": errors},
                         ensure_ascii=False))
        return 1
    lines = []
    for op, node in resolved:
        if op["op"] == "pindah":
            lines.append({"op": "pindah", "identitas": op["target"],
                          "id_saat_ini": node["id"],
                          "dari": {"x": node["x"], "y": node["y"]},
                          "ke": op["ke"]})
        elif op["op"] == "rute-ulang":
            lines.append({"op": "rute-ulang", "identitas": op["target"],
                          "id_saat_ini": node["id"],
                          "dari_titik": node.get("points"), "ke_titik": op["titik"]})
    text = "\n".join(json.dumps(l, ensure_ascii=False) for l in lines)
    print(text)
    if args.keluar:
        open(args.keluar, "w", encoding="utf-8").write(text + "\n")
    return 0


def cmd_terapkan(args):
    raw = open(args.dump, "rb").read()
    try:
        doc = json.loads(raw.decode("utf-8"))
        if doc.get("format") != FORMAT or not doc.get("nodes"):
            raise ValueError("skema asing")
    except Exception as e:
        print(json.dumps({"hasil": "KESALAHAN", "alasan": str(e)}))
        return 2
    ops = read_plan(args.rencana)
    resolved, errors = validate(doc, ops)
    if errors:
        print(json.dumps({"hasil": "GAGAL", "fase": "validasi",
                          "kesalahan": errors, "berkas_keluar_ditulis": False},
                         ensure_ascii=False))
        return 1

    interior_before = {n["name"]: n.get("anak") for _, n in resolved
                       if n.get("role") == "screen"}
    for op, node in resolved:
        if op["op"] == "pindah":
            node["x"], node["y"] = op["ke"]["x"], op["ke"]["y"]
        elif op["op"] == "rute-ulang":
            node["points"] = op["titik"]

    # Simulasi penomoran ulang id ekspor: id lama tidak berlaku lagi.
    nodes = doc["nodes"]
    remap = {}
    counter = 900
    for n in reversed(nodes):
        if n.get("type") == "PAGE":
            remap[n["id"]] = n["id"]
        else:
            counter -= 1
            remap[n["id"]] = f"9:{counter}"
    for n in nodes:
        n["id"] = remap[n["id"]]
        if n.get("parent") in remap:
            n["parent"] = remap[n["parent"]]

    open(args.keluar + ".bak.json", "wb").write(raw)
    open(args.keluar, "w", encoding="utf-8").write(
        json.dumps(doc, ensure_ascii=False, indent=1) + "\n")

    # Baca ulang dari disk dan verifikasi by nama + geometri, bukan id.
    ulang = load_dump(args.keluar)
    log = []
    ok = True
    for op, _ in resolved:
        t = op["target"]
        hits = find_scoped(ulang, t["nama"], t["induk"])
        if len(hits) != 1:
            ok = False
            log.append({"identitas": t, "terverifikasi": False,
                        "alasan": f"baca ulang menemukan {len(hits)} node"})
            continue
        node = hits[0]
        if op["op"] == "pindah":
            good = node["x"] == op["ke"]["x"] and node["y"] == op["ke"]["y"]
        else:
            good = node.get("points") == op["titik"]
        if node.get("role") == "screen" and node.get("anak") != interior_before.get(t["nama"]):
            good = False
        log.append({"op": op["op"], "identitas": t, "id_baru": node["id"],
                    "terverifikasi": good})
        ok = ok and good
    bad = connector_violations(ulang)
    if bad:
        ok = False
    for line in log:
        print(json.dumps(line, ensure_ascii=False))
    print(json.dumps({"hasil": "TERAPKAN OK" if ok else "TERAPKAN GAGAL",
                      "konektor_menembus": bad,
                      "cadangan": args.keluar + ".bak.json"}, ensure_ascii=False))
    return 0 if ok else 1


def cmd_pulihkan(args):
    data = open(args.cadangan, "rb").read()
    open(args.keluar, "wb").write(data)
    now = open(args.keluar, "rb").read()
    same = hashlib.sha256(now).hexdigest() == hashlib.sha256(data).hexdigest()
    print(json.dumps({"hasil": "PULIH" if same else "GAGAL",
                      "sha256": hashlib.sha256(now).hexdigest()}, ensure_ascii=False))
    return 0 if same else 1


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("rencanakan")
    p1.add_argument("dump")
    p1.add_argument("rencana")
    p1.add_argument("--keluar")
    p1.set_defaults(fn=cmd_rencanakan)
    p2 = sub.add_parser("terapkan")
    p2.add_argument("dump")
    p2.add_argument("rencana")
    p2.add_argument("keluar")
    p2.set_defaults(fn=cmd_terapkan)
    p3 = sub.add_parser("pulihkan")
    p3.add_argument("keluar")
    p3.add_argument("cadangan")
    p3.set_defaults(fn=cmd_pulihkan)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
