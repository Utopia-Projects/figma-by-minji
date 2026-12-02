# Traversal cepat: `figma.skipInvisibleInstanceChildren = true`

Status: TERDOKUMENTASI 4 Nov 2026 (run cron REL B: Efisiensi). Belum dieksekusi
di file (run riset dilarang mengubah file Figma); pakai pertama kali di plugin
audit/dump berikutnya, lalu naik TERBUKTI bila traversal terasa lebih cepat
tanpa angka audit yang berubah.

BATAS CAKUPAN PER AUDITOR (temuan roast 15): flag ini TIDAK berlaku
seragam. Auditor yang membandingkan baseline (audit CTA, verify-all,
sensus styles) wajib membiarkannya MATI, karena flag mengubah populasi
node yang terlihat dan menggeser denominator baseline. Dump dan probe
sekali jalan boleh menyalakannya. Tabel per auditor ini menggantikan
kesan lama bahwa satu aturan traversal berlaku buat semua: bila ragu,
flag mati dan catat alasannya di log run.

## Sumber resmi (URL dicatat, bukan karangan)

- `figma.skipInvisibleInstanceChildren: boolean`: bila aktif, semua properti
  dan method node melewati node tak tampak (dan turunannya) di dalam instance.
  "This makes operations like document traversal much faster."
  Default: `true` di Dev Mode, `false` di Figma dan FigJam: jadi di Figma
  Desktop (jalur Minji selama ini) flag ini MATI kecuali di-set eksplisit.
  https://developers.figma.com/docs/plugins/api/properties/figma-skipinvisibleinstancechildren/
- Efek yang didokumentasikan di halaman yang sama bila flag aktif:
  `children` dan method seperti `findAll` MENGECUALIKAN node-node itu;
  `figma.getNodeByIdAsync` mengembalikan null; `figma.getNodeById` null;
  mengakses properti node tak tampak yang sudah dipegang MELEMPAR error.
  Keuntungan terukur yang diklaim dokumen: `findAll`/`findOne` sampai
  beberapa kali lebih cepat, `findAllWithCriteria` sampai ratusan kali lebih
  cepat, pada dokumen besar yang punya banyak anak instance tak tampak.
  Halaman yang sama, paragraf terakhir.

## Kenapa ini nyambung ke kerjaanku (bukan teori impor)

Plugin audit/dump/census-ku (v7 audit reaksi, audit3 sensus kolom, dump teks
roadmap, census 44 kelas) semuanya traversal seluruh file: 57 frame layar,
1005 teks, 9 komponen yang di-instance di puluhan frame. Setiap instance
membawa anak-anaknya ke traversal: termasuk lapisan tak tampak di dalam
komponen (lapisan varian/disabled yang disembunyikan). Itu persis beban yang
disebut dokumen: "large documents with tens of thousands of nodes where a
call to findAll might come across many of these invisible instance children."
File SnugCall belum puluhan ribu node, jadi klaimnya di sini = traversal
lebih murah di audit/dump berikutnya, BUKAN janji "ratusan kali": angka
ratusan kali itu milik dokumen besar, bukan milikku, jangan diklaim.

## Snippet: baris pertama plugin traversal baca-saja

```js
// Baris PERTAMA main(), SEBELUM findAll / children / getNodeById apa pun.
// Alasan: sekali flag aktif, node tak tampak di dalam instance tidak bisa
// lagi diakses: referensi yang sudah dipegang sebelum flag aktif pun
// melempar error saat propertinya dibaca. Jadi: flag dulu, traversal kemudian.
figma.skipInvisibleInstanceChildren = true;

// Sesudahnya traversal biasa jalan lebih murah, mis.:
//   const texts = figma.currentPage.findAll(n => n.type === "TEXT");
//   const frame = figma.currentPage.findOne(n => n.name === "S01 / Sambutan (Dark)");
```

## Kapan PAKAI vs kapan JANGAN (aturan pemakaian, bukan sekadar snippet)

PAKAI di plugin baca-saja yang pertanyaannya tentang pohon TAMPAK:
dump teks, findFrame lookup, cek tabrakan bounding-box antar sibling,
audit reaksi/wiring, probe. Di sinilah kecepatan traversal dibayar tanpa
mengubah jawaban.

JANGAN di:
- Census / audit cakupan Text Styles: angkanya HARUS sebanding dengan
  baseline 1005 teks (3 Nov: 1003 nempel / Roboto-belum 0). Flag aktif
  mengubah denominator (anak instance tak tampak hilang dari hitungan),
  jadi perbandingan ke baseline jadi bohong. Census tetap flag MATI.
- Builder / patcher yang MENULIS ke anak instance atau butuh node
  tersembunyi (mis. lapisan state yang sengaja hidden). Patcher styles
  memang sudah melewati anak instance, tapi aturan umumnya: kalau plugin
  butuh menyentuh node tak tampak, flag ini dilarang.
- Plugin apa pun yang sudah memegang referensi node sebelum flag di-set
  (risiko throw): solusinya struktural: flag = baris pertama main().

## Verifikasi di sesi build berikutnya (termurah dulu)

1. Plugin audit/dump yang sama, flag aktif: hasil (jumlah frame, reaksi,
   tabrakan) IDENTIK dengan run flag-mati: kecuali kolom yang memang
   sengaja menghitung pohon tampak saja, yang wajib dilabeli begitu.
2. Bila hasil berbeda, flag yang salah tempat: matikan, dan catat plugin
   itu ke daftar JANGAN (bukan memaksa angka supaya cocok).
3. Baru sesudah 1 lulus, status naik TERBUKTI di playbook + inventaris.
