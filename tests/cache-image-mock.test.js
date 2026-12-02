// Uji mock buat temuan roast 13 (snippets/cache-image-bytes.md).
// Meniru persis urutan cuplikan yang terbit vs urutan perbaikan, dengan
// figma.createImage tiruan yang melempar pada byte invalid.
// Klaim roast: cuplikan pengganti yang terbit membuat rect DULU, jadi pada
// createImage yang gagal, satu rect yatim tertinggal dan retry tidak aman.
// Perbaikan: selesaikan hash SEBELUM rect dibuat.
//
// Jalan: node tests/cache-image-mock.test.js  (kode keluar 0 bila lulus)
"use strict";
let rectsCreated = 0;
const figma = {
  createImage(bytes) {
    if (bytes === "INVALID") throw new Error("invalid image");
    return { hash: "hash-" + bytes };
  },
};
function rect() { rectsCreated++; return { fills: [] }; }
const b64bytes = (b64) => b64;

const IMG_HASH_CACHE = new Map();
function imgHash(b64) {
  let h = IMG_HASH_CACHE.get(b64);
  if (!h) { h = figma.createImage(b64bytes(b64)).hash; IMG_HASH_CACHE.set(b64, h); }
  return h;
}
// Urutan TERBIT (cacat): rect dibuat dulu, hash diselesaikan saat fills diisi.
function imgTerbit(parent, b64) {
  const r = rect(parent);
  r.fills = [{ type: "IMAGE", imageHash: imgHash(b64), scaleMode: "FIT" }];
  return r;
}
// Urutan PERBAIKAN: hash dulu, rect sesudahnya.
function imgPerbaikan(parent, b64) {
  const hash = imgHash(b64);
  const r = rect(parent);
  r.fills = [{ type: "IMAGE", imageHash: hash, scaleMode: "FIT" }];
  return r;
}

let gagal = 0;
function cek(nama, kondisi) {
  console.log((kondisi ? "LULUS " : "GAGAL ") + nama);
  if (!kondisi) gagal++;
}

// 1. Byte invalid, urutan terbit: rect yatim tertinggal (mereproduksi roast).
rectsCreated = 0; IMG_HASH_CACHE.clear();
try { imgTerbit(null, "INVALID"); } catch (e) { /* melempar seperti aslinya */ }
cek("terbit: createImage gagal meninggalkan 1 rect yatim", rectsCreated === 1);

// 2. Byte invalid, urutan perbaikan: tidak ada rect yang lahir.
rectsCreated = 0; IMG_HASH_CACHE.clear();
try { imgPerbaikan(null, "INVALID"); } catch (e) { /* melempar */ }
cek("perbaikan: createImage gagal meninggalkan 0 rect", rectsCreated === 0);

// 3. Retry sesudah gagal dengan urutan perbaikan: tepat 1 rect, fill benar.
const r = imgPerbaikan(null, "VALID");
cek("perbaikan: retry berhasil dengan tepat 1 rect dan hash benar",
    rectsCreated === 1 && r.fills[0].imageHash === "hash-VALID");

// 4. Cache: pemakaian kedua aset yang sama tidak memanggil createImage lagi
//    dan menghasilkan hash identik (perilaku fill tidak berubah).
const r2 = imgPerbaikan(null, "VALID");
cek("perbaikan: fill identik pada pemakaian ulang (cache)",
    r2.fills[0].imageHash === "hash-VALID");

console.log(gagal === 0 ? "SEMUA LULUS" : `${gagal} GAGAL`);
process.exit(gagal === 0 ? 0 : 1);
