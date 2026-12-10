# Plugin UI — unduh hasil `exportAsync` sebagai file (`figma.showUI` + postMessage)

Status: TERDOKUMENTASI 24 Nov 2026 (run cron REL A). Belum dieksekusi di file —
eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang
menyentuh file Figma). Nol kuota MCP dipakai.

Menutup celah terbuka di #20 (export pipeline): "mengeluarkan byte sebagai file
butuh UI plugin" — separuh jalannya kini terdokumentasi resmi (UI + jembatan
pesan + transfer `Uint8Array`). Separuh akhirnya — klik anchor benar-benar
menghasilkan file di aplikasi desktop Figma — TIDAK ada di dokumentasi resmi
dan dicatat jujur sebagai [komunitas] + kriteria uji live di bawah.

## Sumber resmi (URL dicatat, bukan karangan)

- `figma.showUI(html, options?)` — "Enables you to render UI to interact with
  the user, or simply to access browser APIs. This function creates a modal
  dialog with an `<iframe>` containing the HTML markup in the `html` argument."
  Opsi: `visible` (default true), `width` (default 300, minimum 70), `height`
  (default 200, minimum 0), `title` (default nama plugin), `position`
  (koordinat canvas-space), `themeColors` (default false). Memanggil `showUI`
  saat UI sudah tampil = UI lama ditutup dulu sebelum yang baru tampil.
  https://developers.figma.com/docs/plugins/api/properties/figma-showui/
- "Creating a User Interface" — manifest wajib berisi `"ui": "ui.html"`;
  `__html__` adalah isi file itu. UI→plugin:
  `parent.postMessage({ pluginMessage: '...' }, '*')`; plugin→UI:
  `figma.ui.postMessage(42)`, diterima di UI sebagai
  `event.data.pluginMessage`. Sintaks keduanya SENGAJA berbeda — jangan
  disamakan. Data yang boleh lewat: objek, array, angka, string, boolean,
  `null`, `undefined`, `Date`, dan `Uint8Array`. Yang TIDAK boleh: `Blob`,
  `ArrayBuffer`, dan TypedArray selain `Uint8Array`. Pesan dari plugin
  diantre sampai iframe selesai loading. `themeColors` direkomendasikan
  (variabel CSS `--figma-color-bg`, `--figma-color-text`, dst. + class
  `figma-light`/`figma-dark` di `<html>`).
  https://developers.figma.com/docs/plugins/creating-ui/
  https://developers.figma.com/docs/plugins/css-variables/
- `figma.ui` — `show()` / `hide()` (UI tetap jalan saat hidden),
  `resize(width, height)` (minimum 70x0), `reposition(x, y)`,
  `getPosition()` (`{ windowSpace, canvasSpace }`, throw bila tak ada UI),
  `close()` (hancurkan iframe; kode di dalamnya berhenti),
  `postMessage(pluginMessage, options?)`, `onmessage`, `on('message', …)`,
  `once('message', …)`, `off('message', …)`.
  https://developers.figma.com/docs/plugins/api/figma-ui/
- Pemicu unduhan TIDAK ada di dokumentasi resmi [komunitas]: FAQ forum Figma
  "How do I trigger downloads?" hanya menjawab "Check out this thread: Proper
  way to save exports on the computer" — tanpa pola resmi di halaman itu
  sendiri. Karena itu langkah anchor-download di bawah DILABELI [komunitas]
  dan TIDAK diklaim terbukti sebelum uji live.
  https://forum.figma.com/ask-the-community-7/how-do-i-trigger-downloads-26006

## Model dua belah pihak (resmi) — jangan dicampur

- **Thread utama plugin (sandbox):** bisa membaca/mengubah file lewat global
  `figma`, tapi TIDAK punya DOM dan TIDAK punya browser API. Di sinilah
  `exportAsync` jalan — dan di sinilah ia MENTOK: byte tidak bisa keluar
  sebagai file dari sandbox.
