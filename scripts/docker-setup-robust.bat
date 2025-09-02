@echo off
setlocal enabledelayedexpansion

echo 🚀 Robust Docker Setup - Location Intelligence App
echo.

:: Check if Docker is running
echo 📋 Checking Docker status...
docker --version >nul 2>&1
if !errorlevel! neq 0 (
    echo ❌ Docker is not installed or not in PATH
    echo Please install Docker Desktop and try again
    pause
    exit /b 1
)

:: Test Docker daemon
echo 🔍 Testing Docker daemon...
docker info >nul 2>&1
if !errorlevel! neq 0 (
    echo ❌ Docker daemon is not running
    echo Please start Docker Desktop and wait for it to be ready
    echo Then run this script again
    pause
    exit /b 1
)

echo ✅ Docker is running properly
echo.

:: Stop existing containers
echo 🛑 Stopping existing containers...
docker-compose -f docker-compose.dev.yml down -v 2>nul

:: Clean up Docker system
echo 🧹 Cleaning Docker system...
docker system prune -f 2>nul

:: Setup environment files
echo 🔧 Setting up environment files...
if not exist "backend\.env" (
    if exist "backend\.env.example" (
        copy "backend\.env.example" "backend\.env" >nul
    ) else (
        echo DATABASE_URL=postgresql://postgres:postgres@postgres:5432/location_intelligence > backend\.env
        echo REDIS_URL=redis://redis:6379/0 >> backend\.env
        echo SECRET_KEY=docker-development-secret-key-change-in-production >> backend\.env
        echo JWT_SECRET_KEY=docker-jwt-secret-key-change-in-production >> backend\.env
        echo ACCESS_TOKEN_EXPIRE_MINUTES=30 >> backend\.env
        echo JWT_ALGORITHM=HS256 >> backend\.env
        echo DEBUG=true >> backend\.env
        echo LOG_LEVEL=INFO >> backend\.env
    )
    echo ✅ Backend .env created
)

if not exist "frontend\.env.local" (
    echo NEXT_PUBLIC_API_BASE_URL=http://localhost:8000 > frontend\.env.local
    echo ✅ Frontend .env.local created
)

:: Build and start containers
echo 🐳 Building and starting containers...
docker-compose -f docker-compose.dev.yml up -d --build
if !errorlevel! neq 0 (
    echo ❌ Failed to start containers
    echo Checking logs...
    docker-compose -f docker-compose.dev.yml logs
    pause
    exit /b 1
)

:: Wait for services to be ready
echo ⏳ Waiting for services to be ready...
set /a counter=0
:wait_loop
if !counter! geq 60 (
    echo ❌ Timeout waiting for services
    docker-compose -f docker-compose.dev.yml logs
    pause
    exit /b 1
)

:: Check if backend is responding
curl -s http://localhost:8000/health >nul 2>&1
if !errorlevel! equ 0 (
    echo ✅ Backend is ready
    goto :services_ready
)

set /a counter+=1
timeout /t 2 /nobreak >nul
goto :wait_loop

:services_ready
:: Run database migrations
echo 📊 Running database migrations...
docker-compose -f docker-compose.dev.yml exec -T backend python -m alembic upgrade head
if !errorlevel! neq 0 (
    echo ⚠️ Migration failed, but continuing...
)

:: Test authentication
echo 🧪 Testing authentication...
powershell -ExecutionPolicy Bypass -File "test_auth_simple.ps1" 2>nul
if !errorlevel! equ 0 (
    echo ✅ Authentication test passed
) else (
    echo ⚠️ Authentication test failed, but services are running
)

echo.
echo 🎉 Docker setup completed!
echo.
echo 📝 Services running:
echo   - Frontend (Next.js): http://localhost:3000
echo   - Backend (FastAPI): http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo   - PostgreSQL: localhost:5432
echo   - Redis: localhost:6379
echo.
echo 🔧 Useful commands:
echo   - View logs: docker-compose -f docker-compose.dev.yml logs
echo   - Stop services: docker-compose -f docker-compose.dev.yml down
echo   - Restart services: docker-compose -f docker-compose.dev.yml restart
echo.
pause