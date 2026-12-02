# Skill Figma Craft Utopia

Cara bekerja di berkas .fig lokal lewat FigCraft CLI supaya hasilnya
rapi secara geometri, bukan cuma rapi secara nama. Skill ini mengikat
setiap lane atau sesi yang menyentuh berkas desain armada Utopia.
Ditulis dari pelajaran kerja Minji di FigCraft (evaluasi 15 Nov 2026,
rework Utopy OS 1 Des 2026, rapi SnugCall 2 Des 2026), dan diperbarui
pada putaran perbaikan roast Desember 2026: aturan yang dulu cuma
tertulis kini punya alat yang bisa dijalankan di folder tools/, dengan
fixture dan uji di folder fixtures/ dan tests/. Status jujur tiap
berkas ada di STATUS.md; cap "terbukti" massal sudah dicabut.

## 0. Pra-uji (wajib sebelum langkah apa pun)

1. Runtime: FigCraft CLI berjalan di Mac mini, bukan di sembarang
   mesin. Cara menemukan binary: `which figcraft-cli` di mini. Versi
   yang tercatat pada evaluasi 15 Nov 2026 adalah 0.18.1; angka itu
   laporan evaluasi, bukan jaminan versi yang terpasang hari ini.
   Catat versi yang benar-benar ketemu di catatan putaran.
2. Konversi .fig ke JSON mengikuti jalur yang terverifikasi di
   docs/konversi-fig-ke-json.md: `node.find` lalu `node.get` per node,
   menghasilkan dump skema figcraft-node-dump/1 dengan koordinat
   absolut halaman. Perintah `convert` satu langkah tidak pernah
   terverifikasi arahnya dan tidak dipakai.
3. Skema dump, perlakuan JSON kosong, node tak terbaca, dan halaman
   yang tidak ikut diekspor semuanya berujung kode keluar 2 di alat
   sensus. Sensus dengan cakupan nol atau menyusut tidak pernah sah:
   field `expected` pada dump mengunci jumlah layar dan per alur.
4. Uji pra-jalan: `python3 tests/run_tests.py` dari root repo ini
   harus lulus sebelum alat dipakai ke berkas kerja.

## 1. Hukum geometri kanvas

Cakupan ditetapkan eksplisit: layar adalah node ber-role `screen`
(atau FRAME bernama pola layar bila role absen); section adalah node
SECTION; overlay adalah node ber-role `overlay`; cover dan FLOW MAP
hidup di tingkat halaman dan bukan layar.

- Frame layar tidak boleh saling tumpang tindih, di section mana pun.
  Ini dibuktikan dengan sensus kotak batas atas koordinat halaman,
  bukan dengan mata dan bukan cuma pasangan satu section.
- Jarak antar frame di dalam satu section: minimal 80 px mendatar dan
  120 px menurun. Tepi bersentuhan (jarak 0) melanggar. Jarak antar
  section: minimal 240 px.
- Frame di dalam section tersusun sebagai kisi baris dan kolom yang
  bisa dibaca urutannya dari kiri atas. State dari layar yang sama
  satu baris atau satu kolom, tidak tercerai.
- Halaman Flows tingkat atas hanya berisi cover, section alur, peta
  alur, dan grup konektor. Layar di luar section adalah pelanggaran
  bernama "di-luar-section".
- Pengecualian irisan hanya sah sebagai pasangan node bernama yang
  tertulis di `overlay_exceptions` pada dump, dengan alasan dan batas
  rasio irisan. Overlay yang menimpa layar selain pasangan namanya
  tetap pelanggaran. Layer UI di dalam layar bukan urusan geometri
  kanvas dan tidak masuk sensus ini.

## 2. Sensus kotak batas (wajib, sebelum dan sesudah kerja)