- **UI iframe:** punya browser API penuh (Blob, URL.createObjectURL, anchor
  `download`), tapi TIDAK bisa melihat file Figma sama sekali.
- **Satu-satunya jembatan:** postMessage. Byte menyeberang sebagai
  `Uint8Array` (diizinkan resmi); `Blob` TIDAK bisa menyeberang — UI yang
  harus membangun `Blob` sendiri dari `Uint8Array` yang diterima.

## Integrasi ke plugin SnugCall (fakta file, bukan tebakan)

- `manifest.json` lokal (`~/workspace/snugcall-figma/plugin/manifest.json`,
  mirror folder mini) hari ini: `{"api":"1.0.0","editorType":["figma"],
  "id":"snugcall-hifi-builder-minji-20261102","main":"code.js",
  "name":"SnugCall HiFi Builder (Minji)"}` — TIDAK ada field `"ui"`.
  Eksporter butuh `"ui": "ui.html"` + berkas `ui.html` di folder yang sama;
  `__html__` hanya ada bila field itu terisi.
- Eksporter = plugin sekali-jalan TERPISAH (pola `devstatus-test-stamp.js`):
  folder/manifest sendiri, JANGAN ditempel ke builder v9.7 — builder jalan
  tanpa UI, dan `showUI` di tengah rebuild akan membuka modal tiap run.
  Slot plugin dipulihkan ke builder sesudah uji, seperti pola stempel
  devStatus 9 Nov.

## Snippet — thread utama (eksporter sekali-jalan)

```js
// export-download.js — plugin sekali-jalan terpisah. Prasyarat: layarFrames =
// 57 frame layar page 01_Flows (pola findFrame builder); manifest punya "ui".
figma.showUI(__html__, { width: 360, height: 320, title: 'SnugCall Export', themeColors: true });

figma.ui.onmessage = async (msg) => {
  if (msg.type === 'close') { figma.closePlugin(); return; }
  if (msg.type !== 'export-all') return;
  let ok = 0; const gagal = [];
  // Berurutan per frame (bukan Promise.all 57 render): biaya render per
  // frame belum terukur; konsisten dengan catatan #20 "jalankan per alur".
  for (const f of layarFrames) {
    try {
      const bytes = await f.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 2 } });
      // bytes = Uint8Array → BOLEH menyeberang postMessage (resmi).
      figma.ui.postMessage({ type: 'file', name: namaFile(f.name), bytes });
      ok++;
    } catch (e) { gagal.push(f.name); }
  }
  figma.ui.postMessage({ type: 'done', ok, gagal });
};

// '/' ilegal di nama file: "Layar / State" → "Layar — State@2x.png".
function namaFile(namaFrame) {
  return namaFrame.replace(/\s*\/\s*/g, ' — ') + '@2x.png';
}
```

## Snippet — UI (`ui.html`, di iframe; [komunitas] di bagian unduh)

```html
<button id="unduh">Unduh 57 PNG @2x</button>
<button id="selesai">Selesai</button>
<ol id="daftar"></ol>
<script>
  const antre = []; // { name, bytes } — bytes = Uint8Array dari plugin.
  onmessage = (event) => {
    const msg = event.data.pluginMessage;
    if (msg.type === 'file') {
      antre.push(msg);
      const li = document.createElement('li');
      li.textContent = msg.name + ' — siap';
      document.getElementById('daftar').appendChild(li);
    }
    if (msg.type === 'done') {
      document.getElementById('unduh').textContent =
        `Unduh ${msg.ok} PNG @2x` + (msg.gagal.length ? ` (${msg.gagal.length} gagal)` : '');
    }
  };

  // [komunitas] — langkah ini BUKAN dari dokumentasi resmi Figma:
  // Blob dibangun di UI (tidak bisa menyeberang postMessage), lalu anchor
  // download diklik. Pola web standar; perilaku di iframe Figma desktop
  // diputuskan uji live (lihat kriteria TERBUKTI).
  function unduhSatu({ name, bytes }) {
    const blob = new Blob([bytes], { type: 'image/png' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
  }

  // Desain aman default: SATU tombol per baris = satu klik user per file.
  // Varian "Unduh semua" (klik anchor berurutan + jeda) HANYA diuji live:
  // browser bisa memblokir unduhan ganda tanpa gestur per file [komunitas].
  document.getElementById('unduh').onclick = () => {
    if (!antre.length) return;
    unduhSatu(antre.shift()); // varian uji-live: loop + jeda atas antre
  };
  document.getElementById('selesai').onclick = () => {
    parent.postMessage({ pluginMessage: { type: 'close' } }, '*');
  };

  parent.postMessage({ pluginMessage: { type: 'export-all' } }, '*');
</script>
```

