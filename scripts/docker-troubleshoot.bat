@echo off
echo 🔧 Docker Troubleshooting - Location Intelligence App
echo.

echo 📋 System Information:
echo Docker Version:
docker --version 2>nul || echo ❌ Docker not found

echo.
echo Docker Compose Version:
docker-compose --version 2>nul || echo ❌ Docker Compose not found

echo.
echo 🔍 Docker Daemon Status:
docker info >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Docker daemon is running
) else (
    echo ❌ Docker daemon is not running
    echo.
    echo 💡 Solutions:
    echo 1. Start Docker Desktop
    echo 2. Wait for Docker to be fully ready ^(green icon^)
    echo 3. Run as Administrator if needed
    goto :end
)

echo.
echo 📊 Container Status:
docker-compose -f docker-compose.dev.yml ps 2>nul || echo ❌ No containers found

echo.
echo 🔍 Service Health Checks:
echo Testing Backend ^(port 8000^):
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Backend is responding
) else (
    echo ❌ Backend is not responding
)

echo Testing Frontend ^(port 3000^):
curl -s http://localhost:3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Frontend is responding
) else (
    echo ❌ Frontend is not responding
)

echo.
echo 📝 Recent Container Logs:
echo.
echo === Backend Logs ===
docker-compose -f docker-compose.dev.yml logs --tail=10 backend 2>nul || echo No backend logs

echo.
echo === Frontend Logs ===
docker-compose -f docker-compose.dev.yml logs --tail=10 frontend 2>nul || echo No frontend logs

echo.
echo === Database Logs ===
docker-compose -f docker-compose.dev.yml logs --tail=10 postgres 2>nul || echo No database logs

echo.
echo 🔧 Common Solutions:
echo 1. Restart Docker Desktop
echo 2. Run: docker system prune -f
echo 3. Run: docker-compose -f docker-compose.dev.yml down -v
echo 4. Run: docker-compose -f docker-compose.dev.yml up -d --build
echo 5. Check Windows Firewall settings
echo 6. Ensure WSL2 is properly configured

:end
echo.
pause