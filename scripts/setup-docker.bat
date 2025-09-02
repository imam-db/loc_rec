@echo off
echo 🚀 Setting up Location Intelligence App with Docker...

echo.
echo 📋 Checking Docker installation...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed or not running
    echo Please install Docker Desktop and make sure it's running
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed
    echo Please install Docker Compose
    pause
    exit /b 1
)

echo ✅ Docker is installed and running

echo.
echo 🛑 Stopping any existing containers...
docker-compose -f docker-compose.dev.yml down

echo.
echo 🧹 Cleaning up old containers and volumes (optional)...
set /p cleanup="Do you want to clean up old data? This will delete all database data (y/N): "
if /i "%cleanup%"=="y" (
    docker-compose -f docker-compose.dev.yml down -v
    docker system prune -f
    echo ✅ Cleanup completed
)

echo.
echo 🔧 Creating backend .env file...
if not exist "backend\.env" (
    copy "backend\.env.example" "backend\.env"
    echo DATABASE_URL=postgresql://postgres:postgres@postgres:5432/location_intelligence >> backend\.env
    echo REDIS_URL=redis://redis:6379/0 >> backend\.env
    echo ✅ Backend .env file created
) else (
    echo ⚠️  Backend .env file already exists
)

echo.
echo 🔧 Creating frontend .env.local file...
if not exist "frontend\.env.local" (
    echo NEXT_PUBLIC_API_BASE_URL=http://localhost:8000 > frontend\.env.local
    echo ✅ Frontend .env.local file created
) else (
    echo ⚠️  Frontend .env.local file already exists
)

echo.
echo 🐳 Building and starting Docker containers...
docker-compose -f docker-compose.dev.yml up --build -d

echo.
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

echo.
echo 🔍 Checking service health...
docker-compose -f docker-compose.dev.yml ps

echo.
echo 📊 Running database migrations...
docker-compose -f docker-compose.dev.yml exec backend python -m alembic upgrade head

echo.
echo 🧪 Testing database connection...
docker-compose -f docker-compose.dev.yml exec backend python -c "
import sys
sys.path.append('/app')
from app.core.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1'))
        print('✅ Database connection successful!')
except Exception as e:
    print(f'❌ Database connection failed: {e}')
"

echo.
echo 🧪 Testing Redis connection...
docker-compose -f docker-compose.dev.yml exec redis redis-cli ping

echo.
echo 🎉 Setup completed!
echo.
echo 📝 Services are running on:
echo   - Frontend: http://localhost:3000
echo   - Backend API: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo   - PostgreSQL: localhost:5432
echo   - Redis: localhost:6379
echo.
echo 🔧 Useful commands:
echo   - View logs: docker-compose -f docker-compose.dev.yml logs -f
echo   - Stop services: docker-compose -f docker-compose.dev.yml down
echo   - Restart services: docker-compose -f docker-compose.dev.yml restart
echo   - Access backend shell: docker-compose -f docker-compose.dev.yml exec backend bash
echo.
pause