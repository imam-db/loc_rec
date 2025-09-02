@echo off
echo 🚀 Starting Docker Desktop - Location Intelligence App
echo.

echo 🔍 Checking if Docker Desktop is already running...
docker info >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Docker Desktop is already running
    goto :docker_ready
)

echo 🔄 Starting Docker Desktop...
start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"

echo ⏳ Waiting for Docker Desktop to start...
set /a counter=0
:wait_loop
if %counter% geq 120 (
    echo ❌ Timeout waiting for Docker Desktop to start
    echo Please start Docker Desktop manually and wait for it to be ready
    pause
    exit /b 1
)

docker info >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Docker Desktop is ready!
    goto :docker_ready
)

set /a counter+=1
timeout /t 5 /nobreak >nul
echo Still waiting... (%counter%/120)
goto :wait_loop

:docker_ready
echo.
echo 🎉 Docker Desktop is ready!
echo You can now run the setup script:
echo   .\scripts\docker-setup-robust.bat
echo.
pause