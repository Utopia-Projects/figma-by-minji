#!/usr/bin/env python3
"""Satu gerbang rilis: cakupan, geometri, token, CTA, lingkup, diff, render, putusan.

Putusan LOLOS hanya bila, pada dump SESUDAH:
- census.py: LOLOS (expected wajib dan cocok, nol layar tidak sah, nol irisan
  di luar pengecualian eksternal, jarak minimum dua sumbu, section tidak
  menimpa, overlay dan layar di dalam section, tidak ada frame tanpa peran).
- token_audit.py: LOLOS (observasi ada, nol deviasi, nol temuan terbuka).
- cta_check.py: LOLOS (cakupan nama cocok, nol deviasi CTA).
Dan pada pasangan sebelum/sesudah (lingkup):
- dump sebelum sah (census tidak berkode 2);
- tidak ada layar hilang atau baru tanpa catatan (--catatan);
- tidak ada perubahan interior layar (field anak: nama, tipe, geometri,
  ringkasan teks) tanpa catatan.
Memindah layar dan mengubah ukurannya tidak butuh catatan; mengubah isi
layar, menghapus, atau menambah layar butuh catatan non-kosong per layar.
Catatan yang tidak terpakai juga menggagalkan (izin basi tidak boleh
menumpuk).

Pengecualian irisan datang dari berkas terpisah (--pengecualian), bukan dari
dump; sha256-nya tercatat di manifest dan ikut id bangun.

Paket bukti yang ditulis ke folder keluar:
- manifest.json: sha256 semua masukan (termasuk pengecualian dan catatan
  bila ada), versi dan sha256 alat, id bangun (sha256 gabungan masukan),
  hasil tiap cek, lingkup, dan putusan.
- sensus-sebelum.json, sensus-sesudah.json, token-sebelum.json,
  token-sesudah.json, cta-sesudah.json.
- diff-per-node.json: perubahan posisi, ukuran, rute konektor, dan interior
  per node, by jalur nama leluhur + nama (bukan id; id berubah saat ekspor).
- render/sebelum-<frame>.svg dan render/sesudah-<frame>.svg buat tiga frame
  terpadat (children_count terbesar; skala tetap 0.45, tanpa font eksternal,
  jadi delta yang terlihat murni delta data).
- putusan.md: ringkasan manusia, termasuk alasan bila GAGAL.

Publikasi bersyarat hash: bila folder keluar sudah berisi manifest.json
dengan id bangun berbeda, gerbang menolak menimpa (keluar 1) kecuali
--paksa diberikan.

Kode keluar: 0 LOLOS, 1 GAGAL atau konflik publikasi, 2 kesalahan masukan.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dumplib as L  # noqa: E402

SCALE = 0.45
sha256_bytes = L.sha256_bytes
sha256_file = L.sha256_file


def run_tool(script, *args):
    proc = subprocess.run([sys.executable, str(HERE / script), *args],
                          capture_output=True, text=True)
    try:
        payload = json.loads(proc.stdout)
    except Exception:
        payload = {"mentah": proc.stdout, "galat": proc.stderr}
    return proc.returncode, payload


def interior_delta(a, b):
    """Bandingkan ringkasan anak dua node. Kembalikan None bila sama."""
    la, lb = a or [], b or []
    if la == lb:
        return None

    def bucket(lst):
        out = {}
        for e in lst:
            out.setdefault(e.get("nama"), []).append(json.dumps(e, sort_keys=True, ensure_ascii=False))
        return {k: sorted(v) for k, v in out.items()}
    ba, bb = bucket(la), bucket(lb)
    return {"tambah": sorted(k for k in bb if k not in ba),
            "hapus": sorted(k for k in ba if k not in bb),
            "berubah": sorted(k for k in ba if k in bb and ba[k] != bb[k]),
            "urutan_saja": bool(sorted(ba) == sorted(bb) and ba == bb)}


def diff_docs(before, after):
    a, _ = L.identity(before)
    b, _ = L.identity(after)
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
        inter = interior_delta(na.get("anak"), nb.get("anak"))
        if inter:
            delta["anak"] = inter
        if delta:
            changes.append({"node": key, "jenis": "berubah", "delta": delta})
    return changes


def load_catatan(path):
    """Validasi berkas catatan. Mengembalikan (catatan, kesalahan)."""
    empty = {"layar_dihapus": [], "layar_baru": [], "interior_berubah": []}
    if not path:
        return empty, None
    try:
        doc = L.load_json(path)
    except Exception as e:  # noqa: BLE001
        return None, f"catatan tidak terbaca: {e}"
    if not isinstance(doc, dict) or not set(doc) <= set(empty):
        return None, "catatan wajib objek dengan kunci layar_dihapus, layar_baru, interior_berubah"
    out = dict(empty)
    for k in empty:
        items = doc.get(k, [])
        if not isinstance(items, list):
            return None, f"catatan.{k} wajib daftar"
        for i, e in enumerate(items):
            if not (isinstance(e, dict) and isinstance(e.get("layar"), str) and e["layar"]
                    and isinstance(e.get("alasan"), str) and e["alasan"].strip()):
                return None, f"catatan.{k}[{i}]: layar dan alasan non-kosong wajib"
        out[k] = items
    return out, None


def scope_check(before, after, changes, catatan):
    """Lingkup: layar hilang/baru dan interior berubah tanpa catatan."""
    ka, _ = L.identity(before)
    kb, _ = L.identity(after)
    sa = {k for k, n in ka.items() if L.is_screen(n)}
    sb = {k for k, n in kb.items() if L.is_screen(n)}
    gone, new = sorted(sa - sb), sorted(sb - sa)
    inner = sorted(c["node"] for c in changes
                   if c["jenis"] == "berubah" and "anak" in c["delta"]
                   and c["node"] in sa and c["node"] in sb)
    allowed = {"layar_dihapus": {e["layar"] for e in catatan["layar_dihapus"]},
               "layar_baru": {e["layar"] for e in catatan["layar_baru"]},
               "interior_berubah": {e["layar"] for e in catatan["interior_berubah"]}}
    problems = []
    for k in gone:
        if k not in allowed["layar_dihapus"]:
            problems.append({"jenis": "layar-hilang-tanpa-catatan", "layar": k})
    for k in new:
        if k not in allowed["layar_baru"]:
            problems.append({"jenis": "layar-baru-tanpa-catatan", "layar": k})
    for k in inner:
        if k not in allowed["interior_berubah"]:
            problems.append({"jenis": "interior-berubah-tanpa-catatan", "layar": k,
                             "detail": next(c["delta"]["anak"] for c in changes if c["node"] == k)})
    real = {"layar_dihapus": set(gone), "layar_baru": set(new), "interior_berubah": set(inner)}
    for kind, keys in allowed.items():
        for k in sorted(keys - real[kind]):
            problems.append({"jenis": "catatan-tidak-terpakai", "kunci": kind, "layar": k})
    return {"hilang": gone, "baru": new, "interior_berubah": inner, "masalah": problems}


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
    ap.add_argument("--pengecualian", help="berkas pengecualian irisan (di luar dump)")
    ap.add_argument("--catatan", help="berkas catatan perubahan lingkup (layar hilang/baru, interior)")
    ap.add_argument("--paksa", action="store_true")
    args = ap.parse_args()

    outdir = Path(args.keluar)
    inputs = {"sebelum": args.sebelum, "sesudah": args.sesudah,
              "token": args.token, "pemetaan": args.pemetaan}
    if args.pengecualian:
        inputs["pengecualian"] = args.pengecualian
    if args.catatan:
        inputs["catatan"] = args.catatan
    try:
        hashes = {k: sha256_file(v) for k, v in inputs.items()}
        before = json.loads(Path(args.sebelum).read_text(encoding="utf-8"))
        after = json.loads(Path(args.sesudah).read_text(encoding="utf-8"))
        for d in (before, after):
            if not isinstance(d, dict) or d.get("format") != L.FORMAT or not d.get("nodes"):
                raise ValueError("dump sebelum atau sesudah berskema asing atau kosong")
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"putusan": "KESALAHAN", "alasan": str(e)}))
        return 2
    catatan, cerr = load_catatan(args.catatan)
    if cerr:
        print(json.dumps({"putusan": "KESALAHAN", "alasan": cerr}, ensure_ascii=False))
        return 2
    build_id = sha256_bytes("".join(k + hashes[k] for k in sorted(hashes)).encode())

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

    exc = ["--pengecualian", args.pengecualian] if args.pengecualian else []
    rc_cb, census_before = run_tool("census.py", args.sebelum, *exc, "--keluar",
                                    str(outdir / "sensus-sebelum.json"))
    rc_ca, census_after = run_tool("census.py", args.sesudah, *exc, "--keluar",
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
    lingkup = scope_check(before, after, changes, catatan)

    screens_after = {n["name"]: n for n in after["nodes"] if L.is_screen(n)}
    screens_before = {n["name"]: n for n in before["nodes"] if L.is_screen(n)}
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

    reasons = []
    if rc_cb == 2:
        reasons.append("dump sebelum tidak sah (sensus berkode 2): " + str(census_before.get("alasan")))
    if rc_ca != 0:
        reasons.append(f"sensus sesudah {census_after.get('putusan')} (kode {rc_ca})"
                       + (": " + str(census_after.get("alasan")) if census_after.get("alasan") else ""))
    if rc_ta != 0:
        reasons.append(f"token sesudah {token_after.get('hasil') or token_after.get('putusan')} (kode {rc_ta})"
                       + (": " + str(token_after.get("alasan")) if token_after.get("alasan") else ""))
    if rc_cta != 0:
        reasons.append(f"cta sesudah {cta_after.get('hasil') or cta_after.get('putusan')} (kode {rc_cta})")
    for m in lingkup["masalah"]:
        reasons.append(f"lingkup: {m['jenis']}: {m.get('layar')}")
    passed = not reasons
    manifest = {
        "id_bangun": build_id,
        "masukan_sha256": hashes,
        "alat": {"python": sys.version.split()[0],
                 "census.py": sha256_file(HERE / "census.py"),
                 "cta_check.py": sha256_file(HERE / "cta_check.py"),
                 "token_audit.py": sha256_file(HERE / "token_audit.py"),
                 "dumplib.py": sha256_file(HERE / "dumplib.py"),
                 "gate.py": sha256_file(HERE / "gate.py")},
        "cek": {
            "sensus_sebelum": {"kode_keluar": rc_cb, "putusan": census_before.get("putusan")},
            "sensus_sesudah": {"kode_keluar": rc_ca, "putusan": census_after.get("putusan"),
                               "pelanggaran": [v.get("jenis") for v in census_after.get("pelanggaran", [])],
                               "alasan": census_after.get("alasan")},
            "token_sebelum": {"kode_keluar": rc_tb, "hasil": token_before.get("hasil")},
            "token_sesudah": {"kode_keluar": rc_ta, "hasil": token_after.get("hasil"),
                              "jenis_deviasi": sorted({d.get("jenis") for d in token_after.get("deviasi", [])}),
                              "alasan": token_after.get("alasan")},
            "cta_sesudah": {"kode_keluar": rc_cta, "hasil": cta_after.get("hasil")},
        },
        "lingkup": lingkup,
        "diff_per_node": changes,
        "render_frame_terpadat": renders,
        "skala_render": SCALE,
        "alasan_gagal": reasons,
        "putusan": "LOLOS" if passed else "GAGAL",
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                             encoding="utf-8")
    lines = ["# Putusan gerbang", "",
             f"Id bangun: `{build_id}`", "",
             f"- Sensus sebelum: {census_before.get('putusan')} (kode {rc_cb})",
             f"- Sensus sesudah: {census_after.get('putusan')} (kode {rc_ca})",
             f"- Token sebelum: {token_before.get('hasil')} (kode {rc_tb})",
             f"- Token sesudah: {token_after.get('hasil')} (kode {rc_ta})",
             f"- CTA sesudah: {cta_after.get('hasil')} (kode {rc_cta})",
             f"- Lingkup: hilang {len(lingkup['hilang'])}, baru {len(lingkup['baru'])}, "
             f"interior berubah {len(lingkup['interior_berubah'])}, masalah {len(lingkup['masalah'])}",
             f"- Perubahan per node: {len(changes)} entri di diff-per-node.json",
             "- Render tiga frame terpadat: " + ", ".join(r["frame"] for r in renders), ""]
    if reasons:
        lines += ["Alasan GAGAL:"] + [f"- {r}" for r in reasons] + [""]
    lines += [f"**PUTUSAN: {manifest['putusan']}**", ""]
    (outdir / "putusan.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"putusan": manifest["putusan"], "id_bangun": build_id,
                      "folder": str(outdir), "alasan_gagal": reasons}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
