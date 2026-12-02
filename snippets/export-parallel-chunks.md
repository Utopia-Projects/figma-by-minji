# Export paralel ber-chunk: `exportAsync` dalam `Promise.all` per chunk

Status: TERDOKUMENTASI 29 Nov 2026 (run cron REL B: Efisiensi Eksekusi).
Belum dieksekusi di file: eksekusi + verifikasi menunggu sesi build bersama
Dany (run riset dilarang menyentuh file Figma). Nol kuota MCP dipakai.

## Sumber resmi (URL dicatat, bukan karangan)

- `node.exportAsync(settings)`: `exportAsync(settings?:
  ExportSettings): Promise<Uint8Array>`; PNG @2x = `{ format: 'PNG',
  constraint: { type: 'SCALE', value: 2 } }`; tanpa settings default-nya PNG
  1x; contoh resmi menaruh hasil kembali ke kanvas via `figma.createImage(bytes)`
  → `image.hash` → fill IMAGE.
  https://developers.figma.com/docs/plugins/api/properties/nodes-exportasync/
- Prinsip batching `Promise.all`: DARI dokumentasi `loadFontAsync` ("to load
  multiple fonts at the same time, you may find `Promise.all` helpful",
  dikutip Efisiensi #10). Diterapkan ke `exportAsync` BERDASARKAN ANALOGI,
  bukan tips resmi Figma untuk method ini: pelabelan yang sama dengan
  Efisiensi #12 (`getMainComponentAsync`) dan #13 (`setReactionsAsync`).
  Halaman `exportAsync` resmi TIDAK menyatakan apa pun soal pemanggilan
  bersamaan; jangan klaim Figma menganjurkannya.
  https://developers.figma.com/docs/plugins/api/properties/figma-loadfontasync/
- Cek ulang 29 Nov 2026: halaman `TextNode` resmi masih TANPA pernyataan soal
  pemakaian bersamaan untuk `setTextStyleIdAsync(styleId: string):
  Promise<void>`: batas Efisiensi #10 TETAP BERLAKU (setter style per node
  tetap berurutan, jangan ditebak). Pengecekan ini BUKAN peningkatan; hanya
  konfirmasi batas lama masih berdiri.
  https://developers.figma.com/docs/plugins/api/TextNode/

## Celah yang ditutup (terukur dari berkas sendiri, bukan dari dokumentasi saja)

