@echo off
echo 🔧 Troubleshooting Docker Setup...

echo.
echo 📋 Checking Docker status...
docker --version
docker-compose --version

echo.
echo 🔍 Checking running containers...
docker-compose -f docker-compose.dev.yml ps

echo.
echo 📊 Checking container logs...
echo --- PostgreSQL Logs ---
docker-compose -f docker-compose.dev.yml logs postgres --tail=10

echo.
echo --- Redis Logs ---
docker-compose -f docker-compose.dev.yml logs redis --tail=10

echo.
echo --- Backend Logs ---
docker-compose -f docker-compose.dev.yml logs backend --tail=20

echo.
echo 🧪 Testing PostgreSQL connection...
docker-compose -f docker-compose.dev.yml exec postgres pg_isready -U postgres

echo.
echo 🧪 Testing Redis connection...
docker-compose -f docker-compose.dev.yml exec redis redis-cli ping

echo.
echo 🔍 Checking PostgreSQL database...
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence -c "\l"

echo.
echo 🔍 Checking database tables...
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence -c "\dt"

echo.
echo 🔍 Checking PostGIS extension...
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence -c "SELECT PostGIS_Version();"

echo.
echo 🧪 Testing backend health endpoint...
timeout /t 2 /nobreak >nul
curl -s http://localhost:8000/health || echo ❌ Backend not responding

echo.
echo 🧪 Testing backend API docs...
curl -s http://localhost:8000/docs || echo ❌ API docs not accessible

echo.
echo 📊 Checking network connectivity...
docker network ls | findstr location

echo.
echo 🔧 Common fixes:
echo   1. Restart containers: docker-compose -f docker-compose.dev.yml restart
echo   2. Rebuild containers: docker-compose -f docker-compose.dev.yml up --build
echo   3. Clean restart: docker-compose -f docker-compose.dev.yml down && docker-compose -f docker-compose.dev.yml up -d
echo   4. Check .env files exist in backend/ and frontend/
echo   5. Make sure ports 3000, 8000, 5432, 6379 are not used by other apps

echo.
pause