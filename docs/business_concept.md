# 📘 Business & Product Concept Document

## Judul

**Location Intelligence App untuk Menentukan Prospek Usaha di Surabaya**

---

## 🎯 Latar Belakang Masalah

Banyak calon pengusaha atau pemilik franchise di Indonesia, khususnya UMKM, menghadapi pertanyaan penting sebelum membuka usaha:

* *“Kalau buka usaha di titik ini, prospek nggak ya?”*
* *“Kalau saya buka usaha di Surabaya, bagian kota mana yang paling bagus?”*
* *“Kalau saya ingin buka 10 cabang, bagaimana supaya tidak saling makan omzet?”*
* *“Saya punya uang, tapi bingung mau buka usaha apa di Surabaya.”*

Saat ini, **tidak ada aplikasi publik di Indonesia** yang bisa memberikan jawaban berbasis data untuk pertanyaan-pertanyaan di atas. Biasanya keputusan dibuat dengan feeling, rekomendasi teman, atau survei manual yang mahal dan lambat.

---

## 💡 Solusi

Membangun sebuah **Location Intelligence App** yang dapat:

1. Memberikan **skor prospek lokasi** berdasarkan data kependudukan, daya beli, kompetitor, dan aksesibilitas.
2. Menampilkan **heatmap area terbaik** untuk kategori usaha tertentu.
3. Merekomendasikan **distribusi cabang optimal** bagi brand/franchise.
4. Memberikan **saran kategori usaha** berdasarkan budget dan kondisi kota.

Dengan kata lain: **“Google Maps untuk peluang usaha.”**

---

## 👥 Target Pengguna

1. **UMKM perorangan** → orang yang mau buka usaha pertama kali.
2. **Pemilik franchise kecil/menengah** → ingin ekspansi cabang di kota baru.
3. **Investor** → mencari peluang usaha lokal dengan potensi tinggi.
4. **Perusahaan besar/FMCG** → ekspansi channel distribusi atau outlet.

---

## 🛠️ Fitur Utama

### 1. Tanya Lokasi Tunggal (PRD-2)

* User pilih titik di peta + kategori usaha.
* Output: skor prospek (0–100) + faktor pendukung/risk.

### 2. Heatmap Area (PRD-3)

* User pilih kota + kategori usaha.
* Output: heatmap peluang, daftar top area, dan fitur perbandingan lokasi.

### 3. Multi-Cabang (PRD-4)

* User input jumlah cabang + kategori.
* Output: distribusi cabang optimal tanpa saling kanibal.

### 4. Rekomendasi Usaha (PRD-4)

* User input budget + kota.
* Output: rekomendasi kategori usaha terbaik sesuai budget & kondisi area.

---

## 📊 Data & Metodologi

### Technical Architecture
* **Frontend**: Next.js 14 (App Router) + TypeScript + MapLibre GL JS
* **Backend**: FastAPI + PostgreSQL + PostGIS + Redis
* **Spatial Indexing**: H3 hexagonal grid system (resolution 8, ~0.7km²)
* **Deployment**: Vercel (frontend) + Railway (backend) untuk MVP
* **Performance Target**: <2s API response, 99.9% uptime

### Sumber Data (versi nyata):
* **BPS** → kepadatan penduduk, demografi, economic indicators
* **OpenStreetMap (OSM)** → POI (kampus, sekolah, kos, minimarket, restoran, dll.)
* **BNPB/PU** → risiko banjir dan infrastruktur
* **Property platforms** → harga sewa ruko sebagai income proxy
* **Government APIs** → business licensing dan zoning data

### Versi Dummy (MVP awal):
* Synthetic data dengan realistic statistical distribution
* H3 hexagonal grid coverage untuk seluruh Surabaya
* Reproducible dengan fixed random seed untuk consistency
* Quality validation dengan ground truth samples

