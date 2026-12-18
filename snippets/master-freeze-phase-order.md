# Master beku sebelum instance dibaca - urutan fase builder

Efisiensi #19 (19 Des 2026, run cron REL B). Status: TERDOKUMENTASI.
Sumber resmi: Figma Plugin API, halaman InstanceNode
(https://developers.figma.com/docs/plugins/api/InstanceNode), kotak
caution di kepala halaman, dibaca 19 Des 2026:

> Updating an InstanceNode when a ComponentNode changes has the potential
> to be slow. Try to avoid access patterns that involve alternating
> between writing to a ComponentNode and then reading from an
> InstanceNode of that ComponentNode.

## Aturan

Satu run builder punya empat fase berurutan, tidak boleh diselang-seling:

1. **Fase master** - semua tulis ke ComponentNode selesai di sini:
   `mkComp`, isi anak master, `combineAsVariants` (inventaris #23),
   binding variable di dalam master (inventaris #31 lewat `al()`),
   `addComponentProperty`. Sesudah fase ini master BEKU.
2. **Fase instance** - `place()` / `createInstance()` untuk semua layar.
3. **Fase override** - tulis characters/fills/strokes/visible per
   instance + baca tinggi instance (`t.height`, `lb.height`) untuk
   hitung layout layar berikutnya.
4. **Fase audit** - baca-saja (verify-all, Efisiensi #12).

Yang dilarang: menulis master sesudah ada instance yang dibaca, lalu
membaca instance lagi. Pola patcher yang mengubah satu master lalu
langsung memeriksa instance-nya, berulang per komponen, adalah pola
selang-seling persis yang diperingatkan dokumentasi. Patcher master
wajib menyelesaikan SEMUA tulis master dulu, baru satu pass baca
instance.

## Keadaan builder hari ini (diukur 19 Des 2026)

`code.js` v9.6 (1583 baris) sudah patuh secara struktur: `main()`
memanggil `buildComponents(p2)` sebelum `cover(p1)` dan semua builder
layar, jadi 9 master selesai sebelum instance pertama dibuat. File
live punya 221 instance (audit 7 Nov 2026: 41+45+5+30+100 per alur),
jadi biaya pola selang-seling, kalau masuk, dibayar ratusan kali.

Risiko masuknya bukan di builder sekarang, tapi di pass v9.8 yang
sudah direncanakan dan semuanya menyentuh master: variants
`combineAsVariants` (#23), binding spacing/radius di dalam `al()`
komponen (#31), dan properti komponen. Ketiganya wajib masuk fase
master di dalam `buildComponents`, bukan jadi patcher terpisah yang
mengubah master di file yang instance-nya sudah jadi lalu membaca
instance untuk verifikasi per komponen.

## Cek statis sebelum run (tanpa membuka Figma)

```bash
# 1. buildComponents harus dipanggil sebelum builder layar pertama di main()
grep -n "buildComponents(p2)\|cover(p1)\|splash(COL" code.js
# 2. tidak ada mkComp / combineAsVariants di luar buildComponents
grep -n "mkComp(\|combineAsVariants" code.js
# 3. tidak ada tulis master (COMP.<nama>.<properti> =) di luar fase master
grep -n "COMP\.[a-zA-Z]*\.[a-zA-Z]* =" code.js
```

Cek 2 dan 3: semua hasil wajib berada di dalam rentang baris
`buildComponents`. Hasil di luar rentang itu adalah pelanggaran fase,
bukan gaya.

## Batas jujur

- Dokumentasi resmi tidak memberi angka biaya; "potential to be slow"
  adalah satu-satunya klaim resmi. Aturan ini mencegah pola yang
  diperingatkan, bukan mengklaim persen percepatan.
- Membaca instance sesudah fase master selesai tetap membayar biaya
  sinkronisasi pertama; yang dihindari adalah membayarnya berulang
  tiap selang-seling.
- Override per instance (fase 3) bukan tulis master dan tidak
  dilarang; yang dilarang hanya mengubah ComponentNode di tengah
  fase instance/override/audit.
- Pengecualian sah: uji sekali-jalan yang memang meneliti satu master
  (mis. uji devStatus 9 Nov) boleh selang-seling, karena tujuannya
  pembuktian, bukan kecepatan rebuild.

## Kriteria TERBUKTI

Rebuild v9.8 penuh dengan pass variants + binding number variables
masuk fase master: cek statis 1-3 bersih, audit lama identik
(57 frame, CTA 150/0, wiring 25, styles 1003/1005), dan `phaseMs`
(Efisiensi #18) tercatat per fase supaya biaya fase master vs
instance terlihat angkanya, bukan rasa.
