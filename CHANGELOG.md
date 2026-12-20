# Changelog

Semua perubahan penting pada proyek ini dicatat di sini. Entri terbaru ada di atas.
Setiap commit atau PR yang mengubah proyek juga memperbarui file ini (lihat [CLAUDE.md](CLAUDE.md)).

## Ringkasan

| Tanggal | PR / commit | Perubahan | Spesifikasi / ADR |
| --- | --- | --- | --- |
| 2026-12-20 | branch `v2` | Fase 5 (awal): hosting Cloudflare (Worker + Containers), API tanpa PostGIS dari snapshot | [spec v2 §5.12](docs/specs/v2-denpasar.md), [ADR 0010](docs/adr/0010-hosting-cloudflare-containers-tanpa-postgis.md) |
| 2026-12-20 | branch `v2` | Fase 4: tes komponen, E2E Playwright, CI GitHub Actions v2; repo dibuka publik | [spec v2 §6](docs/specs/v2-denpasar.md) |
| 2026-12-20 | branch `v2` | Fase 3: frontend v2 (`web/`): analisis titik, peta panas, multi-cabang, `/tentang` | [spec v2 §5.11](docs/specs/v2-denpasar.md), [ADR 0009](docs/adr/0009-frontend-v2-ramping-di-web.md) |
| 2026-12-20 | branch `v2` | Fase 2: model skor, muat ke PostGIS, API v2 (`api/`) | [spec v2 §5.4–5.10](docs/specs/v2-denpasar.md), [ADR 0008](docs/adr/0008-skema-db-dibangun-ulang-tanpa-alembic.md) |
| 2026-12-20 | branch `v2` | Fase 1: pipeline data Denpasar (batas, populasi, POI, jalan, laporan) | [spec v2 §5.3](docs/specs/v2-denpasar.md), [ADR 0006](docs/adr/0006-sumber-data-v2.md) |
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

### Ditambah (Fase 5, hosting)
- [ADR 0010](docs/adr/0010-hosting-cloudflare-containers-tanpa-postgis.md): hosting di Cloudflare. FastAPI berjalan di Containers, frontend di Workers Static Assets, tanpa PostGIS.
- Tahap pipeline **`export`** (`pipeline/stages/export.py`) menulis snapshot ke `snapshots/<kota>/`: `city.json`, `cells.parquet`, `scores.parquet`, `pois.parquet`, dan `LISENSI.md` (ODbL). Snapshot Denpasar (±1,2 MB) di-commit.
- `api/store.py`: data kota dimuat ke memori dari snapshot. Cek titik di dalam kota dengan shapely, jarak kompetitor dengan haversine.
- `Dockerfile` (akar repo) untuk image API, dan `deploy/` (CLI `cf`): Worker yang meneruskan `/api/*` ke container, Durable Object pengelola container, dan aset statis dari `web/out`.
- `npm run build:static` di `web/`: ekspor statis Next.js dengan API di domain yang sama.
- Workflow `.github/workflows/deploy.yml` (manual) untuk deploy ke Cloudflare. Job CI baru membangun image API dan menguji endpoint-nya.
- `api/tests/test_snapshot.py`: format snapshot fixture dan snapshot yang di-commit bisa dimuat.

### Diubah (Fase 5, hosting)
- API tidak lagi memakai PostgreSQL. `DATABASE_URL` diganti `SNAPSHOT_DIR`, dan SQLAlchemy serta psycopg2 dihapus. Kontrak endpoint tetap. `/health` tidak lagi melaporkan status database.
- Tes API dan E2E memakai snapshot sintetis di folder sementara. CI tidak lagi butuh service PostGIS.
- `api/requirements.txt` cukup untuk menjalankan API saja, tanpa ketergantungan berat pipeline.

### Dihapus (Fase 5, hosting)
- Tahap pipeline `load`, `api/schema.sql`, `api/db.py`, dan `api/cities.py`. [ADR 0008](docs/adr/0008-skema-db-dibangun-ulang-tanpa-alembic.md) digantikan ADR 0010.

### Ditambah (Fase 4)
- **Tes komponen frontend** (Vitest + Testing Library, `npm test` di `web/`): panel skor, legenda, warna skor, form dan hasil multi-cabang. 9 tes.
- **E2E Playwright** (`npm run test:e2e` di `web/`): S1 lewat tautan dan klik peta, titik di luar kota, S2 peta panas dan area teratas, S3 multi-cabang, halaman `/tentang`. 5 tes, berjalan terhadap kota sintetis `uji`.
- `api/tests/fixture_city.py`: kota sintetis `uji` dipisah dari conftest supaya bisa dipakai tes API dan E2E (`python -m api.tests.fixture_city <url>`).
- **CI GitHub Actions** `.github/workflows/v2.yml`: empat job (pipeline, API dengan service PostGIS, frontend, E2E).

### Diperbaiki (Fase 4)
- Deduplikasi POI gagal bila nama kosong berupa `NaN` (perilaku pandas 3, ketahuan di CI). Ditambah tesnya.

### Diubah (Fase 4)
- Repo GitHub dijadikan publik supaya GitHub Actions bisa berjalan.
- Action GitHub memakai versi terbaru (checkout, setup-python, setup-node, upload-artifact v7) karena runtime Node 20 sudah usang.
- Workflow v1 `ci-cd.yml` dihapus di branch `v2` (menguji `frontend/` dan `backend/` milik v1).

