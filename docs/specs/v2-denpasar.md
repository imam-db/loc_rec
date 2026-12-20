# Spesifikasi v2: Location Intelligence Denpasar (versi ramping)

| | |
| --- | --- |
| Status | Disetujui (Fase 1–4 selesai 2026-12-20; Fase 5 berjalan, lihat §5.12) |
| Tanggal | 2026-12-20 |
| Keputusan terkait | [ADR 0004](../adr/0004-v2-ramping-untuk-portofolio.md), [ADR 0005](../adr/0005-denpasar-dan-kota-sebagai-konfigurasi.md), [ADR 0006](../adr/0006-sumber-data-v2.md), [ADR 0007](../adr/0007-tanpa-auth-langganan-redis-di-v2.md) |
| Menggantikan | Spec v1 di `.kiro/specs/location-intelligence-mvp/` (tetap disimpan sebagai arsip) |

## 1. Tujuan

Membangun ulang aplikasi sebagai **proyek portofolio** yang kecil, bisa dijelaskan baris demi baris, memakai **data nyata**, dan punya **demo live**.

Yang ingin ditunjukkan ke pembaca portofolio:
1. Pipeline data geospasial yang bisa diulang (data publik → grid H3 → skor).
2. Model skor yang transparan dan bisa dijelaskan, bukan angka "ajaib".
3. Aplikasi web peta yang rapi dengan 3 fitur yang benar-benar jalan.
4. Cara berpikir produk: riset pesaing, keterbatasan data, dan keputusan yang dicatat.

### Bukan tujuan (non-goals)

- Produk komersial: tanpa langganan, kuota, atau pembayaran.
- Login dan akun pengguna (lihat ADR 0007).
- Admin panel, monitoring, error tracking, dan analytics yang rumit.
- Banyak kota sekaligus. Sistemnya siap multi-kota, tapi demo hanya Denpasar (lihat ADR 0005).
- Prediksi omzet atau angka rupiah. Data pendapatan per wilayah tidak tersedia, jadi tidak dikarang.

## 2. Pengguna dan skenario

Pengguna utama: orang yang melihat portofolio (rekruter, klien), yang mencoba demo sebagai calon pemilik usaha di Denpasar.

| # | Skenario | Fitur |
| --- | --- | --- |
| S1 | "Saya mau buka kedai kopi di titik ini. Bagus tidak?" | Analisis titik |
| S2 | "Di bagian Denpasar mana tempat terbaik untuk laundry?" | Heatmap + daftar area teratas |
| S3 | "Saya mau buka 5 cabang minimarket tanpa saling makan pasar." | Multi-cabang |

Target: pengguna baru bisa menyelesaikan S1 dalam **kurang dari 1 menit** tanpa mendaftar.

## 3. Lingkup fitur

### F1. Analisis titik
- Pengguna klik peta atau cari alamat, lalu memilih kategori usaha.
- Keluaran:
  - Skor 0–100 dan label (Rendah / Sedang / Tinggi).
  - Rincian tiap faktor: nilai mentah, persentil di kota, bobot, dan kontribusinya ke skor.
  - Daftar hingga 10 kompetitor terdekat (nama, jarak, sumber data).
  - Poligon area tangkapan (*catchment*) yang digambar di peta.
  - Indikator kelengkapan data (lihat 5.5).

### F2. Heatmap dan area teratas
- Pengguna memilih kategori. Peta menampilkan skor tiap hexagon.
- Zoom jauh memakai H3 resolusi 8, zoom dekat memakai resolusi 9.
- Daftar 10 area teratas, masing-masing dengan nama desa/kelurahan dan skornya. Klik salah satu untuk membuka F1 di titik itu.

### F3. Multi-cabang
- Masukan: kategori, jumlah cabang (1–10), jarak minimum antar cabang (km).
- Keluaran: titik-titik usulan di peta, skor tiap titik, jarak ke cabang terdekat, dan tumpang-tindih area tangkapan.

### Ditunda (bukan bagian v2)
- Rekomendasi jenis usaha untuk satu titik ("cocoknya usaha apa di sini?"). Kandidat untuk v2.1.
- Perbandingan beberapa titik berdampingan.
- Ekspor PDF.

