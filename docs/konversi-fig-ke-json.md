# Konversi .fig ke dump: jalur yang dijalankan dan dibuktikan

Dokumen ini menggantikan dua versi sebelumnya: perintah `figcraft-cli
convert <berkas.fig> <keluar.json>` yang dulu dicurigai arahnya (evaluasi
15 Nov 2026 hanya melaporkan convert ke .fig), dan jalur `node.find` lalu
`node.get` yang tanpa sintaks dan tanpa pembangkit. Keduanya diganti jalur
di bawah, dijalankan di Mac mini pada 2 Des 2026.

## Status versi dan runtime (diperiksa, bukan dikutip)

- Alat: FigCraft CLI di Mac mini.
  `cli/figcraft-cli-0.18.1-macos-universal/figcraft-cli` di folder
  `~/muse/lab/agen/design/figcraft-artcraft/`.
- `figcraft-cli --version` pada 2 Des 2026: `figcraft-cli 0.18.1`.
- Di VM tempat repo ini pernah disunting, `figcraft-cli` tidak ada di PATH;
  di mini ia ada. Bagian di bawah dijalankan di mini.

## Perintah yang dijalankan (SnugCall.fig, 2 Des 2026)

Berkas: salinan `/Users/danyarkham/utopy/figmas/SnugCall.fig`, sha256
`1f9332c2c696c51a88e6f098e45355b653d308b207e8bd6a74b9ad6394daf305`
(216.039 byte). Berkas aslinya tidak disentuh (sha salinan sama dengan asli).

```bash
CLI=~/muse/lab/agen/design/figcraft-artcraft/cli/figcraft-cli-0.18.1-macos-universal/figcraft-cli
$CLI info kerja.fig
# kerja.fig - SnugCall (2577 nodes, 45 styles, 15 variables, 2 images)
# page 2 "01_Flows": 1536 nodes, 8 top-level
# page 1539 "02_Components & Foundations": 204 nodes, 13 top-level
# page 1744 "03_Archive": 834 nodes, 5 top-level
$CLI convert kerja.fig kerja.json          # keluar 0, 3.234.476 byte, 0,15 detik
python3 tools/dump_dari_convert.py kerja.json --halaman 01_Flows --keluar dump.json \
  --sumber "figcraft-cli 0.18.1 convert kerja.fig, sha256 1f9332c2..."
# {"hasil": "OK", "node_dump": 57, "layar": 48, "alur": {...}, "observasi": 257, ...}
$CLI run get.jsonl --in kerja.fig          # node.get per node, dipakai verifikasi silang
python3 tools/verifikasi_dump_cli.py --cli $CLI --fig kerja.fig --dump dump.json
# {"hasil": "COCOK", "diperiksa": 55, "selisih": []}
```

Catatan angka: berkas SnugCall.fig hari ini berisi 2.577 node (evaluasi dan
laporan 16 Nov 2026 mencatat 2.369) dan 48 layar di empat section alur.
Itu berkas yang berbeda versi (sudah diedit sejak itu); angka lama tetap
laporan praktik di arsip/README.md, angka hari ini adalah hasil jalan.

## Bentuk JSON hasil convert (diamati)

Objek `format: "figcraft"` dengan `pages` (daftar id), `nodes` (peta id ke
node), `styles`, `variables`, `imageIndex`. Tiap node: `id`, `type`
(huruf kecil: page, section, frame, group, text, rectangle, instance,
component, ...), `name`, `parent`, `children`, `width`, `height`, dan
`transform` [a, b, c, d, tx, ty] RELATIF terhadap induk (tidak ada pada
node di titik asal). `layout` (mode, gap, padding [t, r, b, l]) ada pada
frame auto-layout. Instance membawa `component` (id main). Tidak ada konsep
role, cakupan, atau koordinat halaman: itu yang diturunkan pembangkit.

## Kenapa pembangkit, bukan alat yang membaca JSON convert langsung

