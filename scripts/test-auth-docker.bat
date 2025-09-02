@echo off
echo 🧪 Testing Authentication with Docker Setup...

echo.
echo 📋 Checking if containers are running...
docker-compose -f docker-compose.dev.yml ps

echo.
echo 🔍 Testing backend health endpoint...
curl -s http://localhost:8000/health
if %errorlevel% neq 0 (
    echo ❌ Backend is not responding
    echo Please make sure containers are running: docker-compose -f docker-compose.dev.yml up -d
    pause
    exit /b 1
)

echo.
echo ✅ Backend is responding

echo.
echo 🧪 Testing user registration...
curl -X POST http://localhost:8000/api/v1/auth/register ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test@example.com\",\"password\":\"TestPassword123!\",\"full_name\":\"Test User\",\"phone\":\"+6281234567890\",\"company\":\"Test Company\",\"business_type\":\"restaurant\"}"

echo.
echo.
echo 🧪 Testing user login...
curl -X POST http://localhost:8000/api/v1/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test@example.com\",\"password\":\"TestPassword123!\"}"

echo.
echo.
echo 🔍 Checking database tables...
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence -c "\dt"

echo.
echo 🔍 Checking users in database...
docker-compose -f docker-compose.dev.yml exec postgres psql -U postgres -d location_intelligence -c "SELECT id, email, full_name, is_active, subscription_tier FROM users;"

echo.
echo 🧪 Testing Redis connection...
docker-compose -f docker-compose.dev.yml exec redis redis-cli ping

echo.
echo 📊 Checking backend logs for any errors...
docker-compose -f docker-compose.dev.yml logs backend --tail=20

echo.
echo 🎉 Authentication test completed!
pause