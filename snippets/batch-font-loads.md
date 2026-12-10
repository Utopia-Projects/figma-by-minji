# Batch font loads — muat font sekali di awal, paralel (TERDOKUMENTASI 13 Nov 2026, run REL B)

Sumber resmi: Figma Plugin API, `loadFontAsync` — https://developers.figma.com/docs/plugins/api/properties/figma-loadfontasync/
(dibaca 13 Nov 2026; kutipan persis di bawah).

## Yang dikatakan dokumentasi resmi

1. "The result of loading a font is cached, so calling `loadFontAsync` won't re-fetch
   the same font from disk. Therefore, calling `loadFontAsync` on every frame would
   be perfectly ok."
2. "However, note that `loadFontAsync` returns a Promise. Even a Promise resolves
   immediately, it still needs to round-trip to the JavaScript event loop. So you
   probably shouldn't call `loadFontAsync` on the same font repeatedly inside a loop."
3. "Tip: to load multiple fonts at the same time, you may find `Promise.all` helpful."
4. "You can pass a `FontNameInput` and omit `style` to load every style of the family
   in one call. This works for both variable and static families".

## Keadaan builder SnugCall saat ini (dicek 13 Nov 2026, `~/workspace/snugcall-figma/plugin/code.js`)

- **Jalur panas sudah benar.** `txt()` (dipakai ~1005 node teks) adalah fungsi SINKRON
  dan tidak memanggil `loadFontAsync` sama sekali — ia memakai `FONTS[weight]` yang
  sudah dimuat di awal run. Ditambah `font()` punya value-cache `styleCache[key]`:
  sesudah satu gaya berhasil dimuat, panggilan berikutnya kembali tanpa `await`
  font apa pun. Jadi peringatan dokumen soal "jangan panggil berulang di dalam loop"
  TIDAK berlaku ke `txt()` — tidak ada yang perlu diperbaiki di sana.
- **Sisa borosnya ada di dua tempat, dua-duanya pemuatan PERTAMA (cache miss):**
  - (a) `loadFonts()` baris 75: empat `await` BERURUTAN untuk bobot 400/500/600/700.
    Masing-masing adalah fetch pertama dari disk → biaya = JUMLAH keempat latensi.
  - (b) `discoverStyleDefs()` baris ~127: di dalam loop atas 1005 node teks, setiap
    kelas baru (44 kelas di file SnugCall) memicu satu `await loadFontAsync`
    berurutan → sampai 44 `await` berurutan yang tersebar di tengah loop.
  - (c) Pola yang sama di skrip fixer sekali-jalan (`flowmap-fix*.js`,
    `flowmap-rewrite.js`): `for (const sg of segs) { await loadFontAsync(sg.fontName) }`
    — font yang sama di-`await` ulang per segmen.

## Aturan

**Semua `loadFontAsync` untuk gaya yang SUDAH DIKETAHUI daftarnya dilakukan SEKALI,
paralel, SEBELUM loop yang memakainya — tidak pernah `await` di dalam loop atas node.**

## Aplikasi 1 — `loadFonts()`: 4 await berurutan → satu `Promise.all`

```js
// SEBELUM (code.js baris 75): biaya = latensi 400 + 500 + 600 + 700
async function loadFonts() { for (const w of ["400", "500", "600", "700"]) FONTS[w] = await font(w); }

// SESUDAH: biaya = latensi TERLAMBAT SATU gaya saja; fallback Roboto→Inter di dalam
// font() tidak berubah, dan tiap bobot memakai kunci styleCache yang berbeda,
// jadi tidak ada race pada kunci yang sama. Semantik gagalnya identik:
// font() hanya melempar bila kedua keluarga gagal di semua preferensi gaya.
async function loadFonts() {
  await Promise.all(["400", "500", "600", "700"].map(async (w) => { FONTS[w] = await font(w); }));
}
```

