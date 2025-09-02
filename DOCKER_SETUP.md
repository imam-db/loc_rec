# Docker Setup Guide

## 🚀 Quick Start

Untuk menjalankan aplikasi Location Intelligence dengan Docker:

### 1. Prerequisites
- Docker Desktop installed dan running
- Git (untuk clone repository)
- Port 3000, 8000, 5432, 6379 tersedia

### 2. Quick Setup (Windows)
```bash
# Clone repository (jika belum)
git clone <repository-url>
cd location-intelligence-app

# Run quick setup
scripts\quick-start-docker.bat
```

### 3. Manual Setup (Step by Step)

#### Step 1: Setup Environment
```bash
# Copy environment files
copy backend\.env.example backend\.env
echo NEXT_PUBLIC_API_BASE_URL=http://localhost:8000 > frontend\.env.local
```

#### Step 2: Start Services
```bash
# Start all services
docker-compose -f docker-compose.dev.yml up -d --build

# Wait for services to be ready (30 seconds)
timeout /t 30

# Run database migrations
docker-compose -f docker-compose.dev.yml exec backend python -m alembic upgrade head
```

#### Step 3: Test Authentication
```bash
# Test authentication endpoints
docker-compose -f docker-compose.dev.yml exec backend python test_auth_docker.py
```

## 📊 Services

| Service | Port | URL | Description |
|---------|------|-----|-------------|
| Frontend | 3000 | http://localhost:3000 | Next.js React App |
| Backend | 8000 | http://localhost:8000 | FastAPI Python API |
| API Docs | 8000 | http://localhost:8000/docs | Swagger Documentation |
| PostgreSQL | 5432 | localhost:5432 | Database with PostGIS |
| Redis | 6379 | localhost:6379 | Cache & Session Store |

## 🔧 Common Commands

### Container Management
```bash
# View running containers
docker-compose -f docker-compose.dev.yml ps

# View logs (all services)
docker-compose -f docker-compose.dev.yml logs -f

# View logs (specific service)
docker-compose -f docker-compose.dev.yml logs -f backend
docker-compose -f docker-compose.dev.yml logs -f frontend
docker-compose -f docker-compose.dev.yml logs -f postgres

# Restart services
docker-compose -f docker-compose.dev.yml restart

# Stop services
docker-compose -f docker-compose.dev.yml down

# Stop and remove volumes (clean slate)
docker-compose -f docker-compose.dev.yml down -v
```

### Database Operations
```bash
# Access PostgreSQL shell
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence

# Run migrations
docker-compose -f docker-compose.dev.yml exec backend python -m alembic upgrade head

# Create new migration
docker-compose -f docker-compose.dev.yml exec backend python -m alembic revision --autogenerate -m "description"

# Check database tables
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence -c "\dt"
```

### Backend Operations
```bash
# Access backend shell
docker-compose -f docker-compose.dev.yml exec backend bash

# Run tests
docker-compose -f docker-compose.dev.yml exec backend pytest

# Test authentication
docker-compose -f docker-compose.dev.yml exec backend python test_auth_docker.py

# Check Python packages
docker-compose -f docker-compose.dev.yml exec backend pip list
```

### Redis Operations
```bash
# Access Redis CLI
docker-compose -f docker-compose.dev.yml exec redis redis-cli

# Test Redis connection
docker-compose -f docker-compose.dev.yml exec redis redis-cli ping

# View Redis keys
docker-compose -f docker-compose.dev.yml exec redis redis-cli keys "*"
```

## 🐛 Troubleshooting

### 1. Containers Won't Start
```bash
# Check Docker is running
docker --version
docker-compose --version

# Check port conflicts
netstat -an | findstr ":3000"
netstat -an | findstr ":8000"
netstat -an | findstr ":5432"
netstat -an | findstr ":6379"

# Clean restart
docker-compose -f docker-compose.dev.yml down -v
docker system prune -f
docker-compose -f docker-compose.dev.yml up -d --build
```

### 2. Database Connection Issues
```bash
# Check PostgreSQL health
docker-compose -f docker-compose.dev.yml exec postgres pg_isready -U postgres

# Check database exists
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -l

# Recreate database
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -c "DROP DATABASE IF EXISTS location_intelligence;"
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -c "CREATE DATABASE location_intelligence;"
```

### 3. Backend API Issues
```bash
# Check backend health
curl http://localhost:8000/health

# Check backend logs
docker-compose -f docker-compose.dev.yml logs backend --tail=50

# Restart backend only
docker-compose -f docker-compose.dev.yml restart backend
```

### 4. Frontend Issues
```bash
# Check frontend logs
docker-compose -f docker-compose.dev.yml logs frontend --tail=50

# Rebuild frontend
docker-compose -f docker-compose.dev.yml up -d --build frontend

# Access frontend container
docker-compose -f docker-compose.dev.yml exec frontend sh
```

### 5. Authentication Issues
```bash
# Run authentication test
docker-compose -f docker-compose.dev.yml exec backend python test_auth_docker.py

# Check user table
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence -c "SELECT * FROM users;"

# Reset user table
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence -c "TRUNCATE TABLE users RESTART IDENTITY CASCADE;"
```

## 🔒 Environment Variables

### Backend (.env)
```env
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/location_intelligence
REDIS_URL=redis://redis:6379/0
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_ALGORITHM=HS256
DEBUG=true
LOG_LEVEL=INFO
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## 📝 Development Workflow

1. **Start Development**
   ```bash
   scripts\quick-start-docker.bat
   ```

2. **Make Code Changes**
   - Backend: Changes auto-reload (volume mounted)
   - Frontend: Changes auto-reload (volume mounted)

3. **Test Changes**
   ```bash
   # Test backend
   docker-compose -f docker-compose.dev.yml exec backend python test_auth_docker.py
   
   # Test frontend
   # Open http://localhost:3000 in browser
   ```

4. **Database Changes**
   ```bash
   # Create migration
   docker-compose -f docker-compose.dev.yml exec backend python -m alembic revision --autogenerate -m "your changes"
   
   # Apply migration
   docker-compose -f docker-compose.dev.yml exec backend python -m alembic upgrade head
   ```

5. **Stop Development**
   ```bash
   docker-compose -f docker-compose.dev.yml down
   ```

## 🚨 Production Notes

- Change all default passwords and secrets
- Use proper SSL certificates
- Configure proper CORS origins
- Set up proper logging and monitoring
- Use production-grade PostgreSQL and Redis instances
- Implement proper backup strategies

## 📞 Support

Jika mengalami masalah:

1. Jalankan troubleshooting script: `scripts\troubleshoot-docker.bat`
2. Check logs: `docker-compose -f docker-compose.dev.yml logs -f`
3. Clean restart: `docker-compose -f docker-compose.dev.yml down -v && docker-compose -f docker-compose.dev.yml up -d --build`