#!/usr/bin/env python3
"""Verifikasi independen dump terhadap FigCraft itu sendiri.

Pembangkit (tools/dump_dari_convert.py) menghitung koordinat absolut dari
transform di JSON convert. Alat ini membuktikan hasilnya tanpa mempercayai
pembangkit: untuk tiap section dan layar di dump, ia meminta FigCraft
(`figcraft-cli run` dengan `node.get`) atas berkas .fig yang sama dan
membandingkan `absoluteBounds` bawaan FigCraft dengan x, y, width, height
di dump.

Id di dump adalah id berkas yang dikonversi; verifikasi hanya sah bila
berkas .fig yang diberikan adalah berkas yang sama dengan sumber dump
(sha256 masukan convert tercatat di dump.meta).

Kode keluar: 0 semua cocok, 1 ada selisih, 2 CLI atau berkas tidak bisa dipakai.

Pemakaian:
  python3 tools/verifikasi_dump_cli.py --cli /path/figcraft-cli --fig kerja.fig --dump dump.json
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dumplib as L  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cli", required=True)
    ap.add_argument("--fig", required=True)
    ap.add_argument("--dump", required=True)
    args = ap.parse_args()
    if not Path(args.cli).exists() or not Path(args.fig).exists():
        print(json.dumps({"hasil": "KESALAHAN", "alasan": "CLI atau berkas .fig tidak ada"}))
        return 2
    doc = L.load_json(args.dump)
    targets = [n for n in doc["nodes"] if n.get("role") in ("screen", "section", "cover", "flowmap", "legend")]
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "get.jsonl"
        script.write_text("\n".join(json.dumps({"command": "node.get", "params": {"id": int(n["id"]), "fields": ["absoluteBounds"]}})
                                    for n in targets) + "\n", encoding="utf-8")
        p = subprocess.run([args.cli, "run", str(script), "--in", args.fig],
                           capture_output=True, text=True)
    if p.returncode != 0:
        print(json.dumps({"hasil": "KESALAHAN", "alasan": "figcraft-cli run gagal", "stderr": p.stderr[-300:]}))
        return 2
    lines = [json.loads(x) for x in p.stdout.splitlines() if x.strip()]
    if len(lines) != len(targets):
        print(json.dumps({"hasil": "KESALAHAN", "alasan": f"jumlah balasan {len(lines)} != {len(targets)}"}))
        return 2
    mism = []
    for n, r in zip(targets, lines):
        if not r.get("ok"):
            mism.append({"node": n["name"], "alasan": r.get("error")})
            continue
        b = r["result"]["absoluteBounds"]
        got = (b["x"], b["y"], b["width"], b["height"])
        want = (n["x"], n["y"], n["width"], n["height"])
        if any(abs(g - w) > 0.01 for g, w in zip(got, want)):
            mism.append({"node": n["name"], "cli": got, "dump": want})
    print(json.dumps({"hasil": "COCOK" if not mism else "SELISIH", "diperiksa": len(targets),
                      "selisih": mism}, ensure_ascii=False))
    return 0 if not mism else 1


if __name__ == "__main__":
    sys.exit(main())