Jalankan `tools/census.py <dump.json>`. Keluaran JSON terstruktur:
cakupan, pengecualian yang terpakai, daftar pelanggaran per pasangan,
dan putusan. Kode keluar: 0 lolos, 1 ada pelanggaran, 2 skema asing
atau cakupan tidak cocok. Hasil sensus sebelum dan sesudah dilampirkan
ke paket gerbang (bagian 6), bukan ditulis ulang dengan tangan.

Kasus yang wajib selalu tertangkap, dan menjadi fixture regresi di
fixtures/halaman-rusak.json: tabrakan lintas section, frame yang
menimpa frame lain persis, celah 40 px dari minimum 80, dan frame di
luar section.

## 3. Audit padding, margin, dan jarak terhadap token

Jalankan `tools/token_audit.py <dump.json> --token <tokens.json>
--pemetaan <pemetaan.json>`. Aturan keputusannya:

- Satu-satunya sumber: berkas token yang dirujuk perintah dan berkas
  pemetaan properti ke token peran. Bila berkas token bersaing, yang
  dirujuk gerbang yang menang; pemetaan memutuskan peran, urutan
  daftar pemetaan adalah prioritasnya. Contoh terisi:
  fixtures/tokens.json dan fixtures/token-mapping.json.
- Unit disetarakan sebelum dibandingkan: rem dikali akar rem dari
  berkas token, dp 1:1 terhadap px, toleransi pecahan 0.5 px. Alias
  diselesaikan ke token tujuannya.
- Nilai yang sama dengan token lain tetapi bukan token perannya
  adalah deviasi peran-keliru. Nilai tidak pernah dipindah diam-diam
  ke token terdekat. Nilai yang tidak ada di token mana pun adalah
  deviasi nilai-ajaib dan temuan terbuka. Properti tanpa pemetaan
  juga temuan terbuka. Token peran yang belum ada dicatat sebagai
  temuan terbuka, bukan diganti token lain.
- Jarak yang dibentuk spacer `gap-N` dibaca sebagai observasi gap
  dengan konteks grup; margin absolut dibaca apa adanya; efek HUG
  atau FILL pada ukuran tidak mengubah nilai jarak yang diaudit.
- Pengecualian hanya berlaku bila tertulis di berkas pemetaan dengan
  path, properti, alasan, dan cakupan. Alasan bebas di catatan tidak
  meluluskan deviasi.
- Tiap deviasi mencatat path dan id saat inspeksi, properti, nilai
  dan satuan aktual, serta nama dan nilai token yang diwajibkan.

## 4. Konektor, garis alur, dan cek nama

- Garis alur hanya berjalan di celah antar frame. Garis yang memotong
  frame adalah cacat; tools/mover.py menguji rute konektor terhadap
  kotak layar sesudah pemindahan.
- Label garis duduk di tengah bentang yang bebas, tidak menimpa frame
  dan tidak menimpa garis lain.
- Bila celah terlalu rapat buat garis yang terbaca, konektor diganti
  penomoran urut di FLOW MAP. Nomor urut wajib cocok dengan urutan
  sambungan di daftar konektor hasil mover, bukan ditebak dari gambar.
- Konektor dikumpulkan dalam satu grup per halaman, di bawah semua
  section dalam urutan tumpuk.
- Cek nama layar dan CTA memakai `tools/cta_check.py` dengan regex
  kanonis `/^([SM]\d{2}[A-Z]?|Splash)\b/` (versi live 7 Nov 2026).
  Hasil cek ini bukan putusan kelayakan desain: kasus regresinya
  didokumentasikan di docs/kasus-regresi-snugcall.md. Baseline selalu
  disebut dengan versinya (mis. Alur 1: 13 frame pada baseline v9.7,
  14 sesudah Splash Dark masuk; total file 57).

## 5. Pindah frame (mover dua fase)

Jalankan `tools/mover.py`:

