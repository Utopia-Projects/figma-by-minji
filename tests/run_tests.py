#!/usr/bin/env python3
"""Rangkaian uji repo figma-by-minji. Satu perintah, semua bukti jalan.

Isi:
- alat dasar (census, cta_check, token_audit, mover, gate) pada fixture bawaan;
- suite serangan permanen: fixtures/serangan/spesifikasi.json (tiap kasus
  negatif WAJIB ditolak gate dengan alasan yang benar; tiap kontrol positif
  WAJIB lolos). Fixture itu spesifikasi perilaku: jangan dilemahkan;
- mover atomik (kegagalan tidak menyisakan berkas), pembangkit dump, dump
  nyata SnugCall, check_text, check_links, aturan regex, legenda STATUS.md;
- uji mock Node (cache-image, reader kuitansi, setter devStatus).

Jalan dari root repo:  python3 tests/run_tests.py
Kode keluar 0 bila semua lulus. Berkas sementara hanya di /tmp.
Node dicari di PATH lalu /usr/local/bin dan /opt/homebrew/bin; bila tidak
ada, uji Node GAGAL (tidak dilewati diam-diam).
Verifikasi silang dump terhadap figcraft-cli hanya jalan bila
FIGCRAFT_CLI dan FIGCRAFT_FIG diisi; bila tidak, tercetak DILEWATI dan tidak
dihitung lulus.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TMP = Path(tempfile.mkdtemp(prefix="figma-by-minji-uji-"))
results = []
sys.path.insert(0, str(ROOT / "tools"))
import dumplib as L  # noqa: E402

PY = sys.executable


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, p.stdout, p.stderr


def tool(name, *args):
    return run([PY, f"tools/{name}.py", *args])


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("LULUS " if cond else "GAGAL ") + name + (f" | {detail}" if detail else ""))


def jout(out):
    return json.loads(out)


def find_node():
    exe = shutil.which("node")
    if exe:
        return exe
    for cand in ("/usr/local/bin/node", "/opt/homebrew/bin/node"):
        if Path(cand).exists():
            return cand
    return None


# --- census ---
rc, out, _ = tool("census", "fixtures/halaman-bersih.json", "--pengecualian", "fixtures/pengecualian-bersih.json")
d = jout(out)
check("census bersih LOLOS (kode 0) dengan pengecualian eksternal", rc == 0 and d["putusan"] == "LOLOS")
check("census bersih memakai pengecualian overlay bernama", len(d["pengecualian_terpakai"]) == 1)
rc, out, _ = tool("census", "fixtures/halaman-bersih.json")
check("census bersih TANPA berkas pengecualian: overlay menimpa tetap pelanggaran (kode 1)",
      rc == 1 and any(v["jenis"] == "irisan" for v in jout(out)["pelanggaran"]))

rc, out, _ = tool("census", "fixtures/halaman-rusak.json")
d = jout(out)
jenis = {v["jenis"] for v in d["pelanggaran"]}
check("census rusak GAGAL (kode 1)", rc == 1 and d["putusan"] == "GAGAL")
check("census rusak menangkap irisan persis lintas section",
      any(v["jenis"] == "irisan" and v["rasio_terhadap_yang_kecil"] == 1.0 for v in d["pelanggaran"]))
check("census rusak menangkap jarak 40 px dan frame liar", "jarak-mendatar" in jenis and "di-luar-section" in jenis)
rc, out, _ = tool("census", "fixtures/skema-asing.json")
check("census skema asing kode 2", rc == 2)

# --- cta check: inti regresi ---
rc, out, _ = tool("cta_check", "fixtures/halaman-rusak.json")
d = jout(out)
check("REGRESI: cek CTA pada halaman rusak LOLOS (nama hijau)",
      rc == 0 and d["hasil"] == "LOLOS" and d["jumlah_frame_layar"] == 57)
rc2, _, _ = tool("census", "fixtures/halaman-rusak.json")
check("REGRESI: sensus pada halaman yang sama GAGAL (geometri merah)", rc2 == 1)
rc, out, _ = tool("cta_check", "fixtures/halaman-bersih.json")
check("cta bersih LOLOS termasuk Splash dan sufiks B", rc == 0 and jout(out)["jumlah_frame_layar"] == 5)

# --- token audit ---
common = ["--token", "fixtures/tokens.json", "--pemetaan", "fixtures/token-mapping.json"]
rc, out, _ = tool("token_audit", "fixtures/halaman-sebelum.json", *common)
d = jout(out)
check("token sebelum GAGAL (kode 1)", rc == 1)
check("token sebelum: nilai 16 ditandai peran-keliru, bukan dipindah ke token terdekat",
      any(v["jenis"] == "peran-keliru" and v["token_wajib"] == "spacing.pagePadding" for v in d["deviasi"]))
check("token sebelum: nilai 22 jadi temuan terbuka",
      any(v["jenis"] == "nilai-ajaib" for v in d["deviasi"]) and len(d["temuan_terbuka"]) >= 1)
rc, out, _ = tool("token_audit", "fixtures/halaman-sesudah.json", *common)
check("token sesudah LOLOS (kode 0)", rc == 0 and jout(out)["hasil"] == "LOLOS")
rc, out, _ = tool("token_audit", "fixtures/serangan/bersih-sonnet.json", "--token",
                  "fixtures/serangan/E9-tokens-rem.json", "--pemetaan", "fixtures/token-mapping.json")
check("token berunit rem pada berkas token dihormati (E9 tidak gagal palsu)", rc == 0)
rc, out, _ = tool("token_audit", "fixtures/serangan/E5-observasi-kosong.json", *common)
check("token: observasi kosong = kode 2, bukan lolos", rc == 2)

# pengecualian token: lolos hanya di dalam cakupan, di luar cakupan tetap deviasi
sb = json.loads((ROOT / "fixtures/halaman-sebelum.json").read_text(encoding="utf-8"))
mp = json.loads((ROOT / "fixtures/token-mapping.json").read_text(encoding="utf-8"))
dev_obs = [o for o in sb["observasi_spacing"] if o["nilai"] == 22][0]
mp["pengecualian"] = [{"path": dev_obs["path"], "properti": dev_obs["properti"], "dipakai": True,
                       "alasan": "Kasus uji: nilai 22 dibenarkan oleh keputusan desain tertulis.",
                       "cakupan": {"min_px": 21.5, "max_px": 22.5}}]
(TMP / "map-exc-dalam.json").write_text(json.dumps(mp), encoding="utf-8")
rc, out, _ = tool("token_audit", "fixtures/halaman-sebelum.json", "--token", "fixtures/tokens.json",
                  "--pemetaan", str(TMP / "map-exc-dalam.json"))
d = jout(out)
check("pengecualian token di dalam cakupan berlaku (nilai 22 tidak lagi deviasi)",
      len(d["pengecualian_terpakai"]) == 1 and not any(v["nilai_aktual"] == 22 for v in d["deviasi"]))
mp["pengecualian"][0]["cakupan"] = {"min_px": 100, "max_px": 120}
(TMP / "map-exc-luar.json").write_text(json.dumps(mp), encoding="utf-8")
rc, out, _ = tool("token_audit", "fixtures/halaman-sebelum.json", "--token", "fixtures/tokens.json",
                  "--pemetaan", str(TMP / "map-exc-luar.json"))
d = jout(out)
check("pengecualian token: nilai di luar cakupan tetap deviasi",
      any(v["nilai_aktual"] == 22 for v in d["deviasi"]) and not d["pengecualian_terpakai"])
for label, patch in (("alasan kosong", {"alasan": " "}), ("tanpa cakupan", {"cakupan": None})):
    m2 = json.loads(json.dumps(mp))
    m2["pengecualian"][0]["cakupan"] = {"min_px": 21.5, "max_px": 22.5}
    m2["pengecualian"][0].update(patch)
    if patch.get("cakupan", 1) is None:
        m2["pengecualian"][0].pop("cakupan")
    (TMP / "map-bad.json").write_text(json.dumps(m2), encoding="utf-8")
    rc, out, _ = tool("token_audit", "fixtures/halaman-sebelum.json", "--token", "fixtures/tokens.json",
                      "--pemetaan", str(TMP / "map-bad.json"))
    check(f"pengecualian token {label} = kode 2 (tidak sah, bukan lolos)", rc == 2)

# --- mover: dry run, terapkan, atomik, retry, rollback ---
rc, out, _ = tool("mover", "rencanakan", "fixtures/halaman-sebelum.json", "fixtures/rencana-pindah.jsonl")
lines = [json.loads(l) for l in out.strip().splitlines()]
check("mover dry run JSONL 3 operasi dengan posisi lama dan baru",
      rc == 0 and len(lines) == 3 and lines[0]["dari"]["x"] == 300 and lines[0]["ke"]["x"] == 480)

keluar = str(TMP / "sesudah.json")
rc, out, _ = tool("mover", "terapkan", "fixtures/halaman-sebelum.json", "fixtures/rencana-pindah.jsonl", keluar)
check("mover terapkan OK dan id terverifikasi sesudah penomoran ulang", rc == 0 and "TERAPKAN OK" in out)
applied = json.loads(Path(keluar).read_text(encoding="utf-8"))
ref = json.loads((ROOT / "fixtures/halaman-sesudah.json").read_text(encoding="utf-8"))
pos = lambda d: {n["name"]: (n.get("x"), n.get("y")) for n in d["nodes"] if n.get("role") == "screen"}  # noqa: E731
check("mover: geometri hasil sama dengan fixture sesudah (by nama)", pos(applied) == pos(ref))

bad_plan = TMP / "rencana-rusak.jsonl"
bad_plan.write_text('{"op": "pindah", "target": {"induk": "Alur 1", "nama": "S99 / Tidak ada"}, "ke": {"x": 0, "y": 0}}\n',
                    encoding="utf-8")
keluar2 = str(TMP / "tidak-boleh-ada.json")
rc, out, _ = tool("mover", "terapkan", "fixtures/halaman-sebelum.json", str(bad_plan), keluar2)
check("mover rencana rusak gagal atomik (kode 1, berkas tidak ditulis)", rc == 1 and not Path(keluar2).exists())
rc, out, _ = tool("mover", "terapkan", "fixtures/halaman-sebelum.json", "fixtures/rencana-pindah.jsonl", keluar2)
check("mover retry dengan rencana terkoreksi berhasil di jalur yang sama", rc == 0 and Path(keluar2).exists())
rc, out, _ = tool("mover", "pulihkan", keluar, keluar + ".bak.json")
same = hashlib.sha256(Path(keluar).read_bytes()).hexdigest() == \
    hashlib.sha256((ROOT / "fixtures/halaman-sebelum.json").read_bytes()).hexdigest()
check("mover rollback mengembalikan sha256 berkas asal persis", rc == 0 and same)

# atomik beneran: kegagalan verifikasi, op tak dikenal, JSON rusak, berkas lama tidak tersentuh
cross = TMP / "rencana-menembus.jsonl"
cross.write_text('{"op": "pindah", "target": {"induk": "Alur 1", "nama": "S02 / Latihan"}, "ke": {"x": 100, "y": 100}}\n',
                 encoding="utf-8")
gagal_dir = TMP / "atomik"
gagal_dir.mkdir()
k3 = gagal_dir / "k3.json"
rc, out, err = tool("mover", "terapkan", "fixtures/halaman-sebelum.json", str(cross), str(k3))
check("mover atomik: verifikasi gagal (konektor menembus) tidak menyisakan keluar, cadangan, atau sementara",
      rc == 1 and "Traceback" not in err and not list(gagal_dir.iterdir()) and "verifikasi" in out)
unk = gagal_dir / "unk.jsonl"
unk.write_text('{"op": "hapus", "target": {"induk": "Alur 1", "nama": "S02 / Latihan"}}\n', encoding="utf-8")
rc, out, err = tool("mover", "terapkan", "fixtures/halaman-sebelum.json", str(unk), str(gagal_dir / "k4.json"))
check("mover: op tak dikenal = kesalahan JSON bersih berkode 1, tanpa traceback, tanpa berkas",
      rc == 1 and "Traceback" not in err and "op tak dikenal" in out
      and not (gagal_dir / "k4.json").exists() and not (gagal_dir / "k4.json.bak.json").exists())
rusak = gagal_dir / "rusak.jsonl"
rusak.write_text("bukan json\n", encoding="utf-8")
rc, out, err = tool("mover", "terapkan", "fixtures/halaman-sebelum.json", str(rusak), str(gagal_dir / "k5.json"))
check("mover: rencana bukan JSON = kesalahan bersih, tanpa traceback",
      rc == 1 and "Traceback" not in err and not (gagal_dir / "k5.json").exists())
ada = gagal_dir / "ada.json"
ada.write_text("SENTINEL", encoding="utf-8")
rc, out, err = tool("mover", "terapkan", "fixtures/halaman-sebelum.json", str(cross), str(ada))
check("mover: berkas keluar yang sudah ada tidak tersentuh saat gagal",
      rc == 1 and ada.read_text(encoding="utf-8") == "SENTINEL" and not (gagal_dir / "ada.json.bak.json").exists())

# --- gate: suite serangan permanen ---
spec = json.loads((ROOT / "fixtures/serangan/spesifikasi.json").read_text(encoding="utf-8"))
n_neg = n_pos = 0
for i, kasus in enumerate(spec["kasus"]):
    out_dir = TMP / f"gate-{i}"
    cmd = [PY, "tools/gate.py", "--sebelum", kasus["sebelum"], "--sesudah", kasus["sesudah"],
           "--token", kasus.get("token", "fixtures/tokens.json"),
           "--pemetaan", kasus.get("pemetaan", "fixtures/token-mapping.json"), "--keluar", str(out_dir)]
    if kasus.get("pengecualian"):
        cmd += ["--pengecualian", kasus["pengecualian"]]
    if kasus.get("catatan"):
        cmd += ["--catatan", kasus["catatan"]]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    try:
        man = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
        hay = json.dumps(man["cek"], ensure_ascii=False) + json.dumps(man["lingkup"], ensure_ascii=False) \
            + " ".join(man["alasan_gagal"])
    except Exception:  # noqa: BLE001
        man, hay = None, p.stdout + p.stderr
    if kasus["harapan"] == "LOLOS":
        n_pos += 1
        check("gate suite: " + kasus["nama"] + " LOLOS", p.returncode == 0 and man and man["putusan"] == "LOLOS",
              "" if p.returncode == 0 else (man["alasan_gagal"] if man else p.stdout[:120]))
    else:
        n_neg += 1
        miss = [s for s in kasus["harus_memuat"] if s not in hay]
        check("gate suite: " + kasus["nama"] + " DITOLAK dengan alasan benar",
              p.returncode == 1 and man and man["putusan"] == "GAGAL" and not miss,
              "" if not miss else f"alasan tidak memuat {miss}")
check("gate suite: cakupan spesifikasi", n_neg >= 25 and n_pos >= 6, f"{n_neg} negatif, {n_pos} positif")

# gate: paket contoh, publikasi bersyarat hash
paket = str(TMP / "paket")
rc, out, _ = tool("gate", "--sebelum", "fixtures/halaman-sebelum.json", "--sesudah", "fixtures/halaman-sesudah.json",
                  *common, "--keluar", paket)
man = json.loads((Path(paket) / "manifest.json").read_text(encoding="utf-8"))
check("gate pasangan baik LOLOS (kode 0)", rc == 0 and man["putusan"] == "LOLOS")
check("gate paket lengkap: 2 sensus, 2 token, diff, 6 render, manifest",
      all((Path(paket) / f).exists() for f in
          ("sensus-sebelum.json", "sensus-sesudah.json", "token-sebelum.json",
           "token-sesudah.json", "cta-sesudah.json", "diff-per-node.json", "putusan.md"))
      and len(list((Path(paket) / "render").glob("*.svg"))) == 6)
check("gate diff mencatat 3 perubahan (2 pindah + 1 rute konektor)", len(man["diff_per_node"]) == 3)
rc, out, _ = tool("gate", "--sebelum", "fixtures/halaman-bersih.json", "--sesudah", "fixtures/halaman-sesudah.json",
                  *common, "--keluar", paket)
check("gate menolak menimpa paket dengan id bangun lain (publikasi bersyarat hash)",
      rc == 1 and "KONFLIK" in out)
rc, out, _ = tool("gate", "--sebelum", "fixtures/serangan/bersih-sonnet.json", "--sesudah",
                  "fixtures/serangan/overlay-sah.json", *common, "--pengecualian",
                  "fixtures/serangan/pengecualian-overlay-sah.json", "--keluar", str(TMP / "paket-exc"))
m2 = json.loads((TMP / "paket-exc" / "manifest.json").read_text(encoding="utf-8"))
check("manifest mencatat sha256 berkas pengecualian dan ikut id bangun",
      "pengecualian" in m2["masukan_sha256"] and len(m2["masukan_sha256"]["pengecualian"]) == 64)

# --- pembangkit dump ---
import dump_dari_convert as G  # noqa: E402

m = G.compose([1, 0, 0, 1, 100, 500], [1, 0, 0, 1, 40, 100])
check("pembangkit: komposisi transform bersarang menjumlahkan translasi", m[4:] == [140, 600])
bx = G.bbox([0, 1, -1, 0, 50, 60], 100, 50)  # rotasi 90 derajat
check("pembangkit: rotasi 90 derajat menukar lebar dan tinggi (bounding box)",
      round(bx[2]) == 50 and round(bx[3]) == 100)
gen = TMP / "mini-dump.json"
rc, out, _ = tool("dump_dari_convert", "fixtures/nyata/convert-mini.json", "--keluar", str(gen))
gd = json.loads(gen.read_text(encoding="utf-8"))
sc = {n["name"]: n for n in gd["nodes"]}
check("pembangkit: koordinat absolut, role, expected, CTA, observasi diturunkan benar",
      rc == 0 and (sc["S01 / Awal"]["x"], sc["S01 / Awal"]["y"]) == (140, 600)
      and sc["S01 / Awal"]["role"] == "screen" and sc["S01 / Awal"]["cta"] == {"kind": "Primary", "w": 312, "h": 56}
      and gd["expected"]["screens"] == 2 and len(gd["observasi_spacing"]) == 2
      and gd["meta"]["ekspektasi_sumber"] == "turunan" and sc["S02 / Kedua (Dark)"].get("visible") is False
      and "role" not in sc["Catatan liar tanpa peran"])
rc, out, _ = tool("census", str(gen))
check("pembangkit: frame tanpa peran dan layar tersembunyi dibawa apa adanya, census melaporkannya",
      rc == 1 and any(v["jenis"] == "frame-tanpa-peran" for v in jout(out)["pelanggaran"]))
rc, out, _ = tool("dump_dari_convert", "fixtures/serangan/bersih-sonnet.json", "--keluar", str(TMP / "x.json"))
check("pembangkit: masukan bukan keluaran convert = kode 2", rc == 2)

# --- dump nyata SnugCall (hasil figcraft-cli convert atas salinan SnugCall.fig) ---
REAL = "fixtures/nyata/dump-snugcall-01_Flows.json"
real = json.loads((ROOT / REAL).read_text(encoding="utf-8"))
check("dump nyata: asal tercatat (sha256 convert, sumber, kunci ekspektasi)",
      len(real["meta"]["sha256_masukan"]) == 64 and "figcraft-cli" in real["meta"]["sumber"]
      and real["meta"]["ekspektasi_sumber"] == "turunan")
rc, out, _ = tool("census", REAL)
d = jout(out)
check("dump nyata: census LOLOS atas 48 layar, 4 section", rc == 0 and d["cakupan"]["layar"] == 48 and d["cakupan"]["section"] == 4)
rc, out, _ = tool("cta_check", REAL)
d = jout(out)
check("dump nyata: cek CTA LOLOS (48 layar, 139 CTA, 0 deviasi)",
      rc == 0 and d["jumlah_frame_layar"] == 48 and d["jumlah_cta_terdata"] == 139 and not d["deviasi"])
rc, out, _ = tool("gate", "--sebelum", REAL, "--sesudah", REAL, *common, "--keluar", str(TMP / "gate-nyata"))
mn = json.loads((TMP / "gate-nyata" / "manifest.json").read_text(encoding="utf-8"))
check("dump nyata: gate GAGAL hanya karena token (fixture token bukan token produk), geometri dan CTA bersih",
      rc == 1 and mn["cek"]["sensus_sesudah"]["putusan"] == "LOLOS" and mn["cek"]["cta_sesudah"]["hasil"] == "LOLOS"
      and mn["cek"]["token_sesudah"]["hasil"] == "GAGAL" and len(mn["alasan_gagal"]) == 1)
# kontrol negatif pada data nyata: geser satu layar nyata sampai menimpa tetangganya
mut = json.loads(json.dumps(real))
sc1 = [n for n in mut["nodes"] if n.get("role") == "screen"][:2]
sc1[1]["x"], sc1[1]["y"] = sc1[0]["x"] + 100, sc1[0]["y"]
(TMP / "nyata-mut.json").write_text(json.dumps(mut), encoding="utf-8")
rc, out, _ = tool("census", str(TMP / "nyata-mut.json"))
check("dump nyata: kontrol negatif, layar nyata digeser menimpa tetangga tertangkap (kode 1)",
      rc == 1 and any(v["jenis"] == "irisan" for v in jout(out)["pelanggaran"]))
cli, fig = os.environ.get("FIGCRAFT_CLI"), os.environ.get("FIGCRAFT_FIG")
if cli and fig:
    rc, out, err = tool("verifikasi_dump_cli", "--cli", cli, "--fig", fig, "--dump", REAL)
    check("dump nyata: absoluteBounds bawaan FigCraft cocok dengan dump (verifikasi silang)",
          rc == 0 and jout(out)["hasil"] == "COCOK", out.strip()[:120])
else:
    print("DILEWATI verifikasi silang figcraft-cli (isi FIGCRAFT_CLI dan FIGCRAFT_FIG untuk menjalankan; tidak dihitung lulus)")

# --- teks, link, regex, legenda STATUS ---
rc, out, _ = tool("check_text", ".")
check("em dash nol di seluruh repo (md, py, js, json, jsonl, svg, termasuk bukti/)", rc == 0, out.strip().splitlines()[-1])
ct = TMP / "ct"
(ct / "bukti").mkdir(parents=True)
(ct / "bukti" / "x.json").write_text("a" + chr(0x2014) + "b", encoding="utf-8")
rc, out, _ = tool("check_text", str(ct))
check("check_text: em dash di json dalam bukti/ tertangkap (kode 1)", rc == 1)
(ct / "bukti" / "x.json").unlink()
(ct / "y.svg").write_text("<svg>" + chr(0x2014) + "</svg>", encoding="utf-8")
rc, out, _ = tool("check_text", str(ct))
check("check_text: em dash di svg tertangkap (kode 1)", rc == 1)
skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
check("check_text merujuk klausul yang ada: SKILL.md memuat 'Aturan teks'",
      "## 10. Aturan teks" in skill and "SKILL.md bagian 10" in (ROOT / "tools/check_text.py").read_text(encoding="utf-8"))
rc, out, _ = tool("check_links", ".")
check("link relatif repo tidak ada yang putus", rc == 0, out.strip().splitlines()[-1])

canon = L.SCREEN_PATTERN
bad_re = []
for md in sorted(ROOT.rglob("*.md")):
    if "bukti" in md.parts:
        continue
    for ln in md.read_text(encoding="utf-8").splitlines():
        m_ = re.match(r"\s*const (SCREEN|SCREEN_RE)\s*=\s*/(.+)/[a-z]*;", ln)
        if m_ and m_.group(2) != canon:
            bad_re.append(f"{md.name}: {m_.group(2)}")
check("regex layar di semua snippet JS identik dengan bentuk kanonis dumplib", not bad_re, "; ".join(bad_re))

status = (ROOT / "STATUS.md").read_text(encoding="utf-8")
tiers = {"teruji-di-repo", "laporan-praktik", "terdokumentasi", "rancangan"}
rows = [l for l in status.splitlines()
        if l.startswith("| ") and not l.startswith("| Berkas") and not l.startswith("|---") and not l.startswith("| Temuan")
        and not l.startswith("| Subklaim")]
bad_rows = [l.split("|")[1].strip() for l in rows if l.split("|")[2].strip() not in tiers]
check("STATUS.md: tiap baris berstatus tepat satu dari empat tingkat", rows and not bad_rows, ", ".join(bad_rows))
listed = re.findall(r"\| (snippets/[a-z0-9-]+\.md)", status)
actual = sorted("snippets/" + p.name for p in (ROOT / "snippets").glob("*.md"))
check("STATUS.md: ke-17 snippet terdaftar tepat sekali", sorted(listed) == actual, f"{len(listed)} terdaftar")

# --- mock Node ---
node = find_node()
for berkas, label in (("cache-image-mock.test.js", "mock cache-image: urutan terbit meninggalkan rect yatim, perbaikan tidak"),
                      ("receipt-reader.test.js", "mock reader kuitansi: bentuk terdokumentasi sah, basi terdeteksi"),
                      ("dev-status-mock.test.js", "mock setter devStatus: menolak tanpa bukti, baca balik memeriksa isi")):
    if node is None:
        check(label, False, "node tidak ditemukan")
        continue
    rc, out, err = run([node, f"tests/{berkas}"])
    check(label, rc == 0, out.strip().splitlines()[-1] if out.strip() else err.strip()[:80])

gagal = [n for n, ok in results if not ok]
print(f"\nRINGKASAN: {len(results) - len(gagal)}/{len(results)} lulus")
if gagal:
    print("GAGAL:", "; ".join(gagal))
sys.exit(1 if gagal else 0)
