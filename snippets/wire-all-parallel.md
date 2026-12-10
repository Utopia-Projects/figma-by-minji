# Wiring paralel — satu walk label + satu `Promise.all` untuk 25 reaksi

## Masalah yang diukur (dari `code.js` v9.7, dibaca 25 Nov 2026)

Fase wiring di builder hari ini membayar tiga biaya per rebuild, semuanya
berurutan:

1. **25× `await setReactionsAsync` berurutan** — `code.js` baris ~1419–1422:
   `for (const [a, label, b] of WIRES) await wire(...)` (23 entri WIRES) +
   2 `await wire(...)` ekstra (S04 Practice Done → S06; S16 → S16 Restore found).
   Tiap `setReactionsAsync` adalah panggilan async (round-trip ke main thread);
   25 panggilan independen dieksekusi satu-satu.
2. **25× DFS pencari label** — tiap `wire()` menjalankan `dfs(fromNode)` rekursif
   ke seluruh subtree frame asal sampai teks berlabel ketemu. S11 sendiri punya
   69 anak langsung (audit v7); S06 punya kolom 16 anak. Label yang sama dicari
   ulang dari nol di tiap wire.
3. ~50× `findNode`/`findNode`+`findState` (2 per wire) — ini pemindaian
   `page.children` yang sinkron dan murah (5 section), jadi DIBIARKAN apa adanya;
   bukan round-trip, bukan biaya yang dikejar.

## Dasar resmi

- `setReactionsAsync(reactions: Array<Reaction>): Promise<void>` — dokumentasi
  resmi Plugin API, halaman `reactions` (ReactionMixin di typings resmi):
  https://developers.figma.com/docs/plugins/api/properties/nodes-reactions/
