# Prototype scroll — overflowDirection + numberOfFixedChildren (SnugCall)

Status: **TERDOKUMENTASI 6 Des 2026** (run cron REL A — Kapasitas Baru).
Menutup celah wiring prototype #14: 25 reaksi terpasang, tapi TIDAK SATU PUN frame layar punya perilaku scroll — `overflowDirection` tidak muncul di plugin mana pun (`grep` atas `~/workspace/snugcall-figma/plugin/*.js`, 6 Des 2026: nol hasil). S11 (2290px) hari ini hanya bisa dibaca penuh dengan menggulung kanvas, bukan dengan menggulung prototipe.
Eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang mengubah file Figma). Nol kuota MCP.

## Masalah yang ditutup

Tiga frame layar lebih tinggi dari perangkat desain (360×800): S11 2290, S00 978, S12 938 (terukur di log eksekusi 2 Nov 2026); S15 + frame-state diukur saat run, bukan ditebak. Di presentasi prototipe, konten di bawah 800px hari ini tidak terjangkau — tidak ada overflow yang dinyalakan, dan tidak ada header yang diam. Dua kelemahan audit yang bernama di REL C #16/#17 (S11 tanpa navigasi; S11 2290px sebagai pelanggaran #8) sebagian besar adalah soal scroll: user yang tahu bagiannya ("Cara berhenti", "Batas Android") harus menggulung 2290px tanpa jangkar dan tanpa header yang menemani.

Kapasitas ini: nyalakan scroll vertikal dari plugin (`overflowDirection`) pada frame yang terukur lebih tinggi dari 800, plus eksperimen header tetap (`numberOfFixedChildren`) untuk "‹ Kembali" S11 — dengan batas kejujuran yang dicatat, bukan diasumsikan.

## Sumber

Resmi (diakses 6 Des 2026):
- Halaman `OverflowDirection`, Plugin API Figma: https://developers.figma.com/docs/plugins/api/OverflowDirection/
  - Tanda tangan: `type OverflowDirection = "NONE" | "HORIZONTAL" | "VERTICAL" | "BOTH"`.
  - `"NONE"`: "the frame does not *explicitly* scroll".
  - `"VERTICAL"`: "the frame can in the vertical direction if its content exceeds the frame's bounds vertically" (kalimat resmi, begitu adanya).
  - `"BOTH"`: "the frame can scroll in either direction if the content exceeds the frame's bounds".
  - Catatan kunci: "Note that top-level frames (parented directly under the canvas) can still scroll even when `OverflowDirection` is `NONE`." — "top-level" di sini didefinisikan persis sebagai anak langsung kanvas. Frame SnugCall adalah anak section (bukan anak langsung page), jadi catatan ini TIDAK menutup mereka; VERTICAL eksplisit adalah pilihan deterministik, bukan tebakan.
- Halaman `numberOfFixedChildren`, Plugin API Figma: https://developers.figma.com/docs/plugins/api/properties/nodes-numberoffixedchildren/
  - Tanda tangan: `numberOfFixedChildren: number`.
  - "Determines which children of the frame are fixed children in a scrolling frame."
  - "In Figma, fixed children are always on top of scrolling (non-fixed) children. Despite the "Fix position when scrolling" checkbox in the UI, fixed layers are not represented as a boolean property on individual layers. Instead, what we really have are two sections of children inside each frame. These section headers are visible in the layers panel when a frame has at least one fixed child."
  - Yang TIDAK dinyatakan halaman ini: dari ujung mana `children` array hitungan itu diambil (anak pertama atau anak terakhir). Lihat Batas — snippet mendeteksi, bukan mengasumsikan.
- Typings resmi `@figma/plugin-typings@1.97.0`: https://app.unpkg.com/@figma/plugin-typings@1.97.0/files/plugin-api.d.ts
  - `declare type OverflowDirection = 'NONE' | 'HORIZONTAL' | 'VERTICAL' | 'BOTH'` (baris 2828).
  - `interface FramePrototypingMixin { overflowDirection: OverflowDirection; numberOfFixedChildren: number; readonly overlayPositionType: OverlayPositionType; readonly overlayBackground: OverlayBackground; readonly overlayBackgroundInteraction: OverlayBackgroundInteraction; }` — kedua properti scroll DAPAT DITULIS (tanpa `readonly`); ketiga properti overlay hanya-baca.
  - `scrollBehavior` / `ScrollBehavior`: NOL hasil di seluruh berkas typings (pencarian 6 Des 2026). Posisi scroll per-anak (Scroll with parent / Fixed / Sticky) TIDAK ADA di Plugin API — hanya hitungan `numberOfFixedChildren` di level frame. Ini pembuktian lewat ketiadaan yang terverifikasi, bukan dugaan.
