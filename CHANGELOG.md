# Changelog

Semua perubahan penting pada proyek ini dicatat di sini. Entri terbaru ada di atas.
Setiap commit atau PR yang mengubah proyek juga memperbarui file ini (lihat [CLAUDE.md](CLAUDE.md)).

## Ringkasan

| Tanggal | PR / commit | Perubahan | Spesifikasi / ADR |
| --- | --- | --- | --- |
| 2026-12-20 | branch `v2` | Dokumen v2: spec Denpasar, ADR 0001–0007, struktur dokumentasi | [spec v2](docs/specs/v2-denpasar.md), [ADR](docs/adr/README.md) |
| 2025-09-11 | `4153f02` | Sistem monitoring dan logging | — |
| 2025-09-02 | `3078807` | Penanganan error dan umpan balik pengguna | — |
| 2025-09-02 | `37ac62f` | Docker untuk lingkungan pengembangan | — |
| 2025-09-02 | `d3b3dff`, `139b75e` | Autentikasi, langganan, halaman daftar dan masuk | — |
| 2025-09-02 | `fdbf42a` | UI perbandingan lokasi dan multi-cabang | — |
| 2025-09-02 | `481d4b8` | UI heatmap dan analisis area | — |
| 2025-09-01 | `444e57a` | UI hasil analisis lokasi | — |
| 2025-08-31 | `ba59e4c`, `2ae0888` | Frontend Next.js dan komponen peta | [ADR 0001](docs/adr/0001-stack-fastapi-postgis-nextjs.md) |
| 2025-08-31 | `2e6d6e6`, `4269deb` | API heatmap, perbandingan, dan optimasi multi-cabang | [ADR 0002](docs/adr/0002-grid-h3-sebagai-unit-analisis.md), [ADR 0003](docs/adr/0003-skor-berbobot-dihitung-di-muka.md) |
| 2025-08-31 | `3b97481`, `77850f9` | Backend FastAPI, endpoint skor, sistem pengguna | [ADR 0001](docs/adr/0001-stack-fastapi-postgis-nextjs.md) |
| 2025-08-31 | `eb59414` – `37b8af3` | Struktur proyek, skema spasial, data dummy, algoritma skor | [ADR 0002](docs/adr/0002-grid-h3-sebagai-unit-analisis.md), [ADR 0003](docs/adr/0003-skor-berbobot-dihitung-di-muka.md) |

## [Belum dirilis]

### Ditambah
- Spesifikasi v2 ramping untuk Denpasar: [docs/specs/v2-denpasar.md](docs/specs/v2-denpasar.md).
- ADR 0001–0003, yang mencatat ulang keputusan v1 (stack, grid H3, skor berbobot yang dihitung di muka).
- ADR 0004–0007 untuk v2: bangun ulang sebagai portofolio, Denpasar dan kota sebagai konfigurasi, sumber data, serta tanpa login/langganan/Redis.
- Struktur dokumentasi: `CHANGELOG.md`, `docs/README.md`, `docs/roadmap.md`, `docs/adr/`, `docs/specs/`, `CLAUDE.md`.

### Catatan
- Perubahan kode yang belum di-commit per 2026-12-20 (penulisan ulang heatmap, CORS dan rate limit untuk pengujian, log debug database) **tidak** termasuk entri ini. Nasibnya diputuskan sesuai ADR 0004.

## v1 (2025-08-31 – 2025-09-11)

Dibangun mengikuti spec Kiro `.kiro/specs/location-intelligence-mvp/` (tugas 1–16 selesai, 17–20 belum). Target kota: Surabaya, dengan data dummy.

### Ditambah
- Struktur proyek monorepo (`backend/` FastAPI, `frontend/` Next.js), Docker Compose untuk dev dan prod.
- Skema PostGIS dengan sel H3 resolusi 8 (`geo_hex_features`, `hex_scores`) dan generator data dummy.
- Algoritma skor 0–100 berbobot per kategori (kopi, restoran, laundry, barbershop, ayam goreng) dengan faktor populasi, pendapatan, kompetitor, aksesibilitas, dan risiko.
- Endpoint skor titik, heatmap, area teratas, perbandingan lokasi, optimasi multi-cabang, dan rekomendasi jenis usaha.
- Autentikasi JWT, paket langganan dengan kuota, dan rate limiting.
- Frontend: peta MapLibre, analisis lokasi, heatmap, perbandingan, multi-cabang, rekomendasi usaha, profil, dashboard.
- Penanganan error terpusat, logging terstruktur, monitoring, dan error tracking.
- CI GitHub Actions untuk tes frontend dan backend.