Catatan gaya UI: pakai `themeColors: true` + variabel CSS resmi
(`background: var(--figma-color-bg); color: var(--figma-color-text);`) supaya
jendela mengikuti tema Figma Dany. Jangan pakai `themeColors` bila UI
navigasi ke URL luar (catatan resmi di halaman CSS variables) — UI ini HTML
lokal, jadi aman. Bila daftar 57 baris meluber, besarkan jendela lewat
`figma.ui.resize()` dari thread utama, bukan CSS semata.

## Batas yang sudah diketahui (jangan dilanggar)

- `Blob` / `ArrayBuffer` / TypedArray selain `Uint8Array` TIDAK menyeberang
  postMessage (resmi). Jangan kirim `Blob` dari thread utama — kirim
  `Uint8Array`, bangun `Blob` di UI.
- Jangan panggil `figma.closePlugin()` sebelum UI selesai: menutup plugin
  menutup UI-nya juga. Alur tutup = tombol "Selesai" di UI → pesan `close` →
  thread utama menutup.
- `showUI` kedua menutup UI pertama (resmi) — eksporter tidak boleh dipanggil
  dua kali dalam satu run, dan tidak boleh jalan di dalam run builder.
- `visible: false` + `figma.ui.show()` tersedia sebagai varian "export dulu,
  tampil belakangan" — TIDAK dipakai di snippet utama (progress terlihat
  lebih jujur untuk 57 file).
- Ukuran transfer 57 PNG @2x (720×1600) sebagai pesan `Uint8Array` belum
  terukur — audit live mencatat waktu total run; bila lambat, pecah per alur
  (5–13 frame) seperti catatan #20.
- Nama file mengikuti nama frame + suffix: nama frame layar harus tetap
  berpola "Layar / State" (aturan #20) — `namaFile()` hanya membersihkan
  `/`, bukan memperbaiki nama berantakan.

## Kriteria TERBUKTI (uji live di aplikasi desktop Figma, sesi bersama Dany)

1. Run eksporter: 57/57 file mendarat di folder unduhan dengan nama persis
   `<nama-frame>@2x.png` (per alur: hitungan sama dengan audit CTA 14/19/4/8/12).
2. Diputuskan varian unduh mana yang hidup: tombol per file ATAU "Unduh semua"
   — yang kalah DICORET dari snippet, bukan dibiarkan dua-duanya.
3. Run ke-2 memberi hasil identik (57/57, nama sama, tanpa duplikat tertinggal).
4. Slot plugin dipulihkan ke builder v9.7 sesudah uji (pola 9 Nov).

## Dampak konkret (kenapa ini naik kelas)

- Build v9.8 export pipeline (#20) jadi ujung-ke-ujung: Dany menerima 57 file
  PNG @2x screenshot store sebagai FILE, bukan cuma setting di node atau
  contact sheet di dalam file — tanpa export manual per frame dari panel
  Export / Dev Mode.
- Verdict berikutnya: audit baca-balik memberi angka kesiapan export (57/57),
  dan uji live ini memberi angka file yang benar-benar keluar (57/57).
- Pola yang sama (UI + postMessage + `Uint8Array`) membuka kapasitas
  berikutnya yang hari ini masih buntu di sandbox: unduh log audit
  (VERIFY-LOG) dan unduh dump teks sebagai file — kandidat, bukan klaim.