### Ditambah (Fase 3)
- **Frontend v2** di `web/` (Next.js 16, React 19, MapLibre 6, TanStack Query, Tailwind 4), ±1.100 baris:
  - Analisis titik: klik peta → skor, label, kelengkapan data, rincian lima faktor, kompetitor terdekat, area tangkapan di peta. Titik dan kategori tersimpan di URL sehingga hasil bisa dibagikan.
  - Peta panas: res 8 saat zoom jauh, res 9 saat zoom dekat, skor muncul saat kursor di atas sel, legenda, 10 area teratas yang bisa diklik.
  - Multi-cabang: jumlah cabang dan jarak minimum, penanda bernomor, skor sebelum dan sesudah penalti berbagi pasar.
  - Halaman `/tentang`: cara skor dihitung, bobot per kategori (dari API), keterbatasan, ringkasan data, sumber dan lisensi.
  - Atribusi semua sumber data di pojok peta. Tata letak menyesuaikan layar sempit.
- Peta dasar OpenFreeMap (tanpa kunci API).
- API: `/cities` menambah `bbox`, `pusat`, serta `bobot` dan `pembangkit` per kategori; `/cities/{city}/sources` menambah `ringkasan`.
- ADR 0009: frontend v2 ditulis ulang di `web/`, MapLibre langsung, peta dasar OpenFreeMap.

### Ditambah (Fase 2)
- **Model skor** `pipeline/scoring.py`: lima faktor (populasi, kejenuhan, aktivitas, pembangkit, akses) di area tangkapan cincin H3, normalisasi persentil terhadap sel di dalam kota, label, kelengkapan data, dan multi-cabang greedy dengan penalti kanibalisasi. Fungsi yang sama dipakai pipeline dan API.
- Tahap pipeline `scores` (`hex_features.parquet`, `hex_scores.parquet`) dan `load` (ke PostGIS; jalan otomatis bila `DATABASE_URL` di-set).
- **API v2** di `api/` (FastAPI, hanya baca): `/health`, `/cities`, `/cities/{city}/sources`, `/score`, `/heatmap` (JSON atau GeoJSON, res 8 = rata-rata sel anak), `/top-areas` (tanpa sel bertetangga), `/multi-branch`. Titik di luar kota → 422. Pembatasan laju per IP di memori.
- Skema `api/schema.sql` (cities, admin_areas, pois, hex_features, hex_scores).
- Parameter skor per kategori di `config/cities/denpasar.yaml`: bobot, `catchment_k` (minimarket k = 1), dan kelompok pembangkit. Validasi: bobot lengkap, non-negatif, berjumlah 1.
- 26 tes model skor (invarian: kompetitor bertambah tidak menaikkan skor, populasi bertambah tidak menurunkan skor, skor 0–100, multi-cabang) dan 15 tes API terhadap kota sintetis di PostGIS (`TEST_DATABASE_URL`).
- ADR 0008: skema database dibangun ulang dari pipeline, tanpa Alembic.

### Diperbaiki (Fase 2)
- `cells_covering` mengembalikan sel ganda untuk batas berbentuk MultiPolygon (5 sel di Denpasar). Jumlah sel Denpasar menjadi 1.530.

### Diubah (Fase 2)
- Spec v2 §5.7 (tanpa Alembic) dan §5.10 baru (keputusan rinci Fase 2). Status Fase 2 selesai.

### Ditambah (Fase 1)
- **Pipeline data v2** (`pipeline/`, `python -m pipeline run --city <slug>`), dengan konfigurasi kota di `config/cities/denpasar.yaml`:
  - `boundary`: batas kota, 4 kecamatan, dan 42 desa dari OSM.
  - `population`: raster WorldPop 100 m dikalibrasi per piksel ke data Disdukcapil per desa, dengan "wilayah sisa" untuk desa tanpa poligon (Serangan), lalu dijumlahkan per sel H3 res 9.
  - `pois`: Overture Places (confidence ≥ 0,7) ditambah POI OSM. Deduplikasi dua tingkat: 30 m dengan nama mirip, 100 m dengan nama hampir sama persis.
  - `roads`: panjang jalan berbobot per sel dan jarak ke jalan utama.
  - `report`: `data/<kota>/laporan.md` berisi jumlah per sumber dan kategori, tabel kalibrasi per desa, serta lisensi dan atribusi.
- 30 tes unit pipeline (`python -m pytest pipeline/tests`): validasi konfigurasi, kalibrasi populasi, klasifikasi dan deduplikasi POI, perakitan poligon OSM, dan panjang jalan per sel.
- `pipeline/README.md` dan `pipeline/requirements.txt`.

### Diubah
- Spec v2: status Disetujui. Kategori `laundry` dipetakan ke `laundry_service` di Overture. Kalibrasi populasi dilakukan per piksel, bukan per hexagon. Jumlah sel Denpasar 1.535. Pertanyaan terbuka 1 dan 2 terjawab.
- ADR 0006 menjadi Diterima, dengan hasil verifikasi lisensi dan temuan data (WorldPop 59% di atas Disdukcapil, Serangan tanpa poligon OSM).
- `.gitignore`: `data/`, `__pycache__/`, `.pytest_cache/`.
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
