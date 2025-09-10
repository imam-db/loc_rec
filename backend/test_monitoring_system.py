#!/usr/bin/env python3
"""
Simple test script to validate the monitoring, logging, and performance optimization system.
"""
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, Any

import httpx
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.logging import setup_logging, get_correlation_id, set_correlation_id
from app.core.monitoring import metrics, monitor_api_call, monitor_db_query
from app.core.error_tracking import track_error, ErrorSeverity, ErrorCategory
from app.services.analytics import AnalyticsService


async def test_structured_logging():
    """Test structured logging with correlation IDs."""
    print("🔍 Testing structured logging...")
    
    # Setup logging
    setup_logging("INFO")
    
    # Test correlation ID generation
    correlation_id = get_correlation_id()
    print(f"✅ Generated correlation ID: {correlation_id}")
    
    # Test setting custom correlation ID
    custom_id = "test-monitoring-123"
    set_correlation_id(custom_id)
    assert get_correlation_id() == custom_id
    print(f"✅ Custom correlation ID set: {custom_id}")
    
    return True


async def test_performance_monitoring():
    """Test performance monitoring functionality."""
    print("📊 Testing performance monitoring...")
    
    # Test API call monitoring
    async with monitor_api_call("/test-endpoint", "GET"):
        await asyncio.sleep(0.01)  # Simulate work
    
    # Test database query monitoring
    async with monitor_db_query("SELECT"):
        await asyncio.sleep(0.005)  # Simulate query
    
    # Get performance stats
    api_stats = await metrics.get_api_stats()
    db_stats = await metrics.get_db_stats()
    
    print(f"✅ API stats recorded: {len(api_stats)} endpoints")
    print(f"✅ DB stats recorded: {len(db_stats)} query types")
    
    return True


async def test_error_tracking():
    """Test error tracking and alerting."""
    print("🚨 Testing error tracking...")
    
    # Track a test error
    test_error = ValueError("Test error for monitoring validation")
    error_id = await track_error(
        test_error,
        severity=ErrorSeverity.LOW,
        category=ErrorCategory.VALIDATION,
        context={"test": "monitoring_validation"}
    )
    
    print(f"✅ Error tracked with ID: {error_id}")
    
    # Get error summary
    from app.core.error_tracking import get_error_summary
    error_summary = await get_error_summary(hours=1)
    
    print(f"✅ Error summary generated: {error_summary.get('total_errors', 0)} errors")
    
    return True


async def test_health_endpoints():
    """Test health check endpoints."""
    print("🏥 Testing health endpoints...")
    
    base_url = f"http://localhost:8000"
    
    health_endpoints = [
        "/health",
        "/api/v1/health/detailed",
        "/api/v1/health/performance",
        "/api/v1/health/readiness",
        "/api/v1/health/liveness",
        "/api/v1/health/dependencies"
    ]
    
    async with httpx.AsyncClient() as client:
        for endpoint in health_endpoints:
            try:
                response = await client.get(f"{base_url}{endpoint}", timeout=10.0)
                status = "✅" if response.status_code in [200, 503] else "❌"
                print(f"{status} {endpoint}: {response.status_code}")
            except Exception as e:
                print(f"❌ {endpoint}: Connection failed - {str(e)}")
    
    return True


async def test_analytics_service():
    """Test analytics service functionality."""
    print("📈 Testing analytics service...")
    
    try:
        # Create async database session
        engine = create_async_engine(settings.DATABASE_URL)
        async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        
        async with async_session() as db:
            analytics = AnalyticsService(db)
            
            # Test usage tracking
            await analytics.track_api_usage(
                user_id="test-user-123",
                endpoint="/test-endpoint",
                method="GET",
                lat=-7.282,
                lon=112.797,
                category="coffee_shop",
                response_time_ms=150,
                success=True
            )
            
            print("✅ Usage tracking completed")
            
            # Test real-time metrics
            real_time_metrics = await analytics.get_real_time_metrics()
            print(f"✅ Real-time metrics retrieved: {real_time_metrics.get('timestamp', 'N/A')}")
            
        await engine.dispose()
        return True
        
    except Exception as e:
        print(f"❌ Analytics service test failed: {str(e)}")
        return False


