# 0006. Sumber data v2: Overture, OSM, WorldPop, Disdukcapil

| | |
| --- | --- |
| Status | Diusulkan. Menjadi Diterima setelah lisensi diverifikasi di Fase 1 |
| Tanggal | 2026-12-20 |
| Terkait | [spec v2 §4 dan §5.3](../specs/v2-denpasar.md), [docs/data_strategy.md](../data_strategy.md) |

## Konteks

v1 memakai data dummy, sehingga skornya tidak bermakna. Untuk Denpasar, sumber publik dicek pada 2026-12-20. Semua angka di bawah dihitung di dalam batas Kota Denpasar.

| Kategori | OSM | Overture (confidence ≥ 0,7) |
| --- | --- | --- |
| Semua POI usaha | ±2.800 | 19.389 (dari 43.112 total) |
| Kafe + coffee shop | 144 | 855 |
| Restoran + tempat makan | 630 | 3.081 |
| Minimarket | 249 | 216 |
| Gerai Indomaret / Alfamart (cocok nama) | 45 / 30 | 42 / 33 (tanpa saringan confidence) |

- Di OSM, 97% POI punya nama, tapi hanya 13% yang punya jam buka.
- Di area yang sama, OSM punya ±220 ribu bangunan dan ±29.700 ruas jalan.
- Populasi:
  - Disdukcapil Kota Denpasar menerbitkan jumlah penduduk per desa/kelurahan tiap semester di Denpasar Open Data (CSV/JSON). Total 2024 semester 2 adalah 673.270 jiwa.
  - WorldPop menyediakan grid populasi 100 m untuk Indonesia (2020, CC BY 4.0), dan rilis R2025A mencakup 2015–2030.
- Data pendapatan dan risiko per wilayah kecil tidak ditemukan.

## Keputusan

| Kebutuhan | Sumber |
| --- | --- |
| POI dan kompetitor | **Overture Maps Places** (confidence ≥ 0,7), ditambah POI OSM yang belum ada di Overture (dengan deduplikasi) |
| Batas wilayah dan jalan | **OpenStreetMap** |
| Sebaran populasi | **WorldPop 100 m**, dikalibrasi ke total per desa **Disdukcapil** |
| Pendapatan dan risiko | **Tidak dipakai.** Faktornya dihapus dari model, bukan diisi angka karangan |

Setiap snapshot data dicatat tanggalnya. Atribusi dan lisensi tiap sumber ditampilkan di aplikasi (`/tentang`) dan README.

## Pilihan lain yang ditimbang

- **Hanya OSM:** POI usaha terlalu sedikit. Kafe hanya 144, sekitar 1/6 dari Overture.
- **Google Places API:** paling lengkap, tapi berbayar dan syarat penggunaannya membatasi penyimpanan data, sehingga tidak cocok untuk precompute.
- **Hanya data BPS per kecamatan:** terlalu kasar. Hanya 4 kecamatan.
- **Proksi pendapatan dari ukuran bangunan atau harga tanah:** belum ada sumber terbuka yang bisa divalidasi. Bisa ditinjau lagi lewat ADR baru.

## Akibat

- **Minimarket kemungkinan kurang hitung di kedua sumber.** Kategori ini diberi tanda kelengkapan data rendah sampai divalidasi (spec §6.1).
- Model skor kehilangan faktor pendapatan. Ini ditulis terang-terangan sebagai keterbatasan.
- **Lisensi perlu diverifikasi di awal Fase 1, sebelum dibangun di atasnya:**
  - Overture Places diduga CDLA-Permissive-2.0, dengan syarat atribusi per sumber.
  - OSM berlisensi ODbL, wajib atribusi, dan data turunannya bisa terkena syarat share-alike.
  - Lisensi data Disdukcapil di portal belum diketahui.
  - WorldPop berlisensi CC BY 4.0.
- Bila salah satu lisensi tidak cocok, ADR ini ditolak atau diganti dengan ADR baru.
