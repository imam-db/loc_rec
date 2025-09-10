#!/usr/bin/env python3
"""
Simple standalone test for monitoring components that doesn't require the full app to be running.
"""
import asyncio
import json
import time
import sys
import os
from datetime import datetime

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_logging_components():
    """Test logging components without database dependencies."""
    print("🔍 Testing logging components...")
    
    try:
        from app.core.logging import setup_logging, get_correlation_id, set_correlation_id
        
        # Setup logging
        setup_logging("INFO")
        print("✅ Logging setup successful")
        
        # Test correlation ID
        correlation_id = get_correlation_id()
        print(f"✅ Generated correlation ID: {correlation_id}")
        
        # Test custom correlation ID
        custom_id = "test-123"
        set_correlation_id(custom_id)
        assert get_correlation_id() == custom_id
        print(f"✅ Custom correlation ID works: {custom_id}")
        
        return True
        
    except Exception as e:
        print(f"❌ Logging test failed: {str(e)}")
        return False


async def test_monitoring_components():
    """Test monitoring components without database dependencies."""
    print("📊 Testing monitoring components...")
    
    try:
        from app.core.monitoring import metrics, monitor_api_call, monitor_db_query
        
        # Test API monitoring
        async with monitor_api_call("/test-endpoint", "GET"):
            await asyncio.sleep(0.01)
        
        print("✅ API monitoring works")
        
        # Test DB monitoring
        async with monitor_db_query("SELECT"):
            await asyncio.sleep(0.005)
        
        print("✅ Database monitoring works")
        
        # Get stats
        api_stats = await metrics.get_api_stats()
        db_stats = await metrics.get_db_stats()
        
        print(f"✅ Collected API stats: {len(api_stats)} endpoints")
        print(f"✅ Collected DB stats: {len(db_stats)} query types")
        
        return True
        
    except Exception as e:
        print(f"❌ Monitoring test failed: {str(e)}")
        return False


async def test_error_tracking():
    """Test error tracking components."""
    print("🚨 Testing error tracking...")
    
    try:
        from app.core.error_tracking import track_error, ErrorSeverity, ErrorCategory
        
        # Track a test error
        test_error = ValueError("Test error for validation")
        error_id = await track_error(
            test_error,
            severity=ErrorSeverity.LOW,
            category=ErrorCategory.VALIDATION,
            context={"test": "validation"}
        )
        
        print(f"✅ Error tracked with ID: {error_id}")
        
        # Get error summary
        from app.core.error_tracking import get_error_summary
        error_summary = await get_error_summary(hours=1)
        
        print(f"✅ Error summary generated: {error_summary.get('total_errors', 0)} errors")
        
        return True
        
    except Exception as e:
        print(f"❌ Error tracking test failed: {str(e)}")
        return False


def test_imports():
    """Test that all monitoring modules can be imported."""
    print("📦 Testing module imports...")
    
    modules_to_test = [
        "app.core.logging",
        "app.core.monitoring", 
        "app.core.error_tracking",
        "app.middleware.logging",
        "app.services.analytics",
        "app.api.v1.endpoints.health"
    ]
    
    success_count = 0
    
    for module_name in modules_to_test:
        try:
            __import__(module_name)
            print(f"✅ {module_name}")
            success_count += 1
        except Exception as e:
            print(f"❌ {module_name}: {str(e)}")
    
    print(f"✅ Successfully imported {success_count}/{len(modules_to_test)} modules")
    return success_count == len(modules_to_test)


def test_configuration():
    """Test configuration loading."""
    print("⚙️  Testing configuration...")
    
    try:
        from app.core.config import settings
        
        # Check that settings can be loaded
        print(f"✅ Project name: {settings.PROJECT_NAME}")
        print(f"✅ Environment: {getattr(settings, 'ENVIRONMENT', 'development')}")
        print(f"✅ API version: {settings.API_V1_STR}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {str(e)}")
        return False


async def test_health_schemas():
    """Test health check schemas."""
    print("🏥 Testing health schemas...")
    
    try:
        from app.schemas.location import HealthCheckResponse, DetailedHealthResponse
        
        # Test basic health response
        health_response = HealthCheckResponse(
            status="healthy",
            timestamp=datetime.utcnow(),
            version="1.0.0"
        )
        
        print(f"✅ Basic health response: {health_response.status}")
        
        return True
        
    except Exception as e:
        print(f"❌ Health schemas test failed: {str(e)}")
        return False


async def main():
    """Run all standalone monitoring tests."""
    print("🎯 Monitoring System - Standalone Tests")
    print("=" * 50)
    print("Note: These tests don't require the full app or database to be running")
    print()
    
    tests = [
        ("Module Imports", lambda: test_imports()),
        ("Configuration", lambda: test_configuration()),
        ("Logging Components", test_logging_components),
        ("Monitoring Components", test_monitoring_components),
        ("Error Tracking", test_error_tracking),
        ("Health Schemas", test_health_schemas),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"🧪 Running: {test_name}")
        print("-" * 30)
        
        try:
            start_time = time.time()
            
            # Handle both sync and async functions
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
                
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
        
        print()
    
    # Summary
    print("=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for r in results.values() if r["success"])
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅" if result["success"] else "❌"
        duration = result.get("duration", 0)
        print(f"{status} {test_name:<25} ({duration:.2f}s)")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All monitoring components are working correctly!")
        print("\nNext steps:")
        print("1. Start the backend server: uvicorn app.main:app --reload")
        print("2. Run the full monitoring test: python test_monitoring_system.py")
        return 0
    else:
        print("⚠️  Some monitoring components need attention.")
        print("\nCheck the error messages above and fix any import or configuration issues.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)