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
  properti, alasan, dan cakupan (dipakai: true). Alasan bebas di luar
  pemetaan tidak meluluskan apa pun.
- Tiap deviasi mencatat path dan id saat inspeksi, properti, nilai dan
  satuan aktual, serta nama dan nilai token yang diwajibkan.

Kode keluar: 0 bersih, 1 ada deviasi atau temuan terbuka, 2 skema asing.
"""
import argparse
import json
import sys

FORMAT = "figcraft-node-dump/1"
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
        tokens[name] = float(spec["nilai"])
    for alias, target in (tokens_doc.get("alias") or {}).items():
        if target in tokens:
            tokens[alias] = tokens[target]
    by_value = {}
    for name, val in tokens.items():
        by_value.setdefault(val, []).append(name)

    rules = mapping.get("pemetaan") or []
    exceptions = [e for e in (mapping.get("pengecualian") or []) if e.get("dipakai")]

    deviations = []
    open_findings = []
    applied_exc = []
    checked = 0
    for obs in doc.get("observasi_spacing") or []:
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
        if exc is not None:
            applied_exc.append({"path": path, "properti": prop,
                                "alasan": exc.get("alasan", ""), "nilai": raw})
            continue
        same_value_others = [n for n in by_value.get(px, []) if n != required_name]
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
