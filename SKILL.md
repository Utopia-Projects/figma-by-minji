# Skill Figma Craft Utopia

Cara bekerja di berkas .fig lokal lewat FigCraft CLI supaya hasilnya
rapi secara geometri, bukan cuma rapi secara nama. Skill ini mengikat
setiap lane atau sesi yang menyentuh berkas desain armada Utopia.
Ditulis dari pelajaran kerja Minji di FigCraft (evaluasi 15 Nov 2026,
rework Utopy OS 1 Des 2026, rapi SnugCall 2 Des 2026), diperbarui pada
putaran perbaikan roast dan putaran perbaikan audit Sonnet (Desember
2026): aturan yang dulu cuma tertulis kini punya alat yang bisa
dijalankan di folder tools/, dengan fixture dan uji di fixtures/ dan
tests/. Status jujur tiap berkas ada di STATUS.md; cap "terbukti"
massal sudah dicabut.

## DESIGN.md proyek dibaca dulu

Sebelum menyentuh berkas .fig proyek mana pun, baca DESIGN.md di root proyek itu dan jadikan token serta aturannya acuan yang mengikat. Bila proyek belum punya DESIGN.md, buat dulu dari templat rumah (knowledge/templat-design-md.md di repo ini) dan lint sampai 0 errors sebelum mulai membangun. DESIGN.md adalah kontrak brand proyek; skill ini mengatur cara kerja di kanvas, bukan menggantikan kontrak itu.

## 0. Alur dari berkas .fig sampai putusan gate

Semua perintah diuji pada 2 Des 2026 di Mac mini dengan figcraft-cli
0.18.1. Urutannya bisa dijalankan agen dingin tanpa menulis alat sendiri:

```bash
# 1. Siapkan. Jalur binary di mini; catat versi yang benar-benar keluar.
CLI=~/muse/lab/agen/design/figcraft-artcraft/cli/figcraft-cli-0.18.1-macos-universal/figcraft-cli
$CLI --version                                  # figcraft-cli 0.18.1

# 2. Kerja selalu di salinan. Berkas asli tidak disentuh.
mkdir -p ~/lane/kerja && cp /jalur/berkas-asli.fig ~/lane/kerja/kerja.fig
shasum -a 256 /jalur/berkas-asli.fig ~/lane/kerja/kerja.fig   # dua sha harus sama

# 3. Baca isi dan konversi .fig ke JSON (arah .fig ke .json terverifikasi).
$CLI info ~/lane/kerja/kerja.fig
$CLI convert ~/lane/kerja/kerja.fig ~/lane/kerja/kerja.json

# 4. Turunkan dump skema alat (aturan di docs/konversi-fig-ke-json.md).
python3 tools/dump_dari_convert.py ~/lane/kerja/kerja.json --halaman 01_Flows \
  --keluar ~/lane/kerja/dump-sebelum.json \
  --sumber "figcraft-cli 0.18.1 convert kerja.fig, sha256 <sha>"

# 5. Sensus awal (kode keluar 0 lolos, 1 pelanggaran, 2 masukan tidak sah).
python3 tools/census.py ~/lane/kerja/dump-sebelum.json

# 6. Kerja desain di salinan (run skrip JSONL --in kerja.fig --out hasil.fig),
#    lalu ulangi langkah 3 dan 4 atas hasil.fig menjadi dump-sesudah.json.

# 7. Putusan tunggal.
python3 tools/gate.py --sebelum ~/lane/kerja/dump-sebelum.json \
  --sesudah ~/lane/kerja/dump-sesudah.json --token tokens.json \
  --pemetaan pemetaan.json --keluar ~/lane/kerja/paket-bukti/ \
  [--pengecualian pengecualian.json] [--catatan catatan.json]

# 8. Opsional, bukti independen bahwa dump benar: FigCraft sendiri menjawab.
python3 tools/verifikasi_dump_cli.py --cli $CLI --fig ~/lane/kerja/kerja.fig \
  --dump ~/lane/kerja/dump-sebelum.json
```

Aturan pra-uji:

1. Uji repo harus lulus sebelum alat dipakai ke berkas kerja:
   `python3 tests/run_tests.py` dari root repo (butuh Node untuk tiga uji
   mock; Node dicari di PATH, /usr/local/bin, /opt/homebrew/bin).
