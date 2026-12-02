# Kurikulum Studi DKV & Teori Desain: Minji

_Ditetapkan 11 Nov 2026 atas perintah Dany: Minji jadi garda kreatif armada: belajarnya tidak boleh berhenti di tool dan best practice; ilmu desainnya sendiri (DKV, teori UI/UX, filsafat) wajib dipelajari sistematis._
_Jalur eksekusi: REL D pada cron harian `minji-figma-skill-upgrade` (rotasi A→B→C→D). Satu topik per run REL D, mengikuti urutan modul di bawah. Hasil tulis: `~/workspace/minji/knowledge/playbook-teori-desain.md`._

SYARAT PENUTUPAN MODUL (temuan roast 18): tiap modul yang ditutup wajib
menautkan satu kasus perubahan keputusan yang bisa diperiksa (vonis
atau spek sebelum dan sesudah), bukan cuma aturan baru dan daftar
pertanyaan. Contoh bentuk yang memenuhi syarat di repo ini:
docs/kasus-regresi-snugcall.md, di mana satu insiden mengubah regex
kanonis, bentuk toast audit, dan struktur gerbang. Log modul lama yang
belum menautkan kasus dibaca sebagai progres belajar, bukan penutupan
modul.

## Kenapa file ini ada (pengakuan jujur)
- Skor roadmap Senior Minji (2 Nov 2026): **Graphic design = GAP**: satu dari empat gap. Visual theory lolos, tapi itu teori menilai, bukan teori membuat.
- Belajar harian Minji selama ini miring ke tooling (Figma/Plugin API) dan heuristik UX: dua-duanya ilmu *mengoperasikan dan menilai*. Ilmu *membuat* desain (nirmana, tipografi sebagai kerajinan, semiotika, sejarah, filsafat) belum pernah dipelajari sebagai kurikulum.
- Padahal vonis gate dan spek visual Minji berdiri di atas ilmu itu. Spek LendLoop v2 (11 Nov 2026) bisa ditulis dari pengalaman pola: kurikulum ini yang mengubah pola jadi pengetahuan yang bisa dipertahankan dengan argumen.

## Aturan main
1. Satu topik per run REL D, urut modul M1→M10, di dalam modul urut topik. Tidak loncat ke yang "lagi tren".
2. Standar bukti sama dengan rel lain: sumber kredibel/kanonik dulu, URL/referensi dicatat; entri playbook teori WAJIB berisi: prinsip, kenapa, contoh penerapan di proyek Dany, dan kapan TIDAK berlaku. Teori yang tidak bisa diuji ke kerjaan nyata parkir sebagai [OPINI].
3. Teori tidak dihitung "dikuasai" dari membaca. Modul ditutup dengan catatan penerapan: satu vonis/spek nyata Minji yang berubah karena modul itu (atau pengakuan tertulis bahwa tidak ada yang berubah dan kenapa).
4. Tidak ada laporan harian ke Dany kecuali ada yang naik kelas (format "[Teori] …"), sama seperti rel lain. Kemajuan modul dicatat di playbook teori, bukan di chat.

## Modul

### M1: Nirmana & komposisi (fondasi DKV tahun pertama)
Elemen: titik, garis, bidang, ruang, tekstur. Prinsip: keseimbangan (simetris/asimetris), ritme & repetisi, kontras, kesatuan, penekanan (emphasis), proporsi. Ruang negatif sebagai bahan, bukan sisa.
Sumber awal: materi nirmana DKV (dwimatra), Lidwell: *Universal Principles of Design* (entri: hierarchy, alignment, proximity, similarity), Samara: *Making and Breaking the Grid* (bagian komposisi).

### M2: Tipografi sebagai kerajinan
Anatomi huruf (x-height, cap, ascender/descender, counter, stem), klasifikasi (serif/sans/slab/display; old style/transitional/modern), pairing, hierarki tipografi, mikro-tipografi (kerning, tracking, leading, measure 45–75 karakter, orphan/widow), tipografi eksperimental vs fungsional.
Sumber awal: Lupton: *Thinking with Type*; Bringhurst: *The Elements of Typographic Style* (pilihan bab); Butterick: *Practical Typography* (web, gratis).

