# Tempel style teks lewat assignment sinkron — bukan `await setTextStyleIdAsync` per node

_Tanggal: 3 Des 2026 (run cron REL B — Efisiensi Eksekusi). Status: TERDOKUMENTASI._

## Temuan

`applyTextStyles()` di builder v9.7 menempelkan style ke ~1003 node teks dengan
`await n.setTextStyleIdAsync(st.id)` di dalam loop, satu per satu, berurutan.
Pada rebuild dari nol semua 1003 node belum tertempel (guard `textStyleId !== st.id`
lolos untuk semuanya), jadi pass ini membayar **1003 round-trip async berurutan**
untuk pekerjaan yang sebenarnya sinkron.

Dokumentasi resmi Figma, halaman `TextNode` (dibaca langsung 3 Des 2026,
crawl 2 Des 2026 18:28 UTC):

- Properti `textStyleId: string | figma.mixed` **tidak** bertanda `[readonly]`
  (bandingkan: `type` dan `fontWeight` di halaman yang sama bertanda `[readonly]`).
  Bunyinya: "The id of the `TextStyle` object that the text properties of this
  node are linked to. Requires the font to be loaded."
- Satu-satunya pembatasan tertulis: "If the manifest contains
  `"documentAccess": "dynamic-page"`, this property is read-only. Use
  `setTextStyleIdAsync` to update the style."
- `setTextStyleIdAsync(styleId: string): Promise<void>` tetap ada sebagai setter
  async untuk manifest dynamic-page (dan sebagai API umum).

Manifest builder SnugCall terverifikasi 3 Des 2026
(`~/workspace/snugcall-figma/plugin/manifest.json`): **tidak** berisi field
`documentAccess` sama sekali (hanya `api`, `editorType`, `id`, `main`, `name`).
Jadi assignment langsung `n.textStyleId = st.id` adalah penulisan yang sah di
plugin ini, dan setter async hanya wajib bila manifest kelak memakai
dynamic-page.

