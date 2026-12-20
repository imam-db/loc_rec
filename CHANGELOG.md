# Changelog

Semua perubahan penting pada proyek ini dicatat di sini. Entri terbaru ada di atas.
Setiap commit atau PR yang mengubah proyek juga memperbarui file ini (lihat [CLAUDE.md](CLAUDE.md)).

## Ringkasan

| Tanggal | PR / commit | Perubahan | Spesifikasi / ADR |
| --- | --- | --- | --- |
| 2026-12-20 | branch `v2` | Dokumen v2: spec Denpasar, ADR 0001–0007, struktur dokumentasi | [spec v2](docs/specs/v2-denpasar.md), [ADR](docs/adr/README.md) |
| 2026-12-20 | `914322c` (tag `v1-final`) | Penutup v1: pekerjaan heatmap terakhir dirapikan, skrip sementara dipindah ke `backend/scripts/dev/` | [ADR 0004](docs/adr/0004-v2-ramping-untuk-portofolio.md) |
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

## v1-final (2026-12-20, commit `914322c`, tag `v1-final`)

Commit penutup v1 di `main`, sebelum dibangun ulang sebagai v2.

### Diubah
- Heatmap: query skor dan area teratas ditulis ulang. Respons memuat `lat`/`lon`, `area_name`, dan `competitor_count`.
- Frontend heatmap: layer, popup, daftar area teratas, dan pesan error berbahasa Indonesia.
- Kolom `geo_hex_features.area_name` beserta migrasi Alembic `simple_add_area_name`.
- `docker-compose.yml` dan `docker-compose.postgis.yml` ditambahkan (kata sandi bawaan khusus pengembangan lokal).

### Diperbaiki
- Exception handler memanggil `track_error` dengan argumen yang benar (sebelumnya `endpoint=` menyebabkan `TypeError`).
- Sintaks generic arrow di `network-status.tsx` dan tanda kutip ter-escape di `auth-flow.test.tsx` yang membuat `tsc` gagal mem-parse.
- Dua error tipe baru di `heatmap-layer.tsx` dan `lib/api.ts`.

### Dihapus / dipindah
- 28 skrip sementara dipindah dari root `backend/` ke `backend/scripts/dev/`, termasuk `geo_temp.py` dan `migrations/001_realistic_data_migration.py`.
- Endpoint uji `/locations/test-heatmap-db` dan `console.log` sisa debug dihapus.
- Perubahan khusus pengujian (CORS hardcode, rate limit dinaikkan, log debug database, kata sandi default) tidak ikut di-commit.

### Keterbatasan yang diketahui (tidak diperbaiki di v1)
- Cek kuota/auth di `/locations/heatmap` dan pelacakan analytics di `/locations/score` masih dinonaktifkan.
- Respons heatmap tidak mengirim geometri hexagon (`geometry: null`).
- Frontend punya 86 error tipe lama (terutama di file tes dan `use-api-with-feedback.ts`), dan konfigurasi Jest rusak (`jest.config.js` CommonJS di paket `"type": "module"`).
- Tes backend tidak dijalankan saat merapikan (butuh PostGIS dan Redis). Hanya dicek kompilasi dan import `app.main`.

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
