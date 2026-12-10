# Baca kuitansi dulu, lewati audit ulang bila builder tak berubah

Status: **TERDOKUMENTASI 7 Des 2026** (run cron REL B, Efisiensi Eksekusi).
Entri playbook: Efisiensi #16.
Membangun di atas: kapasitas kuitansi #27 (inventaris) + verify-all #12 (Efisiensi).
Eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang mengubah file Figma). Nol kuota MCP.

## Masalah yang diukur

Verify-all (#12) memang sudah satu traversal bersama, tapi tiap kali dipanggil ia tetap
membayar hitung ulang penuh: 1 walk atas `figma.root` + 5 fungsi audit + sekitar 150
`getMainComponentAsync` dalam satu `Promise.all` + 1 `getLocalTextStylesAsync` + 1 tulis
node VERIFY-LOG. Padahal pertanyaan yang sering diajukan sesudah verify-all pertama bukan
"hitung ulang semuanya", melainkan "apakah file ini sudah terverifikasi, dan oleh build
mana?". Tiga momen itu nyata di alur kerja SnugCall:

1. **Gerbang pra-ekspor** (pipeline #20/#25): sebelum 57 render PNG @2x dimulai, ekspor
   butuh jawaban apakah file sudah terverifikasi. Tanpa gerbang ini jawabannya hanya bisa
   didapat dengan menjalankan verify-all penuh lagi.
2. **Verifikasi kedua di sesi yang sama**: operator menjalankan ulang verify-all untuk
   memastikan (mis. sesudah jeda), padahal tidak ada yang berubah di file sejak stempel.
3. **Sesi baru membuka file**: sesi build berikutnya ingin tahu status verifikasi file
   tanpa mengulang lima audit (ini kalimat yang sama dengan yang dijanjikan snippet #27:
   "Sesi build berikutnya membaca dulu, mengulang hanya yang perlu").

Jawaban atas pertanyaan itu sudah tersimpan sebagai kuitansi tak terlihat (#27): 57 kunci
`verify` per frame + 1 `verify-summary` di root. Yang belum ada adalah ATURAN
KEPUTUSANNYA: kapan pembaca boleh percaya kuitansi itu dan melewati hitung ulang, dan
kapan ia wajib menjalankan verify-all penuh. Aturan itu yang ditulis di sini.

## Dasar dokumentasi resmi

Halaman `setSharedPluginData`, dibaca ulang 7 Des 2026 (semua sama dengan yang dikutip
#27 pada 2 Des 2026):

- "Lets you store custom information on any node or style, **public** to all plugins.
  The total size of your entry (`namespace`, `key`, `value`) cannot exceed 100 kB."
- Namespace "must be at least 3 alphanumeric characters."
- Value: "If you want to store a value type other than a string, encode it as a JSON
  string first via `JSON.stringify` and `JSON.parse`. If you set the value to the empty
  string (\"\"), the key/value pair is removed."
- "You can retrieve it later by calling `getSharedPluginData` with the same namespace
  and key. To find all data stored on a node or style in a particular namespace, use
  `getSharedPluginDataKeys`."
- "Any data you write using this API will be readable by any plugin."
- https://developers.figma.com/docs/plugins/api/properties/nodes-setsharedplugindata/

Tidak ada klaim baru dari halaman ini di luar yang sudah dikutip #27; yang baru di sini
adalah gerbang keputusannya, bukan API-nya.

## Aturan

Gerbang `checkReceiptsFresh()` mengembalikan SKIP hanya bila SEMUA kondisi ini terpenuhi.
Satu kondisi gagal berarti RUN: verify-all penuh jalan dan menstempel ulang (bukan audit
parsial, supaya invarian satu traversal #12 tetap utuh).

1. Ringkasan di root ada, terurai sebagai JSON, `v === 1`, dan `builder` sama dengan
   `BUILDER_VERSION` builder yang sedang jalan.
2. Total ringkasan sama persis dengan baseline kanonis: styles 44 style / 1005 teks /
   1003 nempel / Roboto-belum 0 / non-Roboto 2 / mixed 0; CTA 150 ditemukan / 0 deviasi;
   wiring 25; dumpcheck "lolos"; SPECS luber 0.
3. Hitungan frame layar hidup (pola SCREEN yang sama dengan #8/#12) sama dengan 57 dan
   sama dengan `summary.frames`.
4. Tiap frame layar membawa kuitansi `verify` yang terurai, `v === 1`, `builder` sama
   dengan `BUILDER_VERSION`, dan tidak korup.
5. Tidak ada kuitansi yang hilang, korup, atau basi.

SKIP berarti: satu notify berisi builder + ts + total baseline, lalu plugin menutup tanpa
satu pun audit dihitung ulang dan tanpa menulis node VERIFY-LOG (kuitansinya sendiri
adalah catatannya). Biaya SKIP: 1 walk enumerasi + 57 kali `getSharedPluginData` sinkron
+ 1 baca root. Nol `await`, nol hitung audit, nol tulis node.

## Gerbang + konsumen pra-ekspor

```js
// --- verify-or-skip.js (TERDOKUMENTASI 7 Des 2026; snippet figma-snippets/verify-or-skip.md) ---
// Baca-saja. Tidak menulis node, tidak memanggil commitUndo/triggerUndo.
const RECEIPT_NS = "snugcall";
const RECEIPT_KEY = "verify";
const RECEIPT_SUMMARY_KEY = "verify-summary";
// WAJIB sama dengan string versi builder yang sedang jalan. Live hari ini v9.7;
// v9.8 adalah build berikutnya yang membawa verify-all + kuitansi.
const BUILDER_VERSION = "v9.8";
const SCREEN_RE = /^([SM]\d{2}[A-Z]?|Splash)\b/;

// Baseline kanonis verify-all #12. Satu angka meleset saja berarti RUN, bukan SKIP.
const BASELINE = {
  frames: 57,
  styles: { styles: 44, texts: 1005, attached: 1003, robotoUnattached: 0, nonRoboto: 2, mixed: 0 },
  cta: { found: 150, deviations: 0 },
  wiring: 25,
  dumpcheck: "lolos",
  specsOverflow: 0
};

function readSummary() {
  const raw = figma.root.getSharedPluginData(RECEIPT_NS, RECEIPT_SUMMARY_KEY);
  if (!raw) return null;
  try { return JSON.parse(raw); } catch (e) { return { v: 0, corrupt: true, raw: raw }; }
}

function readFrameReceipt(frame) {
  const raw = frame.getSharedPluginData(RECEIPT_NS, RECEIPT_KEY);
  if (!raw) return null;
  try { return JSON.parse(raw); } catch (e) { return { v: 0, corrupt: true, raw: raw }; }
}

// Enumerasi frame layar. Pola yang sama dengan audit CTA (#8) dan verify-all (#12).
// skipInvisibleInstanceChildren TETAP MATI di sini supaya denominator sebanding baseline 57.
function screenFrames() {
  const frames = [];
  for (const page of figma.root.children) {
    if (page.type !== "PAGE") continue;
    for (const section of page.children) {
      if (section.type !== "SECTION") continue;
      for (const f of section.children) {
        if (f.type === "FRAME" && SCREEN_RE.test(f.name)) frames.push(f);
      }
    }
  }
  return frames;
}

function sameStyles(a, b) {
  return a && b
    && a.styles === b.styles && a.texts === b.texts && a.attached === b.attached
    && a.robotoUnattached === b.robotoUnattached && a.nonRoboto === b.nonRoboto
    && a.mixed === b.mixed;
}

// Gerbang keputusan. Mengembalikan { skip: true, summary } atau { skip: false, reason, ... }.
// Alasan selalu bernama supaya RUN berikutnya bisa dicatat, bukan ditebak.
function checkReceiptsFresh() {
  const summary = readSummary();
  if (!summary) return { skip: false, reason: "no-summary" };
  if (summary.corrupt) return { skip: false, reason: "summary-corrupt" };
  if (summary.v !== 1 || summary.builder !== BUILDER_VERSION)
    return { skip: false, reason: "builder-changed", got: summary.builder };
  if (summary.frames !== BASELINE.frames)
    return { skip: false, reason: "summary-frames", got: summary.frames };
  if (!sameStyles(summary.styles, BASELINE.styles))
    return { skip: false, reason: "styles-baseline", got: summary.styles };
  if (!summary.cta || summary.cta.found !== BASELINE.cta.found
      || summary.cta.deviations !== BASELINE.cta.deviations)
    return { skip: false, reason: "cta-baseline", got: summary.cta };
  if (summary.wiring !== BASELINE.wiring)
    return { skip: false, reason: "wiring-baseline", got: summary.wiring };
  if (summary.dumpcheck !== BASELINE.dumpcheck
      || summary.specsOverflow !== BASELINE.specsOverflow)
    return { skip: false, reason: "dumpcheck-specs-baseline" };
  const frames = screenFrames();
  if (frames.length !== BASELINE.frames)
    return { skip: false, reason: "live-frames", got: frames.length };
  let missing = 0, corrupt = 0, stale = 0;
  for (const f of frames) {
    const r = readFrameReceipt(f);
    if (!r) { missing++; continue; }
    if (r.corrupt) { corrupt++; continue; }
    if (r.v !== 1 || r.builder !== BUILDER_VERSION) { stale++; continue; }
  }
  if (missing) return { skip: false, reason: "missing-receipts", missing: missing };
  if (corrupt) return { skip: false, reason: "corrupt-receipts", corrupt: corrupt };
  if (stale) return { skip: false, reason: "stale-receipts", stale: stale };
  return { skip: true, summary: summary, frames: frames.length };
}

function main() {
  const gate = checkReceiptsFresh();
  if (gate.skip) {
    figma.notify("SKIP VERIFY: receipts fresh (builder " + BUILDER_VERSION
      + ", 57/57 stamped, ts " + gate.summary.ts + "), styles 44/1005/1003, CTA 150/0, wiring 25",
      { timeout: 10000 });
    figma.closePlugin();
    return;
  }
  figma.notify("RUN VERIFY: " + gate.reason
    + " (kuitansi tidak segar): jalankan verify-all.js", { timeout: 10000 });
  figma.closePlugin();
}

// Konsumen pertama: gerbang pra-ekspor (pipeline #20/#25). Dijalankan SEBELUM exportAsync
// pertama. Ekspor tidak dimulai sebelum gerbang ini lolos; bila gerbang gagal, ekspor
// ditahan dan verify-all jalan dulu. Ekspor tidak pernah berjalan di atas file yang
// belum terverifikasi dengan cara apa pun.
/*
const gate = checkReceiptsFresh();
if (!gate.skip) {
  figma.notify("EXPORT DITAHAN: " + gate.reason + ": jalankan verify-all.js dulu",
    { timeout: 10000 });
  figma.closePlugin();
  return;
}
// ... lanjut export 57 frame (Efisiensi #14, chunk 8) ...
*/
```

Catatan implementasi:

- `sameStyles` membandingkan per field, bukan `JSON.stringify` atas objek utuh. Urutan
  key di JSON yang tersimpan bisa berbeda dari urutan di `BASELINE`; perbandingan string
  akan gagal palsu, perbandingan field tidak.
- `getSharedPluginDataKeys` TIDAK dipakai untuk keputusan gerbang. Key bisa ada dengan
  isi yang salah; gerbang membaca key persis (`verify`, `verify-summary`) dan memeriksa
  isinya.
- `BUILDER_VERSION` adalah satu konstanta yang wajib sama dengan string versi builder
  yang sedang jalan. Bila builder naik versi tanpa mengubah konstanta ini, gerbang akan
  selalu RUN (aman, hanya boros). Bila konstanta ini diubah tanpa menaikkan builder,
  gerbang akan selalu RUN juga. Tidak ada jalur yang membuat gerbang lolos palsu dari
  konstanta ini.
- Tidak ada jendela kedaluwarsa berbasis waktu yang diklaim. `ts` dicatat dan dilaporkan
  saja. Kuitansi sesi lama dengan builder yang sama tetap lolos gerbang secara mekanis,
  dan justru karena itulah pemakaian lintas sesi menunggu vonis Dany (lihat Batas).

## Batas (jujur)

- **Kuitansi tidak bisa mendeteksi edit tangan sesudah stempel.** Plugin API tidak
  menyediakan versi atau hash node. Gerbang hanya mempercayai `builder` + total +
  `ts`. Karena itu SKIP lintas sesi MENUNGGU vonis Dany atas persistensi (#17,
  ketergantungan yang sama dengan #27). Sampai vonis itu ada, pemakaian lintas sesi
  hanya membaca dan melaporkan ("file ini terverifikasi builder vX pada ts ..."), bukan
  melewati verify-all segar. Di dalam satu sesi SKIP sah hanya bila sesi itu sendiri
  yang menstempel dan tidak ada edit tangan atau rebuild di antaranya; yang menjaminnya
  operator sesi, bukan API.
- **Rebuild membunuh kuitansi.** Builder membuat ulang frame sebagai node baru tanpa
  plugin data, jadi sesudah rebuild apa pun gerbang PASTI gagal (`missing=57`) dan
  verify-all jalan. Ini fitur, bukan cacat: gerbang tidak pernah bisa meloloskan file
  yang baru dibangun ulang.
- **Ganti nama keluar pola menjatuhkan gerbang.** Frame yang diganti namanya keluar dari
  pola SCREEN tidak lagi terhitung frame layar, hitungan hidup turun dari 57, gerbang
  gagal. Ganti nama di dalam pola mempertahankan kuitansinya dan aman, karena hasil
  audit tidak bergantung pada nama kecuali keanggotaan pola.
- **SKIP tidak pernah menulis apa pun.** Tidak ada node VERIFY-LOG, tidak ada refresh
  `ts`. Refresh `ts` atas SKIP akan mencuci kuitansi basi menjadi segar.
- **Gerbang ini tidak menggantikan verify-all.** Ia hanya memutuskan kapan verify-all
  boleh dilewati. Angka audit tetap dihitung dari node nyata oleh verify-all, bukan
  dipercaya dari kuitansi; kuitansi hanya salinan hasil yang sudah dihitung.

## Dampak konkret

Build v9.8: gerbang pra-ekspor (#20/#25) dan verifikasi kedua di sesi yang sama tidak
lagi membayar hitung ulang lima audit. Satu pemanggilan `verify-or-skip.js` menjawab
"apakah file ini sudah terverifikasi, dan oleh build mana?" dengan 1 walk + 57 baca
sinkron + 1 baca root, nol `await`, nol hitung audit, nol tulis node. Verify-all tetap
satu-satunya yang menghitung angka; gerbang ini hanya memutuskan kapan menghitung ulang
tidak perlu.

## Kriteria TERBUKTI

Uji live di sesi build bersama Dany, berurutan:

1. verify-all menstempel 57/57 frame + ringkasan di root (angka sama dengan baseline).
2. Pemanggilan `verify-or-skip.js` segera sesudahnya mencetak SKIP dengan total sama
   dengan baseline (styles 44/1005/1003/0/2/0, CTA 150/0, wiring 25).
3. Satu kuitansi frame dihapus (`setSharedPluginData(ns, "verify", "")`), pemanggilan
   mencetak RUN beralasan `missing=1`, lalu verify-all menstempel ulang 57/57.
4. Rebuild penuh membuat gerbang gagal `missing=57`, lalu verify-all jalan.
5. Vonis Dany soal persistensi lintas sesi tercatat di entri ini (menentukan apakah
   momen ke-3 di atas diizinkan lintas sesi atau tetap sesi saja).