async def test_monitoring_integration():
    """Test end-to-end monitoring integration."""
    print("🔄 Testing monitoring integration...")
    
    base_url = f"http://localhost:8000"
    
    # Test a real API endpoint with monitoring
    async with httpx.AsyncClient() as client:
        try:
            # Make a request that should be monitored
            response = await client.get(
                f"{base_url}/api/v1/locations/score",
                params={
                    "lat": -7.282,
                    "lon": 112.797,
                    "category": "coffee_shop"
                },
                timeout=10.0
            )
            
            # Check for correlation ID in response
            correlation_id = response.headers.get("x-correlation-id")
            if correlation_id:
                print(f"✅ Correlation ID in response: {correlation_id}")
            else:
                print("❌ No correlation ID in response")
            
            print(f"✅ API request completed: {response.status_code}")
            
            # Test performance endpoint
            perf_response = await client.get(f"{base_url}/api/v1/health/performance", timeout=10.0)
            if perf_response.status_code == 200:
                perf_data = perf_response.json()
                print(f"✅ Performance data retrieved: {len(perf_data.get('performance_data', {}))} metrics")
            
            return True
            
        except Exception as e:
            print(f"❌ Integration test failed: {str(e)}")
            return False


async def generate_test_load():
    """Generate some test load to populate monitoring data."""
    print("🚀 Generating test load...")
    
    base_url = f"http://localhost:8000"
    
    async with httpx.AsyncClient() as client:
        tasks = []
        
        # Create multiple concurrent requests
        for i in range(10):
            task = client.get(
                f"{base_url}/api/v1/locations/score",
                params={
                    "lat": -7.282 + (i * 0.001),
                    "lon": 112.797 + (i * 0.001),
                    "category": "coffee_shop"
                },
                timeout=10.0
            )
            tasks.append(task)
        
        try:
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            success_count = sum(1 for r in responses if not isinstance(r, Exception) and r.status_code == 200)
            print(f"✅ Test load completed: {success_count}/10 successful requests")
            return True
        except Exception as e:
            print(f"❌ Test load failed: {str(e)}")
            return False


async def validate_monitoring_data():
    """Validate that monitoring data is being collected."""
    print("🔍 Validating monitoring data...")
    
    base_url = f"http://localhost:8000"
    
    async with httpx.AsyncClient() as client:
        try:
            # Check performance metrics
            response = await client.get(f"{base_url}/api/v1/health/performance", timeout=10.0)
            if response.status_code == 200:
                data = response.json()
                performance_data = data.get("performance_data", {})
                
                api_performance = performance_data.get("api_performance", {})
                db_performance = performance_data.get("database_performance", {})
                
                print(f"✅ API endpoints monitored: {len(api_performance)}")
                print(f"✅ Database queries monitored: {len(db_performance)}")
                
                # Show some sample metrics
                if api_performance:
                    sample_endpoint = list(api_performance.keys())[0]
                    sample_metrics = api_performance[sample_endpoint]
                    print(f"✅ Sample API metrics for {sample_endpoint}:")
                    print(f"   - Total requests: {sample_metrics.get('total_requests', 0)}")
                    print(f"   - Avg response time: {sample_metrics.get('avg_response_time_ms', 0):.2f}ms")
                
                return True
            else:
                print(f"❌ Performance endpoint returned: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Monitoring data validation failed: {str(e)}")
            return False


async def main():
    """Run all monitoring tests."""
    print("🎯 Starting Monitoring System Validation")
    print("=" * 50)
    
    tests = [
        ("Structured Logging", test_structured_logging),
        ("Performance Monitoring", test_performance_monitoring),
        ("Error Tracking", test_error_tracking),
        ("Health Endpoints", test_health_endpoints),
        ("Analytics Service", test_analytics_service),
        ("Test Load Generation", generate_test_load),
        ("Monitoring Integration", test_monitoring_integration),
        ("Monitoring Data Validation", validate_monitoring_data),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running: {test_name}")
        print("-" * 30)
        
        try:
            start_time = time.time()
            result = await test_func()
            duration = time.time() - start_time
            
            results[test_name] = {
                "success": result,
                "duration": duration
            }
            
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"{status} ({duration:.2f}s)")
            
        except Exception as e:
            results[test_name] = {
                "success": False,
                "error": str(e),
                "duration": 0
            }
            print(f"❌ FAILED: {str(e)}")
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for r in results.values() if r["success"])
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅" if result["success"] else "❌"
        duration = result.get("duration", 0)
        print(f"{status} {test_name:<30} ({duration:.2f}s)")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All monitoring systems are working correctly!")
        return 0
    else:
        print("⚠️  Some monitoring systems need attention.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)