## 4. Data

Rincian sumber dan alasannya ada di [ADR 0006](../adr/0006-sumber-data-v2.md). Hasil pengecekan tanggal 2026-12-20:

| Kebutuhan | Sumber | Catatan |
| --- | --- | --- |
| Batas kota, kecamatan, desa/kelurahan | OpenStreetMap (relasi `admin_level` 5–7) | 46 relasi, lengkap. Luas kota ±126 km² |
| Populasi per desa/kelurahan | Disdukcapil via Denpasar Open Data (CSV/JSON, semester) | Total 673.270 jiwa (2024 smt 2) |
| Sebaran populasi | WorldPop 100 m constrained (2020, atau R2025A bila tersedia) | Dikalibrasi ke total per desa |
| POI dan kompetitor | Overture Maps Places, confidence ≥ 0,7 | 19.389 tempat (dari total 43.112) di dalam batas kota |
| POI pelengkap | OpenStreetMap (Overpass) | Untuk POI yang belum ada di Overture, dengan deduplikasi |
| Jaringan jalan | OpenStreetMap | ±29.700 ruas jalan |

### Kategori usaha v2

Empat kategori. Pemetaannya ke `basic_category` Overture dan tag OSM disimpan di file konfigurasi, bukan di kode.

| Kategori | Overture `basic_category` | OSM | Hasil pipeline (Overture conf ≥ 0,7 + OSM tambahan) |
| --- | --- | --- | --- |
| `kopi` | `coffee_shop`, `cafe` | `amenity=cafe` | 855 + 95 = 950 |
| `rumah_makan` | `restaurant`, `casual_eatery` | `amenity=restaurant` | 3.081 + 365 = 3.446 |
| `minimarket` | `convenience_store` | `shop=convenience` | 216 + 195 = 411. **Tetap ditandai diduga kurang hitung:** gerai bermerek di OSM dan Overture rata-rata berjarak ±1 km (gerai berbeda), jadi masing-masing sumber kurang hitung. Belum ada angka resmi per kota; validasi lapangan di Fase 5 (§6.1) |
| `laundry` | `laundry_service` | `shop=laundry`, `shop=dry_cleaning` | 134 + 18 = 152. Kategori dipertahankan |

## 5. Desain

### 5.1 Arsitektur

```
data publik ──► pipeline (Python, offline) ──► PostGIS ──► FastAPI (read-only) ──► Next.js + MapLibre
                    │                                            ▲
                    └── config/cities/denpasar.yaml ─────────────┘ (kategori, bobot, radius)
```

- **Pipeline** dijalankan manual atau lewat CI, tidak dipanggil oleh API. Hasilnya tabel siap pakai.
- **API** hanya membaca data dan menghitung bagian ringan (F1 untuk titik sembarang, F3). Tidak ada Redis. Respons heatmap cukup di-cache lewat header HTTP.
- **Frontend** memakai Next.js (App Router), MapLibre, dan TanStack Query. Halaman: `/` (peta dengan 3 mode), `/tentang` (metodologi dan sumber data).

### 5.2 Unit spasial
- **H3 resolusi 9** (rata-rata ±0,105 km², jarak antar pusat ±300 m) sebagai unit utama. Denpasar menjadi 1.535 hexagon (semua sel yang menyentuh batas kota).
- Resolusi 8 hanya untuk tampilan zoom jauh (agregasi dari res 9).
- Memakai pustaka `h3` versi 4.x. v1 memakai 3.7.7 yang API-nya berbeda.

### 5.3 Pipeline data

Perintah: `python -m pipeline run --city denpasar`. Setiap tahap bisa diulang dan menyimpan hasil antara di `data/<city>/` (diabaikan git).

1. **Batas wilayah:** ambil batas kota dan desa dari OSM. Simpan sebagai GeoParquet.
2. **Populasi:**
   1. Ambil piksel raster WorldPop (100 m) yang pusatnya di dalam batas kota.
   2. Kalibrasi **per piksel**: tiap piksel dikali `populasi_disdukcapil / populasi_worldpop` desanya. Karena kalibrasi dilakukan sebelum agregasi, hexagon yang memotong batas desa tidak perlu dibagi menurut luas.
   3. Desa tanpa poligon OSM (Denpasar: Serangan) dan piksel di luar poligon desa digabung sebagai **wilayah sisa**, yang diskalakan ke `total kota − total desa terpetakan`.
   4. Jumlahkan piksel terkalibrasi per hexagon res 9.