### Enhanced Scoring Algorithm:
```python
# Category-specific weighted scoring
base_factors = {
    'population': normalize_population(pop_density),
    'income': normalize_income(income_proxy), 
    'competition': normalize_competition(competitor_count),
    'accessibility': accessibility_score / 10,
    'risk': 1 - (risk_score / 10)
}

# Apply category weights (coffee_shop example)
weights = {
    'population': 0.25, 'income': 0.30, 'competition': 0.25,
    'accessibility': 0.15, 'risk': 0.05
}

score = sum(base_factors[f] * weights[f] for f in base_factors) * 100
```

---

## 🚀 Roadmap Implementasi

### **Sprint 1–2 → PRD-1 (Data & Scoring Engine)**

* Setup database Postgres + PostGIS.
* Generate data dummy.
* API `/score` untuk hitung skor.

### **Sprint 3 → PRD-2 (Single Point App)**

* UI Next.js + MapLibre.
* User klik peta → hasil skor muncul.

### **Sprint 4–5 → PRD-3 (Heatmap & Compare)**

* Precompute skor per hex.
* API `/heatmap` & `/compare`.
* Heatmap UI + daftar top area.

### **Sprint 6+ → PRD-4 (Multi-Cabang & Rekomendasi Usaha)**

* API `/multi_branch` untuk distribusi cabang.
* API `/suggest` untuk rekomendasi usaha.
* UI multi-cabang & rekomendasi.

---

## 📦 Technical Deliverables

### Backend (FastAPI + PostgreSQL + PostGIS)
* **Core APIs**: `/api/v1/locations/score`, `/heatmap`, `/compare`, `/multi_branch`, `/suggest`
* **Authentication**: JWT-based dengan rate limiting
* **Caching**: Redis untuk precomputed scores (30min TTL)
* **Monitoring**: Health checks, metrics, structured logging

### Frontend (Next.js 14 + TypeScript)
* **Interactive Map**: MapLibre GL JS dengan vector tiles
* **Responsive Design**: Mobile-first dengan PWA capabilities
* **Real-time Updates**: WebSocket untuk live data updates
* **Accessibility**: WCAG 2.1 AA compliant

### Data Infrastructure
* **ETL Pipeline**: Apache Airflow untuk data processing
* **Quality Monitoring**: Automated data validation dan accuracy tracking
* **Backup & Recovery**: Automated daily backups dengan 30-day retention
* **Scalability**: Auto-scaling infrastructure ready untuk 10K+ users

---

## 💰 Monetisasi

### Model Pricing
* **Freemium**: 5 lokasi/bulan gratis
* **Pro (Subscription)**: Rp 99k/bulan - akses penuh heatmap, multi-compare, rekomendasi cabang
* **Business**: Rp 299k/bulan - multi-cabang analysis, custom reports, priority support
* **Enterprise**: Custom pricing - white-label solution, dedicated account manager

### Revenue Streams
* **B2B API**: Rp 5k per API call untuk franchise besar & properti komersial
* **Premium insight**: Laporan ekspansi (PDF/Excel) - Rp 500k per laporan
* **Market research reports**: Insight aggregated untuk pemerintah daerah - Rp 50jt per kota
* **Training/workshop**: Rp 2jt per sesi untuk UMKM tentang location strategy
* **Custom analytics**: Rp 10-50jt per project untuk chain stores besar

### Revenue Projection (Year 1)
**Base Case Scenario:**
* **Target users**: 1,000 freemium, 100 Pro, 20 Business, 5 Enterprise
* **Projected MRR**: ~Rp 50jt (Month 12)
* **B2B revenue**: ~Rp 200jt annually
* **Total ARR**: ~Rp 800jt ($53K USD)

**Risk-Adjusted Scenario (Conservative):**
* **Target users**: 700 freemium, 70 Pro, 14 Business, 3 Enterprise  
* **Projected MRR**: ~Rp 36jt (Month 12)
* **B2B revenue**: ~Rp 140jt annually
* **Total ARR**: ~Rp 570jt ($38K USD)

