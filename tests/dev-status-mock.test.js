// Uji mock Node: setter devStatus (snippets/dev-status-ready-for-dev.md).
// Kode diambil langsung dari blok js di snippet. Yang diuji hanya logika murni
// (buildDesc, stampAll, readbackAll); perilaku Figma sungguhan BELUM TERBUKTI.
const fs = require("fs");
const path = require("path");
const md = fs.readFileSync(path.join(__dirname, "../snippets/dev-status-ready-for-dev.md"), "utf8");
const code = [...md.matchAll(/```js\n([\s\S]*?)```/g)].map(m => m[1]).find(b => b.includes("function buildDesc"));
if (!code) { console.log("GAGAL: blok kode tidak ditemukan"); process.exit(1); }
// Buang pemanggilan main() di akhir: tidak ada figma sungguhan di sini.
const pure = code.replace(/main\(\)\.catch[\s\S]*$/, "");
const api = new Function(pure + "\nreturn { buildDesc, stampAll, readbackAll, SCREEN_RE };")();

let gagal = 0;
const cek = (nama, ok) => { console.log((ok ? "LULUS " : "GAGAL ") + nama); if (!ok) gagal++; };
const throwsWith = (f, s) => { try { f(); return false; } catch (e) { return String(e.message).includes(s); } };

const bukti = { putusan: "LOLOS", id_bangun: "cb8631ac363fe837", builder: "v9.8",
  tanggal: "2026-12-02", cta: "150/0", wiring: "25/25" };
const build = { tanggal: "2026-12-02" };
cek("setter menolak bila BUKTI tidak ada", throwsWith(() => api.buildDesc(null, build), "tidak ada"));
cek("setter menolak bila BUKTI tidak lengkap", throwsWith(() => api.buildDesc({ putusan: "LOLOS" }, build), "tidak lengkap"));
cek("setter menolak bila putusan bukan LOLOS", throwsWith(() => api.buildDesc({ ...bukti, putusan: "GAGAL" }, build), "bukan LOLOS"));
cek("setter menolak bukti basi", throwsWith(() => api.buildDesc({ ...bukti, tanggal: "2026-11-07" }, build), "basi"));
const desc = api.buildDesc(bukti, build);
cek("DESC dibangun dari bukti (memuat id bangun dan builder)", desc.includes("cb8631ac") && desc.includes("v9.8"));

const mk = n => ({ name: n, devStatus: null });
const frames = [mk("S01"), mk("S02"), mk("S03")];
let r = api.stampAll(frames, desc);
cek("stamp pertama: 3 distempel", r.stamped === 3 && r.already === 0);
r = api.stampAll(frames, desc);
cek("idempoten: stamp ulang = already 3", r.stamped === 0 && r.already === 3);
frames[1].devStatus = { type: "READY_FOR_DEV", description: "Siap implementasi: builder v9.7 (basi)" };
let rb = api.readbackAll(frames, desc);
cek("baca balik: description basi dihitung stale, bukan siap", rb.ready === 2 && rb.stale === 1);
cek("regex layar kanonis", api.SCREEN_RE.test("Splash / Brand moment (Dark)") && api.SCREEN_RE.test("M01B / X")
  && !api.SCREEN_RE.test("Catatan"));

console.log(gagal ? "ADA YANG GAGAL" : "SEMUA LULUS");
process.exit(gagal ? 1 : 0);
