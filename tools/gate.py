#!/usr/bin/env python3
"""Satu gerbang rilis: cakupan, geometri, token, CTA, diff, render, putusan.

Menutup temuan roast 6 dan sebagian 7. Sebelumnya syarat lulus tersebar di
SKILL.md bagian 5 dan 8 dengan frasa ambigu dan tanpa cara memilih tiga
frame terpadat. Gerbang ini yang memutuskan, dan keputusannya bisa
diulang siapa pun:

Putusan LOLOS hanya bila, pada dump SESUDAH:
- census.py: LOLOS (cakupan cocok, nol irisan di luar pengecualian bernama,
  jarak minimum terpenuhi, tidak ada frame liar).
- token_audit.py: LOLOS (nol deviasi, nol temuan terbuka).
- cta_check.py: LOLOS (cakupan nama cocok, nol deviasi CTA).
Hasil dump SEBELUM ikut dihitung dan disimpan supaya delta terlihat.

Paket bukti yang ditulis ke folder keluar:
- manifest.json: sha256 semua masukan, versi dan sha256 alat, id bangun
  (sha256 gabungan masukan), hasil tiap cek, dan putusan. Semua artefak
  terikat ke id bangun yang sama.
- sensus-sebelum.json, sensus-sesudah.json, token-sebelum.json,
  token-sesudah.json, cta-sesudah.json.
- diff-per-node.json: perubahan posisi, ukuran, dan rute konektor per node,
  diidentifikasi by jalur nama leluhur + nama (bukan id; id berubah saat
  ekspor).
- render/sebelum-<frame>.svg dan render/sesudah-<frame>.svg buat tiga frame
  terpadat. Kepadatan diukur dari children_count pada dump; alasan
  pemilihan dicatat di manifest. Render adalah gambar kotak anak dari data
  dump dengan skala tetap 0.45 dan tanpa font eksternal, jadi delta yang
  terlihat murni delta data, bukan delta font.
- putusan.md: ringkasan manusia.

Publikasi bersyarat hash: bila folder keluar sudah berisi manifest.json
dengan id bangun berbeda, gerbang menolak menimpa (keluar 1) kecuali
--paksa diberikan. Ini pasangan aturan SKILL.md bagian 7: menimpa berkas
kanonis hanya bila hash kanonis belum berubah dari yang diverifikasi.

Kode keluar: 0 LOLOS, 1 GAGAL atau konflik publikasi, 2 kesalahan masukan.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
SCALE = 0.45


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return sha256_bytes(Path(p).read_bytes())


def run_tool(script, *args):
    proc = subprocess.run([sys.executable, str(HERE / script), *args],
                          capture_output=True, text=True)
    try:
        payload = json.loads(proc.stdout)
    except Exception:
        payload = {"mentah": proc.stdout, "galat": proc.stderr}
    return proc.returncode, payload


def identity(doc):
    by_id = {n["id"]: n for n in doc["nodes"]}
    out = {}
    for n in doc["nodes"]:
        chain = []
        p = by_id.get(n.get("parent"))
        while p is not None:
            chain.append(p["name"])
            p = by_id.get(p.get("parent"))
        key = " > ".join(reversed(chain)) + " > " + n["name"]
        out[key] = n
    return out


def diff_docs(before, after):
    a, b = identity(before), identity(after)
    changes = []
    for key in sorted(set(a) | set(b)):
        if key not in a:
            changes.append({"node": key, "jenis": "baru"})
            continue
        if key not in b:
            changes.append({"node": key, "jenis": "hilang"})
            continue
        na, nb = a[key], b[key]
        delta = {}
        for f in ("x", "y", "width", "height"):
            if na.get(f) != nb.get(f):
                delta[f] = [na.get(f), nb.get(f)]
        if na.get("points") != nb.get("points"):
            delta["points"] = [na.get("points"), nb.get("points")]
        if delta:
            changes.append({"node": key, "jenis": "berubah", "delta": delta})
    return changes


def render_svg(screen, path):
    w = int(screen["width"] * SCALE)
    h = int(screen["height"] * SCALE)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
             f'viewBox="0 0 {screen["width"]} {screen["height"]}">',
             f'<rect x="0" y="0" width="{screen["width"]}" height="{screen["height"]}" '
             f'fill="#10201a" stroke="#b5c8bd" stroke-width="3"/>',
             f'<text x="12" y="26" font-family="monospace" font-size="15" '
             f'fill="#e8f2ec">{escape(screen["name"])}</text>']
    for child in screen.get("anak") or []:
        parts.append(
            f'<rect x="{child["x"]}" y="{child["y"]}" width="{child["w"]}" '
            f'height="{child["h"]}" fill="#253d32" stroke="#7fa58c" stroke-width="1.5"/>')
        parts.append(
            f'<text x="{child["x"] + 6}" y="{child["y"] + 18}" font-family="monospace" '
            f'font-size="12" fill="#cfe3d6">{escape(child["nama"])}</text>')
    parts.append("</svg>")
    Path(path).write_text("\n".join(parts) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sebelum", required=True)
    ap.add_argument("--sesudah", required=True)
    ap.add_argument("--token", required=True)
    ap.add_argument("--pemetaan", required=True)
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--paksa", action="store_true")
    args = ap.parse_args()

    outdir = Path(args.keluar)
    inputs = {"sebelum": args.sebelum, "sesudah": args.sesudah,
              "token": args.token, "pemetaan": args.pemetaan}
    try:
        hashes = {k: sha256_file(v) for k, v in inputs.items()}
        before = json.loads(Path(args.sebelum).read_text(encoding="utf-8"))
        after = json.loads(Path(args.sesudah).read_text(encoding="utf-8"))
    except Exception as e:
        print(json.dumps({"putusan": "KESALAHAN", "alasan": str(e)}))
        return 2
    build_id = sha256_bytes("".join(hashes[k] for k in sorted(hashes)).encode())

    manifest_path = outdir / "manifest.json"
    if manifest_path.exists() and not args.paksa:
        old = json.loads(manifest_path.read_text(encoding="utf-8"))
        if old.get("id_bangun") != build_id:
            print(json.dumps({"putusan": "KONFLIK",
                              "alasan": "folder keluar sudah terikat ke id bangun lain; "
                                        "timpa ditolak tanpa --paksa",
                              "id_bangun_lama": old.get("id_bangun"),
                              "id_bangun_baru": build_id}, ensure_ascii=False))
            return 1

    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "render").mkdir(exist_ok=True)

    rc_cb, census_before = run_tool("census.py", args.sebelum, "--keluar",
                                    str(outdir / "sensus-sebelum.json"))
    rc_ca, census_after = run_tool("census.py", args.sesudah, "--keluar",
                                   str(outdir / "sensus-sesudah.json"))
    rc_tb, token_before = run_tool("token_audit.py", args.sebelum, "--token", args.token,
                                   "--pemetaan", args.pemetaan, "--keluar",
                                   str(outdir / "token-sebelum.json"))
    rc_ta, token_after = run_tool("token_audit.py", args.sesudah, "--token", args.token,
                                  "--pemetaan", args.pemetaan, "--keluar",
                                  str(outdir / "token-sesudah.json"))
    rc_cta, cta_after = run_tool("cta_check.py", args.sesudah, "--keluar",
                                 str(outdir / "cta-sesudah.json"))

    changes = diff_docs(before, after)
    (outdir / "diff-per-node.json").write_text(
        json.dumps(changes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    screens_after = {n["name"]: n for n in after["nodes"] if n.get("role") == "screen"}
    screens_before = {n["name"]: n for n in before["nodes"] if n.get("role") == "screen"}
    densest = sorted(screens_after.values(),
                     key=lambda n: n.get("children_count", 0), reverse=True)[:3]
    renders = []
    for s in densest:
        slug = s["name"].split("/")[0].strip().replace(" ", "-")
        entry = {"frame": s["name"], "children_count": s.get("children_count", 0),
                 "alasan": "tiga children_count terbesar pada dump sesudah",
                 "sesudah": f"render/sesudah-{slug}.svg"}
        render_svg(s, outdir / "render" / f"sesudah-{slug}.svg")
        if s["name"] in screens_before:
            render_svg(screens_before[s["name"]], outdir / "render" / f"sebelum-{slug}.svg")
            entry["sebelum"] = f"render/sebelum-{slug}.svg"
        else:
            entry["sebelum"] = None
            entry["catatan"] = "frame tidak ada di dump sebelum; render sebelum tidak dibuat"
        renders.append(entry)

    passed = (rc_ca == 0 and rc_ta == 0 and rc_cta == 0)
    manifest = {
        "id_bangun": build_id,
        "masukan_sha256": hashes,
        "alat": {"python": sys.version.split()[0],
                 "census.py": sha256_file(HERE / "census.py"),
                 "cta_check.py": sha256_file(HERE / "cta_check.py"),
                 "token_audit.py": sha256_file(HERE / "token_audit.py"),
                 "gate.py": sha256_file(HERE / "gate.py"),
                 "figcraft_cli": "tidak dijalankan di lingkungan ini; lihat docs/konversi-fig-ke-json.md"},
        "cek": {
            "sensus_sebelum": {"kode_keluar": rc_cb, "putusan": census_before.get("putusan")},
            "sensus_sesudah": {"kode_keluar": rc_ca, "putusan": census_after.get("putusan")},
            "token_sebelum": {"kode_keluar": rc_tb, "hasil": token_before.get("hasil")},
            "token_sesudah": {"kode_keluar": rc_ta, "hasil": token_after.get("hasil")},
            "cta_sesudah": {"kode_keluar": rc_cta, "hasil": cta_after.get("hasil")},
        },
        "diff_per_node": changes,
        "render_frame_terpadat": renders,
        "skala_render": SCALE,
        "putusan": "LOLOS" if passed else "GAGAL",
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                             encoding="utf-8")
    lines = [f"# Putusan gerbang", "",
             f"Id bangun: `{build_id}`", "",
             f"- Sensus sebelum: {census_before.get('putusan')} (kode {rc_cb})",
             f"- Sensus sesudah: {census_after.get('putusan')} (kode {rc_ca})",
             f"- Token sebelum: {token_before.get('hasil')} (kode {rc_tb})",
             f"- Token sesudah: {token_after.get('hasil')} (kode {rc_ta})",
             f"- CTA sesudah: {cta_after.get('hasil')} (kode {rc_cta})",
             f"- Perubahan per node: {len(changes)} entri di diff-per-node.json",
             f"- Render tiga frame terpadat: "
             + ", ".join(r['frame'] for r in renders), "",
             f"**PUTUSAN: {manifest['putusan']}**", ""]
    (outdir / "putusan.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"putusan": manifest["putusan"], "id_bangun": build_id,
                      "folder": str(outdir)}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
