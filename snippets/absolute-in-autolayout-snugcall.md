# Anak absolut di dalam kolom auto-layout - layoutPositioning: 'ABSOLUTE'

Status: **TERDOKUMENTASI 28 Nov 2026** (run cron REL A - Kapasitas Baru).
Menutup celah converter v8 (#16 inventaris) dan memberi varian penempatan poster Lottie (#22).
Eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang mengubah file Figma). Nol kuota MCP.

## Masalah yang ditutup

Converter v8 (#16) menyapu anak-anak layar ke satu kolom auto-layout vertikal ("Content (auto-layout)", lebar 312, x=24). Lima komposisi dikecualikan (Splash, PracticePhone, overlay, Practice Blocked/Done), sebagian karena elemen dekoratif dan overlay tidak boleh ikut arus kolom: sekali masuk arus, elemen itu memaksa kolom melebar atau menggeser semua yang di bawahnya. Hero Lottie (#22) pun harus tinggal di luar kolom karena alasan yang sama.

Kapasitas ini: anak kolom bisa keluar dari arus tapi tetap bersarang di dalam frame auto-layout, dengan x, y, width, height yang diatur manual, plus constraints sebagai jangkar. Kolom menghitung ukurannya seolah anak itu tidak ada; anaknya tetap ikut frame saat frame dipindah.

## Sumber

Resmi (diakses 28 Nov 2026):
- Halaman `layoutPositioning`, Plugin API Figma: https://developers.figma.com/docs/plugins/api/properties/nodes-layoutpositioning/
  - Tanda tangan: `layoutPositioning: 'AUTO' | 'ABSOLUTE'`.
  - "This property is applicable only for direct children of auto-layout frames."
  - Default `"AUTO"` (anak diatur aturan auto-layout). `"ABSOLUTE"` mengeluarkan anak dari arus tapi tetap bersarang di dalam frame auto-layout; x, y, width, height bisa diatur eksplisit; anak ABSOLUTE "respect constraint settings".
  - "Changing this property may cause the parent layer's size to change, since it will recalculate as if this child did not exist. It will also change this node's `x`, `y`, and `relativeTransform` properties."
  - Didukung antara lain: EllipseNode, FrameNode, InstanceNode, TextNode, RectangleNode, GroupNode, ComponentNode, VectorNode (daftar lengkap di halaman).
  - Contoh resmi: ellipse merah 20x20 di pojok kanan atas frame auto-layout: parent `clipsContent = false`, `layoutMode = 'HORIZONTAL'`, lalu `ellipse.layoutPositioning = 'ABSOLUTE'`, `ellipse.x = 90`, `ellipse.y = -10`, `ellipse.constraints = { horizontal: 'MAX', vertical: 'MIN' }`.

Tidak ada sumber [komunitas] yang dipakai untuk perilaku inti; semua klaim di atas dari halaman resmi.

## Bagian 1 - Helper post-pass `absolutize()` (sesudah kolom v8 terbentuk)

Aturan urutan: absolutize adalah POST-PASS, dipanggil sesudah `stackBegin` selesai membentuk kolom (pola yang sama dengan converter v8 #16). Jangan tandai ABSOLUTE sebelum `stackBegin` sebelum diuji apakah converter melewati anak ABSOLUTE atau ikut menyapunya (lihat Batas).

```js
// --- Anak absolut di kolom auto-layout (TERDOKUMENTASI 28 Nov 2026; snippet snippets/absolute-in-autolayout-snugcall.md) ---
// ABSOLUTE_NODES diisi di sesi build dari NAMA ASLI file (bukan ditebak) - pola yang sama dengan STATE_MAP di #23.
// Tiap butir: { frameName, nodeName, x, y, constraints } - x/y relatif terhadap frame kolom.
const ABSOLUTE_NODES = [
  // Contoh bentuk (JANGAN diisi sebelum dibaca dari file):
  // { frameName: "Splash", nodeName: "ring-luar", x: 0, y: 220, constraints: { horizontal: "MIN", vertical: "MIN" } },
];

function absolutize(node, want) {
  const parent = node.parent;
  if (!parent || parent.type !== "FRAME" || parent.layoutMode === "NONE") {
    return { node: node.name, ok: false, reason: "bukan anak langsung frame auto-layout" };
  }
  // PERBAIKAN (temuan roast 13): dua penjaga yang dulu tidak ada.
  // (1) Induk berotasi ditolak eksplisit: offset di bawah cuma membaca
  // komponen translasi transform, jadi pada induk berotasi koordinat
  // dunia tidak bisa diubah ke lokal tanpa invers transform.
  // (2) Konfigurasi kosong menghasilkan ok=0/0 yang dulu bisa terbaca
  // sebagai sukses; pemanggil wajib memperlakukan 0 target sebagai
  // "tidak dijalankan", bukan lulus (lihat catatan sesudah cuplikan).
  const pT = parent.absoluteTransform;
  if (pT[0][1] !== 0 || pT[1][0] !== 0) {
    return { node: node.name, ok: false, reason: "induk berotasi: ditolak, butuh invers transform" };
  }
  // Tangkap geometri SEBELUM membalik: halaman resmi menyatakan x/y/relativeTransform berubah saat properti ditulis.
  const parentHBefore = parent.height;
  const nAbs = node.absoluteTransform, pAbs = parent.absoluteTransform;
  const offX = nAbs[0][2] - pAbs[0][2], offY = nAbs[1][2] - pAbs[1][2];
  node.layoutPositioning = "ABSOLUTE";
  node.x = (want && want.x !== undefined) ? want.x : offX;
  node.y = (want && want.y !== undefined) ? want.y : offY;
  if (want && want.constraints) node.constraints = want.constraints;
  // Baca-balik: posisi yang Figma simpan harus sama dengan yang diminta.
  const readback = node.layoutPositioning === "ABSOLUTE"
    && Math.abs(node.x - ((want && want.x !== undefined) ? want.x : offX)) < 0.01
    && Math.abs(node.y - ((want && want.y !== undefined) ? want.y : offY)) < 0.01;
  return {
    node: node.name, parent: parent.name, ok: readback,
    x: node.x, y: node.y, parentHeightBefore: parentHBefore, parentHeightAfter: parent.height
  };
}

function absolutePass() {
  const results = [], missing = [];
  for (const spec of ABSOLUTE_NODES) {
    const frame = figma.currentPage.findOne(n => n.name === spec.frameName);
    if (!frame) { missing.push(spec.frameName + " (frame tidak ketemu)"); continue; }
    const node = frame.findOne(n => n.name === spec.nodeName);
    if (!node) { missing.push(spec.frameName + "/" + spec.nodeName + " (node tidak ketemu)"); continue; }
    try { results.push(absolutize(node, spec)); }
    catch (e) { results.push({ node: spec.nodeName, ok: false, reason: String(e && e.message || e) }); }
  }
  const failed = results.filter(r => !r.ok);
  figma.notify("ABSOLUTE: ok=" + (results.length - failed.length) + "/" + results.length
    + " missing=" + JSON.stringify(missing) + " failed=" + JSON.stringify(failed.map(f => f.node)));
  return { results, missing };
}
```

Catatan pemakaian:
- Bila `want.x / want.y` tidak diisi, helper mempertahankan posisi absolut node saat ini (offset dari `absoluteTransform`). Itu jalur aman untuk dekorasi yang sudah di tempatnya; jalur eksplisit dipakai bila posisi dihitung dari spek.
- `clipsContent = false` pada kolom WAJIB dicek bila anak ABSOLUTE meluber keluar kolom (contoh resmi mematikannya). Nilai `clipsContent` kolom v8 hari ini belum tercatat; baca nilainya di sesi build, jangan diasumsikan.
- Untuk InstanceNode sebagai anak ABSOLUTE: yang diatur hanya posisi root instance (x/y); isi instance tetap mengikuti aturan #13 (posisi/ukuran anak instance tidak bisa di-override).

## Bagian 2 - Audit pass (baseline anak ABSOLUTE)

```js
// --- Audit anak ABSOLUTE (TERDOKUMENTASI 28 Nov 2026) ---
function auditAbsolute() {
  const rows = [];
  let columns = 0;
  const frames = figma.currentPage.findAll(n => n.type === "FRAME");
  for (const f of frames) {
    if (f.layoutMode === "NONE") continue;
    columns++;
    for (const c of f.children) {
      if (c.layoutPositioning === "ABSOLUTE") {
        rows.push({ frame: f.name, node: c.name, type: c.type, x: c.x, y: c.y, w: c.width, h: c.height });
      }
    }
  }
  figma.notify("AUDIT-ABSOLUTE: columns=" + columns + " absoluteChildren=" + rows.length
    + " " + JSON.stringify(rows));
  return { columns, rows };
}
```

Nilai yang dicatat saat run pertama (bukan diklaim di sini): jumlah kolom auto-layout (ekspektasi dari #16: 52) dan jumlah anak ABSOLUTE (ekspektasi: 0, karena properti ini belum pernah dipakai di file). Bila angkanya bukan 0, selidiki dulu siapa yang menandai sebelum menambah yang baru.

## Penerapan konkret di SnugCall (v9.8)

1. **Splash berkolom (eksperimen utama).** Splash hari ini salah satu dari 5 komposisi yang dikecualikan v8. Varian v9.8: Splash mendapat kolom vertikal (logo + teks mengalir), dan 2 ellipse rings (360 dan 272, tercatat di #22) menjadi anak ABSOLUTE kolom, tetap di tempatnya tanpa memaksa kolom melebar dari 312. Alternatifnya, poster Lottie `splash.dark` 360x360 (#22) yang menggantikan rings juga kandidat anak ABSOLUTE yang sama: lebar 360 di dalam kolom 312 hanya mungkin sebagai anak ABSOLUTE (atau di luar kolom seperti hero). Rings vs poster adalah dua varian yang diputuskan di sesi build; yang kalah dicoret dari snippet ini.
2. **Pola badge dan tombol tutup (pola kanonik dokumentasi).** Badge di pojok kartu, tombol tutup di kartu modal, lencana yang menumpang tepi kartu: semuanya anak ABSOLUTE dari kolom/kartu auto-layout dengan constraints jangkar (contoh resmi: `horizontal: 'MAX', vertical: 'MIN'` untuk pojok kanan atas). Di file SnugCall hari ini belum ada pemakaian bernama untuk pola ini; pemakaian pertama wajib masuk `ABSOLUTE_NODES` dengan nama asli file dan diverifikasi visual.
3. **Yang TIDAK berubah.** Hero band (y 0-260) tetap di luar kolom seperti #22; overlay layar penuh (scrim/modal) tetap komposisi sendiri, bukan anak ABSOLUTE; 5 pengecualian v8 lainnya tidak otomatis lolos hanya karena properti ini ada.

## Batas (jujur)

- Hanya anak langsung frame auto-layout. Perilaku persis bila properti ditulis pada node yang parent-nya BUKAN auto-layout TIDAK dinyatakan di halaman resmi; helper menjaga dengan cek `layoutMode` + try/catch, dan hasil tangkapan dicatat di `results` (bukan diasumsikan diam atau melempar).
- Apakah x/y anak ABSOLUTE dihitung dari origin frame atau dari kotak padding TIDAK dinyatakan di halaman resmi. Helper menghitung offset dari `absoluteTransform` lalu memverifikasi lewat baca-balik; bila baca-balik meleset, rumus offset dikoreksi di sesi build dan dicatat di sini.
- Mengubah properti mengubah ukuran parent (dihitung ulang seolah anak tidak ada) dan mengubah x/y/`relativeTransform` node (kalimat resmi). Helper merekam `parentHeightBefore/After`; delta tinggi yang tidak diharapkan adalah temuan audit, bukan angka yang disembunyikan.
- Interaksi dengan converter `stackBegin` v8 TIDAK diverifikasi: absolutize hanya post-pass. Bila suatu saat dibutuhkan sebelum `stackBegin`, uji dulu di file salinan apakah converter melewati anak ABSOLUTE atau ikut menyapunya.
- Anak ABSOLUTE yang meluber keluar kolom butuh parent `clipsContent = false` (contoh resmi). Nilai `clipsContent` kolom v8 belum tercatat; baca di sesi build.
- Properti se-mixin yang berhubungan (`layoutSizingHorizontal` / `layoutSizingVertical`, `layoutAlign`, `layoutGrow`, `minWidth` / `maxWidth` / `minHeight` / `maxHeight`) TIDAK diteliti di run ini; dibaca berdampingan hanya bila dibutuhkan, bukan diklaim di sini.
- ABSOLUTE tidak membuka jalan override isi instance (aturan #13 tetap berlaku).

## Dampak konkret

Build v9.8: Splash bisa diuji berkolom (53/57) dengan rings atau poster 360x360 sebagai anak ABSOLUTE tanpa memaksa kolom melebar dari 312; pola badge/tombol-tutup tersedia untuk kartu di dalam 52 kolom yang ada tanpa membungkus kartu jadi "block" baru; audit memberi dua angka baru (jumlah anak ABSOLUTE, delta tinggi parent per pemakaian).

## Kriteria TERBUKTI

Helper jalan di file SnugCall asli + audit baca-balik: tiap anak ABSOLUTE tercatat (nama, parent, x/y baca-balik sama dengan yang diminta) + delta tinggi parent tercatat + run ke-2 identik (0 perubahan) + tiap pemakaian diverifikasi visual lewat screenshot oleh Minji. Salah satu dari: (a) Splash berkolom dengan rings/poster absolut, atau (b) satu pemakaian badge/tutup nyata di kartu kolom; varian yang kalah dicoret dari snippet.
