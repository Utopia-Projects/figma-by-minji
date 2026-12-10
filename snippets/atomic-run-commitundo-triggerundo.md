# Run plugin atomik — checkpoint di awal + rollback otomatis bila gagal

Status: TERDOKUMENTASI 10 Nov 2026 (run cron REL B — Efisiensi Eksekusi).
Naik TERBUKTI bila uji live di sesi build bersama Dany lolos (kriteria di
bawah). Nol kuota MCP dipakai — web + dokumentasi resmi saja.

## Masalah yang dipecahkan (terukur, dari log eksekusi terakhir)

Dua insiden di `figma-execution-2026-11-02.md` punya akar yang sama: **run
plugin yang gagal di tengah meninggalkan file dalam keadaan setengah-jadi**,
dan tidak ada cara terjamin untuk mengembalikannya selain diagnosis + rebuild
ulang.

- **v7, run pertama (2 Nov):** mati diam-diam sesudah S00 — "in set_y: This
  property cannot be overridden in an instance: relative-transform". File
  tertinggal setengah terbangun; pemulihannya butuh plugin diagnostik
  ber-log ke node teks (DIAG-LOG) + diagnosis + desain ulang v7.1 + satu
  run rebuild penuh. Biaya = satu siklus rebuild ekstra + satu sesi
  diagnosis, untuk satu baris penyebab yang sebenarnya sudah ketahuan dari
  errornya.
- **Jalur B v2 (3 Nov, benchmark):** gagal karena font belum termuat —
  tapi "gagal secara patuh gerbang: notify jelas, frame parsial dibersihkan,
  plugin menutup sendiri". Itu preseden terdekat pola ini — hanya saja
  pembersihan parsialnya ditulis tangan per plugin. `triggerUndo()` mengganti
  bersih-bersih tulisan tangan itu dengan satu panggilan API.
- **Yang SUDAH terbukti di file:** perilaku default plugin — satu run
  selesai = satu langkah undo. Insiden v5 (2 Nov): cleanup prefix "FLOW"
  menghapus FLOW MAP Athena; **satu Cmd+Z memulihkan utuh**. Jadi
  pemulihan-satu-langkah sudah terbukti untuk run yang SELESAI. Yang belum
  ada: (a) jaminan yang sama untuk run yang GAGAL di tengah, dan
  (b) pemulihan per-fase — hari ini, membatalkan wiring yang salah berarti
  membatalkan seluruh rebuild (v7.2 → v7.3 membuktikannya: perbaikan wiring
  butuh run ulang penuh, bukan satu undo).

Aturan baru: **setiap plugin Minji yang MENULIS memasang checkpoint di awal
dan memutar balik sendiri bila gagal** — run yang gagal meninggalkan file
persis seperti sebelum run, tanpa plugin diagnostik.

## Sumber resmi (URL dicatat, bukan karangan)

- `figma.commitUndo(): void` — "Commits actions to undo history. This does
  not trigger an undo. By default, plugin actions are not committed to undo
  history. Call `figma.commitUndo()` so that triggered undos can revert a
  subset of plugin actions." Contoh resmi: tanpa commitUndo, satu undo
  membatalkan KEDUA bentuk (rect + ellipse); dengan `commitUndo()` di
  antaranya, satu undo hanya membatalkan ellipse.
  https://developers.figma.com/docs/plugins/api/properties/figma-commitundo/
- `figma.triggerUndo(): void` — "Triggers an undo action. Reverts to the
  last `commitUndo()` state." Tercantum di halaman `figma` global, bagian
  General, bersebelahan dengan `commitUndo()`.
  https://developers.figma.com/docs/plugins/api/figma/
- Riwayat API: keduanya ditambahkan di Version 1, Update 21 (22 Mar 2021) —
  "Added `commitUndo` to commit new undo states to undo history. This does
  not trigger an undo. Added `triggerUndo` to trigger an undo action. This
  reverts to the last state in undo history."
  https://developers.figma.com/docs/plugins/updates/2021/03/22/version-1-update-21/
- Peringatan [komunitas] (Figxel, dokumentasi tool `figma_undo_step`):
  undo kembali ke checkpoint terakhir yang di-commit plugin — perubahan
  manual yang dibuat tangan SEJAK checkpoint itu ikut hilang. Karena itu
  rollback otomatis hanya aman bila tidak ada edit manual yang menyela di
  tengah run.
  https://glama.ai/mcp/servers/AvYour/figxel-mcp/tools/figma_undo_step

## Semantik persis (yang dijamin dokumentasi — jangan dilebihkan)

1. Run yang selesai (`closePlugin()`) = SATU langkah undo secara default.
   Satu Cmd+Z membatalkan seluruh run. Ini sudah terbukti di file (v5).
2. `commitUndo()` MEMBELAH run menjadi beberapa langkah undo — satu per
   segmen antar checkpoint. Inilah yang memungkinkan undo bedah per fase.
3. `triggerUndo()` kembali ke status `commitUndo()` TERAKHIR — satu langkah
   ke belakang, bukan ke awal run bila ada checkpoint di tengah.
4. Yang TIDAK dijamin dokumentasi: apakah pemanggilan `triggerUndo()`
   berulang mundur satu checkpoint tiap kali. Bentuk loop itu KANDIDAT
   (lihat Varian 2) sampai dibuktikan live.

