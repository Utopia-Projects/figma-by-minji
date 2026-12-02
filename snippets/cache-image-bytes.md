# Snippet: Cache gambar per aset: satu decode + satu createImage per run

Status: TERDOKUMENTASI 17 Nov 2026 (run cron REL B). Aturan: `knowledge/playbook-best-practice-ux.md` Efisiensi #11.
Eksekusi + pembuktian (rebuild v9.8 memberi audit identik v9.6/v9.7) menunggu sesi build bersama Dany.
Nol kuota MCP.

## Masalah yang diukur (builder v9.7, `code.js`: hitung statis, tiap builder jalan sekali per rebuild)

Helper `img()` hari ini (baris 217–218):

```js
function img(parent, b64, x, y, w, h, name) {
  const image = figma.createImage(b64bytes(b64));
  const r = rect(parent, x, y, w, h, null, 0, { name: name });
  r.fills = [{ type: "IMAGE", imageHash: image.hash, scaleMode: "FIT" }];
  return r;
}
```

Tiap pemanggilan membayar dua kali: (a) `b64bytes()`: decoder base64 tulisan tangan,
loop karakter-per-karakter dengan `indexOf` per karakter; (b) `figma.createImage()` -
decode PNG + hitung hash, per panggilan.

Hitungan per rebuild penuh:

| Aset | Ukuran konstanta | Kali didecode hari ini | Situs |
|---|---|---|---|
| `HEADER_B64` | 16.758 karakter | **18×** | 16× lewat `appHeader()` (9 langsung + 3 lewat `homeChrome` + 4 lewat `s06chrome`) + papan palet + board SPECS |
| `SPLASH_B64` | 143.522 karakter | **3×** | frame Splash, cover, Splash restored |
| **Total** | | **21× decode + 21× createImage** | |

Sesudah cache: **2×** (satu per aset unik). Yang hilang: 19 decode + 19 createImage
per rebuild: termasuk 2 decode ekstra atas string 143 ribu karakter.

## Dasar dokumentasi resmi

- `figma.createImage(data: Uint8Array): Image`: sinkron; data harus PNG/JPEG/GIF,
  maks 4096 px; gambar invalid melempar error.
  https://developers.figma.com/docs/plugins/api/properties/figma-createimage/
- `Image.hash: string [readonly]`: "A unique hash of the contents of the image file."
  Hash hanya bergantung pada isi byte: byte sama ⇒ hash sama: jadi fill cukup
  menyimpan string hash, tidak perlu objek `Image` baru per pemakaian.
  https://developers.figma.com/docs/plugins/api/Image/
- `figma.getImageByHash(hash)`: membaca gambar yang sudah ada dari hash-nya
  (dipakai di sini HANYA sebagai jalan baca, bukan sebagai cache: lihat batas).
- `createImageAsync(src: string)` adalah untuk URL, BUKAN untuk byte tertanam -
  tidak berlaku di sini; aset builder adalah konstanta base64 di `code.js`.

## Snippet (pengganti `img()`: drop-in, nama + perilaku fill identik)

```js
// Cache gambar per run: satu decode base64 + satu createImage per aset unik.
// Kunci = string base64 utuh (Map memakai hash string native: bukan loop JS).
// Aman: hash hanya fungsi isi byte (dok resmi Image.hash); cache hidup di scope
// modul dan reset tiap run plugin (sandbox baru per invocasi), jadi tidak ada
// staleness antar-run. Gagal decode/invalid image tetap melempar seperti hari ini.
const IMG_HASH_CACHE = new Map();
function imgHash(b64) {
  let h = IMG_HASH_CACHE.get(b64);
  if (!h) {
    h = figma.createImage(b64bytes(b64)).hash;
    IMG_HASH_CACHE.set(b64, h);
  }
  return h;
}

function img(parent, b64, x, y, w, h, name) {
  const r = rect(parent, x, y, w, h, null, 0, { name: name });
  r.fills = [{ type: "IMAGE", imageHash: imgHash(b64), scaleMode: "FIT" }];
  return r;
}
```

PERBAIKAN URUTAN (temuan roast 13, putaran perbaikan Desember 2026):
cuplikan di atas adalah versi terbit semula dan urutannya cacat. `rect()`
membuat node DULU, lalu `imgHash(b64)` diselesaikan saat fills diisi:
bila `createImage` melempar pada byte invalid, satu rect yatim sudah
terlanjur lahir, dan retry menumpuk rect berikutnya. Klaim "drop-in,
tepat satu baris" meleset tepat di jalur gagal yang perlu aman. Urutan
yang benar menyelesaikan hash SEBELUM node apa pun dibuat:

```js
function img(parent, b64, x, y, w, h, name) {
  const hash = imgHash(b64); // lempar di sini = belum ada node yang lahir
  const r = rect(parent, x, y, w, h, null, 0, { name: name });
  r.fills = [{ type: "IMAGE", imageHash: hash, scaleMode: "FIT" }];
  return r;
}
```

Dibuktikan dengan uji mock Node di repo ini
(tests/cache-image-mock.test.js, dijalankan tests/run_tests.py):
urutan terbit meninggalkan 1 rect pada input gagal, urutan perbaikan
meninggalkan 0, dan retry sesudahnya menghasilkan tepat 1 rect dengan
hash yang sama.

Perubahan terhadap `img()` lama: pemanggilan `figma.createImage(b64bytes(b64))`
diganti `imgHash(b64)`, dan (sesudah perbaikan urutan di atas) pemanggilan
itu dipindah ke sebelum pembuatan rect. Semua situs pemanggil (21×) TIDAK berubah; hasil visual
identik karena `imageHash` yang dipakai sama persis (hash isi byte).

## Dampak ke depan (di luar rebuild penuh)

- Snippet poster Lottie (`lottie-poster-still.md`) menambahkan 6 aset gambar baru
  (5 hero + Splash) ke build v9.8: tanpa cache, tiap poster membayar decode-nya
  sendiri; dengan cache, tiap poster unik tetap didecode tepat sekali.
- Aturan yang sama berlaku untuk aset base64 apa pun yang dipakai berulang di
  builder/patcher/fixer: jangan pernah memanggil `createImage(b64bytes(...))`
  langsung lagi; selalu lewat `imgHash()`.

## Batas keras

1. Cache ini PER RUN plugin saja. Jangan meng-hardcode hash hasil run ke `code.js`
   untuk melewati `createImage` di rebuild berikutnya: hash memang stabil selama
   isi byte sama, tapi mengikat hash ke kode berarti aset yang diganti diam-diam
   tetap memakai gambar lama. Itu Varian 2 KANDIDAT, bukan bagian aturan ini.
2. `getImageByHash` TIDAK dipakai sebagai cache: ia membaca gambar dari file,
   bukan dari byte konstanta: tidak menghemat decode base64.
3. Jangan cache `Uint8Array` hasil `b64bytes()` secara terpisah: `createImage`
   butuh byte-nya sekali saja; yang disimpan adalah hash string-nya.
4. `b64bytes()` sendiri TIDAK diganti (tidak ada `base64Decode` di Plugin API -
   jangan dikarang); yang dihemat adalah JUMLAH pemanggilannya, bukan isinya.

## Kriteria TERBUKTI

Uji live di sesi build bersama Dany: rebuild penuh v9.8 dengan `imgHash()` memberi
audit IDENTIK dengan v9.6/v9.7 (44 style / 1005 teks / 1003 nempel / probe wiring 25 /
dumpcheck lolos / CTA 150/0) + `IMG_HASH_CACHE.size === 2` di akhir run
(sebelum poster Lottie; sesudah poster: ukuran = jumlah aset unik).