3. **POI:**
   1. Unduh Overture Places untuk bbox kota, potong dengan batas kota, saring confidence ≥ 0,7.
   2. Ambil POI OSM untuk tag yang dipetakan.
   3. Deduplikasi: POI OSM dibuang bila ada POI Overture berkategori sama dalam radius 30 m dengan nama mirip (atau tanpa nama), atau dalam radius 100 m dengan nama hampir sama persis (≥ 0,9).
   4. Petakan ke kategori v2 sesuai konfigurasi. POI di luar pemetaan tetap disimpan sebagai `lainnya` untuk faktor aktivitas.
4. **Jalan:** ambil jalan OSM, hitung panjang jalan per hexagon dengan bobot per kelas jalan, dan jarak ke jalan `primary`/`secondary` terdekat.
5. **Fitur dan skor:** hitung faktor per (hexagon, kategori) lalu skornya (5.4). Tulis ke PostGIS.
6. **Laporan data:** tulis `data/<city>/laporan.md` berisi jumlah per sumber dan kategori serta tanggal snapshot. Ringkasannya dimuat di halaman `/tentang`.

### 5.4 Model skor

Semua angka di bawah adalah **nilai awal** dan disimpan di `config/cities/denpasar.yaml`, sehingga bisa diubah tanpa mengubah kode.

**Area tangkapan:** cincin H3 `k` di sekitar hexagon. Nilai awal `k = 2` (radius ±600 m), dan bisa berbeda per kategori.

**Faktor** (dihitung di area tangkapan):

| Faktor | Definisi | Arah |
| --- | --- | --- |
| `populasi` | Jumlah penduduk terkalibrasi di area tangkapan | Makin tinggi makin baik |
| `kejenuhan` | Jumlah kompetitor berkategori sama per 1.000 penduduk | Makin rendah makin baik |
| `aktivitas` | Jumlah semua POI (proksi keramaian ekonomi) | Makin tinggi makin baik |
| `pembangkit` | Sekolah, kampus, kantor, hotel, dan tempat wisata (daftar per kategori di konfigurasi) | Makin tinggi makin baik |
| `akses` | Panjang jalan berbobot ditambah kedekatan ke jalan utama | Makin tinggi makin baik |

**Normalisasi:** tiap faktor diubah menjadi **peringkat persentil di dalam kota** (0–1), lalu dibalik untuk faktor yang arahnya "makin rendah makin baik". Persentil dipilih supaya angka mentah yang berbeda skala tidak perlu rentang min/max yang ditebak (v1 memakai rentang tebakan).

**Skor:** `skor = round(100 × Σ bobot_i × faktor_i)`, dengan Σ bobot = 1. Contoh bobot awal untuk `kopi`: populasi 0,25 · kejenuhan 0,25 · aktivitas 0,20 · pembangkit 0,20 · akses 0,10.

**Label:** Rendah < 40 ≤ Sedang < 70 ≤ Tinggi.

**Faktor v1 yang dihapus:**
- `income_proxy` dan `risk_score`: tidak ada data nyata per wilayah (lihat ADR 0006).
- `competitor_count` diganti `kejenuhan`, yang dihitung **per kategori**. Di v1, kolom itu satu angka untuk semua kategori.

### 5.5 Indikator kelengkapan data
Ditampilkan di F1 supaya pengguna tahu seberapa jauh skor bisa dipercaya.
- **Rendah:** kategori ditandai "diduga kurang hitung" di konfigurasi (mis. `minimarket`), **atau** area tangkapan berisi < 5 POI dari sumber mana pun.
- **Sedang:** sebagian besar POI di area tangkapan ber-confidence 0,7–0,85.
- **Tinggi:** selain itu.

