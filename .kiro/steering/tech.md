# Technical Stack & Standards

## Architecture Overview

**Frontend**: Next.js 14 (App Router) + TypeScript + MapLibre GL JS
**Backend**: FastAPI + Python 3.11+ + PostgreSQL + PostGIS + Redis
**Deployment**: Vercel (frontend) + Railway (backend) for MVP, AWS for scale

## Core Technologies

### Frontend Stack
- **Framework**: Next.js 14 with App Router (required for SEO optimization)
- **Language**: TypeScript (strict mode enabled)
- **Styling**: Tailwind CSS + Shadcn/ui components
- **Maps**: MapLibre GL JS (open source, cost-effective alternative to Mapbox)
- **State Management**: Zustand for client state, TanStack Query for server state
- **Authentication**: NextAuth.js

### Backend Stack
- **Framework**: FastAPI (async support, auto-generated docs)
- **Language**: Python 3.11+ with type hints
- **Database**: PostgreSQL 15+ with PostGIS extension
- **ORM**: SQLAlchemy 2.0 with GeoAlchemy2 for spatial operations
- **Cache**: Redis for API caching and session storage
- **Spatial Indexing**: H3 hexagonal grid system (resolution 8, ~0.7km²)

### Data & Analytics
- **Geospatial**: Shapely for geometric operations, h3-py for hexagonal indexing
- **Validation**: Pydantic models for API validation
- **Migrations**: Alembic for database schema management

## Development Commands

### Frontend Development
```bash
# Install dependencies
npm ci

# Start development server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Type checking
npm run type-check

# Linting
npm run lint
```

### Backend Development
```bash
# Install dependencies
pip install -r requirements.txt

# Start development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Run tests
pytest --cov=app tests/

# Database migrations
alembic upgrade head

# Generate new migration
alembic revision --autogenerate -m "description"

# Code formatting
black app/ && isort app/

# Type checking
mypy app/
```

### Docker Development
```bash
# Start full development environment
docker-compose -f docker-compose.dev.yml up

# Rebuild services
docker-compose -f docker-compose.dev.yml up --build

# Run tests in container
docker-compose exec backend pytest
docker-compose exec frontend npm test
```

## Performance Requirements

- **API Response Time**: <2s for 95th percentile
- **Page Load Time**: <3s for landing pages
- **Map Interaction**: <500ms for pan/zoom operations
- **Database Queries**: <500ms for spatial queries
- **Uptime Target**: 99.9%

## Code Quality Standards

### TypeScript/JavaScript
- Use strict TypeScript configuration
- Prefer functional components with hooks
- Use proper error boundaries for React components
- Follow ESLint + Prettier configuration
- Minimum 80% test coverage for components

### Python
- Follow PEP 8 style guidelines
- Use type hints for all function signatures
- Prefer async/await for I/O operations
- Use Pydantic models for data validation
- Minimum 90% test coverage for business logic

## Security Requirements

- **Authentication**: JWT tokens with proper expiration
- **Input Validation**: All API inputs validated with Pydantic
- **SQL Injection**: Use SQLAlchemy ORM, never raw SQL
- **CORS**: Properly configured for production domains
- **Rate Limiting**: Implement per-user and per-IP limits
- **HTTPS**: Required for all production communications

## Environment Configuration

### Required Environment Variables
```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname
REDIS_URL=redis://host:6379/0

# Security
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# External APIs
NEXT_PUBLIC_MAPBOX_TOKEN=your-mapbox-token
BPS_API_KEY=your-bps-api-key

# Feature Flags
ENABLE_RATE_LIMITING=true
ENABLE_ANALYTICS=true
DEBUG=false
```

## Deployment Standards

- **Infrastructure as Code**: Use Terraform for AWS deployments
- **Container Strategy**: Multi-stage Docker builds for production
- **CI/CD**: GitHub Actions with automated testing
- **Database Migrations**: Always run migrations before deployment
- **Health Checks**: Implement `/health` and `/health/detailed` endpoints
- **Monitoring**: Structured logging with correlation IDs

## Spatial Data Standards

- **Coordinate System**: WGS84 (SRID 4326) for all geographic data
- **Spatial Indexing**: H3 hexagonal grid at resolution 8
- **Distance Calculations**: Use PostGIS functions for accuracy
- **Map Projections**: Web Mercator (EPSG:3857) for map display