1. Fase rencana (dry run): `rencanakan <dump.json> <rencana.jsonl>`
   menghasilkan JSONL berisi posisi lama dan baru per operasi,
   diidentifikasi by nama node dan nama induk leluhurnya. Urutan
   operasi mengikuti urutan alur sumber: section dan anak di dalam
   satu baris dipindah dari kiri ke kanan, state tetap sebaris atau
   sekolom dengan layar induknya, cover dan FLOW MAP tidak dipindah,
   konektor dirutekan ulang terakhir sesudah posisi final diketahui.
2. Fase terapkan: `terapkan <dump.json> <rencana.jsonl> <keluar.json>`
   bekerja di salinan, memvalidasi semua target sebelum menulis apa
   pun (satu target hilang menggagalkan seluruhnya), lalu membaca
   ulang berkas hasil dari disk dan memverifikasi posisi by nama dan
   geometri. Id node tidak pernah dipercaya lintas simpan: ekspor
   .fig menomori ulang id, jadi baca ulang id diturunkan dari berkas
   yang sedang diedit, dan kecocokan nama kembar diselesaikan oleh
   lingkup induk di identitas operasi.
3. Interior frame dibuktikan tidak berubah: field anak pada dump
   dibandingkan sebelum dan sesudah oleh mover dan oleh diff gerbang.
4. Rollback: cadangan otomatis di `<keluar.json>.bak.json`;
   `pulihkan <keluar.json> <cadangan>` menulisnya kembali dan
   membuktikan sha256 yang sama. Retry sesudah kegagalan selalu dari
   salinan dan rencana yang terkoreksi, tidak pernah menimpa berkas
   yang gagal separuh.

Contoh utuh yang bisa dijalankan: fixtures/rencana-pindah.jsonl atas
fixtures/halaman-sebelum.json, hasilnya sama dengan
fixtures/halaman-sesudah.json (diuji di tests/run_tests.py).

## 6. Gerbang rilis tunggal

Satu gerbang memutuskan, dijalankan oleh `tools/gate.py`:

```bash
python3 tools/gate.py --sebelum dump-sebelum.json \
  --sesudah dump-sesudah.json --token tokens.json \
  --pemetaan pemetaan.json --keluar paket-bukti/
```

Putusan LOLOS hanya bila pada dump sesudah: sensus LOLOS, audit token
LOLOS, dan cek CTA LOLOS. Paket buktinya memuat sha256 masukan dan
keluaran, versi dan sha alat, dua sensus, dua audit token, diff per
node, render sebelum dan sesudah tiga frame terpadat (dipilih dari
children_count terbesar; render adalah gambar data dump pada skala
tetap 0.45 tanpa font eksternal, jadi delta render adalah delta data),
dan putusan, semuanya terikat ke satu id bangun. Contoh paket:
bukti/paket-rilis-contoh/.

Verifikasi isi frame padat (tabel, daftar, kartu keputusan) tetap
kewajiban manusia di runtime desain: gerbang memeriksa geometri,
token, nama, dan delta data; bacaan tabel atau label yang bergeser
kolomnya dinilai dari ekspor per frame di sesi desain, dan contoh
kasusnya dicatat di catatan putaran. Gerbang Nielsen dari playbook UX
berlaku sebagai pemeriksaan terpisah bila cakupannya relevan, dan
hasilnya dilampirkan ke paket yang sama; gerbang ini tidak
menggantikannya.

## 7. Disiplin berkas dan publikasi

- Satu proyek satu berkas kanonis, di rumah kanonisnya (buat desain
  aplikasi: ~/utopy/figmas/ di mini). Turunan hanya lahir atas
  perintah eksperimen eksplisit.
- Kerja selalu di salinan di folder lane. Preflight publikasi:
  hitung sha256 berkas masukan dan berkas kanonis saat ini
  (`shasum -a 256 <berkas>`), simpan salinan masukan tetap, dan
  bekerja per fase dengan keluaran baru per fase.
