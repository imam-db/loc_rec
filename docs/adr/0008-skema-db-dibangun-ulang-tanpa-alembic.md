# 0008. Skema database v2 dibangun ulang dari pipeline, tanpa Alembic

| | |
| --- | --- |
| Status | Digantikan oleh [0010](0010-hosting-cloudflare-containers-tanpa-postgis.md) |
| Tanggal | 2026-12-20 |
| Terkait | [spec v2 §5.7 dan §5.10](../specs/v2-denpasar.md), [ADR 0007](0007-tanpa-auth-langganan-redis-di-v2.md) |

## Konteks

- Spec v2 §5.7 awalnya menyebut "migrasi memakai satu jalur Alembic". v1 memakai Alembic, dan pada akhir v1 ada dua jalur migrasi yang saling bertabrakan (`alembic/` dan `migrations/`).
- Di v2, **semua isi database adalah turunan** dari pipeline: batas wilayah, POI, fitur, dan skor. Tidak ada data pengguna, karena tidak ada login (ADR 0007).
- Data per kota kecil (±1.500 sel, ±20 ribu POI) dan dimuat ulang utuh setiap kali pipeline dijalankan.

## Keputusan

- Skema ditulis sebagai satu file SQL yang idempoten (`api/schema.sql`: `CREATE ... IF NOT EXISTS`).
- Tahap pipeline `load` menerapkan skema, lalu mengganti data satu kota secara utuh dalam satu transaksi (`DELETE` baris kota itu, lalu `INSERT`). API hanya membaca.
- Bila skema berubah dengan cara yang tidak kompatibel, tabel dihapus dan pipeline dijalankan ulang. Tidak ada migrasi bertahap.

## Pilihan lain yang ditimbang

- **Alembic:** berguna untuk data yang harus dipertahankan saat skema berubah. Di sini tidak ada data seperti itu, jadi Alembic hanya menambah file dan langkah tanpa manfaat.
- **Pipeline menulis langsung lewat ORM (SQLAlchemy models):** menambah lapisan model yang harus disinkronkan dengan SQL. SQL biasa lebih mudah dibaca untuk tabel sesederhana ini.

## Akibat

- Menyiapkan database baru cukup dengan satu perintah: `python -m pipeline run --city <slug> --stage load`.
- Bila nanti v2 menyimpan data pengguna (mis. analisis tersimpan), keputusan ini harus ditinjau lewat ADR baru, dan tabel data pengguna memerlukan migrasi sungguhan.