### 5.6 Multi-cabang (F3)
Algoritma greedy, dibawa dari v1 (`optimization.py`) dengan perbaikan:
1. Urutkan hexagon menurut skor kategori.
2. Ambil yang tertinggi. Ambil berikutnya hanya bila jaraknya ≥ jarak minimum dari semua cabang terpilih.
3. Setelah cabang dipilih, populasi di area tangkapannya dianggap "terpakai", sehingga kandidat di sekitarnya mendapat skor ulang yang lebih rendah (penalti kanibalisasi).
4. Berhenti saat jumlah cabang tercapai atau kandidat habis. Laporkan bila hasil kurang dari yang diminta.

Hasilnya tidak dijamin optimal. Ini disebut terang-terangan di UI dan README. Algoritma *maximal coverage* menjadi catatan pengembangan.

### 5.7 Model data (PostGIS)

| Tabel | Kolom utama |
| --- | --- |
| `cities` | `slug`, `name`, `boundary` (geom), `h3_res`, `snapshot_date`, `config_version` |
| `admin_areas` | `city_slug`, `level` (kecamatan/desa), `name`, `geom`, `population`, `population_source` |
| `pois` | `city_slug`, `source` (overture/osm), `source_id`, `name`, `category`, `raw_category`, `confidence`, `geom` |
| `hex_features` | `city_slug`, `h3`, `res`, `population`, `poi_total`, `road_score`, `major_road_m`, `admin_area_id` |
| `hex_scores` | `city_slug`, `h3`, `category`, `score`, `factors` (jsonb), `data_quality`, `computed_at` |

Skema ditulis sebagai satu file SQL dan dimuat ulang oleh pipeline, tanpa Alembic ([ADR 0008](../adr/0008-skema-db-dibangun-ulang-tanpa-alembic.md)). Semua tabel diberi kolom `in_city` bila relevan (§5.10).

### 5.8 API (`/api/v1`)

| Metode | Jalur | Keterangan |
| --- | --- | --- |
| GET | `/health` | Status API dan jumlah kota yang dimuat |
| GET | `/cities` | Daftar kota, tanggal snapshot, kategori |
| GET | `/cities/{city}/sources` | Sumber data, lisensi, atribusi |
| POST | `/score` | `{city, lat, lon, category}` → skor, faktor, kompetitor terdekat, poligon tangkapan, kelengkapan data |
| GET | `/heatmap` | `city, category, res` → daftar `{h3, score}` (atau GeoJSON bila `format=geojson`) |
| GET | `/top-areas` | `city, category, limit` → area teratas dan nama desa |
| POST | `/multi-branch` | `{city, category, n, min_distance_km}` → titik usulan |

- Titik di luar batas kota → `422` dengan pesan yang jelas.
- Pembatasan laju (*rate limit*) sederhana per IP di tingkat API, cukup untuk mencegah penyalahgunaan demo.

### 5.9 Bagian v1 yang dibawa atau dibuang

| Bagian v1 | Nasib di v2 |
| --- | --- |
| `services/scoring.py` | Ditulis ulang dengan konsep yang sama (faktor berbobot per kategori). Rumus berubah (5.4) |
| `services/heatmap.py` | Diganti tahap 5 pipeline (precompute) dan query baca sederhana |
| `services/optimization.py` (multi-cabang) | Algoritma greedy dibawa, ditambah penalti kanibalisasi |
| `models/geo.py` | Diganti model 5.7 |
| `components/maps/*` | Dipakai ulang setelah ditinjau: `map-container`, `heatmap-layer`, `location-pin`, `location-search` |
| Auth, langganan, kuota, admin, analytics, monitoring, error tracking, Redis | Dibuang (ADR 0007) |
| Halaman `test-*`, `debug-*`, `*-demo`, varian `multi-branch-*` | Dibuang |
| Skrip `check_*`, `add_*`, `fix_*`, `test_*` di root `backend/` | Dibuang. Fungsinya digantikan pipeline |

Target ukuran: **±5–8 ribu baris** kode (v1: ±33 ribu baris termasuk tes).

### 5.10 Keputusan rinci Fase 2 (2026-12-20)

