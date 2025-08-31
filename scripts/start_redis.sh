#!/bin/bash

# Script untuk menjalankan Redis dengan Docker untuk development

set -e

echo "🚀 Starting Redis for Location Intelligence API..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Stop existing Redis container if running
if docker ps -q -f name=location_intelligence_redis > /dev/null; then
    echo "🛑 Stopping existing Redis container..."
    docker stop location_intelligence_redis
fi

# Remove existing container if exists
if docker ps -aq -f name=location_intelligence_redis > /dev/null; then
    echo "🗑️  Removing existing Redis container..."
    docker rm location_intelligence_redis
fi

# Start Redis container
echo "🔄 Starting new Redis container..."
docker run -d \
  --name location_intelligence_redis \
  -p 6379:6379 \
  -v redis_data:/data \
  --health-cmd="redis-cli ping" \
  --health-interval=10s \
  --health-timeout=5s \
  --health-retries=5 \
  redis:7-alpine

# Wait for Redis to be ready
echo "⏳ Waiting for Redis to be ready..."
timeout=30
counter=0

while [ $counter -lt $timeout ]; do
    if docker exec location_intelligence_redis redis-cli ping > /dev/null 2>&1; then
        echo "✅ Redis is ready!"
        break
    fi
    
    echo "   Waiting... ($counter/$timeout)"
    sleep 1
    counter=$((counter + 1))
done

if [ $counter -eq $timeout ]; then
    echo "❌ Redis failed to start within $timeout seconds"
    docker logs location_intelligence_redis
    exit 1
fi

# Test Redis connection
echo "🧪 Testing Redis connection..."
if docker exec location_intelligence_redis redis-cli ping | grep -q "PONG"; then
    echo "✅ Redis connection test successful!"
else
    echo "❌ Redis connection test failed!"
    exit 1
fi

# Show Redis info
echo "📊 Redis Information:"
echo "   Container: location_intelligence_redis"
echo "   Port: 6379"
echo "   URL: redis://localhost:6379/0"

# Show useful commands
echo ""
echo "🔧 Useful commands:"
echo "   Connect to Redis CLI: docker exec -it location_intelligence_redis redis-cli"
echo "   View logs: docker logs location_intelligence_redis"
echo "   Stop Redis: docker stop location_intelligence_redis"
echo "   Remove Redis: docker rm location_intelligence_redis"

echo ""
echo "🎉 Redis is now running and ready for the Location Intelligence API!"