# Poster Lottie: render still dari JSON repo jadi hero Figma

Status: **TERDOKUMENTASI 12 Nov 2026** (run cron REL A: Kapasitas Baru).
Menutup kandidat inventaris #2. Eksekusi + verifikasi menunggu sesi build bersama Dany (run riset dilarang mengubah file Figma). Nol kuota MCP.

CATATAN (putaran perbaikan roast, Desember 2026, temuan 15): fixture
animasi yang bisa dibagikan, PNG hasil, dan fungsi Splash yang teruji
belum ada di repo ini; angka dampak di berkas ini adalah target uji,
bukan hasil yang sudah terjadi. Pemakaian helper gambar pada Splash
lama adalah klaim praktik dari sesi builder, tanpa artefak di repo.

## Masalah yang ditutup

File SnugCall hari ini memakai placeholder berlabel di semua hero animasi: rect `surface` + teks `Lottie · <nama> (placeholder ilustrasi)` (`hero()` di `plugin/code.js`). Animasi aslinya ada di repo (`assets/animations/*.json`, 2,5–15KB, digenerate `scripts/gen-lottie.mjs`) dan dipakai aplikasi sebagai hero onboarding: tapi file desain tidak pernah menunjukkan wujudnya. Kapasitas ini: render SATU frame beku dari JSON repo menjadi PNG, lalu tempel sebagai poster IMAGE di tempat placeholder: memakai pola `img()` + `b64bytes()` yang SUDAH hidup di builder (dipakai logo Splash).

## Sumber

Resmi:
- lottie-web README (airbnb/lottie-web, master, diakses 12 Nov 2026): https://github.com/airbnb/lottie-web: `lottie.loadAnimation({container, renderer, loop, autoplay, animationData | path, name})`; `goToAndStop(value, isFrame)` (isFrame = frame-based, default false = time-based); `getDuration(inFrames)` (true = frame); event `data_ready` (semua bagian animasi termuat), `loaded_images`, `DOMLoaded`, `drawnFrame`; `rendererSettings.context` (canvas 2d milik sendiri) + `preserveAspectRatio`.
- cdnjs bodymovin @ 5.13.0 (ditaut README): https://cdnjs.com/libraries/bodymovin: file build penuh: `https://cdnjs.cloudflare.com/ajax/libs/bodymovin/5.13.0/lottie.min.js` (terverifikasi ada di halaman itu, 12 Nov 2026).

[komunitas]:
- Prototemplate, "Lottie on canvas" (diperbarui 2026-11-10): https://www.prototemplate.com/docs/engineering/lottie: jebakan canvas renderer lottie-web 5.13 yang terbukti dari render: (1) kanvas JANGAN 0×0 saat load (buffer matte dibuat sekali di ukuran kanvas, tidak pernah di-resize); (2) frame 0 banyak animasi KOSONG: jangan jadikan poster; (3) `goToAndStop(frame, true)` bisa dipakai stepping dua renderer untuk perbandingan piksel.

## Bagian 1: Halaman render (satu file HTML, buka di browser apa pun)

Tanpa npm, tanpa build, tanpa kuota. Pilih file `.json` dari repo, render, unduh PNG + salin base64-nya.