**Letak kode**
- API v2 ditulis di folder baru **`api/`**. Folder v1 `backend/` dan `frontend/` dibiarkan sampai v2 punya frontend sendiri, lalu dihapus dalam satu commit (Fase 5). Kode lamanya tetap ada di tag `v1-final`.
- Rumus skor ada di **`pipeline/scoring.py`**, berupa fungsi murni numpy/pandas. Modul ini dipakai pipeline untuk menghitung di muka, dan dipakai API untuk menghitung ulang di multi-cabang. Satu rumus, satu tempat.
- Skema database ada di `api/schema.sql` dan dimuat oleh tahap pipeline `load`. **Tanpa Alembic** (ADR 0008).

**Rumus faktor** (semua parameter di konfigurasi kota, per kategori)

| Faktor | Nilai mentah | Catatan |
| --- | --- | --- |
| `populasi` | Σ penduduk terkalibrasi di area tangkapan | |
| `kejenuhan` | kompetitor × 1.000 / (populasi + penghalus) | Penghalus awal 500 jiwa, supaya sel berpenduduk sangat sedikit tidak langsung dianggap jenuh. Dibalik saat normalisasi |
| `aktivitas` | Σ semua POI (kategori, pembangkit, lainnya) di area tangkapan | |
| `pembangkit` | Σ POI pembangkit dari kelompok yang dipilih untuk kategori itu | Mis. `laundry` hanya memakai pendidikan dan penginapan |
| `akses` | rata-rata dari persentil Σ `road_score` di area tangkapan dan (1 − persentil jarak sel ke jalan utama) | |

- **Semesta persentil:** sel yang pusatnya berada di dalam batas kota (`in_city`). Sel tepi yang pusatnya di luar kota tetap diberi skor, tapi tidak memengaruhi distribusi.
- **Persentil** memakai peringkat rata-rata untuk nilai seri, dibagi jumlah sel, sehingga hasilnya 0–1.
- **Area tangkapan awal:** `k = 2` (±600 m) untuk kopi, rumah makan, dan laundry; `k = 1` (±300 m) untuk minimarket, yang umumnya didatangi dengan jalan kaki.

**API**
- **F1 (`/score`):** titik → sel res 9 → skor yang sudah dihitung di muka. API menambahkan kompetitor terdekat di dalam area tangkapan dan poligon area tangkapannya. Tidak ada perhitungan skor saat permintaan datang.
- **Heatmap res 8:** rata-rata skor sel res 9 anaknya yang `in_city`.
- **`/top-areas`:** sel dengan skor tertinggi, dengan syarat tiap sel terpilih tidak berada di area tangkapan sel yang sudah terpilih. Tujuannya supaya daftar tidak dipenuhi sel yang bertetangga. Nama area diambil dari desa tempat pusat sel berada.
- **F3 (`/multi-branch`):** fitur seluruh sel dimuat ke memori sekali per (kota, kategori). Setelah sebuah cabang dipilih, populasi di area tangkapannya dikurangi sebesar `cannibalization` (awal 1,0 = habis terpakai). Faktor `populasi` dan `kejenuhan` kandidat di sekitarnya lalu dihitung ulang dan dinormalisasi terhadap **distribusi kota awal**, sehingga skor antar langkah tetap sebanding.
- **Pembatasan laju:** di memori, per IP, awal 60 permintaan/menit. Konfigurasi API lewat variabel lingkungan: `DATABASE_URL`, `CORS_ORIGINS`, `RATE_LIMIT_PER_MINUTE`.

### 5.11 Keputusan rinci Fase 3 (2026-12-20)

Lihat [ADR 0009](../adr/0009-frontend-v2-ramping-di-web.md) untuk alasan memilih folder `web/`, MapLibre langsung, dan OpenFreeMap.

**Tata letak `/`:** peta penuh layar dengan panel samping (di layar sempit: panel di bawah peta). Bagian atas panel berisi pilihan kategori dan tiga tab mode:

| Mode | Interaksi | Isi panel |
| --- | --- | --- |
| Analisis titik (F1) | Klik peta. Titik juga tersimpan di URL (`?lat=&lon=&kategori=`) supaya hasil bisa dibagikan | Skor besar dengan label, kelengkapan data, rincian lima faktor (nilai, bobot, kontribusi), nama desa, kompetitor terdekat. Peta menampilkan area tangkapan dan kompetitor |
| Peta panas (F2) | Pindah antara res 8 (zoom jauh) dan res 9 (zoom dekat) secara otomatis. Arahkan kursor ke sel untuk melihat skornya | Legenda warna, daftar area teratas. Klik satu area: peta terbang ke sana |
| Multi-cabang (F3) | Isi jumlah cabang dan jarak minimum | Daftar cabang usulan dengan skor sebelum dan sesudah penalti. Penanda bernomor di peta. Catatan bila hasil kurang dari permintaan |

