# API v2

FastAPI hanya baca di atas PostGIS. Semua isi database berasal dari pipeline ([ADR 0008](../docs/adr/0008-skema-db-dibangun-ulang-tanpa-alembic.md)). Rincian endpoint dan model skor ada di [spec v2 §5.4–5.10](../docs/specs/v2-denpasar.md).

## Menjalankan (lokal)

Butuh PostgreSQL dengan ekstensi PostGIS. Semua perintah dijalankan dari akar repo.

```bash
pip install -r api/requirements.txt -r pipeline/requirements.txt

# 1. Buat database kosong, lalu muat data kota (skema ikut dibuat)
export DATABASE_URL=postgresql://user:pass@localhost:5432/locintel
python -m pipeline run --city denpasar --stage scores --stage load

# 2. Jalankan API
uvicorn api.main:app --reload       # dokumentasi interaktif: http://localhost:8000/docs
```

| Variabel | Bawaan | Keterangan |
| --- | --- | --- |
| `DATABASE_URL` | (wajib) | `postgresql://...` |
| `CORS_ORIGINS` | `http://localhost:3000` | Dipisah koma |
| `RATE_LIMIT_PER_MINUTE` | `60` | Per IP, di memori, per proses |
| `TRUST_PROXY` | `false` | Pakai `X-Forwarded-For` (hanya di belakang proxy tepercaya) |

## Endpoint (`/api/v1`)

| Metode | Jalur | Contoh |
| --- | --- | --- |
| GET | `/health` | |
| GET | `/cities` | kategori, tanggal snapshot, ambang label |
| GET | `/cities/{city}/sources` | sumber data dan lisensi |
| POST | `/score` | `{"city": "denpasar", "lat": -8.6563, "lon": 115.2166, "category": "kopi"}` |
| GET | `/heatmap` | `?city=denpasar&category=kopi&res=8&format=geojson` |
| GET | `/top-areas` | `?city=denpasar&category=laundry&limit=10` |
| POST | `/multi-branch` | `{"city": "denpasar", "category": "kopi", "n": 5, "min_distance_km": 1.5}` |

Skor bersifat **relatif di dalam kota** (persentil), bukan prediksi omzet.

## Tes

Tes memakai kota sintetis `uji` ([tests/fixture_city.py](tests/fixture_city.py)) di database khusus tes (nama database harus memuat `test`). Tanpa `TEST_DATABASE_URL`, tes API dilewati. Kota yang sama dipakai E2E frontend: `python -m api.tests.fixture_city <url>`.

```bash
export TEST_DATABASE_URL=postgresql://user:pass@localhost:5432/locintel_test
python -m pytest api/tests pipeline/tests
```
