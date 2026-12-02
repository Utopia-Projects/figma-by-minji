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

Atomik: berkas keluar dan cadangan ditulis lebih dulu ke berkas sementara,
diverifikasi dari disk, lalu dipublikasikan dengan os.replace hanya bila
semua verifikasi lulus. Kegagalan di tahap mana pun (rencana tidak sah, op
tak dikenal, target hilang, verifikasi gagal, konektor menembus layar)
tidak meninggalkan berkas keluar, cadangan, atau sisa sementara, dan tidak
menyentuh berkas keluar yang sudah ada sebelumnya. Rencana yang tidak sah
menghasilkan kesalahan JSON bersih, bukan traceback.

Op yang dikenal: "pindah" (target, ke {x, y}) dan "rute-ulang" (target,
titik [[x, y], ...]). Selain itu ditolak di fase validasi.

Kode keluar: 0 berhasil, 1 validasi atau verifikasi gagal (tidak ada berkas
yang ditulis), 2 skema asing atau berkas tidak terbaca.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dumplib as L  # noqa: E402

FORMAT = L.FORMAT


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


class PlanError(Exception):
    pass


def read_plan(path):
    ops = []
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError as e:
        raise PlanError([{"alasan": f"rencana tidak terbaca: {e}"}])
    errors = []
    for n, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        try:
            op = json.loads(line)
        except ValueError as e:
            errors.append({"baris": n, "alasan": f"JSON tidak sah: {e}"})
            continue
        ops.append((n, op))
    if errors:
        raise PlanError(errors)
    return ops


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_shape(ops):
    """Validasi bentuk tiap op sebelum menyentuh dump. Mengembalikan daftar kesalahan."""
    errors = []
    for n, op in ops:
        if not isinstance(op, dict):
            errors.append({"baris": n, "alasan": "op bukan objek"})
            continue
        kind = op.get("op")
        t = op.get("target")
        if kind not in ("pindah", "rute-ulang"):
            errors.append({"baris": n, "alasan": f"op tak dikenal: {kind!r} (dikenal: pindah, rute-ulang)"})
            continue
        if not (isinstance(t, dict) and isinstance(t.get("nama"), str) and isinstance(t.get("induk"), str)):
            errors.append({"baris": n, "alasan": "target wajib {induk, nama} bertipe string"})
            continue
        if kind == "pindah":
            ke = op.get("ke")
            if not (isinstance(ke, dict) and is_num(ke.get("x")) and is_num(ke.get("y"))):
                errors.append({"baris": n, "alasan": "pindah butuh ke {x, y} numerik"})
        else:
            pts = op.get("titik")
            if not (isinstance(pts, list) and len(pts) >= 2 and all(
                    isinstance(p, list) and len(p) == 2 and all(is_num(c) for c in p) for p in pts)):
                errors.append({"baris": n, "alasan": "rute-ulang butuh titik [[x, y], ...] minimal 2 titik"})
    return errors


def validate(doc, ops):
    errors = check_shape(ops)
    if errors:
        return [], errors
    resolved = []
    for n, op in ops:
        t = op["target"]
        hits = find_scoped(doc, t["nama"], t["induk"])
        if len(hits) != 1:
            errors.append({"baris": n, "target": t, "alasan": f"ditemukan {len(hits)} node, wajib tepat 1"})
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
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"hasil": "KESALAHAN", "alasan": str(e)}))
        return 2
    try:
        ops = read_plan(args.rencana)
    except PlanError as e:
        print(json.dumps({"hasil": "GAGAL", "fase": "rencanakan", "kesalahan": e.args[0]},
                         ensure_ascii=False))
        return 1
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
        else:
            lines.append({"op": "rute-ulang", "identitas": op["target"],
                          "id_saat_ini": node["id"],
                          "dari_titik": node.get("points"), "ke_titik": op["titik"]})
    text = "\n".join(json.dumps(l, ensure_ascii=False) for l in lines)
    print(text)
    if args.keluar:
        Path(args.keluar).write_text(text + "\n", encoding="utf-8")
    return 0


