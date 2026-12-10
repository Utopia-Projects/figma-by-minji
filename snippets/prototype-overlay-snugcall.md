# Prototype overlay - navigasi OVERLAY + CLOSE untuk S08 (SnugCall)

Status: **TERDOKUMENTASI 10 Des 2026** (run cron REL A - Kapasitas Baru).
Menutup celah wiring prototype #14 dan catatan terbuka di batas snippet #28 ("overlay TIDAK bisa diatur dari plugin; tidak diteliti di run ini"): 25 reaksi terpasang hari ini semuanya NAVIGATE - NOL yang memakai OVERLAY (`grep` atas `~/workspace/snugcall-figma/plugin/*.js`, 10 Des 2026: satu-satunya `setReactionsAsync` di `code.js` baris 1415 memakai `navigation: "NAVIGATE"`). Akibatnya tiga frame tidak terjangkau di mode Present: S08 in-app, S08 overlay, dan S10 - padahal FLOW MAP menggambar jalur S07 ke S08 overlay dan S08 overlay ke S10 (`code.js` baris 1341, 1348) tanpa reaksi prototipe yang mewujudkannya. S08 adalah layar inti produk (pelindung aktif di atas aplikasi lain); prototipe yang tidak bisa menampilkannya putus di tengah Alur 2.
Eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang mengubah file Figma). Nol kuota MCP.

## Masalah yang ditutup

S07 "Armed" menyuruh user membuka aplikasi panggilan atau video ("Buka panggilan atau videomu." + baris pintasan WhatsApp dan YouTube, `code.js` baris 620-627), lalu pelindung muncul DI ATAS aplikasi itu sebagai overlay - bukan sebagai layar baru. Wiring #14 hanya mengenal NAVIGATE, jadi tidak ada cara plugin untuk menyatakan "tampil di atas layar sekarang, layar bawah tetap ada, dan bisa ditutup kembali". Kapasitas ini: navigasi OVERLAY + aksi CLOSE dari Plugin API, dengan batas kejujuran yang dicatat, bukan diasumsikan.

## Sumber

Resmi (diakses 10 Des 2026):
- Halaman `Reaction`, Plugin API Figma: https://developers.figma.com/docs/plugins/api/Reaction/
  - Tanda tangan: `type Reaction = { action?: Action, actions?: Action[], trigger: Trigger | null }`.
  - "The `action` field is now deprecated and replaced by the `actions` field in order to allow for multiple `Actions` on a `Reaction`." - bentuk yang sama dengan yang dipakai `wire()` #14.
  - "When setting reactions, each `Reaction` must contain both a `Trigger` and a non-empty list of `Action` objects."
