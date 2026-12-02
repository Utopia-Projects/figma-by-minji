# Arsip: baseline berversi, resep kedaluwarsa, rujukan luar

Folder ini adalah rumah catatan yang tidak lagi aktif tetapi tidak boleh
hilang, supaya berkas aktif berhenti memuat dua versi kebenaran sekaligus
(temuan roast 16 dan 17). Isinya indeks: berkas aslinya tetap di tempatnya
dengan catatan status, karena memindahkan berkas besar memutus rujukan
yang baru saja diperbaiki.

## Baseline berversi (angka benar pada build-nya masing-masing)

| Baseline | Nilai | Build dan tanggal | Digantikan oleh |
|---|---|---|---|
| CTA Alur 1 SnugCall | 13 frame / 15 CTA / 0 deviasi | builder v9.7, 5 sampai 7 Nov 2026 | baris di bawah |
| CTA Alur 1 SnugCall | 14 frame / 15 CTA / 0 deviasi | sesudah Splash Dark masuk, 7 Nov 2026 | masih aktif sebagai rujukan Alur 1 |
| CTA seluruh file SnugCall | 57 frame / 150 CTA / 0 deviasi / 221 instance | audit 7 Nov 2026 | masih aktif; cakupan dikunci tools/cta_check.py lewat field expected |
| Styles SnugCall | 44 style / 1005 teks / 1003 nempel | audit v9.6 sampai v9.8 | masih aktif sebagai laporan praktik |
| Sensus halaman SnugCall | 1.499 lalu 1.530 node pada dua putaran berbeda | Nov 2026 | dua putaran, bukan angka yang dirata-ratakan; tercatat di playbook kuota |
| Info berkas SnugCall hasil FigCraft | 2.369 node / 45 styles / 15 variables / 2 images | 16 Nov 2026 | masih aktif sebagai laporan praktik (docs/konversi-fig-ke-json.md) |
| Info berkas SnugCall.fig hari ini | 2.577 node / 45 styles / 15 variables / 2 images; 01_Flows 1.536 node, 48 layar, 139 CTA tercatat pada dump | `figcraft-cli info` dan pembangkit, 2 Des 2026 (sha256 berkas 1f9332c2...) | angka hasil jalan; berkas sudah berbeda dari yang diaudit 16 Nov |

Aturan: angka baseline selalu disebut dengan build atau tanggalnya.
Mengutip angka tanpa versi dianggap cacat dokumentasi.

## Resep dan aturan yang kedaluwarsa

- Regex layar lama `/^[SM]\d{2}(\s|\/|$)/` pada cuplikan audit CTA:
  kedaluwarsa sejak sesi live 7 Nov 2026; kanonis kini
  `/^([SM]\d{2}[A-Z]?|Splash)\b/`. Lihat docs/kasus-regresi-snugcall.md.
- Toast "AUDIT OK" sebagai tanda lulus: kedaluwarsa. Pesan cek bukan
  putusan; putusan hanya dari tools/gate.py.
- Urutan img() yang membuat rect sebelum hash gambar diselesaikan:
  kedaluwarsa, digantikan urutan hash dulu (snippets/cache-image-bytes.md,
  dibuktikan tests/cache-image-mock.test.js).
- Jalur default perkakas versi lama di playbook kuota (Desktop Bridge
  sebagai default, lalu diganti CLI): yang aktif adalah tabel pemilihan
  runtime di kepala playbook kuota dan di SKILL.md bagian 0.
- Kewajiban WIRE-LOG dan penghapusan node log dari berkas desain:
  bertabrakan antar entri lama (#14, #15, #17 inventaris). Aturan aktif:
  keluaran audit ditulis ke berkas JSON di luar berkas desain
  (tools/gate.py), dan tidak ada alat di repo ini yang menghapus node
  log dari berkas desain.
- Kronologi devStatus #21 yang panjang di dua bagian aktif inventaris:
  riwayat, bukan aturan. Aturan aktifnya di snippets/dev-status dan
  SKILL.md.

## Rujukan luar yang dikenal (tidak disalin ke repo)

Dicatat juga di tools/check_links.py (RUJUKAN_LUAR) supaya pemeriksa
link tidak menghitungnya putus:

| Rujukan | Alasan di luar repo |
|---|---|
| roadmap-study-2026-11-02.md | dokumen studi di workspace Minji |
| figma-execution-2026-11-02.md | log eksekusi sesi di workspace Minji |
| gate-senada-desktop/kritik-ui-senada-desktop-2026-11-18.md | dokumen proyek Senada di folder proyeknya |
| cta-audit-all.js dan skrip plugin lain | implementasi live di workspace Minji (~/workspace/minji dan ~/workspace/snugcall-figma/plugin) |
| audit-perbaikan-snugcall-2026-11-16.md dan render SnugCall | bukti kerja nyata di folder figcraft-artcraft workspace Minji |
| tokens.json produk dan catalog.json produk | berkas sumber produk di repo produknya masing-masing; repo ini membawa fixture token sendiri (fixtures/tokens.json) |