Semua alat (census, cta_check, token_audit, mover, gate) memutuskan atas
satu skema datar berkoordinat absolut. Memasang aturan penurunan di satu
berkas (tools/dump_dari_convert.py) membuatnya bisa diuji sendiri (kasus
komposisi transform, rotasi, instance Button, layout di tests/run_tests.py)
dan menjaga alat ukur tidak ikut berubah bila bentuk internal FigCraft
berubah antar versi. Aturan penurunan lengkap ada di docstring pembangkit;
ringkasnya: x dan y absolut dari komposisi transform sepanjang rantai induk;
role dari tipe dan nama (SECTION, COVER, FLOW MAP, GARIS, pola layar);
`anak` ringkasan anak langsung layar; `cta` dari instance Button; observasi
spacing dari gap auto-layout; `expected` dari berkas kunci atau turunan.

## Skema dump: figcraft-node-dump/1

```json
{
  "format": "figcraft-node-dump/1",
  "page": {"id": "2", "name": "01_Flows"},
  "expected": {"screens": 48, "flows": {"Alur 1 - Onboarding": 12}},
  "observasi_spacing": [
    {"path": "S01 / Awal > kartu", "konteks": "grup",
     "properti": "gap", "nilai": 12, "unit": "px"}
  ],
  "nodes": [
    {"id": "52", "name": "S01 / Welcome (Dark)", "type": "FRAME",
     "role": "screen", "parent": "46",
     "x": 600, "y": 1778, "width": 360, "height": 800,
     "children_count": 4, "visible": true,
     "anak": [{"nama": "Rect / surface", "tipe": "rectangle",
               "x": 0, "y": 0, "w": 360, "h": 260}],
     "cta": {"kind": "Primary", "w": 312, "h": 56}}
  ],
  "meta": {"pembangkit": "tools/dump_dari_convert.py", "sha256_masukan": "..."}
}
```

Aturan skema:

- `x` dan `y` adalah koordinat absolut halaman. Pembangkit menghitungnya dan
  `tools/verifikasi_dump_cli.py` membuktikannya terhadap `absoluteBounds`
  bawaan FigCraft (55 dari 55 cocok pada SnugCall.fig 2 Des 2026).
- `role` menetapkan cakupan secara eksplisit: cover, flowmap, legend,
  section, screen, overlay, connector-group, connector. FRAME tanpa role
  diperlakukan sebagai layar hanya bila namanya cocok pola layar; selain
  itu dilaporkan "frame-tanpa-peran".
- `expected` WAJIB. Census gagal dengan kode 2 bila hilang, bila jumlah
  layar tidak cocok, atau bila layar nol.
- `overlay_exceptions` di dalam dump TIDAK berlaku (diabaikan dan
  dilaporkan). Pengecualian datang dari berkas terpisah.
- Perlakuan gagal: JSON kosong atau skema asing = kode 2; node layar
  tanpa geometri terbaca = kode 2; cakupan tidak cocok = kode 2. Tidak ada
  jalur diam.

## Kejujuran cakupan

- `fixtures/nyata/dump-snugcall-01_Flows.json` adalah dump NYATA: keluaran
  pembangkit atas convert berkas SnugCall.fig, 48 layar, 257 observasi.
  Tidak dipangkas. Nama layar tidak memuat em dash, jadi tidak ada yang
  diganti (`meta.emdash_diganti` tidak ada). Isi teks antarmuka tidak
  disalin: teks hanya diwakili panjang dan sha256 8 karakter.
- Kunci ekspektasi dump itu "turunan" (dari berkas itu sendiri), jadi
  cocoknya `expected` pada dump itu tautologis. Ekspektasi independen
  (angka yang dipegang manusia) belum ada untuk SnugCall.
- Batas pembangkit: konektor tidak dibawa (uji rute konektor tidak berlaku
  pada dump nyata), CTA CUSTOM tidak diturunkan, observasi hanya gap
  auto-layout (padding dan konteks kartu tidak diturunkan karena pemetaan
  token produk belum ada).
- `fixtures/nyata/convert-mini.json` adalah convert SINTETIS buatan tangan
  buat menguji pembangkit; bukan tangkapan berkas produk.
- Hasil gate atas dump nyata ada di hasil-audit/LAPORAN-PERBAIKAN-2.md.
