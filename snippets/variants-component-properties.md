# Variants & Component Properties: gabung komponen jadi set varian dari plugin (TERDOKUMENTASI 16 Nov 2026)

Kapasitas baru dari riset hari ini (REL A): builder selama ini membangun 9 komponen terpisah
dan mengatur state lewat override per instance (fills/strokes/visible: inventaris #13).
Plugin API resmi ternyata menyediakan jalan yang lebih bersih: **component set (variants)**
+ **component properties** (VARIANT / BOOLEAN / TEXT / INSTANCE_SWAP / SLOT). Sumber resmi:
dokumentasi Plugin API Figma (bukan komunitas, bukan tebakan).

## API persis (dokumentasi resmi Figma)

### 1. Membuat component set: `figma.combineAsVariants`

- Tanda tangan: `combineAsVariants(nodes: ReadonlyArray<ComponentNode>, parent: BaseNode & ChildrenMixin, index?: number): ComponentSetNode`
 : https://developers.figma.com/docs/plugins/api/properties/figma-combineasvariants/
- Hanya tersedia di Figma Design. TIDAK ADA `figma.createComponentSet()`: alasannya
  tertulis di halaman itu: "It would create an empty component set, and empty component
  sets are not supported in Figma." Set yang kehilangan semua anak akan menghapus dirinya
  sendiri (`ComponentSetNode`: "a component set with no children will delete itself").
- `parent` wajib diisi saat pembuatan (bukan `appendChild` belakangan); `index` opsional,
  default = anak terakhir (paling atas).
- Properti varian TIDAK dibuat lewat `componentPropertyReferences`: melainkan lewat **nama
  komponen**: nama seperti `Size=Small, State=Disabled` di dalam set berarti varian itu
  mendefinisikan button kecil yang disabled (panduan "Working with Component Properties").
  Sintaks garis miring dari Help Center juga berlaku saat mengonversi komponen yang sudah
  ada: `componentName/property1value/property2value`: Figma menurunkan propertinya dari nama.
 : https://help.figma.com/hc/en-us/articles/360056440594-Create-and-use-variants
- Batasan reparenting (halaman `combineAsVariants`, verbatim, yang relevan buat builder):
  komponen yang digabung harus berada di page yang sama dengan parent; parent baru tidak
  boleh berupa instance atau berada di dalam instance; tidak boleh menciptakan component
  cycle / component di dalam component / component set cycle; `COMPONENT_SET` hanya boleh
  berisi anak bertipe `COMPONENT`. Error melempar: tangkap di try/catch seperti snippet
  di bawah, jangan biarkan run mati di tengah.

### 2. Menambah properti: `addComponentProperty` + `componentPropertyReferences`

Panduan resmi: https://developers.figma.com/docs/plugins/working-with-component-properties/

```js
// BOOLEAN: mengontrol visibilitas sublayer
const propId = component.addComponentProperty("IconVisible", "BOOLEAN", false);
// mengembalikan "IconVisible#4:1"
iconSublayer.componentPropertyReferences = { visible: propId };

// TEXT: mengontrol isi teks sublayer
const propId = component.addComponentProperty("ButtonText", "TEXT", "Label");
// mengembalikan "ButtonText#4:2"
textSublayer.componentPropertyReferences = { characters: propId };

// INSTANCE_SWAP: mengontrol instance bersarang mana yang dipakai
const propId = component.addComponentProperty("ButtonIcon", "INSTANCE_SWAP", "2:22",
  { preferredValues: [{ type: 'COMPONENT', key: '...' }] });
// mengembalikan "ButtonIcon#4:3"
nestedInstance.componentPropertyReferences = { mainComponent: propId };

// VARIANT: hanya di ComponentSetNode; nilai default diberikan ke SEMUA varian yang ada
const variantProp = componentSet.addComponentProperty("Size", "VARIANT", "Small");
// mengembalikan "Size" (bukan "Size#…"); semua varian yang ada mendapat "Size=Small"
// Varian baru: beri nama "Size=Large, State=Hover" SEBELUM appendChild ke set
const v = figma.createComponent();
v.name = "Size=Large, State=Hover";
componentSet.appendChild(v);
v.variantProperties; // { Size: 'Large', State: 'Hover' }: baca tanpa parsing nama
```

- `componentPropertyDefinitions` (read-only) memeriksa definisi yang sudah ada: bentuknya
  `{ Size: { type: 'VARIANT', defaultValue: 'Small', variantOptions: ['Small','Medium','Large'] },
     'IconVisible#0:0': { type: 'BOOLEAN', defaultValue: false }, ... }`.
- `variantGroupProperties` di `ComponentSetNode` SUDAH DEPRECATED: pakai
  `componentPropertyDefinitions`.
- Edit/hapus: `component.editComponentProperty(propId, { name, defaultValue, ... })` dan
  `component.deleteComponentProperty(propId)`. **Mengganti nama properti mengubah id-nya**
  (contoh resmi: `"ButtonIcon#4:3"` → `"PrimaryButtonIcon#5:5"`): edit berikutnya wajib
  memakai id baru. Simpan id yang dikembalikan, jangan ditebak dari nama.
- SLOT: `component.createSlot()` membuat properti slot + node slot sekaligus;
  `slotNode.resetSlot()` mengembalikan isi default. `setProperties` TIDAK bekerja untuk
  slot: isi slot di instance diubah lewat API frame biasa.

### 3. Memakai properti di instance: `componentProperties` + `setProperties`

```js
instance.componentProperties;
// { Size: { type: 'VARIANT', value: 'Large' },
//   'IconVisible#0:0': { type: 'BOOLEAN', value: false },
//   'ButtonText#0:1': { type: 'TEXT', value: 'login' } }

instance.setProperties({ Size: 'Large' });            // ganti varian
instance.setProperties({ 'IconVisible#0:0': true });  // nyalakan ikon
instance.setProperties({ 'ButtonText#0:1': 'Masuk' }); // ganti label
```

- `variantProperties` di InstanceNode SUDAH DEPRECATED: pakai `componentProperties`.
  `variantProperties` tetap berlaku di komponen/varian di dalam set.
- Variabel bisa jadi nilai properti: `instance.setProperties({ 'ButtonText#0:1':
  figma.variables.createVariableAlias(stringVariable) })`: nyambung ke variables v7.
- `ComponentSetNode.defaultVariant` (read-only): varian default = varian paling kiri-atas
  secara spasial. Susun varian default di kiri-atas set.

## Penerapan ke file SnugCall (menunggu sesi build bersama Dany)

- Kandidat utama: **Button×3** di page `02_Components & Foundations`. Bila ketiganya
  adalah state dari satu tombol yang sama, gabung jadi satu set `Button` dengan properti
  `State=Default/Pressed/Disabled` (+ `Size` bila ukurannya memang bervariasi). Bila
  ketiganya jenis tombol berbeda (mis. primer/sekunder/ghost), JANGAN dipaksa jadi satu
  set: tiap jenis tetap komponen sendiri, dan yang ditambah adalah properti TEXT
  (label) + BOOLEAN (ikon) di masing-masing. **Nama asli ketiga Button wajib dibaca dari
  file dulu** (disiplin gather #3): snippet di bawah menerima pemetaan nama sebagai
  CONFIG, bukan menebak.
- Yang digantikan: helper instance sekarang menyentuh `characters`/`fills`/`strokes`/
  `visible` per instance (inventaris #13). Sesudah varian: label diganti lewat properti
  TEXT, ikon lewat BOOLEAN, state (error/disabled/selected) lewat `setProperties({ State })`
 : bukan override fills/strokes. Ini juga membuat state TERBACA di Dev Mode sebagai
  properti bernama, bukan sebagai override lepas yang harus ditebak engineer.
- Yang TIDAK berubah: posisi/ukuran anak instance tetap tidak bisa di-override
  ("relative-transform", inventaris #13): varian tidak memperbaiki itu; komponen wajib
  tetap auto-layout root. Wiring prototype tetap naik ke instance induk (inventaris #14):
  reaksi menempel di node instance, bukan di varian: tapi WAJIB dibuktikan ulang:
  sesudah konversi apa pun, probe wiring harus tetap 25/25 sebelum builder v9.8
  dinyatakan selesai.
- Urutan yang aman: konversi varian dilakukan di builder SEBELUM `flows()` membuat
  instance (atau sebagai migration pass terpisah + audit penuh sesudahnya: probe wiring
  25 + audit CTA 150/0 + audit styles 1003/1005). Jangan konversi di tengah file yang
  sudah penuh instance tanpa audit ulang.
- Komponen lain (Notice, ReadinessCard, HoldPill, RadioRow, CheckRow, ShortcutRow) belum
  tentu butuh varian: masing-masing dinilai sendiri di sesi build; properti TEXT/BOOLEAN
  saja sudah cukup untuk sebagian besar (mis. BOOLEAN untuk ikon di Notice, TEXT untuk
  label di ShortcutRow).

## Snippet: konverter Button jadi set varian + properti label/ikon

Pola plugin sekali-jalan yang sama seperti patcher styles / export pipeline. JALANKAN
HANYA di sesi build bersama Dany, sesudah nama asli ketiga Button dibaca dari file dan
CONFIG di bawah diisi dari nama tersebut.

```js
// variants-button.js: gabung Button×3 jadi satu set varian + properti TEXT/BOOLEAN.
// Idempoten: run ke-2 menemukan set sudah ada dan hanya mengaudit (tidak menggabung ulang).
// ISI CONFIG DARI NAMA ASLI DI FILE: jangan tebak nama komponen.

// PETA NAMA: [nama komponen sekarang di page 02] -> nilai properti State.
// Contoh isi (SESUAIKAN dengan file nyata):
//   { "Button / Primary": "Default", "Button / Primary Disabled": "Disabled", ... }
// Bila ketiganya BUKAN state satu tombol, JANGAN isi CONFIG ini: pakai pola
// properti TEXT/BOOLEAN per komponen di bawah saja, tanpa combineAsVariants.
const STATE_MAP = {
  // "Button / ...": "Default",
  // "Button / ...": "Pressed",
  // "Button / ...": "Disabled",
};

function page02() {
  const p = figma.root.findOne(n => n.type === "PAGE" && n.name === "02_Components & Foundations");
  if (!p) throw new Error("page 02 tidak ditemukan");
  return p;
}

function findComponent(page, name) {
  const c = page.findOne(n => n.type === "COMPONENT" && n.name === name);
  if (!c) throw new Error("komponen tidak ditemukan: " + name);
  return c;
}

async function main() {
  const page = page02();
  const log = [];
  const existing = page.findOne(n => n.type === "COMPONENT_SET" && n.name === "Button");

  // --- Langkah 1: gabung jadi set (dilewati bila set sudah ada) ---
  // PERBAIKAN (temuan roast 13): validasi SEMUA nama, peran, dan anak
  // target SEBELUM edit pertama. Versi lama mengganti nama komponen di
  // dalam iterasi yang sama dengan pencarian: entri kedua yang hilang
  // berarti entri pertama sudah terlanjur berganti nama ketika catch
  // mengumumkan error, meninggalkan rename parsial.
  let set = existing || null;
  if (!set) {
    const names = Object.keys(STATE_MAP);
    if (names.length < 2) throw new Error("STATE_MAP butuh >= 2 komponen: isi dari nama asli file dulu");
    const comps = names.map(name => findComponent(page, name)); // semua ditemukan dulu, belum ada yang diubah
    for (const c of comps) {
      if (!c.findOne(n => n.type === "TEXT")) throw new Error("komponen tanpa sublayer TEXT: " + c.name);
    }
    for (const c of comps) c.name = "State=" + STATE_MAP[c.name]; // edit mulai hanya sesudah validasi penuh
    set = figma.combineAsVariants(comps, page);
    set.name = "Button";
    log.push("combined=" + comps.length);
  } else {
    log.push("set-sudah-ada");
  }

  // --- Langkah 2: properti TEXT untuk label (idempoten via componentPropertyDefinitions) ---
  const defs = set.componentPropertyDefinitions;
  const hasText = Object.values(defs).some(d => d.type === "TEXT");
  if (!hasText) {
    // Cari sublayer teks pertama di varian default sebagai target lampiran.
    const label = set.defaultVariant.findOne(n => n.type === "TEXT");
    if (!label) throw new Error("tidak ada sublayer TEXT di varian default");
    const id = set.addComponentProperty("Label", "TEXT", label.characters);
    label.componentPropertyReferences = { characters: id };
    log.push("text-prop=Label");
  } else { log.push("text-prop=sudah-ada"); }

  // --- Langkah 3: audit baca-balik (dari nilai TERBACA, bukan dari yang ditulis) ---
  const defsAfter = set.componentPropertyDefinitions;
  const variants = set.children.map(c => (c.variantProperties && c.variantProperties.State) || "?").join("/");
  const defaultName = set.defaultVariant.name;
  figma.notify(
    `VARIANTS: set=${set.name} children=${set.children.length} states=${variants} ` +
    `default=${defaultName} defs=${Object.keys(defsAfter).join(",")} | ${log.join(" ")}`,
    { timeout: 15000 }
  );
  figma.closePlugin();
}
main().catch(e => { figma.notify("ERROR variants: " + e.message, { error: true }); figma.closePlugin(); });
```

```js
// set-variant.js: helper untuk builder: ganti varian instance tombol di frame layar.
// Dipakai flows() sebagai pengganti override fills/strokes untuk state.
function setButtonState(instance, state) {
  const before = instance.componentProperties &&
    instance.componentProperties.State && instance.componentProperties.State.value;
  instance.setProperties({ State: state });
  const after = instance.componentProperties.State.value;
  if (after !== state) throw new Error(`ganti varian gagal: ${before} -> ${after} (minta ${state})`);
  return { before, after };
}
```

## Kriteria naik TERBUKTI (di sesi build bersama Dany)

1. Run konverter di file SnugCall asli (atau salinan uji): set `Button` terbentuk,
   `children` = jumlah Button yang digabung, `variantProperties` tiap varian cocok dengan
   STATE_MAP, `defaultVariant` = varian `State=Default` (kiri-atas).
2. Run ke-2: tidak ada penggabungan ulang (`set-sudah-ada`), tidak ada properti ganda
   (`text-prop=sudah-ada`): idempotensi lulus.
3. Audit baca-balik: `componentProperties` instance tombol di satu frame layar membaca
   `State` yang diminta sesudah `setProperties`; label via properti TEXT terbaca di
   instance.
4. Audit regresi penuh sesudah konversi: probe wiring tetap 25/25, audit CTA tetap
   150/0, audit styles tetap 1003/1005: bila ada angka yang bergerak, konversi dibatalkan
   (undo) dan dicatat penyebabnya.
5. Bila ternyata ketiga Button BUKAN state satu tombol: konversi DITOLAK dengan catatan
   nama aslinya, dan yang naik TERBUKTI hanya pola properti TEXT/BOOLEAN per komponen -
   keputusan ini dicatat di inventaris, bukan dipaksakan.

## Yang TIDAK dilakukan snippet ini

- Tidak menggabungkan komponen selain yang terdaftar di STATE_MAP; tidak menyentuh
  Notice/ReadinessCard/HoldPill/RadioRow/CheckRow/ShortcutRow.
- Tidak mengubah instance yang sudah ada di 57 frame layar: instance lama tetap menunjuk
  komponen yang sama (kini anak set); pergantian varian per frame adalah pekerjaan
  builder v9.8, bukan snippet ini.
- Tidak memakai SLOT: belum ada kebutuhan slot di komponen SnugCall; bila muncul,
  properti slot ditambahkan terpisah mengikuti panduan resmi yang sama.
- Tidak mengklaim perilaku `combineAsVariants` di luar dokumentasi: nama komponen
  mengendalikan nilai varian, dan error reparenting melempar: keduanya sudah tertulis
  di atas dari sumber resmi.
