# Export Pipeline SnugCall — `exportSettings` persisten + `exportAsync`

Status: TERDOKUMENTASI 6 Nov 2026 (run cron REL A). Belum dieksekusi di file —
eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang
menyentuh file Figma). Nol kuota MCP dipakai.

## Sumber resmi (URL dicatat, bukan karangan)

- `node.exportAsync(settings)` — tanpa settings default-nya PNG 1x; PNG @2x =
  `{ format: 'PNG', constraint: { type: 'SCALE', value: 2 } }`, mengembalikan
  `Uint8Array`. Didukung di FrameNode, SectionNode, ComponentNode, InstanceNode,
  dan 30+ tipe node lain (daftar lengkap di halaman ini).
  https://developers.figma.com/docs/plugins/api/properties/nodes-exportasync/
- `ExportSettings` — dipakai properti `exportSettings` DAN fungsi `exportAsync`.
  `ExportSettingsImage`: `format: 'JPG' | 'PNG'`, `constraint?: { type:
  "SCALE" | "WIDTH" | "HEIGHT", value: number }` (default SCALE 1 = 100%).
  Properti umum: `suffix?: string` (ditempel ke nama file saat export),
  `contentsOnly?: boolean` (default true — hanya isi node, bukan layer
  bertumpuk di area yang sama), `useAbsoluteBounds?: boolean` (default false),
  `colorProfile?: 'DOCUMENT' | 'SRGB' | 'DISPLAY_P3_V4'` (default 'DOCUMENT').
  Saat MEMBACA `exportSettings`, selalu cek `format` dulu sebelum properti lain.
  https://developers.figma.com/docs/plugins/api/ExportSettings/
- Contoh resmi menaruh hasil export kembali ke kanvas: `figma.createImage(bytes)`
  → `image.hash` → fill `{ type: 'IMAGE', imageHash, scaleMode: 'FILL',
  scalingFactor: 1 }` pada frame baru. Pola ini = contact sheet di dalam file.
  (Halaman `exportAsync` yang sama, contoh pertama.)

## Dua jalur — jangan dicampur

1. **Persisten (`exportSettings` di node).** Satu kali di-set, tersimpan di file.
   Dany tinggal pilih frame di panel Export / Dev Mode → Export, dan Figma
   mengeluarkan PNG @2x bernama `<nama-frame>@2x.png` tanpa setup per frame.
   Inilah jalur utama untuk screenshot store (frame 360×800 → PNG 720×1600).
2. **Sekali-jalan (`exportAsync`).** Mengembalikan byte di thread utama plugin.
   Berguna di DALAM file: export frame → `createImage` → tempel sebagai image
   fill (contact sheet / papan bukti visual). BUKAN jalan unduh file massal:
   mengeluarkan byte dari Figma sebagai file butuh UI plugin
   (`figma.ui` + postMessage + anchor download) — itu build terpisah, jangan
   diklaim di sini.

## Cakupan (disiplin yang sama dengan patcher Text Styles)

- Target: 57 frame layar di page 01_Flows (22 utama + 35 state) — frame yang
  namanya berpola layar/state. BUKAN cover, palet, legenda, FLOW MAP, atau
  komponen page 02 (komponen bukan screenshot store).
- Setting kanonis per frame: `[{ format: 'PNG', suffix: '@2x', constraint:
  { type: 'SCALE', value: 2 } }]` — SATU setting per frame. Dua setting
  (mis. 1x + 2x) = dua file per export; jangan tambah tanpa keputusan Dany.
- Idempoten: baca-balik `node.exportSettings` dulu; tulis hanya bila
  format/constraint/suffix belum sama persis. Run ke-2 harus 0 tulis.
- `contentsOnly` dibiarkan default true: frame layar tidak punya layer
  bertumpuk di luar batasnya yang perlu ikut ke-export; overlay S08 adalah
  frame sendiri, bukan tumpangan.

## Snippet — setter idempoten (gaya builder yang sudah ada)

