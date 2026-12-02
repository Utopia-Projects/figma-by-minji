# Status per berkas

Satu status per berkas, hanya dari empat tingkat ini. Menggantikan cap massal
"terbukti" yang dicabut pada putaran perbaikan roast. Uji
`tests/run_tests.py` memeriksa bahwa tiap baris tabel di bawah memakai tepat
satu dari empat tingkat dan bahwa ke-17 snippet terdaftar.

- **teruji-di-repo**: ada uji di repo ini yang bisa dijalankan ulang dan
  lulus (tests/run_tests.py, uji mock Node, atau paket bukti).
- **laporan-praktik**: pernah jalan di kerja nyata; hasilnya tercatat di
  dokumen atau berkas workspace, tetapi tidak bisa diulang dari repo ini.
- **terdokumentasi**: isinya dokumentasi, aturan, atau resep yang belum
  diuji live. Berkas campuran (sebagian laporan, sebagian kronologi) diberi
  tingkat terendah yang mencakup seluruhnya.
- **rancangan**: kerangka atau rencana; belum ada implementasi yang jalan.

Aturan pemakaian tingkat: tingkat tertinggi hanya bila SELURUH klaim operasional
berkas itu tercakup uji. Bagian yang teruji dan bagian yang tidak ditulis di
kolom catatan, bukan dengan label di luar empat tingkat.

Runtime disebut per berkas karena repo ini dulu mencampur dua runtime:
perkakas di tools/ bekerja atas dump JSON (jalur FigCraft CLI), sedangkan
snippets/ adalah kode Figma Plugin API. Kode Plugin API tidak berjalan
langsung di FigCraft (evaluasi 15 Nov 2026 baris 10), dan sebaliknya.

## Perkakas dan data uji (runtime: Python 3, atas dump JSON)

