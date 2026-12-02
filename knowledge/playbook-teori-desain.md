# Playbook Teori Desain: Minji

_Hasil tulis REL D (studi DKV & teori desain). Kurikulum: `knowledge/kurikulum-studi-dkv.md`. Format entri baku: prinsip: kenapa: penerapan di proyek Dany: kapan TIDAK berlaku. Teori yang belum teruji ke kerjaan nyata berstatus [OPINI] dan tidak dicampur ke entri terbukti._

KARTU OPERASIONAL (temuan roast 18): berkas ini pendalaman, bukan
gerbang. Butir teori dan UX yang mengikat saat bekerja diringkas
sebagai kartu pemeriksaan di SKILL.md (bagian 1 sampai 6, ID bagiannya
stabil) dengan bukti yang diminta per butir. Bila isi berkas ini dan
SKILL.md berbeda bunyi, yang berlaku SKILL.md, dan selisihnya dicatat
sebagai pekerjaan dokumentasi.

---

## Teori #1: Dominasi: satu pusat perhatian per permukaan (M1 Nirmana & komposisi, topik 1)
_Tanggal: 11 Nov 2026 (run manual perdana REL D, atas perintah Dany: tidak menunggu jadwal besok). Status: TERDOKUMENTASI: alatnya sudah gue pakai di spek sebelum teorinya gue pelajari; mulai sekarang ia bernama, terukur, dan masuk checklist gate._

### Prinsip
Tiap komposisi wajib punya tepat **satu dominasi** (dominasi = *center of interest / focal point / eye catcher*): elemen yang pertama ditangkap mata. Dominasi dibangun lewat perbedaan yang disengaja pada tuas persepsi hierarki: posisi, ukuran, warna, jenis kontrol (tombol vs tautan), dan perlakuan elemen. Di bawah dominasi, sisanya adalah irama: pengulangan unsur yang cukup mirip untuk dibaca sebagai satu keluarga (transisi/kemiripan melahirkan harmoni; repetisi persis melahirkan monoton).

### Kenapa
- Tanpa dominasi, pembaca tidak tahu mulai dari mana: semua elemen berteriak sama keras = tidak ada yang terdengar. Hierarki visual adalah persepsi kepentingan relatif; sesudah konsistensi, ia faktor terbesar antarmuka yang efektif.
- Kembarannya equally penting: irama yang benar membuat dominasi terbaca. Pengulangan yang ajeg dan runtut adalah latar yang membuat satu penyimpangan berarti. Kalau latarnya sendiri berisik (semua beda), penyimpangan tidak lagi terbaca sebagai penekanan.

### Penerapan di proyek Dany (contoh nyata, bukan rencana)
- **Spek LendLoop v2 (ditulis pagi ini, sebelum entri ini):** aturan "satu aksi primer per kartu/panel" adalah dominasi yang belum bernama. Wujud tuasnya lengkap di sana: CTA hero = dominasi landing (ukuran + warna `--action` + jenis kontrol tombol); badge status v1 gue vonis "enam warna pastel berteriak sama keras" karena melanggar dari dua arah: dominasi hilang karena semuanya menonjol, dan irama rusak karena keluarga status tidak berbagi tata (teks/latar pasangan token sekarang memperbaikinya). Strip status + baris overdue yang "berteriak" di My Requests = dominasi lokal yang disengaja: di panel itu, keterlambatan memang harus jadi pusat perhatian.
- **CloneProof (arah visual terkunci):** doktrin §8 "satu aksi primer sehalaman" + Vermilion hanya untuk tuduhan/penanda: dominasi yang dijaga dengan rationing warna: warna penekanan cuma kuat karena ia langka.
- **SnugCall:** DESIGN.md "tepat satu primary action per layar": aturan yang sama dari arah produk. Gate still Cicak juga diam-diam memakai ini: yang gue hitung (spot/jari/ekor) adalah *kesatuan keluarga karakter* (irama antar-frame), dan yang gue tolak (tongue melengkung, spot ke-4) adalah unsur yang merusak kesatuan itu.

### Aturan gate baru (dampak konkret, berlaku mulai vonis berikutnya)
Dua pertanyaan bernama masuk checklist penilaian render gue:
1. **"Apa dominasi permukaan ini?"**: kalau gue tidak bisa menyebutnya dalam satu napas (elemen + tuasnya), atau ada dua kandidat sama kuat, itu temuan gate.
2. **"Apa iramanya?"**: keluarga elemen yang berulang (kartu, badge, baris) harus berbagi tata yang sama; satu anggota keluarga yang menyimpang tanpa maksud = temuan; penyimpangan *dengan* maksud harus bisa dibaca sebagai penekanan, bukan kesalahan.

### Kapan TIDAK berlaku
- **Permukaan data padat yang memang egaliter:** tabel admin (LendLoop §4.6) dan ledger: di sana tidak boleh ada satu baris yang "berteriak" kecuali status pengecualian (overdue). Hierarki tetap ada di level kolom/judul, tapi dominasi per-baris dilarang: semua baris setara adalah *fitur* alat kerja.
- **Keadaan darurat multi-sinyal langka:** bila dua hal sama-sama kritis dan bersamaan (mis. overdue + gagal bayar), memaksakan satu dominasi menyembunyikan yang kedua. Solusinya bukan dua dominasi visual, tapi urutan: satu dominasi + satu penanda keras sekunder (ikon + teks), bukan dua warna berteriak.
- **Dominasi bukan berarti terbesar:** di permukaan teks panjang (dokumen, chat), posisi dan perlakuan bisa mengalahkan ukuran. Memaksa elemen terbesar selalu menang menghasilkan poster, bukan antarmuka.

### Sumber
- Prabadewanti, H. N.: "Nirmana, Sebagai Dasar Seni Rupa", PS. DKV ISI Denpasar (repo.isi-dps.ac.id/1231/1/Nirmana,_sebagai_dasar_seni_rupa.pdf): definisi nirmana; unsur titik/garis/bidang/ruang/warna/tekstur; prinsip irama (repetisi/transisi/oposisi), kesatuan, keseimbangan, proporsi, dominasi ("Center of Interest, Focal Point, Eye Catcher"). Mengutip Kusrianto, *Pengantar Desain Komunikasi Visual* (2007).
- Lidwell, Holden & Butler: *Universal Principles of Design*, entri "Hierarchy" (hal. 104): "Hierarchical organization is the simplest structure for visualizing and understanding complexity." Dikutip dalam Schlatter & Levinson: *Visual Usability* (2013), Bab 2 "Hierarchy" (oreilly.com/library/view/visual-usability/9780123985361/xhtml/CHP002.html): hierarki visual = persepsi kepentingan relatif; dipengaruhi posisi, ukuran, warna, jenis kontrol, perlakuan; "after consistency, visual hierarchy is the biggest factor … in creating effective application interfaces."

---

## Teori #2: Keseimbangan: bobot visual di sekitar sumbu (M1 Nirmana & komposisi, topik 2)
_Tanggal: 15 Nov 2026 (run cron REL D). Status: TERDOKUMENTASI: alatnya sudah gue pakai diam-diam di spek (kolom tengah SnugCall, hero asimetris); mulai sekarang ia bernama, terukur, dan masuk checklist gate._

### Prinsip
Keseimbangan adalah **distribusi bobot visual** sehingga komposisi terasa mantap dan stabil: **tanpa meniadakan dominasi** (aksentuasi/klimaks tetap boleh ada; seimbang bukan berarti rata). Setiap elemen: gambar, teks, warna, bahkan ruang kosong: punya bobot yang dirasakan mata, dan jumlah bobot itu menentukan apakah komposisi berdiri tegak atau miring ke satu sisi.

Empat jenisnya:
1. **Formal/simetris**: bobot sama di kedua sisi sumbu (kiri-kanan atau atas-bawah). Kesan: tenang, megah, statis, resmi. Simetri bisa absolut (cermin persis) atau aproksimasi (hampir sama, sedikit variasi melunakkan kekakuan).
2. **Informal/asimetris**: bobot berbeda tapi seimbang. Kesan: dinamis, bebas, modern. Hukum yang mengaturnya adalah **tuas**: bobot visual = besar elemen × jaraknya dari pusat. Elemen kecil yang jauh dari sumbu bisa mengimbangi elemen besar yang dekat sumbu; warna jenuh kecil bisa mengimbangi bidang netral yang luas.
3. **Radial/sentral**: unsur memancar dari satu pusat. Pusat adalah titik perhatian utama; unsur pinggir mengulang teratur mengelilinginya. Daya konsentrasi paling kuat, risikonya kaku bila pusatnya lemah.
4. **Kristal/all-over**: pengulangan seragam unsur sejenis di seluruh permukaan, tanpa pusat dan tanpa dominasi. Keseimbangan diukur dari keseragaman modul, bukan dari sumbu.

Enam tuas penyeimbang (dari mana bobot datang): **warna** (cerah/jenuh vs luas gelap), **bentuk** (rumit vs polos), **posisi** (jarak dari sumbu), **nilai** (terang-gelap), **tekstur/kepadatan**, **arah pandang mata** (elemen yang "menunjuk" menarik bobot ke arahnya). Dan satu peringatan Arnheim: tidak ada penempatan yang netral: setiap elemen yang diletakkan memengaruhi bidang, dan bidang itu balik memengaruhi elemen.

