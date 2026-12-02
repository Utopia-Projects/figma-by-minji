# devStatus: menandai frame "Ready for dev" dari plugin (TERDOKUMENTASI 9 Nov 2026)

Kandidat inventaris #4 naik kelas: status "Ready for dev" ternyata BISA ditulis dari Plugin API -
bukan UI-only seperti dugaan riset 6 Nov 2026. Sumber resmi: dokumentasi Plugin API Figma.

## API persis (dokumentasi resmi Figma)

- Tipe: `type DevStatus = { type: "READY_FOR_DEV" | "COMPLETED", description?: string } | null`
 : https://developers.figma.com/docs/plugins/api/DevStatus/
  `null` = tanpa status (menghapus status). `description` opsional: catatan tentang apa yang
  berubah / kenapa siap.
- Properti: `node.devStatus` pada FrameNode: TIDAK bertanda `[readonly]` di halaman referensi
  (properti read-only ditandai eksplisit di halaman itu, mis. `type: 'FRAME' [readonly]`).
 : https://developers.figma.com/docs/plugins/api/FrameNode/
- Dukungan ditambahkan di Plugin API (halaman Updates resmi):
  "Added support for the `devStatus` field on Frames, Components, Component Sets, and Instances."
 : https://developers.figma.com/docs/plugins/updates/page/7/
- Dua pembatasan (halaman FrameNode, verbatim):
  1. "Can only be set on a node directly under a page or section"
  2. "Cannot be set on a node that is inside another node that already has a `devStatus`"
- Yang TIDAK didukung API: **Section tidak ada di daftar dukungan** (hanya Frame, Component,
  Component Set, Instance): section tetap ditandai lewat UI bila diinginkan.
- Yang TIDAK terlihat dari plugin: status **Changed** (frame yang diubah sesudah ditandai).
  Catatan resmi di halaman DevStatus: "currently, the plugin API does not reflect if a node has
  been changed since a status was set, but this can be seen in the app." Audit plugin hanya
  bisa membuktikan status yang TERTULIS, bukan apakah frame sudah berubah sesudahnya.

## Batas plan: BELUM terverifikasi dari sumber resmi [komunitas]

