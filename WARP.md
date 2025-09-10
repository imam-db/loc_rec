# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

Location Intelligence App is a Google Maps-style business opportunity analysis platform for Surabaya, Indonesia. The application analyzes locations and provides scores (0-100) for business categories like coffee shops, restaurants, laundries, barbershops, and fried chicken shops based on demographic data, competition analysis, and accessibility factors.

## Development Commands

### Docker Development (Recommended)
```bash
# Start all services (PostgreSQL + PostGIS, Redis, Backend, Frontend)
docker-compose -f docker-compose.dev.yml up --build

# Access services:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### Backend Development (FastAPI)
```bash
cd backend

# Setup Python environment
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/macOS: source venv/bin/activate

# Install dependencies
pip install -r requirements-dev.txt

# Database setup
alembic upgrade head

# Run development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Testing
pytest                    # Run all tests
pytest tests/test_*.py    # Run specific test file
pytest -v --cov=app      # Run with coverage

# Code quality
black app/               # Format code
mypy app/                # Type checking
```

### Frontend Development (Next.js)
```bash
cd frontend

# Install dependencies
npm ci

# Setup environment
cp .env.example .env.local

# Development server
npm run dev              # Start dev server
npm run build           # Build for production
npm run start           # Start production server

# Testing and linting
npm test                # Run Jest tests
npm run test:watch      # Run tests in watch mode
npm run test:e2e        # Run Playwright E2E tests
npm run lint            # ESLint
npm run type-check      # TypeScript checking
```

### Database Operations
```bash
cd backend

# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# Generate dummy data (optional)
python scripts/generate_dummy_data.py
```

## Architecture Overview

### Technology Stack
**Frontend:** Next.js 14 (App Router), TypeScript, Tailwind CSS, MapLibre GL JS, Zustand, TanStack Query
**Backend:** FastAPI, Python 3.11+, SQLAlchemy 2.0, PostgreSQL + PostGIS, Redis
**Infrastructure:** Docker Compose (dev), Vercel (frontend), Railway (backend)

### Key Components

#### Backend Structure
- `app/main.py` - FastAPI application entry point with middleware setup
- `app/api/v1/endpoints/` - API route handlers (locations, auth, users, admin)
- `app/services/` - Business logic services:
  - `scoring.py` - Core scoring algorithm with business category weights
  - `heatmap.py` - Heatmap data generation and caching
  - `auth.py` - Authentication and user management
  - `cache.py` - Redis caching layer
- `app/models/` - SQLAlchemy models:
  - `geo.py` - Spatial data models (GeoHexFeature, HexScore)
  - `user.py` - User authentication models
- `app/core/` - Core utilities (database, config, logging, monitoring)

#### Frontend Structure
- `src/app/` - Next.js App Router pages and layouts
- `src/components/` - Reusable UI components
- `src/hooks/` - Custom React hooks for API interactions
- `src/stores/` - Zustand state management (auth, location data)
- `src/lib/` - API client and utility functions

#### Spatial Data Architecture
- Uses H3 hexagonal indexing at resolution 8 (~0.7km² per hex)
- PostgreSQL + PostGIS for spatial operations
- Precomputed scores stored in `hex_scores` table for performance
- Redis caching for heatmap data and API responses

#### Scoring Algorithm
- Business-specific scoring weights in `ScoringEngine` class
- Factors: Population density, income level, competition, accessibility, risk
- Different weight distributions per business category
- Normalization ranges calibrated for Surabaya city data

### API Endpoints Structure
```
/api/v1/
├── /auth/           # Authentication (login, register, refresh)
├── /locations/      # Core location analysis
│   ├── /score      # Single point scoring
│   ├── /heatmap    # Area heatmap data
│   ├── /compare    # Multi-location comparison
│   └── /suggest    # Business recommendations
├── /users/          # User profile management
└── /admin/          # Analytics and admin functions
```

### Database Schema Key Tables
- `geo_hex_features` - H3 hexagon spatial data with demographics
- `hex_scores` - Precomputed scores for hex/category combinations
- `users` - User authentication and subscription data
- `api_usage_logs` - API usage tracking for analytics

## Development Guidelines

### Backend Patterns
- All API endpoints use dependency injection for database sessions and authentication
- Structured logging with correlation IDs for request tracking
- Error tracking with custom exception classes and severity levels
- Performance monitoring with execution time tracking
- Rate limiting and quota management for user tiers

### Frontend Patterns
- Custom hooks for API state management (use-location-score.ts, use-heatmap.ts)
- Zustand for client-side state with middleware for persistence
- MapLibre GL JS for map rendering and interaction
- Shadcn/ui components with Tailwind CSS styling
- Form validation using React Hook Form + Zod schemas

### Testing Approach
- Backend: Pytest with coverage requirements (80%+)
- Frontend: Jest for unit tests, Playwright for E2E testing
- Database: SQLAlchemy models with validation constraints
- API: FastAPI automatic OpenAPI documentation

### Spatial Data Considerations
- H3 indexing enables efficient spatial queries and heatmap generation
- All coordinates in WGS84 (SRID 4326)
- Spatial indexes (GIST) on geometry columns for performance
- Coordinate validation and bounds checking for Surabaya area

### Performance Optimizations
- Redis caching for expensive scoring calculations
- Background jobs for precomputing hex scores
- Database connection pooling and query optimization
- CDN and static asset optimization for frontend

## Business Logic

### Supported Business Categories
- `coffee_shop` - Coffee shops and cafes
- `restaurant` - Restaurants and food service
- `laundry` - Laundry and dry cleaning services
- `barbershop` - Barbershops and hair salons
- `fried_chicken` - Fried chicken and fast food

### Scoring Factors
- **Population Density** - Higher density generally better for foot traffic
- **Income Proxy** - Local purchasing power indicator
- **Competition Level** - Number of similar businesses nearby (inverse scoring)
- **Accessibility Score** - Transport links, road access, parking
- **Risk Score** - Crime rates, natural disaster risk, regulatory issues

### User Management
- Tiered subscription system with API quotas
- Free tier: Limited requests per day
- Premium tier: Higher quota limits
- API usage logging and analytics tracking