2. Binary ada di mini saja. Bila `figcraft-cli` tidak ditemukan, berhenti:
   status pekerjaan di berkas nyata adalah BELUM TERBUKTI, jangan
   menggantinya dengan alat karangan.
3. Skema dump, JSON kosong, node tak terbaca, expected hilang atau tak
   cocok, dan nol layar semuanya berujung kode keluar 2 di census. Sensus
   dengan cakupan nol tidak pernah sah.
4. Berkas kunci (ekspektasi, pengecualian, catatan) dipegang manusia dan
   dicatat sha256-nya di manifest gate. Dump yang dibangkitkan tanpa
   `--ekspektasi` membawa kunci turunan (`meta.ekspektasi_sumber` bernilai
   "turunan"): hanya layak untuk baseline pertama, bukan bukti cakupan
   independen.

## 1. Hukum geometri kanvas

Cakupan ditetapkan eksplisit: layar adalah node ber-role `screen`
(atau FRAME bernama pola layar bila role absen); section adalah node
SECTION; overlay adalah node ber-role `overlay`; cover, FLOW MAP, dan
legenda hidup di tingkat halaman dan bukan layar.

- Frame layar tidak boleh saling tumpang tindih, di section mana pun,
  termasuk layar yang `visible:false` (tersembunyi tidak membebaskan).
  Dibuktikan dengan sensus kotak batas atas koordinat halaman.
- Jarak antar frame layar mana pun: minimal 80 px mendatar dan 120 px
  menurun. Dihitung di dua sumbu, jadi susunan bertangga, sudut yang
  bersentuhan, dan layar beda parent ikut tertangkap: sepasang layar
  melanggar bila celah sumbu x di bawah 80 DAN celah sumbu y di bawah 120.
  Tepi bersentuhan (jarak 0) melanggar. Section tidak boleh saling
  menimpa dan celah antar section minimal 240 px (aturan dua sumbu sama).
- Layar dan overlay wajib sepenuhnya di dalam section, dan di dalam
  section leluhurnya bila ada ("di-luar-section",
  "keluar-dari-section-induk", "overlay-tanpa-section").
- Frame di dalam section tersusun sebagai kisi baris dan kolom yang
  bisa dibaca urutannya dari kiri atas. State dari layar yang sama
  satu baris atau satu kolom, tidak tercerai.
- Halaman Flows tingkat atas hanya berisi cover, section alur, peta
  alur, legenda, dan grup konektor. FRAME tanpa role dan bukan pola layar
  di halaman atau di dalam section adalah pelanggaran "frame-tanpa-peran":
  tidak boleh ada frame yang lolos dari cakupan karena tidak dikenali.
- Pengecualian irisan hanya sah bila: (a) salah satu pasangan ber-role
  overlay, (b) tertulis di berkas pengecualian TERPISAH yang diberikan ke
  `--pengecualian` (bukan di dump yang diaudit; `overlay_exceptions` di
  dalam dump diabaikan dan dilaporkan), (c) alasan non-kosong dan
  `max_overlap_ratio` di (0, 1], (d) sha256 berkas itu tercatat di
  manifest gate. Overlay yang menimpa layar selain pasangan namanya tetap
  pelanggaran. Layer UI di dalam layar bukan urusan geometri kanvas.

## 2. Sensus kotak batas (wajib, sebelum dan sesudah kerja)

Jalankan `tools/census.py <dump.json> [--pengecualian berkas.json]`.
Keluaran JSON terstruktur: cakupan, pengecualian yang terpakai,
pengecualian dalam dump yang diabaikan, daftar pelanggaran per pasangan,
dan putusan. Kode keluar: 0 lolos, 1 ada pelanggaran, 2 skema asing,
expected hilang atau tak cocok, nol layar, atau berkas pengecualian tidak
sah. `expected` wajib ada di dump (screens bilangan bulat >= 1, flows
opsional per section) dan wajib sama dengan jumlah layar nyata.

Kasus yang wajib selalu tertangkap menjadi suite permanen di
fixtures/serangan/ (spesifikasi di fixtures/serangan/spesifikasi.json,
dijalankan oleh tests/run_tests.py): tabrakan lintas section, frame yang
menimpa persis, celah di bawah minimum (lurus, bertangga, diagonal, beda
parent), frame di luar section, layar liar berperan overlay, layar
tersembunyi yang menimpa, section menimpa section, frame tanpa role.

