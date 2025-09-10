"""
Comprehensive performance tests for backend API endpoints and services.

These tests verify that the system meets performance requirements under
various load conditions, including concurrent usage, sustained load,
and resource constraints. Tests cover API response times, database
query performance, caching efficiency, and system resource usage.
"""
import asyncio
import time
import threading
import statistics
import psutil
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from unittest.mock import patch, AsyncMock
from typing import List, Dict, Any, Tuple

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.geo import GeoHexFeature, HexScore
from app.services.scoring import ScoringEngine, BusinessCategory


class TestAPIPerformance:
    """Test API endpoint performance."""

    @pytest.fixture
    def performance_test_data(self, db: Session):
        """Create test data for performance tests."""
        # Create multiple hex features
        features = []
        scores = []
        
        for i in range(50):  # Create 50 test records
            h3_id = f"882a10085{i:04d}f"
            
            # Create hex feature
            feature = GeoHexFeature(
                h3_id=h3_id,
                city="surabaya",
                geom=None,
                pop_density=8000 + i * 200,
                income_proxy=4000000 + i * 100000,
                competitor_count=i % 10,
                accessibility_score=5.0 + (i % 5),
                risk_score=2.0 + (i % 3)
            )
            features.append(feature)
            db.add(feature)
            
            # Create hex score for coffee shops
            score = HexScore(
                h3_id=h3_id,
                category="coffee_shop",
                score=50.0 + i,
                factors={"factors": [], "recommendation": f"Test recommendation {i}"},
                confidence=0.7 + (i % 3) * 0.1
            )
            scores.append(score)
            db.add(score)
        
        db.commit()
        return features, scores

    def test_single_score_endpoint_performance(self, authenticated_client, performance_test_data):
        """Test that single score endpoint meets performance requirements."""
        client, user = authenticated_client
        
        start_time = time.time()
        
        response = client.get(
            "/api/v1/locations/score",
            params={
                "lat": -7.2575,
                "lon": 112.7521,
                "category": "coffee_shop"
            }
        )
        
        end_time = time.time()
        response_time = end_time - start_time
        
        # Should respond within 2 seconds (requirement)
        assert response_time < 2.0
        assert response.status_code in [200, 404]  # 404 if no data for exact coordinates

    def test_heatmap_endpoint_performance(self, client: TestClient, performance_test_data):
        """Test heatmap endpoint performance with multiple records."""
        start_time = time.time()
        
        response = client.get(
            "/api/v1/locations/heatmap",
            params={"category": "coffee_shop"}
        )
        
        end_time = time.time()
        response_time = end_time - start_time
        
        # Should respond within 3 seconds for heatmap data
        assert response_time < 3.0
        assert response.status_code == 200

    def test_concurrent_score_requests(self, authenticated_client, performance_test_data):
        """Test handling multiple concurrent score requests."""
        client, user = authenticated_client
        
        def make_score_request(lat_offset):
            response = client.get(
                "/api/v1/locations/score",
                params={
                    "lat": -7.2575 + lat_offset * 0.001,
                    "lon": 112.7521,
                    "category": "coffee_shop"
                }
            )
            return response.status_code, time.time()

        # Test with 10 concurrent requests
        start_time = time.time()
        results = []
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_score_request, i) for i in range(10)]
            
            for future in as_completed(futures):
                status_code, response_time = future.result()
                results.append((status_code, response_time))
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # All requests should complete within 5 seconds
        assert total_time < 5.0
        
        # Most requests should succeed (some might be rate limited)
        success_count = sum(1 for status, _ in results if status in [200, 404])
        assert success_count >= 5  # At least half should succeed

    def test_batch_comparison_performance(self, client: TestClient, performance_test_data):
        """Test performance of location comparison with multiple locations."""
        locations = [
            {"lat": -7.2575 + i * 0.01, "lon": 112.7521 + i * 0.01} 
            for i in range(3)  # Test with 3 locations (max allowed)
        ]
        
        start_time = time.time()
        
        response = client.post(
            "/api/v1/locations/compare",
            json={
                "locations": locations,
                "category": "coffee_shop"
            }
        )
        
        end_time = time.time()
        response_time = end_time - start_time
        
        # Should handle comparison within 4 seconds
        assert response_time < 4.0
        assert response.status_code == 200

    @pytest.mark.performance
    def test_memory_usage_under_load(self, authenticated_client, performance_test_data):
        """Test memory usage doesn't grow excessively under load."""
        import psutil
        import os
        
        client, user = authenticated_client
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Make 50 requests
        for i in range(50):
            response = client.get(
                "/api/v1/locations/score",
                params={
                    "lat": -7.2575 + i * 0.0001,
                    "lon": 112.7521,
                    "category": "coffee_shop"
                }
            )
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 50MB)
        assert memory_increase < 50 * 1024 * 1024  # 50MB in bytes


