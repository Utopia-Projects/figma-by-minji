# Adopsi: make-interfaces-feel-better (jakubkrehel)

Sumber: github.com/jakubkrehel/make-interfaces-feel-better, lisensi MIT, commit 10f53d8. Diberikan Dany 10 Des 2026. Skill lengkap tersimpan di ~/workspace/custom-skills/make-interfaces-feel-better/ (SKILL.md + typography, surfaces, animations, icons, performance). Catatan ini yang mengikat ke kerja Minji: prinsip mana yang masuk kriteria gagal spek dan checklist review, mana yang sudah ada, mana yang tidak dipakai.

## Masuk kriteria gagal spek (angka keras, bisa diuji)

1. Radius konsentris: radius luar = radius dalam + padding. Elemen bersarang yang radiusnya tidak mengikuti rumus ini adalah cacat, bukan selera.
2. Area sentuh minimum 44x44 px konteks sentuh/mobile, 40x40 px desktop padat. Boleh diperluas pseudo-element; area dua elemen tidak boleh tumpang tindih.
3. Angka yang berubah dinamis wajib tabular-nums supaya tidak ada layout shift.
4. Judul text-wrap balance, teks badan text-wrap pretty.
5. Outline gambar 1px hitam murni oklch(0 0 0 / 0.1) di mode terang, putih murni oklch(1 0 0 / 0.1) di mode gelap. Outline berwarna netral bertinta dilarang: terbaca kotor di tepi gambar.
6. Stroke ikon mengikuti bobot teks di sebelahnya: 1.5px di samping teks reguler 400, 2px di samping semibold 600. Satu bobot stroke per set ikon, tidak campur library di satu permukaan.
7. Scale on press 0.96 persis, tidak pernah di bawah 0.95.

## Masuk checklist review permukaan

- Penyelarasan optik mengalahkan geometris: tombol berikon, segitiga play, ikon asimetris wajib disesuaikan manual. (Sudah jadi prinsip rumah; contoh DontBlockYourAds: glif Cakram D memang digeser kanan dari pusat optik atas vonis mata Dany.)
- Bayangan untuk elevasi, border untuk struktur. Border yang cuma bikin kedalaman diganti box-shadow berlapis transparan; border penanda struktur atau state tetap.
- Animasi state interaktif wajib bisa diinterupsi: CSS transition, bukan keyframes. Keyframes hanya buat sekuens sekali jalan.
- Animasi masuk dipecah per potongan semantik, stagger sekitar 100ms, hanya buat kemunculan jarang yang urutannya mengomunikasikan hierarki. Interaksi rutin frekuensi tinggi tidak di-stagger.
- Animasi keluar lebih lembut dari masuk: translateY kecil tetap, bukan setinggi elemen; ease-out dua duanya.
- Animasi ikon kontekstual pakai opacity, scale 0.25 ke 1, blur 4px ke 0; spring bounce selalu 0.
- Review gerak diperlambat: putar animasi di 10 persen kecepatan dan jalan semua state (hover, focus, active, loading, empty). Yang terasa janggal di 10 persen adalah yang salah halus di kecepatan penuh. Ini masuk metode gate visual Minji.
- Tidak ada transition all; sebut properti persisnya. will-change hanya transform, opacity, filter, dan hanya bila ada stutter frame pertama.
- Font smoothing antialiased di root layout macOS.

## Sudah ada di playbook rumah (tidak diduplikasi)

- Area sentuh minimum dan angka tabular sudah dikenal dari best practice Android-first; yang baru dari skill ini angka desktop 40px dan larangan tumpang tindih area.
- Penyelarasan optik sudah prinsip rumah sejak logo dan ikon.

## Batas pakai

- Skill ini ditulis buat kode frontend web. Di meja Minji dia dipakai sebagai sumber angka kriteria gagal dan checklist review, bukan pengganti spek: spek tetap menyebut nilai yang dipilih per permukaan, skill ini yang memberi nilai bawaannya.
- Nilai persis (0.96, 100ms, 0.25) adalah bawaan yang bisa digeser per permukaan dengan alasan tertulis, bukan hukum. Yang tidak bisa digeser tanpa alasan: rumus radius konsentris, area sentuh minimum, tabular-nums buat angka dinamis.
