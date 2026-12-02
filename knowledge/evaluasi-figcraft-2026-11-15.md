# FigCraft (ArtCraft): Evaluasi Minji, 15 Nov 2026

CATATAN PENYEMPITAN (putaran perbaikan roast, Desember 2026, temuan 9):
klaim di berkas ini dinilai ulang per subklaim di STATUS.md. Dua
penyempitan yang mengikat pembaca: (1) "materi kebaca utuh" dan "nggak
belajar 2x" adalah klaim yang melampaui bukti yang dilampirkan; yang
terbukti adalah angka baca pada uji kecil yang tercatat (4/4) dan
hitungan file, dan teks di bawah harus dibaca sebatas itu. (2) PNG
yang dirujuk evaluasi tidak tersimpan di repo ini, dan `info` dengan
nol "warn" tidak membuktikan tidak ada peringatan impor. Satu hal yang
tetap dipertahankan roast: berkas ini mencatat angka baca file asli
dan mengakui dialog impor belum membuktikan isi kanvas.

TABEL BUKTI PER SUBKLAIM (putaran perbaikan audit Sonnet, 2 Des 2026,
figcraft-cli 0.18.1 di mini; perintah dijalankan sendiri, bukan dikutip):

| Subklaim evaluasi | Tingkat | Bukti dan batasnya |
|---|---|---|
| CLI `run` membangun frame dan teks lewat skrip JSONL, baca balik lewat `node.get` | teruji ulang (kecil) | 2 Des: `node.create` frame lalu `node.get` keluar `ok:true`. Uji 4/4 dan render 15 Nov tidak diulang; PNG-nya tidak ada di repo |
| `convert` dan `run --out` menghasilkan berkas yang bisa dibuka lagi | teruji ulang | 2 Des: `run --out x.fig` menulis berkas dan `run --in x.fig` membacanya; `convert SnugCall.fig x.json` keluar 0 (arah .fig ke .json, 3,2 MB). Bahwa Figma asli membukanya TIDAK diuji |
| File asli SnugCall.fig terbaca utuh | sebagian terbukti | 2 Des: `info` = 2.577 node, 45 style, 15 variabel, 2 gambar, 3 halaman (15 Nov: 2.369 node; berkas sudah berubah). Koordinat 55 section dan layar dari convert cocok dengan `absoluteBounds` FigCraft. Isi (wiring, override, teks per node) tidak diperiksa: "utuh" melampaui bukti |
| `info` tidak mencetak peringatan impor (0 warn) | terbukti terbatas | 2 Des: nol baris `note:` pada `info`; docs/cli.md menyatakan peringatan impor keluar sebagai `note:`. Tidak diuji pada berkas yang sengaja rusak |
| Render halaman palet hex persis token, SPECS terbaca penuh | BELUM TERBUKTI | PNG rujukan tidak ada di repo dan tidak dirender ulang di putaran ini |
| Kosakata layout "column/row" bukan "vertical/horizontal" (diabaikan diam-diam) | DIBANTAH | 2 Des: `layout:"vertical"` dan `"column"` sama-sama menghasilkan `mode:"vertical"`; `"row"` dan `"horizontal"` diterima; `"bogus"` ditolak dengan galat `layout: none|horizontal|vertical|grid` dan rollback |
| `strokeSides` array string menggagalkan skrip | terbukti | 2 Des: `["t"]` ditolak (`strokeSides: [t,r,b,l]`), `rolledBack:true`; `[1,0,0,0]` bersama `strokeWeight` diterima |
| Id node berubah nomor sesudah simpan | terbukti | 2 Des: frame A, B, C berid 2, 3, 4 terbaca 3, 4, 5 sesudah `run --out` dan buka ulang |
| Run bersifat all-or-nothing per skrip | terbukti | 2 Des: langkah ke-2 gagal membatalkan seluruh skrip (`rolledBack:true`) |
| Tinggi teks `textAutoResize:"height"` terbaca sebagai jumlah baris; `lineHeight` dalam piksel | BELUM TERBUKTI ulang | catatan sesi 1 Des 2026; tidak diuji ulang di sini |
| Kode plugin Figma Plugin API tidak jalan di FigCraft | dokumentasi | pernyataan di bawah ("sistem plugin WASM sendiri"); tidak diuji |
| "Nggak belajar 2x" (pengetahuan Figma pindah otomatis) | kebijakan, bukan hasil uji | tidak ada eksperimen; badan teks kini menyebutnya harapan kebijakan |
| Ekspor .fig dibuka di Figma asli ("hampir terbukti") | BELUM TERBUKTI | dialog impor muncul 15 Nov; isi kanvas hasil impor tidak pernah dilihat |

