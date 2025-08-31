# PRD-2: Single Point App (Tanya Lokasi Tunggal)

## 🎯 Objective

Menyediakan UI peta sederhana agar user bisa input 1 lokasi dan melihat skor prospek dari Data & Scoring Engine.

---

## ✅ Scope

* **Frontend**: Next.js 14 (App Router) + TypeScript + MapLibre GL JS
* **Input**:

  * Pin lokasi di peta (klik atau search alamat)
  * Dropdown kategori usaha
* **Output**:

  * Skor 0–100
  * 3 faktor utama (positif/negatif)
* **Backend**: FastAPI call ke `/score` (PRD-1)

---

## 🚫 Non-Scope

* Heatmap kota penuh
* Multi-lokasi / perbandingan
* Ekspor laporan PDF

---

## 👤 User Story

* Sebagai *calon pengusaha*, saya ingin klik titik di peta dan tahu apakah lokasi itu prospek atau tidak.
* Sebagai *developer*, saya ingin integrasi cepat dengan API dummy `/score` dari PRD-1.

---

## 🔌 API Spec

Menggunakan API dari PRD-1 `/score`.

**Contoh Request:**

```
GET /score?lat=-7.282&lon=112.797&category=coffee_shop
```

**Contoh Response:**

```json
{
  "score": 78,
  "factors": {
    "pop_density": "tinggi",
    "income_proxy": "menengah",
    "competitor_count": "rendah"
  }
}
```

---

## 💻 UI Mock

```
┌─────────────────────────────────────────────────────┐
│ 📍 LocationIQ - Analisis Lokasi Cerdas             │
├─────────────────────────────────────────────────────┤
│                                                     │
│  [ Peta Interaktif Surabaya ]                      │
│     📍 Pin lokasi terpilih                          │
│     🔍 Search: "Jl. Raya Darmo..."                  │
│                                                     │
│  Kategori Usaha: [ Coffee Shop ▼ ]                 │
│  [ 🎯 Analisis Lokasi ]                             │
│                                                     │
│  ┌─── Hasil Analisis ───────────────────────────┐   │
│  │ 🎯 Skor Prospek: 78/100                      │   │
│  │ 🟢 Sangat Prospek                             │   │
│  │                                               │   │
│  │ ✅ Faktor Positif:                            │   │
│  │ • Kepadatan penduduk tinggi (8.5/10)         │   │
│  │ • Persaingan rendah (9.1/10)                 │   │
│  │ • Akses transportasi baik (7.8/10)           │   │
│  │                                               │   │
│  │ ⚠️ Perhatian:                                 │   │
│  │ • Daya beli menengah (7.2/10)                │   │
│  │                                               │   │
│  │ 💡 Rekomendasi:                               │   │
│  │ Lokasi sangat cocok untuk coffee shop         │   │
│  │ dengan target mahasiswa & pekerja muda        │   │
│  └───────────────────────────────────────────────┘   │
│                                                     │
│  [ 📊 Lihat Detail ] [ 💾 Simpan Analisis ]        │
└─────────────────────────────────────────────────────┘
```

---

## 📦 Deliverables

* Peta interaktif dengan search bar (MapLibre)
* Card hasil skor + alasan
* Integrasi dengan API `/score`

---

## 📝 Notes

* Gunakan MapLibre open source (bukan Google Maps) untuk menghemat biaya.
* UI harus mobile-first agar mudah dipakai oleh pengguna lapangan.
* Minimal ada fallback jika API gagal (mis. tampilkan pesan "Data tidak tersedia").
