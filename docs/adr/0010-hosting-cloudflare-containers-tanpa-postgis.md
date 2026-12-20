# 0010. Hosting di Cloudflare: FastAPI di Containers, data snapshot di memori tanpa PostGIS

| | |
| --- | --- |
| Status | Diterima |
| Tanggal | 2026-12-20 |
| Terkait | [spec v2 §5.12](../specs/v2-denpasar.md), menggantikan [ADR 0008](0008-skema-db-dibangun-ulang-tanpa-alembic.md) dan bagian PostGIS dari [ADR 0001](0001-stack-fastapi-postgis-nextjs.md) |

## Konteks

- Pemilik proyek memilih Cloudflare sebagai hosting demo (spec §9 pertanyaan 3).
- Batas Workers gratis: CPU 10 ms per permintaan dan memori 128 MB. Python Workers berjalan di Pyodide, dan gabungan numpy, pandas, shapely, serta h3 tidak realistis di dalam batas itu.
- Cloudflare tidak menyediakan PostGIS. Memakai PostGIS berarti menambah layanan Postgres di luar Cloudflare (mis. Neon lewat Hyperdrive).
- Data runtime kecil: ±1.500 sel × 4 kategori dan ±2.500 POI kategori usaha, beberapa MB saja. Semua kerja API (cek titik di dalam kota, kompetitor di area tangkapan, heatmap, area teratas, multi-cabang) bisa dikerjakan di memori.
- Deploy Containers membangun image dengan Docker. Laptop pengembang tidak punya Docker, sedangkan runner GitHub Actions punya.

## Keputusan

- **Satu Worker Cloudflare** melayani semuanya:
  - frontend (ekspor statis Next.js) lewat Workers Static Assets;
  - permintaan `/api/*` diteruskan ke satu **Cloudflare Container** yang menjalankan FastAPI yang sama dengan pengembangan lokal.
- Butuh paket **Workers Paid ($5 per bulan)**. Container tidur setelah tidak dipakai, sehingga biaya pemakaian kecil.
- **PostGIS tidak dipakai lagi di runtime.** Tahap pipeline baru `export` menulis **snapshot data** per kota (Parquet + JSON). API memuat snapshot itu ke memori saat mulai.
- **Snapshot di-commit** ke repo (`snapshots/<kota>/`, ±1–2 MB), lengkap dengan catatan lisensi ODbL dan atribusi. Data mentah dan hasil antara pipeline tetap tidak di-commit.
  - Alasan: image dibangun di CI, yang tidak menjalankan pipeline penuh (unduhan besar dan Overpass yang tidak stabil).
  - Bonus: aplikasi bisa dijalankan dari repo tanpa menjalankan pipeline.
- Deploy dijalankan oleh GitHub Actions (job terpisah, dipicu manual), dengan rahasia `CLOUDFLARE_API_TOKEN` dan `CLOUDFLARE_ACCOUNT_ID`.
- Rumus skor tetap hanya di `pipeline/scoring.py`.

## Pilihan lain yang ditimbang

- **API ditulis ulang ke TypeScript di Worker (gratis):** tanpa cold start dan tanpa biaya, tapi rumus multi-cabang harus ada di dua bahasa dan FastAPI hilang dari portofolio. Tidak dipilih pemilik proyek.
- **Python Workers:** batas CPU, memori, dan dukungan paket WebAssembly belum cukup untuk numpy, pandas, shapely, dan h3.
- **Tetap PostGIS di Neon + Hyperdrive:** menambah satu layanan dan satu titik gagal, demi data yang muat di memori.
- **Snapshot di R2, diunduh container saat mulai:** menambah konfigurasi kredensial dan waktu start, tanpa manfaat untuk data sekecil ini.

## Akibat

- Lebih sederhana: tidak ada database untuk dijalankan, dimigrasi, atau dibayar. Tes API dan E2E tidak butuh PostGIS. CI lebih cepat.
- `api/schema.sql`, tahap `load`, serta ketergantungan SQLAlchemy dan psycopg2 dihapus. [ADR 0008](0008-skema-db-dibangun-ulang-tanpa-alembic.md) digantikan keputusan ini.
- Permintaan pertama setelah container tidur menunggu container bangun (beberapa detik). Frontend menampilkan pesan "menyiapkan server".
- Snapshot yang di-commit berisi data turunan OSM, sehingga snapshot dirilis di bawah **ODbL 1.0**, dengan atribusi semua sumber di `snapshots/<kota>/LISENSI.md`.
- Memperbarui data demo: jalankan pipeline lokal, commit snapshot baru, lalu jalankan workflow deploy.
- Pembatasan laju di memori tetap berlaku karena hanya ada satu instance container. Worker meneruskan IP asli pengunjung lewat `X-Forwarded-For`.
