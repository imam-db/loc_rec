"""
Tests for monitoring, logging, and performance optimization features.
"""
import asyncio
import json
import time
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_tracking import ErrorCategory, ErrorSeverity, error_tracker, track_error
from app.core.logging import get_correlation_id, set_correlation_id
from app.core.monitoring import metrics, monitor_api_call, monitor_db_query
from app.services.analytics import AnalyticsService
from app.main import app


class TestStructuredLogging:
    """Test structured logging with correlation IDs."""
    
    def test_correlation_id_generation(self):
        """Test correlation ID generation and retrieval."""
        # Test initial state
        correlation_id = get_correlation_id()
        assert correlation_id is not None
        assert len(correlation_id) > 0
        
        # Test setting custom correlation ID
        custom_id = "test-correlation-123"
        set_correlation_id(custom_id)
        assert get_correlation_id() == custom_id
    
    @patch('app.core.logging.logging.getLogger')
    def test_request_logging(self, mock_get_logger):
        """Test request start and end logging."""
        from app.core.logging import log_request_start, log_request_end
        from fastapi import Request
        
        # Mock request object
        mock_request = MagicMock(spec=Request)
        mock_request.method = "GET"
        mock_request.url.path = "/api/v1/locations/score"
        mock_request.headers.get.return_value = "test-user-agent"
        mock_request.client.host = "127.0.0.1"
        
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        
        correlation_id = "test-correlation-123"
        
        # Test request start logging
        log_request_start(mock_request, correlation_id)
        mock_logger.info.assert_called_once()
        
        # Test request end logging
        log_request_end(mock_request, correlation_id, 150.5, 200)
        assert mock_logger.info.call_count == 2


class TestPerformanceMonitoring:
    """Test performance monitoring functionality."""
    
    @pytest.mark.asyncio
    async def test_api_call_monitoring(self):
        """Test API call performance monitoring."""
        # Clear existing metrics
        await metrics._api_metrics.clear()
        
        async with monitor_api_call("/test-endpoint", "GET"):
            await asyncio.sleep(0.01)  # Simulate some work
        
        # Check that metrics were recorded
        stats = await metrics.get_api_stats()
        assert "GET:/test-endpoint" in stats
        
        endpoint_stats = stats["GET:/test-endpoint"]
        assert endpoint_stats["total_requests"] == 1
        assert endpoint_stats["avg_response_time_ms"] > 0
    
    @pytest.mark.asyncio
    async def test_database_query_monitoring(self):
        """Test database query performance monitoring."""
        # Clear existing metrics
        await metrics._db_metrics.clear()
        
        async with monitor_db_query("SELECT"):
            await asyncio.sleep(0.005)  # Simulate query time
        
        # Check that metrics were recorded
        stats = await metrics.get_db_stats()
        assert "SELECT" in stats
        
        query_stats = stats["SELECT"]
        assert query_stats["total_queries"] == 1
        assert query_stats["avg_duration_ms"] > 0
        assert query_stats["success_rate"] == 1.0
    
    @pytest.mark.asyncio
    async def test_performance_metrics_aggregation(self):
        """Test performance metrics aggregation and statistics."""
        # Clear existing metrics
        await metrics._api_metrics.clear()
        
        # Record multiple API calls with different response times
        for i in range(10):
            await metrics.record_api_call("GET", "/test", i * 10, 200)
        
        stats = await metrics.get_api_stats()
        endpoint_stats = stats["GET:/test"]
        
        assert endpoint_stats["total_requests"] == 10
        assert endpoint_stats["min_response_time_ms"] == 0
        assert endpoint_stats["max_response_time_ms"] == 90
        assert endpoint_stats["avg_response_time_ms"] == 45.0


