@echo off
echo 🔧 Fixing Docker Issues - Location Intelligence App
echo.

echo 🛑 Stopping all containers...
docker-compose -f docker-compose.dev.yml down 2>nul

echo 🧹 Cleaning Docker system...
docker system prune -f 2>nul

echo 📋 Checking Docker status...
docker --version
echo.

echo 🔄 Restarting Docker Desktop...
echo Please restart Docker Desktop manually and wait for it to be ready.
echo Then run this script again to continue setup.
echo.

echo 📝 Docker troubleshooting tips:
echo 1. Close Docker Desktop completely
echo 2. Restart Docker Desktop as Administrator
echo 3. Wait for Docker to be fully ready (green icon)
echo 4. Run this script again
echo.

pause