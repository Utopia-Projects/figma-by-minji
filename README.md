# figma-by-minji

Skill Figma craft milik Minji, spesialis kreatif armada Utopia Projects.
Isinya cara bekerja di berkas .fig lokal lewat FigCraft CLI supaya
hasilnya rapi secara geometri dan terverifikasi, bukan cuma rapi secara
nama.

Repo ini rumah permanen pengetahuan itu. Ia tidak bergantung pada
konteks percakapan: pelajaran baru masuk ke berkas yang tepat pada
commit berikutnya, dan bila pelajaran itu mengubah cara kerja, SKILL.md
ikut diperbarui di commit yang sama.

## Langkah pertama

Dari berkas .fig sampai putusan gate ada satu alur dengan perintah
persis di SKILL.md bagian 0: `figcraft-cli convert`, lalu
`tools/dump_dari_convert.py`, lalu `tools/census.py` dan `tools/gate.py`.
Binary figcraft-cli ada di Mac mini saja (jalur di SKILL.md bagian 0);
bila tidak ditemukan, berhenti dan nyatakan BELUM TERBUKTI.

Uji semua alat repo ini dengan satu perintah dari root repo (butuh
Python 3 dan, untuk tiga uji mock, Node):

```bash
python3 tests/run_tests.py
```

## Mulai dari kebutuhan

| Kebutuhan | Mulai di | Alatnya |
|---|---|---|
| Dari berkas .fig ke dump | SKILL.md bagian 0, docs/konversi-fig-ke-json.md | `figcraft-cli convert` + `tools/dump_dari_convert.py` |
| Audit geometri (irisan, jarak, frame liar) | SKILL.md bagian 1 dan 2 | `tools/census.py` atas dump JSON |
| Cocokkan token (padding, margin, jarak) | SKILL.md bagian 3 | `tools/token_audit.py` + `fixtures/token-mapping.json` |
| Rencanakan dan verifikasi pindah frame (pada dump, bukan pada .fig) | SKILL.md bagian 5 | `tools/mover.py` dua fase, rencana JSONL |
| Verifikasi hasil dan putusan rilis | SKILL.md bagian 6 | `tools/gate.py`, paket bukti seperti `bukti/paket-rilis-contoh/` |
| Buktikan dump benar terhadap FigCraft | SKILL.md bagian 0 langkah 8 | `tools/verifikasi_dump_cli.py` |
| Cek nama layar dan CTA saja | SKILL.md bagian 4 | `tools/cta_check.py` (hasilnya bukan putusan) |
| Lihat status jujur tiap berkas | STATUS.md | satu status dari empat tingkat per berkas |
| Lihat baseline lama dan resep kedaluwarsa | arsip/README.md | angka selalu dengan versinya |

## Isi repo

- SKILL.md: lapis operasi. Alur lengkap, hukum geometri, sensus, audit
  token, konektor, mover, gerbang rilis tunggal, disiplin berkas, aturan
  teks.
- tools/: perkakas yang bisa dijalankan (Python 3, tanpa dependensi di
  luar pustaka standar). Bekerja atas dump JSON skema
  figcraft-node-dump/1, bukan atas berkas .fig langsung; pembangkit dump
  mengubah keluaran `figcraft-cli convert` menjadi skema itu. Mover hanya
  mengedit dump: eksekusi di berkas desain tetap lewat skrip `run`
  FigCraft.
- fixtures/: data uji berbentuk skema dump, termasuk fixture regresi
  halaman rusak (nama lulus, geometri gagal), suite serangan gate
  (fixtures/serangan/), dan dump nyata SnugCall (fixtures/nyata/).
- tests/: rangkaian uji semua perkakas plus tiga uji mock Node.
- bukti/: paket bukti hasil gerbang yang bisa diperiksa.
- docs/: konversi .fig ke JSON yang dijalankan dan kasus regresi
  SnugCall.
- snippets/: 17 pola kode Figma Plugin API. Statusnya per berkas ada di
  STATUS.md: sebagian laporan praktik, sebagian terdokumentasi dan
  belum diuji live. Kode Plugin API tidak berjalan langsung di
  FigCraft; dua runtime itu tidak dicampur di repo ini.
- knowledge/: pendalaman dan kronologi. Aturan aktifnya diringkas di
  SKILL.md; status tiap berkas di STATUS.md.

## Aturan konflik

Skill ini mengatur cara kerja. Bila brief menamai berkas masukan atau
menentukan prosedur publikasi, brief yang menang untuk dua hal itu.
Versi lama aturan ini (skill menang mutlak atas brief) dicabut pada
putaran perbaikan roast karena bisa menimpa instruksi berkas dan
publikasi yang sah.