```js
// Taruh di builder (v9.8) sesudah flows() + states(), ATAU patcher sekali-jalan.
// Prasyarat: node adalah FrameNode layar di page 01_Flows.
const EXPORT_2X = { format: 'PNG', suffix: '@2x', constraint: { type: 'SCALE', value: 2 } };

function exportSettingSama(a, b) {
  if (!a || !b) return false;
  return a.format === b.format
    && a.suffix === b.suffix
    && a.constraint && b.constraint
    && a.constraint.type === b.constraint.type
    && a.constraint.value === b.constraint.value;
}

function setExport2x(frame) {
  const cur = (frame.exportSettings || [])[0];
  if (exportSettingSama(cur, EXPORT_2X)) return 'sudah';
  frame.exportSettings = [EXPORT_2X];
  return 'ditulis';
}

// Sapu semua frame layar (pola findFrame yang sudah ada di builder):
// let ditulis = 0, sudah = 0;
// for (const f of layarFrames) { setExport2x(f) === 'ditulis' ? ditulis++ : sudah++; }
// figma.notify(`EXPORT-2X: ditulis ${ditulis}, sudah ${sudah}`);
```

## Snippet — audit baca-balik (plugin baca-saja, pola AUDIT-LOG)

```js
// Hitung frame layar yang exportSettings-nya persis EXPORT_2X vs yang belum.
// Jangan pakai skipInvisibleInstanceChildren di sini: frame layar selalu tampak,
// tapi audit ini membaca properti node — flag itu hanya mempercepat traversal,
// bukan mengubah hasil baca exportSettings.
function auditExport(frames) {
  let ok = 0, belum = [], lain = [];
  for (const f of frames) {
    const s = (f.exportSettings || [])[0];
    if (exportSettingSama(s, EXPORT_2X)) ok++;
    else if (!s) belum.push(f.name);
    else lain.push(f.name + ' → ' + s.format + ' ' + (s.constraint || {}).value + 'x');
  }
  return { ok, belum, lain };
}
```

## Snippet — contact sheet dari exportAsync (pola contoh resmi)

```js
// Satu frame → PNG @2x → image fill di frame baru. Berguna untuk papan bukti
// visual (mis. deret screenshot Alur 1 dalam satu frame) tanpa keluar Figma.
async function frameKeGambar(frame, x, y) {
  const bytes = await frame.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 2 } });
  const image = figma.createImage(bytes);
  const holder = figma.createFrame();
  holder.name = 'SHOT — ' + frame.name;
  holder.x = x; holder.y = y;
  holder.resize(frame.width, frame.height);
  holder.fills = [{ type: 'IMAGE', imageHash: image.hash, scaleMode: 'FILL', scalingFactor: 1 }];
  return holder;
}
// CATATAN: exportAsync 57 frame berurutan = 57 render; jalankan per alur saja
// (5–13 frame), bukan sekaligus — biaya render per frame belum terukur.
```

## Batas yang sudah diketahui (jangan dilanggar)

- Video export (MP4/GIF/WebM) HANYA untuk top-level frame berisi animasi
  NATIVE Figma, dan TIDAK bisa disimpan di `exportSettings` (hanya lewat
  `exportAsync`, hanya saat jalan di Figma). Poster Lottie TIDAK tertutup
  jalur ini — Lottie adalah file animasi luar, bukan animasi native Figma.
  Kandidat #2 inventaris tetap terbuka, jalurnya render still dari file.
- `exportAsync` tanpa settings = PNG 1x. Lupa constraint = screenshot setengah
  resolusi yang dibutuhkan store. Setter di atas menutup lubang ini dengan
  membuat 2x sebagai default yang tertulis, bukan yang diingat.
- Nama file export mengikuti nama node + suffix: nama frame layar harus tetap
  berpola "Layar / State" — nama berantakan = file export berantakan.
- Rebuild builder TIDAK menghapus `exportSettings` (properti node, bukan
  hasil cleanup) — tapi frame yang dibangun ulang dari nol lahir TANPA
  setting; karena itu setter ini wajib jadi langkah builder (v9.8), bukan
  patcher sekali-jalan yang dilupakan. Pelajaran yang sama dengan Text Styles
  v9.6: yang tidak masuk builder = hilang di rebuild berikutnya.

## Dampak konkret (kenapa ini naik kelas)

- Build berikutnya (v9.8): 57 frame layar lahir dengan export PNG @2x —
  Dany export screenshot store dari Dev Mode tanpa setup per frame.
- Verdict berikutnya: audit baca-balik memberi angka (mis. 57/57 siap export)
  sebagai ganti pengecekan manual panel Export per frame.
- Contact sheet: deret screenshot satu alur bisa ditempel di file sebagai
  bukti visual tanpa screenshot manual per frame.