```html
<!doctype html><meta charset="utf-8"><title>Render poster Lottie → PNG</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/bodymovin/5.13.0/lottie.min.js"></script>
<p><input type="file" id="f" accept=".json">
<label>Frame % <input id="pct" type="number" value="50" min="0" max="100"></label>
<button id="go">Render</button></p>
<div id="holder"></div>
<pre id="log"></pre>
<img id="prev" style="max-width:360px;border:1px solid #888">
<p><a id="dl" download="poster.png">Unduh PNG</a></p>
<textarea id="b64" readonly rows="4" cols="80" placeholder="base64 PNG muncul di sini"></textarea>
<script>
const log = (...a) => { document.getElementById('log').textContent += a.join(' ') + '\n'; };
let anim = null, canvas = null;
document.getElementById('go').onclick = async () => {
  const file = document.getElementById('f').files[0];
  if (!file) return log('Pilih file .json dulu.');
  const data = JSON.parse(await file.text());
  const W = 720, H = 520; // hero 360x260 @2x: ganti 720x720 untuk splash (lihat Varian)
  const holder = document.getElementById('holder');
  holder.innerHTML = '';
  canvas = document.createElement('canvas');
  canvas.width = W; canvas.height = H; // ukuran FINAL SEBELUM loadAnimation (kanvas 0x0 merusak render: [komunitas])
  holder.appendChild(canvas);
  if (anim) anim.destroy();
  const hasImages = (data.assets || []).some(a => a.p);
  anim = lottie.loadAnimation({
    container: holder, renderer: 'canvas', loop: false, autoplay: false,
    animationData: data,
    rendererSettings: { context: canvas.getContext('2d'), preserveAspectRatio: 'xMidYMid meet' }
  });
  // Tunggu data termuat; bila JSON berisi aset gambar eksternal, tunggu loaded_images (README).
  let ready = false;
  anim.addEventListener(hasImages ? 'loaded_images' : 'data_ready', () => { ready = true; });
  for (let i = 0; i < 100 && !ready; i++) await new Promise(r => setTimeout(r, 50));
  if (!ready) return log('GAGAL: data tidak termuat (cek JSON / aset gambar).');
  const total = anim.getDuration(true); // total frame (README: inFrames=true)
  const pct = Math.min(100, Math.max(0, +document.getElementById('pct').value || 50));
  const frame = Math.max(0, Math.min(total - 1, Math.floor(total * pct / 100)));
  log('totalFrames', total, '-> frame poster', frame);
  let captured = false;
  const capture = (via) => {
    if (captured) return; captured = true;
    const url = canvas.toDataURL('image/png');
    document.getElementById('prev').src = url;
    const dl = document.getElementById('dl'); dl.href = url;
    dl.download = file.name.replace(/\.json$/i, '') + '-poster-f' + frame + '.png';
    document.getElementById('b64').value = url.split(',')[1];
    log('TERTANGKAP via', via, '| base64 chars:', url.length - 22);
  };
  anim.addEventListener('drawnFrame', () => capture('drawnFrame')); // event resmi README
  anim.goToAndStop(frame, true); // frame-based (isFrame=true, README)
  setTimeout(() => capture('timeout-500ms'), 500); // fallback bila drawnFrame tidak menyala
};
</script>
```

Catatan perilaku yang TIDAK diklaim: apakah `goToAndStop` menggambar kanvas secara sinkron TIDAK diverifikasi dari sumber resmi: karena itu snippet menangkap via event `drawnFrame` + fallback timeout 500ms, dan MENCATAT jalur mana yang dipakai di log. Live run yang membuktikan jalur mana yang benar; bila dua-duanya gagal, poster = kanvas kosong dan itu ketahuan dari preview SEBELUM ditempel ke builder.

## Bagian 2: Replace pass di plugin (memakai helper yang sudah ada)

