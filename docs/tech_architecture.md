# 🏗️ Technical Architecture - Location Intelligence App

## 📋 Overview

Arsitektur teknis untuk Location Intelligence App yang scalable, maintainable, dan cost-effective untuk startup phase.

---

## 🎯 **Architecture Principles**

- **Simplicity First**: Avoid over-engineering, focus on MVP delivery
- **Scalability Ready**: Architecture yang bisa scale tanpa major refactor
- **Cost Effective**: Optimize untuk startup budget dengan growth potential
- **Developer Experience**: Tools dan framework yang productive untuk small team
- **Performance**: Sub-2s response time untuk core features
- **Security**: Data protection dan API security dari day one

---

## 🏛️ **System Architecture**

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend       │    │   Database      │
│   (Next.js)     │◄──►│   (FastAPI)      │◄──►│  (PostgreSQL    │
│                 │    │                  │    │   + PostGIS)    │
│ • Map Interface │    │ • REST API       │    │                 │
│ • Heatmap       │    │ • Scoring Engine │    │ • Spatial Data  │
│ • User Auth     │    │ • Auth Service   │    │ • User Data     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌──────────────────┐             │
         │              │     Cache        │             │
         └──────────────►│    (Redis)       │◄────────────┘
                        │                  │
                        │ • API Cache      │
                        │ • Session Store  │
                        │ • Rate Limiting  │
                        └──────────────────┘
```

---

## 🎨 **Frontend Architecture**

### **Recommended: Next.js 14 (App Router)**

**Why Next.js over React.js?**
- **SEO Optimization**: Server-side rendering untuk landing pages
- **Performance**: Built-in optimization (image, fonts, code splitting)
- **API Routes**: Bisa handle simple backend logic tanpa separate service
- **Deployment**: Seamless deployment ke Vercel dengan zero config
- **Developer Experience**: Hot reload, TypeScript support, built-in routing

**Alternative Considerations:**
- **React.js + Vite**: Lebih lightweight, tapi butuh setup manual untuk SSR/SEO
- **Vue.js + Nuxt**: Good alternative, tapi smaller ecosystem untuk maps
- **Svelte/SvelteKit**: Excellent performance, tapi learning curve untuk team

### **Frontend Tech Stack**
```typescript
// Core Framework
Next.js 14 (App Router)
TypeScript
Tailwind CSS

// Map & Visualization
MapLibre GL JS (open source alternative to Mapbox)
Deck.gl (untuk advanced visualization seperti heatmap)
React-Map-GL (React wrapper untuk MapLibre)

// State Management
Zustand (lightweight alternative to Redux)
TanStack Query (untuk API state management)

// UI Components
Shadcn/ui (modern component library)
Radix UI (headless components)
Lucide React (icons)

// Forms & Validation
React Hook Form
Zod (schema validation)

// Authentication
NextAuth.js (support Google, email, custom)

// Analytics & Monitoring
Vercel Analytics
Sentry (error tracking)
```

### **Folder Structure**
```
src/
├── app/                    # Next.js App Router
│   ├── (auth)/            # Auth routes group
│   ├── dashboard/         # Protected dashboard
│   ├── api/               # API routes
│   └── globals.css
├── components/
│   ├── ui/                # Reusable UI components
│   ├── maps/              # Map-related components
│   └── forms/             # Form components
├── lib/
│   ├── api.ts             # API client
│   ├── auth.ts            # Auth configuration
│   └── utils.ts           # Utility functions
├── hooks/                 # Custom React hooks
├── stores/                # Zustand stores
└── types/                 # TypeScript types
```

---

## ⚙️ **Backend Architecture**

### **Recommended: FastAPI + Python**

**Why FastAPI?**
- **Performance**: Async support, faster than Django/Flask
- **Developer Experience**: Auto-generated API docs, type hints
- **Geospatial**: Excellent integration dengan PostGIS via SQLAlchemy
- **Ecosystem**: Rich Python ecosystem untuk data processing
- **Scalability**: Easy to containerize dan deploy

### **Backend Tech Stack**
```python
# Core Framework
FastAPI 0.104+
Python 3.11+
Pydantic (data validation)
SQLAlchemy 2.0 (ORM)