## 3. Audit padding, margin, dan jarak terhadap token

Jalankan `tools/token_audit.py <dump.json> --token <tokens.json>
--pemetaan <pemetaan.json>`. Aturan keputusannya:

- Satu-satunya sumber: berkas token yang dirujuk perintah dan berkas
  pemetaan properti ke token peran. Bila berkas token bersaing, yang
  dirujuk gerbang yang menang; pemetaan memutuskan peran, urutan
  daftar pemetaan adalah prioritasnya. Contoh terisi:
  fixtures/tokens.json dan fixtures/token-mapping.json.
- Unit disetarakan sebelum dibandingkan, untuk observasi DAN untuk nilai
  token (token "unit": px, rem, atau dp): rem dikali akar rem dari berkas
  token, dp 1:1 terhadap px, toleransi pecahan 0.5 px. Alias diselesaikan
  ke token tujuannya.
- Nilai yang sama dengan token lain tetapi bukan token perannya
  adalah deviasi peran-keliru. Nilai tidak pernah dipindah diam-diam
  ke token terdekat. Nilai yang tidak ada di token mana pun adalah
  deviasi nilai-ajaib dan temuan terbuka. Properti tanpa pemetaan
  juga temuan terbuka. Token peran yang belum ada dicatat sebagai
  temuan terbuka, bukan diganti token lain.
- Observasi kosong atau tidak ada bukan lolos: kode 2. Audit tanpa data
  tidak membuktikan apa pun.
- Jarak yang dibentuk spacer `gap-N` dibaca sebagai observasi gap
  dengan konteks grup; margin absolut dibaca apa adanya; efek HUG
  atau FILL pada ukuran tidak mengubah nilai jarak yang diaudit.
- Pengecualian hanya berlaku bila tertulis di berkas pemetaan dengan
  `path`, `properti`, `alasan` non-kosong, dan `cakupan` {min_px, max_px},
  `dipakai: true`. Nilai di luar cakupan tetap deviasi. Pengecualian yang
  dipakai tetapi tidak lengkap menghentikan audit dengan kode 2. Alasan
  bebas di catatan tidak meluluskan deviasi.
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
  section dalam urutan tumpuk. Catatan: dump nyata dari convert tidak
  membawa konektor (batas pembangkit); uji rute konektor berlaku untuk
  dump yang menyertakan konektor.
- Cek nama layar dan CTA memakai `tools/cta_check.py` dengan regex
  kanonis `/^([SM]\d{2}[A-Z]?|Splash)\b/` (versi live 7 Nov 2026), satu
  bentuk di seluruh repo (tools/dumplib.py, semua snippet JS; dikunci uji).
  Hasil cek ini bukan putusan kelayakan desain: kasus regresinya
  didokumentasikan di docs/kasus-regresi-snugcall.md. Baseline selalu
  disebut dengan versinya (mis. Alur 1: 13 frame pada baseline v9.7,
  14 sesudah Splash Dark masuk; total file 57 pada build lama, 48 layar
  pada berkas SnugCall.fig 2 Des 2026, lihat arsip/README.md).

## 5. Pindah frame (mover dua fase)

Mover bekerja atas dump JSON, bukan atas berkas .fig: ia merencanakan dan
memverifikasi posisi pada data, dan rencananya (format repo ini) bukan
perintah FigCraft. Eksekusi di berkas desain tetap lewat skrip `run`
FigCraft (node.set x dan y) yang dibangun dari rencana itu; hasilnya
diverifikasi ulang lewat langkah 3 sampai 7 bagian 0.

Jalankan `tools/mover.py`:

1. Fase rencana (dry run): `rencanakan <dump.json> <rencana.jsonl>`
   menghasilkan JSONL berisi posisi lama dan baru per operasi,
   diidentifikasi by nama node dan nama induk leluhurnya. Op yang dikenal:
   `pindah` (target, ke {x, y}) dan `rute-ulang` (target, titik); op lain
   ditolak. Urutan operasi mengikuti urutan alur sumber: section dan anak
   di dalam satu baris dipindah dari kiri ke kanan, state tetap sebaris
   atau sekolom dengan layar induknya, cover dan FLOW MAP tidak dipindah,
   konektor dirutekan ulang terakhir sesudah posisi final diketahui.
