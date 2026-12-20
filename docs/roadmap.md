# Roadmap

Arah saat ini: **v2 ramping untuk portofolio, kota demo Denpasar** ([ADR 0004](adr/0004-v2-ramping-untuk-portofolio.md), [spec v2](specs/v2-denpasar.md)).

## v2: status per fase

| Fase | Isi | Status |
| --- | --- | --- |
| 0. Dokumen | Spec v2, ADR 0001–0007, CHANGELOG, roadmap | Selesai 2026-12-20 |
| 1. Pipeline data | Batas wilayah, populasi (WorldPop + Disdukcapil), POI (Overture + OSM), jalan; verifikasi lisensi dan kategori | Selesai 2026-12-20 ([pipeline/](../pipeline/README.md)) |
| 2. Skor dan API | Model skor (spec §5.4), endpoint (spec §5.8) | Selesai 2026-12-20 ([api/](../api/README.md), [ADR 0008](adr/0008-skema-db-dibangun-ulang-tanpa-alembic.md)) |
| 3. Frontend | Analisis titik, heatmap + area teratas, multi-cabang, halaman `/tentang` | Selesai 2026-12-20 ([web/](../web/README.md), [ADR 0009](adr/0009-frontend-v2-ramping-di-web.md)) |
| 4. Tes dan CI | Tes unit, API, frontend, E2E; CI hijau | Selesai 2026-12-20 ([workflow](../.github/workflows/v2.yml)) |
| 5. Rilis | Deploy demo, README etalase, validasi lapangan | Berjalan: hosting Cloudflare siap deploy ([ADR 0010](adr/0010-hosting-cloudflare-containers-tanpa-postgis.md), [deploy/](../deploy/README.md)); deploy pertama, README etalase, dan validasi lapangan belum |

### Ditunda (setelah v2)
- Rekomendasi jenis usaha untuk satu titik (kandidat v2.1).
- Kota kedua sebagai bukti sistem bisa dipakai ulang.
- Algoritma multi-cabang *maximal coverage*.

## v1: status akhir (arsip)

Mengikuti `.kiro/specs/location-intelligence-mvp/tasks.md`. Kota Surabaya, data dummy.

| Tugas | Isi | Status |
| --- | --- | --- |
| 1–8 | Struktur, skema spasial, data dummy, skor, API, auth, heatmap, multi-cabang | Selesai |
| 9–13 | Frontend: peta, analisis, heatmap, perbandingan, multi-cabang | Selesai |
| 14–16 | Auth dan langganan, penanganan error, monitoring | Selesai |
| 17 | Rangkaian tes backend | Belum, dihentikan (digantikan v2) |
| 18 | Tes frontend dan QA | Belum, dihentikan (digantikan v2) |
| 19 | Pipeline deploy dan produksi | Belum, dihentikan (digantikan v2) |
| 20 | Tes integrasi akhir dan validasi performa | Belum, dihentikan (digantikan v2) |
