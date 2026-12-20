# CLAUDE.md

Panduan untuk Claude (dan kontributor) yang bekerja di repo ini.

## Proyek

Location Intelligence App: skor prospek lokasi usaha berbasis data spasial. Diposisikan sebagai **proyek portofolio** ([ADR 0004](docs/adr/0004-v2-ramping-untuk-portofolio.md)).

- **v1** (branch `main`, tag `v1-final`, arsip): Surabaya, data dummy, ±33 ribu baris. Tidak dikembangkan lagi. Skrip pengembangan lamanya ada di `backend/scripts/dev/`.
- **v2** (branch `v2`, sedang direncanakan): versi ramping untuk **Denpasar** dengan data nyata. Acuan utama: [docs/specs/v2-denpasar.md](docs/specs/v2-denpasar.md).

Stack v2: FastAPI + H3 dengan data snapshot di memori (backend), Next.js + MapLibre (frontend), pipeline data Python offline; hosting Cloudflare Worker + Containers ([ADR 0001](docs/adr/0001-stack-fastapi-postgis-nextjs.md), [ADR 0002](docs/adr/0002-grid-h3-sebagai-unit-analisis.md), [ADR 0010](docs/adr/0010-hosting-cloudflare-containers-tanpa-postgis.md)). v1 memakai PostgreSQL/PostGIS.

## Aturan dokumentasi

Semua perubahan didokumentasikan **di repo**, dalam Bahasa Indonesia. Peta lengkapnya ada di [docs/README.md](docs/README.md).

| Dokumen | Isi |
| --- | --- |
| `CHANGELOG.md` | **Apa** yang berubah. Tabel ringkasan (tanggal, PR, perubahan, tautan spec/ADR), lalu Ditambah / Diubah / Diperbaiki. Terbaru di atas |
| `docs/adr/NNNN-judul.md` | **Kenapa** keputusan besar diambil. Daftar di `docs/adr/README.md`, templat di `docs/adr/templat.md` |
| `docs/specs/<fitur>.md` | Rincian teknis fitur, ditulis sebelum implementasi |
| `docs/roadmap.md` | Rencana dan status fitur |

- **Setiap commit atau PR memperbarui `CHANGELOG.md`** di commit yang sama. Perubahan sepele boleh digabung dalam satu entri.
- **Keputusan yang sulit diubah nanti** dicatat sebagai ADR baru. ADR yang sudah Diterima tidak diubah isinya: tulis ADR baru dan tandai yang lama "Digantikan oleh NNNN".
- Fitur menengah ke atas punya spec di `docs/specs/` sebelum dikerjakan.

## Aturan v2

- Kota adalah konfigurasi (`config/cities/<slug>.yaml`). Jangan menulis nama kota langsung di kode aplikasi ([ADR 0005](docs/adr/0005-denpasar-dan-kota-sebagai-konfigurasi.md)).
- Jangan memakai data karangan untuk faktor skor. Faktor tanpa sumber nyata dihapus, bukan diisi dummy ([ADR 0006](docs/adr/0006-sumber-data-v2.md)).
- Data mentah dan hasil antara pipeline disimpan di `data/` dan tidak di-commit. Snapshot untuk API (`snapshots/<kota>/`, hasil tahap `export`) **di-commit** (ODbL). Pipeline: `python -m pipeline run --city denpasar`, tes: `python -m pytest pipeline/tests` (lihat [pipeline/README.md](pipeline/README.md)).
- API v2 ada di `api/` (bukan `backend/`, yang milik v1): `uvicorn api.main:app --reload` dari akar repo, tes `python -m pytest api/tests` (lihat [api/README.md](api/README.md)). Tanpa database: API memuat `snapshots/` ke memori ([ADR 0010](docs/adr/0010-hosting-cloudflare-containers-tanpa-postgis.md)).
- Frontend v2 ada di `web/` (bukan `frontend/`, yang milik v1): `npm run dev` di `web/` ([web/README.md](web/README.md), [ADR 0009](docs/adr/0009-frontend-v2-ramping-di-web.md)). Nama dan koordinat kota diambil dari API, tidak ditulis di kode. Tes: `npm test` (komponen) dan `npm run test:e2e` (Playwright).
- CI: `.github/workflows/v2.yml` (pipeline, API, frontend, image API Docker, E2E). Deploy: `.github/workflows/deploy.yml` (manual) dan [deploy/README.md](deploy/README.md). Repo publik.
- Atribusi sumber data (OSM, Overture, WorldPop, Disdukcapil) wajib tampil di aplikasi dan README.
- Tidak ada login, langganan, atau Redis di v2 ([ADR 0007](docs/adr/0007-tanpa-auth-langganan-redis-di-v2.md)).
