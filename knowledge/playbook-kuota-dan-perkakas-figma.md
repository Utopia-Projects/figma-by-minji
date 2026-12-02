# Figma MCP resmi: kuota & aturan pakai hemat (cek Minji 2 Nov 2026)

Sumber: dokumentasi resmi Figma (developers.figma.com/docs/figma-mcp-server/rate-limits-access/, dibaca 2 Nov 2026) + whoami akun Dany (bebas kuota).

## Tabel pemilihan runtime (kanonis, putaran perbaikan roast Desember 2026)

Berkas ini dulu memuat dua jalur default yang bertabrakan (Desktop
Bridge di aturan hemat butir 1, lalu FigCraft CLI di aturan berdiri
1 Des 2026). Yang berlaku kini satu tabel ini, sama dengan SKILL.md
bagian 0:

| Kebutuhan | Runtime | Catatan |
|---|---|---|
| Baca, tulis, render berkas .fig lokal | FigCraft CLI di mini | default semua kerja berkas lokal; nol kuota |
| Berkas cloud baru, kolaborasi cloud | MCP Figma resmi | kuota 20/bulan Starter; tiap pemakaian disebut alasannya |
| Manipulasi file yang sedang terbuka di Desktop | Plugin API di Figma Desktop | mode gagalnya sendiri; bukan jalur verifikasi berkas lokal |

Jaminan transaksi juga dipisah per runtime dan tidak ada yang "aman
mutlak": CLI bekerja per sesi atas salinan dengan baca balik; MCP
resmi terikat kuota dan sesi server; Desktop dan plugin bisa gagal di
validator atau terputus di tengah. Aturan hemat butir 1 di bawah
dibaca tunduk pada tabel ini.

## Angka
- Semua team Dany = tier Starter (whoami: "Dany Arkham's Team" seat Full tapi tier starter; team pemilik file SnugCall = team::938007864604899508).
- Starter = maksimal 20 panggilan tool per BULAN (dok resmi: View/Collab "Up to 20 per month" di semua plan; bagian remediasi: "Starter plan (20 per month)"). Kuota mengikuti plan pemilik file, bukan seat tertinggi akun.
- Professional Full/Dev = 200/hari (10/mnt); Organization = 200/hari (15/mnt); Enterprise = 600/hari (20/mnt).
- Limit berlaku untuk tool yang MEMBACA data Figma. Yang DIKECUALIKAN (dok resmi): whoami, create_new_file, generate_figma_design, add_code_connect_map. Tool AI-credit (generate_image, send_prompt) tidak memakan kuota MCP.
- Bukti lapangan 2 Nov: status/list-tools/get_figma_skill/whoami tetap lolos saat kuota habis; use_figma ditolak dengan pesan limit Starter. Perlakukan SEMUA call-tool non-exempt sebagai memakan jatah.
- Figma bisa mengubah limit kapan saja.

## Kenapa November sudah habis per 2 Nov
Satu kolam bersama per plan untuk semua agent yang memakai akun Dany: build 3 frame Athena (1 Nov) + screenshot + get_design_context per frame + tes skrip Rei + get_metadata berulang + kritik Minji. 20 panggilan itu kecil; workflow per-frame per-tool menghabiskannya dalam ±2 hari.

## Aturan hemat (wajib untuk semua agent)
1. Jalur default kerja Figma = tabel pemilihan runtime di kepala berkas ini (FigCraft CLI untuk berkas lokal). Driver lokal Athena (Desktop Bridge / Figma Console MCP) hanya untuk manipulasi berkas yang sedang terbuka di Desktop, di luar kuota resmi. MCP resmi hanya bila jalur lokal tidak bisa.
2. Batch: SATU skrip use_figma untuk banyak operasi sekaligus, return ID terstruktur sekali. Dilarang loop panggilan kecil.
3. Dilarang get_design_context per frame berulang; satu get_metadata per halaman, hasilnya cache ke file lokal dan dipakai ulang.
4. Screenshot: maksimal 1 per frame, hanya setelah build selesai, maxDimension kecil untuk cek.
5. Kena pesan limit = STOP total bulan itu untuk jalur resmi. Jangan retry (retry juga berisiko memakan jatah dan tidak mengubah hasil).
6. Sisakan cadangan darurat ±5 panggilan; catat tiap pemakaian MCP resmi di log ini.
7. Diagnosis gratis dulu: whoami + status sebelum menebak-nebak.

