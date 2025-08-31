# Redis Setup untuk Location Intelligence API

## Overview

Redis digunakan sebagai cache layer untuk meningkatkan performa API heatmap. Data yang di-cache meliputi:
- Heatmap data (TTL: 30 menit)
- Top areas data (TTL: 30 menit)  
- Statistics data (TTL: 60 menit)

## Setup dengan Docker (Recommended)

### 1. Menggunakan Docker Compose (Full Stack)

Jalankan seluruh stack termasuk PostgreSQL, Redis, dan aplikasi:

```bash
# Start semua services
docker-compose -f docker-compose.dev.yml up -d

# Check status
docker-compose -f docker-compose.dev.yml ps

# View logs
docker-compose -f docker-compose.dev.yml logs redis
```

### 2. Redis Standalone dengan Docker

Jika hanya ingin menjalankan Redis saja:

```bash
# Pull dan jalankan Redis
docker run -d \
  --name location_intelligence_redis \
  -p 6379:6379 \
  -v redis_data:/data \
  redis:7-alpine

# Check status
docker ps | grep redis

# Connect ke Redis CLI
docker exec -it location_intelligence_redis redis-cli

# Test Redis
docker exec -it location_intelligence_redis redis-cli ping
```

### 3. Redis dengan Persistent Storage

```bash
# Jalankan dengan volume untuk persistent data
docker run -d \
  --name location_intelligence_redis \
  -p 6379:6379 \
  -v $(pwd)/redis-data:/data \
  redis:7-alpine redis-server --appendonly yes

# Backup data
docker exec location_intelligence_redis redis-cli BGSAVE
```

## Setup Manual (Alternative)

### Windows

1. Download Redis dari https://github.com/microsoftarchive/redis/releases
2. Extract dan jalankan `redis-server.exe`
3. Default port: 6379

### Linux/macOS

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server

# macOS dengan Homebrew
brew install redis
brew services start redis

# CentOS/RHEL
sudo yum install redis
sudo systemctl start redis
```

## Konfigurasi Environment

Update file `.env` di backend:

```env
# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Untuk Docker Compose
REDIS_URL=redis://redis:6379/0
```

## Testing Redis Connection

### 1. Test dengan Script Python

```bash
cd backend
python -c "
from app.services.cache import cache_service
print('Redis available:', cache_service.is_available())
if cache_service.is_available():
    print('Cache info:', cache_service.get_cache_info())
"
```

### 2. Test dengan Redis CLI

```bash
# Connect ke Redis
redis-cli

# Test basic commands
127.0.0.1:6379> ping
PONG
127.0.0.1:6379> set test "hello"
OK
127.0.0.1:6379> get test
"hello"
127.0.0.1:6379> del test
(integer) 1
```

### 3. Test Heatmap Caching

```bash
cd backend
python scripts/test_heatmap_functionality.py
```

Output yang diharapkan:
```
Testing heatmap functionality...
Found 400 hex features in database
Found 2000 existing hex scores
...
Testing cache functionality...
Cache available: True
Cache set result: True
Cache retrieval successful: True
✅ Heatmap functionality test completed successfully!
```

## Monitoring Redis

### 1. Redis CLI Monitoring

```bash
# Monitor semua commands
redis-cli monitor

# Check memory usage
redis-cli info memory

# Check connected clients
redis-cli info clients

# List all keys
redis-cli keys "*"
```

### 2. Application Cache Info

```bash
# Via API endpoint (requires admin access)
curl -H "Authorization: Bearer <admin_token>" \
  http://localhost:8000/api/v1/admin/cache-info
```

### 3. Docker Monitoring

```bash
# Check Redis container stats
docker stats location_intelligence_redis

# View Redis logs
docker logs location_intelligence_redis

# Check Redis health
docker exec location_intelligence_redis redis-cli ping
```

## Cache Management

### 1. Clear Cache via API

```bash
# Clear all cache
curl -X DELETE -H "Authorization: Bearer <admin_token>" \
  http://localhost:8000/api/v1/admin/cache

# Clear specific city
curl -X DELETE -H "Authorization: Bearer <admin_token>" \
  "http://localhost:8000/api/v1/admin/cache?city=surabaya"

# Clear specific category
curl -X DELETE -H "Authorization: Bearer <admin_token>" \
  "http://localhost:8000/api/v1/admin/cache?city=surabaya&category=coffee_shop"
```

### 2. Manual Cache Operations

```bash
# Via Redis CLI
redis-cli flushdb  # Clear current database
redis-cli flushall # Clear all databases

# Via Python script
python -c "
from app.services.cache import cache_service
cache_service.invalidate_heatmap_cache('surabaya')
print('Cache cleared for surabaya')
"
```

## Performance Tuning

### 1. Redis Configuration

Buat file `redis.conf`:

```conf
# Memory management
maxmemory 256mb
maxmemory-policy allkeys-lru

# Persistence
save 900 1
save 300 10
save 60 10000

# Network
tcp-keepalive 300
timeout 0

# Logging
loglevel notice
```

Jalankan dengan config:
```bash
docker run -d \
  --name location_intelligence_redis \
  -p 6379:6379 \
  -v $(pwd)/redis.conf:/usr/local/etc/redis/redis.conf \
  redis:7-alpine redis-server /usr/local/etc/redis/redis.conf
```

### 2. Connection Pooling

Redis connection sudah dikonfigurasi dengan connection pooling di `CacheService`:

```python
# app/services/cache.py
self.redis_client = redis.from_url(
    settings.REDIS_URL,
    decode_responses=False,
    socket_connect_timeout=5,
    socket_timeout=5,
    retry_on_timeout=True
)
```

## Troubleshooting

### 1. Connection Issues

```bash
# Check if Redis is running
docker ps | grep redis
# atau
redis-cli ping

# Check port availability
netstat -an | grep 6379
# atau
telnet localhost 6379
```

### 2. Memory Issues

```bash
# Check Redis memory usage
redis-cli info memory

# Check cache keys
redis-cli keys "heatmap:*" | wc -l
redis-cli keys "top_areas:*" | wc -l
```

### 3. Performance Issues

```bash
# Monitor slow queries
redis-cli --latency
redis-cli --latency-history

# Check hit rate
redis-cli info stats | grep keyspace
```

### 4. Application Logs

```bash
# Check application logs for Redis errors
docker logs location_intelligence_backend | grep -i redis

# Check specific cache operations
docker logs location_intelligence_backend | grep -i "cache"
```

## Production Considerations

### 1. Security

```conf
# redis.conf
requirepass your_strong_password
bind 127.0.0.1
protected-mode yes
```

### 2. Backup

```bash
# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker exec location_intelligence_redis redis-cli BGSAVE
docker cp location_intelligence_redis:/data/dump.rdb ./backups/redis_backup_$DATE.rdb
```

### 3. Monitoring

- Setup Redis monitoring dengan tools seperti RedisInsight
- Configure alerts untuk memory usage dan connection count
- Monitor cache hit rates dan performance metrics

### 4. High Availability

Untuk production, pertimbangkan:
- Redis Sentinel untuk failover
- Redis Cluster untuk horizontal scaling
- Load balancing untuk multiple Redis instances