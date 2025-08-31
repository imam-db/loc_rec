# PRD-4: Multi-Cabang & Rekomendasi Usaha

## 🎯 Objective

Menyediakan fitur untuk franchise/brand multi-cabang dan memberikan rekomendasi usaha bagi user yang masih bingung mau buka apa.

---

## ✅ Scope

### Multi-Cabang

* **Input**: jumlah cabang (mis. 10)
* **Algoritma**: pilih hex dengan skor tertinggi, jarak antar hex ≥ 1.5 km
* **API**: `/multi_branch?city=surabaya&category=...&n=10`
* **Output**: daftar 10 lokasi + peta distribusi

### Rekomendasi Usaha

* **Input**: budget + kota
* **Logic dummy**:

  * < 50 juta → laundry, barbershop, warung kopi kecil
  * 50–200 juta → fried chicken, toko ATK, warung makan
  * > 200 juta → kafe, restoran keluarga, minimarket
* **API**: `/suggest?city=surabaya&budget=100000000`

---

## 🚫 Non-Scope

* Prediksi omzet
* Integrasi data finansial real

---

## 👤 User Story

* Sebagai *franchise owner*, saya ingin tahu di mana sebaiknya menaruh 10 cabang di Surabaya agar tidak saling kanibal.
* Sebagai *user bingung usaha*, saya ingin tahu rekomendasi usaha yang sesuai dengan budget saya.

---

## 🗄️ Data Model

Gunakan tabel `hex_scores` dari PRD-3. Tambahan opsional:

Tabel `branch_allocation`

```sql
CREATE TABLE branch_allocation (
  id SERIAL PRIMARY KEY,
  city TEXT,
  category TEXT,
  lat FLOAT,
  lon FLOAT,
  h3_id TEXT,
  score FLOAT,
  created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 🔌 API Spec

### GET `/multi_branch`

**Contoh Response:**

```json
{
  "city": "surabaya",
  "category": "fried_chicken",
  "locations": [
    {"lat": -7.282, "lon": 112.797, "area": "Keputih", "score": 88},
    {"lat": -7.290, "lon": 112.764, "area": "Nginden", "score": 85}
  ]
}
```

### GET `/suggest`

**Contoh Response:**

```json
{
  "budget": 100000000,
  "recommended_categories": [
    {"name": "Fried Chicken", "reason": "Demand tinggi di mahasiswa"},
    {"name": "Warung Makan", "reason": "Pasar keluarga muda"},
    {"name": "Toko ATK", "reason": "Dekat sekolah & kampus"}
  ]
}
```

---

## 💻 UI Mock

```
[ Multi-Cabang Mode ]
Input: Jumlah cabang (10), Kategori: Fried Chicken

Output:
- Peta dengan 10 pin lokasi
- Daftar lokasi + skor + alasan singkat

[ Rekomendasi Usaha Mode ]
Input: Budget (100 juta), Kota: Surabaya

Output:
1. Fried Chicken (Prospek tinggi di area mahasiswa)
2. Warung Makan (Pasar keluarga muda)
3. Toko ATK (Dekat sekolah & kampus)
```

---

## 📦 Deliverables

* API `/multi_branch` dengan algoritma greedy + buffer distance
* API `/suggest` dengan ruleset dummy
* UI:

  * Peta multi pin untuk cabang
  * Card rekomendasi usaha sesuai budget

---

## 📝 Notes

* **Multi-branch algorithm**: Greedy selection dengan H3 distance constraints (min 1.5km)
* **Business recommendations**: Rule-based system dengan category-specific logic
* **Premium feature**: Target franchise owners dan investors (Business tier Rp 299k/month)
* **Competitive advantage**: Fitur yang tidak ada di Bhumi Varta (enterprise-only)
* **Future enhancement**: ML-based recommendations berdasarkan success patterns