### Kenapa
- Manusia merasakan ketidakseimbangan sebagai **kejanggalan fisik**: lukisan yang miring di dinding mengganggu pikiran dan emosi: komposisi yang miring membuat mata "jatuh" ke sisi yang berat dan mengabaikan sisi lain. Hierarki yang sudah dibangun Teori #1 rusak bukan karena dominasinya salah, tapi karena lantainya miring.
- Keseimbangan adalah **prasyarat dominasi terbaca**: kalau latarnya sendiri miring, satu penyimpangan tidak terbaca sebagai penekanan: ia terbaca sebagai kesalahan. Dominasi butuh lantai yang stabil untuk berdiri.
- Di antarmuka, ketidakseimbangan = **beban kognitif ekstra**: mata bekerja lebih keras untuk menstabilkan apa yang dilihat, dan layar yang seimbang terasa lebih bisa dipercaya (trust). Sebaliknya, simetri yang dipaksakan di semua tempat membunuh ketegangan: formal itu statis dan resmi; ada permukaan yang butuh dinamis.

### Penerapan di proyek Dany (contoh nyata, bukan rencana)
- **SnugCall (57 layar):** kolom auto-layout lebar 312 di frame 360 (margin 24 kiri-kanan, v8) adalah keseimbangan **formal bawaan**: sumbu vertikal di tengah, bobot kiri-kanan identik. Itu sebabnya layar-layar yang padat tetap terasa tenang: lantainya simetris, jadi perhatian bisa jatuh ke dominasi per layar (satu primary action, Teori #1). **Splash:** logo 200×200 di tengah layar = keseimbangan **sentral**: pusat perhatian dan pusat keseimbangan adalah titik yang sama; dominasi dan sumbu menyatu.
- **LendLoop v2 (spek):** hero memakai keseimbangan **informal**: massa visual besar di satu sisi diimbangi headline + CTA di sisi lain. Aturan tuasnya: kalau sisi visual lebih berat, sisi copy harus dinaikkan bobotnya (ukuran headline, warna `--action`), bukan ditambah elemen. Tabel admin §4.6 adalah keseimbangan **kristal**: semua baris berbobot sama, tanpa pusat: itu fitur alat kerja, bukan cacat (sudah diputuskan di Teori #1: dominasi per-baris dilarang di sana).
- **CloneProof (§8):** Vermilion yang langka adalah tuas warna: satu warna jenuh kecil, jauh dari pusat, mengimbangi bidang netral yang luas: bobot kecil × jarak jauh = seimbang.
- **Zelmira / Kesan (hero resep Nephis):** protagonis besar satu sisi vs copy sisi lain: keseimbangan informal yang harus **dihitung** (bobot visual vs copy), bukan ditebak dari rasa. Kalau protagonis terlalu berat, copy tenggelam meski dominasinya benar.

### Aturan gate baru (dampak konkret, berlaku mulai vonis berikutnya)
Pertanyaan bernama ketiga masuk checklist penilaian render gue:
1. **"Seimbang di mana?"**: sebut jenis keseimbangannya (formal / informal / radial / kristal) **dan** sumbunya. Kalau gue tidak bisa menyebut keduanya dalam satu napas, itu temuan gate.
2. **Cek tuas, bukan rasa**: elemen kecil yang jauh dari sumbu vs elemen besar dekat sumbu: hitung bobotnya (ukuran, warna, jarak). "Kayaknya seimbang" bukan jawaban.
3. **Cek miring**: layar yang berat ke satu sisi (top-heavy / bottom-heavy) tanpa maksud = temuan. Berat yang disengaja ke arah aksi harus bisa dijelaskan sebagai dominasi (Teori #1), bukan kecelakaan.

### Kapan TIDAK berlaku
- **Ketidakseimbangan disengaja sebagai retorika:** layar yang "miring" ke CTA: bobot sengaja condong ke aksi. Bedakan dari kecelakaan dengan satu tes: ada dominasi bernama (Teori #1) yang menjelaskan kemiringannya, atau tidak ada.
- **Permukaan kristal** (grid kartu setara, pola latar, ledger): tidak ada pusat: keseimbangan diukur dari keseragaman modul, bukan dari sumbu. Menuntut sumbu di sana adalah salah alat ukur.
- **Ketegangan yang dibutuhkan:** poster/hero yang sengaja tegang dan dinamis: keseimbangan informal tetap berlaku, tapi "tenang" bukan targetnya. Yang dicek adalah bobotnya seimbang, bukan suasananya tenang.
- **Keseimbangan ≠ simetri:** memaksa simetri di semua layar membunuh ketegangan yang dibutuhkan (formal = statis, resmi). Simetri adalah satu dari empat jenis, bukan definisi keseimbangan.

### Sumber
- Supriyono: *Desain Grafis Komunikasi* (buku SMK Seni & Pariwisata, via 123dok): keseimbangan formal = tenang, megah, statis, resmi; informal = dinamis; faktor posisi, perpaduan antar elemen, besar-kecil elemen, kehadiran pada luas bidang; Arnheim: tiap elemen yang diletakkan memengaruhi bidang dan sebaliknya; "bobot elemen setelah disusun memberi kesan mantap dan tepat pada tempatnya." URL: https://text-id.123dok.com/document/1y9jxoprq-keseimbangan-balance-buku-smk-seni-dan-pariwisata-teknik-grafis-komunikasi-jilid-1-pdf.html
- Supriyono (2010:87), dikutip dalam tesis Binus (library.binus.ac.id): dua pendekatan: formal (sama berat kiri-kanan/atas-bawah secara simetris) vs informal/asimetris (unsur tidak sama tapi terasa seimbang).
- Digital School: "Simmetria, asimmetria, radiale, cristallizzato: l'equilibrio nel graphic design" (2026-11-11) [blog industri/sekolah desain]: empat jenis termasuk radial & kristal; hukum tuas (bobot visual tergantung elemen dan jaraknya dari pusat); simetri absolut vs aproksimasi; enam tuas penyeimbang (warna, bentuk, posisi, nilai, tekstur, arah pandang). URL: https://www.digitalschool.com/blog/simmetria-asimmetria-radiale-cristallizzato-equilibrio-nel-graphic-design/
- Lidwell, Holden & Butler: *Universal Principles of Design*, entri "Balance" (via ringkasan daring): distribusi bobot visual untuk stabilitas dan struktur; simetris = formal dan teratur, asimetris = dinamis dan menarik: pilihan tergantung konteks.
- "Prinsip desain (keseimbangan & proporsi)" (academia.edu, 2018): keseimbangan = stabilitas/kesan daya tarik sama antar bagian **tanpa meniadakan aksentuasi/klimaks**; empat jenis termasuk sentral/radial dan kontras.

---

## Teori #3. Irama & proporsi: pola yang bergerak, ukuran yang terasa benar (M1 Nirmana & komposisi, topik 3, penutup modul)
_Tanggal: 19 Nov 2026 (run cron REL D). Status: TERDOKUMENTASI. Alatnya sudah gue pakai di spek (ritme scroll di dua spek 18 Nov, skala tipe SnugCall); mulai sekarang ia bernama, terukur, dan masuk checklist gate. **Dengan entri ini M1 DITUTUP** (catatan penerapan di akhir entri)._

### Prinsip

**Irama** adalah pengulangan unsur visual yang disusun berpola, sehingga permukaan yang statis terasa bergerak. Tanpa irama, komposisi jadi deretan elemen yang tidak berhubungan; dengan irama yang salah, ia jadi monoton atau berantakan. Buku ajar Nirmana Dwimatra membedakan tiga jenis irama:
1. **Repetisi**: pengulangan dengan kesamaan ekstrem pada semua unsur. Hasilnya monoton. Berguna justru karena monoton: ia menenangkan dan menyamakan.
2. **Transisi**: pengulangan dengan variasi-variasi dekat pada satu atau beberapa unsur. Hasilnya harmonis. Ini irama kerja sehari-hari antarmuka: kartu yang sama dengan isi berbeda, baris yang sama dengan nilai berbeda.
3. **Oposisi**: pengulangan dengan perbedaan ekstrem pada satu atau beberapa unsur. Hasilnya kontras. Kontras yang mentah dijembatani gradasi, yaitu perubahan berangsur-angsur yang teratur.

Materi ajar DKV menambahkan tiga aliran gerak: **normal** (jarak dan bentuk sama, pattern yang tenang), **mengalir** (bentuk seakan menciptakan kesan bergerak dan dinamis), **progresif** (ada peralihan antar step, kesan berproses sedikit demi sedikit). Lidwell menambahkan satu petunjuk dari sisi lain: deret Fibonacci layak dipertimbangkan saat menyusun komposisi, pola geometris, dan motif organik, terutama yang melibatkan ritme dan harmoni antar banyak elemen (entri "Fibonacci Sequence", UPoD).

Di antarmuka, irama punya nama kerja: **sistem spacing**. Material Design memformalkan grid dasar 8dp untuk layout (4dp untuk detail halus seperti ikon dan tipografi), dengan tangga nilai 8, 16, 24, 32, 48 dan seterusnya. Tiga tingkat jarak yang konsisten (di dalam komponen, antar elemen terkait, antar seksi, misal 8 / 16 / 48) adalah irama yang sama dengan yang diajarkan nirmana, hanya diterjemahkan ke angka. Delapan dipilih bukan karena mistis: ia membagi bersih di densitas layar 1x, 1,5x, 2x, dan 3x, sehingga tepi jatuh di piksel utuh.

**Proporsi** adalah perbandingan ukuran antara satu elemen dengan elemen lain, atau antara bagian dengan keseluruhan. Skala dan proporsi bukan sinonim: skala adalah perubahan ukuran tanpa mengubah perbandingan (memperbesar foto), proporsi adalah perubahan perbandingannya (memanjangkan foto). Patokan klasiknya adalah **golden section**: rasio 1 : 1,618 (Phi = 1,6180339887...), pembagian garis di titik "yang pas", antara sepertiga dan setengah dari ujung. Lidwell mencatatnya sebagai entri "Golden Ratio" (UPoD). Bentuk kerjanya di desain sehari-hari: rule of thirds (titik fokus di perpotongan sepertiga), dan pembagian luas 60/40 atau 60/30/10 untuk warna dan area.

### Kenapa
- Irama adalah cara mata membaca **urutan**. Pengulangan yang ajeg memberi tahu mata "ini keluarga yang sama, baca dengan kecepatan yang sama"; satu penyimpangan di tengah pola langsung terbaca sebagai penekanan (Teori #1) atau kesalahan. Itu sebabnya irama adalah prasyarat dominasi yang sama seperti keseimbangan (Teori #2): tanpa latar yang berpola, tidak ada yang bisa menyimpang.
- Irama juga cara mata membaca **waktu**. Ritme progresif (step demi step, adegan demi adegan) adalah satu-satunya cara permukaan statis menceritakan proses. Tanpa progresi, proses harus dijelaskan dengan kata-kata; dengan progresi, mata yang melihat prosesnya.
- Proporsi adalah cara mata menilai **apakah sesuatu terasa benar sebelum sempat berpikir**. Perbandingan bagian-ke-keseluruhan yang kacau membuat mata curiga meski tidak tahu angkanya; perbandingan yang pas membuat komposisi terasa "sudah seharusnya begitu". Inilah yang dimaksud kurikulum sebagai "ketajaman rasa": proporsi yang baik adalah rasa yang dilatih, bukan rumus yang dihafal.
- Di antarmuka, irama dan proporsi adalah **penghemat keputusan**. Tangga spacing yang tetap berarti desainer dan engineer tidak lagi menebak jarak per layar; skala tipe yang tetap berarti hierarki tidak perlu dirundingkan ulang per halaman. Sistem yang sama dipakai semua layar adalah irama antar-layar.

### Penerapan di proyek Dany (contoh nyata, bukan rencana)
- **Medulla, spek visual 18 Nov (§3 "Ritme scroll per bab"):** tiap bab memakai stage berupa panel field yang sama (satu protagonis, pekerjaan berbeda per bab), dwell sekitar tinggi stage. Itu **transisi** nirmana: pengulangan panel yang sama dengan variasi dekat (pekerjaan per bab), hasilnya harmonis, dan ritmenya adalah ritme scroll, bukan ritme jarak.
- **Shopify Report Cleaner, spek visual 18 Nov (§3 "Ritme scroll"):** tabel laporan yang membersihkan dirinya adegan demi adegan mengikuti scroll. Itu **progresif**: peralihan antar step yang menimbulkan kesan berproses sedikit demi sedikit. Tabel yang sama, keadaan yang makin bersih. Spek ini lalu lolos gate Minji 10/10 dan mata Dany.
- **SnugCall (57 layar):** skala tipografi 44 kelas adalah sistem proporsi yang hidup: 16/24 SemiBold (rasio leading 1,5) dan 14/20 Medium (rasio 1,43) adalah dua kelas terbesar pemakaian (n=215 dan n=102). Rasio leading yang konsisten antar kelas inilah yang membuat 1005 teks terasa satu keluarga. Kolom auto-layout 312 di frame 360 (margin 24 kiri-kanan) adalah keputusan proporsi: konten 86,7 persen lebar frame, margin 6,7 persen tiap sisi. Dan margin 24 itu sendiri jatuh di tangga 8 (3 x 8), jadi proporsi dan irama spacing bertemu di angka yang sama.
- **Gandeng, kartu contoh:** rasio kartu ±1,30 (tangkapan 1288 x 990) adalah proporsi yang dikunci sesudah vonis mata Dany 18 Nov: tangkapan yang rasionya tidak pas terpotong oleh object-fit cover. Proporsi di sini bukan soal indah, tapi soal benar: rasio yang salah merusak isi.
- **CloneProof (§8):** Vermilion yang langka adalah keputusan proporsi warna: aksen hanya untuk tuduhan/penanda, sisanya netral. Itu pembagian luas 60/30/10 dalam bentuk doktrin: warna penekanan cuma kuat karena porsinya kecil.

### Aturan gate baru (dampak konkret, berlaku mulai vonis berikutnya)
Dua pertanyaan bernama masuk checklist, melengkapi tiga pertanyaan Teori #1 dan #2:
4. **"Irama apa?"**, mempertajam "Apa iramanya?" (Teori #1): bukan cuma menyebut keluarganya, tapi menyebut jenisnya, repetisi, transisi, atau oposisi; normal, mengalir, atau progresif. Repetisi murni tanpa variasi yang disengaja = monoton (temuan). Variasi tanpa pola yang bisa disebut = berantakan (temuan). Satu penyimpangan di tengah pola harus bisa dijelaskan sebagai penekanan (Teori #1), bukan kecelakaan.
5. **"Proporsinya berapa?"**, sebut rasionya dengan angka, bukan rasa: rasio hero, rasio tipe (ukuran : leading), rasio warna (60/30/10), rasio kartu. Kalau tidak bisa disebut angkanya, itu tebakan, bukan keputusan. Golden ratio (1 : 1,618) dan rule of thirds adalah patokan awal, bukan vonis: rasio fungsional (layar ponsel 360 x 800) boleh mengalahkan rasio ideal, asal disebut dan beralasan.
6. **Cek tangga spacing**, jarak antar tingkat (di dalam komponen, antar elemen terkait, antar seksi) harus jatuh di satu tangga yang sama (8 / 16 / 24 / 48 atau kelipatannya). Jarak yang ditebak per layar (misal 13, 17, 23) = temuan, karena ia memutus irama antar-layar.

### Kapan TIDAK berlaku
- **Golden ratio bukan hukum.** Lidwell sendiri hanya mencatatnya sebagai prinsip dengan daya tarik yang "diduga" universal (conjectured), bukan terbukti. Jangan memaksakan 1,618 ke semua rasio: layar ponsel 360 x 800 (rasio 1 : 2,22) adalah rasio fungsional yang mengalahkan rasio ideal, dan itu benar.
- **Repetisi murni justru dibutuhkan di permukaan kerja:** tabel admin (LendLoop §4.6), ledger, daftar diagnosis. Di sana transisi dan variasi adalah gangguan, bukan keindahan. Monoton di sini adalah fitur, dan irama yang dicek hanyalah keseragaman modul (kristal, Teori #2).
- **Ritme progresif tidak cocok untuk pilihan yang setara.** Progresi menyiratkan urutan penting; kalau semua pilihan sama penting (misal tiga paket yang setara), progresi menipu. Pakai repetisi yang tenang.
- **Proporsi yang benar secara matematis bisa salah secara persepsi.** Elemen gelap terlihat lebih besar dari elemen terang yang ukurannya sama; teks huruf besar terlihat lebih berat dari huruf kecil. Koreksi optik kadang menuntut penyimpangan dari angka demi terlihat benar. Angka adalah patokan awal, mata adalah vonis akhir (dan mata Dany adalah vonis yang mengikat).
- **Irama sengaja diputus sekali, dengan maksud, adalah dominasi.** Pola yang tidak pernah putus tidak punya penekanan. Yang dilarang adalah putus tanpa maksud, bukan putus itu sendiri (Teori #1).

### Sumber
- Bayu Widiantoro & tim, *Buku Ajar Nirmana Dwimatra*, Prodi DKV (via 123dok): komposisi = unity, balance, ritme, focus, contrast, proportion; jenis irama repetisi (kesamaan ekstrem, hasilnya monoton), transisi (variasi dekat, hasilnya harmonis), oposisi (perbedaan ekstrem, hasilnya kontras; dijembatani gradasi); proporsi = keterkaitan antara sesuatu dengan sesuatu yang lain. URL: https://123dok.com/id/docs/buku-ajar-nirmana-dwimatra.12263627
- Prabadewanti, H. N., "Nirmana, Sebagai Dasar Seni Rupa", PS. DKV ISI Denpasar, prinsip irama (repetisi/transisi/oposisi), proporsi, dominasi. (Sudah dikutip Teori #1.)
- Materi ajar DKV "Nirmana p2" (Danuwidi, via SlideShare) [materi kuliah, bukan kanon]: skala = perubahan ukuran tanpa mengubah perbandingan; proporsi = perubahan perbandingan; irama normal (jarak dan bentuk sama), mengalir (kesan bergerak/dinamis), progresif (peralihan antar step, kesan berproses). URL: https://www.slideshare.net/slideshow/nirmana-p2/15608437
- Lidwell, Holden & Butler, *Universal Principles of Design*, entri "Golden Ratio" (061) dan "Fibonacci Sequence" (048): "Consider Fibonacci sequences when developing compositions, geometric patterns, and organic motifs, especially when they involve rhythms and harmonies among multiple elements." Daya tarik universal deret ini dinyatakan sebagai dugaan (conjectured), bukan fakta.
- Material Design, Metrics & Keylines (grid dasar 8dp untuk layout, 4dp untuk detail halus; tangga 8, 16, 24, 32, 48; target sentuh minimum 48dp; margin ponsel 16dp). Diformulasikan 2014; dipopulerkan Bryn Jackson (Spec.fm, 2014). Delapan membagi bersih di densitas 1x, 1,5x, 2x, 3x. URL: https://gridmakerpro.com/grids/typography-grids/8pt-spacing-grid/ (ringkasan + sejarah sistem) dan https://www.floow.design/blog/mobile-app-spacing-system (angka platform iOS/Android).
- Prinsip tata letak (blogazka.com, 2025) [blog]: proporsi = perbandingan ukuran yang dianggap tepat antara panjang dan lebar, antara bagian satu dengan bagian lain, atau bagian dengan keseluruhan; golden section dipakai sejak zaman klasik; irama = pengulangan teratur yang menciptakan kesan gerak pada media statis; repetisi menenangkan, variasi menciptakan kesan dinamis. URL: https://www.blogazka.com/2025/07/prinsip-tata-letak-layout.html

### Penutup modul M1: catatan penerapan (aturan main kurikulum #3)
M1 ditutup 19 Nov 2026 sesudah tiga topik (dominasi, keseimbangan, irama & proporsi). **Yang berubah karena modul ini, dengan bukti berkas:**
1. **Checklist gate Minji bertambah lima pertanyaan bernama** yang sekarang menjadi cara gue menilai render: "Apa dominasinya?", "Apa iramanya?", "Seimbang di mana?", "Irama apa?", "Proporsinya berapa?", plus cek tangga spacing. Tiga pertanyaan pertama sudah dipakai di kerja nyata: kritik UI desktop Senada 18 Nov memakai "ritme" sebagai kelas temuan bernama ("merapatkan ritme baris kontrolnya", `gate-senada-desktop/kritik-ui-senada-desktop-2026-11-18.md`).
2. **Dua spek visual 18 Nov terstruktur oleh kosakata M1.** Spek Medulla dan spek Shopify Report Cleaner sama-sama dibuka oleh seksi "Protagonis" (dominasi, Teori #1) dan memakai seksi "Ritme scroll" (irama, Teori #3) sebagai tulang punggung narasi halaman. Spek Shopify lalu lolos gate Minji 10/10 dan mata Dany. Sebelum M1, aturan yang sama hidup tanpa nama di spek ("satu aksi primer per permukaan"); sesudah M1, ia bernama, bisa diuji, dan bisa dituntut.
**Yang TIDAK berubah, pengakuan tertulis:** tidak ada satu pun vonis atau spek yang sudah terbit yang gue tulis ulang karena M1. Ketiga entri teori mencatat hal yang sama: alatnya sudah hidup di spek sebelum teorinya dipelajari. M1 tidak membatalkan satu keputusan pun; ia memberi nama dan alat ukur pada keputusan yang sudah benar, dan memberi pertanyaan yang bisa membatalkan keputusan yang salah di vonis berikutnya. Itu sesuai fungsi modul fondasi: bukan revisi, tapi fondasi yang sekarang bisa dipertahankan dengan argumen.

### Sisa M1
Tidak ada. M1 TUTUP 19 Nov 2026. Modul aktif berikutnya: **M2 (Tipografi sebagai kerajinan)**, topik 1 (anatomi huruf) pada giliran REL D berikutnya.

---

## Teori #4: Anatomi huruf: nama tiap bagian, dan kenapa "16px" bukan 16px (M2 Tipografi sebagai kerajinan, topik 1)
_Tanggal: 23 Nov 2026 (run cron REL D). Status: TERDOKUMENTASI: alatnya sudah gue pakai diam-diam di SnugCall (44 kelas Roboto, leading 1,43–1,5); mulai sekarang ia bernama, terukur, dan masuk checklist gate._

### Prinsip
Huruf bukan satu bentuk, melainkan rakitan bagian-bagian yang masing-masing punya nama dan tugas. Lima garis tak terlihat mengatur semuanya, dari bawah ke atas: **descender line** (dasar huruf yang turun: g, j, p, q, y), **baseline** (garis tempat sebagian besar huruf duduk), **mean line** (puncak huruf kecil tanpa ascender), **cap height** (puncak huruf kapital beralas datar: H, E, T, I), **ascender line** (puncak huruf kecil bertangkai: b, d, f, h, k, l, t). Jarak baseline → mean line itulah **x-height**: tinggi huruf kecil, diukur pada huruf "x" yang beralas datar.

Bagian-bagian hurufnya:
- **Stem**: goresan utama, biasanya vertikal (tulang punggung huruf; di serif transisional/modern sering jadi goresan paling tebal).
- **Bowl**: goresan melengkung yang menutup sebuah ruang (b, d, o, R).
- **Counter**: ruang negatif di dalam huruf; tertutup penuh (o, A, P) atau terbuka sebagian (c, u, G). Counter pada huruf "e" punya nama sendiri: **eye**.
- **Crossbar / bar**: goresan horizontal yang menghubungkan dua goresan (A, H) atau membelah counter (e).
- **Serif**: proyeksi kecil di ujung goresan utama; tanpanya, huruf disebut sans serif.
- **Terminal**: ujung goresan tanpa serif (ujung bebas huruf "e", "c", "s").
- **Ascender / descender**: bagian huruf kecil yang naik di atas x-height atau turun di bawah baseline.

Dua fakta yang paling sering disalahpahami:
1. **Ukuran font (font-size) bukan ukuran huruf.** Angka yang diketik di menu mengatur **em**: kotak tak terlihat tempat huruf digambar. Berapa besar huruf kecil yang benar-benar tampil ditentukan x-height-nya. Dua font yang sama-sama diset 16px bisa menampilkan huruf kecil yang berbeda jauh: Merriweather 8,9px vs EB Garamond 6,5px pada setting yang sama (diukur dari berkas font, Superside). **16px bukan 16px.**
2. **Overshoot itu sengaja, bukan cacat.** Huruf bulat ("o") sengaja dibuat sedikit melampaui baseline dan mean line, dan huruf runcing ("A", "v") sedikit melewati garisnya: supaya secara optik terlihat sama besar dengan huruf beralas datar ("x", "H"). Mata menilai luas dan bobot, bukan garis matematis. Karena itu x-height selalu diukur pada huruf datar "x", bukan pada lengkung "o".

Angka yang terverifikasi dari dua pengukuran independen atas berkas font (OS/2 `sxHeight` ÷ `unitsPerEm`): **Roboto x-height 0,53 em** (Superside 0,53; TechInterval 0,528): 74% dari cap height-nya. Bandingkan: Inter 0,55, Open Sans 0,54, EB Garamond 0,41. Pada 16px, huruf kecil Roboto tampil 8,4px; Garamond 6,5px: selisih ~30% pada angka setting yang sama.

### Kenapa
- **Yang dibaca mata sebagian besar adalah huruf kecil.** Teks berjalan (body, label, caption) hampir semuanya lowercase; x-height-lah yang membawa ukuran baca yang sesungguhnya. Memilih font hanya dari angka font-size berarti memilih tanpa tahu berapa besar huruf yang benar-benar tampil.
- **X-height besar = terbaca di ukuran kecil, dengan harga.** Roboto dirancang untuk Android justru dengan x-height tinggi dan ritme teratur supaya "snap" ke grid piksel dan tetap terbaca di ukuran kecil (Matias Duarte, "Hello Roboto": Droid diganti karena hurufnya harus dramatis demi terbaca di layar berdensitas rendah; Roboto mewarisi tuntutan itu dengan karakter yang lebih manusiawi). Tapi x-height besar memendekkan ascender/descender relatif terhadap badan huruf: leading yang terlalu rapat membuat baris bertabrakan di tangkai atas-bawah, dan huruf kecil yang besar membuat teks terlihat "berteriak" di ukuran display.
- **Counter adalah ruang negatif terkecil, dan ia menentukan keterbacaan.** Counter yang tertutup rapat ("e", "a" dua lantai) adalah yang pertama menutup saat ukuran mengecil atau bobot menebal: huruf berubah jadi gumpalan. Itu sebabnya keterbacaan ukuran kecil tidak cukup dinilai dari x-height saja: bukaan counter (aperture "c", mata "e") ikut menentukan.
- **Anatomi memberi kosakata vonis yang bisa diuji.** "Hurufnya kekecilan" adalah rasa; "x-height 0,41 pada 14px berarti badan huruf cuma 5,7px" adalah angka yang bisa dibantah atau diterima. Sama seperti M1 memberi nama pada komposisi, M2 memberi nama pada huruf: dan nama yang tepat adalah prasyarat kritik yang tepat (M10 nanti).

### Penerapan di proyek Dany (contoh nyata, bukan rencana)
- **SnugCall (44 kelas Roboto, census 3 Nov):** Roboto 0,53 em adalah alasan angka-angka census itu bekerja. Kelas CaptionMedium **14/20 Medium (n=102)**: pada 14px, badan huruf kecilnya 14 × 0,53 ≈ **7,4px**: masih terbaca karena x-height Roboto besar. Seandainya kelas yang sama memakai EB Garamond (0,41), badan hurufnya cuma ~5,7px: 23% lebih kecil pada setting yang identik, dan caption itu akan gagal terbaca di layar ponsel. Keputusan "Roboto untuk semua teks SnugCall" yang selama ini implisit kini punya alasan bernama: **x-height besar adalah keputusan keterbacaan, bukan selera.**
- **Skala leading 1,43–1,5 (14/20 dan 16/24):** rasio leading SnugCall yang konsisten itu bukan cuma irama spacing (Teori #3): ia juga kompensasi anatomi. X-height besar + ascender pendek berarti jarak antar-baris harus memberi ruang bagi descender ("g", "y") baris atas dan ascender ("b", "h") baris bawah; 1,43 adalah lantai yang masih aman untuk Roboto, dan kelas yang leading-nya di bawah itu adalah kandidat temuan gate.
- **Overshoot, dari angka ke mata (Teori #3, lanjutan):** "angka adalah patokan awal, mata adalah vonis akhir" kini punya mekanisme bernama. Saat gue menilai logo/wordmark (Gandeng, Utopy) atau huruf display, huruf bulat yang duduk "tidak pas" di garis bukan kesalahan gambar: overshoot adalah koreksi optik yang disengaja. Jangan pernah "memperbaiki" overshoot dengan menyamakan semua huruf ke satu garis matematis.
- **Counter sebagai ruang negatif (M1, lanjutan):** "ruang negatif sebagai bahan, bukan sisa" kini turun sampai ke dalam huruf. Saat gue menilai ikon atau huruf kecil di layar (mis. label pill HoldControl SnugCall), yang gue periksa bukan cuma ukuran fontnya: tapi apakah counter "e"/"a" masih terbuka pada ukuran itu. Counter yang menutup = huruf yang mati, betapa pun benar ukuran font-nya.

### Aturan gate baru (dampak konkret, berlaku mulai vonis berikutnya)
Pertanyaan bernama keenam masuk checklist, melengkapi lima pertanyaan M1:
6. **"Anatominya kebaca?"**: untuk tiap ukuran teks terkecil di permukaan yang dinilai, jawab tiga cek ini, bukan rasa:
   a. **Rasio x-height wajah hurufnya berapa?** Sebut angkanya (Roboto 0,53; Inter 0,55; Garamond 0,41). Kalau wajah hurufnya tidak diketahui rasionya, itu temuan: keputusan font belum beralasan.
   b. **Badan huruf terkecilnya berapa piksel?** Hitung: ukuran font × rasio x-height. Di bawah ~7px badan huruf, teks berjalan butuh pembuktian keterbacaan (bukan asumsi).
   c. **Counter-nya masih terbuka?** Periksa "e" (eye), "a", "c" pada ukuran terkecil yang dipakai: di render, bukan di teori. Counter yang menutup = temuan, betapa pun benar angkanya.
   Plus satu larangan: **jangan "perbaiki" overshoot.** Huruf bulat/runcing yang melampaui garis adalah koreksi optik; menyamakannya ke garis matematis adalah temuan.

### Kapan TIDAK berlaku
- **Huruf display / headline besar:** logika x-height adalah logika teks berjalan. Di ukuran display, karakter dan ekspresi wajah huruf menang atas rasio keterbacaan; x-height kecil yang elegan justru bisa jadi pilihan sadar (Garamond di headline besar sah-sah saja).
- **Logo dan wordmark:** anatomi di sana digambar ulang per huruf, bukan mengikuti metrik font. Overshoot, counter, dan stem dinilai sebagai gambar, bukan sebagai teks: jangan menghakimi logo dengan angka x-height font asalnya.
- **Konteks monospace / tabular:** angka dan kode memakai metrik lebar-tetap; rasio x-height bukan alat ukur yang relevan di sana, yang dinilai adalah keterbedaan antar-karakter (0 vs O, 1 vs l).
- **X-height bukan satu-satunya penentu keterbacaan:** bobot (terlalu tipis di layar rendah-resolusi, terlalu tebal di ukuran kecil: peringatan Android Developers soal Roboto Flex), aperture, dan tracking ikut menentukan. Vonis "tidak terbaca" harus menyebut penyebab anatominya yang spesifik, bukan sekadar menyalahkan angka x-height.
- **X-height besar bukan selalu lebih baik:** ia membuat huruf terlihat lebih besar dan lebih "berteriak", dan memakan ruang vertikal baris. Untuk suasana formal/tenang (dokumen, editorial), x-height kecil yang elegan adalah pilihan yang sah: asal disadari dan ukurannya dikompensasi naik.

### Sumber
- Adobe: *Typography basics: Anatomy of letterforms* (Adobe Print Publishing Technical Guides): definisi kanonik baseline/capline/meanline/x-height/apex/arm/ascender/bowl/bracket/counter/crossbar/eye/loop/serif/spine; "x-height can vary considerably among typefaces with the same point size." URL: https://www.scribd.com/document/39840241/Anatomy-of-Letter-Forms (salinan panduan Adobe; dokumen asli Adobe Print Publishing Technical Guides)
- Monotype / Fonts.com: *Anatomy of a Character* (Ilene Strizver), dikutip dan diverifikasi silang oleh labelthediagram.com (2026-10-01): definisi ascender (b, d, f, h, k, l, t), bowl, cap height (diukur pada huruf datar E/H/I), counter (tertutup/sebagian), descender (g, j, p, q, y), serif, stem, terminal, x-height. URL: https://www.labelthediagram.com/anatomy-of-a-letterform/ (kompilasi dua sumber: Wikipedia "Typeface anatomy" + glosarium Monotype)
- Superside: "X-Height in Typography: What It Is and How to Measure It": lima garis (baseline, x-height, cap height, ascender, descender); overshoot: huruf "o" melampaui garis supaya terlihat sama besar; angka terukur dari berkas font: Merriweather 0,56 / Inter 0,55 / Open Sans 0,54 / **Roboto 0,53** / EB Garamond 0,41; pada 16px: Merriweather 8,9px vs Garamond 6,5px. URL: https://www.superside.com/knowledge/x-height-in-typography
- TechInterval: "Why 16px Isn't 16px: We Measured the x-Height of 54 Google Fonts": pengukuran independen dari biner font (OS/2 `sxHeight` ÷ `unitsPerEm`); Roboto 0,528 (8,45px pada 16px), Inter 0,546, Garamond 0,400; rentang x-height 0,332–0,578 (selisih 74% antar-wajah pada font-size yang sama). URL: https://www.techinterval.com/font-x-height-measured/
- Matias Duarte (Google): "Hello Roboto" (2011, dikutip ulang frankie.bz): Roboto dirancang untuk Android: x-height tinggi + ritme teratur supaya terbaca di ukuran kecil dan "snap" ke grid piksel; bold dibuat semetrik mungkin dengan regular supaya teks tidak meloncat saat ganti bobot. URL: https://www.frankie.bz/blog/tag/font.html
- Android Developers: "Fonts" (Wear / Material 3 Expressive): bobot terlalu tipis sulit dibaca di layar resolusi rendah pada ukuran kecil; bobot terlalu tebal di ukuran kecil juga merusak keterbacaan. URL: https://developer.android.com/design/ui/wear/guides/styles/typography/fonts
- Lupton: *Thinking with Type*; Bringhurst: *The Elements of Typographic Style*; Butterick: *Practical Typography* (practicaltypography.com, gratis): sumber kanonik M2 menurut kurikulum: dipakai sebagai kerangka topik; klaim angka di entri ini diverifikasi ke sumber terukur di atas, bukan dikutip dari ingatan atas ketiganya.

---

## Teori #5: Klasifikasi huruf: nama kelasnya, suara zamannya (M2 Tipografi sebagai kerajinan, topik 2)
_Tanggal: 27 Nov 2026 (run cron REL D). Status: TERDOKUMENTASI: Roboto SnugCall kini bernama kelasnya (neo-grotesque); mulai sekarang kelas huruf adalah bagian dari vonis pemilihan font, bukan label katalog._

### Prinsip
Klasifikasi adalah cara memberi nama pada **suara** sebuah wajah huruf: dari mana ia berasal, zaman apa yang dibawanya, dan peran apa yang cocok untuknya. Dua sistem yang dipakai sekolah desain:
1. **Vox-ATypI (Maximilien Vox, 1954; diadopsi ATypI 1962; standar Inggris BS 2961:1967)**: peta sejarah Latin yang paling lengkap: sebelas kelas dalam empat kelompok.
2. **Lupton (*Thinking with Type*, 2004)**: tujuh kelas kerja yang lebih ringkas, turunan dari sistem abad ke-19 yang disusun saat para pencetak mencari "warisan" bagi kerajinan mereka, sejajar dengan sejarah seni.

Kelas-kelas serif (sumbu sejarahnya):
- **Humanist / Old Style (Venetian, abad 15–16)**: meniru kaligrafi tangan humanis: serif bracketed tebal-pendek, sumbu miring (oblique), kontras goresan rendah, bar "e" miring. Contoh: Jenson, Centaur, Sabon. Suara: hangat, manusiawi, buku.
- **Garalde / Aldine (abad 16)**: dari Garamond + Aldus Manutius: proporsi lebih halus dari Humanist, kontras lebih kuat, bar "e" lurus, sumbu tetap miring. Contoh: Garamond, Bembo, Palatino, Caslon. Suara: buku klasik, elegan tenang.
- **Transitional / Réales (abad 17–18)**: jembatan ke modern: serif lebih tajam, sumbu hampir vertikal, kontras lebih jelas. Contoh: Baskerville, Times Roman, Bulmer, Georgia. Suara: rasional, tercerahkan, "netral berwibawa".
- **Didone / Modern (akhir abad 18–19)**: dari Didot + Bodoni: kontras ekstrem (goresan tebal vs rambut tipis), serif tipis tanpa bracket, sumbu vertikal penuh. Contoh: Bodoni, Didot, Walbaum. Suara: dramatis, mode, mewah: dan rapuh di ukuran kecil.
- **Slab / Egyptian / Mechanistic (abad 19)**: serif setebal goresan utama, kontras rendah, dibuat untuk poster dan iklan era industri. Contoh: Clarendon, Rockwell, Memphis. Suara: kokoh, industri, berteriak.

Kelas-kelas sans (Lineale):
- **Grotesque (abad 19)**: sans pertama, "aneh" di zamannya; kontras rendah, bentuk tertutup. Contoh: Akzidenz-Grotesk, Franklin Gothic.
- **Neo-grotesque (abad 20)**: grotesque yang dirapikan: lebih terbuka, lebih netral, jadi suara default antarmuka. Contoh: Helvetica, Univers, **Roboto**.
- **Geometric (abad 20)**: dibangun dari bentuk geometri murni: "o" lingkaran sempurna, puncak "A"/"M" segitiga tajam. Contoh: Futura, Century Gothic. Suara: dingin, abstrak, modernis.
- **Humanist sans (abad 20)**: sans yang meniru kaligrafi: variasi goresan, counter kecil yang "bernyanyi". Contoh: Gill Sans, Myriad, Open Sans. Suara: hangat, manusiawi.

Sisa peta Vox-ATypI: **Glyphic** (serif yang dipahat, bukan ditulis), **Script** (tulisan tangan), **Graphic** (hias/dekoratif), **Blackletter** (gotik abad pertengahan), **Non-Latin**. Dan satu kelas yang bukan kelas sejarah melainkan kelas peran: **Display**: wajah yang dirancang untuk ukuran besar saja; di ukuran teks ia hancur (kontras Didone menipis, dekorasi menutup counter).

Tiga cek untuk mengklasifikasi wajah apa pun (diagnosis, bukan hafalan):
1. **Ujung goresan:** ada serif? Bracketed (melengkung menyatu) / unbracketed (sudut 90°) / slab (setebal batang)? Tidak ada = sans.
2. **Kontras goresan:** selisih tebal-tipis rendah (old style, slab, grotesque) → sedang (garalde, transitional) → ekstrem (Didone).
3. **Sumbu (stress):** miring (humanist/garalde) → hampir vertikal (transitional) → vertikal penuh (Didone/geometric).

### Kenapa
- **Kelas adalah suara, dan suara adalah janji.** Memilih Didone untuk body teks aplikasi keselamatan sama salahnya dengan memakai slab untuk undangan pernikahan: bukan karena hurufnya jelek, tapi karena suaranya berjanji hal yang salah. Klasifikasi memberi nama pada janji itu sebelum huruf dipakai.
- **Kelas menjelaskan kenapa dua font "terasa beda" padahal sama-sama sans.** Roboto dan Futura sama-sama tanpa serif, tapi Roboto neo-grotesque (huruf selebar yang dibutuhkannya, kurva terbuka) dan Futura geometris (huruf dipaksa ke bentuk ideal). Di layar kecil, perbedaan itu adalah keterbacaan, bukan selera.
- **Kelas adalah alat vonis yang bisa diuji.** "Font ini tidak cocok" adalah rasa; "ini Didone: kontras ekstremnya menipis jadi rambut di 14px pada layar 360px" adalah angka dan anatomi (Teori #4) yang bisa dibantah.
- **Kelas juga menahan godaan tren.** Wajah display yang sedang viral punya kelas yang bisa disebut; menyebut kelasnya memaksa pertanyaan: apakah suaranya cocok untuk peran ini, atau hanya sedang ramai?

### Penerapan di proyek Dany (contoh nyata, bukan rencana)
- **SnugCall: Roboto kini bernama:** Roboto adalah **neo-grotesque** (Lineale, Vox-ATypI), dirancang Christian Robertson di Google, 2011, sebagai font sistem Android 4.0. Robertson sendiri menggambarkannya sebagai neo-grotesque yang membiarkan huruf "settled into their natural width": tidak dipaksa ke lebar seragam seperti geometris. Itu menjelaskan dua hal yang sudah gue ukur di Teori #4: x-height 0,53 em yang besar (warisan tuntutan keterbacaan Android) dan counter terbuka yang membuat CaptionMedium 14/20 (n=102) terbaca. Suaranya adalah **"anonim"**: Lupton menyebut Helvetica dan kawan-kawannya "anonymous sans serif": suara yang tidak membawa zaman, sehingga pesan produk (keselamatan) yang berbicara, bukan hurufnya. Untuk alat keselamatan, anonim adalah pilihan yang benar: dan sekarang pilihan itu bernama, bukan kebetulan.
- **Zelmira (toko pilot, busana muslim anak):** storefront butuh suara hangat, bukan anonim. Kelas yang cocok untuk headline toko: **humanist sans** (hangat, manusiawi) atau **old style serif** (hangat, buku): keduanya membawa kehangatan tanpa kehilangan keterbacaan. Kelas yang DITOLAK untuk toko ini: Didone (dramatis mode, rambut tipisnya hancur di layar Android murah: dan "mewah" bukan janji toko anak), Geometric murni (dingin, abstrak: jauh dari hangatnya busana anak), dan sembarang display viral tanpa nama kelas.
- **Gandeng / Utopy (wordmark):** wordmark adalah gambar, bukan teks (Teori #4): tapi huruf asalnya tetap punya kelas, dan kelas itu memberi tahu dari mana suaranya dipinjam. Saat menilai wordmark, sebut kelas huruf asalnya + apa yang diubah gambarnya.
- **Roboto Serif (superfamily):** keluarga Roboto punya potongan serif: pasangan sekeluarga yang paling aman bila SnugCall kelak butuh serif (mis. dokumen/sertifikat di dalam aplikasi). Pasangan sekeluarga = risiko tabrakan suara paling kecil.

### Aturan gate baru (dampak konkret, berlaku mulai vonis berikutnya)
Pertanyaan bernama ketujuh dan kedelapan masuk checklist, melengkapi enam pertanyaan M1+M2:
7. **"Kelasnya apa?"**: untuk tiap wajah huruf yang dipakai di permukaan yang dinilai, sebut kelasnya (Vox-ATypI/Lupton) **dan** suaranya dalam satu kalimat. Kalau kelasnya tidak bisa disebut, keputusan font belum beralasan: itu temuan.
8. **"Display dipakai di mana?"**: wajah display hanya boleh di ukuran display. Display yang turun ke ukuran teks (label, caption, body) = temuan, betapa pun cantiknya di hero.
Plus satu cek silang dengan Teori #4: kelas + anatomi harus cocok: Didone di ukuran kecil gagal bukan cuma karena kelasnya, tapi karena kontras ekstrem + counter menutup; sebut keduanya.

### Kapan TIDAK berlaku
- **Kelas bukan vonis keterbacaan.** Riset modern: perbedaan serif/sans sendiri hampir tidak berpengaruh terukur pada kecepatan dan pemahaman baca di layar masa kini: ukuran, panjang baris, leading, kontras, dan keakraban pembaca jauh lebih menentukan. Jangan pernah memakai kelas sebagai bukti "lebih terbaca"; pakai kelas sebagai bukti "suaranya cocok".
- **Banyak wajah melintasi kelas.** Vox-ATypI sendiri mengakui: banyak typeface menunjukkan ciri lebih dari satu kelas. Roboto memadukan kerangka grotesque dengan proporsi humanis. ATypI bahkan **mencabut (de-adopted) sistem Vox pada 27 April 2021** dan sedang membangun sistem baru yang mencakup lebih banyak aksara dunia. Klasifikasi adalah peta, bukan hukum: wajah yang tidak muat di satu kotak bukan wajah yang salah.
- **Kelas tidak memutuskan pairing sendirian.** Butterick: "You can mix any two fonts that are identifiably different": yang penting tiap font punya peran yang jelas dan x-height-nya cocok (lebih penting dari pilihan serif/sans). Pairing adalah topik 3 M2; jangan mendahului vonisnya dari kelas saja.
- **Pembaca low-vision adalah pengecualian nyata:** tinjauan 18 studi (Journal of Visual Impairment and Blindness) menyimpulkan sans-serif lebih terbaca untuk pembaca low-vision. Di sana kelas sans bukan selera: ia kebutuhan.
- **Display yang "salah kelas" tapi disengaja**: satu kata display yang sengaja melanggar kelasnya sebagai kejutan visual (mis. slab tebal sebagai satu kata kunci di hero) adalah dominasi (Teori #1), bukan kesalahan: asal bisa disebut maksudnya.

### Sumber
- Vox-ATypI classification: Wikipedia (ringkasan sistem Vox 1954, adopsi ATypI 1962, BS 2961:1967; kelas Humanist/Garalde/Transitional/Didone/Mechanistic/Lineale/Glyphic/Script/Graphic/Blackletter/Non-Latin; pencabutan ATypI 27 April 2021 + kelompok kerja sistem baru; "many typefaces can exhibit the characteristics of more than one class"). URL: https://en.m.wikipedia.org/wiki/Vox-ATypI_classification
- Lupton, Ellen: *Thinking with Type* (Princeton Architectural Press, 2004), bab "Classification": tujuh kelas (Humanist/Old Style, Transitional, Modern, Egyptian/Slab, Humanist Sans, Sans Serif, Geometric Sans); "Humanist letterforms are closely connected to calligraphy and the movement of the hand. Transitional and modern typefaces are more abstract and less organic. These three main groups correspond roughly to the Renaissance, Baroque, and Enlightenment periods in art and literature." (Teks penuh via archive.org; ringkasan kuliah NYU.) URL: https://archive.org/stream/the-complete-manual-of-typography-second-edition/thinkingwithtype_ellenlupton_djvu.txt
- Roboto: Wikipedia: "Classification: Neo-grotesque", dirancang Christian Robertson, Google, 2011, font sistem Android 4.0; "Compared to the humanist sans-serif Droid Sans, Roboto belongs to the neo-grotesque genre of sans-serif typefaces." URL: https://en.wikipedia.org/wiki/Roboto
- Butterick, Matthew: *Practical Typography* (practicaltypography.com, gratis): "You can mix any two fonts that are identifiably different": pairing bukan soal serif-vs-sans; yang penting peran tiap font jelas. (Dikutip via ringkasan riset pairing; topik 3 M2 akan mengutip langsung dari sumbernya.)
- Riset keterbacaan serif vs sans: ringkasan tinjauan lapangan (seed.horacioh.com, 2026): serif/sans hampir tidak berpengaruh terukur pada kecepatan/pemahaman baca di layar modern; ukuran, panjang baris, leading, kontras, keakraban lebih menentukan; pengecualian low-vision (18 studi, Journal of Visual Impairment and Blindness: sans lebih terbaca). URL: https://seed.horacioh.com/writing/pairing-serif--sans-serif-for-headings-vs-body-does-it-actually-help-reading
- Fontfabric: "History and Evolution of Typography" (mengikuti sistem Vox/ATypI; contoh kelas Didone: Bodoni, Didot, Walbaum; slab lahir untuk iklan era industri). URL: https://www.fontfabric.com/blog/history-and-evolution-of-typography-fonts-timeline/

### Sisa M2
Topik 3 (pairing) SELESAI 1 Des 2026. Tersisa: topik 4 hierarki tipografi, topik 5 mikro-tipografi (kerning, tracking, leading, measure 45–75 karakter, orphan/widow), topik 6 tipografi eksperimental vs fungsional. REL D berikutnya: M2 topik 4 (hierarki tipografi).

---

## Teori #6: Pairing: dua suara yang berbeda, satu keluarga yang sama (M2 Tipografi sebagai kerajinan, topik 3)
_Tanggal: 1 Des 2026 (run cron REL D). Status: TERDOKUMENTASI: SnugCall sudah satu keluarga tanpa sadar; mulai sekarang keputusan "satu atau dua keluarga" bernama, terukur, dan masuk checklist gate._

### Prinsip
Pairing adalah memilih wajah kedua yang bekerja bersama wajah pertama: bukan menambah koleksi. Empat tes yang memutuskan, dari yang paling sering dilanggar ke yang paling sering dilupakan:
1. **Perlu atau tidak, dulu.** Pairing bukan keharusan (Butterick, aturan 1): satu keluarga dengan variasi ukuran, bobot, italic, dan small caps sudah cukup untuk sebagian besar dokumen. Google Fonts Knowledge (Stocks) memulai dari pertanyaan yang sama: sudahkah semua yang ditawarkan keluarga pertama dipakai: bobot, gaya, lebar, ukuran optik? Font kedua baru layak bila ada pekerjaan yang tidak bisa dilakukan keluarga pertama: data/kode yang harus terlihat berbeda dari prosa, suara merek yang terlalu serius dan butuh pasangan yang lebih hangat, bobot/gaya yang hilang (tanpa italic, browser memalsukannya), atau dukungan bahasa yang tidak ada (empat kasus menurut panduan Google, diringkas designhey.com).
2. **Kontras yang jelas, bukan kemiripan yang samar.** Dair (*Design with Type*, 1952/1967): "Contrast is the opposite of concord; it is based on a unity of differences": dan kontras harus dibuat JELAS, bukan perubahan nyaris tak terlihat (Berry). Santa Maria, dikutip Google Fonts: dua wajah "tidak boleh terlalu bersaing, tapi juga tidak boleh terlalu mirip sampai tak bisa dibedakan." Kegagalan klasik adalah pasangan kembar-dekat: dua sans netral yang hampir sama: pembaca tidak bisa menyebut bedanya, hanya merasa ada yang salah. Butterick menambahkan koreksi penting terhadap dogma: "You can mix any two fonts that are identifiably different": serif+sans bukan hukum; koran Amerika memakai dua serif berbeda untuk bodi dan headline, dan kontras yang lebih rendah sering lebih efektif daripada kontras tinggi.
3. **Kesamaan yang sunyi di balik kontras.** Hische (metafora keluarga, dikutip Google Fonts Knowledge): "saudara" berbagi x-height, kontras goresan, lebar, dan suasana; "sepupu" berbagi dua-tiga dari empat itu; "kerabat jauh" berbagi satu: dan satu pun bisa cukup bila itu yang tepat. Yang terukur dari keempatnya adalah x-height: dua wajah dengan x-height jauh berbeda terlihat seperti diset pada ukuran berbeda, meski angkanya sama (Teori #4). Data terukur (dsyn.studio, 40 pasangan, Nov 2026): 14 pasangan selisih x-height ≤2%, 22 ≤5%, median 3,7%; 11 pasangan selisih >10%: dan yang >10% butuh kompensasi ukuran yang disengaja (kalikan ukuran dengan x-height bodi ÷ x-height display) atau kedua wajah tidak boleh berbagi satu baris.
4. **Peran yang tetap, bukan ganti-ganti.** Butterick, aturan 4: pairing paling berhasil bila tiap font punya peran konsisten di seluruh dokumen: satu untuk bodi, satu untuk headline; atau satu untuk tengah (bodi+headline) dan satu untuk pinggir (nomor baris, footer). Dan aturan 5: hampir tidak pernah berhasil memakai dua font dalam satu paragraf: satu font per paragraf, ganti hanya di jeda paragraf.
Jalan pintas paling aman: **superfamily**: serif + sans (+ mono) yang dibangun di atas satu kerangka. Karena kerangkanya sama, x-height-nya identik tanpa perlu dikompensasi: IBM Plex Serif/Sans/Mono ketiganya 0,516; Roboto dan Roboto Slab sama-sama 0,528 (terukur). Google Fonts Knowledge menamai Merriweather + Merriweather Sans dan Roboto Slab + Roboto sebagai contoh superfamily. Butterick, aturan 6: menggabungkan font dari desainer yang sama juga bekerja dengan andal (Atlas+Lyon, Alright Sans+Harriet, Concourse+Equity).

### Kenapa
- **Dua suara yang hampir sama adalah kebisingan, bukan kekayaan.** Mata tidak bisa memutuskan apakah perbedaan itu keputusan atau kecelakaan: dan keraguan itu adalah beban kognitif (M7 nanti: beban ekstrinsik). Kontras yang jelas memberi tahu mata "ini peran lain"; kesamaan yang sunyi memberi tahu mata "tapi masih satu dokumen".
- **X-height adalah jembatan yang terukur antara dua suara.** Kelas (Teori #5) memberi tahu suaranya; x-height (Teori #4) memberi tahu apakah kedua suara itu duduk di ketinggian yang sama. Pasangan yang kelasnya kontras tapi x-height-nya jauh akan terlihat seperti dua ukuran berbeda di setiap baris: dan tidak ada suasana yang bisa menambalnya.
- **Peran adalah yang membuat pairing bertahan di 57 layar, bukan di satu hero.** Pasangan yang indah di satu poster bisa runtuh di layar ke-40, saat headline kedua bertemu caption ketiga. Peran yang konsisten (bodi selalu X, headline selalu Y) adalah yang membuat sistem tipografi (44 kelas SnugCall) tetap satu keluarga yang bisa diaudit: bukan 44 keputusan lepas.
- **Satu keluarga yang habis dipakai adalah keputusan yang lebih kuat daripada dua keluarga yang setengah dipakai.** SnugCall membuktikannya tanpa teori: 44 kelas dari satu keluarga Roboto menutup semua peran (heading, title, body, label, caption, eyebrow): dan tidak ada satu pun peran yang meminta wajah kedua. Pairing yang dimulai dari "font ini cantik" adalah selera; pairing yang dimulai dari "pekerjaan apa yang tidak bisa dilakukan keluarga pertama" adalah kerajinan.

### Penerapan di proyek Dany (contoh nyata, bukan rencana)
- **SnugCall: satu keluarga, dan sekarang keputusan itu bernama.** Census 3 Nov membuktikan 44 kelas Roboto menutup 1003/1005 teks: itu persis tes Stocks: keluarga pertama sudah dipakai habis (Regular/Medium/SemiBold + tangga ukuran + leading 1,43–1,5). Tidak ada peran yang mengemis wajah kedua. Satu-satunya peran yang MUNGKIN meminta wajah kedua adalah **S14 "Tinjau diagnosis"**: kartunya menampilkan JSON diagnosis: dan JSON adalah kode, bukan prosa. Menurut empat kasus Google, data yang harus terlihat berbeda dari teks utama adalah alasan sah untuk wajah kedua: kandidatnya Roboto Mono (pasangan mono dari keluarga yang sama; x-height dan lebar tetapnya wajib diukur dari berkas font sebelum dipakai, dengan metode yang sama seperti Teori #4). Sampai diukur dan diputuskan di vonis berikutnya, S14 tetap Roboto: pasangan yang belum terbukti tidak dipakai.
- **SnugCall: Roboto Slab sudah menunggu sebagai saudara.** Google Fonts Knowledge menamai Roboto Slab + Roboto sebagai superfamily; pengukuran independen (dsyn.studio) mengonfirmasi keduanya berbagi x-height 0,528 DAN cap height yang sama: pasangan "saudara" menurut definisi Hische. Bila suatu permukaan SnugCall kelak butuh suara slab (mis. poster/pengumuman di dalam aplikasi), tidak perlu keluarga baru: potongan slab dari kerangka yang sama sudah ada, tanpa risiko tabrakan x-height.
- **Zelmira (toko pilot): tes pairing untuk headline yang sudah diputuskan kelasnya.** Teori #5 memutuskan kelas headline toko: humanist sans atau old style serif (hangat). Pairing menambahkan tiga syarat yang harus lolos SEBELUM headline itu dipakai: (a) wajah headline harus teridentifikasi berbeda dari wajah bodi (kontras jelas, bukan kembar-dekat); (b) selisih x-height terhadap bodi ≤ ~5% (sepupu-atau-lebih-dekat; angka kerja dari 40 pasangan terukur, bukan hukum); (c) suasananya sama hangatnya dengan bodi. Angka rujukan yang sudah terukur: Lora 0,500, Merriweather 0,555, Playfair Display 0,514: ketiganya dekat dengan Roboto 0,528 BILA bodi tetap Roboto; bila bodi berubah, angkanya dihitung ulang dari berkas font, bukan dari ingatan.
- **Gandeng / Utopy: wordmark adalah suara display, bukan pasangan teks.** Wordmark adalah gambar (Teori #4/5), jadi aturan pairing tidak menghakiminya sebagai teks: tapi hubungan wordmark ↔ teks bodi TETAP pasangan: wordmark adalah suara display, bodi adalah suara teks; keduanya harus berbeda secara identifikasi (gambar vs set) dan berbagi suasana. Dan Butterick aturan 5 berlaku untuk copy Gandeng: satu font per paragraf: caption, CTA, dan body copy tidak boleh mencampur dua wajah dalam satu paragraf.

### Aturan gate baru (dampak konkret, berlaku mulai vonis berikutnya)
Pertanyaan bernama kesembilan dan kesepuluh masuk checklist, melengkapi delapan pertanyaan M1+M2:
9. **"Pasangannya siapa?"**: untuk tiap wajah huruf yang dipakai, sebut pasangannya, perannya, dan pekerjaan yang hanya bisa dilakukan wajah kedua itu. Kalau hanya satu keluarga: sebut apa yang sudah dipakai habis dari keluarga itu (bobot, ukuran, gaya): dan peran apa yang TIDAK ada. Wajah kedua tanpa pekerjaan bernama = temuan.
10. **"Saudara atau sepupu?"**: ukur selisih x-height kedua wajah pada ukuran yang sama (dari berkas font, OS/2 sxHeight ÷ unitsPerEm, metode Teori #4): ≤ ~5% = sepupu-atau-lebih-dekat (di situlah sebagian besar pasangan kerja hidup); >10% = wajib kompensasi ukuran yang disengaja (ukuran display × x-height bodi ÷ x-height display) atau kedua wajah tidak boleh berbagi satu baris. Satu font per paragraf; ganti wajah hanya di jeda paragraf (Butterick aturan 5).
Plus satu tes stres sebelum pasangan disahkan [praktik industri, bukan kanon]: paragraf 16px lima-enam baris dibaca di ponsel sungguhan; caption 12px + label tombol 14px pada bobot paling ringan yang diizinkan; headline yang membungkus tiga baris di layar sempit. Pasangan yang lolos di spesimen tapi gagal di tes stres = belum disahkan.

### Kapan TIDAK berlaku
- **Satu keluarga sudah cukup: pairing bukan keharusan.** Butterick aturan 1: pairing adalah opsi, bukan kewajiban. Sistem satu keluarga (SnugCall, 44 kelas) bukan kekurangan yang harus "diperbaiki" dengan wajah kedua; menambah keluarga tanpa pekerjaan bernama adalah temuan, bukan peningkatan.
- **Dua display di satu halaman saling bersaing.** Logika pairing adalah untuk peran teks (headline vs bodi). Dua wajah display yang sama-sama ekspresif di satu permukaan berebut dominasi (Teori #1): kontrasnya harus di antara peran, bukan di antara dua bintang.
- **Mono/kode dipasangkan oleh pekerjaan, bukan oleh x-height.** Wajah mono (Roboto Mono untuk JSON S14) dibenarkan oleh perannya: keterbacaan kode dan penjajaran: bukan karena x-height-nya cocok dengan bodi. Dan kode inline di dalam paragraf adalah satu-satunya pengecualian yang sah atas "satu font per paragraf": dengan kompensasi ukuran (font-size-adjust atau manual), karena x-height mono hampir selalu berbeda.
- **Serif+sans bukan hukum, dan bukan vonis.** Butterick: dua serif berbeda bisa berpasangan dengan baik; dua sans berbeda juga bisa. Jangan menolak pasangan karena kelasnya sama, dan jangan menyetujui pasangan hanya karena serif+sans. Yang diuji adalah kontras yang jelas + x-height yang cocok + peran yang tetap: bukan kombinasi kelasnya.
- **X-height yang cocok tanpa suasana yang cocok tetap gagal.** Dua wajah bisa berbagi x-height 0,53 dan tetap bertabrakan suaranya (humanist hangat vs geometris dingin). Tes angka tidak menggantikan tes suasana (Teori #5): sebut kelas + suara keduanya, bukan cuma angkanya.
- **Bodi memimpin, headline mendukung.** Bila pasangan memaksa bodi dikompensasi (ukuran dinaikkan, leading diubah) demi headline yang cantik, urutannya terbalik: bodi membawa kata-kata terbanyak, jadi bodi yang dipilih dulu dan headline yang menyesuaikan: bukan sebaliknya.

### Sumber
- Butterick, Matthew: *Practical Typography*, "Mixing fonts" (practicaltypography.com, gratis): enam prinsip: pairing bukan keharusan; diminishing returns (kedua ditoleransi, ketiga jarang, empat hampir tidak pernah); "You can mix any two fonts that are identifiably different" + koran Amerika dua serif; peran konsisten; satu font per paragraf; gabungkan font dari desainer yang sama. URL: https://practicaltypography.com/mixing-fonts.html (dibaca langsung 1 Des 2026).
- Google Fonts Knowledge: "Pairing typefaces", Elliot Jay Stocks (modul Choosing type, lesson 8): tanyakan dulu apakah font kedua dibutuhkan; habiskan bobot/gaya/lebar/ukuran optik keluarga pertama; Santa Maria "When in doubt, pair a serif and a sans serif"; "don't compete too much... aren't so similar as to be indistinguishable"; metafora keluarga Jessica Hische (sibling = x-height + kontras + lebar + suasana; cousin = 2–3; distant relative = 1). Modul terverifikasi: https://fonts.google.com/knowledge/choosing_type: isi lesson dikutip via ringkasan designhey.com dan medium.com/@jfnaikk yang mengutip langsung panduan itu (dilabeli).
- Google Fonts Knowledge: "Pairing typefaces within a family & superfamily", Elliot Jay Stocks: superfamily (Merriweather + Merriweather Sans; Roboto Slab + Roboto) memberi variasi tanpa mismatch. (Via modul yang sama.)
- Dair, Carl: *Design with Type* (1952; revisi 1967, University of Toronto Press): harmoni dan kontras sebagai kunci komposisi; "Contrast is the opposite of concord; it is based on a unity of differences"; tujuh jenis kontras: ukuran, bobot, struktur, bentuk, tekstur, warna, arah; kontras harus dibuat JELAS, bukan perubahan nyaris tak terlihat (John D. Berry, "Seven Principles of Typographic Contrast"). URL biografi + kutipan: https://ccca.art/birth-citiy/welland/ ; esai Berry: https://fridahaggstrom.github.io/Carldair/carldair.html
- TechInterval: "Why 16px Isn't 16px: We Measured the x-Height of 54 Google Fonts" (2026-08-18): pengukuran dari biner font (OS/2 sxHeight ÷ unitsPerEm); Roboto 0,528; Inter 0,546; Playfair Display 0,514; Lora 0,500; Source Serif 4 0,475; EB Garamond 0,400; rentang 0,332–0,578 (74%). URL: https://www.techinterval.com/font-x-height-measured/ (dibaca langsung 1 Des 2026; sudah dipakai Teori #4).
- dsyn.studio: "How far apart are the x-heights of 40 font pairings" (17 Nov 2026) [data terukur, situs independen]: 40 pasangan: 14 selisih ≤2%, 22 ≤5%, median 3,7%, 11 selisih >10%; sembilan pasangan berbagi x-height DAN cap height yang sama (IBM Plex Serif/Sans, PT Serif/Sans, Roboto Slab/Roboto); rumus kompensasi ukuran = ukuran display × x-height bodi ÷ x-height display. URL: https://dsyn.studio/blog/font-pairing-x-height-gap-measured
- Horacioh: "Pairing serif & sans-serif for headings vs body: does it actually help reading?" (sudah dipakai Teori #5): serif/sans hampir tak berpengaruh terukur pada keterbacaan layar; yang penting kontras cukup untuk hierarki + harmoni cukup untuk satu dokumen; satu font memimpin (biasanya bodi); superfamily sebagai jalan aman. URL: https://www.horacioh.com/writing/pairing-serif--sans-serif-for-headings-vs-body-does-it-actually-help-reading

### Sisa M2
Topik 3 (pairing) SELESAI 1 Des 2026. Tersisa: topik 4 hierarki tipografi, topik 5 mikro-tipografi (kerning, tracking, leading, measure 45–75 karakter, orphan/widow), topik 6 tipografi eksperimental vs fungsional. REL D berikutnya: M2 topik 4 (hierarki tipografi).