class TestHealthChecks:
    """Test health check endpoints."""
    
    def test_basic_health_check(self):
        """Test basic health check endpoint."""
        with TestClient(app) as client:
            response = client.get("/health")
            assert response.status_code == 200
            
            data = response.json()
            assert "status" in data
            assert "timestamp" in data
            assert "version" in data
    
    @pytest.mark.asyncio
    async def test_detailed_health_check(self):
        """Test detailed health check with dependencies."""
        with TestClient(app) as client:
            response = client.get("/api/v1/health/detailed")
            
            # Should return 200 even if some checks fail (degraded state)
            assert response.status_code in [200, 503]
            
            data = response.json()
            assert "status" in data
            assert "checks" in data
            
            # Check that all expected dependency checks are present
            expected_checks = ["database", "redis", "postgis", "data"]
            for check in expected_checks:
                assert check in data["checks"]
    
    def test_readiness_probe(self):
        """Test Kubernetes readiness probe."""
        with TestClient(app) as client:
            response = client.get("/api/v1/health/readiness")
            
            # Should return 200 if ready, 503 if not ready
            assert response.status_code in [200, 503]
            
            data = response.json()
            assert "status" in data
            assert "timestamp" in data
    
    def test_liveness_probe(self):
        """Test Kubernetes liveness probe."""
        with TestClient(app) as client:
            response = client.get("/api/v1/health/liveness")
            assert response.status_code == 200
            
            data = response.json()
            assert data["status"] == "alive"
            assert "uptime_seconds" in data


class TestErrorTracking:
    """Test error tracking and alerting functionality."""
    
    @pytest.mark.asyncio
    async def test_error_tracking_basic(self):
        """Test basic error tracking functionality."""
        test_error = ValueError("Test error message")
        
        error_id = await track_error(
            test_error,
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.VALIDATION,
            context={"test_context": "test_value"}
        )
        
        assert error_id is not None
        assert error_id.startswith("error_")
        
        # Check that error was stored in recent errors
        recent_errors = list(error_tracker.recent_errors)
        assert len(recent_errors) > 0
        
        latest_error = recent_errors[-1]
        assert latest_error["error_type"] == "ValueError"
        assert latest_error["error_message"] == "Test error message"
        assert latest_error["severity"] == "medium"
        assert latest_error["category"] == "validation"
    
    @pytest.mark.asyncio
    async def test_error_alert_thresholds(self):
        """Test error alerting based on thresholds."""
        # Clear error counts
        error_tracker.error_counts.clear()
        
        test_error = RuntimeError("Critical system error")
        
        # Track a critical error (should trigger immediate alert)
        with patch.object(error_tracker, '_trigger_alert') as mock_trigger_alert:
            await track_error(
                test_error,
                severity=ErrorSeverity.CRITICAL,
                category=ErrorCategory.SYSTEM
            )
            
            # Critical errors should trigger immediate alert
            mock_trigger_alert.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_error_summary_generation(self):
        """Test error summary generation."""
        # Track some test errors
        for i in range(5):
            await track_error(
                ValueError(f"Test error {i}"),
                severity=ErrorSeverity.LOW,
                category=ErrorCategory.VALIDATION
            )
        
        summary = await error_tracker.get_error_summary(hours=1)
        
        assert "total_errors" in summary
        assert "severity_breakdown" in summary
        assert "recent_errors" in summary
        assert summary["total_errors"] >= 5


class TestAnalyticsService:
    """Test analytics service functionality."""
    
    @pytest.mark.asyncio
    async def test_api_usage_tracking(self, db_session: AsyncSession):
        """Test API usage tracking."""
        analytics = AnalyticsService(db_session)
        
        await analytics.track_api_usage(
            user_id="test-user-123",
            endpoint="/api/v1/locations/score",
            method="GET",
            lat=-7.282,
            lon=112.797,
            category="coffee_shop",
            response_time_ms=150,
            success=True
        )
        
        # Verify the usage was tracked
        # Note: This would require actual database interaction in a real test
        # For now, we just verify the method doesn't raise an exception
    
    @pytest.mark.asyncio
    async def test_usage_analytics_calculation(self, db_session: AsyncSession):
        """Test usage analytics calculation."""
        analytics = AnalyticsService(db_session)
        
        # This would require mock data in the database
        # For now, test that the method returns the expected structure
        result = await analytics.get_usage_analytics()
        
        expected_keys = [
            "period", "summary", "endpoints", "users", 
            "geographic", "temporal", "business_categories"
        ]
        
        for key in expected_keys:
            assert key in result
    
    @pytest.mark.asyncio
    async def test_real_time_metrics(self):
        """Test real-time metrics from Redis cache."""
        analytics = AnalyticsService(None)  # No DB needed for this test
        
        metrics = await analytics.get_real_time_metrics()
        
        assert "timestamp" in metrics
        # Other assertions would depend on Redis being available


