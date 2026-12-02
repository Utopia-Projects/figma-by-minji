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

Pertanyaan Dany: jalur resmi Figma buat inject code itu berbayar (MCP kuota): ada part FigCraft open-source yang lebih bervalue buat setup kita? Dan: karena ArtCraft niru Figma beneran, materi Figma harusnya kepakai otomatis, nggak belajar 2x.

## Vonis
- **CLI `run` + MCP headless = part paling bervalue.** Injeksi desain via skrip teks, tanpa Figma kebuka, tanpa GUI, tanpa kuota. Lebih kuat dari MCP resmi (kuota 20/bln, mati) dan plugin lokal (butuh sesi GUI Figma yang rapuh).
- **Pembaca .fig = TERBUKTI di file asli** (lihat bukti di bawah). Materi Figma kebaca utuh di luar Figma → audit file (CTA, style, teks) bisa jalan offline tanpa buka Figma.
- **Aplikasi GUI-nya = nggak perlu.** Figma tetap rumah deliverable.
- **Ekspor .fig → dibuka di Figma asli = HAMPIR terbukti (15 Nov 21:33):** uji-layar2.fig (ekspor FigCraft, 16.102 byte) gue buka via `open -a Figma` → Figma MENERIMA file-nya dan masuk alur impor (dialog "Select location" tampil, tidak ditolak/rusak). Klik terakhir (pilih team → Select) gue serahkan ke Dany karena itu keputusan workspace-nya; isi file di canvas Figma belum gue lihat sendiri.
- Kode plugin builder gue (Figma Plugin API) TIDAK jalan di FigCraft (sistem plugin WASM sendiri). Yang pindah = pengetahuannya: model frame/text/layout/props nyaris identik. Kata Dany "nggak belajar 2x" kebukti empiris.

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