2. Fase terapkan: `terapkan <dump.json> <rencana.jsonl> <keluar.json>`
   bekerja di salinan, memvalidasi bentuk dan semua target sebelum
   menyentuh apa pun (satu target hilang atau satu op tak dikenal
   menggagalkan seluruhnya), menulis ke berkas sementara, membaca ulang
   dari disk, memverifikasi posisi target by nama dan geometri, bahwa
   TIDAK ADA node lain yang berubah (geometri, anak, titik), dan bahwa
   konektor tidak menembus layar, baru mempublikasikan dengan os.replace.
   Id node tidak pernah dipercaya lintas simpan: ekspor .fig menomori
   ulang id (diuji 2 Des 2026: id bergeser sesudah simpan dan sesudah
   hapus), jadi baca ulang id diturunkan dari berkas yang sedang diedit.
3. Atomik: kegagalan di tahap mana pun tidak meninggalkan berkas keluar,
   cadangan, atau sisa sementara, dan tidak menyentuh berkas keluar yang
   sudah ada. Kesalahan rencana keluar sebagai JSON bersih berkode 1,
   bukan traceback.
4. Rollback: cadangan otomatis di `<keluar.json>.bak.json` (hanya ada
   bila terapkan berhasil); `pulihkan <keluar.json> <cadangan>` menulisnya
   kembali dan membuktikan sha256 yang sama. Retry sesudah kegagalan selalu
   dari salinan dan rencana yang terkoreksi.

Contoh utuh yang bisa dijalankan: fixtures/rencana-pindah.jsonl atas
fixtures/halaman-sebelum.json, hasilnya sama dengan
fixtures/halaman-sesudah.json (diuji di tests/run_tests.py).

## 6. Gerbang rilis tunggal

Satu gerbang memutuskan, dijalankan oleh `tools/gate.py`:

```bash
python3 tools/gate.py --sebelum dump-sebelum.json \
  --sesudah dump-sesudah.json --token tokens.json \
  --pemetaan pemetaan.json --keluar paket-bukti/ \
  [--pengecualian pengecualian.json] [--catatan catatan.json]
```

Putusan LOLOS hanya bila pada dump sesudah: sensus LOLOS, audit token
LOLOS, dan cek CTA LOLOS; dan pada pasangan sebelum/sesudah: dump sebelum
sah, tidak ada layar hilang atau baru tanpa catatan, dan tidak ada
perubahan interior layar (field `anak`: nama, tipe, geometri, ringkasan
teks) tanpa catatan. Memindah atau mengubah ukuran layar tidak butuh
catatan. Berkas catatan (`--catatan`) berisi daftar `layar_dihapus`,
`layar_baru`, `interior_berubah`; tiap entri `layar` (jalur identitas,
mis. "01_Flows > Alur 1 > S02 / Latihan") dan `alasan` non-kosong; entri
yang tidak terpakai juga menggagalkan.

Paket buktinya memuat sha256 masukan (termasuk pengecualian dan catatan)
dan keluaran, sha alat, dua sensus, dua audit token, diff per node
(posisi, ukuran, rute, interior), lingkup, render sebelum dan sesudah tiga
frame terpadat (dipilih dari children_count terbesar; render adalah
gambar data dump pada skala tetap 0.45 tanpa font eksternal, jadi delta
render adalah delta data), alasan bila GAGAL, dan putusan, semuanya
terikat ke satu id bangun. Contoh paket: bukti/paket-rilis-contoh/.

Verifikasi isi frame padat (tabel, daftar, kartu keputusan) tetap
kewajiban manusia di runtime desain: gerbang memeriksa geometri,
token, nama, cakupan, dan delta data; bacaan tabel atau label yang bergeser
kolomnya dinilai dari ekspor per frame di sesi desain, dan contoh
kasusnya dicatat di catatan putaran. Gerbang Nielsen dari playbook UX
berlaku sebagai pemeriksaan terpisah bila cakupannya relevan, dan
hasilnya dilampirkan ke paket yang sama; gerbang ini tidak
menggantikannya. Batas gerbang: semua masukan (dump, ekspektasi,
pengecualian, catatan) berasal dari pihak yang mengerjakan; gerbang
membuktikan konsistensi dan menolak jalan pintas yang diketahui, bukan
niat. Verifikasi silang `tools/verifikasi_dump_cli.py` mengurangi risiko
dump yang tidak jujur terhadap berkasnya.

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
  id bangun yang berbeda ditolak tanpa persetujuan eksplisit. Penegakan
  atas berkas .fig kanonis itu sendiri adalah langkah manual (belum ada
  alat).
