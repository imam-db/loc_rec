# 0005. Denpasar sebagai kota demo, kota sebagai konfigurasi

| | |
| --- | --- |
| Status | Diterima |
| Tanggal | 2026-12-20 |
| Terkait | [spec v2 §4](../specs/v2-denpasar.md), [ADR 0006](0006-sumber-data-v2.md) |

## Konteks

- v1 menyasar Surabaya, dan nama kota tertanam di kode, data dummy, dan skrip (mis. `fix_surabaya_data.py`).
- Untuk portofolio, kota yang dipilih kurang penting dibanding dua hal: kemampuan memvalidasi hasil dengan pengetahuan lokal, dan sistem yang bisa dipakai untuk kota lain.
- Data Denpasar dicek 2026-12-20:
  - batas wilayah OSM lengkap (4 kecamatan, 43 desa/kelurahan);
  - populasi per desa tersedia dari Disdukcapil (CSV/JSON);
  - Overture memiliki ±19 ribu POI ber-confidence ≥ 0,7 di dalam batas kota.
- Ukuran Denpasar (±126 km², ±670 ribu jiwa) pas untuk demo di hosting gratis.

## Keputusan

1. **Denpasar** menjadi kota demo v2, menggantikan Surabaya.
2. **Kota adalah konfigurasi, bukan kode:** tiap kota punya `config/cities/<slug>.yaml` (batas, sumber populasi, pemetaan kategori, bobot, radius), dan pipeline dijalankan dengan `--city <slug>`. Tidak boleh ada nama kota yang ditulis langsung di kode aplikasi.
3. Kota kedua ditambahkan hanya setelah v2 stabil, sebagai bukti bahwa sistemnya bisa dipakai ulang.

## Pilihan lain yang ditimbang

- **Tetap Surabaya:** datanya juga tersedia, tapi tidak ada alasan kuat untuk mempertahankannya. Pilihan pengguna jatuh ke Denpasar.
- **Kota besar seperti Jakarta:** datanya lebih berat untuk hosting gratis, dan wilayahnya terpecah ke beberapa kota administrasi.
- **Kota di luar Jawa yang lebih kecil:** data OSM dan POI cenderung lebih tipis.

## Akibat

- Kategori bisa disesuaikan dengan karakter kota. Denpasar punya ±2.300 hotel dan penginapan, jadi kategori yang terkait pariwisata relevan.
- Data per desa Disdukcapil hanya berlaku untuk Denpasar. Kota lain butuh sumber populasi sendiri, dan ini dideklarasikan di konfigurasinya.
- Data dummy dan skrip Surabaya v1 tidak dibawa ke v2.
