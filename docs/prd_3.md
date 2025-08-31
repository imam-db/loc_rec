# PRD-3: Area & Multi-Lokasi (Heatmap + Perbandingan)

## 🎯 Objective

Menjawab pertanyaan "di Surabaya mana paling prospek?" dengan menampilkan heatmap peluang usaha serta fitur perbandingan antar lokasi.

---

## ✅ Scope

* **Backend**:

  * Precompute skor per hex/grid (H3 resolution ±500m)
  * API:

    * `/heatmap?city=surabaya&category=...` → return skor per hex
    * `/compare?loc1=...&loc2=...` → perbandingan 2 lokasi
* **Frontend**:

  * Heatmap hijau–merah pada peta
  * Daftar Top 3–5 area terbaik
  * Bandingkan 2–3 lokasi (side-by-side)

---

## 🚫 Non-Scope

* Optimasi multi-cabang (akan di PRD-4)
* White space detection lintas kota

---

## 👤 User Story

* Sebagai *user bingung lokasi*, saya ingin tahu area mana di Surabaya yang paling cocok untuk usaha saya.
* Sebagai *investor*, saya ingin membandingkan beberapa titik sebelum memutuskan untuk menyewa.

---

## 🗄️ Data Model

Tabel `hex_scores`

```sql
CREATE TABLE hex_scores (
  h3_id TEXT PRIMARY KEY,
  city TEXT,
  category TEXT,
  score FLOAT,
  updated_at TIMESTAMP DEFAULT NOW()
);
```

Contoh data dummy:

```sql
INSERT INTO hex_scores (h3_id, city, category, score)
VALUES
('8828308299fffff', 'surabaya', 'coffee_shop', 81),
('882830829dfffff', 'surabaya', 'coffee_shop', 75),
('882830829bfffff', 'surabaya', 'coffee_shop', 68);
```

---

## 🔌 API Spec

### GET `/heatmap`

**Output (JSON):**

```json
{
  "city": "surabaya",
  "category": "coffee_shop",
  "hex_scores": [
    {"h3": "8828308299fffff", "score": 81},
    {"h3": "882830829dfffff", "score": 75}
  ]
}
```

### GET `/compare`

**Output (JSON):**

```json
{
  "locations": [
    {"name": "Nginden", "score": 82, "pros": ["Mahasiswa tinggi"], "cons": ["Kompetitor sedang"]},
    {"name": "Wiyung", "score": 79, "pros": ["Keluarga muda banyak"], "cons": ["Akses terbatas"]}
  ],
  "recommendation": "Nginden lebih prospek"
}
```

---

## 💻 UI Mock

```
[ Peta Heatmap Surabaya ]
   (Hijau = prospek tinggi, Merah = rendah)

[ Top Area ]
1. Keputih (Skor 85) - padat kos mahasiswa
2. Nginden (Skor 82) - dekat kampus & kos
3. Wiyung (Skor 79) - pertumbuhan keluarga muda

[ Compare Locations ]
Nginden vs Wiyung → Nginden lebih prospek
```

---

## 📦 Deliverables

* Script precompute skor per hex
* Backend API `/heatmap` dan `/compare`
* Frontend heatmap + Top Area + Compare UI

---

## 📝 Notes

* Gunakan **MapLibre GL JS** dengan vector tiles untuk heatmap performance
* **H3 hexagonal indexing** untuk efficient spatial aggregation
* **Redis caching** untuk precomputed scores (30 min TTL)
* **Deck.gl** untuk advanced heatmap visualization
* Versi awal fokus Surabaya, architecture ready untuk multi-city expansion