## Log pemakaian (jalur resmi)
- 1–2 Nov: ±20 (habis): build/kritik/tes Athena+Rei+Minji.
- 2 Nov 14:11: whoami oleh Minji (exempt, lolos) + riset dok resmi (web, bukan MCP).
- 1 Des 2026 (Minji, redesign Utopy OS): whoami + create_new_file exempt; get_figma_skill x3 lolos; use_figma 2 panggilan batch (halaman Direction/Audit/Redesign; variabel token dua koleksi). Temuan: Starter membatasi koleksi variabel ke 1 mode, jadi light/dark = dua koleksi terpisah.
- 1 Des 2026 (Minji): use_figma +1 panggilan baca-balik verifikasi file redesign Utopy OS. Total jalur resmi 1 Des: use_figma 3.
- 1 Des 2026 (Minji): use_figma +1 panggilan bersih-bersih (hapus koleksi kosong tokens-asli-provisional). Total jalur resmi 1 Des: use_figma 4.
- 1 Des 2026 (Minji): use_figma +5 panggilan (batch dummy Inbox/Commercial, batch gagal counterAxisAlignItems START, baca-balik, probe sizing, unstick gagal). Total jalur resmi 1 Des: use_figma 9. PELAJARAN SIZING (keras): frame auto-layout yang dibuat dengan resize tinggi 1 tidak pernah tumbuh di lingkungan MCP ini dan tidak bisa diperbaiki di tempat; resep terbukti = tinggi awal 100 (probe A 112 benar, probe B 40 macet). Lemparan tak tertangkap menggulung balik seluruh skrip. Ukur tinggi frame sesudah setiap batch.
- 1 Des 2026 (Minji): POOL DESEMBER HABIS di hari yang sama ia segar. get_metadata kena pesan limit Starter. Total hari ini dari Minji: use_figma 17 panggilan (termasuk 3 gagal sintaks/gagal tengah yang tetap dihitung), get_metadata 1 (yang kena limit). Sesuai aturan: STOP total, tidak ada percobaan ulang. Dampak: verifikasi screenshot frame Redesign Inbox tertunda ke pool Januari atau mata Dany langsung di Figma; semua frame terverifikasi struktural (tinggi terukur + nol error di batch final).

## ATURAN BERDIRI: FIGCRAFT DULU (perintah Dany lewat Athena, 1 Des 2026 17:17)

Jalur default semua kerja Figma Minji = FigCraft CLI di mini (baca/render/tulis .fig headless, nol kuota). MCP resmi Figma HANYA untuk hal yang memang tidak bisa dilakukan jalur .fig (mis. membuat berkas cloud baru, kolaborasi cloud), dan setiap pemakaiannya wajib disebut alasannya di laporan. Pool resmi 20 panggilan/bulan BUKAN jalur utama; membakarnya untuk verifikasi yang bisa lewat render .fig adalah pelanggaran aturan ini. Folder kerja sudah pindah: ~/muse/lab/agen/design/figcraft-artcraft/ (bukan lagi ~/muse/design/). Binary: cli/figcraft-cli-0.18.1-macos-universal/figcraft-cli.

Pelajaran operasi FigCraft (terbukti 1 Des 2026, sesi pixel-check Utopy OS):
- Ambil .fig berkas cloud: Figma desktop di mini (berkas kebetulan sudah terbuka) -> Main menu -> File -> Save local copy; panel simpan native muncul lewat klik menu di dalam aplikasi, BUKAN lewat menu bar macOS (perintah menu bar terkirim tapi sheet tidak terbuka dalam kendali latar).
- Render setia butuh font asli terpasang di mini: Geist + Geist Mono TTF (Regular/Medium/SemiBold) sudah terpasang di ~/Library/Fonts dari repo vercel/geist-font. Tanpa font asli, render memakai font pengganti yang lebih lebar dan teks bisa tampak terpotong padahal berkasnya benar (kasus header Case detail "Kopi Senja Tuban": terpotong di render fallback, utuh sesudah Geist terpasang; kotak teksnya hug/widthAndHeight).
- ID node TIDAK stabil antar-simpan FigCraft: sesudah edit.delete, id node sesudahnya bergeser (kasus: panel error Login 1454 -> 1452). Wajib baca ulang id (info/node.get) sesudah skrip yang menghapus/membuat node, sebelum skrip set berikutnya. Satu set yang salah alamat sudah terjadi dan diperbaiki (panel error sempat menyusut ke 344, dipulihkan ke 400).
- node.set strokeSides formatnya bobot per sisi [t,r,b,l] sebagai angka, mis. [1,0,0,0] = hairline atas saja; array string ["t"] atau ["top"] DITOLAK validator dan seluruh skrip ke-rollback (run bersifat all-or-nothing per skrip; kegagalan tidak merusak berkas).
- run --in berkas.fig --out berkas.fig (in-place): per skrip all-or-nothing (langkah gagal membatalkan skrip, diuji 2 Des 2026), tetapi bukan jaminan mutlak: kerja di salinan dan bandingkan sha sebelum menimpa kanonis (SKILL.md bagian 7). Sesudah perbaikan, info wajib cocok hitungannya: redesign Utopy OS final 1.497 node, 8 style, 108 variabel (asal 1.499 node; selisih persis 2 frame liar yang dihapus).
- 1 Des 2026 malam (Minji): redesign Utopy OS final pasca-perbaikan 1.530 node (bertambah dari 1.497 karena 11 strip anotasi + 8 frame dokumen alasan audit + teksnya). Angka node dari info FigCraft adalah bukti hitungan yang dipakai di laporan.

