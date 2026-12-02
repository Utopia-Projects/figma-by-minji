# Text Styles SnugCall: dari SPECS ke `figma.createTextStyle()`

CATATAN KEJUJURAN (putaran perbaikan roast, Desember 2026, temuan 15):
status di bawah adalah laporan praktik. Kode discovery dan patcher
final TIDAK ikut tersalin di berkas ini; implementasi yang hidup ada
di folder plugin workspace Minji (patcher-styles-v2.js,
census-styles.js, audit-styles-v2.js di ~/workspace/snugcall-figma/
plugin). Angka hasil (44 style, 1003/1005) adalah angka laporan sesi
itu, bukan hasil yang bisa diulang dari repo ini.

Status: TERBUKTI + TUNTAS 3 Nov 2026. Tahap 1 ("Praktekin sekarang"): patcher v1 -
5 style, 377 consumer. Tahap 2 (perintah Dany "Lanjut bikin tuntas sekalian"):
census membuktikan file punya 44 kelas teks Roboto; patcher v2 discovery
melengkapinya (lihat Addendum di bawah), lalu sistem yang sama terintegrasi
PERMANEN ke builder v9.6 dan rebuild penuh mereproduksi angka identik:
44 style, 1003/1005 teks nempel, Roboto-belum 0. Bukti lengkap: inventaris #19
+ log eksekusi 3 Nov 2026.

## Sumber resmi (URL dicatat, bukan karangan)

- `figma.createTextStyle(): TextStyle`: default-nya Inter Regular 12, jadi SEMUA
  properti wajib di-set eksplisit, jangan mengandalkan default.
  https://developers.figma.com/docs/plugins/api/figma/
- Properti TextStyle: `fontName`, `fontSize`, `lineHeight`, `letterSpacing`,
  `paragraphIndent`, `paragraphSpacing`, `textCase`, `textDecoration`, `name`,
  `description`, `remove()`. TIDAK ADA properti fills/warna di daftar resmi ini.
  https://developers.figma.com/docs/plugins/api/TextStyle/
- Bentuk `LineHeight`: `{ value, unit: "PIXELS" | "PERCENT" }` atau `{ unit: "AUTO" }`.
  https://developers.figma.com/docs/plugins/api/LineHeight/
- Menerapkan ke node: `TextNode.setTextStyleIdAsync(styleId)`: bentuk async yang
  berlaku (pelajaran yang sama dengan `setReactionsAsync` di v7: setter sync lama
  gagal senyap / read-only di manifest `dynamic-page`). Font wajib sudah di-load
  dulu via `figma.loadFontAsync({ family, style })` sebelum `fontName` disentuh.
  https://developers.figma.com/docs/plugins/api/TextNode/
- Daftar style lokal: `figma.getLocalTextStylesAsync()` (bentuk async yang dianjurkan;
  versi sync ditandai pakai async). Folder via slash di nama: `"SnugCall/Heading"`.
  https://developers.figma.com/docs/plugins/api/figma/
- Panduan produk Figma (komunitas dilabeli: BUKAN sumber API): text style mencakup
  family/weight/size, line height, letter spacing, paragraph spacing/indent; alignment
  TIDAK ikut style. Publikasi style ke library butuh plan berbayar; pemakaian lokal
  di file yang sama tidak butuh itu.
  https://help.figma.com/hc/en-us/articles/360039957034-Create-and-apply-text-styles

## Pemetaan: SPECS board (v9) → 5 Text Style

SPECS board page 02 menulis tipografi Roboto: 28/34 SB, 20/28 SB, 16/24, 14/20,
eyebrow 12/16 bold tracking 1. Bobot di-grounding ke pemakaian nyata builder
`code.js` (bukan tebakan): 28/34 selalu 600 (4/4 panggilan), 20/28 dominan 600,
eyebrow bold = 700 sesuai peta bobot builder (600 → SemiBold, 700 → Bold).

| Nama style | fontName (Roboto) | fontSize | lineHeight (PIXELS) | letterSpacing |
|---|---|---|---|---|
| `SnugCall/Heading` | SemiBold | 28 | 34 |: |
| `SnugCall/Title` | SemiBold | 20 | 28 |: |
| `SnugCall/Body` | Regular | 16 | 24 |: |
| `SnugCall/Caption` | Regular | 14 | 20 |: |
| `SnugCall/Eyebrow` | Bold | 12 | 16 | { value: 1, unit: "PIXELS" } |

Catatan kejujuran pemetaan:
- 16/24 di builder juga dipakai sebagai label 600 dan judul kartu 700. Itu BUKAN
  alasan menambah style karangan sekarang: `Body` = peran teks isi (400). Label 600
  di ukuran yang sama diputuskan di sesi build (apakah jadi `Label` terpisah atau
  tetap override bobot): jangan diam-diam menambahkannya di sini.
- 14/20 di builder juga muncul 500/600/700 (label tebal, judul seksi). Sama:
  `Caption` = peran detail isi (400); varian tebal bukan bagian dari 5 ini.

## Snippet (gaya builder yang sudah ada: pakai `FONTS` + `loadFonts()`)

