@echo off
echo 🚀 Setting up Location Intelligence App...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed. Please install Docker first.
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

REM Create environment files from examples
echo 📝 Creating environment files...

if not exist "frontend\.env.local" (
    copy "frontend\.env.example" "frontend\.env.local" >nul
    echo ✅ Created frontend/.env.local
)

if not exist "backend\.env" (
    copy "backend\.env.example" "backend\.env" >nul
    echo ✅ Created backend/.env
)

REM Build and start the development environment
echo 🐳 Building and starting Docker containers...
docker-compose -f docker-compose.dev.yml up --build -d

REM Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 10 /nobreak >nul

echo ✅ Setup complete!
echo.
echo 🌐 Access your applications:
echo    Frontend: http://localhost:3000
echo    Backend API: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo.
echo 📚 Next steps:
echo    1. Run database migrations: cd backend ^&^& alembic upgrade head
echo    2. Generate dummy data: python scripts/generate_dummy_data.py
echo    3. Start developing!