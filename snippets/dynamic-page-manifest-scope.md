# Dynamic-page manifest - muat page sesuai cakupan, bukan seluruh file

Efisiensi #21 (27 Des 2026, run cron REL B). Status: TERDOKUMENTASI.
Keputusan cakupan manifest untuk semua plugin sekali-jalan Minji, dan
daftar migrasi builder yang terukur. Belum dieksekusi di file Figma.

## Dasar resmi (dibaca langsung 27 Des 2026)

- Panduan migrasi resmi Figma
  (https://developers.figma.com/docs/plugins/migrating-to-dynamic-loading/):
  tanpa `"documentAccess": "dynamic-page"` di manifest, run pertama
  plugin legacy di file yang baru dibuka memaksa Figma memuat semua
  node, page, dan isi file sebelum plugin jalan; file sangat besar
  bisa 20 sampai 30 detik. Run berikutnya di sesi yang sama langsung
  jalan. Dengan field itu, Figma tidak memuat semua page di muka.
- Halaman yang sama: `DocumentNode.children` tetap mengembalikan semua
  PageNode, tetapi `PageNode.children` melempar error bila page belum
  dimuat eksplisit lewat `PageNode.loadAsync()`. `figma.currentPage`
  tetap bisa dibaca tanpa async. `figma.root.findAll/findOne/
  findAllWithCriteria` melempar error kecuali sesudah
  `figma.loadAllPagesAsync()`. Rekomendasi resmi: muat page hanya
  seperlunya; memuat semua page lambat di file besar dan bisa kena
  batas memori.
- Update 87 resmi (21 Feb 2024,
  https://developers.figma.com/docs/plugins/updates/2024/02/21/version-1-update-87/):
  di mode dynamic-page, API sinkron lama melempar error, termasuk
  `figma.variables.getLocalVariableCollections()`,
  `figma.variables.getLocalVariables()`, `figma.getNodeById()`,
  `InstanceNode.mainComponent`, dan assignment `TextNode.textStyleId`
  (penggantinya `setTextStyleIdAsync()`). Panduan migrasi memberi
  regex pencarian resmi untuk JavaScript (linter resminya hanya
  TypeScript).

## Diukur dari berkas sendiri (27 Des 2026)

1. Manifest builder live (`snugcall-figma/plugin/manifest.json`) TIDAK
   punya `documentAccess`. Isinya hanya api, editorType, id, main,
   name. Jadi run pertama tiap sesi membayar muat-seluruh-file,
   termasuk page 03_Archive yang tidak disentuh audit satu-page.
2. Builder penuh memang menyentuh tiga page: `cleanupAll()` membaca
   `pg.children` untuk semua page, `buildComponents(p2)` dan
   palette/specs menulis ke page 02 lewat `page.appendChild(...)`,
   layar menulis ke page 01. Migrasi builder TIDAK menghemat muatan
   page untuk rebuild penuh; ia hanya memindahkan muatan itu ke
   `loadAllPagesAsync()` eksplisit yang bisa diukur waktunya.
3. Penghalang migrasi di `code.js` live hanya dua kelas:
   `setupVariables()` memanggil `getLocalVariableCollections()`
   sinkron (baris 24) di dalam try/catch yang menelan error menjadi
   `VARS_OK = false`, jadi migrasi manifest tanpa perbaikan ini akan
   menghilangkan variables DIAM-DIAM; dan akses `children`/
   `appendChild` page non-aktif sebelum page dimuat.
   Yang sudah patuh: `getLocalTextStylesAsync()`,
   `setTextStyleIdAsync()` di `applyTextStyles()`,
   `setReactionsAsync()`, `createVariable(k, coll, "COLOR")` dan
   `setBoundVariableForPaint(base, "color", v)` sudah menerima objek,
   bukan id string. Nol `getNodeById(`, `.mainComponent`,
   `.instances`, assignment `textStyleId =` di `code.js`.
4. Snippet menunggu v9.8 yang masih memakai API sinkron terlarang:
   `number-variables-spacing-radius.md` dan
   `prototype-conditional-readiness-gate.md`
   (`getLocalVariableCollections()`),
   `variable-code-syntax-snugcall.md` (keduanya plus
   `getLocalVariables()`), `prototype-overlay-snugcall.md`
   (`getNodeById(`). Snippet ini meledak bila ditempel ke slot
   bermanifest dynamic-page tanpa diganti versi Async-nya.
5. Konflik aturan sendiri: Efisiensi #15 (assignment sinkron
   `textStyleId`) hanya sah di manifest legacy. Di manifest
   dynamic-page assignment itu melempar error. Dua aturan tidak bisa
   hidup di slot yang sama; manifest yang memutuskan.

## Aturan: manifest mengikuti cakupan

| Cakupan plugin | Manifest | Muat page |
|---|---|---|
| Satu page (audit CTA, probe wiring, dump satu page) | `documentAccess: "dynamic-page"` | `figma.currentPage` langsung, atau `await page.loadAsync()` untuk page bernama; DILARANG `loadAllPagesAsync()` |
| Seluruh file (verify-all, census styles, builder penuh) | `documentAccess: "dynamic-page"` sesudah daftar migrasi di bawah beres | Satu `await figma.loadAllPagesAsync()` di awal `main()`, waktunya dicatat sebagai `pageLoadMs` |
| Belum dimigrasi (masih API sinkron) | Legacy, tanpa field | Sadar biaya: run pertama per sesi memuat seluruh file; jangan klaim cepat |

Slot plugin adalah satu folder dengan satu manifest. Menukar `code.js`
tanpa memeriksa manifest slot adalah cara tercepat meledakkan run
atau, lebih buruk, menelan error di try/catch seperti
`setupVariables()`.

## Helper: muat satu page bernama

```js
// Page dicari dari DocumentNode.children (selalu tersedia, nama bisa
// dibaca), isinya dimuat eksplisit. Page lain tidak disentuh.
async function loadPageByName(prefix) {
  const page = figma.root.children.find((p) => p.name.startsWith(prefix));
  if (!page) throw new Error("page tidak ditemukan: " + prefix);
  if (page !== figma.currentPage) await page.loadAsync();
  return page;
}
// Contoh audit satu page:
// const page = await loadPageByName("01_");
// const frames = page.findAllWithCriteria({ types: ["FRAME"] });
```

## Daftar migrasi builder (sesi build v9.8, satu paket)

1. Manifest tambah `"documentAccess": "dynamic-page"`.
2. `setupVariables()` jadi async:
   `await figma.variables.getLocalVariableCollectionsAsync()`, dan
   `main()` meng-await-nya. Error tidak lagi ditelan diam-diam:
   kegagalan koleksi dilaporkan di notify akhir bersama `VARS_OK`.
3. Awal `main()`: satu `await figma.loadAllPagesAsync()` sebelum
   `cleanupAll()`, dicatat `pageLoadMs`. Dua panggilan
   `loadAllPagesAsync()` di `discoverStyleDefs()` dan
   `applyTextStyles()` dihapus (sudah dimuat; try/catch penelan di
   sana ikut hilang supaya kegagalan muat tidak menyamar).
4. Empat snippet di butir 4 pengukuran diganti versi Async sebelum
   ditempel: `getLocalVariableCollectionsAsync()`,
   `getLocalVariablesAsync()`, `getNodeByIdAsync()`.
5. Efisiensi #15 dibatalkan untuk slot ini: tempel style tetap
   `setTextStyleIdAsync()`, dipercepat lewat chunk `Promise.all`
   (pola export #14), bukan assignment sinkron.

## Cek statis sebelum menukar kode ke slot

```bash
# Regex resmi panduan migrasi, dipersempit ke yang relevan.
# Hasil apa pun = belum boleh masuk slot dynamic-page.
grep -rnE "figma\.getNodeById\(|getLocalVariableCollections\(\)|getLocalVariables\(\)|\.mainComponent|\.instances|\.textStyleId =|figma\.currentPage =" \
  figma-snippets/ ~/workspace/snugcall-figma/plugin/code.js
# Manifest slot:
grep -n documentAccess ~/workspace/snugcall-figma/plugin/manifest.json
```

## Batas jujur

- Angka resmi 20 sampai 30 detik adalah file sangat besar; SnugCall
  tiga page jauh lebih kecil dan belum pernah diukur waktu muatnya.
  Klaim di sini hanya: audit satu-page berhenti membayar muatan page
  yang tidak disentuhnya pada run pertama per sesi. Besarnya diukur
  di sesi build, bukan diklaim dari entri ini.
- Rebuild penuh tidak jadi lebih cepat oleh migrasi ini. Keuntungan
  builder adalah muatan eksplisit yang terukur dan satu manifest yang
  sama untuk semua plugin, dibayar dengan membatalkan #15.
- Perilaku `page.name` pada page belum dimuat mengikuti contoh resmi
  panduan migrasi; belum diuji live di file SnugCall.
- Id plugin dan folder slot tidak berubah; ini bukan plugin baru.

## Kriteria TERBUKTI

Sesi build bersama Dany: (1) audit satu-page di manifest dynamic-page
jalan tanpa `loadAllPagesAsync()` dan hasilnya identik baseline;
(2) builder termigrasi rebuild penuh dengan audit lama identik
(57 frame, CTA 150/0, wiring 25, styles 1003/1005, variables 15
terikat), `pageLoadMs` tercatat, dan `VARS_OK` benar-benar true
bukan tertelan; (3) cek statis di atas bersih untuk kode yang masuk
slot.