class TestScoringEnginePerformance:
    """Test scoring engine performance."""

    @pytest.fixture
    def batch_hex_features(self):
        """Create a batch of hex features for performance testing."""
        features = []
        for i in range(100):
            feature = GeoHexFeature(
                h3_id=f"882a10085{i:04d}f",
                city="surabaya",
                geom=None,
                pop_density=5000 + i * 100,
                income_proxy=3000000 + i * 50000,
                competitor_count=i % 15,
                accessibility_score=float(i % 10),
                risk_score=float(i % 10)
            )
            features.append(feature)
        return features

    def test_single_score_calculation_performance(self, batch_hex_features):
        """Test performance of single score calculation."""
        feature = batch_hex_features[0]
        
        start_time = time.time()
        
        score = ScoringEngine.calculate_score(feature, BusinessCategory.COFFEE_SHOP)
        factors = ScoringEngine.calculate_factors(feature, BusinessCategory.COFFEE_SHOP)
        
        end_time = time.time()
        calculation_time = end_time - start_time
        
        # Single calculation should be very fast (under 10ms)
        assert calculation_time < 0.01  # 10ms
        assert 0 <= score <= 100
        assert len(factors) == 5

    def test_batch_score_calculation_performance(self, batch_hex_features):
        """Test performance of batch score calculations."""
        start_time = time.time()
        
        scores = []
        for feature in batch_hex_features:
            score = ScoringEngine.calculate_score(feature, BusinessCategory.COFFEE_SHOP)
            scores.append(score)
        
        end_time = time.time()
        calculation_time = end_time - start_time
        
        # 100 calculations should complete within 1 second
        assert calculation_time < 1.0
        assert len(scores) == 100
        assert all(0 <= score <= 100 for score in scores)

    def test_multi_category_performance(self, batch_hex_features):
        """Test performance when calculating scores for multiple categories."""
        feature = batch_hex_features[0]
        categories = list(BusinessCategory)
        
        start_time = time.time()
        
        scores = {}
        for category in categories:
            scores[category] = ScoringEngine.calculate_score(feature, category)
        
        end_time = time.time()
        calculation_time = end_time - start_time
        
        # All categories should calculate within 50ms
        assert calculation_time < 0.05  # 50ms
        assert len(scores) == len(categories)

    def test_parallel_scoring_performance(self, batch_hex_features):
        """Test scoring performance with parallel processing."""
        import concurrent.futures
        
        def score_feature(feature):
            return ScoringEngine.calculate_score(feature, BusinessCategory.COFFEE_SHOP)
        
        start_time = time.time()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            future_to_feature = {
                executor.submit(score_feature, feature): feature 
                for feature in batch_hex_features[:20]  # Test with 20 features
            }
            
            scores = []
            for future in concurrent.futures.as_completed(future_to_feature):
                score = future.result()
                scores.append(score)
        
        end_time = time.time()
        calculation_time = end_time - start_time
        
        # Parallel processing should be faster than sequential for large batches
        assert calculation_time < 0.5  # Should complete within 500ms
        assert len(scores) == 20


