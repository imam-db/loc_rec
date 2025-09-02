@echo off
echo 🚀 Quick Start - Location Intelligence App with Docker

echo.
echo 🛑 Stopping any existing containers...
docker-compose -f docker-compose.dev.yml down

echo.
echo 🐳 Starting fresh containers...
docker-compose -f docker-compose.dev.yml up -d --build

echo.
echo ⏳ Waiting for services to start (30 seconds)...
timeout /t 30 /nobreak >nul

echo.
echo 📊 Running database migrations...
docker-compose -f docker-compose.dev.yml exec backend python -m alembic upgrade head

echo.
echo 🧪 Testing authentication...
docker-compose -f docker-compose.dev.yml exec backend python test_auth_docker.py

echo.
echo 🎉 Setup completed!
echo.
echo 📝 Services are now running:
echo   - Frontend: http://localhost:3000
echo   - Backend API: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo.
echo 🔧 Useful commands:
echo   - View all logs: docker-compose -f docker-compose.dev.yml logs -f
echo   - View backend logs: docker-compose -f docker-compose.dev.yml logs -f backend
echo   - Stop all: docker-compose -f docker-compose.dev.yml down
echo   - Restart: docker-compose -f docker-compose.dev.yml restart
echo.
pause