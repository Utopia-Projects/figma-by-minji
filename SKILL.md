# Skill Figma Craft Utopia

Cara bekerja di berkas .fig lokal lewat FigCraft CLI supaya hasilnya rapi secara geometri, bukan cuma rapi secara nama. Skill ini mengikat setiap lane atau sesi yang menyentuh berkas desain armada Utopia. Ditulis dari pelajaran kerja Minji di FigCraft (evaluasi 15 Nov 2026, rework Utopy OS 1 Des 2026, rapi SnugCall 2 Des 2026).

## 1. Hukum geometri kanvas

- Frame tidak boleh saling tumpang tindih. Ini dibuktikan dengan sensus kotak batas (bounding box), bukan dengan mata.
- Jarak antar frame di dalam satu section: minimal 80 px mendatar dan 120 px menurun. Jarak antar section: minimal 240 px.
- Frame di dalam section tersusun sebagai kisi baris dan kolom yang bisa dibaca urutannya dari kiri atas. State dari layar yang sama satu baris atau satu kolom, tidak tercerai.
- Halaman Flows tingkat atas hanya berisi cover, section alur, peta alur, dan grup konektor. Tidak ada frame layar melayang di luar section.

## 2. Sensus kotak batas (wajib, sebelum dan sesudah kerja)

1. Konversi berkas ke JSON: figcraft-cli convert <berkas.fig> <keluar.json>.
2. Ekstrak kotak batas semua frame dan section per halaman dengan skrip (Python atau Node), lalu hitung irisan berpasangan di dalam section yang sama.
3. Hasil sensus ditulis ke berkas bukti: jumlah frame, jumlah pasangan beririsan, daftar pasangannya. Syarat lolos: nol irisan di luar yang memang bertumpuk secara desain (mis. overlay di atas layar induk, dan itu pun dicatat sebagai pengecualian bernama).
4. Sensus yang sama dijalankan ulang sesudah perbaikan; kedua hasil dilampirkan.

## 3. Audit padding, margin, dan jarak terhadap token

- Sumber nilai satu-satunya: berkas token produk (tokens.json, tokens.css, atau setara di source). Nilai di luar token disebut nilai ajaib dan tidak boleh lahir baru.
- Per frame layar: baca padding auto-layout, jarak antar anak, dan jarak antar grup besar. Bandingkan ke token. Tiap deviasi dicatat dengan id node, nilai sekarang, nilai token yang benar.
- Perbaikan menggerakkan nilai ke token terdekat, bukan mengarang nilai baru. Deviasi yang sengaja dipertahankan wajib punya alasan tertulis per baris.
- Irama jarak vertikal di dalam layar mengikuti skala token yang sama di semua layar; layar yang iramanya beda sendiri adalah temuan, bukan gaya.

## 4. Konektor dan garis alur

- Garis alur hanya berjalan di celah antar frame. Garis yang memotong frame adalah cacat.
- Label garis duduk di tengah bentang yang bebas, tidak menimpa frame dan tidak menimpa garis lain.
- Bila celah terlalu rapat buat garis yang terbaca, konektor diganti penomoran urut di peta alur (FLOW MAP). Memaksakan garis di ruang sempit dilarang.
- Konektor dikumpulkan dalam satu grup per halaman, di bawah semua section dalam urutan tumpuk.

## 5. Verifikasi per frame

- Render satu halaman penuh tidak pernah cukup sebagai bukti. Frame padat (tabel, daftar, kartu keputusan, layar berisi banyak state) diekspor satu per satu dan dibaca isinya.
- Klaim selesai wajib melampirkan: hasil sensus kotak batas sebelum dan sesudah, daftar deviasi token sebelum dan sesudah, dan ekspor bacaan minimal tiga frame terpadat sesudah perbaikan.
- Perbedaan render sebelum dan sesudah di luar baris catatan perubahan adalah gagal.

## 6. Mekanika FigCraft yang sudah terbukti

- node.create tidak menerima id buatan. Polanya dua fase: buat node, baca balik id aslinya, baru buat teks dan anak di fase kedua.
- Kosakata layout adalah "column" dan "row", bukan "vertical" dan "horizontal".
- lineHeight dalam piksel. textAutoResize "height" melaporkan tinggi sebagai jumlah baris; tetapkan tinggi eksplisit = baris kali lineHeightPx tambah 2.
- Id node berubah nomor sesudah save yang memuat create atau delete. Jangan menyimpan id lintas save; baca ulang struktur sesudah tiap save besar.
- strokeSides adalah array bobot angka; array string menggagalkan seluruh skrip.
- Satu skrip transaksi besar lebih aman daripada banyak sesi kecil. Sesudah skrip gagal atau timeout, periksa keadaan berkas dulu sebelum mengulang, karena perubahan bisa saja sudah mendarat.
- Alatnya selalu FigCraft CLI lokal di mini. Kuota MCP Figma resmi tidak dipakai buat pekerjaan yang bisa diselesaikan berkas lokal.

## 7. Disiplin berkas

- Satu proyek satu berkas kanonis, di rumah kanonisnya (buat desain aplikasi: ~/utopy/figmas/ di mini). Turunan hanya lahir atas perintah eksperimen eksplisit.
- Kerja selalu di salinan di folder lane. Berkas masukan tidak berubah: sha sebelum dan sesudah kerja harus sama.
- Hasil menimpa berkas kanonis hanya sesudah gerbang bagian 5 lolos, dan sha baru dicatat di catatan putaran.

## 8. Gerbang selesai

Putaran dinyatakan selesai hanya bila semua ini benar:

1. Sensus kotak batas sesudah: nol irisan tanpa pengecualian bernama.
2. Deviasi token sesudah: nol, atau tersisa hanya yang beralasan tertulis.
3. Tiga frame terpadat diekspor dan dibaca sesudah perbaikan.
4. Catatan perubahan menyebut per jenis perubahan dan per node yang dibuang atau digerakkan, dengan alasan.
5. Em dash nol di semua tulisan, dihitung Python.

## 9. Peta repo ini

SKILL.md adalah lapis operasi: aturan yang mengikat saat bekerja. Pengetahuan penuhnya hidup di folder knowledge dan snippets, dan keduanya bertumbuh bersama SKILL.md:

- knowledge/inventaris-kapasitas-figma.md: inventaris kapasitas FigCraft dan Figma API hasil studi REL A, entri per entri dengan status terbukti atau terdokumentasi.
- knowledge/playbook-best-practice-ux.md: playbook best practice UX (termasuk sapuan Nielsen permanen) yang menjadi dasar audit.
- knowledge/playbook-teori-desain.md: playbook teori desain DKV hasil studi REL D.
- knowledge/kurikulum-studi-dkv.md: kurikulum studi harian Minji dan catatan progres relnya.
- knowledge/playbook-kuota-dan-perkakas-figma.md: hukum kuota MCP Figma resmi dan pelajaran sapuan keluarga perkakas.
- knowledge/evaluasi-figcraft-2026-11-15.md: evaluasi FigCraft yang menjadi dasar aturan FigCraft-first.
- knowledge/templat-design-md.md: templat standar dokumen DESIGN.md.
- snippets/: pola kode FigCraft yang sudah terbukti di kerja nyata, satu berkas per pola.

Aturan tumbuhnya: tiap pelajaran baru masuk ke berkas yang tepat di repo ini pada commit berikutnya, dan bila pelajaran itu mengubah cara kerja, SKILL.md ikut diperbarui di commit yang sama.