**Warna skor:** tiga warna sesuai label (Rendah, Sedang, Tinggi), dengan gradasi di dalam tiap rentang. Legenda selalu menyebut bahwa skor relatif di dalam kota.

**Halaman `/tentang`:** cara kerja skor (lima faktor dan bobot per kategori, diambil dari API), keterbatasan, ringkasan data (jumlah POI per kategori, total penduduk), serta sumber data dan lisensi. Atribusi sumber juga selalu tampil di pojok peta.

**Perubahan API kecil untuk frontend:** `/cities` menambah `bbox` dan `pusat`; `/cities/{city}/sources` menambah `ringkasan` (statistik dari pipeline).

**Konfigurasi:** `NEXT_PUBLIC_API_URL` (bawaan `http://localhost:8000`), `NEXT_PUBLIC_MAP_STYLE` (bawaan gaya `positron` OpenFreeMap).

### 5.12 Keputusan rinci Fase 5: hosting Cloudflare (2026-12-20)

Alasan lengkap ada di [ADR 0010](../adr/0010-hosting-cloudflare-containers-tanpa-postgis.md). Keputusan ini mengubah §5.1 dan §5.7: **PostGIS tidak lagi dipakai di runtime**, dan tabel §5.7 menjadi berkas snapshot.

```
pipeline ──► snapshots/<kota>/ (di-commit) ──► image FastAPI ──► Cloudflare Container
                                                                      ▲ /api/*
pengunjung ──► Worker Cloudflare ── selain /api/* ──► ekspor statis Next.js (Static Assets)
```

**Isi snapshot** (tahap pipeline `export`):

| Berkas | Isi |
| --- | --- |
| `city.json` | slug, nama, resolusi H3, tanggal snapshot, batas kota (GeoJSON), konfigurasi kategori dan skor, sumber dan lisensi, statistik pipeline |
| `cells.parquet` | satu baris per sel: fitur (populasi, jalan, jumlah POI per kategori dan pembangkit), `in_city`, desa, kecamatan |
| `scores.parquet` | satu baris per (sel, kategori): skor, label, kelengkapan data, rincian faktor (JSON) |
| `pois.parquet` | POI kategori usaha saja (nama, sumber, kategori, confidence, lon, lat, h3), untuk daftar kompetitor |
| `LISENSI.md` | ODbL 1.0 untuk snapshot, serta atribusi semua sumber |

**API:** memuat semua snapshot di `SNAPSHOT_DIR` (bawaan `snapshots/`) saat mulai. Kontrak endpoint §5.8 tidak berubah.

**Worker:**
- `/api/*` diteruskan ke container (FastAPI, port 8000, tipe instance `basic`, tidur setelah 10 menit tanpa permintaan). IP pengunjung diteruskan lewat `X-Forwarded-For`.
- Permintaan lain dilayani dari ekspor statis `web/out`.
- Frontend dan API berada di domain yang sama, jadi tanpa CORS.

**Deploy:** workflow GitHub Actions `deploy.yml` (dipicu manual). Image dibangun dengan Docker di runner, lalu Worker dan container di-deploy dengan CLI `cf`. Rahasia yang dibutuhkan: `CLOUDFLARE_API_TOKEN` dan `CLOUDFLARE_ACCOUNT_ID`.

## 6. Tes

| Lapisan | Isi | Alat |
| --- | --- | --- |
| Unit skor | Sifat yang harus selalu benar: menambah kompetitor tidak pernah menaikkan skor; menambah populasi tidak pernah menurunkan skor; skor selalu 0–100; bobot berjumlah 1 | pytest (+ hypothesis bila perlu) |
| Unit pipeline | Kalibrasi populasi: total per desa sama dengan data Disdukcapil (toleransi 0,5%). Deduplikasi POI dengan data contoh kecil | pytest |
| API | Tiap endpoint dengan database uji berisi data contoh kecil (fixture), termasuk kasus titik di luar kota | pytest + PostGIS di Docker/CI |
| Frontend | Komponen utama (panel skor, legenda heatmap, form multi-cabang) | Vitest/Jest + Testing Library |
| E2E | Satu alur per fitur (S1–S3) | Playwright |
| Validasi data | Lihat 6.1 | Manual, dicatat |

