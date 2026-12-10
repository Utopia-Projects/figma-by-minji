# Pass style akhir satu traversal - gabung discover2 + ensure2 + apply

Status: TERDOKUMENTASI 11 Des 2026 (run cron REL B, Efisiensi #17). Belum dieksekusi di file; pembuktian menunggu sesi build bersama Dany. Nol kuota MCP.

## Masalah terukur (builder nyata, dibaca 11 Des 2026)

Urutan akhir `main()` di `code.js` v9.6 hari ini:

```js
STYLE_DEFS = await discoverStyleDefs();   // traversal TEXT root-wide ke-1, buat daftar SPECS
await ensureTextStyles(STYLE_DEFS);
SPECS_STYLE_LIST = styleListing(STYLE_DEFS);
specs(1240, 40);
await flows(p1);
restoreSplash(...);
const DEFS2 = await discoverStyleDefs();  // traversal ke-2, sekitar 1005 node
await ensureTextStyles(DEFS2);            // getLocalTextStylesAsync + tulis ulang 44 style
const STYLED_N = await applyTextStyles(DEFS2); // traversal ke-3, sekitar 1005 node
```

Biaya yang dibayar dua kali di pass akhir:

1. Dua traversal `figma.root.findAllWithCriteria({ types: ["TEXT"] })` atas himpunan node yang sama, tanpa node teks baru di antaranya. Tiap traversal juga mengulang `tsInInstance(n)` (jalan naik rantai parent) dan `tsClassOf(n)` untuk sekitar 1005 node.
2. `discoverStyleDefs()` kedua memuat ulang font tiap kelas non-kanon: `defs` dimulai dari 7 kelas kanon saja, jadi sekitar 37 kelas ekor panjang memicu `await figma.loadFontAsync(...)` berurutan lagi, padahal font yang sama sudah dimuat di discovery pertama dan di `loadFonts()`.
3. `ensureTextStyles()` kedua menulis ulang properti 44 style yang sama (`name`, `fontName`, `fontSize`, `lineHeight`, kadang `letterSpacing`) walau nilainya identik dengan yang ditulis ensure pertama. Yang benar-benar baru hanyalah kelas yang lahir dari `specs()`, `flows()`, dan `restoreSplash()` sesudah discovery pertama.

Discovery pertama TIDAK dihapus: daftar style di board SPECS harus ada sebelum `specs()` menggambar. Yang digabung hanya pass akhir.

## Dasar resmi

- `findAllWithCriteria` mencari seluruh subtree dan mengembalikan node yang memenuhi kriteria; halaman resminya menyebutnya pencarian yang lebih cepat tapi lebih terbatas dibanding `findAll`, dan jauh lebih cepat lagi bila dipasangkan dengan `skipInvisibleInstanceChildren` pada dokumen besar. Di sini flag itu tetap MATI (denominator census harus sebanding baseline 1005, aturan Efisiensi #8/#12), jadi yang dihemat adalah JUMLAH traversal, bukan kecepatan per traversal. https://developers.figma.com/docs/plugins/api/properties/nodes-findallwithcriteria/
- Penempelan style memakai assignment sinkron `n.textStyleId = st.id` sesuai Efisiensi #15 (manifest tanpa `documentAccess: "dynamic-page"`; font wajib sudah dimuat).
- Pemuatan font mengikuti Efisiensi #10: daftar font yang sudah diketahui dimuat sekali. Snippet ini menambahkan ingatan antar-pass: font yang sudah dimuat di pass mana pun tidak dimuat ulang.

## Aturan

Satu fungsi `finalStylePass()` menggantikan tiga panggilan akhir:

1. Satu traversal TEXT root-wide. Untuk tiap node, hitung kelasnya SEKALI, simpan pasangan `[node, namaStyle]` untuk node Roboto di luar instance, dan kumpulkan definisi kelas ke `defs` (kanon + ekor panjang) dalam jalan yang sama.
2. Font hanya dimuat untuk pasangan family+style yang belum ada di `LOADED_FONTS` (Set per run, diisi `loadFonts()` dan discovery pertama). Pemuatan yang tersisa dilakukan satu `Promise.all`, bukan await berurutan di dalam loop node.
3. `ensure` versi delta: satu `getLocalTextStylesAsync()`, peta nama ke style (bukan `existing.find` linear per definisi), dan properti style hanya ditulis bila nilainya berbeda dari definisi. Style baru tetap dibuat dengan `figma.createTextStyle()`.
4. Apply dari daftar pasangan yang sudah dikumpulkan, tanpa traversal baru: guard `n.textStyleId !== st.id`, assignment sinkron, hitungan `applied` dari baca-balik, persis semantik `applyTextStyles()` lama.
5. Kembalikan `{ defs, applied, created, rewritten, fontLoads }` supaya notify dan audit bisa menyebut angka pass akhir, bukan cuma total.

## Snippet

```js
// Diisi loadFonts() dan discoverStyleDefs() tiap loadFontAsync yang berhasil:
// LOADED_FONTS.add(family + "|" + style)
const LOADED_FONTS = new Set();

async function finalStylePass() {
  try { await figma.loadAllPagesAsync(); } catch (e) {}
  const defs = {};
  for (const c of TS_CANON) defs[c.name] = { name: c.name, fontName: FONTS[c.weight], size: c.size, lh: c.lh, sp: c.spacing || 0, spUnit: "PIXELS" };
  const pairs = []; // [node, namaStyle], urutan dokumen sama dengan traversal lama
  const nodes = figma.root.findAllWithCriteria({ types: ["TEXT"] });
  for (const n of nodes) {
    if (tsInInstance(n)) continue;
    const c = tsClassOf(n);
    if (!c || c.family !== "Roboto") continue;
    const nm = tsStyleName(c);
    if (!defs[nm]) defs[nm] = { name: nm, fontName: { family: c.family, style: c.style }, size: c.size, lh: c.lh, sp: c.sp, spUnit: c.spUnit };
    pairs.push([n, nm]);
  }
  const defList = Object.values(defs);
  // Font: hanya yang belum pernah dimuat run ini, satu Promise.all.
  const needFonts = [...new Map(defList.map(d => [d.fontName.family + "|" + d.fontName.style, d.fontName])).values()]
    .filter(f => !LOADED_FONTS.has(f.family + "|" + f.style));
  await Promise.all(needFonts.map(async (f) => {
    try { await figma.loadFontAsync(f); LOADED_FONTS.add(f.family + "|" + f.style); } catch (e) {}
  }));
  // Ensure delta: tulis hanya yang berubah atau baru.
  const existing = await figma.getLocalTextStylesAsync();
  const byName = new Map(existing.map(s => [s.name, s]));
  STYLE_BY_NAME = {};
  let created = 0, rewritten = 0;
  for (const d of defList) {
    let st = byName.get(d.name);
    if (!st) { st = figma.createTextStyle(); created++; }
    const lh = d.lh === "AUTO" ? { unit: "AUTO" } : { value: d.lh, unit: "PIXELS" };
    const same = st.name === d.name
      && st.fontName && st.fontName.family === d.fontName.family && st.fontName.style === d.fontName.style
      && st.fontSize === d.size
      && st.lineHeight && st.lineHeight.unit === lh.unit && (lh.unit === "AUTO" || st.lineHeight.value === lh.value)
      && (!d.sp || (st.letterSpacing && st.letterSpacing.value === d.sp && st.letterSpacing.unit === d.spUnit));
    if (!same) {
      st.name = d.name;
      st.fontName = d.fontName;
      st.fontSize = d.size;
      st.lineHeight = lh;
      if (d.sp) st.letterSpacing = { value: d.sp, unit: d.spUnit };
      if (byName.has(d.name)) rewritten++;
    }
    STYLE_BY_NAME[d.name] = st;
  }
  // Apply dari pairs, tanpa traversal baru. Assignment sinkron: Efisiensi #15.
  let applied = 0;
  for (const [n, nm] of pairs) {
    const st = STYLE_BY_NAME[nm];
    if (!st) continue;
    if (n.textStyleId !== st.id) { try { n.textStyleId = st.id; } catch (e) {} }
    if (n.textStyleId === st.id) applied++;
  }
  return { defs: defList, applied, created, rewritten, fontLoads: needFonts.length };
}
```

Penggantian di `main()`:

```js
await flows(p1);
restoreSplash(figma.root.children.find(p => p.name.startsWith("03_")));
const FIN = await finalStylePass();
const DEFS2 = FIN.defs, STYLED_N = FIN.applied;
```

Syarat pendamping: `loadFonts()` dan `discoverStyleDefs()` wajib mencatat font yang berhasil dimuat ke `LOADED_FONTS`. Tanpa catatan itu, `needFonts` akan memuat ulang dan separuh penghematan hilang diam-diam; angka `fontLoads` di hasil adalah penjaganya (rebuild dari nol sesudah discovery pertama: diharapkan 0, kecuali kelas baru dari specs/flows membawa gaya font yang belum pernah dimuat).

## Batas keras

- Discovery pertama tetap ada. Menghapusnya demi satu traversal akan mengosongkan daftar style di SPECS atau memaksa specs digambar dua kali; itu bukan penghematan.
- `skipInvisibleInstanceChildren` tetap MATI di pass ini. Census 1005 adalah denominator baseline; flag itu mengubah himpunan node yang terlihat.
- Delta-ensure membandingkan nilai, bukan mengasumsikan sama. Bila definisi kelas berubah (mis. leading kanon diubah di kode), perbandingan gagal dan style ditulis ulang; itulah perilaku yang benar.
- `letterSpacing` nol tidak pernah ditulis, sama seperti kode lama. Style lama yang terlanjur punya spacing bukan nol tidak dibersihkan pass ini; itu pekerjaan patcher terpisah, bukan pass akhir.
- Urutan `pairs` adalah urutan traversal, sama dengan urutan apply lama. Jangan diurutkan ulang; hasil visual tidak bergantung urutan, tapi diff log dan reproduksibilitas bergantung padanya.
- Bila manifest kelak memakai `documentAccess: "dynamic-page"`, assignment sinkron dilarang (Efisiensi #15) dan apply kembali ke `setTextStyleIdAsync` berurutan di atas `pairs` yang sama. Penggabungan traversal tetap sah.

## Kriteria naik TERBUKTI

Uji live di sesi build bersama Dany: rebuild penuh v9.8 dengan `finalStylePass()` memberi audit identik v9.6/v9.7 (44 style, 1005 teks, 1003 nempel, Roboto-belum 0, probe wiring 25, CTA 150/0, dumpcheck lolos, SPECS luber 0) dan notify/log menyebut `created`, `rewritten`, `fontLoads` pass akhir. Run ke-2 tanpa perubahan kode: `created` 0, `rewritten` 0, `fontLoads` 0, `applied` tetap 1003. Bila audit bergeser satu angka saja, snippet ini dicoret dan tiga panggilan lama tetap kanonis.