Beberapa panduan komunitas (mengutip pricing + Help Center Figma, dicek 24 Okt–Sep 2026) menyebut
Dev Mode: termasuk status Ready for dev: TIDAK ada di plan Starter; mulai Professional
(Full seat $16/bln atau Dev seat $12/bln). Halaman Help Center resmi soal status
(https://help.figma.com/hc/en-us/articles/26781702258583-Dev-Mode-statuses-and-notifications)
tidak menampilkan batas plan di teks yang terbaca. **Jangan klaim berhasil di file Starter
sebelum diuji live**: assignment bisa melempar error, diam-diam tidak tersimpan, atau tidak
muncul di UI. Uji pertama di sesi build bersama Dany adalah bagian dari pembuktian: bila
gagal karena plan, kapasitas ini tetap TERDOKUMENTASI di level API tapi terkunci plan
(seperti mode Light).

## Penerapan ke file SnugCall (menunggu verdict Dany)

- 57 frame layar di page `01_Flows` adalah anak LANGSUNG dari 5 section → memenuhi pembatasan #1.
  Jangan menandai frame di dalam frame lain (mis. frame di dalam komponen) dan jangan menandai
  section-nya dari plugin.
- 9 komponen di page `02_Components & Foundations` juga anak langsung page → memenuhi syarat
  teknis, tapi penandaannya keputusan terpisah (bukan bagian dari 57 frame layar).
- Stempel HANYA sesudah Dany memberi verdict final per alur: status ini adalah sinyal
  handoff ke engineer, bukan stempel otomatis builder. Cover file kini jujur menulis
  "BELUM Ready for dev"; sesudah penandaan, kalimat itu diganti rujukan ke status Dev Mode.
- `description` per frame: bukti yang membuat status itu jujur, mis.
  `"Siap implementasi: builder v9.7, audit CTA 150/0, wiring 25/25 (7 Nov 2026)"`.
  Jangan tulis janji yang belum terverifikasi di description.

## Snippet: setter idempoten + audit baca-balik

SYARAT BUKTI (temuan roast 12), kini DIIMPLEMENTASIKAN di kode di bawah:
DESC dibangun oleh `buildDesc(BUKTI, build)` dari artefak kelulusan build
yang distempel (isi manifest paket gerbang: putusan, id_bangun, builder,
tanggal, cta, wiring). `buildDesc` MENOLAK (melempar) bila BUKTI tidak ada,
tidak lengkap, putusannya bukan LOLOS, atau bertanggal lebih lama dari
build yang dibuka. Bacaan balik menghitung siap hanya bila ISI description
sama dengan DESC (stempel dengan description basi dihitung basi, bukan
siap). Logika murni ini diuji dengan mock Node di repo
(tests/dev-status-mock.test.js). Yang BELUM diuji: perilaku `frame.devStatus`
di Figma sungguhan, jadi status berkas ini tetap terdokumentasi, bukan
siap handoff.

Pola plugin sekali-jalan yang sama seperti patcher styles / export pipeline. `SCREENS`
memakai pola nama audit CTA (tambah `Splash`, pelajaran probe 7 Nov 2026).

```js
// dev-status-stamp.js: menandai frame layar READY_FOR_DEV + audit baca-balik.
// JALANKAN HANYA sesudah verdict Dany per alur. Idempoten: set nilai sama = tanpa perubahan.
const SCREEN_RE = /^([SM]\d{2}[A-Z]?|Splash)\b/;

// Isi dari manifest.json paket gerbang build ini (JANGAN diketik dari ingatan).
// Contoh bentuk: { putusan: "LOLOS", id_bangun: "cb8631ac...", builder: "v9.8",
//   tanggal: "2026-12-02", cta: "150/0", wiring: "25/25" }
const BUKTI = null;
const BUILD_DIBUKA = { tanggal: "2026-12-02" }; // tanggal build yang sedang distempel

function buildDesc(bukti, build) {
  if (!bukti || typeof bukti !== "object") throw new Error("devStatus ditolak: BUKTI tidak ada");
  for (const k of ["putusan", "id_bangun", "builder", "tanggal", "cta", "wiring"]) {
    if (typeof bukti[k] !== "string" || !bukti[k]) throw new Error("devStatus ditolak: BUKTI tidak lengkap: " + k);
  }
  if (bukti.putusan !== "LOLOS") throw new Error("devStatus ditolak: putusan gerbang bukan LOLOS");
  const tb = Date.parse(bukti.tanggal), tr = Date.parse(build && build.tanggal);
  if (isNaN(tb) || isNaN(tr)) throw new Error("devStatus ditolak: tanggal bukti atau build tidak terbaca");
  if (tb < tr) throw new Error("devStatus ditolak: BUKTI basi (lebih lama dari build yang dibuka)");
  return "Siap implementasi: builder " + bukti.builder + ", bangun " + bukti.id_bangun.slice(0, 8)
    + ", audit CTA " + bukti.cta + ", wiring " + bukti.wiring + " (" + bukti.tanggal + ")";
}

function stampAll(frames, desc) {
  let stamped = 0, already = 0, failed = 0;
  for (const frame of frames) {
    try {
      const cur = frame.devStatus;
      if (cur && cur.type === "READY_FOR_DEV" && cur.description === desc) { already++; continue; }
      frame.devStatus = { type: "READY_FOR_DEV", description: desc };
      stamped++;
    } catch (e) { failed++; }
  }
  return { stamped, already, failed };
}

// Baca balik dari nilai yang TERBACA. Siap hanya bila tipe DAN isi description cocok.
function readbackAll(frames, desc) {
  let ready = 0, stale = 0;
  for (const frame of frames) {
    const cur = frame.devStatus;
    if (cur && cur.type === "READY_FOR_DEV") {
      if (cur.description === desc) ready++; else stale++;
    }
  }
  return { ready, stale };
}

function screenFrames() {
  const page = figma.root.findOne(n => n.type === "PAGE" && n.name === "01_Flows");
  if (!page) throw new Error("page 01_Flows tidak ditemukan");
  const out = [];
  for (const section of page.children) {
    if (section.type !== "SECTION") continue;
    for (const f of section.children) {
      if (f.type === "FRAME" && SCREEN_RE.test(f.name)) out.push({ frame: f, section: section.name });
    }
  }
  return out;
}

async function main() {
  await figma.loadAllPagesAsync(); // no-op di manifest saat ini; jaring pengaman (lihat Efisiensi #8)
  const DESC = buildDesc(BUKTI, BUILD_DIBUKA); // melempar bila bukti tidak sah: tidak ada yang distempel
  const screens = screenFrames();
  const r = stampAll(screens.map(s => s.frame), DESC);
  const rb = readbackAll(screenFrames().map(s => s.frame), DESC);
  figma.notify(
    `DEVSTATUS: frames=${screens.length} stamped=${r.stamped} already=${r.already} failed=${r.failed} | ` +
    `READBACK ready=${rb.ready}/${screens.length} stale=${rb.stale}`,
    { timeout: 15000 }
  );
  figma.closePlugin();
}
main().catch(e => { figma.notify("ERROR dev-status: " + e.message, { error: true }); figma.closePlugin(); });
```

## Kriteria naik TERBUKTI (di sesi build bersama Dany)

1. Run setter di file SnugCall asli: `stamped` + `already` + `failed` tercatat; run ke-2 =
   `stamped=0`, `already=57` (idempotensi lulus).
2. Audit baca-balik: `ready=57/57`, per-section cocok dengan hitungan frame audit CTA
   (Alur 1=14, Alur 2=19, Alur 3=4, Alur 4=8, Alur 5=12).
3. Verifikasi visual: label "Ready for dev" terlihat di UI Dev Mode / panel frame
   (bila plan Starter menolak, catat perilaku persisnya: error / diam / tidak muncul -
   dan kapasitas kembali ke status terkunci-plan, bukan TERBUKTI).
4. Bila ada frame yang berubah sesudah ditandai, status Changed TIDAK bisa dibaca plugin -
   verifikasi perubahan tetap lewat perbandingan visual / audit ulang, bukan devStatus.

## Yang TIDAK dilakukan snippet ini

- Tidak menandai section (tidak didukung API), tidak menandai komponen (keputusan terpisah).
- Tidak memakai `COMPLETED`: status itu untuk pekerjaan dev yang SELESAI, bukan untuk
  desainer yang menyerahkan; jangan dipakai sebelum Dany + engineer menyatakan selesai.
- Tidak mengganti cover/SPECS: teks cover diperbarui di builder v9.8 bersamaan dengan
  penandaan, bukan oleh snippet ini.
