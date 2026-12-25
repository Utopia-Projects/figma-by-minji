# Prototype conditional - gerbang kesiapan S06 dari SET_VARIABLE + CONDITIONAL (REL A, 26 Des 2026)

Status: TERDOKUMENTASI. Eksekusi + pembuktian menunggu sesi build bersama Dany.
Nol kuota MCP. Run riset ini tidak menyentuh file Figma apa pun.

## Celah yang ditutup

Wiring prototipe SnugCall hari ini murni linear: `wire()` di
`plugin/code.js` hanya menulis satu aksi `NODE`/`NAVIGATE` per trigger
(23 WIRES + 2 ekstra = 25 reaksi), ditambah rencana OVERLAY/CLOSE (#29).
Tidak ada keadaan yang diingat antar-layar, jadi prototipe berbohong di
titik paling penting produk: S06 "Siapkan pelindung" selalu melompat ke
S07 armed, bahkan bila izin overlay belum pernah diberikan. Di produk
nyata kesiapan itu gerbang (ReadinessCard `good` hanya untuk kind
ready|active, SOURCE-FACTS-V2), di prototipe semua jalan selalu terbuka.
`grep SET_VARIABLE|CONDITIONAL plugin/code.js` = 0, dan inventaris nol
menyebut keduanya.

Kapasitas ini memberi prototipe ingatan + cabang: satu boolean keadaan,
satu penulis, satu gerbang if/else. Bukan simulasi penuh - tahan 2 detik
dan kedaluwarsa armed 60 detik tetap tidak bisa disimulasikan aksi ini
(tidak ada timer di ekspresi), dan snippet ini tidak mengklaimnya.

## API resmi (persis dokumentasi, dibaca 26 Des 2026)

Dari halaman `Action` Plugin API Figma:

- Set variable: `{ type: 'SET_VARIABLE', variableId: string | null,
  variableValue?: VariableData }`. Nilai boleh boolean, float, string,
  color, easing, timing, variable lain, atau ekspresi.
- Conditional: `{ type: 'CONDITIONAL', conditionalBlocks:
  ConditionalBlock[] }` dengan `ConditionalBlock = { condition?:
  VariableData, actions: Action[] }`. Blok if membawa `condition`; blok
  else adalah blok TANPA `condition` (persis contoh resmi). Else boleh
  dikosongkan/dihilangkan.
- `VariableData = { type?: VariableDataType, resolvedType?:
  VariableResolvedDataType, value?: ... }`. `VariableDataType` termasuk
  `'BOOLEAN' | 'FLOAT' | 'STRING' | 'VARIABLE_ALIAS' | 'COLOR' |
  'EXPRESSION' | 'EASING' | 'TIMING'`; `resolvedType` salah satu
  `'BOOLEAN' | 'COLOR' | 'EASING' | 'FLOAT' | 'STRING' | 'TIMING'`.
- Alias variable di dalam ekspresi berbentuk bersarang:
  `{ resolvedType: 'BOOLEAN', type: 'VARIABLE_ALIAS', value:
  { type: 'VARIABLE_ALIAS', id: variableId } }` (pola contoh resmi
  string dan number, diterapkan ke boolean).
- `Expression = { expressionFunction: ExpressionFunction,
  expressionArguments: VariableData[] }`, rekursif. `ExpressionFunction`
  termasuk `ADDITION`, `SUBTRACTION`, `MULTIPLICATION`, `DIVISION`,
  `EQUALS`, `NOT_EQUAL`, `LESS_THAN`, `LESS_THAN_OR_EQUAL`,
  `GREATER_THAN`, `GREATER_THAN_OR_EQUAL`, `AND`, `OR`, `VAR_MODE_LOOKUP`,
  `NEGATE`, `NOT`.
- `SET_VARIABLE_MODE` ada juga (`variableCollectionId` +
  `variableModeId`, mengganti mode di level page) - TIDAK dipakai di
  sini: koleksi token SnugCall baru satu mode di Starter (#12), jadi
  tidak ada mode untuk diganti. Dicatat supaya tidak dicampur ke gerbang
  ini.

Dari Help Center ("Use variables in prototypes", "Multiple actions and
conditionals", "Use expressions in prototypes", "Prototype actions"):

- Nilai Set variable wajib cocok tipe variable-nya (boolean diisi
  `true`/`false`).
- Banyak aksi boleh ditumpuk di satu trigger, tanpa batas jumlah, dan
  **urutan adalah semantik**: aksi jalan dari atas ke bawah. Contoh resmi:
  Set `numberVar` ke 2 LALU Conditional `numberVar == 2` menavigasi;
  urutan dibalik, conditional membaca nilai lama dan tidak terjadi
  apa-apa. Penulis wajib di atas pembaca.
- Kondisi adalah ekspresi boolean (harus resolve ke true/false);
  operator UI `==`, `!=`, `and`, `or`, `>`, `<`, `>=`, `<=`, negasi
  `!`/`not`. Ekspresi tidak valid digaris merah di UI - dari plugin
  tidak ada garis merah, jadi baca-balik + uji Present adalah satu-
  satunya penjaga.
- Boolean variable juga bisa mengikat visibilitas layer dan string
  variable mengikat isi teks - tidak dipakai gerbang ini (frame state
  sudah ada), dicatat sebagai pintu berikutnya, bukan bagian snippet.

## Batas plan - jujur, belum terverifikasi di file kita

Ketiga halaman Help Center yang dibaca 26 Des 2026 hanya menyatakan
"Requires edit access to the file", tanpa daftar plan. Sumber komunitas
[komunitas] (justfigma.com, learnfigmanow) menyatakan Set variable dan
Conditional butuh plan Professional/Education ke atas dan di Starter
hanya bisa diikuti, tidak dijalankan. File SnugCall di Starter.

Preseden #21 berlaku penuh: `devStatus` terbukti tertulis DAN terlihat di
file Starter yang sama melawan dugaan komunitas. Jadi ada dua pertanyaan
uji live yang terpisah, jangan dicampur: (a) apakah plugin boleh menulis
aksi ini dan baca-baliknya utuh; (b) apakah Present menjalankannya di
Starter. Lolos (a) tapi gagal (b) berarti kapasitas ini TERDOKUMENTASI
terkunci-plan seperti mode Light (#12) - kode gerbang tetap disimpan di
balik flag, bukan dibuang, dan bukan pula diklaim jalan.

Perilaku reset juga belum dinyatakan halaman yang dibaca: apakah nilai
variable kembali ke default tiap sesi Present dimulai, atau bertahan.
Snippet tidak mengklaim salah satunya; uji live mencatatnya, karena
gerbang yang mengingat izin dari sesi kemarin akan terlihat "selalu
lolos" dan menyembunyikan cabang S02.

## Rancangan gerbang (satu boolean, satu penulis, satu cabang)

Koleksi terpisah "SnugCall Prototype State", satu variable BOOLEAN
`proto/permissionGranted`, default `false`.

Kenapa terpisah dari "SnugCall Tokens": `setupVariables()` MENGHAPUS dan
membuat ulang koleksi token tiap rebuild. Variable keadaan yang tinggal
di sana akan lahir dengan id baru tiap build dan memutus `variableId` di
reaksi yang sudah terpasang. Koleksi keadaan dibuat sekali dan dipakai
ulang by name; jangan pernah remove-recreate. Kenapa bukan token: ini
keadaan prototipe, bukan nilai desain; mencampurnya ke koleksi token
mengotori handoff Dev Mode (#24 codeSyntax hanya untuk token nyata).

Penulis tunggal: S02 "Buka pengaturan Android" menjadi dua aksi berurutan
di trigger yang sama - `SET_VARIABLE proto/permissionGranted = true`,
lalu `NAVIGATE` ke S03 seperti sekarang. Urutan ini wajib (aturan urutan
di atas). Jalur "Nanti saja" di S02 memang belum ter-wire hari ini dan
tetap tidak menulis apa pun: izin tetap `false`, dan itu perilaku produk
yang benar, bukan celah.

Gerbang tunggal: S06 "Siapkan pelindung" menjadi satu aksi
`CONDITIONAL`: if `proto/permissionGranted` maka `NAVIGATE` S07, else
`NAVIGATE` S02. Dua entri WIRES lama (S02 dan S06 di atas) dikeluarkan
dari daftar WIRES dan diganti wire khusus ini, supaya tidak ada
`setReactionsAsync` kedua yang menimpa yang pertama (`wire()` mengganti
seluruh reaksi host).

Konsekuensi yang harus diputuskan Dany di sesi build, bukan diam-diam:
flow starting point "Alur 2 - Loop utama" mulai di S06. Dengan gerbang,
Present dari Alur 2 akan membelok ke S02 sampai izin ditulis lewat Alur
1 - itu jujur, tapi memperlambat verdict loop utama. Pilihan: biarkan
(jujur), atau tambah starting point ketiga di S07 khusus verdict.
Snippet tidak menambah starting point sendiri.

## Snippet

```js
// Gerbang kesiapan prototipe - SET_VARIABLE + CONDITIONAL (REL A, 26 Des 2026).
// Pasang sesudah setupVariables() dan sebagai pengganti dua entri WIRES:
// ["S02", "Buka pengaturan Android", "S03"] dan
// ["S06", "Siapkan pelindung", "S07"] dikeluarkan dari WIRES.
const PROTO_GATE = true; // false = fallback linear lama, tanpa gerbang

function ensureProtoState() {
  // Pakai ulang by name. JANGAN remove-recreate: id variable dirujuk
  // reaksi yang sudah terpasang.
  let coll = figma.variables.getLocalVariableCollections()
    .find(c => c.name === "SnugCall Prototype State");
  if (!coll) coll = figma.variables.createVariableCollection("SnugCall Prototype State");
  const modeId = coll.modes[0].modeId;
  let v = figma.variables.getLocalVariables("BOOLEAN")
    .find(x => x.name === "proto/permissionGranted" && x.variableCollectionId === coll.id);
  if (!v) {
    v = figma.variables.createVariable("proto/permissionGranted", coll, "BOOLEAN");
    v.setValueForMode(modeId, false);
  }
  return v;
}

const boolData = (value) => ({ resolvedType: "BOOLEAN", type: "BOOLEAN", value });
const boolAlias = (variable) => ({
  resolvedType: "BOOLEAN",
  type: "VARIABLE_ALIAS",
  value: { type: "VARIABLE_ALIAS", id: variable.id },
});
const navAction = (toNode) => ({
  type: "NODE",
  destinationId: toNode.id,
  navigation: "NAVIGATE",
  transition: { type: "DISSOLVE", duration: 0.25, easing: { type: "EASE_OUT" } },
  preserveScrollPosition: false,
});
const setBoolAction = (variable, value) => ({
  type: "SET_VARIABLE",
  variableId: variable.id,
  variableValue: boolData(value),
});
// Kondisi utama: alias boolean telanjang (VariableData resolved BOOLEAN).
// Bila uji live menolaknya, ganti condition dengan eqTrue(permission)
// dan coret varian yang kalah di file ini.
const eqTrue = (variable) => ({
  resolvedType: "BOOLEAN",
  type: "EXPRESSION",
  value: {
    expressionFunction: "EQUALS",
    expressionArguments: [boolAlias(variable), boolData(true)],
  },
});
const gateAction = (variable, ifNode, elseNode) => ({
  type: "CONDITIONAL",
  conditionalBlocks: [
    { condition: boolAlias(variable), actions: [navAction(ifNode)] },
    { actions: [navAction(elseNode)] }, // else: tanpa condition, pola resmi
  ],
});

// wire() yang ada hanya menulis satu NAVIGATE; varian ini menerima
// daftar aksi. Resolusi host sama persis dengan wire(): cari teks label,
// naik ke instance induk bila host anak instance.
async function wireActions(fromNode, label, actions) {
  if (!fromNode) { WLOG.push("SKIP no-node: " + label); return; }
  let host = null;
  const dfs = (n) => { if (host) return; if (n.type === "TEXT" && n.characters === label) { host = n; return; } if (n.children) for (const c of n.children) dfs(c); };
  dfs(fromNode);
  if (!host) { WLOG.push("MISS label: " + fromNode.name + " :: " + label); return; }
  if (host.parent && host.parent.type === "INSTANCE") host = host.parent;
  try {
    await host.setReactionsAsync([{ trigger: { type: "ON_CLICK" }, actions }]);
    WIRED++;
  } catch (e) { WLOG.push("FAIL " + fromNode.name + " :: " + label + " -> " + e.message); }
}

// Pemasangan (di dalam flows(), sesudah loop WIRES):
// const permission = ensureProtoState();
// if (PROTO_GATE) {
//   await wireActions(findNode("S02"), "Buka pengaturan Android",
//     [setBoolAction(permission, true), navAction(findNode("S03"))]);
//   await wireActions(findNode("S06"), "Siapkan pelindung",
//     [gateAction(permission, findNode("S07"), findNode("S02"))]);
// } else {
//   await wire(findNode("S02"), "Buka pengaturan Android", findNode("S03"));
//   await wire(findNode("S06"), "Siapkan pelindung", findNode("S07"));
// }
```

Catatan API yang sengaja tidak ditebak: `getLocalVariables("BOOLEAN")`
dan `variableCollectionId` dipakai mengikuti pola variables yang sudah
hidup di builder; bila tanda tangannya beda di typings sesi build,
sesuaikan dari dokumentasi, jangan dari ingatan. `getLocalVariableCollections()`
sinkron adalah panggilan yang sudah terbukti di `setupVariables()` file
ini.

## Audit - angka yang berubah, jangan dibaca sebagai regresi

Audit wiring lama menghitung reaksi NAVIGATE datar (25). Sesudah gerbang,
hitungan datar yang benar adalah: aksi top-level NODE 24 (23 WIRES sisa
21 + 2 ekstra + 1 NAVIGATE penulis S02), SET_VARIABLE 1, CONDITIONAL 1,
dan NODE bersarang di dalam conditionalBlocks 2 (S07 dan S02). Audit
wajib menghitung rekursif masuk `conditionalBlocks[].actions`, atau
gerbang akan terbaca sebagai kehilangan satu wire. Angka laporan baru:
`setVariable=1`, `conditional=1`, `nestedNavigate=2`, tujuan gerbang
terbaca `if->S07 else->S02`, `variableId` penulis sama dengan id di
kondisi gerbang.

## Kriteria TERBUKTI (sesi build bersama Dany)

1. Tulis + baca-balik: kedua host terbaca persis seperti ditulis
   (urutan aksi S02: SET_VARIABLE sebelum NODE; blok else tanpa
   condition), run ke-2 identik, koleksi keadaan tidak berduplikat dan
   id variable tidak berubah antar-rebuild.
2. Present cabang else: sesi baru, langsung ke S06, ketuk "Siapkan
   pelindung", mendarat di S02 - bukan S07.
3. Present cabang if: jalan Alur 1 melewati S02 "Buka pengaturan
   Android", sampai S06, ketuk "Siapkan pelindung", mendarat di S07.
4. Reset tercatat: tutup dan buka lagi Present, ulangi langkah 2;
   hasil (kembali ke S02 atau tetap lolos) ditulis di sini apa adanya.
5. Regresi: audit rekursif cocok angka di atas, wiring lain tetap,
   census teks/style tidak bergerak (variable keadaan bukan node).
6. Bila Present mengabaikan gerbang di Starter: `PROTO_GATE` dimatikan,
   status kapasitas dicatat TERDOKUMENTASI terkunci-plan dengan bukti
   uji itu, dan keputusan starting point Alur 2 tidak diambil sepihak.

## Dampak konkret

Build v9.8 prototipe berhenti berbohong di gerbang kesiapan: verdict
Dany bisa memainkan dua nasib nyata dari satu tombol S06 (izin belum ada
berbalik ke S02; izin sudah ditulis lanjut ke S07 armed) tanpa frame
duplikat dan tanpa wire manual di UI. Pola yang sama membuka cabang
berikutnya yang hari ini linear paksa (latihan selesai atau dilewati,
notifikasi diizinkan atau dilewati) - satu boolean per fakta, satu
penulis per fakta, gerbang di titik keputusan produk, bukan di tiap
layar. Yang tidak berubah: tahan 2 detik, kedaluwarsa 60 detik, dan
status shield nyata tetap di luar jangkauan prototipe dan tetap
diceritakan annotation/SPECS (#32), bukan disimulasikan palsu.

## Sumber

- Figma Developer Docs, "Action" (dibaca langsung 26 Des 2026):
  SET_VARIABLE, SET_VARIABLE_MODE, CONDITIONAL, ConditionalBlock,
  VariableData, Expression, ExpressionFunction, contoh alias bersarang
  dan blok else tanpa condition.
  https://developers.figma.com/docs/plugins/api/Action/
- Figma Developer Docs, "Reaction" (dibaca langsung 26 Des 2026):
  `actions` menggantikan `action` yang deprecated; reaksi wajib trigger
  + daftar aksi tidak kosong.
  https://developers.figma.com/docs/plugins/api/Reaction
- Figma Help Center, "Use variables in prototypes" (dibaca langsung
  26 Des 2026): Set variable, nilai wajib cocok tipe, boolean mengikat
  visibilitas, string mengikat teks.
  https://help.figma.com/hc/en-us/articles/14506587589399
- Figma Help Center, "Multiple actions and conditionals" (dibaca
  langsung 26 Des 2026): aksi tanpa batas per trigger, urutan atas ke
  bawah adalah semantik, contoh numberVar.
  https://help.figma.com/hc/en-us/articles/15253220891799
- Figma Help Center, "Use expressions in prototypes" (dibaca langsung
  26 Des 2026): ekspresi di Set variable dan Conditional if, operator
  boolean, negasi, ekspresi invalid digaris merah di UI.
  https://help.figma.com/hc/en-us/articles/15253194385943-Use-expressions-in-prototypes
- Figma Help Center, "Prototype actions" (dibaca langsung 26 Des 2026):
  daftar tipe aksi termasuk Set variable, Set variable mode,
  Conditional, Change to.
  https://help.figma.com/hc/en-us/articles/360040035874-Prototype-actions
- Batas plan Professional ke atas untuk Set variable/Conditional:
  sumber komunitas [komunitas] justfigma.com dan learnfigmanow,
  bertentangan dengan keheningan halaman resmi yang dibaca; diputuskan
  uji live di file Starter, preseden #21.
- Keadaan nyata builder: `plugin/code.js` `wire()` + WIRES (25 NAVIGATE,
  nol SET_VARIABLE/CONDITIONAL), `setupVariables()` menghapus koleksi
  token tiap rebuild, FLOW-MAP.md dan SOURCE-FACTS-V2.md untuk gerbang
  kesiapan S02/S06/S07. Dibaca 26 Des 2026.