- Help Center "Prototype scroll and overflow behavior": https://help.figma.com/hc/en-us/articles/360039818734-Prototype-scroll-and-overflow-behavior
  - Overflow bisa diterapkan ke frame top-level DAN "frames nested within other frames or layers".
  - Fixed: "You cannot assign a fixed scroll position to any objects in a frame with auto layout, unless the object has absolute position applied." — relevan: kolom "Content (auto-layout)" v8 adalah auto-layout, tapi "‹ Kembali" S11 adalah anak LANGSUNG frame layar (frame layar sendiri `layoutMode` NONE), jadi larangan ini tidak mengenainya. Lihat verifikasi struktur di bawah.
  - "When you set an object to fixed, Figma will move it above the other layers in the frame and label them as **Fixed** in the **Layers** section of the left navigation panel."
  - Sticky: "Apply sticky scroll position to any object within a frame that has vertical scrolling." — Sticky hanya dari UI; tidak ada jalurnya dari plugin (lihat atas).
  - Preserve/reset scroll position antar-frame adalah pengaturan prototipe terpisah (state management); tidak diteliti di run ini.

[komunitas] (dilabeli, bukan sumber perilaku inti):
- Deskripsi tool MCP Figma (glama.ai): `STICKY_SCROLLS` "is not supported by the Figma Plugin API and returns an error" — sejalan dengan ketiadaan di typings, tapi TIDAK diverifikasi independen; tidak dipakai sebagai dasar snippet.
- Forum Figma 2024: `scrollBehavior` hanya bisa DIBACA lewat `exportAsync({ format: 'JSON_REST_V1' })` — jalan baca-saja, bukan jalan tulis; tidak dipakai di snippet.
- PERINGATAN: skill komunitas (manutej/luxor) menulis nilai `'VERTICAL_SCROLLING'` / `'HORIZONTAL_SCROLLING'` dan "First N children stay fixed" — nilai pertama SALAH lawan enum resmi (`'VERTICAL'`), dan arah hitungan kedua tidak didukung halaman resmi. Jangan pakai sumber itu.

## Verifikasi struktur (dibaca dari builder nyata, 6 Des 2026)

- `frame()` (`code.js` baris 223–227): semua frame layar lahir 360×800 (atau lebih tinggi sesudah `resize`), `clipsContent = true` — syarat "prepare frames for scrolling" Help Center SUDAH terpenuhi; tidak ada yang perlu diubah.
- S11 (`code.js` baris 672–715): `backHeader(f)` membuat teks "‹ Kembali" di y=26 SEBELUM `stackBegin(f, 65)`. Converter v8 (`stackEnd`) hanya menyapu anak dengan `y >= y0 - 1` (y0=65); teks di y=26 TIDAK tersapu — ia tetap anak langsung frame S11, di luar kolom. Urutan anak frame S11 sesudah build: `["‹ Kembali", "Content (auto-layout)"]`.
- Tidak ada `overflowDirection`, `scrollBehavior`, atau `numberOfFixedChildren` di `code.js` maupun plugin audit mana pun — celah ini nyata, bukan dugaan.

## Bagian 1 — Scroll pass: VERTICAL untuk frame yang terukur > 800

Aturan: ambang = 800 (tinggi perangkat desain, `frame()` default). Yang diukur adalah tinggi frame itu sendiri saat run — BUKAN daftar nama hardcode. Frame ≤ 800 dikembalikan ke NONE bila pernah diubah manual (aturan deterministik + idempoten; tiap perubahan tercatat di `rows` sebelum/sesudah).

