# Architecture Decision Records (ADR)

ADR mencatat **kenapa** sebuah keputusan besar diambil: konteks, keputusan, pilihan lain yang ditimbang, dan akibatnya.

Aturan:
- Satu keputusan, satu file: `NNNN-judul-singkat.md`, nomor berurutan. Mulai dari [templat.md](templat.md).
- ADR yang sudah **Diterima** tidak diubah isinya. Bila keputusan berubah, tulis ADR baru dan ubah status yang lama menjadi "Digantikan oleh NNNN".
- Status: Diusulkan → Diterima / Ditolak → (Digantikan oleh NNNN).

| No | Judul | Status | Tanggal |
| --- | --- | --- | --- |
| [0001](0001-stack-fastapi-postgis-nextjs.md) | Stack: FastAPI, PostgreSQL + PostGIS, Next.js + MapLibre | Diterima, bagian PostGIS digantikan oleh 0010 | 2025-08-31 |
| [0002](0002-grid-h3-sebagai-unit-analisis.md) | Grid H3 sebagai unit analisis spasial | Diterima | 2025-08-31 |
| [0003](0003-skor-berbobot-dihitung-di-muka.md) | Skor lokasi berbobot per kategori, dihitung di muka | Diterima | 2025-08-31 |
| [0004](0004-v2-ramping-untuk-portofolio.md) | Bangun ulang sebagai v2 yang ramping untuk portofolio | Diterima | 2026-12-20 |
| [0005](0005-denpasar-dan-kota-sebagai-konfigurasi.md) | Denpasar sebagai kota demo, kota sebagai konfigurasi | Diterima | 2026-12-20 |
| [0006](0006-sumber-data-v2.md) | Sumber data v2: Overture, OSM, WorldPop, Disdukcapil | Diterima | 2026-12-20 |
| [0007](0007-tanpa-auth-langganan-redis-di-v2.md) | v2 tanpa login, langganan, dan Redis | Diusulkan | 2026-12-20 |
| [0008](0008-skema-db-dibangun-ulang-tanpa-alembic.md) | Skema database v2 dibangun ulang dari pipeline, tanpa Alembic | Digantikan oleh 0010 | 2026-12-20 |
| [0009](0009-frontend-v2-ramping-di-web.md) | Frontend v2 ditulis ulang di `web/`, MapLibre langsung, peta dasar OpenFreeMap | Diterima | 2026-12-20 |
| [0010](0010-hosting-cloudflare-containers-tanpa-postgis.md) | Hosting di Cloudflare: FastAPI di Containers, data snapshot di memori tanpa PostGIS | Diterima | 2026-12-20 |

ADR 0001–0003 adalah keputusan v1 yang baru ditulis pada 2026-12-20. Tanggalnya mengikuti commit asal keputusan tersebut.
