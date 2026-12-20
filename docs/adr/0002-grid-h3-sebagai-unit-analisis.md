# 0002. Grid H3 sebagai unit analisis spasial

| | |
| --- | --- |
| Status | Diterima (dicatat ulang 2026-12-20 dari keputusan v1). Resolusi diubah untuk v2, lihat bagian Akibat |
| Tanggal | 2025-08-31 |
| Terkait | commit `44b78a7`, `2e6d6e6`; `backend/app/models/geo.py`; [spec v2 §5.2](../specs/v2-denpasar.md) |

## Konteks

Skor perlu dihitung per area kecil yang seragam supaya bisa dibandingkan dan ditampilkan sebagai heatmap. Batas administratif (kecamatan, desa) ukurannya sangat berbeda-beda dan terlalu kasar untuk pemilihan lokasi usaha.

## Keputusan

Kita memakai grid heksagonal **H3** (Uber) sebagai unit analisis. Semua fitur (populasi, POI, jalan) diagregasi ke sel H3, dan skor disimpan per sel. v1 memakai resolusi 8.

## Pilihan lain yang ditimbang

- **Batas desa/kelurahan:** ukurannya tidak seragam dan terlalu kasar.
- **Grid persegi (mis. 250 m):** jarak ke tetangga tidak seragam (tetangga diagonal lebih jauh), dan tidak punya sistem ID hierarkis yang praktis.
- **Hitung langsung per titik tanpa grid:** fleksibel, tapi heatmap harus dihitung ulang terus dan mahal.

## Akibat

- Heatmap cukup membaca tabel skor per sel. Area tangkapan mudah dibuat dengan cincin tetangga (`grid_disk`).
- Hasil hanya setajam resolusi grid.
- **Untuk v2:** resolusi utama menjadi **9** (±0,1 km² per sel, ±1.200 sel untuk Denpasar), karena resolusi 8 (±0,74 km², ±170 sel) terlalu kasar untuk kota seluas ±126 km². Pustaka naik ke `h3` 4.x. Perubahan ini cukup dicatat di spec v2 karena konsep keputusannya tetap sama.