```js
// --- Prototype scroll pass (TERDOKUMENTASI 6 Des 2026; snippet figma-snippets/prototype-scroll-snugcall.md) ---
// Cakupan: page 01_Flows, frame anak langsung section. Cover/palet/legenda/FLOW MAP/komponen TIDAK disentuh.
// Prasyarat sudah terpenuhi builder: clipsContent = true di semua frame layar (frame(), code.js).
const DEVICE_H = 800;

function scrollPass() {
  const page = figma.currentPage; // pastikan 01_Flows sebelum run
  const rows = [], skipped = [];
  for (const sec of page.children) {
    if (sec.type !== "SECTION") continue;
    for (const f of sec.children) {
      if (f.type !== "FRAME") { skipped.push(sec.name + "/" + f.name + " (bukan FRAME)"); continue; }
      const before = f.overflowDirection;
      const want = f.height > DEVICE_H ? "VERTICAL" : "NONE";
      if (before !== want) f.overflowDirection = want;
      // Baca-balik: nilai yang Figma simpan harus sama dengan yang diminta.
      rows.push({ frame: f.name, h: Math.round(f.height), before, after: f.overflowDirection,
        ok: f.overflowDirection === want });
    }
  }
  const bad = rows.filter(r => !r.ok);
  figma.notify("SCROLL: frames=" + rows.length + " vertical=" + rows.filter(r => r.after === "VERTICAL").length
    + " changed=" + rows.filter(r => r.before !== r.after).length
    + " bad=" + JSON.stringify(bad.map(b => b.frame))
    + " skipped=" + JSON.stringify(skipped));
  return { rows, skipped };
}
```

Nilai yang dicatat saat run pertama (bukan diklaim di sini): jumlah frame VERTICAL (ekspektasi dari log 2 Nov: S11, S00, S12 + S15/state yang terukur > 800) dan daftar tinggi tiap frame. Bila S15 ternyata ≤ 800, ia tetap NONE dan dicatat — bukan dipaksa.

## Bagian 2 — Eksperimen header tetap S11 (bukan klaim jadi)

Satu pertanyaan terbuka yang TIDAK dijawab halaman resmi: hitungan `numberOfFixedChildren` mengambil anak dari ujung mana. Snippet ini mendesain eksperimennya supaya jawabannya terbaca dari hasil, bukan dari asumsi:

1. Band latar dulu: teks "‹ Kembali" yang fixed TIDAK punya latar — konten yang menggulung akan terlihat menembus di sekitar hurufnya. `ensureHeaderBand` membuat rect `header-band` 360×64 di y=0 dengan fill latar frame itu sendiri (dibaca dari `f.fills[0]`, BUKAN hardcode warna), idempoten (tidak dibuat dua kali).
2. Pindahkan band + teks ke ujung atas tumpukan (`appendChild` = anak terakhir), lalu tulis `numberOfFixedChildren = 2`.
3. Baca-balik: urutan `children` sebelum/sesudah + `numberOfFixedChildren` + nama-nama di partisi akhir (`children.slice(-count)`). Bila partisi akhir berisi band + teks, varian A (hitung dari akhir) TERKONFIRMASI di file ini.
4. Bila cek visual di sesi build menunjukkan yang fixed justru kolom (tidak ada yang menggulung) atau header yang salah, eksperimen DINYATAKAN GAGAL dan varian B dicoba: JANGAN pindahkan header (biarkan anak pertama), tulis count = 1 — bila hitungan diambil dari awal, "‹ Kembali" yang menjadi fixed. Varian yang kalah dicoret dari snippet ini; jangan dua-duanya dibiarkan hidup.