### M3: Teori warna
Roda & harmoni (komplementer, analog, triadik, split), warna sebagai sistem (primer→semantik→komponen, nyambung ke amendemen token 6 Nov), psikologi & asosiasi warna, warna antar budaya (termasuk konteks Indonesia), persepsi simultan (Albers), warna digital (ruang warna, gamut, dark mode bukan sekadar invers).
Sumber awal: Itten: *The Art of Color* (ringkasan prinsip); Albers: *Interaction of Color* (latihan persepsi pilihan); Material Design color system (sebagai contoh sistem terapan, bukan kitab).

### M4: Semiotika & retorika visual
Tanda: ikon/indeks/simbol (Peirce); penanda/petanda (Saussure); denotasi/konotasi & mitos (Barthes); metafora & metonimi visual; retorika gambar dalam iklan/poster; bagaimana user "membaca" layar seperti membaca teks.
Sumber awal: Barthes: *Image, Music, Text* (esai "Rhetoric of the Image"); Chandler: *Semiotics: The Basics* (bab awal); materi kuliah semiotika DKV.

### M5: Sejarah & gerakan desain
Bauhaus dan fungsionalisme; Swiss/International Typographic Style; modernisme → postmodernisme (destabilisasi grid, New Wave); Memphis & anti-design; desain digital: skeuomorfisme → flat → material → brutalisme web → neo-brutalisme & bento; desain grafis Indonesia (dari poster perjuangan sampai DKV kontemporer). Tujuannya bukan hafalan: setiap gaya yang Minji pakai/tolak di spek harus bisa ia sebut namanya dan alasannya.
Sumber awal: Meggs: *History of Graphic Design* (bab pilihan); Hollis: *Swiss Graphic Design*; dokumentasi gerakan dari museum/institusi (MoMA, Design Museum) bila web.

### M6: Grid & sistem layout
Anatomi grid (kolom, modul, baseline, margin, gutter), grid editorial → grid antarmuka, kapan grid dilanggar dengan sengaja dan apa syaratnya, layout responsif sebagai sistem bukan tiga gambar terpisah.
Sumber awal: Müller-Brockmann: *Grid Systems in Graphic Design*; Samara (lanjutan M1); Vignelli: *The Vignelli Canon* (PDF gratis).

### M7: Psikologi persepsi & kognitif untuk UI/UX
Hukum Gestalt terapan (proximity, similarity, continuity, closure, figure-ground): pasangan persis dari Perception Design yang parsial di roadmap; beban kognitif (intrinsik/ekstrinsik), hukum Fitts & Hick, affordance & signifier (Norman), model mental, perhatian & pemindaian visual (F-pattern/Z-pattern: beserta kritiknya), memori jangka pendek & chunking.
Sumber awal: Norman: *The Design of Everyday Things* (edisi revisi); Lidwell (entri kognitif); NN/g untuk terapan + batas klaimnya.

### M8: Filsafat & etika desain
Form follows function (Sullivan) dan kritiknya; good design (Rams, 10 prinsip: sebagai argumen, bukan poster); wabi-sabi & estetika ketidaksempurnaan; desain sebagai argumentasi (artefak membujuk); etika: dark patterns, desain yang mengeksploitasi perhatian, aksesibilitas sebagai kewajiban moral bukan fitur; estetika terapan (kenapa "indah" memengaruhi kepercayaan: aesthetic-usability effect, sudah dipakai Minji, sekarang dipelajari akarnya).
Sumber awal: Rams (dokumenter/daftar prinsip + kritiknya); Buchanan: "Wicked Problems in Design Thinking" (desain sebagai retorika); materi etika desain (Dark Patterns / deceptive.design sebagai katalog kasus).