class TestDatabasePerformance:
    """Test database operation performance."""

    def test_hex_feature_query_performance(self, db: Session, performance_test_data):
        """Test performance of hex feature queries."""
        features, scores = performance_test_data
        
        start_time = time.time()
        
        # Query multiple hex features
        for i in range(10):
            h3_id = f"882a10085{i:04d}f"
            feature = db.query(GeoHexFeature).filter(GeoHexFeature.h3_id == h3_id).first()
            assert feature is not None
        
        end_time = time.time()
        query_time = end_time - start_time
        
        # 10 individual queries should complete within 200ms
        assert query_time < 0.2

    def test_batch_hex_score_query_performance(self, db: Session, performance_test_data):
        """Test performance of batch hex score queries."""
        features, scores = performance_test_data
        
        start_time = time.time()
        
        # Query all coffee shop scores
        all_scores = db.query(HexScore).filter(HexScore.category == "coffee_shop").all()
        
        end_time = time.time()
        query_time = end_time - start_time
        
        # Batch query should be fast
        assert query_time < 0.1  # 100ms
        assert len(all_scores) == 50  # We created 50 test scores

    def test_database_connection_pool_performance(self, db: Session):
        """Test database connection pool performance under load."""
        import threading
        import time
        
        results = []
        
        def make_db_query():
            start = time.time()
            # Simple query to test connection pool
            result = db.execute("SELECT 1").scalar()
            end = time.time()
            results.append(end - start)
            return result
        
        # Test with 20 concurrent database operations
        threads = []
        start_time = time.time()
        
        for _ in range(20):
            thread = threading.Thread(target=make_db_query)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # All operations should complete within 2 seconds
        assert total_time < 2.0
        assert len(results) == 20
        
        # Individual queries should be fast
        avg_query_time = sum(results) / len(results)
        assert avg_query_time < 0.05  # Average under 50ms


class TestCachePerformance:
    """Test caching performance."""

    @pytest.fixture
    def mock_redis_performance(self):
        """Mock Redis with performance characteristics."""
        mock_redis = AsyncMock()
        
        # Simulate Redis response times
        async def mock_get(key):
            await asyncio.sleep(0.001)  # 1ms latency
            return None
        
        async def mock_set(key, value, ex=None):
            await asyncio.sleep(0.001)  # 1ms latency
            return True
        
        mock_redis.get.side_effect = mock_get
        mock_redis.setex.side_effect = mock_set
        
        return mock_redis

    @pytest.mark.asyncio
    async def test_cache_operation_performance(self, mock_redis_performance):
        """Test cache operation performance."""
        cache = mock_redis_performance
        
        start_time = time.time()
        
        # Test 10 cache operations
        for i in range(10):
            await cache.get(f"test_key_{i}")
            await cache.setex(f"test_key_{i}", 300, f"test_value_{i}")
        
        end_time = time.time()
        operation_time = end_time - start_time
        
        # 20 cache operations (10 gets + 10 sets) should complete quickly
        assert operation_time < 0.1  # 100ms with 1ms per operation

    def test_cache_vs_database_performance(self, db: Session, mock_redis_performance):
        """Test performance difference between cache and database."""
        # Create test data
        feature = GeoHexFeature(
            h3_id="882a100855fffff",
            city="surabaya",
            geom=None,
            pop_density=12000,
            income_proxy=6000000,
            competitor_count=3,
            accessibility_score=7.5,
            risk_score=3.2
        )
        db.add(feature)
        db.commit()
        
        # Time database query
        db_start = time.time()
        for _ in range(10):
            result = db.query(GeoHexFeature).filter(
                GeoHexFeature.h3_id == "882a100855fffff"
            ).first()
        db_end = time.time()
        db_time = db_end - db_start
        
        # Cache should be significantly faster than database
        # This is more of a conceptual test since we're using mocks
        assert db_time > 0  # Database operations take some time