```js
// --- Eksperimen header tetap (TERDOKUMENTASI 6 Des 2026) ---
// JANGAN jadikan bagian builder sebelum varian A/B diputuskan di sesi build (cek visual wajib).
const FIX_HEADER = { frameName: "S11 / Help (Dark)", headerText: "‹ Kembali", bandName: "header-band" };

function ensureHeaderBand(f) {
  const old = f.findOne(n => n.name === FIX_HEADER.bandName && n.parent === f);
  if (old) return { band: old.name, created: false };
  const band = figma.createRectangle();
  band.name = FIX_HEADER.bandName;
  band.resize(360, 64); band.x = 0; band.y = 0;
  band.fills = f.fills; // latar frame itu sendiri (dibaca, bukan hardcode)
  f.appendChild(band);
  return { band: band.name, created: true };
}

function fixHeaderExperiment() {
  const f = figma.currentPage.findOne(n => n.name === FIX_HEADER.frameName);
  if (!f) return { ok: false, reason: "frame tidak ketemu" };
  if (f.overflowDirection !== "VERTICAL") return { ok: false, reason: "frame belum VERTICAL — jalankan scrollPass dulu" };
  const header = f.findOne(n => n.name === FIX_HEADER.headerText && n.parent === f);
  if (!header) return { ok: false, reason: "header bukan anak langsung frame (mungkin sudah di dalam kolom)" };
  const before = f.children.map(c => c.name);
  const band = ensureHeaderBand(f);
  f.appendChild(f.findOne(n => n.name === FIX_HEADER.bandName));
  f.appendChild(header); // ke ujung atas tumpukan (anak terakhir)
  f.numberOfFixedChildren = 2;
  const after = f.children.map(c => c.name);
  const fixedPartition = f.children.slice(-f.numberOfFixedChildren).map(c => c.name);
  const ok = fixedPartition.includes(FIX_HEADER.headerText) && fixedPartition.includes(FIX_HEADER.bandName)
    && f.numberOfFixedChildren === 2;
  figma.notify("FIX-HEADER: ok=" + ok + " count=" + f.numberOfFixedChildren
    + " fixedPartition=" + JSON.stringify(fixedPartition)
    + " band=" + JSON.stringify(band)
    + " before=" + JSON.stringify(before) + " after=" + JSON.stringify(after));
  return { ok, count: f.numberOfFixedChildren, fixedPartition, band, before, after };
}
```

Catatan pemakaian:
- `fixHeaderExperiment` HANYA untuk S11. Frame lain yang punya `backHeader` (S12, S15, S16, S17) TIDAK otomatis ikut — tiap frame diputuskan sesudah S11 terbukti; pola yang sama berlaku, daftarnya diisi dari file asli.
- `appendChild` pada node yang sudah jadi anak HANYA memindahkannya (tidak menggandakan). Run ke-2: band sudah ada (`created: false`), header sudah di ujung, count sudah 2 — 0 perubahan.
- Wiring #14 TIDAK disentuh: reaksi dan `flowStartingPoints` tidak berubah; scroll pass hanya menulis dua properti prototipe.

## Bagian 3 — Audit pass (baseline scroll file)

```js
// --- Audit scroll (TERDOKUMENTASI 6 Des 2026) ---
function auditScroll() {
  const rows = [];
  for (const sec of figma.currentPage.children) {
    if (sec.type !== "SECTION") continue;
    for (const f of sec.children) {
      if (f.type !== "FRAME") continue;
      rows.push({ frame: f.name, h: Math.round(f.height), overflow: f.overflowDirection,
        fixed: f.numberOfFixedChildren,
        fixedNames: f.numberOfFixedChildren > 0 ? f.children.slice(-f.numberOfFixedChildren).map(c => c.name) : [] });
    }
  }
  figma.notify("AUDIT-SCROLL: frames=" + rows.length + " vertical=" + rows.filter(r => r.overflow === "VERTICAL").length
    + " fixed=" + rows.filter(r => r.fixed > 0).length + " " + JSON.stringify(rows));
  return rows;
}
```

Nilai yang dicatat saat run pertama (bukan diklaim di sini): baseline SEBELUM scroll pass — ekspektasi overflow NONE di semua 57 frame + fixed 0 di semua frame (properti ini belum pernah dipakai). Bila baseline bukan itu, selidiki dulu siapa yang menulis sebelum menambah yang baru.

## Penerapan konkret di SnugCall (v9.8)