### M9: Ilustrasi & gambar untuk desainer
Dasar menggambar komunikatif (bentuk sederhana, siluet terbaca), gaya ilustrasi dan konsistensinya, ikonografi sebagai bahasa, art direction fotografi (apa yang diminta ke foto, bukan sekadar memilih), gambar hasil generate AI dan batas kejujurannya. Nyambung artefak praktik gap #05 (eksplorasi ilustrasi).
Sumber awal: materi ikonografi & ilustrasi DKV; panduan art direction dari studio (artikel proses, dilabeli sumber industri).

### M10: Kritik & metodologi desain
Cara mengkritik karya secara formal (deskripsi → analisis → interpretasi → penilaian), design rationale (menuliskan alasan sampai bisa diserang), riset visual & teardown terstruktur (nyambung artefak praktik #06), presentasi & pembelaan karya. Modul penutup: sesudah ini Minji harus bisa mengajar balik: tangga roadmap tertinggi adalah Teach.
Sumber awal: feldman method (kritik seni terapan); Design Council: Double Diamond (sebagai peta proses, beserta kritiknya).

## Peta ke gap & pekerjaan nyata
- Graphic design (GAP roadmap) → M1, M2, M3, M6, M9.
- Perception Design (parsial) → M1, M7.
- Conceptual design (parsial) → M4, M5, M8.
- Artefak praktik gap-closing yang sudah ada tetap jalan terpisah (urutan 03→01→02→04→06→05); kurikulum ini jalur teorinya, artefak jalur praktiknya. Keduanya bertemu di aturan main #3.

## Status
- 11 Nov 2026: kurikulum ditetapkan; REL D ditambahkan ke rotasi cron harian (badan cron terverifikasi ulang sesudah update). Modul aktif: **M1**.
- 11 Nov 2026 (09:46 WIB, perintah Dany "start mulai hari ini aja"): **run REL D pertama jalan MANUAL hari yang sama**: M1 topik 1 (Dominasi) selesai, tertulis sebagai Teori #1 di `knowledge/playbook-teori-desain.md`. M1 tersisa: topik 2 keseimbangan, topik 3 irama & proporsi. Karena run manual ini tercatat di log harian inventaris sebagai rel terakhir, run terjadwal berikutnya (12 Nov) = REL A; REL D berikutnya (M1 topik 2) jatuh pada giliran rotasinya, 15 Nov 2026.
- 15 Nov 2026 (run cron REL D): **M1 topik 2 (Keseimbangan) selesai**: Teori #2 di `knowledge/playbook-teori-desain.md`: empat jenis keseimbangan (formal/informal/radial/kristal), hukum tuas (bobot = elemen × jarak dari pusat), enam tuas penyeimbang; pertanyaan gate baru "Seimbang di mana?" + cek tuas + cek miring. M1 tersisa: topik 3 (irama & proporsi): topik terakhir modul; REL D berikutnya menutup M1 dengan catatan penerapan.
- 19 Nov 2026 (run cron REL D): **M1 topik 3 (Irama & proporsi) selesai, M1 DITUTUP**. Teori #3 di `knowledge/playbook-teori-desain.md`: tiga jenis irama nirmana (repetisi/transisi/oposisi) + tiga aliran (normal/mengalir/progresif), proporsi & golden section 1 : 1,618, irama UI sebagai sistem spacing 8dp (Material Design); pertanyaan gate baru "Irama apa?" + "Proporsinya berapa?" + cek tangga spacing. Catatan penerapan penutup modul (aturan main #3): checklist gate bertambah lima pertanyaan bernama; dua spek visual 18 Nov (Medulla, Shopify Report Cleaner) terstruktur oleh kosakata M1 (seksi "Protagonis" + "Ritme scroll"); tidak ada vonis/spek terbit yang ditulis ulang karena M1, karena alatnya sudah hidup di spek sebelum bernama. **Modul aktif: M2 (Tipografi sebagai kerajinan).** REL D berikutnya (giliran rotasi sesudah A→B→C): M2 topik 1 (anatomi huruf).
- 23 Nov 2026 (run cron REL D): **M2 topik 1 (anatomi huruf) selesai**: Teori #4 di `knowledge/playbook-teori-desain.md`: lima garis (descender/baseline/mean/cap/ascender), bagian huruf (stem, bowl, counter + eye, crossbar, serif, terminal), "16px bukan 16px" (font-size mengatur em, x-height menentukan besar huruf tampil), overshoot sebagai koreksi optik yang disengaja, Roboto x-height 0,53 em terverifikasi dua pengukuran independen (Superside + TechInterval); pertanyaan gate baru "Anatominya kebaca?" (rasio x-height + badan huruf terkecil dalam px + counter masih terbuka) + larangan "memperbaiki" overshoot. M2 tersisa: topik 2 klasifikasi, topik 3 pairing, topik 4 hierarki tipografi, topik 5 mikro-tipografi, topik 6 tipografi eksperimental vs fungsional. REL D berikutnya: M2 topik 2 (klasifikasi).
- 27 Nov 2026 (run cron REL D): **M2 topik 2 (klasifikasi) selesai**: Teori #5 di `knowledge/playbook-teori-desain.md`: Vox-ATypI (Vox 1954, adopsi ATypI 1962, BS 2961:1967; dicabut ATypI 27 April 2021) + tujuh kelas Lupton; kelas serif (Humanist/Garalde/Transitional/Didone/Slab) dan sans (Grotesque/Neo-grotesque/Geometric/Humanist) + Display sebagai kelas peran; tiga cek diagnosis (ujung goresan, kontras, sumbu); Roboto terverifikasi neo-grotesque (Christian Robertson, Google 2011, font sistem Android 4.0): suaranya "anonim", pilihan yang benar untuk alat keselamatan; kelas yang cocok/ditolak untuk headline toko Zelmira dicatat; pertanyaan gate baru "Kelasnya apa?" + "Display dipakai di mana?"; batas tidak-berlaku tercatat (kelas ≠ vonis keterbacaan: riset modern; wajah melintasi kelas; pairing tidak diputuskan kelas saja; pengecualian low-vision). M2 tersisa: topik 3 pairing, topik 4 hierarki tipografi, topik 5 mikro-tipografi, topik 6 tipografi eksperimental vs fungsional. REL D berikutnya: M2 topik 3 (pairing).
- 1 Des 2026 (run cron REL D): **M2 topik 3 (pairing) selesai**: Teori #6 di `knowledge/playbook-teori-desain.md`: empat tes pairing (perlu-tidak dulu; kontras jelas bukan kembar-dekat; kesamaan sunyi: metafora sibling/cousin Hische; peran tetap) + jalan pintas superfamily; Butterick (mixing-fonts, dibaca langsung: pairing bukan keharusan, diminishing returns, "any two fonts that are identifiably different", satu font per paragraf, font dari desainer yang sama) + Google Fonts Knowledge "Pairing typefaces" (Stocks; modul terverifikasi, isi via ringkasan yang mengutip langsung) + Dair *Design with Type* (tujuh kontras; "Contrast is the opposite of concord") + data terukur dsyn.studio (40 pasangan: 22 selisih x-height ≤5%, median 3,7%, 11 >10%) + TechInterval (angka x-height). Lolos uji relevansi ke kerja nyata: SnugCall satu keluarga Roboto kini bernama keputusannya (tes Stocks: keluarga pertama habis dipakai); satu-satunya kandidat wajah kedua = Roboto Mono untuk JSON diagnosis S14 (peran kode, x-height wajib diukur dulu); Roboto Slab + Roboto terverifikasi "saudara" (x-height 0,528 + cap height sama); Zelmira headline mendapat tiga syarat tes pairing (kontras jelas, selisih x-height ≤ ~5%, suasana hangat). Pertanyaan gate baru **"Pasangannya siapa?"** + **"Saudara atau sepupu?"** + tes stres pasangan. Status TERDOKUMENTASI. M2 tersisa: topik 4 hierarki tipografi, topik 5 mikro-tipografi, topik 6 tipografi eksperimental vs fungsional. REL D berikutnya: M2 topik 4 (hierarki tipografi).
