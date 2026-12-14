# Grid auto-layout - layoutMode 'GRID' untuk katalog kartu dan bento

Status: **TERDOKUMENTASI 14 Des 2026** (run cron REL A - Kapasitas Baru).
Riset baru, bukan kandidat lama: inventaris nol menyebut `GRID`, dan builder
nyata hanya mengenal aliran satu arah (`al()` di `code-v97.js` menulis
`layoutMode` dari parameter; pemakaian terpasang `VERTICAL`/`HORIZONTAL`;
`grep GRID|gridColumn|gridRow` atas `~/workspace/snugcall-figma/plugin/*.js`
14 Des 2026 = nol hasil). Akibatnya permukaan dua dimensi selama ini harus
disusun dari frame baris bersarang di dalam kolom, atau wrap horizontal yang
tidak menjamin kolom sejajar antarbaris.
Eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang
mengubah file Figma). Nol kuota MCP.

## Masalah yang ditutup

Katalog kartu (strip delapan demo Gandeng, kartu produk Zelmira) dan bento
atau dashboard (Utopy OS, Task) adalah layout dua dimensi: kolom harus
sejajar, baris bertambah saat item bertambah, dan kadang satu item harus
merentang dua sel. Wrap horizontal tidak memberi itu: item yang lebih lebar
menggeser awal baris berikutnya, dan tidak ada span. Grid memberi sel,
track, dan span sebagai struktur, dan handoff-nya sejalan dengan CSS grid
(`fr` untuk track fleksibel).

## Sumber

Resmi (diakses 14 Des 2026):
- Help Center, "Use the grid auto layout flow":
  https://help.figma.com/hc/articles/31289469907863
  Grid untuk bento, dashboard, editorial, tabel; objek bisa span beberapa
  sel; jumlah baris bawaan `auto` (baris kosong terhapus); span mensyaratkan
  anak **Fill container** lalu Column span / Row span; posisi otomatis
  bawaan mengisi kiri-ke-kanan dari baris atas, matikan bila sel kosong
  harus dipertahankan; track Fill memakai satuan fraksional `fr`.
- Help Center, "Guide to auto layout in Figma":
  https://help.figma.com/hc/en-us/articles/360040451373-Guide-to-auto-layout-in-Figma
  Tiga aliran: Vertical, Horizontal, Grid. Grid tidak wrap; objek ditempatkan
  di sel dan bisa span. Beda dari layout guides (alat bantu visual saja).
- Plugin API, `gridRowCount`:
  https://developers.figma.com/docs/plugins/api/properties/nodes-gridrowcount/
  Hanya untuk frame `layoutMode` `"GRID"`. Nilai kurang dari 1 melempar
  error; mengurangi baris yang terisi anak melempar error; baris baru
  bawaan `GridTrackSize` tipe `"FLEX"`. Menulis `gridRowCount` saat
  `gridAutoTracks` `"ROWS"` melempar error.
- Plugin API, `gridAutoTracks`:
  https://developers.figma.com/docs/plugins/api/properties/nodes-gridautotracks/
  `'NONE' | 'ROWS'`. `"NONE"` bawaan: jumlah baris dari `gridRowCount`.
  `"ROWS"`: baris ditambah otomatis saat anak ditambahkan dan dihapus saat
  baris kosong.
- Plugin API, `gridItemsPositioning`:
  https://developers.figma.com/docs/plugins/api/properties/nodes-griditemspositioning/
  `'MANUAL' | 'ROW_AUTO_FLOW'`. `"MANUAL"` bawaan di API: anak diam di sel
  tempatnya diletakkan, pakai `setGridChildPosition` atau `appendChildAt`.
  `"ROW_AUTO_FLOW"`: anak mengisi sel berikutnya urutan baris-mayor seperti
  CSS `grid-auto-flow: row`; `setGridChildPosition` melempar error di mode
  ini, urutan diubah lewat `insertChild`.
- Plugin API, `setGridChildPosition`:
  https://developers.figma.com/docs/plugins/api/properties/nodes-setgridchildposition/
  `setGridChildPosition(rowIndex: number, columnIndex: number): void`,
  indeks berbasis 0; di luar batas atau sel terisi melempar error.
  PERINGATAN: contoh kode di halaman resmi itu sendiri basi, ia menulis
  `child2.setGridPosition(1, 0)` dan mendeklarasikan `child2` dua kali.
  Nama kanonis adalah tanda tangan halamannya, `setGridChildPosition`;
  contohnya jangan disalin.
- Plugin API, `gridRowSizes`:
  https://developers.figma.com/docs/plugins/api/properties/nodes-gridrowsizes/
  Track diubah lewat objek `GridTrackSize` yang dikembalikan
  `gridRowSizes` / `gridColumnSizes`: tulis `type` dulu, baru `value`
  (contoh resmi: `type = 'FIXED'`, lalu `value = 100`).