- Prinsip batching: dokumentasi `loadFontAsync` memberkati `Promise.all` untuk
  panggilan independen ("to load multiple fonts at the same time, you may find
  `Promise.all` helpful") — dikutip di Efisiensi #10. Diterapkan ke
  `setReactionsAsync` DI SINI BERDASARKAN ANALOGI, bukan tips resmi Figma untuk
  method ini — sama seperti `Promise.all` atas `getMainComponentAsync` di
  Efisiensi #12. Yang resmi: method-nya mengembalikan Promise; yang analogi:
  memparalelkannya.
- `Promise.all` mengembalikan hasil DALAM URUTAN input (semantik bahasa) — jadi
  WLOG tetap deterministik tanpa sort, selama jobs disusun dalam urutan WIRES.

## Aturan

- SEMUA `setReactionsAsync` yang target host-nya berbeda-beda dijalankan dalam
  SATU `Promise.all`. Pencarian label diganti satu walk koleksi atas page 01
  yang membangun peta `(frame, label) -> host`.
- Tiap `wireOne` WAJIB try/catch sendiri (sudah begitu di `wire()` lama —
  catch menulis ke WLOG). Tanpa itu, satu gagal menolak seluruh `Promise.all`
  dan 24 reaksi lain ikut hilang.
- Kunci peta = pasangan (frame, label), BUKAN label saja — "Lanjut" ada di S00
  DAN di S04 Practice Done; first-match dalam urutan dokumen = semantik `dfs`
  lama.
- Kenaikan ke instance induk (`host.parent.type === "INSTANCE"`) tetap per wire,
  sinkron, murah.

## Snippet (pengganti blok wiring di `code.js`, WIRES tidak berubah)

```js
// --- wiring paralel: satu walk label + satu Promise.all (Efisiensi #13) ---
const WANTED = new Set(WIRES.map((w) => w[1]));
WANTED.add("Pratinjau: pembelian ditemukan"); // wire ekstra S16 (bukan di WIRES)
// "Lanjut" sudah ada di Set lewat WIRES (S00) — dipakai juga wire ekstra S04 Done.
const hostsByFrame = new Map(); // FrameNode -> Map<label, TEXT node pertama>
const collectLabels = (n, byLabel) => {
  if (n.type === "TEXT" && WANTED.has(n.characters) && !byLabel.has(n.characters)) byLabel.set(n.characters, n);
  if (n.children) for (const c of n.children) collectLabels(c, byLabel);
};
for (const n of page.children) {
  const frames = n.type === "SECTION" ? n.children : [n];
  for (const f of frames) {
    if (f.type !== "FRAME") continue;
    const byLabel = new Map();
    collectLabels(f, byLabel);
    hostsByFrame.set(f, byLabel);
  }
}
const wireOne = async (fromNode, label, toNode, idx) => {
  const fail = (line) => ({ idx, line });
  if (!fromNode || !toNode) return fail("SKIP no-node: " + label);
  const byLabel = hostsByFrame.get(fromNode);
  const host0 = byLabel ? byLabel.get(label) : undefined;
  if (!host0) return fail("MISS label: " + fromNode.name + " :: " + label);
  let host = host0;
  if (host.parent && host.parent.type === "INSTANCE") host = host.parent;
  try {
    await host.setReactionsAsync([{ trigger: { type: "ON_CLICK" }, actions: [{ type: "NODE", destinationId: toNode.id, navigation: "NAVIGATE", transition: { type: "DISSOLVE", duration: 0.25, easing: { type: "EASE_OUT" } }, preserveScrollPosition: false }] }]);
    return { idx, line: "OK " + fromNode.name + " :: " + label, ok: true };
  } catch (e) { return fail("FAIL " + fromNode.name + " :: " + label + " -> " + e.message); }
};
const jobs = [
  ...WIRES.map(([a, label, b], i) => wireOne(findNode(a), label, findNode(b), i)),
  wireOne(findState("S04 / State — Practice Done"), "Lanjut", findNode("S06"), 23),
  wireOne(findNode("S16"), "Pratinjau: pembelian ditemukan", findState("S16 / State — Restore found"), 24),
];
const results = await Promise.all(jobs); // urutan hasil = urutan jobs (jaminan Promise.all)
WIRED = results.filter((r) => r.ok).length;
WLOG.push(...results.map((r) => r.line));
```

Sesudah blok ini, `page.flowStartingPoints = [...]` tetap seperti semula
(sinkron, sesudah wiring).

## Yang berubah / yang tidak

- Berubah: 25 round-trip berurutan -> 1 batch paralel; 25 DFS label -> 1 walk
  koleksi. `wire()` lama dihapus; `WIRES`, reaksi (ON_CLICK + NODE + DISSOLVE
  0.25 EASE_OUT), dan `flowStartingPoints` tidak berubah.
- Tidak berubah: `findNode`/`findState` (sync, murah); semantik first-match
  label; isi WLOG (urutan WIRES dipertahankan — `Promise.all` menjaga urutan
  hasil); WIRED tetap dihitung dari hasil, bukan dari asumsi.

## Batas keras

1. `Promise.all` HANYA untuk panggilan independen ke node berbeda. JANGAN
   diperluas ke setter berurutan tanpa panduan resmi — `setTextStyleIdAsync`
   tetap berurutan (Efisiensi #10). `setReactionsAsync` di sini dilabeli
   penerapan prinsip batching #10/#12, bukan tips resmi Figma untuk method ini.
2. Tiap `wireOne` WAJIB try/catch sendiri. Satu reaksi gagal tidak boleh
   menggugurkan 24 lainnya.
3. Pola ini mengasumsikan tiap host unik per wire. Bila dua wire menarget host
   YANG SAMA (dua label dalam satu instance yang sama), `setReactionsAsync`
   terakhir menang dan urutan jadi tak tentu — di 25 wire ini tidak terjadi
   (tiap label hidup di node/instance sendiri); bila WIRES bertambah, cek dulu
   keunikan host sebelum memakai pola ini.
4. Bukan obat kegagalan di luar wiring: frame tujuan tidak ketemu tetap SKIP
   tercatat; `flowStartingPoints` tetap dipasang sinkron sesudahnya.
5. `WANTED` harus memuat SEMUA label wire, termasuk dua wire ekstra di luar
   WIRES — label yang lupa dimasukkan = MISS palsu di semua wire yang
   memakainya.

## Kriteria TERBUKTI

Uji live di sesi build bersama Dany: rebuild penuh v9.8 dengan wiring paralel
memberi probe wiring total 25 (daftar S11/S14/S17 sama) + WIRE-LOG identik
(diff) dengan log terakhir + run ke-2 identik; nol perubahan visual (wiring
tidak menyentuh geometri).