1. **S11 bisa digulung di prototipe.** Frame 2290px dengan VERTICAL: di presentasi (viewport perangkat 800), user menggulung konten Bantuan seperti menggulung layar asli — bukan menggulung kanvas Figma. Ini menutup sebagian kelemahan audit #16/#17: "Cara berhenti" dan "Batas Android" tetap jauh, tapi kini terjangkau dengan gestur yang sama seperti di aplikasi.
2. **Header "‹ Kembali" diam di atas (bila varian eksperimen lolos).** Jalan keluar S11 selalu terlihat — menutup celah REL C #13 (jalan keluar tanpa dialog panjang) untuk layar terpanjang di file. Tanpa band, header fixed akan cacat visual; band adalah bagian eksperimen, bukan hiasan.
3. **S00/S12/S15 ikut tercakup oleh aturan ukur, bukan daftar nama.** Frame-state yang ternyata > 800 ikut VERTICAL otomatis; yang ≤ 800 tetap NONE. Audit memberi dua angka baru (jumlah frame VERTICAL, jumlah frame ber-fixed-children) untuk verify-all satu-pass (#12 inventaris) bila nanti digabung.
4. **Yang TIDAK berubah.** Reaksi 25/25 (#14) dan audit CTA 150/0 tidak disentuh; export PNG @2x (#20) tetap mengekspor frame penuh (2290px utuh), bukan viewport 800; kolom auto-layout v8 (#16) tetap menggulung sebagai satu anak frame; Sticky TIDAK dipakai di mana pun (tidak ada jalurnya dari plugin).

## Batas (jujur)

- `numberOfFixedChildren` menghitung dari ujung mana TIDAK dinyatakan di halaman resmi. Snippet mendesain eksperimen dua varian (A: pindah ke ujung + count; B: biarkan di awal + count) dan menyerahkan keputusan ke cek visual sesi build (panel Layers harus menunjukkan "‹ Kembali" + "header-band" di seksi Fixed; presentasi: header diam, kolom menggulung). Sampai cek itu lolos, header tetap TIDAK diklaim.
- Sticky TIDAK tersedia dari plugin — terbukti dari ketiadaan di typings v1.97.0 + [komunitas] soal error STICKY_SCROLLS. Bila suatu layar butuh sticky (bukan fixed), jalurnya hanya klik manual di tab Prototype; catat sebagai kerja manual, bukan kapasitas plugin.
- `overlayPositionType` / `overlayBackground` / `overlayBackgroundInteraction` hanya-baca di typings — overlay (mis. S08 sebagai overlay di atas aplikasi lain) TIDAK bisa diatur dari plugin; tidak diteliti di run ini.
- Preserve/reset scroll position antar-frame (Help Center) adalah pengaturan prototipe di luar Plugin API setahu run ini — tidak ada properti yang ditemukan di typings untuk itu. Bila navigasi S06→S11 mendarat di tengah halaman karena posisi scroll dipertahankan, itu temuan sesi build, bukan cacat snippet.
- Aturan ambang 800 memakai tinggi perangkat desain, bukan ukuran viewport presentasi sesungguhnya. Bila Dany mempresentasikan dengan perangkat berbeda, ambang ini ditinjau — tapi aturan ukur (bukan daftar nama) membuat peninjauan itu satu angka, bukan 57 edit.
- Menulis `overflowDirection` pada frame yang kontennya TIDAK melebihi batasnya tidak menimbulkan scroll (tidak ada yang bisa digulung) — aman, tapi juga tidak teruji visual sampai ada frame yang benar-benar menggulung.

## Dampak konkret

Build v9.8: layar-layar panjang (S11 2290, S00 978, S12 938, S15/state yang terukur > 800) lahir dengan scroll vertikal prototipe yang benar — Dany bisa menguji Bantuan dengan menggulung seperti di HP, bukan dengan zoom-out kanvas; "‹ Kembali" S11 menjadi kandidat header tetap pertama (varian diputuskan cek visual); audit memberi dua angka baru (frame VERTICAL, frame ber-fixed-children) untuk verify-all. Tanpa kapasitas ini, prototipe v9.8 tetap memamerkan 25 reaksi yang semuanya mendarat di layar yang tidak bisa digulung.

## Kriteria TERBUKTI

Scroll pass + audit jalan di file SnugCall asli: audit baca-balik tiap frame (nama, tinggi, overflow sebelum/sesudah sama dengan aturan ukur) + run ke-2 identik (0 perubahan) + presentasi: S11 menggulung di viewport 800 dan konten di bawah 800px tercapai; untuk header tetap: panel Layers menunjukkan "‹ Kembali" + "header-band" di seksi Fixed DAN presentasi menunjukkan header diam sementara kolom menggulung, tanpa teks bertumpuk; varian yang kalah (A atau B) dicoret dari snippet.
