#!/usr/bin/env python3
"""
Test script untuk heatmap functionality dengan Redis cache.

Script ini menguji:
1. Koneksi Redis
2. Cache operations
3. Heatmap API dengan caching
4. Performance comparison (cached vs uncached)
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.services.heatmap import HeatmapService
from app.services.cache import cache_service
from app.models.geo import GeoHexFeature, HexScore
from fastapi.testclient import TestClient
from app.main import app


def test_redis_connection():
    """Test Redis connection and basic operations."""
    print("🔌 Testing Redis connection...")
    
    if not cache_service.is_available():
        print("❌ Redis is not available. Please start Redis first.")
        print("   Run: docker run -d --name location_intelligence_redis -p 6379:6379 redis:7-alpine")
        return False
    
    print("✅ Redis connection successful!")
    
    # Test basic cache operations
    print("🧪 Testing basic cache operations...")
    
    test_data = {"test": "data", "timestamp": time.time()}
    
    # Set cache
    success = cache_service.set_heatmap_data("test_city", "test_category", test_data, 1)
    if not success:
        print("❌ Failed to set cache data")
        return False
    
    print("✅ Cache set successful")
    
    # Get cache
    cached_data = cache_service.get_heatmap_data("test_city", "test_category")
    if cached_data != test_data:
        print("❌ Cache retrieval failed")
        return False
    
    print("✅ Cache retrieval successful")
    
    # Test cache info
    cache_info = cache_service.get_cache_info()
    print(f"📊 Cache info: {cache_info}")
    
    return True


def test_heatmap_caching():
    """Test heatmap data caching functionality."""
    print("\n🗺️  Testing heatmap caching...")
    
    db = SessionLocal()
    
    try:
        # Clear any existing cache
        cache_service.invalidate_heatmap_cache("surabaya", "coffee_shop")
        
        # First request (should generate fresh data)
        print("⏱️  First request (uncached)...")
        start_time = time.time()
        
        heatmap_data = HeatmapService.get_heatmap_data(
            db=db,
            city="surabaya",
            category="coffee_shop",
            limit=100
        )
        
        top_areas = HeatmapService.get_top_areas(
            db=db,
            city="surabaya",
            category="coffee_shop"
        )
        
        stats = HeatmapService.get_heatmap_statistics(
            db=db,
            city="surabaya",
            category="coffee_shop"
        )
        
        uncached_time = time.time() - start_time
        print(f"   Time: {uncached_time:.3f}s")
        print(f"   Hexagons: {len(heatmap_data)}")
        print(f"   Top areas: {len(top_areas)}")
        
        # Cache the data
        print("💾 Caching data...")
        cache_service.set_heatmap_data("surabaya", "coffee_shop", heatmap_data, 30)
        cache_service.set_top_areas("surabaya", "coffee_shop", top_areas, 30)
        cache_service.set_heatmap_stats("surabaya", "coffee_shop", stats, 60)
        
        # Second request (should use cache)
        print("⚡ Second request (cached)...")
        start_time = time.time()
        
        cached_heatmap = cache_service.get_heatmap_data("surabaya", "coffee_shop")
        cached_top_areas = cache_service.get_top_areas("surabaya", "coffee_shop")
        cached_stats = cache_service.get_heatmap_stats("surabaya", "coffee_shop")
        
        cached_time = time.time() - start_time
        print(f"   Time: {cached_time:.3f}s")
        print(f"   Hexagons: {len(cached_heatmap) if cached_heatmap else 0}")
        print(f"   Top areas: {len(cached_top_areas) if cached_top_areas else 0}")
        
        # Performance comparison
        if cached_time > 0:
            speedup = uncached_time / cached_time
            print(f"🚀 Cache speedup: {speedup:.1f}x faster")
        
        # Verify data integrity
        if (cached_heatmap and cached_top_areas and cached_stats and
            len(cached_heatmap) == len(heatmap_data) and
            len(cached_top_areas) == len(top_areas)):
            print("✅ Cache data integrity verified")
        else:
            print("❌ Cache data integrity check failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error during heatmap caching test: {str(e)}")
        return False
        
    finally:
        db.close()


def test_heatmap_api_with_cache():
    """Test heatmap API endpoint with caching."""
    print("\n🌐 Testing heatmap API with caching...")
    
    client = TestClient(app)
    
    try:
        # Clear cache first
        cache_service.invalidate_heatmap_cache("surabaya", "restaurant")
        
        # First API call (uncached)
        print("📡 First API call (uncached)...")
        start_time = time.time()
        
        response1 = client.get(
            "/api/v1/locations/heatmap",
            params={"city": "surabaya", "category": "restaurant", "limit": 50}
        )
        
        uncached_api_time = time.time() - start_time
        
        if response1.status_code != 200:
            print(f"❌ First API call failed: {response1.status_code}")
            return False
        
        data1 = response1.json()
        print(f"   Time: {uncached_api_time:.3f}s")
        print(f"   Status: {response1.status_code}")
        print(f"   Hexagons: {len(data1.get('hex_scores', []))}")
        
        # Second API call (should use cache)
        print("⚡ Second API call (cached)...")
        start_time = time.time()
        
        response2 = client.get(
            "/api/v1/locations/heatmap",
            params={"city": "surabaya", "category": "restaurant", "limit": 50}
        )
        
        cached_api_time = time.time() - start_time
        
        if response2.status_code != 200:
            print(f"❌ Second API call failed: {response2.status_code}")
            return False
        
        data2 = response2.json()
        print(f"   Time: {cached_api_time:.3f}s")
        print(f"   Status: {response2.status_code}")
        print(f"   Hexagons: {len(data2.get('hex_scores', []))}")
        
        # Performance comparison
        if cached_api_time > 0:
            api_speedup = uncached_api_time / cached_api_time
            print(f"🚀 API cache speedup: {api_speedup:.1f}x faster")
        
        # Verify response consistency
        if (len(data1.get('hex_scores', [])) == len(data2.get('hex_scores', [])) and
            len(data1.get('top_areas', [])) == len(data2.get('top_areas', []))):
            print("✅ API response consistency verified")
        else:
            print("❌ API response consistency check failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error during API caching test: {str(e)}")
        return False


def test_cache_invalidation():
    """Test cache invalidation functionality."""
    print("\n🗑️  Testing cache invalidation...")
    
    try:
        # Set some test cache data
        test_data = {"test": "invalidation"}
        cache_service.set_heatmap_data("surabaya", "laundry", test_data, 30)
        
        # Verify data is cached
        cached = cache_service.get_heatmap_data("surabaya", "laundry")
        if not cached:
            print("❌ Failed to set initial cache data")
            return False
        
        print("✅ Initial cache data set")
        
        # Invalidate cache
        success = cache_service.invalidate_heatmap_cache("surabaya", "laundry")
        if not success:
            print("❌ Cache invalidation failed")
            return False
        
        print("✅ Cache invalidation successful")
        
        # Verify data is no longer cached
        cached_after = cache_service.get_heatmap_data("surabaya", "laundry")
        if cached_after:
            print("❌ Cache data still exists after invalidation")
            return False
        
        print("✅ Cache invalidation verified")
        return True
        
    except Exception as e:
        print(f"❌ Error during cache invalidation test: {str(e)}")
        return False


def main():
    """Run all Redis and caching tests."""
    print("🧪 Testing Heatmap Functionality with Redis Cache")
    print("=" * 50)
    
    # Test Redis connection
    if not test_redis_connection():
        print("\n❌ Redis connection test failed. Exiting.")
        return False
    
    # Test heatmap caching
    if not test_heatmap_caching():
        print("\n❌ Heatmap caching test failed.")
        return False
    
    # Test API with caching
    if not test_heatmap_api_with_cache():
        print("\n❌ API caching test failed.")
        return False
    
    # Test cache invalidation
    if not test_cache_invalidation():
        print("\n❌ Cache invalidation test failed.")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 All Redis and caching tests passed successfully!")
    print("\n💡 Tips:")
    print("   - Monitor Redis with: docker exec -it location_intelligence_redis redis-cli monitor")
    print("   - Check cache keys: docker exec -it location_intelligence_redis redis-cli keys '*'")
    print("   - View cache info via API: GET /api/v1/admin/cache-info")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)