### 6.1 Validasi terhadap kenyataan
Tanpa data omzet, validasi dilakukan dengan **uji akal sehat** yang dicatat di `docs/validasi-denpasar.md`:
1. Pilih ±10 titik di Denpasar yang dikenal ramai atau sepi untuk tiap kategori, sebelum melihat hasil aplikasi.
2. Bandingkan dengan skor aplikasi, lalu catat yang cocok dan yang meleset beserta dugaan penyebabnya.
3. Untuk `minimarket`: bandingkan jumlah Indomaret/Alfamart di data dengan pencari toko resmi pada beberapa desa contoh.

## 7. Fase dan kriteria selesai

| Fase | Isi | Selesai bila |
| --- | --- | --- |
| 0. Dokumen | Spec ini, ADR 0001–0007, CHANGELOG, roadmap | Spec disetujui |
| 1. Pipeline data | Tahap 5.3 langkah 1–4, laporan data, verifikasi lisensi dan kategori | `pipeline run --city denpasar` jalan dari nol; laporan data ada; pemetaan kategori `laundry` dan cek `minimarket` tercatat |
| 2. Skor dan API | Tahap 5.3 langkah 5, endpoint 5.8 | Tes unit skor dan API lulus; `/score` < 300 ms di lokal |
| 3. Frontend | F1–F3, halaman `/tentang` | S1–S3 bisa dijalankan di browser tanpa login |
| 4. Tes dan CI | Tes bagian 6, CI GitHub Actions hijau | CI hijau di branch `v2` |
| 5. Rilis | Deploy demo, README etalase, validasi 6.1 | Demo live bisa dibuka publik; README memuat GIF, metodologi, keterbatasan, atribusi data |

Cara kerja di git: v2 dibangun di branch `v2`. Commit terakhir v1 di `main` diberi tag `v1-final` sebelum v2 di-merge.

## 8. Risiko

| Risiko | Dampak | Penanganan |
| --- | --- | --- |
| POI minimarket kurang hitung | Skor minimarket menyesatkan | Indikator kelengkapan "Rendah", catatan di UI, validasi 6.1 |
| Lisensi Overture/Disdukcapil tidak cocok untuk tampilan publik | Harus ganti sumber | Diverifikasi di awal Fase 1, sebelum membangun di atasnya |
| WorldPop berbasis 2020 | Sebaran populasi agak usang | Kalibrasi ke data Disdukcapil 2024. Pakai R2025A bila tersedia |
| Paket gratis hosting berubah atau terlalu kecil untuk PostGIS | Demo mati | Data cukup kecil (±1.500 hexagon × 4 kategori). Pilihan hosting diputuskan di ADR terpisah saat Fase 5 |
| Bobot skor terkesan asal | Kredibilitas portofolio | Bobot di konfigurasi, faktor ditampilkan transparan, keterbatasan ditulis jujur |

## 9. Pertanyaan terbuka

1. ~~Lisensi Overture Places dan Disdukcapil.~~ **Terjawab di Fase 1** (ADR 0006): Overture CDLA-Permissive-2.0 / Apache-2.0, tanpa share-alike. Lisensi data Disdukcapil tidak tercantum di portal, jadi dipakai sebagai data agregat publik dengan atribusi.
2. ~~Kategori `laundry`.~~ **Terjawab di Fase 1:** ada di Overture sebagai `laundry_service`. Kategori dipertahankan.
3. ~~Hosting demo.~~ **Terjawab di Fase 5:** Cloudflare (Worker + Containers), tanpa PostGIS di runtime ([ADR 0010](../adr/0010-hosting-cloudflare-containers-tanpa-postgis.md)).
4. Rekomendasi jenis usaha (ditunda): masuk v2.1 atau tidak sama sekali?
