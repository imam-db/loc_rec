# Deploy ke Cloudflare

Satu Worker Cloudflare melayani demo v2 ([ADR 0010](../docs/adr/0010-hosting-cloudflare-containers-tanpa-postgis.md), [spec §5.12](../docs/specs/v2-denpasar.md)):

- Permintaan biasa dilayani **Workers Static Assets** dari ekspor statis Next.js (`web/out`).
- `/api/*` diteruskan ke satu **Container** yang menjalankan FastAPI ([Dockerfile](../Dockerfile)), dengan IP pengunjung di `X-Forwarded-For`.
- Container tidur setelah 10 menit tanpa permintaan. Permintaan pertama sesudahnya menunggu beberapa detik.

| Berkas | Isi |
| --- | --- |
| [cloudflare.config.ts](cloudflare.config.ts) | Worker, aset, Durable Object, dan Container (CLI `cf`) |
| [src/index.ts](src/index.ts) | Worker: meneruskan `/api/*` ke container dan menunggu container siap |
| [vite.config.ts](vite.config.ts) | Aset statis diambil dari `../web/out` |

## Syarat

- Akun Cloudflare dengan paket **Workers Paid** ($5 per bulan), yang wajib untuk Containers.
- Docker, untuk membangun image. Laptop tanpa Docker bisa deploy lewat GitHub Actions.

## Deploy lewat GitHub Actions (disarankan)

1. Buat API token Cloudflare dengan izin edit untuk Workers Scripts, Containers, dan Durable Objects.
2. Tambahkan rahasia repo `CLOUDFLARE_API_TOKEN` dan `CLOUDFLARE_ACCOUNT_ID`.
3. Jalankan workflow **Deploy Cloudflare** ([.github/workflows/deploy.yml](../.github/workflows/deploy.yml)) dari tab Actions.

Setelah deploy pertama, tunggu beberapa menit: Cloudflare masih menyiapkan container, dan `/api/*` bisa gagal selama itu.

## Deploy dari mesin lokal

```bash
cd web && npm ci && npm run build:static && cd ..
cd deploy && npm ci
npx cf auth login
npx cf deploy
```

## Memperbarui data demo

1. Jalankan pipeline: `python -m pipeline run --city denpasar`. Snapshot baru ditulis ke `snapshots/denpasar/`.
2. Commit snapshot itu bersama entri CHANGELOG.
3. Jalankan workflow deploy lagi. Image baru ikut membawa snapshot.