Pelajaran operasi FigCraft putaran perbaikan audit (terbukti 1 Des 2026 malam):
- node.create TIDAK menerima $id dan tidak ada referensi lintas langkah di v0.18.1. Pola yang jalan: dua fase (buat frame dulu, baca balik id aslinya, baru buat teks anaknya). Parameter create yang diterima: type, x, y, width, height, parent, index, name, text, characters, path, points, closed, props, select. x/y jalan sebagai parameter tingkat atas.
- Kosakata layout (DIKOREKSI 2 Des 2026 sesudah uji di figcraft-cli 0.18.1): "vertical", "horizontal", "grid", "none" diterima; "column" dan "row" juga diterima dan dipetakan ke vertical dan horizontal; nilai tak dikenal ditolak dengan galat dan rollback. Catatan lama (kata ala MCP diabaikan diam-diam, layout jadi none) dibantah uji itu; mungkin berlaku di konteks lain (mis. MCP), tidak diuji. Lihat tabel di knowledge/evaluasi-figcraft-2026-11-15.md.
- Node teks dengan textAutoResize "height" melaporkan tingginya di absoluteBounds sebagai JUMLAH BARIS (1, 2, 6, 7, 8), dan auto-layout menumpuk berdasarkan angka itu sehingga teks bertumpuk rapat. Obatnya: tinggi eksplisit per teks = jumlah baris x lineHeightPx + 2.
- Prop lineHeight satuannya PIKSEL, bukan pengali: 19px untuk teks 13px, 21px untuk 14px, 25px untuk 17px (nilai 1.45 merapatkan baris ke rasio sekitar 0.65).
- ID node berubah nomor sesudah SETIAP simpan yang memuat create/delete (pemadatan urutan pohon). Selalu baca ulang id sesudah simpan sebelum set berikutnya. Nomor id bisa bertabrakan antar halaman namun operasi tetap terurai benar per halaman dalam praktiknya.
- Proses python yatim dari exec yang ter-background bisa terus menyalin berkas skrip remote yang sama dan merusak run berikutnya (tiga proses yatim + scp menggantung, 1 Des sekitar 17:45-17:55). Cek ps dan bunuh per PID; pkill -f bisa mengenai baris perintah shell sendiri. Pengeboran id yang andal: putaran node.get manual bertahap lewat ssh-mini (sekitar 9 detik per putaran), nama berkas remote unik per skrip.
- node.find dengan {"text": ...} mengembalikan 0 hasil; jangan diandalkan.

Pelajaran dialog impor Figma desktop (terbukti 1 Des 2026 malam, impor balik redesign Utopy OS):
- Membuka .fig lewat open -a Figma memunculkan dialog "Select location". Baris proyek di tab Suggested BISA dicentang (checkbox tercentang, baris tersorot) namun tombol "Select" TETAP DISABLED; terdeteksi pasti lewat computer.control click_element label "Select" yang menjawab "control is disabled". Klik koordinat, klik elemen, double-click, dan keyboard (Tab sampai fokus ke Select lalu Space/Return/Enter) tidak satu pun mengaktifkan impor.
- Chevron "Open Team project" dan tombol tim di tab All BUKAN konfirmasi: keduanya menutup dialog, menavigasi jendela utama ke proyek itu, dan permintaan impor gugur.
- Peta Tab dialog: checkbox proyek -> Open Team project -> Cancel -> Select.
- Sesi computer-use di mini gugur di antara giliran percakapan; rantai dialog wajib dijalankan dalam satu giliran (session start -> activate -> aksi berurutan), dan observation_id basi ditolak.
- Vonis jalur: impor balik .fig ke cloud dari kendali latar TIDAK tuntas; langkah terakhir ini jatah tangan manusia di dialog (preseden sama: impor SnugCall 15 Nov, klik pemilih tim terakhir ditinggalkan ke Dany). Paket .fig + render + dokumen audit tetap lengkap dan bisa diverifikasi Natty tanpa tautan cloud.

## Pelajaran 1 Des 2026 malam: FigCraft.app dan sapuan keluarga alat

Dari teguran Dany sesudah eksplorasi Terra/Sonnet. FigCraft.app TERPASANG di mini (/Applications/FigCraft.app). Membuka .fig buat vonis mata TIDAK butuh impor ke Figma cloud: cukup open -a FigCraft <berkas.fig> di mini. Menyatakan hasil tidak bisa dilihat gara-gara impor cloud gagal adalah klaim yang tidak menyapu keluarga alat yang sama (CLI, GUI app, MCP headless). Aturan: sebelum menyatakan permukaan desain tidak bisa dibuka atau dilihat, sapu ketiganya dulu.

Pasangan pelajarannya: verifikasi hasil lane wajib mengekspor frame satu per satu buat frame padat (tabel, daftar, kartu keputusan), bukan cuma render halaman penuh plus satu crop. Tabel Commercial Terra yang nilai kolomnya tidak segaris lolos dari verifikasi Minji 1 Des 2026 karena frame itu tidak pernah diekspor sendiri; cacatnya ditemukan mata Dany, lalu dikonfirmasi Minji dari ekspor frame (nilai SOURCE dan OWNER bergeser posisi per baris, tanpa garis baris, tombol Apply menyusut jadi tautan teks).
