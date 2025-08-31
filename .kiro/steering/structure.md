# Project Structure & Organization

## Repository Structure

```
location-intelligence-app/
├── frontend/                   # Next.js 14 application
│   ├── src/
│   │   ├── app/               # Next.js App Router
│   │   │   ├── (auth)/        # Auth route group
│   │   │   ├── dashboard/     # Protected dashboard routes
│   │   │   ├── api/           # API routes (if needed)
│   │   │   ├── globals.css    # Global styles
│   │   │   ├── layout.tsx     # Root layout
│   │   │   └── page.tsx       # Home page
│   │   ├── components/
│   │   │   ├── ui/            # Reusable UI components (Shadcn/ui)
│   │   │   ├── maps/          # Map-related components
│   │   │   ├── forms/         # Form components
│   │   │   └── layout/        # Layout components
│   │   ├── lib/
│   │   │   ├── api.ts         # API client configuration
│   │   │   ├── auth.ts        # Authentication utilities
│   │   │   ├── utils.ts       # General utilities
│   │   │   └── validations.ts # Form validation schemas
│   │   ├── hooks/             # Custom React hooks
│   │   ├── stores/            # Zustand state stores
│   │   └── types/             # TypeScript type definitions
│   ├── public/                # Static assets
│   ├── package.json
│   ├── tailwind.config.js
│   ├── next.config.js
│   └── tsconfig.json
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── api/
│   │   │   ├── v1/            # API version 1
│   │   │   │   ├── endpoints/ # API endpoint modules
│   │   │   │   │   ├── locations.py
│   │   │   │   │   ├── auth.py
│   │   │   │   │   └── users.py
│   │   │   │   └── api.py     # API router
│   │   │   └── deps.py        # Dependencies
│   │   ├── core/
│   │   │   ├── config.py      # Configuration settings
│   │   │   ├── security.py    # Security utilities
│   │   │   └── database.py    # Database connection
│   │   ├── models/            # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── geo.py         # Geospatial models
│   │   │   └── user.py        # User models
│   │   ├── schemas/           # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── location.py    # Location-related schemas
│   │   │   └── user.py        # User schemas
│   │   ├── services/          # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── scoring.py     # Location scoring algorithms
│   │   │   └── spatial.py     # Spatial operations
│   │   ├── utils/             # Utility functions
│   │   └── main.py            # FastAPI application entry point
│   ├── alembic/               # Database migrations
│   │   ├── versions/          # Migration files
│   │   ├── env.py
│   │   └── alembic.ini
│   ├── tests/
│   │   ├── api/               # API endpoint tests
│   │   ├── services/          # Service layer tests
│   │   ├── models/            # Model tests
│   │   └── conftest.py        # Test configuration
│   ├── scripts/               # Utility scripts
│   │   ├── init_db.py         # Database initialization
│   │   └── generate_dummy_data.py
│   ├── requirements.txt       # Production dependencies
│   ├── requirements-dev.txt   # Development dependencies
│   └── Dockerfile
├── docs/                       # Project documentation
│   ├── business_concept.md
│   ├── tech_architecture.md
│   ├── prd_*.md               # Product requirement documents
│   └── deployment_guide.md
├── scripts/                    # Project-level scripts
│   ├── setup.sh               # Initial project setup
│   ├── deploy.sh              # Deployment script
│   └── backup.sh              # Database backup
├── .github/
│   └── workflows/             # GitHub Actions CI/CD
│       ├── test.yml
│       └── deploy.yml
├── docker-compose.dev.yml      # Development environment
├── docker-compose.prod.yml     # Production environment
├── .gitignore
└── README.md
```

## Naming Conventions

### Files & Directories
- **Directories**: lowercase with hyphens (`api-client`, `user-management`)
- **React Components**: PascalCase (`LocationScoreCard.tsx`)
- **Utilities/Hooks**: camelCase (`useLocationScore.ts`, `apiClient.ts`)
- **Python Files**: snake_case (`location_scoring.py`, `spatial_utils.py`)
- **Constants**: UPPER_SNAKE_CASE (`API_BASE_URL`, `DEFAULT_ZOOM_LEVEL`)

### Code Conventions
- **React Components**: PascalCase (`LocationScoreCard`, `MapContainer`)
- **Functions/Variables**: camelCase (JS/TS), snake_case (Python)
- **API Endpoints**: kebab-case (`/api/v1/location-score`)
- **Database Tables**: snake_case (`geo_hex_features`, `user_profiles`)
- **Environment Variables**: UPPER_SNAKE_CASE (`DATABASE_URL`, `REDIS_URL`)

## Component Organization

