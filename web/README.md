# Frontend v2

Next.js (App Router) + MapLibre + TanStack Query + Tailwind. Satu halaman peta dengan tiga mode dan halaman `/tentang`. Keputusan desainnya ada di [spec v2 §5.11](../docs/specs/v2-denpasar.md) dan [ADR 0009](../docs/adr/0009-frontend-v2-ramping-di-web.md).

## Menjalankan (lokal)

Butuh API v2 yang berjalan (lihat [api/README.md](../api/README.md)).

```bash
cd web
npm install
cp .env.example .env.local   # sesuaikan bila API tidak di http://localhost:8000
npm run dev                  # http://localhost:3000
```

`npm run dev` dan `npm run build` lebih dulu menyalin worker MapLibre ke `public/maplibre/` (`scripts/copy-maplibre-worker.mjs`), karena bundler Next.js tidak bisa memuatnya langsung dari `node_modules`.

| Variabel | Bawaan | Keterangan |
| --- | --- | --- |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Alamat API v2 |
| `NEXT_PUBLIC_MAP_STYLE` | `https://tiles.openfreemap.org/styles/positron` | Gaya peta dasar MapLibre |

## Struktur

| Berkas | Isi |
| --- | --- |
| `src/app/page.tsx` | Halaman peta (`/`). State mode, kategori, dan titik tersimpan di URL, mis. `/?mode=titik&kategori=kopi&lat=-8.65&lon=115.22` |
| `src/app/tentang/page.tsx` | Metodologi, bobot, keterbatasan, ringkasan data, sumber dan lisensi |
| `src/components/Explorer.tsx` | Panel samping dan tiga mode (analisis titik, peta panas, multi-cabang) |
| `src/components/MapView.tsx` | Pembungkus MapLibre: heatmap res 8/9, area tangkapan, kompetitor, penanda |
| `src/components/ScorePanel.tsx`, `Legend.tsx`, `BranchForm.tsx` | Panel hasil |
| `src/lib/api.ts` | Klien dan tipe API |

Nama dan koordinat kota tidak ditulis di kode: semuanya diambil dari API (`/cities`).

## Tes

```bash
npm test             # tes komponen (Vitest + Testing Library), src/**/*.test.tsx
npm run typecheck
```

**E2E (Playwright)** menjalankan API dan web sendiri (port 8001 dan 3001), setelah menulis snapshot kota sintetis `uji` ke `web/.e2e-snapshots/`. Tidak butuh database:

```bash
npx playwright install chromium      # sekali saja; atau pakai Chrome terpasang: PW_CHANNEL=chrome
npm run test:e2e
```

Pastikan tidak ada `next dev` lain yang berjalan di folder ini.

**Ekspor statis untuk Cloudflare:** `npm run build:static` menulis situs ke `out/`, dengan API dipanggil di domain yang sama (`/api/v1`). Hasilnya disajikan Worker di [deploy/](../deploy/README.md) ([ADR 0010](../docs/adr/0010-hosting-cloudflare-containers-tanpa-postgis.md)). CI menjalankan semua tes di atas (`.github/workflows/v2.yml`).
