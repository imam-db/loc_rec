# API v2

FastAPI hanya baca. Data dimuat ke memori dari **snapshot** per kota di `snapshots/<kota>/`, hasil tahap pipeline `export`. Tidak ada database ([ADR 0010](../docs/adr/0010-hosting-cloudflare-containers-tanpa-postgis.md)). Rincian endpoint dan model skor ada di [spec v2 §5.4–5.12](../docs/specs/v2-denpasar.md).

## Menjalankan (lokal)

Semua perintah dijalankan dari akar repo. Snapshot Denpasar sudah di-commit, jadi pipeline tidak perlu dijalankan dulu.

```bash
pip install -r api/requirements.txt
uvicorn api.main:app --reload       # dokumentasi interaktif: http://localhost:8000/docs
```

Untuk memperbarui snapshot: `python -m pipeline run --city denpasar` (atau hanya `--stage scores --stage export` bila data mentah sudah ada).

| Variabel | Bawaan | Keterangan |
| --- | --- | --- |
| `SNAPSHOT_DIR` | `snapshots` | Folder berisi satu subfolder per kota |
| `CORS_ORIGINS` | `http://localhost:3000` | Dipisah koma. Kosong di produksi (frontend di domain yang sama) |
| `RATE_LIMIT_PER_MINUTE` | `60` | Per IP, di memori, per proses |
| `TRUST_PROXY` | `false` | Pakai `X-Forwarded-For` (hanya di belakang proxy tepercaya, mis. Worker Cloudflare) |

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

Tes memakai kota sintetis `uji` ([tests/fixture_city.py](tests/fixture_city.py)) yang ditulis sebagai snapshot di folder sementara, jadi tidak butuh database. Kota yang sama dipakai E2E frontend: `python -m api.tests.fixture_city <folder>`.

```bash
pip install -r pipeline/requirements.txt -r api/requirements.txt
python -m pytest api/tests pipeline/tests
```

## Image container

[`Dockerfile`](../Dockerfile) di akar repo membangun image API (FastAPI, modul skor pipeline, dan `snapshots/`). Image ini dijalankan di Cloudflare Containers lewat [deploy/](../deploy/README.md). CI membangun dan menguji image ini di setiap push.
