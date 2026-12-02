# Status per berkas

Satu status kanonis per berkas, menggantikan cap massal "terbukti" yang
dicabut pada putaran perbaikan roast (temuan 8, 9, 10). Empat tingkat:

- **teruji-di-repo**: ada uji di repo ini yang bisa dijalankan ulang dan
  lulus (tests/run_tests.py atau paket bukti).
- **laporan-praktik**: pernah jalan di kerja nyata; hasilnya tercatat di
  dokumen atau berkas workspace, tetapi tidak bisa diulang dari repo ini.
- **terdokumentasi**: isinya dokumentasi atau resep yang belum diuji live.
- **rancangan**: kerangka atau rencana; belum ada implementasi.

Runtime disebut per berkas karena repo ini dulu mencampur dua runtime:
perkakas di tools/ bekerja atas dump JSON (jalur FigCraft CLI), sedangkan
snippets/ adalah kode Figma Plugin API. Kode Plugin API tidak berjalan
langsung di FigCraft (evaluasi 15 Nov 2026 baris 10), dan sebaliknya.

## Perkakas dan data uji (runtime: Python 3, atas dump JSON)

| Berkas | Status | Bukti |
|---|---|---|
| tools/census.py | teruji-di-repo | tests/run_tests.py: bersih LOLOS, rusak GAGAL dengan 3 jenis pelanggaran, skema asing kode 2 |
| tools/cta_check.py | teruji-di-repo | tests/run_tests.py: halaman rusak LOLOS di cek ini (inti regresi), bersih LOLOS |
| tools/token_audit.py | teruji-di-repo | tests/run_tests.py: peran-keliru dan nilai-ajaib tertangkap, sesudah LOLOS |
| tools/mover.py | teruji-di-repo | tests/run_tests.py: dry run, terapkan, gagal atomik, retry, rollback sha persis |
| tools/gate.py | teruji-di-repo | tests/run_tests.py + bukti/paket-rilis-contoh (id bangun cb8631ac) |
| tools/check_text.py | teruji-di-repo | jalan di tests/run_tests.py, total em dash 0 |
| tools/check_links.py | teruji-di-repo | jalan di tests/run_tests.py; 4 rujukan luar dikenal tercatat di arsip/README.md |
| fixtures/*.json, fixtures/rencana-pindah.jsonl | data uji | dipakai rangkaian uji; halaman-rusak adalah fixture regresi |
| bukti/paket-rilis-contoh/ | teruji-di-repo | keluaran tools/gate.py atas pasangan fixture sebelum/sesudah |
| tests/run_tests.py | teruji-di-repo | 27 pemeriksaan, termasuk 1 uji mock Node dan pemeriksa link/teks |
| tests/cache-image-mock.test.js | teruji-di-repo | mereproduksi regresi rect yatim dan perbaikan urutannya |

## Dokumen operasi

| Berkas | Status | Catatan |
|---|---|---|
| SKILL.md | operasi aktif | lapis aturan; gerbangnya menunjuk tools/gate.py |
| README.md | operasi aktif | indeks per tugas |
| docs/konversi-fig-ke-json.md | laporan-praktik | konversi terbukti di mini 16 Nov 2026; tidak dijalankan ulang di lingkungan repo ini |
| docs/kasus-regresi-snugcall.md | laporan-praktik + teruji-di-repo | insiden nyata; kunci regresinya fixture dan uji di repo |
| arsip/README.md | operasi aktif | indeks baseline berversi, resep kedaluwarsa, rujukan luar |

## Snippets (runtime: Figma Plugin API, kecuali dinyatakan lain)

| Berkas | Status | Catatan |
|---|---|---|
| snippets/audit-all-flows-cta.md | laporan-praktik | skrip live di workspace Minji (cta-audit-all.js); regex di cuplikan ini sudah disamakan ke versi live pada putaran perbaikan roast; toast sukses lama dinyatakan bukan putusan |
| snippets/text-styles-snugcall.md | laporan-praktik | angka hasil tercatat (44 style, 1003/1005); patcher final tidak ikut di repo, discovery kini dirujuk apa adanya |
| snippets/dev-status-ready-for-dev.md | laporan-praktik | 57 stempel terbaca balik tercatat di inventaris; setter kini wajib membaca bukti build dulu (lihat catatan di berkasnya) |
| snippets/cache-image-bytes.md | teruji sebagian | urutan perbaikan (hash sebelum rect) lulus uji mock Node di repo; klaim hemat decode tetap laporan praktik |
| snippets/verify-all-one-pass.md | rancangan + digantikan sebagian | lima fungsi audit di kerangka masih komentar; padanan yang bisa dijalankan atas dump JSON adalah tools/ (census, cta_check, token_audit, gate) |
| snippets/absolute-in-autolayout-snugcall.md | terdokumentasi | batas rotasi dan konfigurasi kosong kini dinyatakan eksplisit di berkasnya |
| snippets/atomic-run-commitundo-triggerundo.md | terdokumentasi | pemulihan otomatis masih menunggu uji live, tertulis di berkasnya |
| snippets/batch-font-loads.md | terdokumentasi | bergantung helper builder di luar repo; belum ada benchmark |
| snippets/export-parallel-chunks.md | terdokumentasi | angka chunk 8 belum dibandingkan; catatan memori byte diperjelas di berkasnya |
| snippets/export-pipeline-snugcall.md | terdokumentasi | selektor layar di luar repo; jalur render per frame kini di docs/konversi-fig-ke-json.md |
| snippets/fast-traversal-skip-invisible.md | terdokumentasi | aturan cakupan auditor kini dinyatakan: flag tidak dipakai di audit pembanding baseline |
| snippets/lottie-poster-still.md | terdokumentasi | fixture animasi dan fungsi Splash belum ada di repo |
| snippets/plugin-ui-export-download.md | terdokumentasi | unduhan Desktop belum dibuktikan |
| snippets/shared-plugin-data-audit-receipts.md | terdokumentasi | validasi skema dan timestamp pada reader kini ditulis sebagai syarat, bukan klaim perilaku |
| snippets/variable-code-syntax-snugcall.md | terdokumentasi | daftar 15 nama kini dinyatakan sebagai preflight wajib |
| snippets/variants-component-properties.md | terdokumentasi | contoh diperbaiki: validasi semua target sebelum edit pertama |
| snippets/wire-all-parallel.md | terdokumentasi | contoh diperbaiki: host ganda ditolak sebelum mutasi |

## Knowledge

| Berkas | Status | Catatan |
|---|---|---|
| knowledge/evaluasi-figcraft-2026-11-15.md | laporan-praktik | angka baca file asli terukur; klaim "materi kebaca utuh" dipersempit oleh catatan di kepala berkas |
| knowledge/inventaris-kapasitas-figma.md | campuran | entri laporan praktik dan kronologi; label TERBUKTI lama tidak lagi seragam maknanya, lihat catatan di kepala berkas dan arsip/README.md |
| knowledge/playbook-best-practice-ux.md | campuran | aturan aktif diringkas di SKILL.md; isi berkas ini pendalaman dan kronologi |
| knowledge/playbook-kuota-dan-perkakas-figma.md | campuran | tabel pemilihan runtime kini di kepala berkas; jaminan transaksi dipisah per runtime |
| knowledge/playbook-teori-desain.md | terdokumentasi | dokumen konsep; kartu gerbang ringkasnya dirujuk dari SKILL.md |
| knowledge/kurikulum-studi-dkv.md | terdokumentasi | progres studi; penutupan modul menunjuk kasus di docs/kasus-regresi-snugcall.md sebagai contoh bentuk yang diminta |
| knowledge/templat-design-md.md | terdokumentasi | contoh terisi dan kontrak unit kini ada di berkasnya, mengacu fixtures/tokens.json |