# Database
PostgreSQL 15+
PostGIS (spatial extension)
Alembic (database migrations)

# Caching & Queue
Redis (caching, session, rate limiting)
Celery (background tasks) - untuk future use

# Authentication & Security
python-jose (JWT tokens)
passlib (password hashing)
python-multipart (file uploads)

# Geospatial
GeoAlchemy2 (spatial ORM)
Shapely (geometric operations)
h3-py (hexagonal indexing)

# Monitoring & Logging
structlog (structured logging)
prometheus-client (metrics)
```

### **API Structure**
```
/api/v1/
├── /auth/
│   ├── POST /login
│   ├── POST /register
│   └── POST /refresh
├── /locations/
│   ├── GET /score              # Single point scoring
│   ├── GET /heatmap           # Area heatmap data
│   ├── GET /compare           # Compare locations
│   └── GET /suggest           # Business recommendations
├── /users/
│   ├── GET /profile
│   └── PUT /profile
└── /admin/
    ├── GET /analytics
    └── POST /data-refresh
```

---

## 🗄️ **Database Architecture**

### **PostgreSQL + PostGIS Schema**

```sql
-- Core spatial data table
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

-- Precomputed scores for performance
CREATE TABLE hex_scores (
    id SERIAL PRIMARY KEY,
    h3_id TEXT REFERENCES geo_hex_features(h3_id),
    category TEXT NOT NULL,
    score FLOAT NOT NULL,
    factors JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(h3_id, category)
);

-- User management
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    subscription_tier TEXT DEFAULT 'free',
    api_quota_used INTEGER DEFAULT 0,
    api_quota_reset DATE DEFAULT CURRENT_DATE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Usage tracking