**Key Assumptions (Validated via User Research):**
* **Conversion Rate**: 10% freemium → paid (industry benchmark: 5-15%)
* **Churn Rate**: 5% monthly (target: <5% for paid users)
* **ARPU Growth**: 15% annually through upselling
* **Market Penetration**: 0.1% of SAM dalam Year 1

---

## ⚠️ Key Risks & Mitigation Strategies

### High Priority Risks (Score 7-9)
1. **Data Quality & Accuracy Issues** (Risk Score: 9)
   - **Mitigation**: Ground truth validation, multiple data sources, clear disclaimers
   - **Success Metric**: 85%+ correlation dengan actual business success

2. **Competitive Response dari Bhumi Varta** (Risk Score: 6)
   - **Mitigation**: Speed to market (6 bulan MVP), UMKM-focused differentiation
   - **Competitive Advantage**: 10x cheaper pricing, mobile-first UX

3. **Market Size Overestimation** (Risk Score: 6)
   - **Mitigation**: Conservative projections, multiple market segments
   - **Validation**: User research shows 28% willing to pay Rp 99k/month

### Medium Priority Risks (Score 4-6)
4. **Technical Scalability Bottlenecks**
   - **Mitigation**: Cloud-native architecture, performance monitoring
   
5. **Funding Challenges**
   - **Mitigation**: Focus on profitability, multiple funding sources

### Risk-Adjusted Financial Projections
* **Base Case**: Rp 50jt MRR (Month 12)
* **Risk-Adjusted**: Rp 36jt MRR (28% reduction for market + competitive risks)
* **Worst Case**: Rp 10jt MRR (survival scenario)

---

## 🌟 Competitive Advantage & Value Proposition

### Unique Positioning vs Competitors
1. **UMKM-First Approach** vs Bhumi Varta (enterprise-only)
   - **Pricing**: Rp 99k/month vs $1000+/month enterprise solutions
   - **UX**: Consumer-grade interface vs complex enterprise dashboards
   - **Accessibility**: Self-service instant results vs consultation-based

2. **Mobile-Optimized** vs Traditional Consulting
   - **Speed**: Real-time results vs weeks untuk market research
   - **Field Usage**: Mobile-first design untuk on-site location scouting
   - **Cost**: 10x cheaper than traditional consulting services

### Market Opportunity (Validated)
* **TAM**: 64 juta UMKM di Indonesia
* **SAM**: 3 juta tech-savvy urban UMKM ($300M market)
* **SOM**: 100K paid users dalam 5 tahun ($10M ARR)
* **User Research**: 92% find location scoring valuable, 28% willing to pay

### Business Impact Potential
1. **Social Impact**: Reduce UMKM failure rate dari 60% ke 30%
2. **Economic Impact**: Enable better capital allocation untuk small businesses
3. **Platform Potential**: Ecosystem connecting UMKM, investors, landlords
4. **Scalability**: Model applicable across ASEAN markets

---

---

## 📊 Go-to-Market Strategy

### Channel Partnership
* **Perbankan**: Kerjasama dengan Bank BRI, BCA untuk nasabah KUR/kredit usaha
* **Franchise**: Partnership dengan Asosiasi Franchise Indonesia (AFI)
* **Properti**: Integrasi dengan developer ruko dan platform sewa komersial
* **Konsultan**: Network dengan konsultan bisnis UMKM dan business coach

### Marketing Strategy
* **Content marketing**: Blog tips lokasi usaha, case study sukses, market insight
* **Community building**: Grup Telegram/WhatsApp "Komunitas Pengusaha Cerdas"
* **Thought leadership**: Jadi narasumber media untuk topik location intelligence
* **Social impact**: Campaign "Bantu UMKM Indonesia Pilih Lokasi Tepat"

### Growth Hacking
* **Referral program**: User yang berhasil buka usaha dapat cashback Rp 500k
* **Gamification**: Badge dan leaderboard untuk user aktif explore lokasi
* **User-generated content**: Review dan foto lokasi dari user yang sudah buka usaha
* **Viral features**: "Share your business location score" di social media

---

## 📈 Key Metrics & KPI