```js
// Prasyarat: loadFonts() builder sudah jalan: FONTS["400"/"500"/"600"/"700"]
// berisi { family: "Roboto", style: ... } (fallback Inter bila Roboto gagal load).
// JANGAN memanggil loadFontAsync baru per style; pakai FONTS yang sama.
const TEXT_STYLES = [
  { name: "SnugCall/Heading", weight: "600", size: 28, lh: 34 },
  { name: "SnugCall/Title",   weight: "600", size: 20, lh: 28 },
  { name: "SnugCall/Body",    weight: "400", size: 16, lh: 24 },
  { name: "SnugCall/Caption", weight: "400", size: 14, lh: 20 },
  { name: "SnugCall/Eyebrow", weight: "700", size: 12, lh: 16, spacing: 1 },
];

async function ensureTextStyles() {
  // IDEMPOTEN: cari dulu, pakai ulang + perbarui: rebuild TIDAK BOLEH
  // menduplikasi style (pelajaran prefix-cleanup v5 berlaku di sini juga).
  const existing = await figma.getLocalTextStylesAsync();
  const out = {};
  for (const s of TEXT_STYLES) {
    const st = existing.find((x) => x.name === s.name) || figma.createTextStyle();
    st.name = s.name;
    st.fontName = FONTS[s.weight]; // font SUDAH di-load oleh loadFonts()
    st.fontSize = s.size;
    st.lineHeight = { value: s.lh, unit: "PIXELS" };
    if (s.spacing) st.letterSpacing = { value: s.spacing, unit: "PIXELS" };
    out[s.name] = st;
  }
  return out;
}

// Menerapkan ke node teks yang dibuat txt():
//   await node.setTextStyleIdAsync(styles["SnugCall/Body"].id);
// Warna TIDAK ikut style (tidak ada properti fills di TextStyle resmi):
// fills tetap diikat ke variables persis seperti v7: set fills SETELAH
// setTextStyleIdAsync, jangan mengharapkan warna dari style.
```

## Verifikasi di sesi build (termurah dulu, sesuai playbook)

1. Panel Local styles: 5 nama `SnugCall/*` persis, tanpa duplikat bernomor.
2. Satu node sampel per style: panel Typography menampilkan nama style (bukan
   properti lepas), dan `getStyleConsumersAsync()` style itu tidak kosong.
3. Rebuild kedua: jumlah style tetap 5 (uji idempotensi): duplikat = gagal.

## Verdict pendamping (bagian dari kandidat #3 lama: diputus, bukan ditunda)

- **Paint Styles: DITOLAK.** Warna SnugCall sudah hidup di variables koleksi
  "SnugCall Tokens" (v7, terikat via `setBoundVariableForPaint`). Membuat Paint
  Style dari 15 token yang sama = duplikasi sumber kebenaran + tema Light/Dark
  tidak bisa ikut variables. Jangan dibuat.
- **Effect Styles: TIDAK DIBUTUHKAN.** Desain SnugCall flat: tidak ada shadow/blur
  di SPECS maupun builder. Membuat effect style tanpa efek nyata = koleksi teori.
  Parkir sampai ada efek pertama yang benar-benar dipakai.
- **Grid Styles: tidak diteliti run ini** (di luar kandidat): layout 360/kolom
  24/312 sudah dikunci auto-layout v8, bukan grid style.

## Addendum 3 Nov 2026: dari 5 style ke sistem discovery (TUNTAS)

Pelajaran keras tahap 2: 5 style dari SPECS hanya menutup 377/1005 teks. File
nyata (layar + komponen + board dokumentasi) memakai **44 kelas teks Roboto**.
Menebak tabel lengkap dari dokumen pasti meleset: census dulu, baru putuskan.

Aturan sistem final (tertanam di builder v9.6, `styles-core.js`):
- Kelas inti dapat NAMA PERAN: Heading 28/34 600 · Title 20/28 600 ·
  Body 16/24 400 · Label 16/24 600 (kelas terbesar: 215 node: label tombol/baris) ·
  Caption 14/20 400 · CaptionMedium 14/20 500 (102 node) · Eyebrow 12/16 700 sp1.
- Kelas lain dapat NAMA METRIK sistematis: `SnugCall/T{size}-{lh}-{Weight}` (+`-sp{n}`).
  Bukan nama peran karangan: engineer membaca metriknya langsung dari nama.
- Discovery dinamis, bukan tabel statis: builder mengumpulkan kelas dari teks
  yang BENAR-BENAR ada (Roboto saja, font campuran & non-Roboto dilewati),
  ensure idempoten by name, apply exact-match post-pass. Rebuild berikutnya
  otomatis menutup kelas baru tanpa patch manual.
- SPECS menerima daftar style hasil discovery pass-1 (dinamis): board tidak
  pernah berbohong soal isi file. Board diperbesar 1740→1980 untuk menampungnya.
- Residu jujur: 2 teks non-Roboto warisan (bukan font aplikasi) tidak disentuh;
  node font campuran: 0. Anak instance selalu dilewati sweep (mewarisi master).