- Plugin API, Version 1 Update 120 (terbit 6 Nov 2025):
  https://developers.figma.com/docs/plugins/updates/2025/11/06/version-1-update-120/
  Frame `GRID` mendukung `'HUG'` untuk `layoutSizingHorizontal` /
  `layoutSizingVertical` dan sebagai tipe `GridTrackSize`; nilai `FLEX`
  selain 1 didukung dan setara `fr` CSS. JEBAKAN: grid yang dibuat di UI
  Figma Design bawaan container dan track-nya `HUG`, tetapi grid yang
  dibuat lewat Plugin API bawaan container-nya `FIXED` dan track-nya
  `FLEX`. Perubahan perilaku: menulis `value` hanya otomatis mengubah tipe
  jadi `'FIXED'` bila tipe sebelumnya `'HUG'`, bukan lagi dari `'FLEX'`.
- Plugin API, ComponentNode (indeks properti grid):
  https://developers.figma.com/docs/plugins/api/ComponentNode/
  `gridColumnCount`, `gridRowGap`, `gridColumnGap` (gap antarbaris dan
  antarkolom), `gridColumnSizes`, `appendChildAt(node, rowIndex,
  columnIndex)`, serta di anak langsung: `gridRowSpan`, `gridColumnSpan`,
  `gridRowAnchorIndex` dan `gridColumnAnchorIndex` (hanya-baca).

## Aturan pakai (keputusan, bukan ringkasan docs)

1. **Katalog kartu = pasangan otomatis.** `gridAutoTracks = 'ROWS'` +
   `gridItemsPositioning = 'ROW_AUTO_FLOW'`. Dua-duanya, bukan satu: yang
   pertama menambah baris, yang kedua mengisi sel urutan baca. Di mode ini
   jangan pernah menulis `gridRowCount` dan jangan memanggil
   `setGridChildPosition`; keduanya melempar error. Urutan kartu = urutan
   layer, jadi susun array sumber dalam urutan baca dan jangan mengandalkan
   posisi visual lama.
2. **Bento dan dashboard = manual.** `gridItemsPositioning = 'MANUAL'`
   (bawaan API) + `appendChildAt` atau `setGridChildPosition` + span.
   Sel kosong yang disengaja hanya bertahan di mode ini. Span mensyaratkan
   anak Fill container di kedua sumbu yang direntang; di builder kita itu
   `layoutSizingHorizontal = 'FILL'` / `layoutSizingVertical = 'FILL'`
   (pola `FILL` sudah dipakai `code-v97.js` baris 488 dan 494 untuk
   auto-layout biasa; di grid wajib dibuktikan baca-balik di sesi build).
3. **Tulis sizing eksplisit, jangan percaya bawaan.** Karena bawaan API
   (`FIXED` + `FLEX`) berlawanan dengan bawaan UI (`HUG`), helper selalu
   menulis `layoutSizingHorizontal/Vertical` container dan `type`+`value`
   tiap track. Grid yang terlihat benar sesudah dibuat tangan di UI bisa
   berubah perilaku saat dibangun ulang plugin bila sizing-nya tidak
   dinyatakan.
4. **Jumlah kolom dari breakpoint, bukan dari perangkat.** Mengikuti
   Best Practice #19 (12 Des): frame katalog menyebut breakpoint-nya dan
   jumlah kolom per breakpoint dinyatakan di spek (mis. compact 1 atau 2,
   medium 2, expanded 3 atau 4 untuk kartu demo). Grid tidak punya
   auto-fit yang dinyatakan resmi; tiap breakpoint dibangun eksplisit,
   jangan menjanjikan kolom menyesuaikan sendiri.