Panduan resmi "Working with Text" menguatkan dari sisi lain: "When setting the
`.fontName` or `.textStyleId` property, you do only need to load the new font."
Font sudah dimuat sebelum pass ini berjalan: `main()` memanggil `loadFonts()`
di baris pertama, dan discovery (`discoverStyleDefs`, Efisiensi #10) memuat tiap
kelas sebelum `ensureTextStyles` + `applyTextStyles`. Prasyarat "font loaded"
sudah terpenuhi; yang berubah hanya caranya menempel.

## Aturan

**Semua penempelan TextStyle di builder dan patcher memakai assignment sinkron
`n.textStyleId = st.id`; `setTextStyleIdAsync` tidak lagi dipakai di loop
per-node.** Guard dan hitungan tidak berubah: hanya node yang
`textStyleId !== st.id` yang ditulis, dan `applied` tetap dihitung dari
baca-balik `n.textStyleId === st.id` sesudah tulis.

## Patch

### 1. Builder — `applyTextStyles` di `code.js` v9.7 (dan `styles-core.js` sumbernya)

Sebelum (baris ~154-170 `code.js`):

```js
async function applyTextStyles(defs) {
  try { await figma.loadAllPagesAsync(); } catch (e) {}
  const nodes = figma.root.findAllWithCriteria({ types: ["TEXT"] });
  let applied = 0;
  for (const n of nodes) {
    if (tsInInstance(n)) continue;
    const c = tsClassOf(n);
    if (!c || c.family !== "Roboto") continue;
    const st = STYLE_BY_NAME[tsStyleName(c)];
    if (!st) continue;
    if (n.textStyleId !== st.id) { try { await n.setTextStyleIdAsync(st.id); } catch (e) {} }
    if (n.textStyleId === st.id) applied++;
  }
  return applied;
}
```

Sesudah (satu baris berubah; `async` dipertahankan supaya call site
`await applyTextStyles(DEFS2)` tidak berubah, dan `loadAllPagesAsync` tetap
sebagai jaring pengaman no-op per Efisiensi #8):

```js
async function applyTextStyles(defs) {
  try { await figma.loadAllPagesAsync(); } catch (e) {}
  const nodes = figma.root.findAllWithCriteria({ types: ["TEXT"] });
  let applied = 0;
  for (const n of nodes) {
    if (tsInInstance(n)) continue;
    const c = tsClassOf(n);
    if (!c || c.family !== "Roboto") continue;
    const st = STYLE_BY_NAME[tsStyleName(c)];
    if (!st) continue;
    // SYNC ASSIGN (Efisiensi #15): textStyleId writable karena manifest
    // tanpa "documentAccess": "dynamic-page" (halaman TextNode resmi).
    // Setter async hanya wajib di manifest dynamic-page.
    if (n.textStyleId !== st.id) { try { n.textStyleId = st.id; } catch (e) {} }
    if (n.textStyleId === st.id) applied++;
  }
  return applied;
}
```

### 2. Patcher — dua situs yang sama, satu baris tiap situs

- `patcher-styles-v2.js:107`: `try { await n.setTextStyleIdAsync(st.id); applied++; } catch (e) {}`
  menjadi `try { n.textStyleId = st.id; applied++; } catch (e) {}`.
- `patcher-styles.js:68`: `try { await n.setTextStyleIdAsync(st.id); touched++; ... } catch (e) { skipped++; }`
  menjadi `try { n.textStyleId = st.id; touched++; ... } catch (e) { skipped++; }`.
- `styles-core.js:88` adalah sumber yang sama dengan `code.js` (disuntik
  `patch_v96.py`); ubah di sumbernya supaya rebuild berikutnya tidak
  mengembalikan setter async.

## Dampak terukur

- Loop `applyTextStyles` dari 1003 `await` berurutan menjadi **0 `await`**
  (satu-satunya `await` yang tersisa di fungsi itu adalah `loadAllPagesAsync`,
  yang sudah no-op di manifest ini).
- Tidak ada `Promise.all` yang terlibat: ini bukan paralelisasi (pola
  Efisiensi #12/#13/#14), melainkan penghapusan async-nya. Jangan dicampur
  dengan pola batching; tidak ada batch yang perlu dijaga urutannya.
- Semantik hasil tidak berubah: guard, urutan traversal dokumen, penghitung
  `applied`, dan idempotensi run ke-2 (0 tempel ulang, karena guard
  `textStyleId === st.id` melompati node yang sudah tertempel) semuanya sama.
  Audit yang sama tetap membuktikan: 44 style / 1005 teks / 1003 nempel /
  Roboto-belum 0.

## Batas keras

1. **Hanya berlaku selama manifest tanpa `documentAccess: "dynamic-page"`.**
   Bila manifest kelak memakai dynamic-page, assignment menjadi read-only
   (melempar) dan kode WAJIB kembali ke `setTextStyleIdAsync`. Tulis ini
   sebagai komentar di tiap situs (sudah ada di patch di atas); jangan
   mengandalkan ingatan. Pemeriksaan manifest adalah bagian dari kriteria
   TERBUKTI di bawah.
2. **Font wajib sudah dimuat sebelum assignment.** Kedua jalur (assignment
   maupun setter async) mensyaratkan itu; assignment yang melempar karena font
   belum dimuat ditangkap `try/catch` dan node-nya tidak terhitung `applied`
   (audit akan menunjukkannya sebagai Roboto-belum). Urutan `loadFonts()` di
   awal `main()` kini adalah prasyarat keras, bukan sekadar performa.
3. **Hanya untuk penempelan seluruh node.** Node dengan style per-range yang
   disengaja tidak boleh lewat `applyTextStyles` (sudah begitu hari ini:
   `tsClassOf` adalah klasifikasi seluruh node). Untuk range, jalurnya tetap
   `setRangeTextStyleIdAsync`; setter sinkron `setRangeTextStyleId` yang
   DEPRECATED dilarang dipakai (halaman TextNode resmi: deprecated, melempar
   di manifest dynamic-page).
4. **`ensureTextStyles` tetap async** (`getLocalTextStylesAsync` 1x) dan
   discovery tetap memuat font (#10 tidak berubah). Pola ini hanya mengganti
   pass penempelan, bukan pass pembuatan style.
5. Bukan obat kegagalan di luar penempelan: node di dalam instance tetap
   dilewati (`tsInInstance`), residu 2 teks non-Roboto tetap residu.

## Kriteria TERBUKTI (uji live di sesi build bersama Dany)

1. Manifest dicek ulang di sesi itu: tanpa field `documentAccess`.
2. Rebuild penuh v9.8 dengan assignment sinkron memberi audit IDENTIK dengan
   v9.6/v9.7: 44 style / 1005 teks / 1003 nempel / Roboto-belum 0 / probe
   wiring 25 / CTA 150/0 / dumpcheck lolos, dan `applied` pada pass
   penempelan = 1003.
3. Run ke-2 (idempotensi): `applied` = 0, angka audit tetap identik.
4. Patcher v2 di salinan file memberi angka yang sama dengan riwayatnya
   (39 style baru + 393 tempel pada masanya; run ke-2 0 baru/0 tempel).
5. Satu node tertempel dicek di panel UI (Text styles > SnugCall) sebagai
   verifikasi visual bahwa tautan style-nya hidup, bukan cuma angka baca-balik.

## Sumber

- Figma Plugin API, halaman `TextNode` (resmi, dibaca langsung 3 Des 2026):
  https://developers.figma.com/docs/plugins/api/TextNode/
  (`textStyleId` tanpa `[readonly]`; pembatasan dynamic-page; `setTextStyleIdAsync`).
- Figma Plugin API, panduan "Working with Text" (resmi):
  https://developers.figma.com/docs/plugins/working-with-text/
  (menyetel `.textStyleId` hanya butuh font barunya dimuat).
- Keadaan builder: `~/workspace/snugcall-figma/plugin/code.js` v9.7
  (`applyTextStyles`, `main()` baris 1524 `await loadFonts()` sebelum discovery
  + ensure + apply); `manifest.json` tanpa `documentAccess` (terverifikasi
  3 Des 2026); `patcher-styles-v2.js:107`, `patcher-styles.js:68`,
  `styles-core.js:88`.
