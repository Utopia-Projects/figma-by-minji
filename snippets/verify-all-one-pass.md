# Verify-all: satu run verifikasi, satu traversal bersama

Status: **TERDOKUMENTASI 21 Nov 2026** (run cron REL B: Efisiensi Eksekusi).
Entri playbook: Efisiensi #12.

CATATAN PUTARAN PERBAIKAN ROAST (Desember 2026, temuan 11): kerangka di
bawah ini masih kerangka. Kelima fungsi auditnya (auditStyles, auditCTA,
auditWiring, auditDumpcheck, auditSpecs) masih berupa komentar, belum
pernah ditulis penuh, dan blok yang benar-benar jalan di kerangka lama
adalah penghapusan node log. Status jujurnya: RANCANGAN untuk runtime
plugin. Padanan yang bisa dijalankan hari ini atas dump JSON adalah
tools/census.py, tools/cta_check.py, tools/token_audit.py, dan
tools/gate.py (satu traversal data per alat, keluaran JSON, tanpa
menghapus node apa pun dari berkas desain). Aturan 4 di bawah (hapus
log sebelum gather) berlaku hanya untuk implementasi plugin bila
kelak ditulis; jalur tools tidak menghapus apa pun dan tidak menulis
ke berkas desain. Konflik baseline yang dulu hidup di sini (Alur 1
13 vs 14) diselesaikan dengan versi: 13 pada baseline v9.7, 14 sesudah
Splash Dark masuk, total 57; lihat docs/kasus-regresi-snugcall.md.

## Masalah yang diukur (dari skrip audit yang ada hari ini)

Verifikasi satu rebuild penuh hari ini = **5 plugin sekali-jalan = 5 sesi computer-use**,
masing-masing dengan traversal-nya sendiri (semua dibaca 21 Nov 2026 dari file yang ada):

| Skrip | Traversal / await per run |
|---|---|
| `audit-styles-v2.js` | 1× `figma.root.findAllWithCriteria({ types: ["TEXT"] })` root-wide (1005 node) + `getLocalTextStylesAsync()` |
| `cta-audit-all.js` | 1× walk rekursif page 01 + **57× `f.findAll(() => true)`** (satu sapuan subtree penuh per frame layar) + `await getMainComponentAsync()` **berurutan per instance Button (±150 CTA)** + `findAllWithCriteria({ types: ["TEXT"] })` per node yang diperiksa |
| `probe-wires.js` | 1× walk rekursif async seluruh page 01 + `figma.getNodeById` per destinasi reaksi (25 reaksi) |
| `dumpcheck.js` | `fm.findAllWithCriteria(TEXT)` + `page.findOne` + `page.findAll(TEXT && characters === …)`: 3 traversal |
| `check-specs.js` | `findOne(SPECS)` + `b.findAllWithCriteria(TEXT)`: 2 traversal |

Total: 5 sesi, 57 sapuan per-frame + 5+ sapuan page/root, ±150 `await` berurutan.
Biaya sebenarnya bukan milidetik traversal-nya: melainkan **satu sesi computer-use per
skrip** (buka Figma, jalankan plugin, baca toast/log) untuk jawaban yang sama-sama
membaca file yang sama.

## Dasar dokumentasi resmi

- `node.findAllWithCriteria` ditambahkan "for much faster document traversal when
  searching by node types": Figma, Version 1, Update 41, 12 Jan 2022 -
  https://developers.figma.com/docs/plugins/updates/2022/01/12/version-1-update-41/
  (di halaman yang sama: `figma.skipInvisibleInstanceChildren` membuat traversal dokumen
  "much faster"). `findAll` / `findOne` / `findAllWithCriteria` "Searches this entire
  subtree": halaman `ComponentNode`, Developer Docs -
  https://developers.figma.com/docs/plugins/api/ComponentNode/
- `InstanceNode.getMainComponentAsync(): Promise<ComponentNode | null>`: typings resmi
  `@figma/plugin-typings` -
  https://app.unpkg.com/@figma/plugin-typings@1.97.0/files/plugin-api.d.ts
- Batching `Promise.all` untuk panggilan async independen = prinsip yang sama dengan
  entri Efisiensi #10 (`loadFontAsync` paralel; tips resmi: "to load multiple fonts at
  the same time, you may find `Promise.all` helpful"). Diterapkan di sini ke
  `getMainComponentAsync`: itu penerapan prinsip #10 ke method lain, BUKAN tips resmi
  Figma untuk method ini; dilabeli apa adanya.

## Aturan

**Satu run verifikasi pasca-rebuild = satu plugin `verify-all.js`: satu gather, lima
audit sebagai fungsi murni atas hasil gather, satu node log gabungan.**