- Typings resmi `@figma/plugin-typings@1.97.0` (versi yang sama dengan yang dikutip #28): https://app.unpkg.com/@figma/plugin-typings@1.97.0/files/plugin-api.d.ts
  - `declare type Navigation = 'NAVIGATE' | 'SWAP' | 'OVERLAY' | 'SCROLL_TO' | 'CHANGE_TO'` (baris 2766). OVERLAY adalah nilai `navigation` pada aksi NODE yang sama - BUKAN tipe aksi terpisah. Tidak ada `OPEN_OVERLAY` / `CLOSE_OVERLAY` / `SWAP_OVERLAY` sebagai tipe aksi; yang ada adalah `{ type: 'BACK' | 'CLOSE' }` (baris 2584) dan varian NODE di bawah ini.
  - Varian NODE (baris 2670-2690): `{ type: 'NODE', destinationId, navigation, transition, preserveScrollPosition?, overlayRelativePosition?, resetVideoPosition?, resetScrollPosition?, resetInteractiveComponents? }`.
  - `declare type OverlayPositionType = 'CENTER' | 'TOP_LEFT' | 'TOP_CENTER' | 'TOP_RIGHT' | 'BOTTOM_LEFT' | 'BOTTOM_CENTER' | 'BOTTOM_RIGHT' | 'MANUAL'` (baris 2830-2846).
  - `declare type OverlayBackgroundInteraction = 'NONE' | 'CLOSE_ON_CLICK_OUTSIDE'` (baris 2864).
  - `interface FramePrototypingMixin { overflowDirection: OverflowDirection; numberOfFixedChildren: number; readonly overlayPositionType: OverlayPositionType; readonly overlayBackground: OverlayBackground; readonly overlayBackgroundInteraction: OverlayBackgroundInteraction; }` (baris 3452-3464). Ketiga properti overlay HANYA-BACA dari plugin - titik ini yang membuat #28 menulis "tidak bisa diatur dari plugin". Yang bisa ditulis plugin hanyalah `navigation: 'OVERLAY'` pada reaksinya; posisi, latar, dan tutup-saat-klik-di-luar hanya dari tab Prototype di UI.
  - `interface ReactionMixin { reactions: ReadonlyArray<Reaction>; setReactionsAsync(reactions: Array<Reaction>): Promise<void>; }` (baris 3478-3484). `reactions` BISA DIBACA - audit baca-balik overlay tidak butuh toast atau noodle.
  - `Trigger` (baris 2718-2764): `ON_CLICK` / `ON_HOVER` / `ON_PRESS` / `ON_DRAG`, `AFTER_TIMEOUT` (`timeout` dalam milidetik), `MOUSE_ENTER` / `MOUSE_LEAVE` / `MOUSE_UP` / `MOUSE_DOWN` (`delay`), `ON_KEY_DOWN`, `ON_MEDIA_HIT`, `ON_MEDIA_END`.
- Help Center "Create overlays in your prototypes": https://help.figma.com/hc/en-us/articles/360039818254-Create-overlays-in-your-prototypes
  - "Overlays allow you to show new content or information above the current screen in a prototype."
  - "Figma usually applies interaction settings to just that the connection. When you create an overlay, Figma applies those settings to the overlay itself, not the connection." - alasan kenapa posisi/latar/tutup-di-luar hidup di frame tujuan, bukan di reaksi.
  - "Position: The location of the overlay relative to the original frame. Choose from seven default options or set a position manually." + "Close when clicking outside" + "Add background behind overlay" - ketiganya pengaturan UI, sejalan dengan `readonly` di typings.
  - "The overlay must be inside a frame." - S08 overlay adalah FrameNode, syarat terpenuhi.

[komunitas] (dilabeli, bukan sumber perilaku inti):
- Forum Figma (dua thread, 2024-2025): `overlayPositionType` / `overlayBackgroundInteraction` hanya-baca dari plugin dan hanya bisa diatur di UI - sejalan dengan `readonly` di typings; dipakai sebagai koroborasi, bukan dasar snippet.
- Tutorial komunitas: "an overlay that opens but has no way back" adalah kesalahan prototipe paling umum - aturan "setiap overlay wajib punya jalur tutup" di snippet ini mengikuti peringatan itu, tapi keputusan jalur tutupnya (Varian A/B) tetap diputuskan sesi build.

## Verifikasi struktur (dibaca dari builder nyata, 10 Des 2026)

- `wire()` (`code.js` baris 1408-1417): host dicari dari teks persis (`n.characters === label`, DFS atas `fromNode`), naik ke induk INSTANCE bila perlu (aturan #16), lalu `setReactionsAsync` SATU reaksi ON_CLICK + NODE + NAVIGATE + DISSOLVE 0.25 EASE_OUT + `preserveScrollPosition: false`. `wireOverlay` di bawah memakai host-resolution yang SAMA PERSIS - hanya `navigation` yang berubah.
- `WIRES` (`code.js` baris 1419): 23 entri + 2 wire ekstra (S04 state ke S06, S16 ke S16 state) = 25 reaksi. Daftar tujuan: S01, S02, S03, S03B, S04, S04B, S07, S12, S11, S09, S06, S15, S16, S13, M01, S14, S17. TIDAK ADA S08 (in-app maupun overlay) dan TIDAK ADA S10 - sebagai tujuan maupun sebagai sumber. Ketiganya tidak terjangkau di Present.
- `s08ov` (`code.js` baris 640-647): `frame("S08 / Overlay (Dark)", x, y)` - 360x800 dari `frame()` default (baris 223-227), `fills = fill(C.otherApp)` (latar aplikasi lain digambar sendiri, opak), ellipse kepala + rect bahu (pratinjau panggilan video), `holdPill` di y=16, anotasi di y=748. Frame layar penuh, bukan kartu kecil.
- `holdPill` (`code.js` baris 409-413): menaruh instance HoldPill + anak teks "label" = label yang dilewatkan. Di S08ov labelnya "Sentuhan ditahan · tahan 2 dtk untuk buka" (baris 645). Teks yang sama muncul di dua layar lain (baris 594, 1056), tapi `wire()` hanya mencari DI DALAM `fromNode`, jadi di dalam S08ov label itu unik.
- `findNode("S08")` (`code.js` baris 1391-1398): cocok `startsWith("S08 /")`, mengembalikan yang PERTAMA ditemui - s08in dibangun sebelum s08ov, jadi `findNode("S08")` mengembalikan S08 in-app. Tujuan overlay WAJIB memakai `findFrame(page, "S08", "Overlay")` (pola yang sudah dipakai FLOW MAP, baris 1326). Jebakan ini dicatat di snippet, bukan ditemukan saat run.
- `shortcutRow` (`code.js` baris 396-400): instance ShortcutRow + anak teks "label" = nama aplikasi. S07 punya dua baris: "WhatsApp" dan "YouTube" (baris 626-627). Keduanya bisa jadi host `wireOverlay` dengan mekanisme yang sama seperti wire biasa.
- S07 (`code.js` baris 613-629): salinan "Sentuhan belum ditahan. Buka panggilan atau video, lalu ketuk kontrol SnugCall yang mengambang." + "Persiapan dibatalkan setelah 60 detik tanpa aktivasi." Angka 60 detik adalah batas BATAL OTOMATIS, bukan pemicu aktivasi - jadi `AFTER_TIMEOUT` DITOLAK sebagai pemicu overlay (tidak ada fakta produk yang menetapkan nilainya); pemicunya adalah ketukan baris pintasan, sesuai salinan layar.

## Bagian 1 - Wire overlay + wire close

Aturan: overlay dibuka dengan `navigation: "OVERLAY"`, transisi DISSOLVE 0.25 EASE_OUT yang sama dengan #14 (satu bahasa gerak di seluruh prototipe), `preserveScrollPosition: false`. Setiap overlay WAJIB punya jalur tutup dalam pass yang sama - overlay tanpa tutup adalah jalan buntu di Present (tidak ada tombol tutup bawaan Figma untuk overlay layar penuh; "Close when clicking outside" tidak berlaku karena tidak ada "di luar" pada frame 360x800, dan pengaturannya pun hanya-baca dari plugin).

```js
// --- Prototype overlay pass (TERDOKUMENTASI 10 Des 2026; snippet figma-snippets/prototype-overlay-snugcall.md) ---
// Cakupan: page 01_Flows. WIRES biasa (#14) TIDAK disentuh; pass ini hanya MENAMBAH.
// Prasyarat: frame S08 overlay sudah dibangun flows() + wiring #14 sudah jalan (host dicari dari teks label).
const OVERLAY_TRANSITION = { type: "DISSOLVE", duration: 0.25, easing: { type: "EASE_OUT" } };

// Sama seperti wire() code.js, tapi navigation OVERLAY. Satu wire per host: host yang sudah
// punya reaksi DILEWATI (SKIP), bukan ditimpa - setReactionsAsync mengganti SEMUA reaksi host.
async function wireOverlay(fromNode, label, toNode, WLOG) {
  if (!fromNode || !toNode) { WLOG.push("SKIP no-node: " + label); return "SKIP"; }
  let host = null;
  const dfs = (n) => { if (host) return; if (n.type === "TEXT" && n.characters === label) { host = n; return; } if (n.children) for (const c of n.children) dfs(c); };
  dfs(fromNode);
  if (!host) { WLOG.push("MISS label: " + fromNode.name + " :: " + label); return "MISS"; }
  if (host.parent && host.parent.type === "INSTANCE") host = host.parent;
  if (host.reactions && host.reactions.length > 0) { WLOG.push("SKIP has-reactions: " + fromNode.name + " :: " + label); return "SKIP"; }
  try {
    await host.setReactionsAsync([{ trigger: { type: "ON_CLICK" }, actions: [{ type: "NODE", destinationId: toNode.id, navigation: "OVERLAY", transition: OVERLAY_TRANSITION, preserveScrollPosition: false }] }]);
    return "OK";
  } catch (e) { WLOG.push("FAIL " + fromNode.name + " :: " + label + " -> " + e.message); return "FAIL"; }
}

// Jalur tutup: aksi CLOSE tanpa destinationId. Satu reaksi ON_CLICK pada host yang sama
// mekanismenya dengan wireOverlay, tapi actions-nya [{ type: "CLOSE" }].
async function wireClose(fromNode, label, WLOG) {
  if (!fromNode) { WLOG.push("SKIP no-node: " + label); return "SKIP"; }
  let host = null;
  const dfs = (n) => { if (host) return; if (n.type === "TEXT" && n.characters === label) { host = n; return; } if (n.children) for (const c of n.children) dfs(c); };
  dfs(fromNode);
  if (!host) { WLOG.push("MISS label: " + fromNode.name + " :: " + label); return "MISS"; }
  if (host.parent && host.parent.type === "INSTANCE") host = host.parent;
  if (host.reactions && host.reactions.length > 0) { WLOG.push("SKIP has-reactions: " + fromNode.name + " :: " + label); return "SKIP"; }
  try {
    await host.setReactionsAsync([{ trigger: { type: "ON_CLICK" }, actions: [{ type: "CLOSE" }] }]);
    return "OK";
  } catch (e) { WLOG.push("FAIL " + fromNode.name + " :: " + label + " -> " + e.message); return "FAIL"; }
}
```

Tabel wire yang diusulkan (diputuskan di sesi build; nama tujuan diisi dari file asli, bukan ditebak):

```js
// --- WIRES_OV (diusulkan 10 Des 2026; eksekusi menunggu sesi build) ---
const S08OV = findFrame(page, "S08", "Overlay"); // JANGAN findNode("S08") - itu S08 in-app.
const S08IN = findNode("S08");                    // S08 in-app (dipakai hanya Varian B).
const WIRES_OV = [
  ["S07", "WhatsApp", S08OV],  // buka aplikasi panggilan -> pelindung muncul di atasnya
  ["S07", "YouTube", S08OV],   // buka aplikasi video -> pelindung muncul di atasnya
];
for (const [a, label, to] of WIRES_OV) await wireOverlay(findNode(a), label, to, WLOG);

// Jalur tutup - DUA varian, satu yang hidup sesudah sesi build (yang kalah dicoret dari snippet):
// Varian A (utama): ketuk pill = demo tahan 2 detik -> CLOSE, kembali ke S07 (layar bawah utuh).
await wireClose(findNode("S08", "Overlay"), "Sentuhan ditahan · tahan 2 dtk untuk buka", WLOG);
// Varian B (alternatif): ketuk pill -> NODE ke S08in (tampilan dalam aplikasi sesudah buka kunci).
// await wire(findNode("S08", "Overlay"), "Sentuhan ditahan · tahan 2 dtk untuk buka", S08IN);
// Catatan: wire() NAVIGATE biasa - bukan wireClose. Jangan jalankan A dan B sekaligus di host yang sama
// (guard has-reactions akan SKIP yang kedua; putuskan dulu, baru jalankan yang dipilih).
```

Catatan pemakaian:
- `findNode("S08", "Overlay")` juga bisa dipakai sebagai pengganti `findFrame(page, "S08", "Overlay")` (keduanya cocok `includes("Overlay")`); yang dilarang hanya `findNode("S08")` tanpa argumen kedua.
- `overlayRelativePosition` SENGAJA tidak dipakai: field itu hanya berlaku bila `overlayPositionType` tujuan adalah MANUAL, dan MANUAL tidak bisa ditulis dari plugin (readonly). Menulisnya tanpa MANUAL tidak berpengaruh - snippet tidak menulis field yang tidak berpengaruh.
- Nilai `overlayPositionType` / `overlayBackground` / `overlayBackgroundInteraction` tujuan TIDAK ditulis, tapi DIBACA di audit (Bagian 2) dan dilaporkan - supaya sesi build tahu apa yang Figma pegang, tanpa mengklaim bisa mengubahnya dari plugin.
- Integrasi ke builder v9.8: `wireOverlay` + `wireClose` + `WIRES_OV` masuk fase wiring `code.js` (sesudah loop `WIRES`, sebelum `flowStartingPoints`), supaya rebuild dari nol mereproduksi 28 reaksi, bukan 25. Sebagai skrip sekali-jalan terpisah, pass ini juga bisa jalan di file v9.7 yang sudah dibangun - dengan guard has-reactions yang sama.

## Bagian 2 - Audit pass (baca-balik overlay + keterjangkauan)

```js
// --- Audit overlay (TERDOKUMENTASI 10 Des 2026) ---
// Membaca reactions tiap host (properti reactions bisa dibaca, typings 1.97.0 baris 3480)
// + membaca tiga properti overlay tujuan (readonly, tapi bisa dibaca).
function auditOverlays() {
  const page = figma.currentPage; // pastikan 01_Flows sebelum run
  const rows = [];
  const navCount = { NAVIGATE: 0, OVERLAY: 0, SWAP: 0, OTHER: 0 };
  let closeCount = 0;
  const reach = new Set();
  for (const sec of page.children) {
    if (sec.type !== "SECTION") continue;
    for (const f of sec.children) {
      if (f.type !== "FRAME") continue;
      for (const r of (f.reactions || [])) {
        for (const a of (r.actions || [])) {
          if (a.type === "NODE" && a.destinationId) {
            navCount[a.navigation] = (navCount[a.navigation] || 0) + 1;
            if (a.navigation === "OVERLAY") {
              const dest = figma.getNodeById(a.destinationId);
              rows.push({ from: f.name, trigger: r.trigger && r.trigger.type, dest: dest ? dest.name : a.destinationId,
                destPos: dest ? dest.overlayPositionType : null,
                destBg: dest ? JSON.stringify(dest.overlayBackground) : null,
                destCloseOutside: dest ? dest.overlayBackgroundInteraction : null });
              reach.add(a.destinationId);
            }
            if (a.navigation === "NAVIGATE") reach.add(a.destinationId);
          }
          if (a.type === "CLOSE") closeCount++;
        }
      }
    }
  }
  // Keterjangkauan: frame layar yang TIDAK jadi tujuan reaksi apa pun (dari flow starting points pun tidak).
  const unreached = [];
  for (const sec of page.children) {
    if (sec.type !== "SECTION") continue;
    for (const f of sec.children) {
      if (f.type === "FRAME" && !reach.has(f.id)) unreached.push(f.name);
    }
  }
  figma.notify("AUDIT-OVERLAY: navigate=" + navCount.NAVIGATE + " overlay=" + (navCount.OVERLAY || 0)
    + " close=" + closeCount + " unreached=" + JSON.stringify(unreached)
    + " rows=" + JSON.stringify(rows));
  return { navCount, closeCount, rows, unreached };
}
```

Nilai yang dicatat saat run pertama (bukan diklaim di sini): baseline SEBELUM pass overlay - ekspektasi navigate=25, overlay=0, close=0, unreached berisi S08 in-app + S08 overlay + S10 (tiga nama persis, bukan kira-kira). Sesudah pass: ekspektasi navigate=25 (regresi NOL), overlay=2, close=1 (Varian A) atau 0 + navigate=26 (Varian B), unreached berisi S08 in-app + S10 saja (Varian A) atau S10 saja (Varian B). S10 tetap tidak terjangkau di kedua varian - lihat Batas.

## Penerapan konkret di SnugCall (v9.8)

1. **Alur 2 bisa dimainkan utuh sampai ke pelindung aktif.** S07 ketuk WhatsApp/YouTube -> S08 overlay muncul di atas S07 (layar bawah tetap S07 di tumpukan, sesuai produk: pelindung tampil di atas aplikasi lain) -> ketuk pill menutup kembali ke S07. Dany bisa mendemonstrasikan inti produk tanpa keluar dari Present.
2. **FLOW MAP dan prototipe akhirnya sepakat.** Jalur S07 ke S08 overlay yang hari ini hanya garis di FLOW MAP mendapat reaksi yang bisa diklik; audit keterjangkauan memberi angka (frame tak terjangkau) yang bisa dilacak tiap rebuild, sama seperti angka CTA dan wiring.
3. **Yang TIDAK berubah.** 25 reaksi NAVIGATE #14 tidak disentuh (guard has-reactions + hitungan regresi di audit); `flowStartingPoints` tidak berubah; scroll #28 tidak berinteraksi (S07 dan S08 overlay sama-sama 800, tidak menggulung); export #20 tetap mengekspor frame penuh.

## Batas (jujur)

- Posisi overlay (CENTER / TOP_LEFT / ... / MANUAL), latar belakang overlay, dan tutup-saat-klik-di-luar HANYA-BACA dari plugin (`readonly` di `FramePrototypingMixin`, typings 1.97.0). Bila Dany mau S08 overlay di posisi selain bawaan Figma, atau mau latar gelap di belakangnya, jalurnya klik manual di tab Prototype dan dicatat sebagai kerja manual - bukan kapasitas plugin. Untuk frame layar penuh 360x800, ketiga pengaturan itu tidak mengubah hasil yang terlihat (tidak ada "di luar" untuk diklik; latar di belakang tertutup frame opak), jadi keterbatasan ini TIDAK menghalangi S08ov; untuk overlay kecil di masa depan (menu, tooltip), keterbatasan ini berlaku penuh.
- Nilai bawaan `overlayPositionType` frame baru TIDAK dinyatakan di halaman resmi yang dibaca run ini - snippet tidak mengklaim CENTER sebagai bawaan. Audit membaca dan melaporkan nilai aktualnya; sesi build memverifikasi visual di Present.
- `overlayRelativePosition` hanya berlaku bila tujuan MANUAL - tidak dipakai di snippet ini (lihat Bagian 1). Jangan menambahkannya "untuk jaga-jaga": field yang tidak berpengaruh adalah klaim yang menunggu dibantah.
- Ketuk pill sebagai demo tahan 2 detik adalah PENYEDERHANAAN (Varian A) - gestur tahan tidak bisa diwakili ON_CLICK. Bila Dany menolak penyederhanaan itu, Varian A dicoret dan Varian B (atau tidak ada jalur tutup dari pill, dengan penutup lewat alur gagal/berhenti) yang diputuskan. Jangan jalankan dua varian di host yang sama.
- S10 ("Failed") tetap tanpa jalur masuk sesudah pass ini - state galat bukan dipicu user. Kandidat yang dicatat, bukan diputuskan: tambah flow starting point ketiga "Alur 2 - Gagal aktif (S10)" supaya Dany bisa mempresentasikannya langsung; atau biarkan S10 hanya dijangkau navigasi manual di kanvas. Keputusan di sesi build.
- S08 in-app tetap tanpa jalur masuk pada Varian A - ia adalah tampilan yang sama dengan konteks berbeda (di dalam aplikasi vs di atas aplikasi lain). Varian B menutupnya sebagai efek samping; bila Varian A yang menang, S08 in-app mendapat starting point sendiri atau tetap dijangkau manual - diputuskan sesi build, dicatat di sini supaya tidak hilang diam-diam.
- `SWAP` dan `SCROLL_TO` / `CHANGE_TO` (nilai `Navigation` lain di typings 1.97.0) TIDAK diteliti di run ini - overlay saja yang dikerjakan. `SET_VARIABLE` / `SET_VARIABLE_MODE` / `CONDITIONAL` juga tidak disentuh.

## Dampak konkret

Build v9.8: prototipe SnugCall mendapat 3 reaksi baru yang membuat Alur 2 bisa dimainkan sampai ke layar intinya - S07 ketuk WhatsApp/YouTube membuka S08 overlay di atas layar (bukan pindah layar), ketuk pill menutupnya kembali; FLOW MAP dan prototipe sepakat untuk pertama kalinya soal jalur S07-S08; audit memberi tiga angka baru (reaksi OVERLAY, aksi CLOSE, frame tak terjangkau) untuk verify-all satu-pass. Tanpa kapasitas ini, v9.8 tetap memamerkan 25 reaksi yang semuanya berhenti sebelum pelindung aktif - layar yang menjadi alasan produk ini ada.

## Kriteria TERBUKTI

Wire overlay + audit jalan di file SnugCall asli: baca-balik tiap host (aksi NODE + navigation OVERLAY + destinationId = id frame S08 overlay + trigger ON_CLICK + transisi DISSOLVE 0.25 EASE_OUT) + baca-balik aksi CLOSE di pill S08 overlay (Varian A) atau reaksi NAVIGATE pill ke S08 in-app (Varian B) + hitungan regresi navigate tetap 25 + unreached menyusut sesuai varian + run ke-2 identik (JSON reaksi sama, 0 perubahan) + presentasi: dari S07 ketuk WhatsApp membuka S08 overlay di atas S07, ketuk pill kembali ke S07 (Varian A) atau ke S08 in-app (Varian B), tanpa jalan buntu; varian yang kalah dicoret dari snippet.
