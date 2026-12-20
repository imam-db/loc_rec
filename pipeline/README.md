# Pipeline data

Mengubah data publik menjadi tabel per sel H3 untuk satu kota. Desain lengkap: [spec v2 §5.3](../docs/specs/v2-denpasar.md), sumber data: [ADR 0006](../docs/adr/0006-sumber-data-v2.md).

## Menjalankan

Dari root repo:

```bash
pip install -r pipeline/requirements.txt
python -m pipeline run --city denpasar                  # semua tahap
python -m pipeline run --city denpasar --stage pois     # satu tahap (boleh diulang: --stage pois --stage report)
python -m pipeline run --city denpasar --refresh        # abaikan cache, unduh ulang semua sumber
python -m pytest pipeline/tests                         # tes unit
```

Proses pertama mengunduh ±70 MB dan butuh beberapa menit, karena Overpass API sering sibuk dan dicoba ulang otomatis. Raster WorldPop nasional (51 MB) diunduh utuh karena servernya tidak mendukung unduhan sebagian. Raster itu lalu dipotong ke sekitar kota dan dihapus. Proses berikutnya memakai cache di `data/<kota>/raw/` dan selesai dalam hitungan detik.

## Tahap dan keluaran

Semua keluaran ada di `data/<kota>/`, yang diabaikan git, kecuali snapshot tahap `export`.

| Tahap | Sumber | Keluaran |
| --- | --- | --- |
| `boundary` | OSM (Overpass) | `boundary.geojson`, `admin_areas.parquet` (kecamatan, desa) |
| `population` | WorldPop 100 m + total per desa (Disdukcapil) | `population_hex.parquet` (`h3`, `population`, `worldpop_raw`), `population_desa.parquet` (tabel kalibrasi) |
| `pois` | Overture Places + OSM | `pois.parquet` (`kind`: kategori / pembangkit / lainnya) |
| `roads` | OSM (Overpass) | `roads_hex.parquet` (`road_length_m`, `road_score`, `major_road_m`) |
| `scores` | keluaran tahap di atas + bobot di konfigurasi | `hex_features.parquet` (fitur per sel, `in_city`, desa), `hex_scores.parquet` (skor per sel dan kategori, rincian faktor) |
| `report` | statistik tahap lain | `laporan.md`, `stats.json` |
| `export` | `hex_features`, `hex_scores`, `pois`, batas kota, konfigurasi | snapshot untuk API di `snapshots/<kota>/` (**di-commit**): `city.json`, `cells.parquet`, `scores.parquet`, `pois.parquet`, `LISENSI.md` ([ADR 0010](../docs/adr/0010-hosting-cloudflare-containers-tanpa-postgis.md)) |

## Menambah kota

Salin `config/cities/denpasar.yaml` menjadi `config/cities/<slug>.yaml`, lalu sesuaikan:
- nama relasi dan `admin_level` OSM;
- sumber total penduduk per desa (`population.admin_totals`), termasuk nama kolomnya;
- `metric_crs` (zona UTM kota tersebut);
- pemetaan kategori bila perlu.

Tidak ada nama kota yang ditulis langsung di kode ([ADR 0005](../docs/adr/0005-denpasar-dan-kota-sebagai-konfigurasi.md)).

## Catatan

- Bila PostgreSQL/PostGIS terpasang di Windows, GDAL bisa mencetak peringatan `proj.db ... from another PROJ installation`. Penyebabnya variabel `PROJ_LIB` milik PostGIS. Peringatan ini tidak memengaruhi hasil, karena pipeline tidak memproyeksikan ulang raster dan proyeksi vektor memakai `pyproj` dengan datanya sendiri.
- Data Overture dibaca langsung dari S3 publik lewat DuckDB (ekstensi `httpfs` dipasang otomatis saat pertama dijalankan).