class TestMiddlewareIntegration:
    """Test middleware integration with monitoring."""
    
    def test_logging_middleware_integration(self):
        """Test that logging middleware adds correlation IDs."""
        with TestClient(app) as client:
            response = client.get("/health")
            
            # Check that correlation ID is in response headers
            assert "x-correlation-id" in response.headers
            correlation_id = response.headers["x-correlation-id"]
            assert len(correlation_id) > 0
    
    def test_performance_monitoring_integration(self):
        """Test that performance monitoring works with real requests."""
        with TestClient(app) as client:
            # Make a request that should be monitored
            response = client.get("/api/v1/health/performance")
            
            # Should return performance data
            assert response.status_code == 200
            data = response.json()
            assert "performance_data" in data


class TestSystemPerformance:
    """Test system performance monitoring."""
    
    @pytest.mark.asyncio
    async def test_performance_summary_generation(self):
        """Test comprehensive performance summary generation."""
        from app.core.monitoring import get_system_performance_summary
        
        # Record some test metrics
        await metrics.record_api_call("GET", "/test", 100, 200)
        await metrics.record_db_query("SELECT", 50, True)
        await metrics.record_cache_operation("GET", True, 5)
        
        summary = await get_system_performance_summary()
        
        assert "timestamp" in summary
        assert "api_performance" in summary
        assert "database_performance" in summary
        assert "cache_performance" in summary
        assert "summary" in summary
    
    def test_slow_request_detection(self):
        """Test detection of slow requests."""
        with TestClient(app) as client:
            # This would require a slow endpoint to test properly
            # For now, just verify the monitoring endpoint works
            response = client.get("/api/v1/health/performance")
            assert response.status_code == 200


@pytest.mark.integration
class TestMonitoringIntegration:
    """Integration tests for monitoring features."""
    
    def test_end_to_end_monitoring(self):
        """Test end-to-end monitoring flow."""
        with TestClient(app) as client:
            # Make a request that exercises multiple monitoring components
            response = client.get("/api/v1/locations/score", params={
                "lat": -7.282,
                "lon": 112.797,
                "category": "coffee_shop"
            })
            
            # Should have correlation ID
            assert "x-correlation-id" in response.headers
            
            # Should be monitored (check performance endpoint)
            perf_response = client.get("/api/v1/health/performance")
            assert perf_response.status_code == 200
    
    def test_error_handling_with_monitoring(self):
        """Test error handling integration with monitoring."""
        with TestClient(app) as client:
            # Make a request that should cause an error
            response = client.get("/api/v1/locations/score", params={
                "lat": 200,  # Invalid latitude
                "lon": 300,  # Invalid longitude
                "category": "coffee_shop"
            })
            
            # Should return error but still have monitoring headers
            assert response.status_code == 422
            assert "x-correlation-id" in response.headers
    
    def test_health_check_comprehensive(self):
        """Test comprehensive health check functionality."""
        with TestClient(app) as client:
            # Test all health check endpoints
            endpoints = [
                "/health",
                "/api/v1/health/detailed",
                "/api/v1/health/performance",
                "/api/v1/health/readiness",
                "/api/v1/health/liveness",
                "/api/v1/health/dependencies"
            ]
            
            for endpoint in endpoints:
                response = client.get(endpoint)
                # Should return 200 or 503 (degraded/not ready)
                assert response.status_code in [200, 503]
                
                data = response.json()
                assert "status" in data
                assert "timestamp" in data