#!/bin/bash

echo "🚀 Setting up Location Intelligence App with Docker..."

# Check if Docker is installed
echo ""
echo "📋 Checking Docker installation..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    echo "Please install Docker and make sure it's running"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed"
    echo "Please install Docker Compose"
    exit 1
fi

echo "✅ Docker is installed and running"

# Stop existing containers
echo ""
echo "🛑 Stopping any existing containers..."
docker-compose -f docker-compose.dev.yml down

# Optional cleanup
echo ""
read -p "🧹 Do you want to clean up old data? This will delete all database data (y/N): " cleanup
if [[ $cleanup =~ ^[Yy]$ ]]; then
    docker-compose -f docker-compose.dev.yml down -v
    docker system prune -f
    echo "✅ Cleanup completed"
fi

# Create backend .env file
echo ""
echo "🔧 Creating backend .env file..."
if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo "DATABASE_URL=postgresql://postgres:postgres@postgres:5432/location_intelligence" >> backend/.env
    echo "REDIS_URL=redis://redis:6379/0" >> backend/.env
    echo "✅ Backend .env file created"
else
    echo "⚠️  Backend .env file already exists"
fi

# Create frontend .env.local file
echo ""
echo "🔧 Creating frontend .env.local file..."
if [ ! -f "frontend/.env.local" ]; then
    echo "NEXT_PUBLIC_API_BASE_URL=http://localhost:8000" > frontend/.env.local
    echo "✅ Frontend .env.local file created"
else
    echo "⚠️  Frontend .env.local file already exists"
fi

# Build and start containers
echo ""
echo "🐳 Building and starting Docker containers..."
docker-compose -f docker-compose.dev.yml up --build -d

# Wait for services
echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service health..."
docker-compose -f docker-compose.dev.yml ps

# Run migrations
echo ""
echo "📊 Running database migrations..."
docker-compose -f docker-compose.dev.yml exec backend python -m alembic upgrade head

# Test database connection
echo ""
echo "🧪 Testing database connection..."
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

# Test Redis connection
echo ""
echo "🧪 Testing Redis connection..."
docker-compose -f docker-compose.dev.yml exec redis redis-cli ping

echo ""
echo "🎉 Setup completed!"
echo ""
echo "📝 Services are running on:"
echo "  - Frontend: http://localhost:3000"
echo "  - Backend API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - PostgreSQL: localhost:5432"
echo "  - Redis: localhost:6379"
echo ""
echo "🔧 Useful commands:"
echo "  - View logs: docker-compose -f docker-compose.dev.yml logs -f"
echo "  - Stop services: docker-compose -f docker-compose.dev.yml down"
echo "  - Restart services: docker-compose -f docker-compose.dev.yml restart"
echo "  - Access backend shell: docker-compose -f docker-compose.dev.yml exec backend bash"
echo ""