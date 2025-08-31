# PRD-1: Data & Scoring Engine (Core Intelligence)

## 🎯 Objective

Membangun mesin skor lokasi usaha (dummy version) untuk menghitung prospek berdasarkan input titik dan kategori usaha.
Output berupa skor (0–100) dan alasan faktor pendukung.

---

## ✅ Scope

* Database: PostgreSQL + PostGIS
* Feature minimal (dummy):

  * `pop_density` (random 1.000–15.000 per km²)
  * `income_proxy` (random Rp 2–8 juta per KK)
  * `competitor_count` (random 0–10 per 1 km radius)
* Scoring formula (dummy):

  ```
  score = 0.4*z_pop + 0.3*z_income - 0.3*z_competitor
  ```
* API:

  * `/score?lat=...&lon=...&category=...` → return JSON dengan skor & faktor

---

## 🚫 Non-Scope

* Data real dari BPS/OSM
* Isochrone/foot traffic
* Machine Learning

---

## 👤 User Story

* Sebagai *developer*, saya ingin punya API dummy sehingga frontend bisa terhubung walaupun data belum real.
* Sebagai *tester*, saya ingin input koordinat dan mendapat skor dummy.

---

## 🗄️ Data Model

Tabel `geo_hex_features` dengan H3 spatial indexing

```sql
CREATE TABLE geo_hex_features (
  h3_id TEXT PRIMARY KEY,
  city TEXT NOT NULL,
  geom GEOMETRY(POLYGON, 4326),
  pop_density INTEGER,
  income_proxy INTEGER,
  competitor_count INTEGER,
  accessibility_score FLOAT,
  risk_score FLOAT,
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Spatial index for performance
CREATE INDEX idx_geo_hex_geom ON geo_hex_features USING GIST(geom);
```

Contoh data dummy:

```sql
INSERT INTO geo_hex_features (h3_id, city, pop_density, income_proxy, competitor_count)
VALUES
('8828308299fffff', 'surabaya', 12000, 5000000, 2),
('882830829dfffff', 'surabaya', 8000, 3000000, 5),
('882830829bfffff', 'surabaya', 15000, 7000000, 1);
```

---

## 🔌 API Spec

### GET `/api/v1/locations/score`

**Input:**

* `lat` (float) - Latitude coordinate
* `lon` (float) - Longitude coordinate  
* `category` (string) - Business category (coffee_shop, restaurant, laundry, etc.)

**Enhanced Output (JSON):**

```json
{
  "score": 78,
  "h3_id": "8828308299fffff",
  "factors": {
    "pop_density": {
      "value": "tinggi",
      "score": 8.5,
      "description": "Area padat penduduk cocok untuk usaha retail"
    },
    "income_proxy": {
      "value": "menengah_atas", 
      "score": 7.2,
      "description": "Daya beli masyarakat cukup baik"
    },
    "competitor_count": {
      "value": "rendah",
      "score": 9.1,
      "description": "Persaingan masih terbatas"
    },
    "accessibility": {
      "value": "baik",
      "score": 7.8,
      "description": "Mudah diakses transportasi umum"
    }
  },
  "recommendation": "Lokasi ini sangat prospek untuk coffee shop",
  "confidence": 0.85
}
```

---

## 📦 Deliverables

* PostgreSQL schema
* Script generator dummy data
* FastAPI endpoint `/score`

---

## 📝 Notes

* Dummy data harus reproducible (gunakan seed random tetap).
* Skor hanya untuk testing, bukan keputusan bisnis nyata.
