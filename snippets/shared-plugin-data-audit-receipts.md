# Kuitansi audit tak terlihat: shared plugin data di node

Status: **TERDOKUMENTASI 2 Des 2026** (run cron REL A: Kapasitas Baru).
Menutup celah pola log-di-file (#15) dan keterbatasan audit notify-only (#17).
Eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang mengubah file Figma). Nol kuota MCP.

## Masalah yang ditutup

Pola kuitansi audit Minji selama ini punya dua ujung yang sama-sama bermasalah:

1. **Log sebagai node teks di kanvas (#15, DIAG-LOG/WIRE-LOG).** Hasil audit tertulis di file supaya bisa dibaca kapan pun: tapi node teks itu mengotori kanvas, ikut terhitung di census teks (baseline 1005), dan wajib dihapus sesudahnya (pola dump #18: node DUMP wajib dihapus).
2. **Audit notify-only (#17).** Sesudah teguran Dany, kuitansi verifikasi dilarang tinggal di file; audit dialihkan ke toast notify. Toast hilang begitu sesi selesai: run berikutnya tidak bisa membaca hasil audit run sebelumnya tanpa mengulang seluruh verifikasi.

Kapasitas ini: kuitansi audit ditulis sebagai **metadata tak terlihat yang menempel di node**: bukan node kanvas. Satu plugin (builder, verify-all) menulisnya; plugin lain (audit terpisah, sesi build berikutnya) membacanya dengan namespace yang sama. Tidak ada node baru, tidak ada teks baru, census tidak bergerak.

## Sumber

Resmi: Plugin API Figma, diakses 2 Des 2026:
- Halaman `setSharedPluginData`: https://developers.figma.com/docs/plugins/api/properties/nodes-setsharedplugindata/
  - Tanda tangan: `setSharedPluginData(namespace: string, key: string, value: string): void`.
  - "Lets you store custom information on any node or style, **public** to all plugins. The total size of your entry (`namespace`, `key`, `value`) cannot exceed 100 kB."
  - Namespace: "A unique string to identify your plugin and avoid key collisions with other plugins. The namespace must be at least 3 alphanumeric characters."
  - Value: "If you want to store a value type other than a string, encode it as a JSON string first via `JSON.stringify` and `JSON.parse`. If you set the value to the empty string (\"\"), the key/value pair is removed."
  - "Any data you write using this API will be readable by any plugin. The intent is to allow plugins to interoperate with each other."
  - Didukung antara lain: DocumentNode, FrameNode, PageNode, SectionNode, ComponentNode, ComponentSetNode, InstanceNode, TextNode, Variable, VariableCollection (daftar lengkap di halaman).
- Halaman `ConnectorNode` (dibaca di run yang sama, lihat Batas): `figma.createConnector` dinyatakan "only available in FigJam": konektor native TIDAK tersedia untuk file Figma Design; geometri konektor manual #7 tetap kanonis.

Industri [komunitas]: Tokens Studio, "Shared Plugin Data" (docs.tokens.studio/open-source/shared-data):
- Tokens Studio menyimpan token di namespace shared `tokens` di document root supaya plugin lain bisa membaca; nilai besar di-compress + di-chunk karena batas 100 kB per key. Pola ini membuktikan data shared plugin bertahan di file (save/duplikat) dan dipakai produksi oleh plugin besar: bukan sekadar penyimpanan sesi.

Tidak ada sumber [komunitas] yang dipakai untuk perilaku inti API; semua klaim tanda tangan/batas dari halaman resmi.

## Bagian 1: Helper stamp / baca / hapus (`snugcall` namespace)

Namespace: `snugcall` (≥3 karakter alfanumerik, mengidentifikasi keluarga alat SnugCall: builder, patcher, audit, verify-all: bukan satu plugin id). Satu key per frame: `verify`. Satu key di document root: `verify-summary`.

```js
// --- Kuitansi audit tak terlihat (TERDOKUMENTASI 2 Des 2026; snippet snippets/shared-plugin-data-audit-receipts.md) ---
const RECEIPT_NS = "snugcall";
const RECEIPT_KEY = "verify";          // per frame layar
const RECEIPT_SUMMARY_KEY = "verify-summary"; // di figma.root

// Stempel satu frame layar dengan hasil auditnya. receipt = objek JSON kecil (lihat bentuk di bawah).
function stampFrameReceipt(frame, receipt) {
  const payload = JSON.stringify(Object.assign({ v: 1, frame: frame.name }, receipt));
  frame.setSharedPluginData(RECEIPT_NS, RECEIPT_KEY, payload);
  // Baca-balik: yang Figma simpan harus sama persis dengan yang ditulis.
  return frame.getSharedPluginData(RECEIPT_NS, RECEIPT_KEY) === payload;
}

// Baca kuitansi satu frame. Mengembalikan objek, atau null bila tidak ada kuitansi.
// VALIDASI (temuan roast 12, diselaraskan ke bentuk terdokumentasi di bawah):
// bentuk yang dikenal = v 1, frame sama dengan nama frame, builder string
// non-kosong, ts string ISO yang terbaca Date.parse, cta {found, deviations},
// wiring {reactions}, styles {attached, total}, semua angka berhingga.
// Bentuk lain = corrupt. Kesegaran TIDAK ditentukan di sini: reader tidak
// tahu build yang sedang berjalan; pemanggil memberi `expected` ke
// readAllReceipts (lihat di bawah).
const isObj = x => x !== null && typeof x === "object" && !Array.isArray(x);
const isNum = x => typeof x === "number" && isFinite(x);
function readFrameReceipt(frame) {
  const raw = frame.getSharedPluginData(RECEIPT_NS, RECEIPT_KEY);
  if (!raw) return null;
  let obj;
  try { obj = JSON.parse(raw); } catch (e) { return { v: 0, corrupt: true, raw: raw }; }
  const sah = isObj(obj) && obj.v === 1 && obj.frame === frame.name
    && typeof obj.builder === "string" && obj.builder.length > 0
    && typeof obj.ts === "string" && !isNaN(Date.parse(obj.ts))
    && isObj(obj.cta) && isNum(obj.cta.found) && isNum(obj.cta.deviations)
    && isObj(obj.wiring) && isNum(obj.wiring.reactions)
    && isObj(obj.styles) && isNum(obj.styles.attached) && isNum(obj.styles.total);
  return sah ? obj : { v: 0, corrupt: true, raw: raw };
}

// Hapus kuitansi satu frame. Nilai "" menghapus pasangan key/value (kalimat resmi).
function clearFrameReceipt(frame) {
  frame.setSharedPluginData(RECEIPT_NS, RECEIPT_KEY, "");
  return frame.getSharedPluginData(RECEIPT_NS, RECEIPT_KEY) === "";
}

// Ringkasan satu run verify-all di document root (bukan node kanvas).
function stampSummary(summary) {
  const payload = JSON.stringify(Object.assign({ v: 1 }, summary));
  figma.root.setSharedPluginData(RECEIPT_NS, RECEIPT_SUMMARY_KEY, payload);
  return figma.root.getSharedPluginData(RECEIPT_NS, RECEIPT_SUMMARY_KEY) === payload;
}

function readSummary() {
  const raw = figma.root.getSharedPluginData(RECEIPT_NS, RECEIPT_SUMMARY_KEY);
  if (!raw) return null;
  try { return JSON.parse(raw); } catch (e) { return { v: 0, corrupt: true, raw: raw }; }
}
```

Bentuk isi `verify` per frame (angka dari audit yang sudah ada: BUKAN ditebak, diisi fungsi audit di sesi build):

```js
// Contoh isi (bentuk saja; angka diisi audit nyata):
// { builder: "v9.8", cta: { found: 3, deviations: 0 }, wiring: { reactions: 1 },
//   styles: { attached: 22, total: 22 }, ts: "2026-12-02T01:30:00+07:00" }
```

Bentuk isi `verify-summary` di root (ringkasan verify-all #12, satu objek):

```js
// { builder: "v9.8", frames: 57, cta: { found: 150, deviations: 0 },
//   wiring: 25, styles: { styles: 44, texts: 1005, attached: 1003 },
//   dumpcheck: "lolos", specsOverflow: 0, ts: "2026-12-02T01:30:00+07:00" }
```

## Bagian 2: Reader audit (plugin terpisah, baca-saja)

Reader ini TIDAK menulis apa pun. Dipakai sesi build berikutnya untuk menjawab "apakah file ini sudah terverifikasi, dan oleh build mana?" tanpa mengulang lima audit.

```js
// --- Reader kuitansi audit (TERDOKUMENTASI 2 Des 2026; baca-saja, tanpa commitUndo/triggerUndo) ---
const SCREEN_RE = /^([SM]\d{2}[A-Z]?|Splash)\b/; // regex layar kanonis (satu bentuk di seluruh repo)

// expected (opsional): { builder: "v9.8", notBefore: "2026-12-02T00:00:00+07:00" }.
// Bila diberikan, kuitansi dengan builder berbeda atau ts lebih lama dari
// notBefore dihitung BASI (stale). Tanpa expected, reader tidak membuat klaim
// kesegaran sama sekali.
function readAllReceipts(expected) {
  const frames = figma.currentPage.findAll(n =>
    n.type === "FRAME" && n.parent && n.parent.type === "SECTION" && SCREEN_RE.test(n.name));
  const rows = [];
  let missing = 0, corrupt = 0, stale = 0;
  for (const f of frames) {
    const r = readFrameReceipt(f);
    if (!r) { missing++; rows.push({ frame: f.name, receipt: null }); }
    else if (r.corrupt) { corrupt++; rows.push({ frame: f.name, receipt: "CORRUPT" }); }
    else {
      const basi = !!expected && ((expected.builder && r.builder !== expected.builder)
        || (expected.notBefore && Date.parse(r.ts) < Date.parse(expected.notBefore)));
      if (basi) stale++;
      rows.push({ frame: f.name, builder: r.builder, cta: r.cta, wiring: r.wiring, styles: r.styles, stale: basi });
    }
  }
  const summary = readSummary();
  const stamped = frames.length - missing - corrupt;
  figma.notify("RECEIPTS: frames=" + frames.length + " stamped=" + stamped
    + " missing=" + missing + " corrupt=" + corrupt + " stale=" + stale
    + " summary=" + (summary ? JSON.stringify(summary) : "null"));
  return { frames: frames.length, stamped, missing, corrupt, stale, summary, rows };
}
```

Catatan pemakaian:
- `readAllReceipts` menyapu frame anak langsung section: pola yang sama dengan audit CTA (#8) dan verify-all (#12). Bila suatu saat frame layar tidak lagi anak section, selektornya ikut berubah di sini, bukan di helper.
- `getSharedPluginDataKeys(RECEIPT_NS)` tersedia bila suatu saat key bertambah (mis. `export` untuk #20/#25): reader menghitung key tanpa harus tahu namanya dulu.
- Kuitansi TIDAK ikut census teks: bukan node, tidak punya `characters`, tidak mengubah baseline 1005. Verifikasi angka ini di sesi build: census sebelum dan sesudah stamp harus tetap 1005.

## Penerapan konkret di SnugCall (v9.8)

1. **Verify-all satu-pass (#12) menulis kuitansi, bukan node VERIFY-LOG.** Sesudah kelima audit murni selesai di atas satu gather, `verify-all.js` memanggil `stampFrameReceipt` per frame + `stampSummary` di root, lalu notify seperti biasa. Tidak ada node log baru di kanvas; tidak ada urutan "hapus node log lama SEBELUM gather" yang dulu memperbaiki #12: karena tidak ada node log.
2. **Sesi build berikutnya membaca dulu, mengulang hanya yang perlu.** Reader memberi tahu frame mana yang belum terstempel (mis. frame baru sesudah rebuild parsial) dan build mana yang menstempel sisanya. Audit penuh tetap diulang bila builder berubah; kuitansi hanya menghemat tanya "apakah ini sudah diverifikasi?".
3. **Yang TIDAK berubah.** Angka audit tetap dihitung dari node nyata (bukan dipercaya dari kuitansi); kuitansi hanya salinan hasil. Toast notify tetap ada (prinsip #17 soal keterbacaan saat itu juga). `devStatus` (#21) tetap sinyal handoff yang terlihat; kuitansi adalah jejak audit untuk agent, bukan untuk Dany di panel.

## Batas (jujur)

- **Kebijakan #17: keputusan Dany belum ada.** Prinsip #17 melarang kuitansi verifikasi tinggal di file; kapasitas ini menyimpannya secara tak terlihat. Bedanya nyata (tidak mengotori kanvas, tidak tampil di Dev Mode, tidak ikut export), tapi tetap data yang menetap di file. Sampai Dany memberi vonis, **aliran default: stamp → baca-balik di sesi yang sama → clear sebelum sesi berakhir** (helper `clearFrameReceipt` + `""` di root). Persistensi antar-sesi HANYA sesudah vonis Dany: snippet ini tidak mengubah #17 sendiri.
- **Batas 100 kB per entri (resmi).** Ringkasan verify-all ~2 kB, kuitansi per frame <1 kB: jauh di bawah batas. Bila suatu saat kuitansi menyimpan dump teks panjang, chunking ala Tokens Studio [komunitas] yang dipakai, bukan satu entri raksasa.
- **Shared = plugin mana pun bisa membaca (resmi: "readable by any plugin").** Jangan simpan apa pun yang rahasia di namespace ini: hanya angka audit + nama builder + timestamp. Token, kunci, dan kredensial TIDAK PERNAH masuk plugin data.
- **Varian privat `setPluginData` / `getPluginData` TIDAK dipakai.** Varian itu privat per plugin id; builder, patcher, dan audit SnugCall berjalan sebagai plugin lokal yang id-nya bisa berbeda antar slot: namespace shared `snugcall` yang menjamin semuanya saling membaca. Catatan konteks alat [komunitas]: di driver Figma Console MCP (`use_figma` / `figma_execute`), `setPluginData` dilaporkan tidak didukung dan shared yang dipakai: satu alasan lagi memilih shared.
- **Kuitansi bisa basi.** Kuitansi tidak tahu bila node diedit manual sesudah stempel (tidak ada stempel waktu node). `readAllReceipts(expected)` membandingkan `builder` dan `ts` dengan `expected` yang diberikan pemanggil (builder yang sedang berjalan dan batas waktu); kuitansi yang tidak cocok dihitung `stale` dan audit penuh diulang. Tanpa `expected`, reader tidak membuat klaim kesegaran. Tidak ada klaim "terverifikasi selamanya".
- **Perilaku di file duplikat / version history TIDAK diverifikasi.** Klaim ketahanan hanya dari pola produksi Tokens Studio [komunitas]; uji live di sesi build mencatat apakah kuitansi ikut saat file diduplikat: bila tidak ikut, itu dicatat sebagai batas, bukan kegagalan.

## Dampak konkret

Build v9.8: verify-all satu-pass (#12) tidak lagi menulis node VERIFY-LOG ke kanvas; hasil lima audit tersimpan sebagai metadata tak terlihat di 57 frame + 1 ringkasan di root, bisa dibaca sesi berikutnya tanpa mengulang verifikasi dan tanpa menambah node teks ke census 1005; aliran default (stamp → baca-balik → clear) menghormati #17 sampai Dany memvonis persistensi.

## Kriteria TERBUKTI

Stamp + baca-balik di file SnugCall asli: 57/57 frame `verify` terbaca identik dengan yang ditulis + `verify-summary` di root terbaca identik + census teks tetap 1005 sebelum dan sesudah stamp + clear bersih (baca-balik `""`, `getSharedPluginDataKeys("snugcall")` kosong) + run ke-2 identik + vonis Dany soal persistensi antar-sesi tercatat di entri ini. Bila Dany menolak persistensi, kriteria tetap lolos untuk aliran sesi (stamp → baca-balik → clear) dan entri ini dicatat sebagai "sesi saja".