def gagal(fase, kesalahan, extra=None):
    out = {"hasil": "GAGAL", "fase": fase, "kesalahan": kesalahan, "berkas_keluar_ditulis": False}
    if extra:
        out.update(extra)
    print(json.dumps(out, ensure_ascii=False))
    return 1


def cmd_terapkan(args):
    try:
        raw = open(args.dump, "rb").read()
        doc = json.loads(raw.decode("utf-8"))
        if doc.get("format") != FORMAT or not doc.get("nodes"):
            raise ValueError("skema asing")
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"hasil": "KESALAHAN", "alasan": str(e)}))
        return 2
    try:
        ops = read_plan(args.rencana)
    except PlanError as e:
        return gagal("validasi", e.args[0])
    resolved, errors = validate(doc, ops)
    if errors:
        return gagal("validasi", errors)

    interior_before = {n["name"]: n.get("anak") for _, n in resolved
                       if n.get("role") == "screen"}
    for op, node in resolved:
        if op["op"] == "pindah":
            node["x"], node["y"] = op["ke"]["x"], op["ke"]["y"]
        else:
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

    # Tulis ke berkas sementara, verifikasi dari disk, baru publikasikan.
    out_path = Path(args.keluar)
    bak_path = Path(args.keluar + ".bak.json")
    tmp_out = out_path.with_name(out_path.name + ".tmp")
    tmp_bak = bak_path.with_name(bak_path.name + ".tmp")
    try:
        tmp_bak.write_bytes(raw)
        tmp_out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

        ulang = load_dump(str(tmp_out))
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
        # Hanya target yang boleh berubah: semua node lain (geometri, anak,
        # titik) dibandingkan dengan dump asal by jalur nama.
        orig_map, _ = L.identity(json.loads(raw.decode("utf-8")))
        new_map, _ = L.identity(ulang)
        target_keys = set()
        for op, _n in resolved:
            for k, nd in new_map.items():
                if nd.get("name") == op["target"]["nama"] and op["target"]["induk"] in k:
                    target_keys.add(k)
        stray = []
        for k in sorted(set(orig_map) | set(new_map)):
            if k not in orig_map or k not in new_map:
                stray.append({"node": k, "alasan": "hilang atau baru"})
                continue
            if k in target_keys:
                continue
            f = ("x", "y", "width", "height", "points", "anak")
            if any(orig_map[k].get(x) != new_map[k].get(x) for x in f):
                stray.append({"node": k, "alasan": "berubah di luar target"})
        if stray:
            ok = False
            log.append({"terverifikasi": False, "alasan": "efek samping", "node_berubah": stray})
        bad = connector_violations(ulang)
        if bad:
            ok = False
        if not ok:
            return gagal("verifikasi", log, {"konektor_menembus": bad})
        os.replace(tmp_bak, bak_path)
        os.replace(tmp_out, out_path)
    except Exception as e:  # noqa: BLE001
        return gagal("tulis", [{"alasan": f"{type(e).__name__}: {e}"}])
    finally:
        for tmp in (tmp_out, tmp_bak):
            try:
                if tmp.exists():
                    tmp.unlink()
            except OSError:
                pass
    for line in log:
        print(json.dumps(line, ensure_ascii=False))
    print(json.dumps({"hasil": "TERAPKAN OK", "konektor_menembus": bad,
                      "cadangan": str(bak_path)}, ensure_ascii=False))
    return 0


def cmd_pulihkan(args):
    try:
        data = open(args.cadangan, "rb").read()
    except OSError as e:
        print(json.dumps({"hasil": "GAGAL", "alasan": f"cadangan tidak terbaca: {e}"}))
        return 1
    tmp = Path(args.keluar + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, args.keluar)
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
