# Location Intelligence App

Google Maps untuk peluang usaha - Location Intelligence App untuk menentukan prospek usaha di Surabaya.

## Project Structure

```
location-intelligence-app/
├── frontend/          # Next.js 14 application
├── backend/           # FastAPI application  
├── docs/             # Project documentation
├── scripts/          # Utility scripts
└── docker-compose.dev.yml
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Development Setup

1. **Clone and setup the project:**
```bash
git clone <repository-url>
cd location-intelligence-app
```

2. **Start the development environment:**
```bash
# Start all services with Docker Compose
docker-compose -f docker-compose.dev.yml up --build

# Or start services individually for local development
```

3. **Access the applications:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Local Development (without Docker)

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-dev.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Start PostgreSQL and Redis (using Docker)
docker run -d --name postgres -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgis/postgis:15-3.3

# Start Redis with our helper script
# Windows:
scripts\start_redis.bat
# Linux/macOS:
chmod +x scripts/start_redis.sh && ./scripts/start_redis.sh

# Run database migrations
alembic upgrade head

# Generate dummy data (optional)
python scripts/generate_dummy_data.py

# Start the development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Redis Setup

Redis is used for caching heatmap data to improve API performance. You can start Redis using:

**Option 1: Using our helper scripts**
```bash
# Windows
scripts\start_redis.bat

# Linux/macOS  
chmod +x scripts/start_redis.sh && ./scripts/start_redis.sh
```

**Option 2: Manual Docker command**
```bash
docker run -d \
  --name location_intelligence_redis \
  -p 6379:6379 \
  -v redis_data:/data \
  redis:7-alpine
```

**Option 3: Full stack with Docker Compose**
```bash
docker-compose -f docker-compose.dev.yml up redis -d
```

**Testing Redis functionality:**
```bash
cd backend
python scripts/test_heatmap_with_redis.py
```

For detailed Redis setup instructions, see [backend/docs/REDIS_SETUP.md](backend/docs/REDIS_SETUP.md).

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm ci

# Set up environment variables
cp .env.example .env.local
# Edit .env.local with your configuration

# Start the development server
npm run dev
```

## Technology Stack

### Frontend
- **Framework:** Next.js 14 with App Router
- **Language:** TypeScript
- **Styling:** Tailwind CSS + Shadcn/ui
- **Maps:** MapLibre GL JS
- **State Management:** Zustand + TanStack Query

### Backend
- **Framework:** FastAPI
- **Language:** Python 3.11+
- **Database:** PostgreSQL + PostGIS
- **Cache:** Redis
- **ORM:** SQLAlchemy 2.0 + GeoAlchemy2

### Infrastructure
- **Development:** Docker Compose
- **Production:** Vercel (frontend) + Railway (backend)

## Available Scripts

### Frontend
```bash
npm run dev          # Start development server
npm run build        # Build for production
npm run start        # Start production server
npm run lint         # Run ESLint
npm run type-check   # Run TypeScript checks
npm test             # Run tests
```

### Backend
```bash
uvicorn app.main:app --reload    # Start development server
pytest                           # Run tests
black app/                       # Format code
mypy app/                        # Type checking
alembic upgrade head             # Run migrations
```

## API Documentation

The API documentation is automatically generated and available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Contributing

1. Create a feature branch from `develop`
2. Make your changes
3. Run tests and linting
4. Submit a pull request

## License

This project is proprietary software. All rights reserved.