### Frontend Components Structure
```
components/
├── ui/                        # Base UI components (Shadcn/ui)
│   ├── button.tsx
│   ├── input.tsx
│   ├── card.tsx
│   └── select.tsx
├── maps/                      # Map-specific components
│   ├── MapContainer.tsx       # Main map wrapper
│   ├── LocationPin.tsx        # Location markers
│   ├── HeatmapLayer.tsx       # Heatmap visualization
│   └── MapControls.tsx        # Map interaction controls
├── forms/                     # Form components
│   ├── LocationSearchForm.tsx
│   ├── CategorySelector.tsx
│   └── AnalysisForm.tsx
├── layout/                    # Layout components
│   ├── Header.tsx
│   ├── Sidebar.tsx
│   ├── Footer.tsx
│   └── Navigation.tsx
└── features/                  # Feature-specific components
    ├── location-analysis/
    │   ├── ScoreCard.tsx
    │   ├── FactorsList.tsx
    │   └── RecommendationPanel.tsx
    └── user-dashboard/
        ├── UsageStats.tsx
        ├── SavedLocations.tsx
        └── SubscriptionStatus.tsx
```

### Backend Services Structure
```
services/
├── scoring.py                 # Core scoring algorithms
├── spatial.py                 # Spatial data operations
├── auth.py                    # Authentication logic
├── cache.py                   # Caching strategies
├── external_apis.py           # Third-party API integrations
└── analytics.py               # Usage analytics
```

## Database Schema Organization

### Core Tables
- `geo_hex_features` - H3 hexagonal spatial data with demographic features
- `hex_scores` - Precomputed scores per category per hex
- `users` - User accounts and subscription information
- `api_usage` - API usage tracking for rate limiting
- `saved_analyses` - User-saved location analyses

### Spatial Indexing Strategy
- Use H3 hexagonal grid system at resolution 8 (~0.7km² per hex)
- PostGIS spatial indexes on geometry columns
- Composite indexes on frequently queried combinations

## API Structure

### Endpoint Organization
```
/api/v1/
├── /auth/                     # Authentication endpoints
│   ├── POST /login
│   ├── POST /register
│   ├── POST /refresh
│   └── POST /logout
├── /locations/                # Location analysis endpoints
│   ├── GET /score             # Single point scoring
│   ├── GET /heatmap           # Area heatmap data
│   ├── GET /compare           # Compare multiple locations
│   └── GET /suggest           # Business recommendations
├── /users/                    # User management
│   ├── GET /profile
│   ├── PUT /profile
│   ├── GET /usage
│   └── GET /saved-analyses
└── /admin/                    # Admin endpoints
    ├── GET /analytics
    ├── POST /data-refresh
    └── GET /system-health
```

## Configuration Management

### Environment-Specific Configs
- **Development**: `.env.local` (frontend), `.env` (backend)
- **Staging**: Environment variables in deployment platform
- **Production**: Secure environment variable management

### Feature Flags
- Use environment variables for feature toggles
- Implement gradual rollout capabilities
- Maintain feature flag documentation

## Testing Structure

### Frontend Tests
```
tests/
├── __tests__/                 # Jest tests
│   ├── components/            # Component tests
│   ├── hooks/                 # Custom hook tests
│   ├── utils/                 # Utility function tests
│   └── pages/                 # Page component tests
├── e2e/                       # Playwright E2E tests
│   ├── auth.spec.ts
│   ├── location-analysis.spec.ts
│   └── mobile.spec.ts
└── setup/                     # Test setup files
    ├── jest.config.js
    └── test-utils.tsx
```

### Backend Tests
```
tests/
├── api/                       # API endpoint tests
│   ├── test_locations.py
│   ├── test_auth.py
│   └── test_users.py
├── services/                  # Service layer tests
│   ├── test_scoring.py
│   └── test_spatial.py
├── models/                    # Model tests
│   └── test_geo_models.py
├── integration/               # Integration tests
│   └── test_full_workflow.py
└── conftest.py                # Shared test fixtures
```

## Documentation Standards

### Code Documentation
- **Frontend**: JSDoc comments for complex functions
- **Backend**: Python docstrings following Google style
- **API**: OpenAPI/Swagger documentation (auto-generated by FastAPI)
- **Database**: Schema documentation with migration comments

### Project Documentation
- Keep all major decisions in `docs/` directory
- Update README.md with setup instructions
- Maintain CHANGELOG.md for version tracking
- Document deployment procedures and troubleshooting

## Development Workflow

### Branch Strategy
- `main` - Production-ready code
- `develop` - Integration branch for features
- `feature/*` - Individual feature branches
- `hotfix/*` - Critical production fixes

### Code Review Process
- All changes require pull request review
- Automated testing must pass before merge
- Security and performance considerations documented
- Breaking changes clearly communicated