"""
Comprehensive test runner for the backend test suite.

This script provides different test execution modes and comprehensive
reporting for the backend test suite, including unit tests, integration
tests, performance tests, and database migration tests.
"""

import sys
import os
import subprocess
import argparse
import time
from pathlib import Path
from typing import List, Dict, Any, Optional

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))


class TestRunner:
    """Comprehensive test runner with multiple execution modes."""
    
    def __init__(self):
        self.backend_dir = Path(__file__).parent.parent
        self.test_dir = self.backend_dir / "tests"
        
    def run_unit_tests(self, verbose: bool = False) -> Dict[str, Any]:
        """Run unit tests for scoring algorithm and business logic."""
        print("🧪 Running Unit Tests...")
        
        unit_test_files = [
            "test_scoring.py",
            "test_models.py",
        ]
        
        cmd = [
            "python", "-m", "pytest",
            "--tb=short",
            "--cov=app.services.scoring",
            "--cov=app.models",
            "--cov-report=term-missing",
            "-v" if verbose else "-q",
            "--durations=10",
            "-m", "unit or not slow"
        ]
        
        for test_file in unit_test_files:
            cmd.append(str(self.test_dir / test_file))
        
        return self._run_pytest_command(cmd, "Unit Tests")
    
    def run_integration_tests(self, verbose: bool = False) -> Dict[str, Any]:
        """Run integration tests for API endpoints and database interactions."""
        print("🔗 Running Integration Tests...")
        
        integration_test_files = [
            "test_api_integration.py",
            "test_scoring_integration.py",
            "test_api_endpoints.py",
        ]
        
        cmd = [
            "python", "-m", "pytest",
            "--tb=short",
            "--cov=app.api",
            "--cov=app.services",
            "--cov-report=term-missing",
            "-v" if verbose else "-q",
            "--durations=10",
            "-m", "integration or api or not slow"
        ]
        
        for test_file in integration_test_files:
            if (self.test_dir / test_file).exists():
                cmd.append(str(self.test_dir / test_file))
        
        return self._run_pytest_command(cmd, "Integration Tests")
    
    def run_performance_tests(self, verbose: bool = False) -> Dict[str, Any]:
        """Run performance tests for concurrent usage and load testing."""
        print("⚡ Running Performance Tests...")
        
        cmd = [
            "python", "-m", "pytest",
            "--tb=short",
            "-v" if verbose else "-q",
            "--durations=20",
            "-m", "performance",
            str(self.test_dir / "test_performance.py")
        ]
        
        return self._run_pytest_command(cmd, "Performance Tests")
    
    def run_database_tests(self, verbose: bool = False) -> Dict[str, Any]:
        """Run database migration and data integrity tests."""
        print("🗄️ Running Database Tests...")
        
        cmd = [
            "python", "-m", "pytest",
            "--tb=short",
            "-v" if verbose else "-q",
            "--durations=10",
            "-m", "database or not slow",
            str(self.test_dir / "test_database_migrations.py")
        ]
        
        return self._run_pytest_command(cmd, "Database Tests")
    
    def run_all_tests(self, verbose: bool = False, include_slow: bool = False) -> Dict[str, Any]:
        """Run all tests in the comprehensive test suite."""
        print("🚀 Running Complete Test Suite...")
        
        cmd = [
            "python", "-m", "pytest",
            "--tb=short",
            "--cov=app",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov",
            "--cov-report=xml:coverage.xml",
            "--cov-fail-under=80",
            "-v" if verbose else "-q",
            "--durations=20",
            "--maxfail=10"
        ]
        
        if not include_slow:
            cmd.extend(["-m", "not slow"])
        
        cmd.append(str(self.test_dir))
        
        return self._run_pytest_command(cmd, "Complete Test Suite")
    
    def run_smoke_tests(self, verbose: bool = False) -> Dict[str, Any]:
        """Run smoke tests for basic functionality verification."""
        print("💨 Running Smoke Tests...")
        
        # Run a subset of critical tests quickly
        cmd = [
            "python", "-m", "pytest",
            "--tb=short",
            "-v" if verbose else "-q",
            "--maxfail=3",
            "-k", "test_location_score_endpoint_success or test_scoring_with_real_geo_hex_feature or test_root_endpoint",
            str(self.test_dir)
        ]
        
        return self._run_pytest_command(cmd, "Smoke Tests")
    
    def run_security_tests(self, verbose: bool = False) -> Dict[str, Any]:
        """Run security-focused tests."""
        print("🔒 Running Security Tests...")
        
        cmd = [
            "python", "-m", "pytest",
            "--tb=short",
            "-v" if verbose else "-q",
            "-m", "security or auth",
            str(self.test_dir)
        ]
        
        return self._run_pytest_command(cmd, "Security Tests")
    
    def run_load_tests(self, verbose: bool = False) -> Dict[str, Any]:
        """Run load tests for system performance under stress."""
        print("📈 Running Load Tests...")
        
        cmd = [
            "python", "-m", "pytest",
            "--tb=short",
            "-v" if verbose else "-q",
            "-m", "slow and performance",
            "--durations=0",
            str(self.test_dir / "test_performance.py")
        ]
        
        return self._run_pytest_command(cmd, "Load Tests")
    
    def _run_pytest_command(self, cmd: List[str], test_type: str) -> Dict[str, Any]:
        """Execute pytest command and return results."""
        start_time = time.time()
        
        try:
            # Change to backend directory for proper imports
            result = subprocess.run(
                cmd,
                cwd=self.backend_dir,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            success = result.returncode == 0
            
            return {
                "test_type": test_type,
                "success": success,
                "duration": duration,
                "return_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "command": " ".join(cmd)
            }
            
        except subprocess.TimeoutExpired:
            return {
                "test_type": test_type,
                "success": False,
                "duration": 300,
                "return_code": -1,
                "stdout": "",
                "stderr": "Test execution timed out after 5 minutes",
                "command": " ".join(cmd)
            }
        except Exception as e:
            return {
                "test_type": test_type,
                "success": False,
                "duration": 0,
                "return_code": -1,
                "stdout": "",
                "stderr": f"Error executing tests: {str(e)}",
                "command": " ".join(cmd)
            }
    
    def generate_report(self, results: List[Dict[str, Any]]) -> str:
        """Generate a comprehensive test report."""
        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("COMPREHENSIVE BACKEND TEST SUITE REPORT")
        report_lines.append("=" * 80)
        report_lines.append("")
        
        total_duration = sum(r["duration"] for r in results)
        successful_tests = sum(1 for r in results if r["success"])
        total_tests = len(results)
        
        # Summary
        report_lines.append(f"📊 SUMMARY")
        report_lines.append(f"   Total Test Suites: {total_tests}")
        report_lines.append(f"   Successful: {successful_tests}")
        report_lines.append(f"   Failed: {total_tests - successful_tests}")
        report_lines.append(f"   Total Duration: {total_duration:.2f} seconds")
        report_lines.append("")
        
        # Individual results
        for result in results:
            status = "✅ PASSED" if result["success"] else "❌ FAILED"
            report_lines.append(f"{status} {result['test_type']}")
            report_lines.append(f"   Duration: {result['duration']:.2f}s")
            report_lines.append(f"   Return Code: {result['return_code']}")
            
            if not result["success"]:
                report_lines.append(f"   Error Output:")
                for line in result["stderr"].split("\n")[:10]:  # First 10 lines
                    if line.strip():
                        report_lines.append(f"     {line}")
                if len(result["stderr"].split("\n")) > 10:
                    report_lines.append("     ... (truncated)")
            
            report_lines.append("")
        
        # Recommendations
        report_lines.append("💡 RECOMMENDATIONS")
        if successful_tests == total_tests:
            report_lines.append("   🎉 All tests passed! The system is ready for deployment.")
        else:
            report_lines.append("   ⚠️  Some tests failed. Please review the errors above.")
            report_lines.append("   🔧 Fix failing tests before deploying to production.")
        
        report_lines.append("")
        report_lines.append("=" * 80)
        
        return "\n".join(report_lines)
    
    def check_test_environment(self) -> bool:
        """Check if the test environment is properly set up."""
        print("🔍 Checking test environment...")
        
        # Check if required files exist
        required_files = [
            self.backend_dir / "app" / "__init__.py",
            self.backend_dir / "app" / "main.py",
            self.backend_dir / "requirements.txt",
            self.test_dir / "conftest.py"
        ]
        
        missing_files = []
        for file_path in required_files:
            if not file_path.exists():
                missing_files.append(str(file_path))
        
        if missing_files:
            print(f"❌ Missing required files: {', '.join(missing_files)}")
            return False
        
        # Check if dependencies are installed
        try:
            import pytest
            import fastapi
            import sqlalchemy
            print("✅ Test environment is properly configured")
            return True
        except ImportError as e:
            print(f"❌ Missing required dependencies: {e}")
            return False


def main():
    """Main entry point for the test runner."""
    parser = argparse.ArgumentParser(description="Comprehensive Backend Test Runner")
    parser.add_argument(
        "test_type",
        choices=["unit", "integration", "performance", "database", "all", "smoke", "security", "load"],
        help="Type of tests to run"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    parser.add_argument(
        "--include-slow",
        action="store_true",
        help="Include slow-running tests"
    )
    parser.add_argument(
        "--report-file",
        type=str,
        help="Save report to file"
    )
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    # Check environment
    if not runner.check_test_environment():
        print("❌ Test environment check failed. Please fix the issues above.")
        sys.exit(1)
    
    # Run tests based on type
    results = []
    
    if args.test_type == "unit":
        results.append(runner.run_unit_tests(args.verbose))
    elif args.test_type == "integration":
        results.append(runner.run_integration_tests(args.verbose))
    elif args.test_type == "performance":
        results.append(runner.run_performance_tests(args.verbose))
    elif args.test_type == "database":
        results.append(runner.run_database_tests(args.verbose))
    elif args.test_type == "smoke":
        results.append(runner.run_smoke_tests(args.verbose))
    elif args.test_type == "security":
        results.append(runner.run_security_tests(args.verbose))
    elif args.test_type == "load":
        results.append(runner.run_load_tests(args.verbose))
    elif args.test_type == "all":
        results.append(runner.run_all_tests(args.verbose, args.include_slow))
    
    # Generate and display report
    report = runner.generate_report(results)
    print(report)
    
    # Save report to file if requested
    if args.report_file:
        with open(args.report_file, 'w') as f:
            f.write(report)
        print(f"📄 Report saved to {args.report_file}")
    
    # Exit with appropriate code
    all_passed = all(r["success"] for r in results)
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()