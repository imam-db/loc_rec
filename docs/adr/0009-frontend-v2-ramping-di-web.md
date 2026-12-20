# 0009. Frontend v2 ditulis ulang di `web/`, MapLibre langsung, peta dasar OpenFreeMap

| | |
| --- | --- |
| Status | Diterima |
| Tanggal | 2026-12-20 |
| Terkait | [spec v2 §5.1, §5.9, §5.11](../specs/v2-denpasar.md), [ADR 0001](0001-stack-fastapi-postgis-nextjs.md), [ADR 0005](0005-denpasar-dan-kota-sebagai-konfigurasi.md) |

## Konteks

- Spec §5.9 menyebut komponen peta v1 (`map-container`, `heatmap-layer`, `location-pin`, `location-search`) sebagai kandidat untuk dipakai ulang "setelah ditinjau".
- Hasil tinjauan Fase 3: komponen itu ±1.900 baris dan terikat ke tipe data v1, ke Surabaya (pusat dan batas peta ditulis di kode), ke `react-map-gl`, dan ke store Zustand. Frontend v1 juga punya 86 galat TypeScript lama dan konfigurasi Jest yang rusak.
- Peta dasar v1 memuat ubin langsung dari `tile.openstreetmap.org`. Kebijakan pemakaian server itu tidak mengizinkan aplikasi memakainya sebagai peta dasar umum.
- v2 hanya butuh tiga mode di satu halaman peta dan satu halaman `/tentang`.

## Keputusan

- Frontend v2 ditulis ulang di folder baru **`web/`** (Next.js App Router, React, TypeScript, Tailwind, TanStack Query). Komponen v1 hanya dijadikan acuan, tidak disalin.
- Peta memakai **`maplibre-gl` langsung** lewat satu komponen pembungkus, tanpa `react-map-gl` dan tanpa Zustand. State cukup di React dan TanStack Query.
- Peta dasar memakai gaya vektor **OpenFreeMap** (`positron`): gratis, tanpa kunci API, dengan atribusi OpenFreeMap, OpenMapTiles, dan OpenStreetMap.
- Pusat dan batas peta diambil dari API (`/cities` mengembalikan `bbox` dan `pusat`), sehingga tidak ada nama atau koordinat kota di kode frontend.
- Folder `frontend/` milik v1 dihapus di Fase 5 bersama `backend/`.

## Pilihan lain yang ditimbang

- **Memakai ulang `frontend/` v1:** harus membuang sebagian besar halaman (auth, langganan, demo, debug) dan memperbaiki konfigurasi yang rusak. Hasilnya tetap membawa ketergantungan yang tidak dipakai. Lebih lama daripada menulis ulang bagian kecil yang dibutuhkan.
- **`react-map-gl`:** nyaman, tapi menambah lapisan di atas MapLibre untuk kebutuhan yang sederhana (beberapa sumber GeoJSON dan penanda).
- **Ubin raster `tile.openstreetmap.org`:** melanggar kebijakan pemakaian untuk aplikasi publik.
- **Peta dasar berbayar atau berkunci (MapTiler, Mapbox):** butuh kunci API dan akun, tidak perlu untuk demo portofolio.

## Akibat

- Kode frontend kecil dan tanpa sisa v1. Target ukuran spec (±5–8 ribu baris) lebih mudah dicapai.
- Bergantung pada layanan gratis OpenFreeMap. Bila layanan itu berubah, cukup ganti URL gaya di satu konstanta (`NEXT_PUBLIC_MAP_STYLE`).
- Tes komponen dan E2E ditambahkan di Fase 4.