- Hasil menimpa berkas kanonis hanya sesudah gerbang bagian 6 lolos
  DAN sha kanonis masih sama dengan sha saat preflight. Bila hash
  berubah karena edit lain, berhenti, ukur keadaan, dan lanjut dari
  checkpoint terakhir yang terverifikasi; jangan menimpa buta.
  tools/gate.py menegakkan pola yang sama buat folder paket bukti:
  id bangun yang berbeda ditolak tanpa persetujuan eksplisit.
- Bila skrip gagal atau timeout: bandingkan hash, ukur keadaan berkas,
  baru putuskan lanjut atau ulang. Perubahan bisa saja sudah mendarat.
- Jaminan transaksi dipisah per runtime dan tidak dicampur: FigCraft
  CLI bekerja per sesi `run` atas salinan dengan verifikasi baca
  balik; MCP Figma resmi terikat kuota dan sesi servernya; Figma
  Desktop dan pluginnya punya mode gagal sendiri (penolakan
  validator, proses terputus). Klaim "aman mutlak" tidak berlaku buat
  runtime mana pun.
- Catatan putaran mencatat: berkas masukan dan sha-nya, berkas hasil
  dan sha-nya, versi alat, hasil verifikasi, dan cara memulihkan
  berkas sebelumnya.

## 8. Mekanika alat (status per klaim di STATUS.md)

Klaim mekanika FigCraft dan Plugin API tidak lagi dikumpulkan di bawah
satu cap. Yang berlaku operasional dari bagian ini:

- node.create tidak menerima id buatan. Polanya dua fase: buat node,
  baca balik id aslinya, baru buat teks dan anak di fase kedua.
- Kosakata layout adalah "column" dan "row", bukan "vertical" dan
  "horizontal".
- lineHeight dalam piksel. textAutoResize "height" melaporkan tinggi
  sebagai jumlah baris; tetapkan tinggi eksplisit = baris kali
  lineHeightPx tambah 2.
- Id node berubah nomor sesudah save yang memuat create atau delete,
  dan ekspor .fig menomori ulang id. Jangan menyimpan id lintas save;
  turunkan ulang dari berkas yang sedang diedit dan verifikasi by
  nama dan geometri.
- strokeSides adalah array bobot angka; array string menggagalkan
  seluruh skrip.
- Satu skrip transaksi besar mengurangi sesi, tetapi bukan jaminan
  lebih aman; keamanan datang dari salinan, validasi sebelum tulis,
  dan baca balik sesudahnya.
- Alat utama pekerjaan berkas lokal adalah FigCraft CLI di mini.
  Kuota MCP Figma resmi tidak dipakai buat pekerjaan yang bisa
  diselesaikan berkas lokal.

Klaim lain di luar daftar ini (sesi sizing, pixel-check, dialog impor,
dan sebagainya) berstatus laporan praktik atau terdokumentasi per
STATUS.md, dengan bukti dan batas cakupannya masing-masing.

## 9. Indeks repo

Indeks per kebutuhan ada di README.md. Peta berkas:

- tools/: census, cta_check, token_audit, mover, gate, check_text,
  check_links.
- fixtures/: dump contoh bersih, rusak (regresi), sebelum, sesudah;
  tokens dan pemetaan terisi; rencana pindah JSONL.
- tests/: rangkaian uji (`python3 tests/run_tests.py`).
- bukti/: paket bukti gerbang.
- docs/: konversi .fig ke JSON dan kasus regresi SnugCall.
- snippets/: pola Figma Plugin API, status per berkas di STATUS.md.
- knowledge/: pendalaman dan kronologi; aturan aktifnya di berkas
  ini.
- arsip/: baseline berversi, resep kedaluwarsa, rujukan luar.

Aturan tumbuhnya: tiap pelajaran baru masuk ke berkas yang tepat di
repo ini pada commit berikutnya; pelajaran yang mengubah cara kerja
memperbarui berkas ini di commit yang sama; dan klaim baru masuk
STATUS.md dengan tingkat buktinya, bukan dengan cap massal.