## Aplikasi 2 — `discoverStyleDefs()`: kumpulkan dulu, muat sekali

```js
// SEBELUM: di dalam loop 1005 node, tiap kelas baru langsung await (sampai 44x berurutan).
// SESUDAH: dua fase — fase 1 hanya mengumpulkan kelas distinct (tanpa await),
// fase 2 satu Promise.all untuk semua gaya yang belum termuat.
const seen = new Map(); // "Roboto|SemiBold" -> { family, style }
for (const n of nodes) {
  if (tsInInstance(n)) continue;
  const c = tsClassOf(n);
  if (!c || c.family !== "Roboto") continue;
  const nm = tsStyleName(c);
  if (!defs[nm] && !seen.has(c.family + "|" + c.style))
    seen.set(c.family + "|" + c.style, { family: c.family, style: c.style });
}
await Promise.all([...seen.values()].map((f) =>
  figma.loadFontAsync(f).catch(() => {})));
// ...lalu bangun defs seperti semula (tanpa loadFontAsync di dalam loop).
```

Catatan kejujuran: pemuatan di discovery TETAP dipertahankan (bukan dihapus) — `ensureTextStyles`
kemudian mengeset `st.fontName = d.fontName`, dan kode yang terbukti jalan di v9.6
memuat fontnya di discovery. Yang diubah hanya URUTAN (paralel, di luar loop), bukan
keberadaan pemuatan. Jangan klaim pemuatan itu tidak perlu sebelum ada bukti resmi.

## Aplikasi 3 — skrip fixer: dedupe nama font, satu `Promise.all` sebelum loop

```js
// SEBELUM (flowmap-fix*.js / flowmap-rewrite.js):
//   for (const sg of segs) { try { await figma.loadFontAsync(sg.fontName); } catch (e) {} }
// SESUDAH — kumpulkan dulu, muat sekali:
const fonts = [...new Set(segs.map((s) => s.fontName.family + "|" + s.fontName.style))]
  .map((k) => { const [family, style] = k.split("|"); return { family, style }; });
await Promise.all(fonts.map((f) => figma.loadFontAsync(f).catch(() => {})));
for (const sg of segs) { /* ...tanpa loadFontAsync lagi... */ }
```

## Batas keras

- Aturan ini KHUSUS `loadFontAsync`. `setTextStyleIdAsync` per node di
  `applyTextStyles()` tetap berurutan — tidak ada panduan resmi untuk
  memparalelkan setter itu, jangan ditebak.
- Jangan ganti pola ini dengan `loadFontAsync({ family: "Roboto" })` (tanpa style,
  memuat SEMUA gaya keluarga dalam satu panggilan — didokumentasikan, berlaku untuk
  keluarga statis juga) tanpa keputusan terpisah: itu memuat gaya yang tidak pernah
  dipakai builder, dan merusak struktur fallback Roboto→Inter di `font()`. Opsi ini
  dicatat sebagai alternatif resmi, bukan pola yang diadopsi.
- `font()` value-cache tetap dipertahankan: ia yang membuat `txt()` nol-`await`
  sesudah pemanasan. `Promise.all` di atas TIDAK menggantikan cache — keduanya
  bekerja bersama (paralel untuk pemuatan pertama, cache untuk pemakaian berulang).

## Kriteria TERBUKTI

Uji live di sesi build bersama Dany (run riset dilarang menyentuh file Figma):
rebuild penuh v9.8 dengan ketiga aplikasi di atas menghasilkan audit yang IDENTIK
dengan v9.6/v9.7 (44 style / 1005 teks / 1003 nempel / probe wiring 25 / dumpcheck
lolos) — angka sama membuktikan paralelisasi tidak mengubah hasil, hanya urutan
pemuatan. Waktu run dicatat sebelum/sesudah bila Figma menampilkannya; tanpa angka
waktu pun, kesamaan audit + hilangnya 44 await berurutan dari discovery adalah
bukti polanya diterapkan.