5. **Bukan untuk layar satu kolom.** Layar SnugCall tetap kolom
   `VERTICAL` (#16). Grid masuk hanya bila ada dua sumbu yang harus
   sejajar; memaksakan grid ke daftar satu kolom menambah track dan span
   tanpa hasil, dan mengaburkan audit kolom yang sudah terbukti.

## Snippet

```js
// grid-auto-layout: dua mode, jangan dicampur dalam satu frame.
// Mode katalog: baris otomatis + isi urutan baca. Mode bento: manual + span.
function setTracks(sizes, spec) {
  // spec: [{ type: 'FLEX'|'FIXED'|'HUG', value?: number }, ...]
  spec.forEach((t, i) => {
    if (!sizes[i]) throw new Error('track ' + i + ' tidak ada; naikkan count dulu');
    sizes[i].type = t.type;              // type DULU
    if (t.value !== undefined) sizes[i].value = t.value; // baru value
  });
}

function makeCardGrid(name, columns, gap, cards) {
  const g = figma.createFrame();
  g.name = name;
  g.layoutMode = 'GRID';
  g.gridColumnCount = columns;
  g.gridAutoTracks = 'ROWS';             // baris mengikuti jumlah kartu
  g.gridItemsPositioning = 'ROW_AUTO_FLOW';
  g.gridColumnGap = gap;
  g.gridRowGap = gap;
  g.layoutSizingHorizontal = 'FIXED';    // eksplisit, bukan bawaan diam-diam
  g.layoutSizingVertical = 'HUG';
  setTracks(g.gridColumnSizes, Array(columns).fill({ type: 'FLEX', value: 1 }));
  // JANGAN menulis g.gridRowCount di sini: melempar error saat ROWS.
  for (const card of cards) {
    g.appendChild(card);                 // urutan array = urutan baca
    card.layoutSizingHorizontal = 'FILL';
  }
  return g;
}

function makeBentoGrid(name, columns, rows, gap, placements) {
  // placements: [{ node, row, col, rowSpan?, colSpan? }, ...] indeks 0-based
  const g = figma.createFrame();
  g.name = name;
  g.layoutMode = 'GRID';
  g.gridColumnCount = columns;
  g.gridRowCount = rows;                 // sah: gridAutoTracks tetap 'NONE'
  g.gridItemsPositioning = 'MANUAL';     // sel kosong disengaja bertahan
  g.gridColumnGap = gap;
  g.gridRowGap = gap;
  g.layoutSizingHorizontal = 'FIXED';
  g.layoutSizingVertical = 'HUG';
  setTracks(g.gridColumnSizes, Array(columns).fill({ type: 'FLEX', value: 1 }));
  setTracks(g.gridRowSizes, Array(rows).fill({ type: 'HUG' }));
  for (const p of placements) {
    g.appendChildAt(p.node, p.row, p.col);
    p.node.layoutSizingHorizontal = 'FILL'; // syarat span menurut Help Center
    p.node.layoutSizingVertical = 'FILL';
    if (p.colSpan) p.node.gridColumnSpan = p.colSpan;
    if (p.rowSpan) p.node.gridRowSpan = p.rowSpan;
  }
  return g;
}

// Audit baca-balik: struktur, bukan kesan visual.
function auditGrid(g) {
  const track = (s) => s.type + (s.value !== undefined ? ':' + s.value : '');
  return {
    name: g.name,
    layoutMode: g.layoutMode,
    columns: g.gridColumnCount,
    rows: g.gridRowCount,
    autoTracks: g.gridAutoTracks,
    positioning: g.gridItemsPositioning,
    columnGap: g.gridColumnGap,
    rowGap: g.gridRowGap,
    columnTracks: g.gridColumnSizes.map(track),
    rowTracks: g.gridRowSizes.map(track),
    children: g.children.map((c) => ({
      name: c.name,
      row: c.gridRowAnchorIndex,       // hanya-baca
      col: c.gridColumnAnchorIndex,    // hanya-baca
      rowSpan: c.gridRowSpan,
      colSpan: c.gridColumnSpan,
    })),
  };
}
```

## Dampak konkret

Build permukaan katalog atau bento berikutnya (strip delapan demo Gandeng
atau dashboard Utopy) dibangun sebagai satu frame `GRID`, bukan frame baris
bersarang: menambah demo kesembilan cukup menambah satu kartu ke array,
baris ketiga lahir sendiri, dan kolom tetap sejajar walau tinggi kartu
berbeda. Handoff ke Dany menyebut `grid-template-columns: repeat(n, 1fr)`
dan gap yang sama, bukan menebak dari posisi piksel. Audit mendapat angka
baru: jumlah track, mode positioning, dan peta sel tiap anak dari
`gridRowAnchorIndex`/`gridColumnAnchorIndex`.

## Batas jujur

- Belum dieksekusi di file mana pun; status TERDOKUMENTASI, bukan TERBUKTI.
  Perilaku `layoutSizingHorizontal = 'FILL'` pada anak grid dan urutan
  tulis span terhadap `appendChildAt` wajib dibuktikan baca-balik.
- Halaman resmi tidak menyatakan batas plan untuk grid; Help Center
  menyebut edit access saja. Batas Starter untuk grid tidak diklaim.
- Contoh resmi `setGridChildPosition` mengandung nama metode basi
  (`setGridPosition`); hanya tanda tangannya yang dipakai di sini.
- Tidak ada auto-fit atau minmax yang dinyatakan resmi; lebar minimum kartu
  per breakpoint tetap keputusan spek, bukan perilaku grid.

## Kriteria TERBUKTI

Di sesi build bersama Dany: satu katalog nyata dibangun dengan
`makeCardGrid`, baca-balik `auditGrid` cocok dengan spek (kolom, gap,
track `FLEX:1`, peta sel urutan baca), kartu ditambah satu dan baris baru
muncul tanpa menyentuh kartu lain, run ke-2 menghasilkan audit identik,
dan satu item bento span 2 kolom terbukti lewat `gridColumnSpan` baca-balik
serta terlihat merentang di kanvas.
