// Uji mock Node: reader kuitansi (snippets/shared-plugin-data-audit-receipts.md).
// Kode diambil LANGSUNG dari blok js pertama di snippet, bukan salinan.
const fs = require("fs");
const path = require("path");
const md = fs.readFileSync(path.join(__dirname, "../snippets/shared-plugin-data-audit-receipts.md"), "utf8");
const blocks = [...md.matchAll(/```js\n([\s\S]*?)```/g)].map(m => m[1]);
const helpers = blocks.find(b => b.includes("function readFrameReceipt"));
const reader = blocks.find(b => b.includes("function readAllReceipts"));
if (!helpers || !reader) { console.log("GAGAL: blok kode tidak ditemukan"); process.exit(1); }

let gagal = 0;
const cek = (nama, ok) => { console.log((ok ? "LULUS " : "GAGAL ") + nama); if (!ok) gagal++; };

function mkFrame(name, store) {
  return {
    name, type: "FRAME", parent: { type: "SECTION" },
    setSharedPluginData(ns, k, v) { store[name + ns + k] = v; },
    getSharedPluginData(ns, k) { return store[name + ns + k] || ""; },
  };
}
const store = {};
const frames = ["S01 / Awal", "S02 / Tengah", "Catatan bebas"].map(n => mkFrame(n, store));
const root = { setSharedPluginData() {}, getSharedPluginData() { return ""; } };
const figma = { root, currentPage: { findAll: fn => frames.filter(fn) }, notify() {} };
const fn = new Function("figma", helpers + "\n" + reader +
  "\nreturn { stampFrameReceipt, readFrameReceipt, readAllReceipts, SCREEN_RE };");
const api = fn(figma);

const bentukDok = { builder: "v9.8", cta: { found: 3, deviations: 0 }, wiring: { reactions: 1 },
  styles: { attached: 22, total: 22 }, ts: "2026-12-02T01:30:00+07:00" };
api.stampFrameReceipt(frames[0], bentukDok);
const r1 = api.readFrameReceipt(frames[0]);
cek("bentuk yang didokumentasikan dibaca sah (bukan corrupt)", r1 && !r1.corrupt && r1.builder === "v9.8");

api.stampFrameReceipt(frames[1], { builder: "v9.8", cta: 3, wiring: 1, styles: 22, ts: 1764700000 });
cek("bentuk angka datar (lama) dinyatakan corrupt", api.readFrameReceipt(frames[1]).corrupt === true);

frames[1].setSharedPluginData("snugcall", "verify", "{ bukan json");
cek("JSON rusak = corrupt", api.readFrameReceipt(frames[1]).corrupt === true);
frames[1].setSharedPluginData("snugcall", "verify", JSON.stringify({ v: 1, frame: "NAMA LAIN", ...bentukDok }));
cek("identitas frame tidak cocok = corrupt", api.readFrameReceipt(frames[1]).corrupt === true);
frames[1].setSharedPluginData("snugcall", "verify", JSON.stringify({ v: 1, frame: "S02 / Tengah", ...bentukDok, ts: "bukan tanggal" }));
cek("ts tidak terbaca = corrupt", api.readFrameReceipt(frames[1]).corrupt === true);
cek("frame tanpa kuitansi = null", api.readFrameReceipt(frames[2]) === null);

api.stampFrameReceipt(frames[1], Object.assign({}, bentukDok, { builder: "v9.7" }));
let all = api.readAllReceipts();
cek("readAllReceipts memakai regex layar: 'Catatan bebas' tidak dihitung", all.frames === 2);
cek("tanpa expected tidak ada klaim basi", all.stale === 0 && all.stamped === 2);
all = api.readAllReceipts({ builder: "v9.8" });
cek("expected.builder: builder lain dihitung basi (1 dari 2)", all.stale === 1);
all = api.readAllReceipts({ notBefore: "2026-12-03T00:00:00+07:00" });
cek("expected.notBefore: ts lebih lama dihitung basi (2 dari 2)", all.stale === 2);

console.log(gagal ? "ADA YANG GAGAL" : "SEMUA LULUS");
process.exit(gagal ? 1 : 0);
