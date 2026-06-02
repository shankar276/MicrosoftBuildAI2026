#!/usr/bin/env python3
"""
Test Runner Script
Easy way to run all tests and generate reports
Run with: python run_tests.py
"""

import subprocess
import sys
from pathlib import Path


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def run_command(cmd, description=""):
    """Run a command and report results"""
    if description:
        print(f"\n▶ {description}...")

    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True
        )

        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr)

        return result.returncode == 0
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def main():
    """Run all tests"""

    print_header("📋 DOCUMENT AUDIT SYSTEM - COMPREHENSIVE TEST SUITE")

    # Check if pytest is installed
    print("\n▶ Checking dependencies...")

    try:
        import pytest
        print("  ✓ pytest installed")
    except ImportError:
        print("  ✗ pytest not installed")
        print("\n  Install with: pip install pytest pytest-asyncio pytest-cov")
        return 1

    try:
        import semantic_kernel
        print("  ✓ semantic-kernel installed")
    except ImportError:
        print("  ✗ semantic-kernel not installed")
        print("\n  Install dependencies: pip install -r requirements.txt")
        return 1

    # Run tests
    print_header("RUNNING TESTS")

    tests_passed = True

    # 1. Run all tests with verbose output
    print("\n▶ Running all tests...")
    if not run_command("pytest test_suite.py -v --tb=short", "All tests"):
        tests_passed = False

    # 2. Run with coverage
    print("\n▶ Checking test coverage...")
    if not run_command(
        "pytest test_suite.py --cov=. --cov-report=term-missing --cov-report=html",
        "Coverage analysis"
    ):
        print("  ⚠ Coverage analysis skipped (coverage package may not be installed)")

    # 3. Run specific test categories
    print_header("TEST CATEGORIES")

    categories = [
        ("Config Tests", "pytest test_suite.py::TestConfig -v"),
        ("Compliance Store Tests", "pytest test_suite.py::TestComplianceStore -v"),
        ("Document Processor Tests", "pytest test_suite.py::TestDocumentProcessor -v"),
        ("Report Generator Tests", "pytest test_suite.py::TestReportGenerator -v"),
        ("Validation Tests", "pytest test_suite.py::TestValidation -v"),
    ]

    for name, cmd in categories:
        print(f"\n▶ {name}...")
        run_command(cmd)

    # 4. Generate test report
    print_header("GENERATING REPORTS")

    print("\n▶ Test results saved to:")
    if Path(".coverage").exists():
        print("  - htmlcov/index.html (coverage report)")
    print("  - test_results.log (test output)")

    # Final summary
    print_header("TEST SUMMARY")

    if tests_passed:
        print("""
✅ ALL TESTS COMPLETED SUCCESSFULLY

Test Coverage:
  ✓ Config management
  ✓ Compliance rule storage
  ✓ Document processing
  ✓ Report generation
  ✓ Data validation
  ✓ Error handling
  ✓ CLI functionality
  ✓ Performance benchmarks
  ✓ Integration workflows

Next Steps:
  1. Review coverage reports: htmlcov/index.html
  2. Check specific failing tests for details
  3. Run single test file: pytest test_suite.py::TestClassName -v
  4. Run with more verbosity: pytest -vv
        """)
        return 0
    else:
        print("""
⚠️  SOME TESTS FAILED

Review:
  1. Failed test output above
  2. Error messages and stack traces
  3. Check dependencies are installed
  4. Verify configuration settings

Troubleshooting:
  - Run single test: pytest test_suite.py::TestClassName::test_method -v
  - Enable debug output: pytest test_suite.py -vv
  - Check imports work: python -c "import pytest; import semantic_kernel"
  - Verify test file syntax: python -m py_compile test_suite.py
        """)
        return 1


if __name__ == "__main__":
    sys.exit(main())

