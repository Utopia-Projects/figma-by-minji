#!/usr/bin/env python3
"""Audit token spacing atas dump node (format figcraft-node-dump/1).

Menutup temuan roast 4. Aturan yang dulu tidak tertulis di SKILL.md, kini
dieksekusi:

- Sumber keputusan satu-satunya: berkas token yang dirujuk perintah dan
  berkas pemetaan (fixtures/token-mapping.json). Bila beberapa berkas token
  bersaing, yang dipakai adalah yang dirujuk gerbang; pemetaan memutuskan
  token peran per properti dan konteks, urutan daftar adalah prioritas.
- Unit disetarakan sebelum dibandingkan: rem dikali akar_rem_px dari berkas
  token, dp dianggap 1:1 terhadap px (tertulis di berkas token), toleransi
  pecahan 0.5 px.
- Nilai yang sama dengan token LAIN tetapi bukan token peran yang diwajibkan
  adalah deviasi "peran-keliru". Nilai tidak pernah dipindah diam-diam ke
  token terdekat (itu yang dikritik roast: nilai benar berubah jadi angka
  terdekat).
- Nilai yang tidak ada di token mana pun adalah deviasi "nilai-ajaib" dan
  temuan terbuka. Properti tanpa pemetaan juga temuan terbuka. Keduanya
  menggagalkan gerbang.
- Nilai negatif adalah deviasi.
- Pengecualian hanya berlaku bila tertulis di pemetaan dengan path,
  properti, alasan non-kosong, dan cakupan {min_px, max_px} (dipakai: true).
  Nilai di luar cakupan tetap deviasi. Pengecualian yang dipakai tetapi
  tidak lengkap membuat audit berhenti dengan kode 2 (bukan lolos diam).
  Alasan bebas di luar pemetaan tidak meluluskan apa pun.
- Satuan pada berkas token dihormati: nilai token berunit rem atau dp
  dikonversi seperti observasi (token "unit" default px).
- Observasi kosong atau tidak ada bukan lolos: kode 2. Audit tanpa data
  tidak membuktikan apa pun.
- Tiap deviasi mencatat path dan id saat inspeksi, properti, nilai dan
  satuan aktual, serta nama dan nilai token yang diwajibkan.

Kode keluar: 0 bersih, 1 ada deviasi atau temuan terbuka, 2 kesalahan
masukan (skema asing, observasi kosong, pengecualian tidak sah).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dumplib as L  # noqa: E402

FORMAT = L.FORMAT
TOL = 0.5


def to_px(value, unit, tokens_doc):
    satuan = tokens_doc.get("satuan") or {}
    if unit == "px":
        return float(value)
    if unit == "rem":
        return float(value) * float(satuan.get("akar_rem_px", 16))
    if unit == "dp":
        return float(value) * float(satuan.get("dp_ke_px", 1))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump")
    ap.add_argument("--token", required=True)
    ap.add_argument("--pemetaan", required=True)
    ap.add_argument("--keluar")
    args = ap.parse_args()
    try:
        doc = json.load(open(args.dump, encoding="utf-8"))
        tokens_doc = json.load(open(args.token, encoding="utf-8"))
        mapping = json.load(open(args.pemetaan, encoding="utf-8"))
    except Exception as e:
        print(json.dumps({"putusan": "KESALAHAN", "alasan": str(e)}))
        return 2
    if doc.get("format") != FORMAT:
        print(json.dumps({"putusan": "KESALAHAN", "alasan": "skema asing"}))
        return 2

    tokens = {}
    for name, spec in (tokens_doc.get("token") or {}).items():
        px_val = to_px(spec["nilai"], spec.get("unit", "px"), tokens_doc)
        if px_val is None:
            print(json.dumps({"putusan": "KESALAHAN",
                              "alasan": f"satuan token tidak dikenal pada {name}: {spec.get('unit')}"}))
            return 2
        tokens[name] = px_val
    for alias, target in (tokens_doc.get("alias") or {}).items():
        if target in tokens:
            tokens[alias] = tokens[target]
    by_value = {}
    for name, val in tokens.items():
        by_value.setdefault(val, []).append(name)

    rules = mapping.get("pemetaan") or []
    exceptions = [e for e in (mapping.get("pengecualian") or []) if e.get("dipakai")]
    for i, e in enumerate(exceptions):
        cak = e.get("cakupan")
        bad = None
        if not (isinstance(e.get("path"), str) and e["path"] and isinstance(e.get("properti"), str) and e["properti"]):
            bad = "path dan properti wajib non-kosong"
        elif not (isinstance(e.get("alasan"), str) and e["alasan"].strip()):
            bad = "alasan wajib non-kosong"
        elif not (isinstance(cak, dict) and all(isinstance(cak.get(k), (int, float)) and not isinstance(cak.get(k), bool)
                                                for k in ("min_px", "max_px")) and cak["min_px"] <= cak["max_px"]):
            bad = "cakupan wajib {min_px, max_px} numerik dengan min <= max"
        if bad:
            print(json.dumps({"putusan": "KESALAHAN",
                              "alasan": f"pengecualian #{i} tidak sah: {bad}"}, ensure_ascii=False))
            return 2
    observations = doc.get("observasi_spacing")
    if not isinstance(observations, list) or not observations:
        print(json.dumps({"putusan": "KESALAHAN",
                          "alasan": "observasi_spacing kosong atau tidak ada; audit tanpa data tidak sah"}))
        return 2

    deviations = []
    open_findings = []
    applied_exc = []
    checked = 0
    for obs in observations:
        checked += 1
        path, prop = obs["path"], obs["properti"]
        raw = obs["nilai"]
        px = to_px(raw, obs.get("unit", "px"), tokens_doc)
        exc = next((e for e in exceptions
                    if e["path"] == path and e["properti"] == prop), None)
        if px is None:
            open_findings.append({"path": path, "properti": prop,
                                  "alasan": f"satuan tidak dikenal: {obs.get('unit')}"})
            continue
        if px < 0:
            deviations.append({"path": path, "properti": prop, "nilai_aktual": raw,
                               "satuan": obs.get("unit", "px"), "jenis": "negatif"})
            continue
        rule = next((r for r in rules
                     if r["properti"] == prop and r["konteks"] == obs.get("konteks")), None)
        if rule is None:
            open_findings.append({"path": path, "properti": prop,
                                  "alasan": "properti tanpa pemetaan token peran"})
            continue
        required_name = rule["token"]
        required_val = tokens.get(required_name)
        if required_val is None:
            open_findings.append({"path": path, "properti": prop,
                                  "alasan": f"token peran belum ada: {required_name}"})
            continue
        if abs(px - required_val) <= TOL:
            continue
        if exc is not None and exc["cakupan"]["min_px"] <= px <= exc["cakupan"]["max_px"]:
            applied_exc.append({"path": path, "properti": prop,
                                "alasan": exc["alasan"], "nilai": raw})
            continue
        same_value_others = sorted(n for val, names in by_value.items()
                                   if abs(val - px) <= TOL
                                   for n in names if n != required_name)
        deviations.append({
            "path": path, "properti": prop,
            "nilai_aktual": raw, "satuan": obs.get("unit", "px"),
            "nilai_aktual_px": px,
            "token_wajib": required_name, "nilai_token_wajib": required_val,
            "jenis": "peran-keliru" if same_value_others else "nilai-ajaib",
            "nilai_sama_dengan_token_lain": same_value_others,
        })
        if not same_value_others:
            open_findings.append({"path": path, "properti": prop,
                                  "alasan": "nilai tidak terpetakan ke token mana pun"})

    ok = not deviations and not open_findings
    result = {
        "alat": "tools/token_audit.py",
        "halaman": (doc.get("page") or {}).get("name"),
        "observasi_diperiksa": checked,
        "deviasi": deviations,
        "temuan_terbuka": open_findings,
        "pengecualian_terpakai": applied_exc,
        "hasil": "LOLOS" if ok else "GAGAL",
    }
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.keluar:
        open(args.keluar, "w", encoding="utf-8").write(text + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
