#!/usr/bin/env python3
"""
Comprehensive test execution script for the Location Intelligence backend.

This script provides easy execution of the comprehensive test suite with
proper environment setup, dependency checking, and result reporting.
"""

import os
import sys
import subprocess
import time
from pathlib import Path


def setup_environment():
    """Set up the test environment."""
    print("🔧 Setting up test environment...")
    
    # Set environment variables for testing
    os.environ['TESTING'] = 'true'
    os.environ['DATABASE_URL'] = 'sqlite:///./test.db'
    os.environ['SECRET_KEY'] = 'test-secret-key-for-comprehensive-testing'
    os.environ['JWT_SECRET_KEY'] = 'test-jwt-secret-key-for-comprehensive-testing'
    os.environ['REDIS_URL'] = 'redis://localhost:6379/1'
    os.environ['ENABLE_RATE_LIMITING'] = 'false'
    os.environ['LOG_LEVEL'] = 'WARNING'
    
    print("✅ Environment configured for testing")


def check_dependencies():
    """Check if all required dependencies are installed."""
    print("📦 Checking dependencies...")
    
    required_packages = [
        'pytest',
        'pytest-asyncio', 
        'pytest-cov',
        'fastapi',
        'sqlalchemy',
        'geoalchemy2',
        'redis',
        'psutil'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("💡 Install missing packages with: pip install -r requirements-dev.txt")
        return False
    
    print("✅ All dependencies are installed")
    return True


def run_comprehensive_tests():
    """Run the comprehensive test suite."""
    print("🚀 Starting comprehensive test suite...")
    print("=" * 80)
    
    # Test execution order for optimal feedback
    test_phases = [
        {
            "name": "Smoke Tests",
            "description": "Quick validation of core functionality",
            "command": ["python", "-m", "pytest", "-v", "--tb=short", "-k", 
                       "test_root_endpoint or test_location_score_endpoint_success", 
                       "tests/", "--maxfail=1"],
            "timeout": 30
        },
        {
            "name": "Unit Tests",
            "description": "Individual component testing",
            "command": ["python", "-m", "pytest", "-v", "--tb=short", 
                       "--cov=app.services.scoring", "--cov=app.models",
                       "-m", "unit or scoring", "tests/test_scoring.py", "tests/test_models.py"],
            "timeout": 120
        },
        {
            "name": "Integration Tests", 
            "description": "API and database integration testing",
            "command": ["python", "-m", "pytest", "-v", "--tb=short",
                       "--cov=app.api", "--cov=app.services",
                       "-m", "integration or api", "tests/test_api_integration.py", 
                       "tests/test_scoring_integration.py"],
            "timeout": 180
        },
        {
            "name": "Database Tests",
            "description": "Migration and data integrity testing", 
            "command": ["python", "-m", "pytest", "-v", "--tb=short",
                       "-m", "database or migration", "tests/test_database_migrations.py"],
            "timeout": 120
        },
        {
            "name": "Performance Tests",
            "description": "Performance and load testing",
            "command": ["python", "-m", "pytest", "-v", "--tb=short",
                       "-m", "performance and not slow", "tests/test_performance.py"],
            "timeout": 180
        }
    ]
    
    results = []
    total_start_time = time.time()
    
    for phase in test_phases:
        print(f"\n📋 {phase['name']}: {phase['description']}")
        print("-" * 60)
        
        start_time = time.time()
        
        try:
            result = subprocess.run(
                phase["command"],
                timeout=phase["timeout"],
                capture_output=True,
                text=True
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            success = result.returncode == 0
            
            if success:
                print(f"✅ {phase['name']} PASSED ({duration:.1f}s)")
            else:
                print(f"❌ {phase['name']} FAILED ({duration:.1f}s)")
                print("Error output:")
                print(result.stderr[:500])  # First 500 chars of error
                if len(result.stderr) > 500:
                    print("... (truncated)")
            
            results.append({
                "name": phase["name"],
                "success": success,
                "duration": duration,
                "stdout": result.stdout,
                "stderr": result.stderr
            })
            
        except subprocess.TimeoutExpired:
            print(f"⏰ {phase['name']} TIMED OUT after {phase['timeout']}s")
            results.append({
                "name": phase["name"],
                "success": False,
                "duration": phase["timeout"],
                "stdout": "",
                "stderr": f"Test timed out after {phase['timeout']} seconds"
            })
        
        except Exception as e:
            print(f"💥 {phase['name']} ERROR: {str(e)}")
            results.append({
                "name": phase["name"],
                "success": False,
                "duration": 0,
                "stdout": "",
                "stderr": str(e)
            })
    
    total_end_time = time.time()
    total_duration = total_end_time - total_start_time
    
    # Generate final report
    print("\n" + "=" * 80)
    print("📊 COMPREHENSIVE TEST SUITE RESULTS")
    print("=" * 80)
    
    successful_phases = sum(1 for r in results if r["success"])
    total_phases = len(results)
    
    print(f"Total Duration: {total_duration:.1f} seconds")
    print(f"Test Phases: {successful_phases}/{total_phases} passed")
    print()
    
    for result in results:
        status = "✅ PASSED" if result["success"] else "❌ FAILED"
        print(f"{status} {result['name']} ({result['duration']:.1f}s)")
    
    print()
    
    if successful_phases == total_phases:
        print("🎉 ALL TESTS PASSED! The system is ready for deployment.")
        print("💡 Consider running load tests with: python tests/test_runner.py load")
        return True
    else:
        print("⚠️  SOME TESTS FAILED. Please review the errors above.")
        print("🔧 Fix failing tests before deploying to production.")
        print("💡 Run individual test phases for detailed debugging:")
        print("   python tests/test_runner.py unit")
        print("   python tests/test_runner.py integration") 
        print("   python tests/test_runner.py performance")
        return False


def generate_coverage_report():
    """Generate a comprehensive coverage report."""
    print("\n📈 Generating coverage report...")
    
    try:
        # Run tests with coverage
        subprocess.run([
            "python", "-m", "pytest",
            "--cov=app",
            "--cov-report=html:htmlcov",
            "--cov-report=xml:coverage.xml",
            "--cov-report=term-missing",
            "--cov-fail-under=80",
            "tests/"
        ], check=True, capture_output=True)
        
        print("✅ Coverage report generated:")
        print("   📄 HTML report: htmlcov/index.html")
        print("   📄 XML report: coverage.xml")
        
    except subprocess.CalledProcessError:
        print("❌ Failed to generate coverage report")


def cleanup_test_artifacts():
    """Clean up test artifacts and temporary files."""
    print("\n🧹 Cleaning up test artifacts...")
    
    cleanup_files = [
        "test.db",
        "test.db-journal", 
        "test.db-wal",
        "test.db-shm",
        ".coverage"
    ]
    
    cleanup_dirs = [
        "__pycache__",
        ".pytest_cache",
        "htmlcov"
    ]
    
    for file in cleanup_files:
        if os.path.exists(file):
            try:
                os.remove(file)
                print(f"   🗑️  Removed {file}")
            except OSError:
                pass
    
    import shutil
    for dir_name in cleanup_dirs:
        if os.path.exists(dir_name):
            try:
                shutil.rmtree(dir_name)
                print(f"   🗑️  Removed {dir_name}/")
            except OSError:
                pass


def main():
    """Main execution function."""
    print("🧪 Location Intelligence Backend - Comprehensive Test Suite")
    print("=" * 80)
    
    # Setup
    setup_environment()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Run tests
    success = run_comprehensive_tests()
    
    # Generate coverage report
    generate_coverage_report()
    
    # Cleanup
    cleanup_test_artifacts()
    
    print("\n" + "=" * 80)
    if success:
        print("🎯 Test execution completed successfully!")
        print("💡 Next steps:")
        print("   - Review coverage report in htmlcov/index.html")
        print("   - Run load tests if needed: python tests/test_runner.py load")
        print("   - Deploy to staging environment")
    else:
        print("⚠️  Test execution completed with failures!")
        print("💡 Next steps:")
        print("   - Review failed test output above")
        print("   - Fix failing tests")
        print("   - Re-run tests before deployment")
    
    print("=" * 80)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()