CREATE TABLE api_usage (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    endpoint TEXT NOT NULL,
    lat FLOAT,
    lon FLOAT,
    category TEXT,
    response_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Spatial indexes for performance
CREATE INDEX idx_geo_hex_geom ON geo_hex_features USING GIST(geom);
CREATE INDEX idx_hex_scores_category ON hex_scores(category);
CREATE INDEX idx_api_usage_user_date ON api_usage(user_id, created_at);
```

---

## 🚀 **Deployment Architecture**

### **Recommended: Docker + Cloud Platform**

```yaml
# docker-compose.yml for development
version: '3.8'
services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
  
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/locationdb
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
  
  db:
    image: postgis/postgis:15-3.3
    environment:
      - POSTGRES_DB=locationdb
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### **Production Deployment Options**

**Option 1: Vercel + Railway (Recommended untuk MVP)**
- **Frontend**: Vercel (Next.js optimized, global CDN)
- **Backend**: Railway (easy PostgreSQL + Redis setup)
- **Cost**: ~$20-50/month untuk early stage
- **Pros**: Zero DevOps, auto-scaling, great DX
- **Cons**: Vendor lock-in, limited customization

**Option 2: AWS (Untuk scale phase)**
- **Frontend**: AWS Amplify atau CloudFront + S3
- **Backend**: ECS Fargate atau Lambda
- **Database**: RDS PostgreSQL dengan PostGIS
- **Cache**: ElastiCache Redis
- **Cost**: ~$100-300/month dengan proper optimization

**Option 3: Self-hosted (Budget option)**
- **Platform**: DigitalOcean Droplet atau Hetzner VPS
- **Setup**: Docker Compose dengan Nginx reverse proxy
- **Cost**: ~$20-40/month
- **Pros**: Full control, cost effective
- **Cons**: Requires DevOps knowledge

---

## 📊 **Performance Considerations**

### **Frontend Optimization**
- **Code Splitting**: Route-based dan component-based splitting
- **Image Optimization**: Next.js Image component dengan WebP
- **Map Performance**: Tile caching, viewport-based loading
- **Bundle Size**: Tree shaking, dynamic imports untuk map libraries

### **Backend Optimization**
- **Database**: Connection pooling, query optimization, proper indexing
- **Caching**: Redis untuk API responses, computed scores
- **API**: Async endpoints, pagination, response compression
- **Monitoring**: APM tools untuk identify bottlenecks

### **Target Performance Metrics**
- **Page Load**: <3s untuk landing page
- **API Response**: <2s untuk scoring endpoints
- **Map Interaction**: <500ms untuk pan/zoom
- **Heatmap Render**: <5s untuk city-wide data

---

## 🔒 **Security Architecture**

### **Authentication & Authorization**
- **JWT Tokens**: Access token (15min) + Refresh token (7 days)
- **Password Security**: bcrypt hashing dengan salt
- **Rate Limiting**: Per-user dan per-IP limits
- **API Keys**: Untuk B2B partners dengan usage tracking

### **Data Security**
- **Input Validation**: Pydantic models untuk API validation
- **SQL Injection**: SQLAlchemy ORM dengan parameterized queries
- **CORS**: Proper CORS configuration untuk production
- **HTTPS**: SSL/TLS untuk all communications

### **Privacy Compliance**
- **Data Minimization**: Only collect necessary user data
- **Anonymization**: Location queries tidak linked ke user identity
- **Consent Management**: Clear opt-in untuk data collection
- **Data Retention**: Auto-delete old usage logs

---

## 🔄 **Development Workflow**

### **Git Strategy**
- **Main Branch**: Production-ready code
- **Develop Branch**: Integration branch
- **Feature Branches**: feature/feature-name
- **Release Branches**: release/v1.0.0

### **CI/CD Pipeline**
```yaml
# GitHub Actions workflow
name: CI/CD
on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Backend Tests
        run: pytest backend/tests/
      - name: Run Frontend Tests
        run: npm test frontend/
  
  deploy:
    if: github.ref == 'refs/heads/main'
    needs: test
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Production
        run: # deployment script
```

---

## 📈 **Scalability Roadmap**

### **Phase 1: MVP (0-1K users)**
- Single server deployment
- Basic caching dengan Redis
- Manual database backups

### **Phase 2: Growth (1K-10K users)**
- Load balancer untuk backend
- Database read replicas
- CDN untuk static assets
- Automated monitoring

### **Phase 3: Scale (10K+ users)**
- Microservices architecture
- Database sharding by city
- Message queue untuk background tasks
- Multi-region deployment

---

## 🛠️ **Development Tools**

### **Code Quality**
- **Linting**: ESLint (frontend), Black + isort (backend)
- **Type Checking**: TypeScript, mypy
- **Testing**: Jest + Testing Library (frontend), pytest (backend)
- **Pre-commit Hooks**: Husky untuk code quality checks

### **Monitoring & Debugging**
- **Error Tracking**: Sentry untuk production errors
- **Logging**: Structured logging dengan correlation IDs
- **APM**: New Relic atau DataDog untuk performance monitoring
- **Database**: pgAdmin untuk PostgreSQL management

---

## 💰 **Cost Estimation**

### **MVP Phase (Month 1-6)**
- **Hosting**: $50/month (Vercel Pro + Railway)
- **Database**: $25/month (Railway PostgreSQL)
- **Monitoring**: $20/month (Sentry + basic monitoring)
- **Domain & SSL**: $15/year
- **Total**: ~$100/month

### **Growth Phase (Month 7-12)**
- **Hosting**: $200/month (scaled infrastructure)
- **Database**: $100/month (larger instance + backups)
- **CDN & Storage**: $50/month
- **Monitoring & Tools**: $100/month
- **Total**: ~$450/month

**ROI Calculation**: Dengan target 100 paid users @ Rp 99k/month = Rp 9.9jt/month revenue, infrastructure cost hanya ~5% dari revenue.