| Berkas | Status | Catatan |
|---|---|---|
| tools/dumplib.py | teruji-di-repo | dipakai semua alat; regex layar kanonis dikunci uji |
| tools/dump_dari_convert.py | teruji-di-repo | uji komposisi transform, rotasi, role, CTA, observasi (convert sintetis); atas berkas nyata dibuktikan silang 55 dari 55 oleh tools/verifikasi_dump_cli.py (hanya di mini, tidak di suite default) |
| tools/verifikasi_dump_cli.py | teruji-di-repo | jalan di suite bila FIGCRAFT_CLI dan FIGCRAFT_FIG diisi; dijalankan 2 Des 2026 di mini: COCOK 55 |
| tools/census.py | teruji-di-repo | suite serangan: overlap, celah (lurus, bertangga, diagonal, beda parent), section, overlay liar, hidden, frame tanpa peran, expected wajib |
| tools/cta_check.py | teruji-di-repo | halaman rusak LOLOS di cek ini (inti regresi), bersih LOLOS, dump nyata 139 CTA 0 deviasi |
| tools/token_audit.py | teruji-di-repo | peran-keliru, nilai-ajaib, rem, observasi kosong, pengecualian bercakupan dan tidak sah |
| tools/mover.py | teruji-di-repo | dry run, terapkan, atomik (verifikasi gagal, op tak dikenal, JSON rusak, berkas lama utuh), retry, rollback sha |
| tools/gate.py | teruji-di-repo | 31 kasus spesifikasi (fixtures/serangan/spesifikasi.json), lingkup, catatan, publikasi bersyarat hash |
| tools/check_text.py | teruji-di-repo | md, py, js, json, jsonl, svg termasuk bukti/, kontrol negatif json dan svg |
| tools/check_links.py | teruji-di-repo | kontrol negatif; rujukan luar dikenal (daftar RUJUKAN_LUAR, 3 terpakai hari ini) tercatat di arsip/README.md |
| fixtures/*.json, fixtures/rencana-pindah.jsonl | teruji-di-repo | data uji dipakai suite; halaman-rusak adalah fixture regresi |
| fixtures/serangan/ | teruji-di-repo | spesifikasi perilaku gate; jangan dilemahkan |
| fixtures/nyata/dump-snugcall-01_Flows.json | teruji-di-repo | dump NYATA dari SnugCall.fig 2 Des 2026; kunci ekspektasi turunan (tautologis) |
| bukti/paket-rilis-contoh/ | teruji-di-repo | keluaran tools/gate.py atas pasangan fixture sebelum/sesudah, id bangun dicatat di manifest |
| tests/run_tests.py | teruji-di-repo | suite penuh, hasil terakhir di hasil-audit/LAPORAN-PERBAIKAN-2.md |
| tests/cache-image-mock.test.js | teruji-di-repo | mereproduksi regresi rect yatim dan perbaikan urutannya |
| tests/receipt-reader.test.js | teruji-di-repo | reader kuitansi: bentuk terdokumentasi sah, basi terdeteksi |
| tests/dev-status-mock.test.js | teruji-di-repo | setter devStatus: menolak tanpa bukti, baca balik memeriksa isi |

## Dokumen operasi

| Berkas | Status | Catatan |
|---|---|---|
| SKILL.md | terdokumentasi | lapis aturan; setiap perintah di bagian 0 dijalankan 2 Des 2026 di mini, tetapi dokumennya sendiri tidak diuji mesin |
| README.md | terdokumentasi | indeks per tugas |
| docs/konversi-fig-ke-json.md | laporan-praktik | konversi dijalankan di mini 2 Des 2026 (sha dan angka tercatat); tidak bisa diulang dari repo tanpa figcraft-cli dan SnugCall.fig |
| docs/kasus-regresi-snugcall.md | teruji-di-repo | insiden nyata; kunci regresinya fixture dan uji di repo |
| arsip/README.md | terdokumentasi | indeks baseline berversi, resep kedaluwarsa, rujukan luar |

## Snippets (runtime: Figma Plugin API, kecuali dinyatakan lain)

| Berkas | Status | Catatan |
|---|---|---|
| snippets/audit-all-flows-cta.md | laporan-praktik | skrip live di workspace Minji (cta-audit-all.js); regex cuplikan sama dengan versi live (dikunci uji teks); toast bersyarat belum dijalankan di repo |
| snippets/text-styles-snugcall.md | laporan-praktik | angka hasil tercatat (44 style, 1003/1005); patcher final tidak ikut di repo |
| snippets/dev-status-ready-for-dev.md | terdokumentasi | setter kini menolak tanpa bukti gerbang dan baca balik memeriksa isi (mock Node lulus); perilaku devStatus di Figma sungguhan belum diuji; hasil 57 stempel tercatat di inventaris sebagai laporan |
| snippets/cache-image-bytes.md | terdokumentasi | urutan perbaikan (hash sebelum rect) lulus mock Node di repo; klaim hemat decode dan perilaku Figma sungguhan belum diuji |
| snippets/verify-all-one-pass.md | rancangan | lima fungsi audit masih komentar; padanan yang berjalan atas dump JSON adalah tools/ (census, cta_check, token_audit, gate) |
| snippets/absolute-in-autolayout-snugcall.md | terdokumentasi | penolakan rotasi dan konfigurasi kosong ditulis di berkasnya; belum diuji live |
| snippets/atomic-run-commitundo-triggerundo.md | terdokumentasi | pemulihan otomatis masih menunggu uji live |
| snippets/batch-font-loads.md | terdokumentasi | bergantung helper builder di luar repo; belum ada benchmark |
| snippets/export-parallel-chunks.md | terdokumentasi | angka chunk 8 belum dibandingkan; catatan memori byte diperjelas |
| snippets/export-pipeline-snugcall.md | terdokumentasi | selektor layar di luar repo; jalur render per frame: `figcraft-cli export --node` di docs/cli.md FigCraft |
| snippets/fast-traversal-skip-invisible.md | terdokumentasi | aturan cakupan auditor dinyatakan; belum ada uji A/B |
| snippets/lottie-poster-still.md | terdokumentasi | fixture animasi dan fungsi Splash belum ada di repo |
| snippets/plugin-ui-export-download.md | terdokumentasi | unduhan Desktop belum dibuktikan |
| snippets/shared-plugin-data-audit-receipts.md | terdokumentasi | logika reader diuji mock Node (bentuk terdokumentasi sah, basi terdeteksi); persistensi shared plugin data di Figma sungguhan dan kebijakan #17 belum diuji atau diputuskan |
| snippets/variable-code-syntax-snugcall.md | terdokumentasi | preflight 15 nama ditulis sebagai prosa wajib, bukan kode teruji |
| snippets/variants-component-properties.md | terdokumentasi | validasi semua target sebelum edit pertama ditulis; belum diuji live |
| snippets/wire-all-parallel.md | terdokumentasi | host ganda ditolak sebelum mutasi ditulis; belum diuji live |

## Knowledge

| Berkas | Status | Catatan |
|---|---|---|
| knowledge/evaluasi-figcraft-2026-11-15.md | laporan-praktik | angka baca file asli terukur; tabel bukti per subklaim di kepala berkas, klaim yang melampaui bukti diturunkan di sana |
| knowledge/inventaris-kapasitas-figma.md | terdokumentasi | campuran entri laporan praktik dan kronologi; label TERBUKTI lama dibaca laporan-praktik atau terdokumentasi per catatan di kepala berkas |
| knowledge/playbook-best-practice-ux.md | terdokumentasi | campuran; aturan aktif diringkas di SKILL.md, isi berkas ini pendalaman dan kronologi |
| knowledge/playbook-kuota-dan-perkakas-figma.md | terdokumentasi | campuran; tabel pemilihan runtime di kepala berkas, jaminan transaksi dipisah per runtime |
| knowledge/playbook-teori-desain.md | terdokumentasi | dokumen konsep; kartu gerbang ringkasnya dirujuk dari SKILL.md |
| knowledge/kurikulum-studi-dkv.md | terdokumentasi | progres studi; penutupan modul menunjuk kasus di docs/kasus-regresi-snugcall.md |
| knowledge/templat-design-md.md | terdokumentasi | contoh terisi dan kontrak unit, mengacu fixtures/tokens.json; belum ada lint berversi |

## Status temuan roast menurut bukti

Tabel ini turun dari klaim "DITUTUP" di laporan-perbaikan putaran pertama
bila bukti repo tidak mendukung. Rincian per temuan (18 Sol dan 10 temuan
audit Sonnet) ada di hasil-audit/LAPORAN-PERBAIKAN-2.md.

| Temuan | Status | Alasan |
|---|---|---|
| Sol 2 (sensus membiarkan tabrakan) | teruji-di-repo | klaim "DITUTUP" putaran pertama berlebih (audit Sonnet: lima jalan lolos); kini dikunci suite fixtures/serangan/ yang lulus |
| Sol 9 (klaim terbukti FigCraft) | terdokumentasi | klaim "status per subklaim di STATUS.md" putaran pertama berlebih; kini tabel per subklaim ada di evaluasi, subklaim yang tidak bisa diuji di sini ditandai BELUM TERBUKTI |
| Sol 12 (siap handoff dan kuitansi) | terdokumentasi | klaim "DITUTUP" putaran pertama berlebih (reader menolak bentuk resminya); kini diperbaiki dan diuji mock Node, Figma sungguhan belum diuji |
