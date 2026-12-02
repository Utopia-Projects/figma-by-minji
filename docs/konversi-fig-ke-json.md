# Konversi .fig ke JSON: jalur yang benar-benar terverifikasi

Dokumen ini menggantikan langkah 1 lama di SKILL.md yang menulis
`figcraft-cli convert <berkas.fig> <keluar.json>`. Perintah itu tidak pernah
terverifikasi: evaluasi 15 Nov 2026 melaporkan `convert` menghasilkan
berkas .fig, arah sebaliknya dari yang dibutuhkan skill. Menulis ulang
dokumen ini adalah bagian dari menutup temuan roast 1 dan 9.

## Status versi dan runtime

- Alat: FigCraft CLI di Mac mini (bukan di VM tempat repo ini disunting).
  Jalur binary yang tercatat di playbook kuota:
  `cli/figcraft-cli-0.18.1-macos-universal/figcraft-cli` di folder
  kerja figcraft-artcraft mini.
- Versi yang tercatat pada evaluasi 15 Nov 2026: 0.18.1. Itu angka laporan
  evaluasi, bukan hasil pemeriksaan ulang.
- Di lingkungan repo ini, `figcraft-cli` TIDAK ada di PATH (diperiksa saat
  putaran perbaikan roast, Desember 2026). Jadi konversi di bawah ini
  berstatus: dijalankan dan terbukti pada sesi kerja nyata di mini
  (16 Nov 2026), TIDAK dijalankan ulang di lingkungan repo ini. Siapa pun
  yang menjalankannya lagi wajib memperbarui dokumen ini dengan versi dan
  keluaran yang ia lihat sendiri.

## Jalur konversi yang terbukti (SnugCall, 16 Nov 2026)

Sumber: `audit-perbaikan-snugcall-2026-11-16.md` di workspace Minji
(folder figcraft-artcraft, di luar repo; lihat arsip/README.md).

1. Kerja selalu di salinan: `kerja.fig` adalah salinan berkas asli;
   berkas asli di Downloads tidak disentuh.
2. `node.find` mengumpulkan semua id node per halaman.
3. `node.get` per node membaca tiap node (halaman 01: 1.865 node).
   Keluaran per node inilah yang menjadi JSON masukan sensus: id, nama,
   tipe, induk, dan kotak batas absolut.
4. Analisis kotak batas absolut dijalankan dengan Python di mini.
5. Render per frame untuk vonis visual: ekspor PNG per node
   (`export --node`). Render halaman penuh dari .fig yang dihasilkan
   rantai ini tersimpan sebagai `render-snugcall-p2-dari-fig.png`
   (1.319.202 byte, sha256
   13c078d052403180630dc562a5a3f2d4a50f6a0de141a159a88f6ec859cbf7f8,
   di folder figcraft-artcraft workspace Minji).

Angka hasil konversi dan audit file itu, dari laporan yang sama:

- Info berkas: 2.369 node, 45 styles, 15 variables, 2 images.
- 57 layar; margin negatif nol sesudah perbaikan.
- Ekspor frame S00 dari berkas asli dan berkas hasil perbaikan: MD5
  identik, b1ac666075c17c7a5902d044403dc342. Ekspor ulang tidak menggerus
  render layar yang tidak disentuh.
- Ukuran berkas hasil 210.589 byte vs asli 569.063 byte; selisihnya
  bagasi Figma (thumbnail dan metadata), dibuktikan bukan data hilang
  oleh hitungan struktur dan render di atas.
- Peringatan yang terbukti di sesi yang sama: ekspor .fig MENOMORI ULANG
  id node mengikuti urutan tumpuk. Id tidak pernah dibawa lintas ekspor;
  verifikasi selalu by nama dan geometri. Aturan ini kini dieksekusi oleh
  tools/mover.py.

Berkas .fig nyata yang ada di lingkungan repo ini saat dokumen ini
ditulis: `utopy-os-redesign-final.fig` (104.395 byte, sha256
95df095475b2f41de721b368afd9fee35cf734f681098c002e0aeaf84a528ad6,
folder utopy-os-redesign-2026-12-01 di workspace Minji). Konversinya
tidak dijalankan di sini karena CLI tidak tersedia di lingkungan ini.

## Skema JSON masukan sensus: figcraft-node-dump/1

tools/census.py, tools/cta_check.py, tools/token_audit.py, dan
tools/mover.py membaca satu skema yang sama:

```json
{
  "format": "figcraft-node-dump/1",
  "page": {"id": "0:1", "name": "01_Flows"},
  "expected": {"screens": 57, "flows": {"Alur 1": 14}},
  "overlay_exceptions": [
    {"a": "S02 / Beranda", "b": "S02 Overlay / Tooltip bantuan",
     "alasan": "Tooltip memang duduk di atas layar induknya.",
     "max_overlap_ratio": 1.0}
  ],
  "observasi_spacing": [
    {"path": "S01 / Sambutan", "konteks": "layar",
     "properti": "paddingLeft", "nilai": 24, "unit": "px"}
  ],
  "nodes": [
    {"id": "1:4", "name": "S01 / Sambutan", "type": "FRAME",
     "role": "screen", "parent": "1:3",
     "x": 40, "y": 100, "width": 360, "height": 800,
     "children_count": 30,
     "cta": {"kind": "Primary", "w": 312, "h": 56}}
  ]
}
```

Aturan skema:

- `x` dan `y` adalah koordinat absolut halaman, sudah dinormalisasi dari
  transform induk saat dump dibuat. Sensus tidak menebak asal koordinat.
- `role` menetapkan cakupan secara eksplisit: cover, flowmap, section,
  screen, overlay, connector-group, connector. Node FRAME tanpa role
  diperlakukan sebagai layar hanya bila namanya cocok pola layar.
- `expected` mengunci cakupan. Sensus gagal dengan kode 2 bila jumlah
  layar tidak cocok, supaya sensus cakupan nol tidak kelihatan bersih.
- Perlakuan gagal: JSON kosong atau skema asing = kode 2; node layar
  tanpa geometri terbaca = kode 2; halaman yang tidak ikut diekspor
  terlihat sebagai cakupan tidak cocok = kode 2. Tidak ada jalur diam.

## Kejujuran cakupan

Fixture di repo ini (folder fixtures/) adalah dump berbentuk skema di
atas yang ditulis tangan, BUKAN tangkapan mentah `node.get` dari file
produk: dump mentah sesi 16 Nov 2026 tidak diarsipkan sebagai berkas di
workspace yang bisa disalin ke repo. Itu sisa terbuka yang tercatat di
laporan perbaikan roast. Yang nyata dan bisa diperiksa dari sesi itu:
laporan auditnya, render PNG-nya, dan angka-angkanya di atas.
