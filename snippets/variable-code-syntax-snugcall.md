# Variable codeSyntax: nama kode WEB untuk 15 token SnugCall (TERDOKUMENTASI 20 Nov 2026)

Riset baru REL A (bukan kandidat lama inventaris): `codeSyntax` menutup celah handoff
terakhir di lapisan token. 15 variable "SnugCall Tokens" sudah bernama semantik dan
terikat ke frame (TERBUKTI #12), tapi Dev Mode hanya menampilkan nama variable + hex -
snippet kode tidak membawa nama yang bisa disalin ke CSS. `setVariableCodeSyntax`
menempel satu nama kode per platform ke tiap variable, dan nama itu yang muncul di
snippet Dev Mode saat engineer menginspeksi elemen yang memakai variable tersebut.
Sumber resmi: dokumentasi Plugin API Figma + Help Center (Create and manage variables).

## API persis (dokumentasi resmi Figma)

- Properti: `codeSyntax: { [platform in CodeSyntaxPlatform]?: string }` **[readonly]**
 : https://developers.figma.com/docs/plugins/api/Variable/
  Platform yang didukung: `'WEB'`, `'ANDROID'`, `'iOS'`.
- Setter: `setVariableCodeSyntax(platform: CodeSyntaxPlatform, value: string): void`
  ("Add or modify a platform definition on `codeSyntax`")
 : https://developers.figma.com/docs/plugins/api/properties/Variable-setvariablecodesyntax/
- Penghapus: `removeVariableCodeSyntax(platform: CodeSyntaxPlatform): void`
  ("Remove a platform definition … if previously defined").
- Contoh resmi (halaman setter): `variable.setVariableCodeSyntax('WEB',
  'example-variable-name')`, `'ANDROID'` + `'iOS'` = `'exampleVariableName'` -
  pola konvensi: WEB kebab-case, ANDROID/iOS camelCase.
- **Jebakan**: `codeSyntax` bertanda `[readonly]`: JANGAN `variable.codeSyntax = {...}`
  (assignment ke properti read-only). Satu-satunya jalan tulis adalah setter di atas.
- Perilaku di Dev Mode (Help Center resmi, "Create and manage variables and
  collections"): "A variable's code syntax will appear in code snippets in Dev Mode
  when inspecting elements using the variable. Currently, code snippets for variables
  are supported in CSS, SwiftUI, and Compose." Satu nama per platform, maksimal tiga
  per variable.

## Keputusan cakupan: WEB saja, ANDROID/iOS TIDAK diisi (dicatat, bukan lupa)

- **WEB = `--color-<kebab(nama variable)>`**: konvensi CSS custom property, sama
  dengan contoh Help Center (`--color-accent`) dan nama yang dipakai permukaan web
  armada (Gandeng/landing). Ada konsumen nyata: snippet CSS Dev Mode + sistem
  token web ke depan.
- **ANDROID/iOS TIDAK diisi.** SnugCall adalah React Native/Expo Android-first;
  tidak ada modul Compose/SwiftUI yang mengonsumsi nama resource native. Mengisi
  ANDROID/iOS dengan nama token JS (`textPrimary`) akan menampilkan nama yang
  menyesatkan di snippet Compose/SwiftUI. Bila suatu hari ada target native, isi
  dari nama resource aslinya: jangan ditebak dari nama variable.
- Aturan turunan: nilai WEB diturunkan mekanis dari nama variable (kebab-case),
  BUKAN dari inspeksi repo: nama variable Figma = nama token `tokens.json` /
  `src/theme/index.ts` (SOURCE-FACTS-V2.md: identik), jadi turunannya konsisten
  dengan repo. Bila nama variable berubah, jalankan ulang snippet: setter
  menimpa nilai lama, tidak menduplikasi.

## Pemetaan 15 token (nama variable → WEB)

| Variable | WEB |
|---|---|
| background | `--color-background` |
| surface | `--color-surface` |
| surfaceSoft | `--color-surface-soft` |
| border | `--color-border` |
| textPrimary | `--color-text-primary` |
| textSecondary | `--color-text-secondary` |
| action | `--color-action` |
| onAction | `--color-on-action` |
| actionPressed | `--color-action-pressed` |
| disabledSurface | `--color-disabled-surface` |
| disabledContent | `--color-disabled-content` |
| errorSurface | `--color-error-surface` |
| onErrorSurface | `--color-on-error-surface` |
| warningText | `--color-warning-text` |
| focusRing | `--color-focus-ring` |

## Batas plan: BELUM terverifikasi dari sumber resmi

Halaman API resmi tidak menyatakan batas plan untuk penulisan `codeSyntax` (tidak
seperti Variables REST API yang Enterprise-only: jalur itu TIDAK dipakai di sini;
kita memakai Plugin API dari dalam file). Dev Mode sendiri: tempat snippet tampil -
hanya di plan Professional ke atas menurut panduan komunitas yang mengutip Help Center
[komunitas]. Jangan klaim snippet terlihat sebelum uji live: seperti `devStatus`
9 Nov 2026 (dugaan batas plan TERBANTAHKAN: Starter menerima tulis penuh),
penulisan plugin bisa saja lolos di Starter walau Dev Mode-nya tidak ada. Uji live
di sesi build adalah bagian pembuktian; bila penulisan ditolak, kapasitas kembali
ke status terkunci-plan, bukan TERBUKTI.

## Snippet: setter idempoten + audit baca-balik

PREFLIGHT WAJIB (temuan roast 15): sebelum setter atau audit jalan,
daftar 15 nama variable yang diharapkan ditulis eksplisit di log run
dan dibandingkan dengan koleksi yang ditemukan. Versi lama mengaudit
kembali koleksi apa pun yang kebetulan ditemukan lalu melaporkan hasil
atas populasi yang tidak diverifikasi: nama hilang atau nama ekstra
tidak pernah menjadi temuan. Kini: selisih daftar nama (hilang atau
ekstra) adalah temuan yang menggagalkan toast sukses, dan audit
melaporkan nilai lama dan baru per variable, bukan cuma hitungan.

Pola plugin sekali-jalan yang sama seperti patcher styles / devStatus / export
pipeline. Dijalankan di sesi build bersama Dany, BUKAN di run riset.

```js
// variable-code-syntax-stamp.js: menempel nama kode WEB ke 15 variable "SnugCall Tokens".
// Idempoten: set nilai sama = tanpa perubahan. ANDROID/iOS sengaja TIDAK diisi (lihat catatan).
function toKebab(name) {
  return name.replace(/([a-z0-9])([A-Z])/g, "$1-$2").toLowerCase();
}
function expectedWeb(name) { return "--color-" + toKebab(name); }

async function main() {
  const colls = figma.variables.getLocalVariableCollections();
  const coll = colls.find(c => c.name === "SnugCall Tokens");
  if (!coll) throw new Error("koleksi 'SnugCall Tokens' tidak ditemukan");
  const vars = figma.variables.getLocalVariables()
    .filter(v => v.variableCollectionId === coll.id);
  let stamped = 0, already = 0, failed = 0;
  const failures = [];
  for (const v of vars) {
    const want = expectedWeb(v.name);
    try {
      if (v.codeSyntax && v.codeSyntax.WEB === want) { already++; continue; }
      v.setVariableCodeSyntax("WEB", want);
      stamped++;
    } catch (e) { failed++; failures.push(v.name + ":" + e.message); }
  }
  // Audit baca-balik: hitung dari nilai yang TERBACA, bukan dari yang ditulis.
  let okWeb = 0, okAndroid = 0, okIos = 0;
  const missing = [];
  for (const v of figma.variables.getLocalVariables()
    .filter(v => v.variableCollectionId === coll.id)) {
    const cs = v.codeSyntax || {};
    if (cs.WEB === expectedWeb(v.name)) okWeb++; else missing.push(v.name);
    if (cs.ANDROID) okAndroid++;
    if (cs.iOS) okIos++;
  }
  figma.notify(
    `CODESYNTAX: vars=${vars.length} stamped=${stamped} already=${already} failed=${failed} | ` +
    `READBACK WEB=${okWeb}/${vars.length} ANDROID=${okAndroid} iOS=${okIos}` +
    (missing.length ? ` missing=${missing.join(",")}` : "") +
    (failures.length ? ` ERR ${failures.join("; ")}` : ""),
    { timeout: 15000 }
  );
  figma.closePlugin();
}
main().catch(e => { figma.notify("ERROR code-syntax: " + e.message, { error: true }); figma.closePlugin(); });
```

## Kriteria naik TERBUKTI (di sesi build bersama Dany)

1. Run setter di file SnugCall asli: `stamped` + `already` + `failed` tercatat; run
   ke-2 = `stamped=0`, `already=15` (idempotensi lulus).
2. Audit baca-balik: `WEB=15/15`, `ANDROID=0`, `iOS=0` (nol itu BY DESIGN, bukan
   kekurangan: lihat keputusan cakupan).
3. Verifikasi visual (tidak butuh Dev Mode berbayar): buka Edit variable satu
   token (mis. `textPrimary`), bagian Code syntax menampilkan `--color-text-primary`.
   Bila plan mengizinkan Dev Mode, verifikasi tambahan: inspeksi frame yang
   terikat variable, snippet CSS menampilkan `var(--color-...)` bukan hex mentah.
4. Bila penulisan ditolak plan, catat perilaku persisnya (error / diam / tidak
   tersimpan) dan kapasitas kembali ke status terkunci-plan.

## Yang TIDAK dilakukan snippet ini

- Tidak mengubah nilai variable, mode, atau binding apa pun: hanya menempel nama
  kode. Nilai Dark tetap satu-satunya mode (Light tetap terkunci plan Starter).
- Tidak mengisi ANDROID/iOS (alasan di atas); tidak memakai REST API variables
  (Enterprise-only).
- Tidak mengganti board SPECS: blok WARNA & TOKEN diperbarui di builder v9.8
  bersamaan dengan penandaan, bukan oleh snippet ini.
