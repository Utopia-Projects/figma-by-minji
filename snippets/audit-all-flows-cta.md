# Audit CTA seluruh file: satu skrip, 5 alur

KOREKSI PUTARAN PERBAIKAN ROAST (Desember 2026): regex di cuplikan kode
di bawah sudah disamakan ke versi live `cta-audit-all.js`
(`/^([SM]\d{2}[A-Z]?|Splash)\b/`); versi terbit sebelumnya masih memakai
regex lama sehingga Splash Dark dan nama bersufiks seperti S04B lolos
dari hitungan. Toast penutup juga diganti: versi lama menulis "AUDIT OK"
tanpa syarat, bahkan ketika log memuat FRAME-COUNT-MISMATCH. Kini toast
menyebut GAGAL bila ada mismatch atau deviasi, dan teksnya menegaskan
hasil audit ini bukan putusan kelayakan desain. Kasus penuhnya:
docs/kasus-regresi-snugcall.md. Baseline Alur 1 berversi: 13 frame pada
baseline v9.7 (sebelum Splash Dark), 14 frame sesudah Splash Dark masuk;
total file 57. Angka di bawah dibaca dengan versi build-nya masing-masing.

Status: TERDOKUMENTASI 7 Nov 2026 (run cron REL B: Efisiensi Eksekusi).
**AUDIT TERBUKTI 7 Nov 2026** (sesi perintah Dany, read-only): baseline Alur 1
tereproduksi PERSIS (13 frame / 15 CTA / 0 deviasi / 41 instance); sapuan penuh
56 frame / 150 CTA / 221 instance, **2 deviasi** (Alur 2: S06 Error START_TIME
"Periksa status" 135px; Alur 3: S14 Diagnostics empty "Bagikan file" 117px,
keduanya D1-hug). Implementasi live: `~/workspace/minji/cta-audit-all.js` +
reader terfilter `cta-log-reader-dev.js`.
**LOOP PENUH TERBUKTI 7 Nov 2026** (vonis Athena): probe rekursif
(`frame-probe.js`) membuktikan frame ke-57 = "Splash / Brand moment (Dark)"
- varian Dark layar Splash tanpa awalan kode, bukan frame hilang; regex audit
+ fix dipatch tambah `Splash`. Fix: 2 diperbaiki / 148 patuh / 0 gagal.
Re-audit: **57 frame / 150 CTA / 0 deviasi / 221 instance** (Alur 1 = 14 frame
/ 15 CTA / 0 dev, Splash Dark 0 CTA). Mismatch TUTUP. Cleanup diperluas
mencakup PROBE-LOG.

## Masalah yang dipecahkan (terukur, dari log eksekusi terakhir)

Audit CTA 5 Nov 2026 (`~/workspace/minji/cta-audit.js`) hard-code cakupannya
ke Alur 1 saja:

```js
const scr = n => /^S0[0-4]B?\b/.test(n);   // S00–S04B saja
```

Hasilnya: 13 frame / 15 CTA / 7 deviasi, diperbaiki jadi 0 deviasi, builder
dipatch jadi v9.7. Tapi lognya sendiri mencatat: "Pola yang sama mungkin ada
di state frame alur lain: belum diaudit." Total frame layar file = 57 (audit
v8), jadi **44 frame di alur 2–5 belum pernah diaudit CTA-nya**: dan menutup
gap itu dengan cara lama berarti 4 salinan skrip + 4 sesi computer-use
(tulis → run → baca log → verifikasi) untuk pertanyaan yang sama.

Aturan baru: **satu skrip audit menyapu semua section dalam satu run**,
hasil dikelompokkan per section. Skrip di bawah ini = `cta-audit.js` yang
sama persis (aturan deviasi D1–D5 tidak berubah satu baris pun), hanya
filter cakupannya diganti dari regex nama-frame menjadi section.

## Sumber resmi (URL dicatat, bukan karangan)

- `figma.root.findAll`: "Searches the entire document tree."
  https://developers.figma.com/docs/plugins/api/properties/DocumentNode-findall/
