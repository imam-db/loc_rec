# 0001. Stack: FastAPI, PostgreSQL + PostGIS, Next.js + MapLibre

| | |
| --- | --- |
| Status | Diterima (dicatat ulang 2026-12-20 dari keputusan v1). Bagian PostGIS digantikan oleh [0010](0010-hosting-cloudflare-containers-tanpa-postgis.md) |
| Tanggal | 2025-08-31 |
| Terkait | commit `eb59414`, `77850f9`, `ba59e4c`; `.kiro/steering/tech.md` |

## Konteks

Aplikasi butuh query spasial (titik dalam poligon, jarak, agregasi per area), API untuk skor lokasi, dan antarmuka peta interaktif. Keputusan ini diambil saat v1 dimulai dan baru ditulis sebagai ADR sekarang.

## Keputusan

- **Backend:** Python + FastAPI, SQLAlchemy + GeoAlchemy2, migrasi dengan Alembic.
- **Database:** PostgreSQL dengan ekstensi PostGIS.
- **Frontend:** Next.js (React, TypeScript), Tailwind, MapLibre GL lewat `react-map-gl`, TanStack Query.

## Pilihan lain yang ditimbang

Tidak tercatat di v1. Alternatif yang lazim:
- **Django + GeoDjango:** lebih berat untuk API yang kecil.
- **Node.js untuk backend:** ekosistem geospasial dan data science Python (shapely, h3, rasterio, duckdb) lebih matang.
- **Google Maps / Mapbox GL:** berbayar dan ada lisensi. MapLibre gratis dan open-source.

## Akibat

- Ekosistem Python bisa dipakai juga untuk pipeline data offline (dipakai di v2).
- Butuh hosting yang mendukung PostGIS. Ini membatasi pilihan hosting gratis.
- Tetap berlaku di v2 (lihat ADR 0004).