- Bila skrip gagal atau timeout: bandingkan hash, ukur keadaan berkas,
  baru putuskan lanjut atau ulang. Perubahan bisa saja sudah mendarat.
- Jaminan transaksi dipisah per runtime dan tidak dicampur: FigCraft
  CLI bekerja per sesi `run` atas salinan, all-or-nothing per skrip
  (langkah gagal membatalkan seluruh skrip, diuji 2 Des 2026), dengan
  verifikasi baca balik; MCP Figma resmi terikat kuota dan sesi servernya;
  Figma Desktop dan pluginnya punya mode gagal sendiri (penolakan
  validator, proses terputus). Klaim "aman mutlak" tidak berlaku buat
  runtime mana pun.
- Catatan putaran mencatat: berkas masukan dan sha-nya, berkas hasil
  dan sha-nya, versi alat, hasil verifikasi, dan cara memulihkan
  berkas sebelumnya.

## 8. Mekanika alat (status per klaim di STATUS.md dan evaluasi)

Klaim mekanika FigCraft dan Plugin API tidak lagi dikumpulkan di bawah
satu cap. Yang berlaku operasional dari bagian ini, dengan bukti uji
2 Des 2026 (figcraft-cli 0.18.1 di mini; tabel per subklaim di
knowledge/evaluasi-figcraft-2026-11-15.md):

- node.create tidak menerima id buatan. Polanya dua fase, atau dengan
  `"as"` dan `{"$ref": "nama"}` dalam satu skrip (docs/cli.md); id asli
  dibaca balik dari hasil.
- Kosakata layout yang diterima: horizontal, vertical, grid, none;
  "column" dan "row" juga diterima dan dipetakan ke vertical dan
  horizontal (diuji: "column" terbaca mode vertical). Nilai tak dikenal
  ditolak dengan galat dan skrip di-rollback, bukan diabaikan diam-diam.
  Klaim lama "vertical dan horizontal diabaikan, layout jadi none"
  dibantah oleh uji ini.
- lineHeight dalam piksel. textAutoResize "height" melaporkan tinggi
  sebagai jumlah baris pada catatan sesi 1 Des 2026 (belum diuji ulang
  2 Des 2026): tetapkan tinggi eksplisit = baris kali lineHeightPx
  tambah 2.
- Id node berubah nomor sesudah save, dan ekspor .fig menomori ulang id
  (diuji 2 Des 2026: tiga frame A, B, C berid 2, 3, 4 terbaca 3, 4, 5
  sesudah simpan dan buka ulang). Jangan menyimpan id lintas save; turunkan
  ulang dari berkas yang sedang diedit dan verifikasi by nama dan geometri.
- strokeSides adalah array bobot angka [t, r, b, l]; array string
  ditolak dan menggagalkan seluruh skrip (diuji: ["t"] ditolak dan
  di-rollback, [1,0,0,0] diterima).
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

- tools/: dumplib, dump_dari_convert, census, cta_check, token_audit,
  mover, gate, verifikasi_dump_cli, check_text, check_links.
- fixtures/: dump contoh bersih, rusak (regresi), sebelum, sesudah;
  tokens, pemetaan, pengecualian terisi; rencana pindah JSONL;
  serangan/ (suite spesifikasi gate); nyata/ (dump nyata SnugCall dan
  convert mini sintetis).
- tests/: rangkaian uji (`python3 tests/run_tests.py`) dan tiga uji mock Node.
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

## 10. Aturan teks

Em dash (U+2014) nol di semua berkas teks repo ini: *.md, *.py, *.js,
*.json, *.jsonl, *.svg, termasuk folder bukti/. Pakai titik dua, koma,
atau tanda hubung biasa. `python3 tools/check_text.py .` menegakkannya
(kode keluar 1 bila ada satu pun, atau bila ada berkas tak terbaca) dan
dijalankan oleh tests/run_tests.py. Data dari berkas nyata yang memuat em
dash dibersihkan saat dibangkitkan (`--bersihkan-emdash`) dan hal itu
dicatat di `meta.emdash_diganti`.