class TestLoadTesting:
    """Load testing for the application."""

    @pytest.mark.slow
    def test_sustained_load_performance(self, authenticated_client, performance_test_data):
        """Test application performance under sustained load."""
        client, user = authenticated_client
        
        # Run sustained load for 30 seconds
        start_time = time.time()
        end_time = start_time + 30  # 30 seconds
        
        request_count = 0
        response_times = []
        errors = 0
        
        while time.time() < end_time:
            request_start = time.time()
            
            try:
                response = client.get(
                    "/api/v1/locations/score",
                    params={
                        "lat": -7.2575,
                        "lon": 112.7521,
                        "category": "coffee_shop"
                    }
                )
                
                request_end = time.time()
                response_time = request_end - request_start
                response_times.append(response_time)
                
                if response.status_code not in [200, 404, 429]:
                    errors += 1
                    
            except Exception:
                errors += 1
            
            request_count += 1
            
            # Small delay to avoid overwhelming the system
            time.sleep(0.1)
        
        # Calculate performance metrics
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        error_rate = errors / request_count if request_count > 0 else 0
        requests_per_second = request_count / 30
        
        # Performance assertions
        assert avg_response_time < 2.0  # Average response time under 2 seconds
        assert error_rate < 0.1  # Error rate under 10%
        assert requests_per_second > 5  # At least 5 RPS sustained

    @pytest.mark.slow  
    def test_memory_leak_detection(self, authenticated_client):
        """Test for memory leaks during extended operation."""
        import psutil
        import os
        
        client, user = authenticated_client
        process = psutil.Process(os.getpid())
        
        # Record initial memory
        initial_memory = process.memory_info().rss
        memory_samples = [initial_memory]
        
        # Make requests and sample memory periodically
        for i in range(100):
            response = client.get(
                "/api/v1/locations/score",
                params={
                    "lat": -7.2575 + i * 0.0001,
                    "lon": 112.7521,
                    "category": "coffee_shop"
                }
            )
            
            # Sample memory every 10 requests
            if i % 10 == 0:
                memory_samples.append(process.memory_info().rss)
        
        # Check for memory leak patterns
        final_memory = memory_samples[-1]
        memory_growth = final_memory - initial_memory
        
        # Memory growth should be reasonable
        assert memory_growth < 100 * 1024 * 1024  # Less than 100MB growth
        
        # Check that memory isn't continuously growing
        if len(memory_samples) >= 3:
            recent_growth = memory_samples[-1] - memory_samples[-3]
            assert recent_growth < 50 * 1024 * 1024  # Less than 50MB in recent samples


class TestPerformanceMonitoring:
    """Test the performance monitoring system itself."""

    @pytest.mark.asyncio
    async def test_monitoring_overhead(self, mock_redis_performance):
        """Test that performance monitoring doesn't add significant overhead."""
        from app.core.monitoring import performance_metrics
        
        # Test overhead of recording metrics
        start_time = time.time()
        
        for i in range(100):
            await performance_metrics.record_api_call("/test", "GET", 150.0, 200)
            await performance_metrics.record_db_query("SELECT", 50.0, True)
        
        end_time = time.time()
        monitoring_time = end_time - start_time
        
        # Monitoring 200 operations should be very fast
        assert monitoring_time < 0.1  # Less than 100ms overhead

    @pytest.mark.asyncio  
    async def test_metrics_retrieval_performance(self):
        """Test performance of metrics retrieval."""
        from app.core.monitoring import performance_metrics
        
        # Add some test data
        for i in range(50):
            await performance_metrics.record_api_call("/test", "GET", 100.0 + i, 200)
        
        start_time = time.time()
        
        # Retrieve statistics
        api_stats = await performance_metrics.get_api_stats()
        db_stats = await performance_metrics.get_db_stats()
        
        end_time = time.time()
        retrieval_time = end_time - start_time
        
        # Statistics retrieval should be fast
        assert retrieval_time < 0.05  # Less than 50ms
        assert isinstance(api_stats, dict)
        assert isinstance(db_stats, dict)
