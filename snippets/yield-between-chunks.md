# Yield antar-chunk - plugin panjang tetap bisa di-Cancel

Status: TERDOKUMENTASI 15 Des 2026 (run cron REL B, Efisiensi #18). Belum dieksekusi di file; pembuktian menunggu sesi build bersama Dany. Nol kuota MCP.

## Masalah terukur (log eksekusi + arah efisiensi sendiri)

1. Insiden tercatat: instance plugin yang menggantung harus di-Cancel dari bar "Running" sebelum run berikutnya mau jalan (`figma-execution-2026-11-02.md`), dan playbook Efisiensi #6 mencatat "plugin menggantung harus Cancel" sebagai pelajaran. Cancel hanya berguna bila tombolnya bisa diklik.
2. Efisiensi #15 dan #17 sengaja menghapus `await` per node (assignment style sinkron, pass akhir satu traversal). Itu benar untuk kecepatan, tapi akibat sampingnya: blok sinkron terpanjang dalam satu run makin panjang. Rebuild penuh menyentuh 57 frame dan sekitar 1005 node teks; selama blok sinkron itu berjalan, editor tidak memproses klik apa pun, termasuk Cancel.
3. Sampai hari ini tidak ada satu pun `setTimeout` yield di builder atau skrip audit (grep 15 Des 2026: hanya poster Lottie dan plugin UI yang memakai `setTimeout`, bukan untuk yield), dan tidak ada angka ms per fase di log builder. Jadi lama blok sinkron terpanjang belum pernah terukur.

## Dasar resmi

Figma Developer Docs, "Frozen Plugins" (dibaca langsung 15 Des 2026): https://developers.figma.com/docs/plugins/frozen-plugins/

- Plugin berjalan di JavaScript main thread; Figma tidak bisa mencegah plugin membekukan UI.
- Cara terbaik menjaga UI responsif: pecah kerja jadi chunk, kerjakan sedikit saja (jumlah node tetap, atau beberapa milidetik), lalu yield ke main thread sebelum lanjut. Yield itu yang membuat browser sempat memproses event, misalnya klik tombol Cancel.
- Pola tipikalnya `setTimeout(() => { ...sisa komputasi... }, 1)`, bisa digabung dengan Promise dan async/await.
- Bila loop tak berujung yang membekukan editor, tombol Cancel tidak bisa diklik dan tab harus ditutup-dibuka. Itu persis risiko blok sinkron panjang: run yang salah tidak bisa dihentikan dari dalam.
- WebWorker disebut untuk komputasi berat, tapi tidak punya akses ke `figma` global atau node, jadi tidak berlaku untuk builder yang menyentuh dokumen terus-menerus. Spinner CSS hanya kosmetik. Keduanya tidak diadopsi.

## Aturan

1. **Yield hanya di batas yang aman dilanjutkan**: antar-fase builder (sesudah satu fase selesai utuh), antar-frame (satu frame selesai digambar), atau di loop baca-saja (gather verify-all, audit). Jangan yield di tengah menggambar satu frame atau di tengah mutasi yang keadaannya belum konsisten.
2. **Anggaran waktu, bukan hitungan node tetap**: periksa jam tiap 64 iterasi (pemeriksaan sinkron murah), yield hanya bila irisan sinkron sudah melewati anggaran. Anggaran awal 8 ms adalah angka mulai untuk diukur, bukan angka keramat; yang diputuskan dari log adalah anggaran finalnya.
3. **Pemeriksaan tidak boleh jadi biaya baru**: jangan `await` helper async di tiap node. Pola di bawah memeriksa secara sinkron dan hanya membuat Promise saat benar-benar yield.
4. **Ukur, jangan klaim**: catat `yields`, `maxSliceMs`, dan ms per fase ke log run. Tanpa tiga angka itu, aturan ini tidak bisa naik TERBUKTI.
5. **Yield bukan percepatan**: total waktu run boleh naik sedikit. Yang dibeli adalah Cancel yang bisa diklik dan progres yang terlihat, bukan milidetik.

## Snippet

```js
// Yield antar-chunk (Efisiensi #18). Anggaran awal 8 ms, diputuskan ulang dari log.
const YIELD_BUDGET_MS = 8;

function makeYielder(budgetMs) {
  let sliceStart = Date.now();
  let yields = 0;
  let maxSliceMs = 0;
  return {
    // Panggil tiap 64 iterasi di loop panjang, atau sekali di batas fase/frame
    // dengan force=true. Mengembalikan Promise hanya saat benar-benar yield,
    // null bila belum waktunya, jadi pemanggil wajib: const p = y.maybe(); if (p) await p;
    maybe(force) {
      const slice = Date.now() - sliceStart;
      if (!force && slice < budgetMs) return null;
      if (slice > maxSliceMs) maxSliceMs = slice;
      yields++;
      return new Promise(resolve => setTimeout(() => {
        sliceStart = Date.now();
        resolve();
      }, 1));
    },
    stats() { return { yields, maxSliceMs }; }
  };
}

// Pemakaian 1: loop baca-saja atau apply atas daftar pasangan terkumpul (#17).
async function applyWithYield(pairs, applyOne) {
  const y = makeYielder(YIELD_BUDGET_MS);
  for (let i = 0; i < pairs.length; i++) {
    applyOne(pairs[i]);
    if ((i & 63) === 63) { const p = y.maybe(false); if (p) await p; }
  }
  return y.stats();
}

// Pemakaian 2: batas fase builder. Satu yield paksa antar-fase, plus ms per fase.
async function runPhases(phases) {
  const y = makeYielder(YIELD_BUDGET_MS);
  const phaseMs = {};
  for (const [name, fn] of phases) {
    const t0 = Date.now();
    await fn();
    phaseMs[name] = Date.now() - t0;
    const p = y.maybe(true); if (p) await p;
  }
  return { phaseMs, ...y.stats() };
}
```

Catatan pemakaian: `applyOne` di pemakaian 1 adalah assignment sinkron Efisiensi #15 (`n.textStyleId = st.id`), jadi yield menggantikan jeda yang dulu tidak sengaja diberikan oleh `await setTextStyleIdAsync` per node, tapi hanya sesering anggaran, bukan 1003 kali. Di verify-all, gather satu traversal (Efisiensi #12) adalah loop baca-saja terpanjang dan kandidat pertama.

## Batas keras

1. **Yield membuka jendela edit manual.** Selama yield, Dany bisa mengklik dan mengubah file. Bila run kemudian gagal dan `triggerUndo()` (Efisiensi #9) dipanggil, edit manual sejak checkpoint ikut terbatalkan. Karena itu yield di builder yang menulis hanya di batas fase/frame, dan selama run berjalan tangan Dany lepas dari kanvas. Di plugin baca-saja batas ini tidak berlaku.
2. **Perilaku Cancel belum terbukti.** Dokumentasi resmi hanya menjanjikan klik Cancel bisa diproses sesudah yield. Apakah Cancel menjalankan catch, `closePlugin`, atau meninggalkan file setengah-jadi, belum teruji. Jangan klaim rollback otomatis dari Cancel sebelum uji live di bawah.
3. **Jangan yield di loop pendek.** Run yang selesai di bawah satu anggaran tidak membayar apa pun selain pemeriksaan jam tiap 64 iterasi; memaksa yield di sana hanya menambah jeda.
4. **Jangan ganti chunk export dengan yield.** Export paralel ber-chunk (Efisiensi #14) sudah async dan berurutan hasilnya; yield tidak ditambahkan ke sana.
5. **Anggaran bukan janji responsivitas.** Satu operasi sinkron tunggal yang lama (misalnya satu `findAllWithCriteria` atas dokumen besar) tidak bisa dipecah oleh pola ini. Bila `maxSliceMs` tetap besar padahal yields banyak, masalahnya di operasi tunggal itu, bukan di anggaran.

## Kriteria naik TERBUKTI

Uji live di sesi build bersama Dany, pada rebuild penuh berikutnya:

1. Log run memuat `phaseMs` per fase, `yields`, dan `maxSliceMs`; `maxSliceMs` turun ke sekitar anggaran sesudah yield dipasang, dibanding run tanpa yield pada builder yang sama.
2. Audit sesudah rebuild identik baseline: styles 44/1005/1003, wiring 25, CTA 150/0, dumpcheck lolos. Yield tidak mengubah hasil, hanya jadwalnya.
3. Uji Cancel disengaja di tengah run pada salinan file atau sesudah checkpoint: klik Cancel benar-benar terproses (bukan tab ditutup), dan keadaan file sesudahnya dicatat apa adanya, termasuk apakah catch berjalan. Hasil uji ini yang memutuskan apakah batas keras #2 bisa dilonggarkan.
4. Total waktu run tercatat sebelum dan sesudah; bila yield menaikkan total secara berarti tanpa manfaat Cancel yang terbukti, anggaran dinaikkan atau pola ini dicoret untuk builder dan dipertahankan hanya untuk plugin baca-saja.