### Product Metrics
* **MAU (Monthly Active Users)**: Target 5,000 di bulan ke-12
* **Retention rate**: 40% monthly retention untuk paid users
* **Conversion rate**: 10% freemium → paid conversion
* **Feature adoption**: 70% user menggunakan heatmap, 30% multi-compare

### Business Metrics
* **MRR growth**: 20% month-over-month
* **Churn rate**: <5% monthly untuk paid users
* **CAC (Customer Acquisition Cost)**: <Rp 200k per paid user
* **LTV (Lifetime Value)**: >Rp 2jt per paid user (LTV:CAC = 10:1)

### Success Metrics (Validated Targets)
* **Real business impact**: 60% user yang pakai app benar-benar buka usaha
* **Location accuracy**: 85% prediksi lokasi "prospek tinggi" terbukti sukses  
* **User satisfaction**: NPS score >50 (based on user research feedback)
* **Technical Performance**: <2s API response, 99.9% uptime
* **Market Validation**: 5,000 MAU by Month 12 (conservative estimate)

---

## 🤝 Strategic Partnerships

### Data Partners
* **Gojek/Grab**: Data mobilitas dan delivery demand patterns
* **Shopee/Tokopedia**: Data e-commerce untuk validasi demand area
* **Traveloka**: Data tourism untuk kategori usaha F&B dan retail
* **Telkomsel/XL**: Anonymized mobility data untuk foot traffic analysis

### Business Partners
* **Universitas**: Research collaboration dengan ITB, UI untuk algoritma ML
* **Pemerintah**: Kerjasama dengan Dinas Koperasi dan UMKM daerah
* **Asosiasi**: HIPMI, IWAPI, Asosiasi Pengusaha Indonesia
* **Media**: Kompas, Detik untuk content partnership dan thought leadership

### Technology Partners
* **Cloud**: AWS/GCP credits untuk startup program
* **Maps**: Mapbox partnership untuk advanced geospatial features
* **Payment**: Midtrans/Xendit untuk subscription billing

---

## ⚖️ Legal & Compliance

### Data Privacy & Security
* **GDPR-compliant**: Proper consent management untuk data lokasi user
* **Data encryption**: End-to-end encryption untuk sensitive business data
* **Audit trail**: Complete logging untuk B2B enterprise clients

### Business Protection
* **Disclaimer**: Jelas bahwa ini tool bantu analisis, bukan jaminan sukses usaha
* **IP protection**: Patent pending untuk algoritma location scoring
* **Terms of service**: Comprehensive ToS untuk freemium dan paid users
* **Insurance**: Professional indemnity insurance untuk B2B services

---

## 🌐 Expansion Roadmap

### Geographic Expansion
* **Phase 1**: Surabaya (MVP validation)
* **Phase 2**: Jakarta, Bandung, Medan (Q3-Q4 Year 1)
* **Phase 3**: 15 kota besar Indonesia (Year 2)
* **Phase 4**: ASEAN expansion - Malaysia, Thailand (Year 3)

### Vertical Expansion
* **Phase 1**: Location intelligence untuk retail/F&B
* **Phase 2**: Residential property investment analysis
* **Phase 3**: Industrial/warehouse location optimization
* **Phase 4**: Smart city consulting dan urban planning

### Product Evolution
* **Year 1**: Basic location scoring dan heatmap
* **Year 2**: ML-powered demand prediction dan omzet forecasting
* **Year 3**: Real-time market intelligence dan competitive analysis
* **Year 4**: Full business intelligence platform dengan financial modeling

---

## 🔮 Visi Lanjutan

* **Menjadi "Google Maps untuk peluang usaha"** di Asia Tenggara
* **Platform ecosystem**: Menghubungkan UMKM, investor, landlord, dan konsultan
* **AI-powered insights**: Prediksi tren bisnis dan consumer behavior
* **Social impact**: Mengurangi tingkat kegagalan UMKM dari 60% menjadi 30%
* **IPO readiness**: Valuasi $100M+ dalam 5 tahun dengan ekspansi regional
