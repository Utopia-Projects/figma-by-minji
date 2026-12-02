---
version: alpha
name: <Nama Brand>
description: <Satu kalimat sistem desain brand ini.>
colors:
  primary: "#1A1C1E"
  secondary: "#6C7278"
  tertiary: "#B8422E"
  neutral: "#F7F5F2"
typography:
  display:
    fontFamily: <Font Judul>
    fontSize: 3rem
    fontWeight: 400
    lineHeight: 1.05
  body:
    fontFamily: <Font Teks>
    fontSize: 1rem
    fontWeight: 400
    lineHeight: 1.6
rounded:
  sm: 0.5rem
  md: 1rem
  lg: 2rem
  full: 999px
spacing:
  gutter: 1.25rem
  section: 6rem
motion:
  standard:
    duration: 250ms
    timingFunction: "ease-out"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.neutral}"
    rounded: "{rounded.full}"
    padding: "14px 28px"
---

# <Nama Brand>

## Overview

<Kepribadian brand, protagonis, audiens, dan rasa yang harus muncul. Satu brand, satu protagonis, satu narasi.>

## Colors

- **Primary:** <peran warna utama.>
- **Secondary:** <peran warna penopang.>
- **Tertiary:** <peran aksen, penggerak interaksi.>
- **Neutral:** <kanvas dan latar.>

## Typography

<Pasangan font dan perannya. Ukuran cair dicatat dengan nilai token sebagai nilai maksimum rentangnya.>

## Layout

<Grid, gutter, ritme bab, dan aturan komposisi utama.>

## Elevation & Depth

<Aturan bayangan dan kedalaman; bila tidak dipakai, tulis terus terang.>

## Shapes

<Skala radius dan bentuk khas, misalnya tombol pil penuh.>

## Motion & Micro-interaction

<Kurva ease, durasi standar, pola reveal, dan penghormatan prefers-reduced-motion.>

## Voice & Content Strategy

<Bahasa, nada, aturan klaim, dan format angka atau harga.>

## Components

<Komponen kunci dan tokennya; pola bersama seperti lapisan drawer dan modal.>

## Do's and Don'ts

<Aturan keras brand: yang selalu dilakukan dan yang tidak pernah dilakukan.>

## Kontrak unit dan spacing (wajib untuk audit token)

Templat di atas mencampur satuan (rem di typography dan spacing, px di
padding komponen seperti "14px 28px"). Itu sah sebagai dokumen brand,
tetapi audit token tidak menebak: sebelum dokumen seperti ini dipakai
sebagai sumber audit, kontrak berikut wajib diisi.

- Akar rem: 16 px (1 rem = 16 px), kecuali dinyatakan lain di sini.
- Semua nilai spacing dikonversi ke px sebelum dibandingkan.
- Skala spacing yang diakui dokumen ini wajib menyebut token perannya,
  bukan cuma dua entri `gutter` dan `section`: padding tepi layar,
  padding dalam kartu, jarak antar anak, jarak antar grup. Contoh
  pemetaan peran yang terisi ada di fixtures/tokens.json dan
  fixtures/token-mapping.json di repo figma-by-minji, dan auditnya
  dijalankan tools/token_audit.py.
- Nilai komponen seperti "14px 28px" dibaca sebagai pasangan vertikal
  dan horizontal dari properti padding komponen itu; ia bukan token
  spacing sampai dipetakan ke peran oleh berkas pemetaan.

## Contoh terisi (ringkas, fiktif, buat bentuk)

```yaml
---
version: alpha
name: ContohKala
description: Sistem desain contoh buat menunjukkan bentuk terisi.
colors:
  primary: "#1C2C27"
  neutral: "#F7F5F2"
spacing:
  pagePadding: 24px
  cardPadding: 16px
  itemGap: 12px
  groupGap: 30px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.neutral}"
    padding: "14px 28px"
---
```

Receipt lulus untuk salinan lokal templat ini: dokumen contoh di atas
lolos pemeriksaan bentuk (frontmatter terbaca, semua token spacing
yang dirujuk komponen ada nilainya, satuan tercampur sudah dikontrak
di bagian ini). Pemeriksaan bentuk ini belum punya lint berversi di
repo; mencantumkan perintah lint tanpa alatnya adalah jenis klaim
yang dicabut putaran perbaikan roast, jadi statusnya dinyatakan apa
adanya: diperiksa manual terhadap kontrak di atas.
