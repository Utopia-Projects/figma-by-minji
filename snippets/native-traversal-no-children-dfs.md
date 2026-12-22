# Traversal native - jangan DFS manual lewat `children`

Efisiensi #20 (23 Des 2026, run cron REL B). Status: TERDOKUMENTASI.
Mengoreksi cara gather di Efisiensi #12 (verify-all) dan #13 (wire-all):
satu traversal bersama tetap benar, tetapi mesin traversal-nya diganti.

## Dasar resmi (dibaca langsung 23 Des 2026)

- Figma Plugin API, halaman `children`
  (https://developers.figma.com/docs/plugins/api/properties/nodes-children):
  membaca properti ini selalu mengembalikan array baru, dan halaman itu
  menyatakan eksplisit: "Do not recursively walk the entire document tree
  by repeatedly reading `children` (for example, a manual DFS/BFS over
  `node.children`). That pattern is often much slower in large files."
  Arahan resminya: `findAllWithCriteria` bila tipe node target diketahui,
  `findAll` bila butuh logika callback.
- Figma Plugin API, halaman `findAllWithCriteria`
  (https://developers.figma.com/docs/plugins/api/properties/nodes-findallwithcriteria):
  pencarian yang lebih cepat tetapi lebih terbatas dibanding `findAll`;
  kriteria yang didukung adalah `types`, `pluginData`, dan
  `sharedPluginData`. Hasil urutan back-to-front, pre-order, sama dengan
  `findAll`: parent sebelum anak, anak dalam urutan relatif yang sama
  dengan array `children`. Node tempat method dipanggil tidak ikut hasil.

## Pelanggaran yang ada di berkas sendiri (diukur 23 Des 2026)

Empat snippet yang menunggu eksekusi v9.8 masih memakai pola yang kini
dilarang dokumentasi resmi:

1. `verify-all-one-pass.md` (#12): `walk()` rekursif membaca
   `n.children` untuk tiap node di semua page. Tiap node kontainer
   membayar satu array baru, persis pola DFS manual di atas.
2. `wire-all-parallel.md` (#13): `collectLabels()` rekursif membaca
   `n.children` per frame layar untuk memanen label TEXT.
3. `number-variables-spacing-radius.md` (#31): `walk(root)` rekursif
   membaca `n.children` untuk binding spacing/radius.
4. `prototype-overlay-snugcall.md`: `dfs()` rekursif membaca
   `n.children` untuk mencari satu label TEXT per wire.

## Aturan

Pilih mesin traversal dari bentuk pertanyaannya, bukan dari kebiasaan:

| Pertanyaan | Mesin |
|---|---|
| Tipe target diketahui (TEXT, FRAME, INSTANCE) | `findAllWithCriteria({ types: [...] })`, satu panggilan per subtree |
| Butuh semua node, atau logika callback | `findAll(callback)`, satu panggilan per page/subtree |
| Satu node pertama yang cocok | `findOne(callback)` |
| Anak langsung saja (page ke section, z-order, indeks anak) | `children`, dibaca SEKALI ke konstanta lalu dipakai ulang |
| Seluruh pohon, rekursif | DILARANG lewat `children`; pakai baris 1 atau 2 |

`children` dangkal tetap sah dan memang satu-satunya cara membaca anak
langsung. Yang dilarang adalah rekursinya. Karena tiap bacaan membuat
array baru, bacaan berulang atas node yang sama dalam satu blok
(misalnya `parent.children.find(...)` lalu `parent.children.indexOf(...)`)
wajib ditampung ke satu konstanta dulu.

## Pengganti 1: gather verify-all (#12) tanpa mengubah denominator

Semantik lama dipertahankan persis: urutan pre-order yang sama, frame
layar tidak masuk bucket-nya sendiri, node log lama tetap dihapus
sebelum gather, `skipInvisibleInstanceChildren` tetap MATI. Yang
berubah hanya sumber daftar node dan cara atribusi frame/flow: bukan
lagi variabel `curFrame`/`curFlow` yang dibawa rekursi, melainkan
rantai `parent` dengan memo per id node, jadi tiap node diselesaikan
tepat sekali.

```js
// GATHER native - pengganti walk() rekursif di verify-all-one-pass.md.
// Prasyarat sama: log lama sudah dihapus SEBELUM blok ini.
const SCREEN = /^([SM]\d{2}[A-Z]?|Splash)\b/;
const framesByFlow = new Map(), nodesByFrame = new Map();
const reactions = [], idToNode = new Map(), allText = [];
let specsBoard = null;

const isScreen = (n) =>
  n.type === "FRAME" && SCREEN.test(n.name) &&
  n.parent && (n.parent.type === "SECTION" || n.parent.type === "PAGE");

// Atribusi bermemo: frame layar leluhur terdekat (ketat, bukan diri
// sendiri) dan nama section leluhur. Cache per id supaya rantai parent
// tidak dibayar ulang per node.
const attrCache = new Map();
const attrOf = (n) => {
  const hit = attrCache.get(n.id);
  if (hit) return hit;
  let frame = null, flow = null, p = n.parent;
  while (p) {
    if (!frame && isScreen(p)) frame = p;
    if (!flow && p.type === "SECTION") flow = p.name;
    if (frame && flow) break;
    p = p.parent;
  }
  const attr = { frame, flow };
  attrCache.set(n.id, attr);
  return attr;
};

for (const page of figma.root.children) { // dangkal: sah
  idToNode.set(page.id, page); // findAll tidak menyertakan node awal
  for (const n of page.findAll(() => true)) { // pre-order, sama seperti walk lama
    idToNode.set(n.id, n);
    if (n.type === "TEXT") allText.push(n);
    if (n.name && n.name.indexOf("SPECS") === 0) specsBoard = n;
    if ("reactions" in n && n.reactions.length)
      for (const r of n.reactions) reactions.push({ node: n, reaction: r });
    if (isScreen(n)) {
      const key = attrOf(n).flow || "LUAR-SECTION";
      if (!framesByFlow.has(key)) framesByFlow.set(key, []);
      framesByFlow.get(key).push(n);
      if (!nodesByFrame.has(n)) nodesByFrame.set(n, []);
    } else {
      const f = attrOf(n).frame;
      if (f) nodesByFrame.get(f).push(n);
    }
  }
}
```

Catatan urutan: frame layar selalu muncul sebelum descendant-nya
(pre-order resmi), jadi bucket-nya sudah ada saat descendant pertama
diproses. Bila suatu hari urutan itu berubah, `nodesByFrame.get(f)`
yang undefined adalah alarmnya, bukan diam-diam membuat bucket baru.

## Pengganti 2: panen label wiring (#13) satu panggilan TEXT

`collectLabels()` per frame diganti satu sapuan TEXT di page, lalu
tiap teks diatribusikan ke frame layar leluhurnya. First-match per
(frame, label) tetap berlaku karena urutan hasil pre-order sama
dengan DFS lama.

```js
const hostsByFrame = new Map(); // FrameNode -> Map<label, TEXT pertama>
for (const t of page.findAllWithCriteria({ types: ["TEXT"] })) {
  if (!WANTED.has(t.characters)) continue;
  const f = attrOf(t).frame; // memo yang sama dengan gather di atas
  if (!f) continue;
  if (!hostsByFrame.has(f)) hostsByFrame.set(f, new Map());
  const byLabel = hostsByFrame.get(f);
  if (!byLabel.has(t.characters)) byLabel.set(t.characters, t);
}
```

## Pengganti 3 dan 4

- Binding number variables (#31): `walk(root)` menjadi
  `for (const n of root.findAll(() => true))`, isi loop tidak berubah.
  `findAllWithCriteria` dengan daftar tipe TIDAK dipakai di sini:
  field yang bisa diikat variable hidup di banyak tipe node, dan
  daftar tipe yang kurang satu akan melewatkan node diam-diam.
- Pencarian satu label (prototype overlay): `dfs(fromNode)` menjadi
  `fromNode.findOne((n) => n.type === "TEXT" && n.characters === label)`.

## Cek statis sebelum run (tanpa membuka Figma)

```bash
# Rekursi children yang tersisa di snippet dan builder: hasil apa pun
# di luar bacaan dangkal anak langsung adalah pelanggaran aturan ini.
grep -rn "for (const c of n.children\|if (n.children)\|children.forEach(walk\|collectLabels\|const dfs" \
  figma-snippets/ ~/workspace/snugcall-figma/plugin/code.js
# Bacaan children berulang atas node yang sama dalam satu blok:
grep -rn "children\.\(find\|indexOf\|map\|length\)" figma-snippets/ | head -20
```

## Batas jujur

- Klaim resmi "ratusan kali lebih cepat" hanya berlaku bila
  `findAllWithCriteria` dipasangkan dengan
  `skipInvisibleInstanceChildren = true` di dokumen puluhan ribu node.
  Verify-all sengaja mematikan flag itu demi denominator baseline
  (#8, #12), jadi angka itu TIDAK diklaim di sini. Yang diklaim hanya:
  pola DFS `children` adalah pola yang dilarang dokumentasi, dan
  penggantinya adalah pola yang diarahkan dokumentasi.
- Dokumentasi tidak memberi angka biaya per bacaan `children` di file
  sebesar SnugCall (1005 teks). Kecepatan nyata baru terbukti dari log
  `gatherMs` di sesi build, bukan dari entri ini.
- Atribusi lewat rantai `parent` membayar bacaan properti per node;
  memo membatasinya jadi satu penyelesaian per node, tetapi kedalaman
  pohon yang ekstrem tetap membuat penyelesaian pertama per cabang
  lebih panjang. Di SnugCall kedalamannya dangkal (page, section,
  frame, kolom, anak).
- `findAll(() => true)` tetap mengunjungi semua node dan menjalankan
  callback per node. Bila suatu audit hanya butuh tipe tertentu,
  turunkan ke `findAllWithCriteria` daripada mempertahankan callback
  yang selalu true.

## Kriteria TERBUKTI

Sesi build v9.8 bersama Dany: verify-all dengan gather native
mereproduksi semua baseline #12 tanpa satu angka berubah (styles
44/1005/1003/0/2/0, CTA 57/150/0, wiring 25, dumpcheck 3 cek, SPECS
luber 0, run ke-2 identik), wiring tetap 25 reaksi dengan WLOG
identik, dan log mencatat `gatherMs` supaya biaya traversal terlihat
angkanya. Cek statis di atas bersih dari rekursi `children` di empat
snippet yang disebut.
