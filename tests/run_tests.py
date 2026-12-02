#!/usr/bin/env python3
"""Rangkaian uji repo figma-by-minji. Satu perintah, semua bukti jalan.

Menjalankan tiap alat pada fixture-nya dan memeriksa kode keluar serta isi
keluaran kunci, termasuk kasus regresi SnugCall (nama lulus, geometri
gagal), kegagalan atomik mover dan retry-nya, rollback sha, dan gerbang
yang menolak paket rusak.

Jalan dari root repo:  python3 tests/run_tests.py
Kode keluar 0 bila semua lulus. Folder sementara hanya di /tmp.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TMP = Path(tempfile.mkdtemp(prefix="figma-by-minji-uji-"))
results = []


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, p.stdout, p.stderr


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("LULUS " if cond else "GAGAL ") + name + (f" | {detail}" if detail else ""))


def jout(out):
    return json.loads(out)


# --- census ---
rc, out, _ = run([sys.executable, "tools/census.py", "fixtures/halaman-bersih.json"])
d = jout(out)
check("census bersih LOLOS (kode 0)", rc == 0 and d["putusan"] == "LOLOS")
check("census bersih memakai pengecualian overlay bernama",
      len(d["pengecualian_terpakai"]) == 1)

rc, out, _ = run([sys.executable, "tools/census.py", "fixtures/halaman-rusak.json"])
d = jout(out)
jenis = {v["jenis"] for v in d["pelanggaran"]}
check("census rusak GAGAL (kode 1)", rc == 1 and d["putusan"] == "GAGAL")
check("census rusak menangkap irisan persis lintas section",
      any(v["jenis"] == "irisan" and v["rasio_terhadap_yang_kecil"] == 1.0
          for v in d["pelanggaran"]))
check("census rusak menangkap jarak 40 px dan frame liar",
      "jarak-mendatar" in jenis and "di-luar-section" in jenis)

rc, out, _ = run([sys.executable, "tools/census.py", "fixtures/skema-asing.json"])
check("census skema asing kode 2", rc == 2)

# --- cta check: inti regresi ---
rc, out, _ = run([sys.executable, "tools/cta_check.py", "fixtures/halaman-rusak.json"])
d = jout(out)
check("REGRESI: cek CTA pada halaman rusak LOLOS (nama hijau)",
      rc == 0 and d["hasil"] == "LOLOS" and d["jumlah_frame_layar"] == 57)
rc2, out2, _ = run([sys.executable, "tools/census.py", "fixtures/halaman-rusak.json"])
check("REGRESI: sensus pada halaman yang sama GAGAL (geometri merah)",
      rc2 == 1)
rc, out, _ = run([sys.executable, "tools/cta_check.py", "fixtures/halaman-bersih.json"])
check("cta bersih LOLOS termasuk Splash dan sufiks B",
      rc == 0 and jout(out)["jumlah_frame_layar"] == 5)

# --- token audit ---
base = [sys.executable, "tools/token_audit.py"]
common = ["--token", "fixtures/tokens.json", "--pemetaan", "fixtures/token-mapping.json"]
rc, out, _ = run(base + ["fixtures/halaman-sebelum.json"] + common)
d = jout(out)
check("token sebelum GAGAL (kode 1)", rc == 1)
check("token sebelum: nilai 16 ditandai peran-keliru, bukan dipindah ke token terdekat",
      any(v["jenis"] == "peran-keliru" and v["token_wajib"] == "spacing.pagePadding"
          for v in d["deviasi"]))
check("token sebelum: nilai 22 jadi temuan terbuka",
      any(v["jenis"] == "nilai-ajaib" for v in d["deviasi"]) and len(d["temuan_terbuka"]) >= 1)
rc, out, _ = run(base + ["fixtures/halaman-sesudah.json"] + common)
check("token sesudah LOLOS (kode 0)", rc == 0 and jout(out)["hasil"] == "LOLOS")

# --- mover: dry run, terapkan, gagal atomik, retry, rollback ---
rc, out, _ = run([sys.executable, "tools/mover.py", "rencanakan",
                  "fixtures/halaman-sebelum.json", "fixtures/rencana-pindah.jsonl"])
lines = [json.loads(l) for l in out.strip().splitlines()]
check("mover dry run JSONL 3 operasi dengan posisi lama dan baru",
      rc == 0 and len(lines) == 3 and lines[0]["dari"]["x"] == 300
      and lines[0]["ke"]["x"] == 480)

keluar = str(TMP / "sesudah.json")
rc, out, _ = run([sys.executable, "tools/mover.py", "terapkan",
                  "fixtures/halaman-sebelum.json", "fixtures/rencana-pindah.jsonl", keluar])
check("mover terapkan OK dan id terverifikasi sesudah penomoran ulang",
      rc == 0 and "TERAPKAN OK" in out)
applied = json.loads(Path(keluar).read_text(encoding="utf-8"))
ref = json.loads((ROOT / "fixtures/halaman-sesudah.json").read_text(encoding="utf-8"))
pos = lambda d: {n["name"]: (n.get("x"), n.get("y")) for n in d["nodes"] if n.get("role") == "screen"}
check("mover: geometri hasil sama dengan fixture sesudah (by nama)",
      pos(applied) == pos(ref))

bad_plan = TMP / "rencana-rusak.jsonl"
bad_plan.write_text('{"op": "pindah", "target": {"induk": "Alur 1", "nama": "S99 / Tidak ada"}, "ke": {"x": 0, "y": 0}}\n',
                    encoding="utf-8")
keluar2 = str(TMP / "tidak-boleh-ada.json")
rc, out, _ = run([sys.executable, "tools/mover.py", "terapkan",
                  "fixtures/halaman-sebelum.json", str(bad_plan), keluar2])
check("mover rencana rusak gagal atomik (kode 1, berkas tidak ditulis)",
      rc == 1 and not Path(keluar2).exists())
rc, out, _ = run([sys.executable, "tools/mover.py", "terapkan",
                  "fixtures/halaman-sebelum.json", "fixtures/rencana-pindah.jsonl", keluar2])
check("mover retry dengan rencana terkoreksi berhasil di jalur yang sama",
      rc == 0 and Path(keluar2).exists())
rc, out, _ = run([sys.executable, "tools/mover.py", "pulihkan", keluar, keluar + ".bak.json"])
import hashlib
same = hashlib.sha256(Path(keluar).read_bytes()).hexdigest() == \
    hashlib.sha256((ROOT / "fixtures/halaman-sebelum.json").read_bytes()).hexdigest()
check("mover rollback mengembalikan sha256 berkas asal persis", rc == 0 and same)

# --- gate ---
paket = str(TMP / "paket")
rc, out, _ = run([sys.executable, "tools/gate.py", "--sebelum", "fixtures/halaman-sebelum.json",
                  "--sesudah", "fixtures/halaman-sesudah.json", "--token", "fixtures/tokens.json",
                  "--pemetaan", "fixtures/token-mapping.json", "--keluar", paket])
man = json.loads((Path(paket) / "manifest.json").read_text(encoding="utf-8"))
check("gate pasangan baik LOLOS (kode 0)", rc == 0 and man["putusan"] == "LOLOS")
check("gate paket lengkap: 2 sensus, 2 token, diff, 6 render, manifest",
      all((Path(paket) / f).exists() for f in
          ("sensus-sebelum.json", "sensus-sesudah.json", "token-sebelum.json",
           "token-sesudah.json", "cta-sesudah.json", "diff-per-node.json", "putusan.md"))
      and len(list((Path(paket) / "render").glob("*.svg"))) == 6)
check("gate diff mencatat 3 perubahan (2 pindah + 1 rute konektor)",
      len(man["diff_per_node"]) == 3)
rc, out, _ = run([sys.executable, "tools/gate.py", "--sebelum", "fixtures/halaman-sebelum.json",
                  "--sesudah", "fixtures/halaman-rusak.json", "--token", "fixtures/tokens.json",
                  "--pemetaan", "fixtures/token-mapping.json", "--keluar", str(TMP / "paket2")])
check("gate menolak halaman rusak (kode 1)", rc == 1)
rc, out, _ = run([sys.executable, "tools/gate.py", "--sebelum", "fixtures/halaman-bersih.json",
                  "--sesudah", "fixtures/halaman-sesudah.json", "--token", "fixtures/tokens.json",
                  "--pemetaan", "fixtures/token-mapping.json", "--keluar", paket])
check("gate menolak menimpa paket dengan id bangun lain (publikasi bersyarat hash)",
      rc == 1 and "KONFLIK" in out)

# --- teks dan link ---
rc, out, _ = run([sys.executable, "tools/check_text.py", "."])
check("em dash nol di seluruh repo (chr(0x2014), kode 0)", rc == 0, out.strip().splitlines()[-1])
rc, out, _ = run([sys.executable, "tools/check_links.py", "."])
check("link relatif repo tidak ada yang putus", rc == 0, out.strip().splitlines()[-1])

# --- mock cache image (Node) ---
rc, out, err = run(["node", "tests/cache-image-mock.test.js"])
check("mock cache-image: urutan terbit meninggalkan rect yatim, perbaikan tidak",
      rc == 0, out.strip().splitlines()[-1] if out.strip() else err.strip()[:80])

gagal = [n for n, ok in results if not ok]
print(f"\nRINGKASAN: {len(results) - len(gagal)}/{len(results)} lulus")
if gagal:
    print("GAGAL:", "; ".join(gagal))
sys.exit(1 if gagal else 0)