`b64bytes()` + `img(parent, b64, x, y, w, h, name)` sudah ada di `plugin/code.js` (dipakai logo Splash). Poster ditempel sebagai konstanta base64: pola yang sama dengan aset brand (#4 inventaris).

Struktur yang diganti (terverifikasi di `code.js`): `hero()` dipanggil SEBELUM `stackBegin(f, 261)`: band hero + teks placeholder tetap anak absolut frame (y 0–260), di luar kolom auto-layout v8. Jadi pass ini bekerja dari teks placeholder-nya:

```js
// --- Poster Lottie (TERDOKUMENTASI 12 Nov 2026; snippet snippets/lottie-poster-still.md) ---
const LOTTIE_POSTERS = {
  // "welcome.dark":      { frame: 42, b64: "iVBOR... (tempel dari halaman render)" },
  // "permission.dark":   { frame: 38, b64: "..." },
  // "notification.dark": { frame: 51, b64: "..." },
  // "hold.dark":         { frame: 47, b64: "..." },
  // "splash.dark":       { frame: 30, b64: "..." }, // varian Splash, lihat bawah
};
function posterPass() {
  let replaced = 0, missing = [];
  const holders = figma.currentPage.findAll(n => n.name === "placeholder-hero");
  const already = figma.currentPage.findAll(n => n.name.indexOf("hero-poster (Lottie") === 0).length;
  for (const t of holders) {
    const name = t.characters.replace(/^Lottie · /, "").replace(/ \(placeholder ilustrasi\)$/, "");
    const p = LOTTIE_POSTERS[name];
    if (!p) { missing.push(name); continue; }
    const parent = t.parent;
    const h = (t.y + 10) * 2; // teks placeholder di h/2-10 (hero())
    const band = parent.children.find(n => n.type === "RECTANGLE" && n.x === 0 && n.y === 0
      && n.width === 360 && Math.abs(n.height - h) < 1);
    if (!band) { missing.push(name + " (band tidak ketemu)"); continue; }
    const r = img(parent, p.b64, band.x, band.y, band.width, band.height,
      "hero-poster (Lottie " + name + " @frame " + p.frame + ")");
    parent.insertChild(parent.children.indexOf(band), r); // kembalikan z-order ke posisi band
    t.remove(); band.remove();
    replaced++;
  }
  figma.notify("POSTER: replaced=" + replaced + " already=" + already + " missing=" + JSON.stringify(missing));
}
```

## Cakupan & angka audit

Hero (5 band, semua 360×260, render 720×520):

| Layar | Lottie | Render |
|---|---|---|
| S01 / Welcome | welcome.dark | 720×520 |
| S02 / Overlay permission | permission.dark | 720×520 |
| S03 / Notification | notification.dark | 720×520 |
| S04 / Practice intro | hold.dark | 720×520 |
| S02 / State: Returned without grant | permission.dark (sama) | pakai ulang poster S02 |

Audit baca-balik (kriteria TERBUKTI, di sesi build): node `hero-poster (Lottie*` = 5; `placeholder-hero` sisa = 0; run ke-2 `replaced=0, already=5`; tiap poster dicek visual di screenshot (bukan cuma nama node).

Varian Splash: `splash.dark` adalah rings di belakang BrandMoment: render 720×720, ganti DUA ellipse `placeholder-rings (Lottie splash.dark)` (360 & 272, di `splash()`) dengan SATU `img()` 360×360 di kotak ellipse luar (x=0, y=220: turunan dari `ellipse(f, 180, 400, 360, 360)` di `code.js`). Audit: ellipse `placeholder-rings` sisa = 0, node `hero-poster (Lottie splash.dark*` = 1.

## Batas (jujur)

- Still = SATU frame beku, bukan animasi hidup: Figma tidak memutar Lottie. Poster TIDAK menggantikan Lottie di aplikasi; ia hanya representasi visual di file desain supaya Dany + engineer melihat wujud hero yang sebenarnya, bukan label.
- Frame poster default 50% total frame; frame 0 sering kosong [komunitas]. Tiap poster WAJIB dicek visual di preview halaman render sebelum ditempel: frame tengah yang kosong/tanggung digeser manual (catat frame akhirnya di konstanta).
- Bila JSON berisi aset gambar eksternal (`assets[].p`), tunggu `loaded_images`; bila aset gagal load, frame bisa kosong: ketahuan dari preview.
- Bila animasi memakai repeater dan objek `animationData` yang sama dipakai ulang di `loadAnimation` berkali-kali, deep-clone dulu (catatan README): halaman ini load sekali per file, jadi bukan masalah di sini.
- Ukuran: PNG 720×520 base64 dicatat per poster di konstanta; bila satu poster >~150KB base64, pertimbangkan turun ke 540×390 (1.5x): keputusan di sesi build, bukan di sini.
- `preserveAspectRatio: 'xMidYMid meet'` = seluruh animasi terlihat utuh (ada bar transparan bila rasio komposisi ≠ 720:520). `slice` memotong tepi: JANGAN pakai kecuali komposisi memang full-bleed.

## Dampak konkret

Build v9.8: 5 hero onboarding + Splash tidak lagi placeholder berlabel: poster adalah frame ASLI animasi repo (bukan gambar karangan), ditempel dengan pola `img()` yang sudah terbukti di file yang sama; audit memberi angka cakupan poster (5/5 hero, 1/1 splash). Menutup gap "poster Lottie" yang tercatat jujur di log eksekusi 2 Nov 2026.

## Kriteria TERBUKTI

Render 5 poster (+1 splash) dari JSON repo ASLI di mini + replace pass jalan di file SnugCall asli + audit read-back 5/5 hero-poster, 0 placeholder-hero, run ke-2 0 replace + screenshot tiap hero diverifikasi visual oleh Minji.
