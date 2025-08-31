@echo off
REM Script untuk menjalankan Redis dengan Docker untuk development (Windows)

echo 🚀 Starting Redis for Location Intelligence API...

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not running. Please start Docker first.
    exit /b 1
)

REM Stop existing Redis container if running
for /f %%i in ('docker ps -q -f name=location_intelligence_redis 2^>nul') do (
    echo 🛑 Stopping existing Redis container...
    docker stop location_intelligence_redis
)

REM Remove existing container if exists
for /f %%i in ('docker ps -aq -f name=location_intelligence_redis 2^>nul') do (
    echo 🗑️  Removing existing Redis container...
    docker rm location_intelligence_redis
)

REM Start Redis container
echo 🔄 Starting new Redis container...
docker run -d ^
  --name location_intelligence_redis ^
  -p 6379:6379 ^
  -v redis_data:/data ^
  --health-cmd="redis-cli ping" ^
  --health-interval=10s ^
  --health-timeout=5s ^
  --health-retries=5 ^
  redis:7-alpine

REM Wait for Redis to be ready
echo ⏳ Waiting for Redis to be ready...
set timeout=30
set counter=0

:wait_loop
if %counter% geq %timeout% goto timeout_reached

docker exec location_intelligence_redis redis-cli ping >nul 2>&1
if errorlevel 0 (
    echo ✅ Redis is ready!
    goto redis_ready
)

echo    Waiting... (%counter%/%timeout%)
timeout /t 1 /nobreak >nul
set /a counter+=1
goto wait_loop

:timeout_reached
echo ❌ Redis failed to start within %timeout% seconds
docker logs location_intelligence_redis
exit /b 1

:redis_ready
REM Test Redis connection
echo 🧪 Testing Redis connection...
docker exec location_intelligence_redis redis-cli ping | findstr "PONG" >nul
if errorlevel 1 (
    echo ❌ Redis connection test failed!
    exit /b 1
)
echo ✅ Redis connection test successful!

REM Show Redis info
echo 📊 Redis Information:
echo    Container: location_intelligence_redis
echo    Port: 6379
echo    URL: redis://localhost:6379/0

REM Show useful commands
echo.
echo 🔧 Useful commands:
echo    Connect to Redis CLI: docker exec -it location_intelligence_redis redis-cli
echo    View logs: docker logs location_intelligence_redis
echo    Stop Redis: docker stop location_intelligence_redis
echo    Remove Redis: docker rm location_intelligence_redis

echo.
echo 🎉 Redis is now running and ready for the Location Intelligence API!
pause