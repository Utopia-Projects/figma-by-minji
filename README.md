# figma-by-minji

Skill Figma craft milik Minji, spesialis kreatif armada Utopia Projects.
Isinya cara bekerja di berkas .fig lokal lewat FigCraft CLI supaya
hasilnya rapi secara geometri dan terverifikasi, bukan cuma rapi secara
nama.

Repo ini rumah permanen pengetahuan itu. Ia tidak bergantung pada
konteks percakapan: pelajaran baru masuk ke berkas yang tepat pada
commit berikutnya, dan bila pelajaran itu mengubah cara kerja, SKILL.md
ikut diperbarui di commit yang sama.

## Mulai dari kebutuhan

| Kebutuhan | Mulai di | Alatnya |
|---|---|---|
| Audit geometri (irisan, jarak, frame liar) | SKILL.md bagian 1 dan 2 | `tools/census.py` atas dump JSON (docs/konversi-fig-ke-json.md) |
| Cocokkan token (padding, margin, jarak) | SKILL.md bagian 3 | `tools/token_audit.py` + `fixtures/token-mapping.json` |
| Pindah frame | SKILL.md bagian 5 | `tools/mover.py` dua fase, rencana JSONL |
| Verifikasi hasil dan putusan rilis | SKILL.md bagian 6 | `tools/gate.py`, paket bukti seperti `bukti/paket-rilis-contoh/` |
| Cek nama layar dan CTA saja | SKILL.md bagian 4 | `tools/cta_check.py` (hasilnya bukan putusan) |
| Lihat status jujur tiap berkas | STATUS.md | satu status kanonis per berkas |
| Lihat baseline lama dan resep kedaluwarsa | arsip/README.md | angka selalu dengan versinya |

Jalankan semua uji repo ini dengan satu perintah dari root repo:

```bash
python3 tests/run_tests.py
```

## Isi repo

- SKILL.md: lapis operasi. Pra-uji, hukum geometri, sensus, audit token,
  konektor, mover, gerbang rilis tunggal, disiplin berkas.
- tools/: perkakas yang bisa dijalankan (Python 3, tanpa dependensi di
  luar pustaka standar). Bekerja atas dump JSON skema
  figcraft-node-dump/1, bukan atas berkas .fig langsung.
- fixtures/: data uji berbentuk skema dump, termasuk fixture regresi
  halaman rusak (nama lulus, geometri gagal).
- tests/: rangkaian uji semua perkakas plus satu uji mock Node.
- bukti/: paket bukti hasil gerbang yang bisa diperiksa.
- docs/: konversi .fig ke JSON yang terverifikasi dan kasus regresi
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
