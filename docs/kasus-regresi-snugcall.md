# Kasus regresi SnugCall: nama lulus, geometri gagal

Dokumen ini mengunci insiden yang disebut roast temuan 3 sebagai kasus
regresi permanen repo. Sebelumnya insiden itu cuma tampak sebagai satu
baris atribusi di SKILL.md, tanpa data.

## Apa yang terjadi

Cuplikan audit CTA yang terbit di repo (snippets/audit-all-flows-cta.md,
versi sebelum putaran perbaikan ini) memakai regex layar lama
`/^[SM]\d{2}(\s|\/|$)/`, sementara skrip live yang benar-benar jalan di
sesi 7 Nov 2026 (`cta-audit-all.js` di workspace Minji) sudah memakai
`/^([SM]\d{2}[A-Z]?|Splash)\b/`. Header cuplikan mengklaim Splash sudah
ditambahkan; kodenya belum.

Roast menjalankan blok CTA terbit itu di Node dengan objek tiruan:

- Putaran 1: 56 nama berawalan S plus satu `Splash / Brand moment (Dark)`.
  Log menulis FRAME-COUNT-MISMATCH, lalu toast tetap berbunyi
  `AUDIT OK: 56 frame`.
- Putaran 2: frame ke-57 diberi nama yang cocok regex dan kotak yang
  PERSIS menimpa frame pertama. Log mencapai 57 tanpa mismatch, toast
  kembali OK.

Dua-duanya mereproduksi cacat yang sama: pesan sukses audit nama tidak
terikat pada cakupan yang benar dan tidak membaca geometri sama sekali.
Skrip live pun, walau regexnya benar, menulis toast "AUDIT OK" tanpa
syarat: baris mismatch hanya masuk log, dan jumlah deviasi tidak
mengubah bunyi toast. Itu sebabnya perbaikan di repo ini bukan cuma
memperbarui regex.

## Bukti sebelum dan sesudah yang bisa dibagikan

Dari kerja nyata (workspace Minji, folder figcraft-artcraft):

- Laporan audit dan perbaikan 16 Nov 2026 mencatat 5 cacat geometri dan
  komposisi yang lolos dari pemeriksaan nama, termasuk ReadinessCard dan
  Notice yang tumpang tindih 10 px di S06 dan lingkaran dekorasi yang
  menelan header di keluarga S04. Render sesudah per frame tersimpan
  (antara lain s03b-SESUDAH.png, s04b-FINAL2.png,
  s06-launch-failed-SESUDAH.png).
- Verifikasi berkas hasil: margin negatif nol di 57 layar, info berkas
  identik, ekspor S00 MD5 identik dengan berkas asli.

Dari repo ini (dihasilkan putaran perbaikan roast, bisa diulang):

- fixtures/halaman-sebelum.json: pasangan sebelum dengan irisan,
  jarak 40 px, konektor memotong layar, dan dua deviasi token.
- fixtures/halaman-sesudah.json: keadaan sesudahnya, dengan id node
  yang sengaja beda total buat meniru penomoran ulang id ekspor.
- bukti/paket-rilis-contoh/: paket gerbang atas pasangan itu (dua
  sensus, dua audit token, diff per node, render sebelum dan sesudah
  tiga frame terpadat, putusan LOLOS).

## Kunci regresi di repo

fixtures/halaman-rusak.json adalah tiruan demonstrasi roast: 57 frame
layar bernama sah (termasuk Splash dan sufiks), semua CTA patuh aturan
D1 sampai D5, tetapi satu frame menimpa frame lain persis, satu celah
cuma 40 px, dan satu frame di luar section.

tests/run_tests.py memeriksa rantai ini setiap kali dijalankan:

1. tools/cta_check.py pada halaman rusak: LOLOS. Nama memang hijau.
2. tools/census.py pada halaman yang sama: GAGAL, kode 1.
3. tools/gate.py dengan halaman rusak sebagai sesudah: menolak, kode 1.

Aturan permanen yang lahir dari kasus ini:

- Pesan sukses cek nama atau CTA tidak pernah menjadi putusan kelayakan
  desain. Putusan hanya keluar dari tools/gate.py.
- Regex layar kanonis adalah versi live
  `/^([SM]\d{2}[A-Z]?|Splash)\b/`, dipakai bersama oleh cuplikan,
  tools/cta_check.py, dan kerangka verify-all.
- Baseline disebut dengan versinya: Alur 1 SnugCall = 13 frame sebelum
  Splash Dark masuk (baseline v9.7), 14 sesudahnya; total file 57.
  Angka 13 dan 14 bukan konflik; keduanya benar pada build yang
  berbeda, dan mencampurnya tanpa versi adalah cacat dokumentasi
  (temuan roast 11).

## Suite serangan permanen (putaran perbaikan audit Sonnet)

Audit independen Sonnet menemukan jalan pintas yang kasus di atas belum
menutup. Semuanya kini menjadi fixture di fixtures/serangan/ dengan
spesifikasi di fixtures/serangan/spesifikasi.json, dijalankan tests/run_tests.py:
setiap kasus negatif WAJIB ditolak gate dengan alasan yang benar, setiap
kontrol positif WAJIB lolos. Kasus: pengecualian ditulis di dalam dump (S2)
dan pengecualian eksternal untuk layar biasa (S2b); celah 10 px pada susunan
bertangga (E1), sudut bersentuhan (E1c), layar beda parent (E7); nol layar
tanpa expected (E2); layar liar berperan overlay (E3); layar tersembunyi yang
menimpa (E4); observasi token kosong atau tidak ada (E5, E5b); section
menimpa section (E6); pengecualian token tanpa alasan dan cakupan (E8); layar
tanpa role (E10, E10b); cakupan menyusut 57 ke 4 dan 4 ke 3; catatan basi;
interior layar berubah. E9 (token berunit rem) adalah kontrol positif.
Fixture ini spesifikasi perilaku: jangan dilemahkan; ubah alatnya.