- `figma.loadAllPagesAsync()`: memuat semua page ke memori; mengaktifkan
  `findAll` / `findOne` / `findAllWithCriteria`.
  https://developers.figma.com/docs/plugins/api/figma/
- Dynamic page loading (GA 21 Feb): "For backward compatibility, Figma
  loads all pages in the document before attempting to run an extension
  (a plugin or widget)": jadi di manifest saat ini (TANPA field
  `"documentAccess"`), `loadAllPagesAsync()` adalah jaring pengaman no-op,
  bukan syarat. Panggilan itu baru WAJIB bila manifest kelak berisi
  `"documentAccess": "dynamic-page"`, karena `findAll`/`findOne` melempar
  tanpa itu.
  https://developers.figma.com/docs/plugins/updates/page/6/
- Manifest plugin Minji saat ini (`~/workspace/snugcall-figma/plugin/
  manifest.json`): `{"api":"1.0.0","editorType":["figma"], ...}`: TIDAK
  ada field `documentAccess`. Jadi klaim di atas berlaku untuk file ini.

## Dua keputusan yang sengaja dicatat (bukan kelalaian)

1. **`loadAllPagesAsync()` TETAP dipanggil** meski no-op di manifest saat
   ini: supaya skrip ini tetap jalan bila manifest kelak diganti ke
   dynamic-page. Menghapusnya menghemat nol waktu (page sudah dimuat
   sebelum plugin jalan) tapi menghilangkan jaring pengaman.
2. **`figma.skipInvisibleInstanceChildren` TETAP MATI di audit ini.**
   Aturan 4 Nov (pakai flag di dump/probe) TIDAK berlaku di sini: angka
   audit ini harus sebanding dengan baseline 5 Nov (Alur 1: 13 frame /
   15 CTA / 0 deviasi pasca-fix). Flag aktif mengubah denominator
   (`findAll` melewati anak instance tak tampak), jadi perbandingan ke
   baseline jadi bohong. Bila suatu saat flag dinyalakan di audit ini,
   subtotal Alur 1 wajib tetap 15 CTA / 0 deviasi: bila berubah, yang
   salah flag-nya, bukan file-nya.

## Snippet: plugin audit satu-run seluruh file