Pertanyaan Dany: jalur resmi Figma buat inject code itu berbayar (MCP kuota): ada part FigCraft open-source yang lebih bervalue buat setup kita? Dan: karena ArtCraft niru Figma beneran, materi Figma harusnya kepakai otomatis, nggak belajar 2x.

## Vonis
- **CLI `run` + MCP headless = part paling bervalue.** Injeksi desain via skrip teks, tanpa Figma kebuka, tanpa GUI, tanpa kuota. Lebih kuat dari MCP resmi (kuota 20/bln, mati) dan plugin lokal (butuh sesi GUI Figma yang rapuh).
- **Pembaca .fig: terbukti sebatas angka dan geometri** (lihat tabel di atas dan bukti di bawah). Struktur dan koordinat terbaca di luar Figma sehingga audit geometri bisa jalan offline; "utuh" untuk isi tiap node belum diperiksa.
- **Aplikasi GUI-nya = nggak perlu.** Figma tetap rumah deliverable.
- **Ekspor .fig → dibuka di Figma asli = BELUM TERBUKTI (15 Nov 21:33, laporan praktik, dialog impor saja):** uji-layar2.fig (ekspor FigCraft, 16.102 byte) gue buka via `open -a Figma` → Figma MENERIMA file-nya dan masuk alur impor (dialog "Select location" tampil, tidak ditolak/rusak). Klik terakhir (pilih team → Select) gue serahkan ke Dany karena itu keputusan workspace-nya; isi file di canvas Figma belum gue lihat sendiri.
- Kode plugin builder gue (Figma Plugin API) TIDAK jalan di FigCraft (sistem plugin WASM sendiri). Yang pindah = pengetahuannya: model frame/text/layout/props nyaris identik. Kata Dany "nggak belajar 2x" adalah harapan kebijakan; tidak ada uji yang membuktikannya (lihat tabel).

## Bukti (semua 15 Nov malam, di mini, binary resmi v0.18.1 SHA-256 cocok SHA256SUMS penerbit)
Folder mini: `~/muse/design/figcraft-artcraft/` (repo clone, cli/, trial/).
1. `run` skrip JSONL: bangun frame S01 390×844 + headline + tombol → 4/4 ok, simpan, `info` baca balik, `render` PNG 2×. Render v1 jelek karena spek layout skrip gue kurang (teks auto-width luber, label tak ter-center); v2 dengan props layout benar = bersih. Disiplinnya = disiplin Figma.
2. `convert` dokumen uji → .fig (14.229 byte) → `info` baca balik utuh.
3. **File asli SnugCall.fig** (Save local copy dari Figma, 569.063 byte, salinan di trial/): `info` = 2.369 node, 45 style, 15 variabel, 2 gambar; 3 halaman benar; 01_Flows 1.865 node (5 Section alur + COVER + FLOW MAP); 02_Components 204 node, 9/9 komponen persis (Button/Primary 86×56 dst.); 03_Archive 297 node. `info` tidak mencetak peringatan impor (41 baris, 0 "warn"): catatan: apakah laporan impor memang tampil lewat `info` belum gue verifikasi terpisah.
4. `render` halaman 02 dari .fig: palet Light/Dark hex persis token kanonis, frame SPECS terbaca penuh (Indeks Layar, kode error), 9 komponen tampil benar. Bukti visual: `render-snugcall-p2-dari-fig.png` di folder ini (VM).

## Dokumen mereka (repo/docs/gaps.md + file-format-parity.md)
Impor .fig: zip/zstd/kiwi didekode generik; halaman, layer tree, geometri, paint (style ter-resolve), stroke, efek, teks + styled runs, vektor editable, auto-layout (grid juga), constraint, komponen/set/instance + override, style, variabel + mode + binding, prototyping, image fill: sisanya jadi peringatan. Mereka sendiri menandai gap .fig sebagai "beta blocker sampai dicek di file asli" dan corpus uji mereka sintetis. Tes SnugCall di atas = cek file asli pertama yang gue lakukan; lolos struktur + render.

## Status / sisa
- Lisensi MIT OR Apache-2.0. Binary CLI macOS universal resmi dari GitHub release storytold/figcraft (waspada situs unduhan palsu; sumber resmi cuma github + getartcraft.com).
- Belum diuji: MCP stdio dari run Claude (run CLI sudah membuktikan mesin perintah yang sama); ekspor .fig dibuka di Figma asli; properti dalam per node (prototype wiring, override instance) belum di-diff satu-satu.
- Trial divikwu/figcraft (plugin di dalam Figma) DIBATALKAN atas klarifikasi Dany 21:01: yang dimaksud selalu ArtCraft. File trial-nya masih di mini, tidak berbahaya.