## Snippet — Varian 1 (TERDOKUMENTASI, pakai sekarang)

Satu checkpoint awal + satu `triggerUndo()` di catch. Sepenuhnya tercakup
dokumentasi resmi — tidak ada perilaku yang diasumsikan.

```js
// ATOMIC-RUN — pola checkpoint + rollback otomatis (Plugin API resmi)
// Dipakai di SEMUA plugin Minji yang MENULIS (builder, patcher, fixer).
// Plugin baca-saja (audit/dump/probe) DILARANG memanggil commitUndo/triggerUndo:
// mereka tidak mengubah apa pun, jadi tidak ada yang perlu dipulihkan.

async function main() {
  // 1) SEMUA baca/validasi dulu (font, node target, hitungan) — SEBELUM checkpoint.
  //    Validasi yang gagal di sini tidak meninggalkan apa pun di file.
  // 2) Checkpoint awal = titik pulih pra-run. Panggil SEBELUM mutasi pertama.
  figma.commitUndo(); // Commits actions to undo history. Tidak memicu undo.

  try {
    // ... fase-fase tulis: cleanup prefix sendiri, build, wiring, specs ...
    figma.closePlugin("OK ...");
  } catch (e) {
    figma.notify("GAGAL: " + (e && e.message ? e.message : e) + " — file dikembalikan ke keadaan pra-run.", { timeout: 10000 });
    figma.triggerUndo(); // Reverts to the last commitUndo() state = pra-run.
    figma.closePlugin("Gagal — rollback ke pra-run.");
  }
}
```

## Snippet — Varian 2 (KANDIDAT, jangan dipakai sebelum uji live)

Checkpoint antar-fase + rollback berhitung. Nilai tambah: sesudah run SUKSES,
satu Cmd+Z manual hanya membatalkan fase TERAKHIR (mis. wiring), bukan
seluruh rebuild — persis celah v7.2 → v7.3.

```js
// VARIANT 2 — [KANDIDAT, BELUM TERUJI]
// checkpoint() dipanggil sesudah tiap fase selesai (cleanup → build → wire → specs).
// Di catch, rollback penuh = triggerUndo sekali per checkpoint yang sudah diambil.
let checkpoints = 0;
function checkpoint() { figma.commitUndo(); checkpoints++; }

// ... di main(): checkpoint() di awal, lalu checkpoint() sesudah tiap fase ...
// ... di catch: for (let i = 0; i < checkpoints; i++) figma.triggerUndo();

// BATAS: dokumentasi hanya menjamin SATU triggerUndo kembali ke commitUndo
// terakhir. Apakah pemanggilan berulang mundur satu checkpoint tiap kali
// BELUM dibuktikan live. Sampai uji live lolos, builder pakai Varian 1 saja
// (satu checkpoint awal) — Varian 2 tidak boleh masuk builder v9.8.
```

## Batas keras (dicatat bersama aturannya, bukan sesudahnya)

1. **Jangan auto-rollback bila ada edit manual yang menyela.** `triggerUndo()`
   ikut membatalkan perubahan tangan Dany sejak checkpoint terakhir
   (peringatan [komunitas] di atas). Run Minji selama ini sekali-jalan tanpa
   edit tangan di tengah — pola ini hanya sah selama itu tetap benar.
2. **Plugin baca-saja dilarang memanggil keduanya.** Audit/dump/probe tidak
   mengubah file; checkpoint di sana hanya mengotori riwayat undo.
3. **Run yang selesai tetap satu langkah undo** bila tidak ada checkpoint
   antar-fase — Varian 1 tidak mengubah perilaku itu; nilainya hanya di
   run yang GAGAL.
4. **Bukan obat untuk insiden di luar run plugin.** Duplikasi halaman
   3 Nov 2026 (pelaku tak teridentifikasi, di luar run Minji) dan
   idempotensi devStatus 9 Nov yang tak terbaca (sesi computer-use mati,
   bukan file rusak) TIDAK diselesaikan pola ini — jangan diklaim.
5. **Varian 2 dilarang masuk builder** sebelum loop `triggerUndo` berulang
   dibuktikan live.

## Verifikasi di sesi build berikutnya (termurah dulu)

1. Uji Varian 1 dengan plugin sekali-jalan yang SENGAJA melempar sesudah
   membuat beberapa node: file harus kembali persis ke keadaan pra-run
   (hitungan frame sama, nol node sisa, toast error terbaca) — tanpa plugin
   diagnostik tambahan. Bila file tidak kembali utuh, pola ini GAGAL dan
   tidak masuk builder.
2. Uji Varian 2 (terpisah): run sukses ber-checkpoint antar-fase, lalu satu
   Cmd+Z manual — hanya fase terakhir yang batal, fase sebelumnya utuh.
   Lalu uji loop rollback di catch. Kedua-duanya lulus = Varian 2 naik
   TERDOKUMENTASI-penuh; satu saja gagal = Varian 2 tetap kandidat.
3. Sesudah 1–2 lulus, status naik TERBUKTI di playbook + inventaris, dan
   pola ini ditanam ke builder berikutnya (v9.8) sebagai pembungkus
   `main()`.