1. **Gather sekali**: satu walk rekursif sinkron atas `figma.root` (semua page),
   mengunjungi tiap node tepat sekali, dalam urutan dokumen (depth-first, sama dengan
   urutan `findAll(() => true)`):
   - `framesByFlow`: Map section → frame layar (pola `SCREEN` yang sama dengan
     `cta-audit-all.js`, `/^([SM]\d{2}[A-Z]?|Splash)\b/`).
   - `nodesByFrame`: Map frame layar → SEMUA descendant-nya, dalam urutan walk
     (menggantikan 57× `f.findAll(() => true)`).
   - `reactions`: daftar `{ node, reaction }` untuk tiap node yang punya `reactions`.
   - `idToNode`: Map id → node (menggantikan `getNodeById` per destinasi wire).
   - `allText`: daftar semua node TEXT (menggantikan sapuan TEXT root-wide
     `audit-styles-v2.js` + sapuan FLOW MAP `dumpcheck.js` + sapuan board SPECS
     `check-specs.js`: ketiganya memfilter dari daftar yang sama).
   - `specsBoard`: node board SPECS (page 02), dicatat saat walk menemukannya.
   - Sekali `await figma.getLocalTextStylesAsync()` (untuk audit styles).
   - `loadAllPagesAsync()` sekali di awal, sebagai jaring pengaman (per Efisiensi #8).
2. **Audit sebagai fungsi murni**: kelima audit yang ada berjalan di atas struktur
   gather, tanpa traversal baru:
   - **Styles**: dari `allText` + `getLocalTextStylesAsync()`: total style, total teks,
     nempel, Roboto-belum, non-Roboto, mixed (aturan hitung identik `audit-styles-v2.js`).
   - **CTA**: dari `nodesByFrame` + aturan deviasi D1–D5 yang tidak berubah; komponen
     utama SEMUA instance Button diselesaikan dulu dengan SATU
     `await Promise.all(instances.map(...getMainComponentAsync...))` (tiap panggilan
     dibungkus try/catch → `null`, meniru perilaku `try { mc = await … } catch {}`
     yang ada), baru pemeriksaan D1–D5 jalan sinkron. Lookup TEXT per instance/frame
     = filter dari bucket frame-nya, bukan `findAllWithCriteria` baru.
   - **Wiring**: dari `reactions` + `idToNode`; destinasi yang id-nya tidak ada di
     map (di luar page yang di-walk) jatuh ke `figma.getNodeById` sebagai fallback.
     Filter S11/S14/S17 sama dengan `probe-wires.js`.
   - **Dumpcheck**: dari `allText` + `framesByFlow`: dua potong teks FLOW MAP
     (alur 3 "Bantuan (S11) dari tombol", alur 4 "SATU pintu gabungan") + label
     "Kontrol mengambang" vs frame S17.
   - **SPECS**: dari `allText` yang ancestor-nya `specsBoard`: daftar style ADA/HILANG,
     teks terbawah, luber.
3. **Satu keluaran**: satu node teks `VERIFY-LOG` di page 01 (menggantikan
   `CTA-AUDIT-LOG`; node log lama per audit TIDAK ditulis lagi) + satu notify ringkas
   berisi kelima total. Kelima skrip lama TETAP disimpan sebagai fallback pemeriksaan
   tertarget: verify-all adalah gerbang default pasca-rebuild, bukan penghapusan.
4. **Hapus node log lama SEBELUM gather, bukan sesudah hitung.** Ini memperbaiki
   urutan `cta-audit-all.js` (yang menghapus log lama sesudah audit, di saat tulis):
   node log adalah node TEXT: kalau masih ada saat gather, ia ikut terhitung di audit
   styles dan total teks naik 1 per run. Verify-all menghapus `VERIFY-LOG` lama (dan
   mencatat bila menemukan sisa `CTA-AUDIT-LOG` / `CENSUS-LOG`) sebelum walk dimulai,
   supaya denominator stabil antar run.

## Kerangka (bukan plugin jadi: ditulis penuh di sesi build)

```js
// verify-all.js: READ-ONLY kecuali housekeeping satu node log VERIFY-LOG.
(async () => {
  try {
    await figma.loadAllPagesAsync();
    const p1 = figma.root.children.find(p => p.name === "01_Flows");
    // (4) hapus log lama SEBELUM gather: denominator styles harus stabil.
    for (const t of p1.findAllWithCriteria({ types: ["TEXT"] }))
      if (t.name === "VERIFY-LOG" || t.name === "CTA-AUDIT-LOG" || t.name === "CENSUS-LOG") t.remove();

    // (1) GATHER: satu walk, semua page.
    const SCREEN = /^([SM]\d{2}[A-Z]?|Splash)\b/;
    const framesByFlow = new Map(), nodesByFrame = new Map();
    const reactions = [], idToNode = new Map(), allText = [];
    let specsBoard = null, curFrame = null, curFlow = null;
    const walk = (n) => {
      idToNode.set(n.id, n);
      if (n.type === "TEXT") allText.push(n);
      if (n.name && n.name.indexOf("SPECS") === 0) specsBoard = n;
      if (n.reactions && n.reactions.length)
        for (const r of n.reactions) reactions.push({ node: n, reaction: r });
      for (const c of n.children || []) {
        if (c.type === "SECTION") { const prev = curFlow; curFlow = c.name; walk(c); curFlow = prev; }
        else if (c.type === "FRAME" && SCREEN.test(c.name) && (curFlow || n.type === "PAGE")) {
          const key = curFlow || "LUAR-SECTION";
          if (!framesByFlow.has(key)) framesByFlow.set(key, []);
          framesByFlow.get(key).push(c);
          const prev = curFrame; curFrame = c; nodesByFrame.set(c, []);
          walk(c); curFrame = prev;
        } else { if (curFrame) nodesByFrame.get(curFrame).push(c); walk(c); }
      }
    };
    for (const p of figma.root.children) walk(p);
    const styles = await figma.getLocalTextStylesAsync();

    // (2) AUDIT: fungsi murni atas hasil gather (aturan hitung tiap skrip lama
    //     disalin apa adanya; hanya sumber datanya yang diganti).
    //   auditStyles(allText, styles)        -> "STYLES style=44 teks=1005 ..."
    //   auditCTA(framesByFlow, nodesByFrame) -> butuh main components dulu:
    //     const insts = [...nodesByFrame.values()].flat().filter(n => n.type === "INSTANCE");
    //     const mains = await Promise.all(insts.map(async nd => {
    //       try { return await nd.getMainComponentAsync(); } catch { return null; }
    //     }));
    //     ...lalu D1-D5 sinkron, dengan Map instance->main.
    //   auditWiring(reactions, idToNode)    -> "WIRING total=25 ..."
    //   auditDumpcheck(allText, framesByFlow)
    //   auditSpecs(allText, specsBoard)
    // (3) SATU keluaran: node VERIFY-LOG + satu notify berisi kelima total.
  } catch (e) { figma.notify("ERROR: " + e.message, { timeout: 10000 }); }
  finally { figma.closePlugin(); }
})();
```

Catatan kerangka: `nodesByFrame` di atas menyimpan descendant dalam urutan walk -
urutan yang sama dengan `findAll(() => true)` per frame, supaya baris log CTA
identik dengan `CTA-AUDIT-LOG` lama (diverifikasi dengan diff pada run pertama,
lihat kriteria TERBUKTI).

## Batas keras

- `figma.skipInvisibleInstanceChildren` TETAP MATI di verify-all: denominator harus
  sebanding baseline (styles 1005, CTA 150/0, wiring 25), alasan yang sama dengan
  Efisiensi #8. Aturan #7 (flag NYALA untuk dump/probe) TIDAK berlaku di sini.
- Read-only: JANGAN panggil `commitUndo()` / `triggerUndo()` (per Efisiensi #9
  batas (b)): satu-satunya tulis adalah hapus + tulis node log `VERIFY-LOG`,
  housekeeping yang sama dengan yang sudah dilakukan `cta-audit-all.js`.
- Jangan jadikan verify-all alasan menghapus kelima skrip lama sebelum run pertama
  verify-all mereproduksi SEMUA baseline (lihat bawah). Fallback tertarget tetap
  dibutuhkan bila satu audit di verify-all dicurigai.
- `Promise.all` untuk `getMainComponentAsync` HANYA untuk panggilan independen yang
  hasilnya tidak saling bergantung. Jangan diperluas ke setter berurutan
  (`setTextStyleIdAsync`, `setReactionsAsync`): tanpa panduan resmi, jangan ditebak
  (prinsip yang sama dengan Efisiensi #10).
- Walk manual atas `children` mengunjungi himpunan node yang sama dengan
  `findAll(() => true)`: tapi JANGAN mencampur keduanya di satu run: satu sumber
  (walk) untuk semua audit, supaya tidak ada dua definisi "semua node".

## Kriteria TERBUKTI (uji live di sesi build)

Satu run `verify-all.js` di file SnugCall mereproduksi SEMUA baseline sekaligus,
tanpa satu pun angka berubah:

- Styles: 44 style / 1005 teks / 1003 nempel / Roboto-belum 0 / non-Roboto 2 / mixed 0.
- CTA: subtotal Alur 1 = 13 frame / 15 CTA / 0 deviasi; TOTAL 57 frame / 150 CTA /
  0 deviasi; baris log CTA identik (diff) dengan `CTA-AUDIT-LOG` terakhir.
- Wiring: total 25 reaksi; daftar wire S11/S14/S17 sama dengan `probe-wires.js`.
- Dumpcheck: ketiga cek `true` ("alur3-S17", "alur4-pintuBantuan", "labelKonektorS17: ada").
- SPECS: luber 0, daftarStyle ADA, CaptionMedium / Eyebrow / Label 16/24 ketiganya `true`.
- Run ke-2 memberi angka IDENTIK (idempotensi log: `VERIFY-LOG` lama terhapus
  pre-gather, total teks tidak naik).
