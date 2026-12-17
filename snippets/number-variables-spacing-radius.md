# Number variables - token spacing dan radius FLOAT untuk SnugCall

Status: **TERDOKUMENTASI 18 Des 2026** (run cron REL A - Kapasitas Baru).
Riset baru, bukan kandidat lama: token SnugCall di file Figma selama ini
hanya warna. `setupVariables()` di `code-v97.js` membuat 15 variable
`COLOR` di koleksi "SnugCall Tokens" dan nol variable `FLOAT`
(`grep FLOAT` dan `grep boundVariables` atas builder = nol hasil,
18 Des 2026). Padahal `SOURCE-FACTS-V2.md` sudah punya tangga angkanya
dari source code: Space 8/12/16/24/32, Radius button 24, card 20,
control 20. Di builder angka itu hidup sebagai literal: 11 penulisan
`cornerRadius` (24 enam kali, 20 empat kali, 14 satu kali) dan 9 panggilan
`al()` yang argumen padding/gap-nya 16 (18 kali), 12 (13 kali), 0
(12 kali), 8 (1 kali), dan 18 (1 kali, di luar tangga).
Eksekusi + verifikasi menunggu sesi build bersama Dany (run riset
dilarang mengubah file Figma). Nol kuota MCP.

## Masalah yang ditutup

Warna sudah token, jarak dan radius belum. Akibatnya: mengubah tangga
spacing atau radius tombol berarti menyapu literal di builder dan
mengharap tidak ada yang terlewat, dan Dev Mode menampilkan angka
mentah tanpa nama token. Dengan variable FLOAT, padding, gap, dan
radius komponen terikat ke nama (`space/16`, `radius/button`): satu
nilai diubah di koleksi, semua yang terikat ikut, dan audit bisa
menghitung cakupan ikatan dari `boundVariables`, bukan dari mata.

## Sumber

Resmi (diakses 18 Des 2026):
- Plugin API, panduan "Working with Variables":
  https://developers.figma.com/docs/plugins/working-with-variables/
  Variable diikat ke node lewat `setBoundVariable`; field yang diikat
  harus cocok tipe datanya (field angka wajib variable angka); contoh
  resmi membuat variable `FLOAT` lalu `exampleNode.setBoundVariable("width", widthVariable)`;
  lepas ikatan dengan `setBoundVariable(field, null)`; alias ikatan
  terbaca di properti `boundVariables` node.
