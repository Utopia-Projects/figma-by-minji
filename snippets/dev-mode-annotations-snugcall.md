# Dev Mode annotations dari plugin - catatan handoff menempel di node (REL A, 22 Des 2026)

Status: TERDOKUMENTASI. Eksekusi + pembuktian menunggu sesi build bersama Dany.
Nol kuota MCP. Run riset ini tidak menyentuh file Figma apa pun.

## Celah yang ditutup

Catatan engineer SnugCall hari ini hidup sebagai teks lepas: board SPECS
(`SPECS - Spesifikasi Engineer`, page 02) + `secNote()` per section
(`NOTE - catatan engineer`) di `plugin/code.js`. Keduanya terpisah dari node
yang dibicarakan: engineer membaca board, lalu mencari frame-nya sendiri, dan
angka di catatan (spacing, ukuran, warna) bisa basi diam-diam saat desain
berubah. `grep annotations plugin/code.js` = 0 - annotation native belum
pernah dipakai.

Annotation Dev Mode menempel di node, bisa mem-pin properti (nilainya hidup,
ikut berubah), dan bisa dikategorikan. Itu lapisan handoff ketiga sesudah
`devStatus` (#21, status) dan `codeSyntax` (#24, nama token): status bilang
"siap", codeSyntax bilang "namanya di kode", annotation bilang "perilakunya
begini, dan properti ini yang jangan meleset".

## API resmi (persis dokumentasi, dibaca 22 Des 2026)

- `node.annotations = [{ label: '...' }]` - catatan teks polos.
- `node.annotations = [{ labelMarkdown: '# Judul \n isi *miring*' }]` - rich text.
- `node.annotations = [{ label: '...', properties: [{ type: 'width' }] }]` —
  pin properti; `properties` hanya menandai atribut mana yang dibicarakan,
  bukan menyetel nilainya.
- `node.annotations = []` - hapus semua annotation di node itu. Assignment
  MENGGANTI seluruh array: append wajib membaca array lama dulu.
- Kategori: `await figma.annotations.getAnnotationCategoriesAsync()` lalu
  `categoryId: kategori.id` di objek annotation;
  `figma.annotations.addAnnotationCategoryAsync({ label, color })` membuat
  kategori baru; `getAnnotationCategoryByIdAsync(id)` membaca satu kategori.
- File Design datang dengan kategori preset: Development, Interaction,
  Accessibility, Content (Help Center). Kategori hanya berlaku di file itu.
- `AnnotationPropertyType` (33 nilai, halaman `AnnotationProperty`):
  `width`, `height`, `maxWidth`, `minWidth`, `maxHeight`, `minHeight`,
  `fills`, `strokes`, `effects`, `strokeWeight`, `cornerRadius`,
  `textStyleId`, `textAlignHorizontal`, `fontFamily`, `fontStyle`,
  `fontSize`, `fontWeight`, `lineHeight`, `letterSpacing`, `itemSpacing`,
  `padding`, `layoutMode`, `alignItems`, `opacity`, `mainComponent`,
  `gridRowGap`, `gridColumnGap`, `gridRowCount`, `gridColumnCount`,
  `gridRowAnchorIndex`, `gridColumnAnchorIndex`, `gridRowSpan`,
  `gridColumnSpan`. Perhatikan: tidak ada `characters`, tidak ada
  `reactions` - perilaku prototype tidak bisa di-pin, hanya diceritakan di
  label.
- Annotation diperkenalkan ke Plugin API di Update 104 (3 Des 2024, bersama
  measurements); kategori menyusul 3 Apr 2025.

## Batas plan - jujur, belum terverifikasi di file kita

Help Center "Add measurements and annotate designs": menambah annotation
butuh akses edit; MELIHAT annotation butuh seat Full atau Dev + akses view,
dan annotation tampil di Dev Mode. Sumber sekunder [komunitas] menyebut Dev
Mode tidak ada di plan Starter - file SnugCall di Starter.

Preseden #21 mengajarkan jangan percaya batas plan dari bacaan saja:
`devStatus` terbukti bisa ditulis plugin dan labelnya terlihat di UI pada
file Starter yang sama, membantahkan dugaan komunitas saat itu. Jadi status
annotation di Starter adalah pertanyaan uji live, bukan vonis dari artikel:
apakah (a) assignment plugin diterima, (b) annotation terlihat di Design
mode / panel, (c) terbaca kembali lewat `node.annotations`.

Sampai uji itu lolos, board SPECS + `secNote` TETAP kanonis. Annotation
adalah lapisan tambahan, bukan pengganti - engineer tanpa seat Dev tidak
boleh kehilangan catatan karena kita memindahkannya ke tempat yang tidak
bisa ia lihat.

## Snippet: pass annotation idempoten (sekali-jalan, pola devstatus-test)

```js
// annotate-pass.js - tempel di plugin sekali-jalan terpisah, BUKAN builder.
// NOTES diisi dari catatan nyata per frame di sesi build (nama frame persis
// file, bukan ditebak). Satu entri = satu annotation.
const NOTES = [
  // { frame: "S08 / ...", category: "Interaction",
  //   label: "Overlay di atas aplikasi lain, bukan UI SnugCall.",
  //   properties: ["width", "height"] },
];

async function annotatePass() {
  const cats = await figma.annotations.getAnnotationCategoriesAsync();
  const byLabel = {};
  for (const c of cats) byLabel[c.label] = c.id;
  // Kategori preset dicari by label; yang tidak ada TIDAK dibuat diam-diam
  // di pass pertama - laporkan, biar Dany yang memutuskan label baru.
  const missingCats = [...new Set(NOTES.map(n => n.category))]
    .filter(l => !byLabel[l]);

  let stamped = 0, already = 0, failed = 0;
  const ours = new Set(NOTES.map(n => n.label));
  for (const note of NOTES) {
    const node = figma.currentPage.findOne(
      n => n.type === "FRAME" && n.name === note.frame);
    if (!node || !("annotations" in node)) { failed++; continue; }
    const existing = node.annotations || [];
    // Idempoten: annotation kita dikenali dari label persis; annotation
    // orang lain dipertahankan apa adanya.
    const kept = existing.filter(a =>
      !ours.has(a.label) && !ours.has(a.labelMarkdown));
    const mine = { label: note.label };
    if (byLabel[note.category]) mine.categoryId = byLabel[note.category];
    if (note.properties) mine.properties =
      note.properties.map(t => ({ type: t }));
    const next = [...kept, mine];
    if (JSON.stringify(existing) === JSON.stringify(next)) { already++; continue; }
    node.annotations = next;
    stamped++;
  }
  figma.notify(
    `annotate: stamped=${stamped} already=${already} failed=${failed}` +
    (missingCats.length ? ` kategori-hilang=${missingCats.join(",")}` : ""));
}
```

Audit baca-saja (plugin terpisah atau pass kedua): hitung frame ber-annotation,
annotation per kategori, dan daftar label kita yang tidak ditemukan - angka
itu yang dibandingkan antar-run, bukan toast.

## Jebakan

1. **Assignment mengganti semua.** `node.annotations = [baru]` menghapus
   annotation lama di node itu, termasuk buatan tangan Dany. Selalu baca,
   saring milik kita, gabung, tulis.
2. **`label` vs `labelMarkdown` jangan dua-duanya.** Dokumentasi resmi
   memberi dua bentuk terpisah; sumber komunitas melaporkan baca-balik
   mengisi keduanya dan menulis keduanya ditolak. Snippet ini menulis
   `label` saja; pengenalan idempoten memeriksa kedua field. [komunitas
   untuk perilaku baca-balik]
3. **Kategori dicari, bukan diasumsikan.** Id kategori per file, tidak bisa
   ditebak; label preset bisa sudah diedit/dihapus editor. Pass pertama
   melaporkan kategori hilang, tidak membuat sendiri.
4. **Pin bukan nilai.** `properties: [{type:'padding'}]` menandai padding
   sebagai hal yang dibicarakan; angka padding tetap milik node dan bisa
   berubah - justru itu gunanya, catatan tidak basi. Jangan menulis angka
   yang sama di label lalu membiarkannya membusuk; tulis alasannya.
5. **Section belum tentu didukung.** Dokumentasi yang dibaca tidak
   mendaftar tipe node pendukung; snippet hanya menyasar FRAME dan
   memeriksa `"annotations" in node`. `secNote` per section tetap teks
   sampai terbukti lain.
6. **Rebuild membunuh annotation** sama seperti kuitansi #27: frame yang
   dihapus-lalu-dibangun ulang lahir tanpa annotation. Pass ini jalan
   SESUDAH builder, sebagai pass handoff terakhir bersama devStatus (#21),
   bukan di tengah build.

## Kriteria TERBUKTI (sesi build bersama Dany)

1. Uji plan dulu di satu frame: assignment diterima di file Starter,
   baca-balik `node.annotations` cocok, dan annotation terlihat di UI
   (Design mode atau Dev Mode - catat yang mana). Gagal terlihat = SPECS
   tetap satu-satunya kanonis dan entri ini turun jadi kandidat terkunci-plan.
2. Pass penuh: `stamped` = jumlah NOTES, `failed` = 0, kategori preset
   ketemu semua atau yang hilang diputuskan Dany.
3. Run ke-2: `stamped=0`, `already` = jumlah NOTES (idempoten), annotation
   buatan tangan yang sengaja ditambah di satu frame tetap utuh.
4. Census tidak bergerak: annotation bukan node - hitungan teks/style/wiring
   audit lama identik sebelum dan sesudah pass.

## Dampak konkret

Build v9.8: catatan perilaku per frame (overlay S08, tahan pill 2 detik,
kedaluwarsa persiapan 60 detik - hari ini terkubur di `secNote` ALUR 2)
menempel di frame-nya dengan kategori Interaction/Development, properti
kritis di-pin (mis. `padding`/`itemSpacing` kolom, `cornerRadius` kartu)
sehingga nilainya hidup. Board SPECS menyusut jadi indeks + hal lintas-layar;
catatan per-layar pindah ke layar itu sendiri - persis teguran handoff
2 Nov 2026: design yang dipahami engineer manusia, di tempat ia melihatnya.

## Sumber

- Figma Developer Docs, "Annotation" (dibaca langsung 22 Des 2026):
  https://developers.figma.com/docs/plugins/api/Annotation/
- Figma Developer Docs, "AnnotationProperty" (33 nilai
  `AnnotationPropertyType`, dibaca langsung 22 Des 2026):
  https://developers.figma.com/docs/plugins/api/AnnotationProperty
- Figma Developer Docs, Update 104 (3 Des 2024): annotations dan
  measurements masuk Plugin API.
  https://developers.figma.com/docs/plugins/updates/2024/12/03/version-1-update-104/
- Figma Developer Docs, updates 2025-04-03: annotation categories
  (`figma.annotations`, label + warna, per file).
  https://developers.figma.com/docs/plugins/updates/2025/04/03/update/
- Figma Help Center, "Add measurements and annotate designs" (dibaca
  langsung 22 Des 2026): tambah butuh akses edit, lihat butuh seat Full/Dev,
  kategori preset Development/Interaction/Accessibility/Content, kategori
  per file.
  https://help.figma.com/hc/en-us/articles/20774752502935-Add-measurements-and-annotate-designs
- Batas Dev Mode di Starter: sumber sekunder [komunitas], belum
  terverifikasi resmi untuk penulisan via plugin - diputuskan uji live,
  preseden #21.