```js
// CTA AUDIT: SELURUH FILE (5 alur): read-only + satu scratch log node
// Pengganti cta-audit.js (5 Nov 2026) yang hard-code /^S0[0-4]B?/ (Alur 1 saja).
// Aturan deviasi D1–D5 IDENTIK dengan audit 5 Nov: angka Alur 1 harus
// mereproduksi baseline (13 frame / 15 CTA / 0 deviasi pasca-fix v9.7).
// Gate-compliant: setCurrentPageAsync, closePlugin di finally, catch -> notify.
(async () => {
  try {
    await figma.loadAllPagesAsync(); // no-op di manifest saat ini (tanpa documentAccess); jaring pengaman bila manifest kelak dynamic-page
    const page = figma.root.children.find(p => p.name === "01_Flows");
    if (!page) { figma.notify("ERROR: page 01_Flows tidak ditemukan", { timeout: 8000 }); return; }
    await figma.setCurrentPageAsync(page);

    const SCREEN = /^([SM]\d{2}[A-Z]?|Splash)\b/; // frame layar: S00-S17 + M01-M03, utama & state, + Splash (samakan dengan skrip live cta-audit-all.js)
    const EXPECTED_FRAMES = 57;           // total frame layar, angka audit v8
    const lines = [];
    const norm = s => s.replace(/\s*\/\s*/g, "/");
    const hex = c => "#" + [c.r, c.g, c.b].map(v => Math.round(v * 255).toString(16).padStart(2, "0")).join("").toUpperCase();

    // Kumpulkan frame layar per section (section = satu alur).
    // Frame layar di luar section mana pun dilaporkan sebagai LUAR-SECTION,
    // bukan dibuang diam-diam.
    const framesByFlow = new Map();
    const walk = (n, flow) => {
      for (const c of n.children || []) {
        if (c.type === "SECTION") walk(c, c.name);
        else if (c.type === "GROUP") walk(c, flow);
        else if (c.type === "FRAME" && SCREEN.test(c.name)) {
          const key = flow || "LUAR-SECTION";
          if (!framesByFlow.has(key)) framesByFlow.set(key, []);
          framesByFlow.get(key).push(c);
        }
      }
    };
    walk(page, null);

    let totFrames = 0, totCTA = 0, totDev = 0, totInst = 0;
    for (const [flow, frames] of framesByFlow) {
      let nCTA = 0, nDev = 0, nInst = 0;
      lines.push("FLOW=" + flow + " FRAMES=" + frames.length);
      for (const f of frames) {
        const nodes = f.findAll(() => true);
        for (const nd of nodes) {
          const flags = [];
          let kind = null, label = "", w = 0, h = 0;
          if (nd.type === "INSTANCE") {
            nInst++;
            let mc = null;
            try { mc = await nd.getMainComponentAsync(); } catch (e) { }
            if (mc && /^Button\//.test(norm(mc.name))) {
              kind = norm(mc.name).replace("Button/", "");
              w = Math.round(nd.width); h = Math.round(nd.height);
              const ts = nd.findAllWithCriteria({ types: ["TEXT"] });
              const t = ts[0];
              if (t) {
                label = t.characters.slice(0, 22);
                if (t.textAlignHorizontal !== "CENTER") flags.push("D5-align:" + t.textAlignHorizontal);
                if (t.absoluteBoundingBox && nd.absoluteBoundingBox) {
                  const dc = Math.round((t.absoluteBoundingBox.x + t.absoluteBoundingBox.width / 2) - (nd.absoluteBoundingBox.x + nd.absoluteBoundingBox.width / 2));
                  if (Math.abs(dc) > 2) flags.push("D2-center:" + dc);
                }
              }
              // Deviasi substantif: HUG (penyakitnya) atau lebar != kolom 312.
              // FILL/FIXED pada 312 di parent non-auto-layout = patuh (FILL tak bermakna di luar auto-layout).
              if (nd.layoutSizingHorizontal === "HUG") flags.push("D1-hug");
              if (w !== 312) flags.push("D1-w:" + w);
              if (/^Primary/.test(kind) && h !== 56) flags.push("D3-h:" + h);
              if (kind === "Secondary" && h !== 48) flags.push("D3-h:" + h);
            }
          } else if (nd.type === "FRAME") {
            // custom (non-instance) button suspects: named button/cta, or pill-shaped solid frame with 1 text
            let insideInst = false, p = nd.parent;
            while (p && p !== f) { if (p.type === "INSTANCE") { insideInst = true; break; } p = p.parent; }
            if (!insideInst) {
              const ts = nd.findAllWithCriteria({ types: ["TEXT"] });
              const named = /button|cta|tombol/i.test(nd.name);
              const pill = nd.height >= 40 && nd.height <= 64 && nd.width >= 120 && ts.length === 1 &&
                Array.isArray(nd.fills) && nd.fills.length && nd.fills[0].type === "SOLID";
              if (named || pill) {
                kind = "CUSTOM";
                w = Math.round(nd.width); h = Math.round(nd.height);
                if (ts[0]) label = ts[0].characters.slice(0, 22);
                flags.push("D4-custom");
                if (Array.isArray(nd.fills) && nd.fills[0] && nd.fills[0].type === "SOLID") flags.push("fill:" + hex(nd.fills[0].color));
                flags.push("pad:" + [nd.paddingTop, nd.paddingRight, nd.paddingBottom, nd.paddingLeft].join("/"));
              }
            }
          }
          if (kind) {
            nCTA++;
            if (flags.length) nDev++;
            lines.push([f.name.slice(0, 30), kind, w + "x" + h, label, flags.join(",") || "OK"].join("|"));
          }
        }
      }
      lines.push("FLOW-TOTAL " + flow + " CTA=" + nCTA + " DEV=" + nDev + " INST=" + nInst);
      totFrames += frames.length; totCTA += nCTA; totDev += nDev; totInst += nInst;
    }

    // Central components check (page 02): sama seperti audit 5 Nov
    const page2 = figma.root.children.find(p => /^02_/.test(p.name));
    if (page2) {
      const comps = page2.findAllWithCriteria({ types: ["COMPONENT"] }).filter(c => /^Button\//.test(norm(c.name)));
      for (const c of comps) {
        lines.push(["COMP", norm(c.name), Math.round(c.width) + "x" + Math.round(c.height),
          "pad:" + [c.paddingTop, c.paddingRight, c.paddingBottom, c.paddingLeft].join("/"),
          "counter:" + c.counterAxisAlignItems].join("|"));
      }
    }

    lines.push("TOTAL FRAMES=" + totFrames + " CTA=" + totCTA + " DEV=" + totDev + " INST=" + totInst);
    const mismatch = totFrames !== EXPECTED_FRAMES;
    if (mismatch) {
      lines.push("FRAME-COUNT-MISMATCH: dapat " + totFrames + ", harapan " + EXPECTED_FRAMES + ": frame hilang/tambah/nama berubah, JANGAN lanjut fix sebelum dicek");
    }
    const log = lines.join("\n");
    let tnFont = { family: "Roboto", style: "Regular" };
    try { await figma.loadFontAsync(tnFont); }
    catch (e) { tnFont = { family: "Inter", style: "Regular" }; await figma.loadFontAsync(tnFont); }
    const old = page.findAllWithCriteria({ types: ["TEXT"] }).filter(t => t.name === "CTA-AUDIT-LOG");
    old.forEach(t => t.remove());
    const tn = figma.createText();
    tn.name = "CTA-AUDIT-LOG";
    tn.fontName = tnFont;
    tn.fontSize = 12;
    tn.characters = log;
    tn.x = -4200; tn.y = 0;
    page.appendChild(tn);
    // Toast BUKAN putusan: bunyi gagal wajib keluar bila cakupan meleset
    // atau ada deviasi. Kelayakan desain diputuskan gerbang geometri dan
    // token (SKILL.md bagian 6), bukan audit nama ini.
    if (mismatch || totDev > 0) {
      figma.notify("AUDIT CTA GAGAL: " + totFrames + " frame, " + totDev + " baris deviasi" + (mismatch ? ", CAKUPAN MELESET" : "") + ". Ini bukan putusan desain; lihat log.", { timeout: 10000 });
    } else {
      figma.notify("AUDIT CTA SELESAI TANPA DEVIASI: " + totFrames + " frame, " + totCTA + " CTA. Ini bukan putusan desain.", { timeout: 10000 });
    }
  } catch (e) {
    figma.notify("ERROR: " + e.message, { timeout: 10000 });
  } finally {
    figma.closePlugin();
  }
})();
```