- Plugin API, `VariableBindableNodeField`:
  https://developers.figma.com/docs/plugins/api/VariableBindableNodeField/
  Daftar field yang bisa diikat, persis: `height`, `width`, `characters`,
  `itemSpacing`, `paddingLeft`, `paddingRight`, `paddingTop`,
  `paddingBottom`, `visible`, `cornerRadius`, `topLeftRadius`,
  `topRightRadius`, `bottomLeftRadius`, `bottomRightRadius`, `minWidth`,
  `maxWidth`, `minHeight`, `maxHeight`, `counterAxisSpacing`,
  `strokeWeight` dan per-sisi, `opacity`, `gridRowGap`, `gridColumnGap`.
  Jadi padding empat sisi, gap auto-layout, radius seragam dan per-sudut,
  sampai gap grid (#30) semuanya field resmi.
- Plugin API, `setBoundVariable`:
  https://developers.figma.com/docs/plugins/api/properties/nodes-setboundvariable/
  Tanda tangan `setBoundVariable(field, variable | null): void`;
  didukung FrameNode, ComponentNode, InstanceNode, RectangleNode, dll.
  Melewatkan id variable (bukan objek Variable) sudah deprecated.
- Plugin API, `boundVariables`:
  https://developers.figma.com/docs/plugins/api/properties/nodes-boundvariables/
  JEBAKAN AUDIT: pada node beradius per-sudut independen (frame,
  rectangle), ikatan `cornerRadius` mengikat keempat sudut dan muncul di
  `boundVariables` sebagai `topLeftRadius`/`topRightRadius`/
  `bottomLeftRadius`/`bottomRightRadius`, BUKAN sebagai `cornerRadius`.
  Audit yang mencari kunci `cornerRadius` akan melaporkan nol palsu.
- Plugin API, `Variable`:
  https://developers.figma.com/docs/plugins/api/Variable/
  `setValueForMode(modeId, newValue)`, `scopes: Array<VariableScope>`
  (mengatur tampil/tidaknya variable di picker UI per field),
  `setVariableCodeSyntax(platform, value)` (platform `'WEB' | 'ANDROID' | 'iOS'`).
- Plugin API, `VariableScope`:
  https://developers.figma.com/docs/plugins/api/VariableScope/
  Scope sah untuk FLOAT antara lain `CORNER_RADIUS`, `WIDTH_HEIGHT`,
  `GAP`, `OPACITY`, `STROKE_FLOAT`, `FONT_SIZE`, `LINE_HEIGHT`.
  Tidak ada scope padding tersendiri: spacing (padding dan gap) memakai
  `GAP`. `ALL_SCOPES` berarti tampil di semua picker dan tidak boleh
  digabung scope lain.

Komunitas [dilabeli, tidak dijadikan dasar]:
- Skill komunitas variable-patterns menyarankan radius diikat per sudut
  dan mengklaim `cornerRadius` tidak dipakai, serta `layoutMode` wajib
  diset sebelum `setBoundVariable`. Klaim pertama bertentangan dengan
  halaman resmi `boundVariables` di atas (ikatan `cornerRadius` sah dan
  mengikat empat sudut), jadi tidak diikuti. Klaim kedua tidak
  dinyatakan resmi; urutan di snippet ini memang menyet layout dulu
  karena `al()` sudah begitu, bukan karena klaim itu.

## Keputusan desain snippet

1. **Koleksi terpisah "SnugCall Scale", bukan menumpang "SnugCall Tokens".**
   Koleksi warna bermode Dark (Light terkunci plan, #12) dan dihapus lalu
   dibuat ulang tiap rebuild oleh `setupVariables()`. Spacing dan radius
   tidak berubah antar tema; menumpangkannya ke mode Dark berarti nilai
   yang sama harus ditulis ulang saat mode Light lahir. Koleksi skala
   satu mode bawaan, dibuat sekali, dan `ensure` bersifat idempoten
   (cari yang ada, perbarui nilai/scope/codeSyntax, jangan duplikat).
   Batas jujur: batas jumlah koleksi di plan Starter tidak dinyatakan di
   halaman resmi yang dibaca; bila pembuatan koleksi kedua melempar
   error di sesi build, itu temuan yang dicatat, bukan alasan diam-diam
   menggabung koleksi.
2. **Token dari source facts, bukan karangan.** `space/8`, `space/12`,
   `space/16`, `space/24`, `space/32` (scope `GAP`); `radius/button` 24,
   `radius/card` 20, `radius/control` 20, `radius/notice` 14 (scope
   `CORNER_RADIUS`; 14 dari Notice di source facts dan builder).
   `radius/card` dan `radius/control` bernilai sama tetapi bernama beda
   karena source menamai keduanya; menggabungkannya menghapus informasi.
3. **Nilai di luar tangga dilaporkan, tidak di-snap.** Padding kiri 18
   pada ReadinessCard, gap 10 brandRow, padding bubble 22/14, radius
   asimetris [24,24,24,6] dan [4,4,12,12] tidak punya token. Pass ikatan
   mencatatnya ke daftar off-scale dan membiarkan angkanya apa adanya.
   Menyelaraskan ke tangga adalah keputusan desain Dany, bukan efek
   samping snippet. Radius asimetris yang kelak mau diikat memakai field
   per-sudut (`topLeftRadius` dst.), bukan `cornerRadius`.
4. **Nol tidak diikat.** Padding/gap 0 adalah ketiadaan jarak, bukan
   token; mengikatnya ke variable 0 hanya menambah derau picker.
5. **Token ukuran sengaja belum dibuat.** Source facts punya touch 48
   dan primaryMinH 56, dan `minHeight` adalah field yang bisa diikat,
   tetapi builder hari ini tidak menulis `minHeight` sama sekali
   (grep nol) dan mengikat `width`/`height` akan melawan `resize()` dan
   auto-layout. Token ukuran lahir saat builder benar-benar memakai
   minHeight, bukan sebelumnya.
6. **Spacer `gap-N` kolom v8 belum diikat.** Tingginya diturunkan dari
   posisi absolut dan banyak yang di luar tangga; mengikat `height`-nya
   ke `space/*` akan mengubah ritme kolom saat nilai token berubah.
   Itu keputusan terpisah sesudah cakupan komponen terbukti.
7. **codeSyntax WEB saja**, mengikuti pola #24: `--space-16`,
   `--radius-button`. ANDROID/iOS tidak diisi dengan alasan yang sama
   seperti #24 (React Native, bukan Compose/SwiftUI).

## Snippet

```js
// number-variables-spacing-radius.js
// Integrasi builder v9.8: panggil ensureScaleVariables() sesudah
// setupVariables(), lalu al() dan setRadius() mengikat otomatis.
// Pass ini TIDAK mengubah angka apa pun; ia hanya memberi nama token
// pada angka yang sudah ada. Nilai off-scale dicatat, tidak di-snap.

const SCALE_TOKENS = [
  { name: "space/8", value: 8, scopes: ["GAP"] },
  { name: "space/12", value: 12, scopes: ["GAP"] },
  { name: "space/16", value: 16, scopes: ["GAP"] },
  { name: "space/24", value: 24, scopes: ["GAP"] },
  { name: "space/32", value: 32, scopes: ["GAP"] },
  { name: "radius/button", value: 24, scopes: ["CORNER_RADIUS"] },
  { name: "radius/card", value: 20, scopes: ["CORNER_RADIUS"] },
  { name: "radius/control", value: 20, scopes: ["CORNER_RADIUS"] },
  { name: "radius/notice", value: 14, scopes: ["CORNER_RADIUS"] },
];

let SCALE_VARS = {};      // nama token -> Variable
let SCALE_OK = false;
const OFFSCALE = [];      // { node, field, value } yang tidak punya token

async function ensureScaleVariables() {
  try {
    let coll = null;
    for (const c of figma.variables.getLocalVariableCollections()) {
      if (c.name === "SnugCall Scale") coll = c;
    }
    if (!coll) coll = figma.variables.createVariableCollection("SnugCall Scale");
    const modeId = coll.modes[0].modeId;
    const existing = {};
    for (const v of await figma.variables.getLocalVariablesAsync("FLOAT")) {
      if (v.variableCollectionId === coll.id) existing[v.name] = v;
    }
    for (const t of SCALE_TOKENS) {
      const v = existing[t.name] || figma.variables.createVariable(t.name, coll, "FLOAT");
      v.setValueForMode(modeId, t.value);
      v.scopes = t.scopes;
      try { v.setVariableCodeSyntax("WEB", "--" + t.name.replace("/", "-")); } catch (e) {}
      SCALE_VARS[t.name] = v;
    }
    SCALE_OK = Object.keys(SCALE_VARS).length === SCALE_TOKENS.length;
  } catch (e) {
    SCALE_OK = false; // catat errornya di log build; jangan diam-diam gabung koleksi
  }
  return SCALE_OK;
}

// Ikat satu field angka ke token space/<nilai>. Nol dan off-scale
// dibiarkan mentah; off-scale dicatat untuk audit.
function bindSpace(node, field, value) {
  if (!SCALE_OK || value === 0) return;
  const v = SCALE_VARS["space/" + value];
  if (!v) { OFFSCALE.push({ node: node.name, field, value }); return; }
  try { node.setBoundVariable(field, v); }
  catch (e) { OFFSCALE.push({ node: node.name, field, value, error: String(e) }); }
}

// Radius seragam: tulis angka dulu (perilaku lama), baru ikat.
// Audit membaca topLeftRadius dst., bukan cornerRadius (lihat Sumber).
function setRadius(node, tokenName) {
  const t = SCALE_TOKENS.find((x) => x.name === tokenName);
  if (!t) throw new Error("token radius tidak dikenal: " + tokenName);
  node.cornerRadius = t.value;
  if (SCALE_OK) {
    try { node.setBoundVariable("cornerRadius", SCALE_VARS[tokenName]); }
    catch (e) { OFFSCALE.push({ node: node.name, field: "cornerRadius", value: t.value, error: String(e) }); }
  }
}

// al() builder sesudah integrasi: angka tetap ditulis seperti sekarang,
// ikatan ditambahkan sesudahnya. Sembilan situs panggilan tidak berubah.
const al = (c, mode, pt, pb, pl, pr, gap, paa, caa) => {
  c.layoutMode = mode;
  c.paddingTop = pt; c.paddingBottom = pb;
  c.paddingLeft = pl; c.paddingRight = pr;
  c.itemSpacing = gap;
  c.primaryAxisAlignItems = paa; c.counterAxisAlignItems = caa;
  bindSpace(c, "paddingTop", pt);
  bindSpace(c, "paddingBottom", pb);
  bindSpace(c, "paddingLeft", pl);
  bindSpace(c, "paddingRight", pr);
  bindSpace(c, "itemSpacing", gap);
};

// Audit baca-balik: hitung ikatan per field di subtree komponen.
// Radius dihitung dari empat kunci sudut, bukan cornerRadius.
function auditScaleBindings(root) {
  const counts = {};
  const walk = (n) => {
    const bv = n.boundVariables || {};
    for (const f of ["paddingTop", "paddingBottom", "paddingLeft", "paddingRight",
                     "itemSpacing", "topLeftRadius", "topRightRadius",
                     "bottomLeftRadius", "bottomRightRadius"]) {
      if (bv[f]) counts[f] = (counts[f] || 0) + 1;
    }
    if ("children" in n) for (const ch of n.children) walk(ch);
  };
  walk(root);
  return { counts, offscale: OFFSCALE.slice() };
}
```

Situs `cornerRadius` yang diganti `setRadius()` di sesi build (dari
builder nyata): Button x3 dan board ke `radius/button` atau
`radius/card` sesuai peran nodenya (diputuskan per situs dari nama
komponen, bukan dari angkanya, karena 24 dan 20 masing-masing punya dua
arti), Notice ke `radius/notice`, ReadinessCard dan HoldPill dan
radio/check row ke `radius/card` atau `radius/control` per peran.
Sebelas situs, dipetakan satu-satu di sesi build; snippet ini tidak
menebak peta itu.

## Dampak konkret

Build v9.8: 9 token skala lahir di koleksi "SnugCall Scale" dengan scope
dan codeSyntax WEB; 9 panggilan `al()` komponen mengikat padding/gap
yang di tangga tanpa mengubah satu pun angka; 11 situs radius mengikat
ke token bernama peran. Sesudah itu mengubah radius tombol atau tangga
spacing adalah mengubah satu nilai variable, dan audit memberi tiga
angka baru: ikatan padding/gap, ikatan sudut radius, dan daftar
off-scale (yang hari ini minimal memuat padding 18 ReadinessCard).
Pola yang sama langsung berlaku ke gap grid katalog (#30) lewat
`gridRowGap`/`gridColumnGap` yang juga field resmi.

## Kriteria naik TERBUKTI

1. Rebuild penuh v9.8: audit lama identik (44 style, 1003/1005 teks,
   wiring 25/25, CTA 150/0), membuktikan pass ini tidak menggeser angka.
2. `auditScaleBindings` atas page komponen: ikatan padding/gap dan
   empat sudut radius terhitung bukan nol dan cocok dengan hitungan
   situs yang dipetakan; daftar off-scale memuat padding 18 dan tidak
   memuat nilai di tangga.
3. Run ke-2 `ensureScaleVariables()` tidak membuat variable duplikat
   (jumlah FLOAT di koleksi tetap 9).
4. Satu token diverifikasi di UI: ubah `space/16` sementara di panel
   Variables, padding komponen yang terikat ikut berubah, lalu kembalikan.
5. Bila koleksi kedua ditolak plan, kegagalannya tercatat dengan pesan
   errornya dan keputusan gabung koleksi naik ke Dany, tidak diambil
   diam-diam.

## Batas jujur

Belum dieksekusi di file. Batas koleksi plan Starter tidak dinyatakan
resmi di halaman yang dibaca. Perilaku ikatan pada anak instance tidak
diteliti di run ini (ikatan dipasang di master komponen, pola yang sama
dengan fills #13). Token ukuran, spacer gap-N, dan radius asimetris
sengaja di luar cakupan v1 dengan alasan tertulis di atas.
