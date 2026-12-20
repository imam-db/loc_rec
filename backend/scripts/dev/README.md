# Skrip pengembangan v1 (arsip)

Skrip sementara yang dipakai saat mengembangkan dan men-debug heatmap v1 (September 2025): mengisi data dummy, mengecek isi tabel, dan mencoba endpoint. Dipindahkan ke sini saat merapikan `v1-final` supaya root `backend/` bersih. Skrip ini tidak dirawat dan tidak dibawa ke v2 (lihat `docs/adr/0004-v2-ramping-untuk-portofolio.md` di branch `v2`).

Skrip mengimpor paket `app`, jadi jalankan dari folder `backend/` dengan `PYTHONPATH` diarahkan ke situ:

```bash
cd backend
PYTHONPATH=. python scripts/dev/check_hex_data.py
```

| Pola | Isi |
| --- | --- |
| `add_*`, `create_*`, `fix_*` | Mengisi atau memperbaiki data dummy Surabaya dan tabel |
| `check_*`, `get_valid_coordinates.py` | Mengecek isi tabel dan sel H3 |
| `test_*` | Uji manual endpoint dan konversi H3 (bukan bagian dari pytest; pytest hanya membaca `tests/`) |
| `001_realistic_data_migration.py` | Migrasi data "realistis" (dulu di `backend/migrations/`) |
| `geo_temp.py` | Salinan model `geo.py` tanpa GeoAlchemy2 untuk uji tanpa PostGIS (dulu di `app/models/`, tidak diimpor di mana pun) |