## Verifikasi di sesi build berikutnya (termurah dulu)

1. Jalankan skrip ini sekali. Subtotal Alur 1 wajib mereproduksi baseline
   sesuai versi file-nya: 13 frame / 15 CTA / 0 deviasi pada baseline
   v9.7 (sebelum Splash Dark), atau 14 frame / 15 CTA / 0 deviasi pada
   file sesudah Splash Dark masuk, dengan total file 57. Bila tidak,
   skripnya yang salah: jangan sentuh file sebelum subtotal ini cocok.
2. Angka alur 2–5 keluar lengkap (44 frame sisanya). Tiap deviasi di sana
   diperbaiki dengan pola yang sama seperti fix 5 Nov (resize instance ke
   lebar kolom 312 + sejajarkan x), lalu audit ulang sampai DEV=0 file-wide.
3. `FRAME-COUNT-MISMATCH` tidak boleh muncul; bila muncul, selidiki dulu
   (frame hilang/tambah/nama berubah) sebelum fix apa pun.
4. Node log scratch (CTA-AUDIT-LOG) dibuang dari file sesudah dibaca,
   seperti audit 5 Nov.
5. Baru sesudah 1–2 lulus, status naik TERBUKTI di playbook + inventaris,
   dan builder v9.7 dikonfirmasi cukup (atau dipatch bila pola deviasi baru
   ditemukan di alur lain).