- Snippet export pipeline (#20, `snippets/export-pipeline-snugcall.md`)
  menutup dengan catatan terbuka: "exportAsync 57 frame berurutan = 57 render;
  jalankan per alur saja (5–13 frame), bukan sekaligus: biaya render per
  frame belum terukur." Sampai hari ini tidak ada satu pun angka ms/frame di
  log eksekusi mana pun.
- Jalur unduh UI (#25, `snippets/plugin-ui-export-download.md`) juga
  mengekspor per frame berurutan di thread utama sebelum `postMessage` ke UI -
  57 render berurutan adalah leher botol yang sama untuk varian "Unduh semua".
- Biaya sebenarnya bukan satu render: melainkan 57 round-trip berurutan ke
  main thread untuk pekerjaan yang independen antar frame (tiap frame
  di-render dari keadaannya sendiri; tidak ada yang menunggu hasil frame lain).

## Aturan

1. **Export 57 frame layar dalam chunk berbatas, bukan satu batch raksasa.**
   `CHUNK = 8` adalah angka AWAL: diputuskan uji live dari log ms/frame
   (lihat butir 4). Bila satu chunk gagal atau melambat nyata, turunkan ke 4;
   naikkan ke 16 hanya dengan bukti log. SATU `Promise.all` untuk 57 frame
   sekaligus DILARANG: 57 render bersamaan + 57 `Uint8Array` 720×1600
   tertahan di memori sandbox sekaligus, tanpa satu pun angka yang membenarkan.
2. **Satu `Promise.all` per chunk; tiap frame ber-try/catch sendiri.**
   Satu render gagal TIDAK BOLEH menolak seluruh batch dan menghilangkan
   7 render lain yang sudah jadi (pola yang sama dengan Efisiensi #13:
   tiap `wireOne` ber-try/catch sendiri). Frame gagal masuk daftar retry
   bernama: bukan dilewati diam-diam.
3. **Urutan hasil = urutan masukan, deterministik.** `Promise.all`
   mengembalikan hasil seurut daftar job, berapa pun urutan selesainya -
   properti yang sama dipakai Efisiensi #13 untuk WLOG. Urutan frame
   mengikuti urutan section (Alur 1 → 5); contact sheet dan urutan unduhan
   tidak berubah dari pola sekuensial #20.
4. **Setiap chunk mencatat waktu: menutup catatan terbuka #20.**
   `Date.now()` di sekeliling tiap chunk + ms per frame; log agregat:
   total ms, ms/frame rata-rata, frame terlambat (nama + ms), total byte.
   Run live PERTAMA yang memakai pola ini WAJIB membawa angka-angka itu -
   tanpa angka, chunk 8 tetap tebakan dan tidak boleh naik jadi kebiasaan.
5. **`createImage` tetap sinkron berurutan, sesudah batch selesai.**
   Ia butuh byte yang sudah ada; tidak ada yang dihemat dengan
   memparalelkan pemanggilannya. Yang diparalelkan hanya render
   (`exportAsync`); penempelan gambar ke kanvas tetap satu-per-satu.
6. **Export hanya sesudah build final.** Chunk export jalan sesudah
   `flows()` + states() + styles selesai: frame tidak boleh dimutasi di
   tengah render. Setting SELALU eksplisit `EXPORT_2X` (tanpa settings =
   PNG 1x, jebakan yang sudah ditutup #20).
7. **Fallback sekuensial tetap ada.** Bila run ber-chunk gagal dua kali,
   kembali ke pola sekuensial #20 per frame: daftar retry yang bernama
   adalah yang diekspor ulang, bukan seluruh 57 frame dari nol.

## Snippet: export ber-chunk + log waktu

```js
// Taruh di eksporter sekali-jalan (pola devstatus-test / export-pipeline),
// BUKAN di builder v9.7: dieksekusi di sesi build bersama Dany.
// Prasyarat: frames = 57 frame layar page 01_Flows, sudah final.
const EXPORT_2X = { format: 'PNG', suffix: '@2x', constraint: { type: 'SCALE', value: 2 } };
const EXPORT_CHUNK = 8; // ANGKA AWAL: diputuskan uji live dari log ms/frame (butir 4 aturan).

async function exportSatu(frame) {
  const t0 = Date.now();
  try {
    const bytes = await frame.exportAsync(EXPORT_2X);
    return { frame, ok: true, bytes, ms: Date.now() - t0 };
  } catch (e) {
    return { frame, ok: false, bytes: null, ms: Date.now() - t0, error: String(e && e.message || e) };
  }
}

async function exportChunk(frames) {
  // Promise.all menjaga urutan hasil = urutan frames (deterministik).
  // try/catch SUDAH di dalam exportSatu: satu gagal tidak menggugurkan batch.
  return await Promise.all(frames.map(exportSatu));
}

async function exportSemuaLayar(frames) {
  // CATATAN MEMORI (temuan roast 14): array `hasil` menahan byte SEMUA
  // frame sukses sampai fungsi selesai. Chunk membatasi jumlah render
  // yang berjalan serempak, BUKAN total byte yang tertahan. Untuk file
  // besar, tulis atau kirim byte tiap chunk sebelum lanjut ke chunk
  // berikutnya dan kosongkan referensinya; jangan mengutip pola ini
  // sebagai hemat memori tanpa perubahan itu.
  const hasil = [], gagal = [];
  let totalMs = 0, totalBytes = 0, terlambat = { nama: '', ms: 0 };
  for (let i = 0; i < frames.length; i += EXPORT_CHUNK) {
    const chunk = frames.slice(i, i + EXPORT_CHUNK);
    const t0 = Date.now();
    const out = await exportChunk(chunk);
    totalMs += Date.now() - t0;
    for (const r of out) {
      if (r.ok) {
        hasil.push(r);
        totalBytes += r.bytes.byteLength;
        if (r.ms > terlambat.ms) terlambat = { nama: r.frame.name, ms: r.ms };
      } else gagal.push(r.frame.name + ': ' + r.error);
    }
  }
  const n = hasil.length;
  return {
    hasil, gagal,
    ringkas: `EXPORT-PARALEL: ok ${n}/${frames.length}, gagal ${gagal.length}, ` +
      `total ${totalMs}ms, rata-rata ${n ? (totalMs / n).toFixed(1) : 0}ms/frame, ` +
      `terlambat ${terlambat.nama} ${terlambat.ms}ms, total ${(totalBytes / 1024).toFixed(0)}KB`,
  };
}
// Pemakaian: const r = await exportSemuaLayar(layarFrames);
// figma.notify(r.ringkas); // + tulis r.ringkas ke node EXPORT-LOG bila pola log-di-file dipakai.
```

## Snippet: contact sheet dari hasil chunk (pola contoh resmi #20)

```js
// Sesudah exportSemuaLayar selesai: tempel SATU-PER-SATU, berurutan.
// createImage sinkron: jangan masukkan ke Promise.all (aturan 5).
function tempelContactSheet(hasil, x0, y0) {
  let x = x0;
  for (const r of hasil) {
    const image = figma.createImage(r.bytes);
    const holder = figma.createFrame();
    holder.name = 'SHOT: ' + r.frame.name;
    holder.x = x; holder.y = y0;
    holder.resize(r.frame.width, r.frame.height);
    holder.fills = [{ type: 'IMAGE', imageHash: image.hash, scaleMode: 'FILL', scalingFactor: 1 }];
    x += r.frame.width + 24;
  }
}
```

## Snippet: varian untuk jalur unduh UI (#25)

```js
// Di thread utama eksporter UI: ganti loop sekuensial exportAsync per frame
// dengan exportSemuaLayar(layarFrames). postMessage ke UI TETAP satu-per-satu,
// berurutan, sesudah chunk selesai: byte menyeberang ke iframe satu file
// demi satu file, sesuai desain jembatan #25 (Uint8Array BOLEH menyeberang).
// for (const r of hasil) figma.ui.postMessage({ type: 'file', name: r.frame.name + '@2x.png', bytes: r.bytes });
```

## Batas keras (jangan dilanggar)

- `Promise.all` atas `exportAsync` adalah ANALOGI dari tips `loadFontAsync`
 : BUKAN tips resmi untuk method ini. Bila uji live menunjukkan chunk
  paralel LEBIH LAMBAT dari sekuensial (render Figma ternyata diserialkan
  di dalam), pola ini DICORET dan #20 sekuensial tetap kanonis; log
  ms/frame adalah hakimnya, bukan asumsi.
- Jangan satu `Promise.all` untuk 57 frame (aturan 1) dan jangan naikkan
  CHUNK tanpa bukti log (aturan 4).
- Video export (MP4/GIF/WebM) TIDAK masuk pola ini: satu frame top-level,
  encode sepanjang durasi animasi: jauh lebih berat dari satu render PNG
  statis; tetap satu-per-satu, sesuai batas #20.
- `setTextStyleIdAsync` tetap berurutan (cek ulang 29 Nov 2026, lihat
  sumber di atas): pola paralel run ini HANYA untuk `exportAsync`.
- Byte hasil export adalah render keadaan frame SAAT ITU: jangan pakai
  pola ini untuk frame yang masih akan diubah di fase yang sama.

## Kriteria TERBUKTI (uji live di sesi build)

- Satu run mengekspor 57/57 frame layar PNG @2x; hash per frame IDENTIK
  dengan run pembanding sekuensial #20 (bila satu hash berbeda, frame itu
  diselidiki dulu sebelum klaim TERBUKTI: render paralel tidak boleh
  mengubah isi gambar).
- Log `EXPORT-TIME` / notify membawa angka: total ms, ms/frame rata-rata,
  frame terlambat + ms-nya, total byte: catatan terbuka #20 ("biaya render
  per frame belum terukur") resmi TERTUTUP dengan angka.
- Ukuran chunk diputuskan dengan alasan tertulis dari log (8 dipertahankan,
  atau diubah ke 4/16 dengan bukti): bukan dipertahankan karena "sudah
  ditulis begitu".
- Run ke-2 memberi angka identik (57/57, 0 gagal); daftar retry kosong -
  atau bila ada yang gagal, namanya tercatat dan retry-nya berhasil.
- Jalur yang memakai pola ini (contact sheet #20 dan/atau unduh UI #25)
  menghasilkan file yang sama dengan jalur sekuensialnya.

## Dampak konkret (kenapa ini naik kelas)

- Build v9.8: pipeline export + varian "Unduh semua" (#25) berhenti membayar
  57 render berurutan: ekspor 57 screenshot store @2x dan contact sheet
  per alur jalan dalam chunk paralel berbatas, dengan urutan yang tetap
  deterministik dan kegagalan yang bernama (bukan hilang diam-diam).
- Verdict berikutnya: angka ms/frame pertama yang pernah tercatat untuk
  render frame SnugCall: chunk berikutnya dan keputusan "Unduh semua" vs
  tombol per file (#25) diputuskan dari angka, bukan dari rasa.
