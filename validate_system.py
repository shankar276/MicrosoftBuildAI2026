#!/usr/bin/env python3
"""
Quick Validation Script
Checks that the system is configured correctly and ready to run
Run with: python validate_system.py
"""

import sys
import subprocess
from pathlib import Path
import importlib


def check_mark(success, message):
    """Print a check mark or X with message"""
    symbol = "✓" if success else "✗"
    status = "OK" if success else "FAILED"
    print(f"  {symbol} {message:<50} [{status}]")
    return success


def main():
    """Run system validation"""

    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     🔍 Document Audit System - Validation Check 🔍            ║
║                                                                ║
║     This script verifies the system is ready to run           ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)

    all_passed = True

    # ========================================================================
    # PYTHON ENVIRONMENT
    # ========================================================================

    print("\n📦 Python Environment")
    print("-" * 70)

    # Python version
    py_version = sys.version_info
    py_ok = py_version.major == 3 and py_version.minor >= 8
    all_passed &= check_mark(py_ok, f"Python {py_version.major}.{py_version.minor}+ installed")

    # Virtual environment (optional but recommended)
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    print(f"  ℹ Virtual environment: {'Yes' if in_venv else 'No (optional)'}")

    # ========================================================================
    # PYTHON PACKAGES
    # ========================================================================

    print("\n📚 Required Packages")
    print("-" * 70)

    required_packages = [
        ("semantic_kernel", "semantic-kernel", "1.13.0"),
        ("dotenv", "python-dotenv", "1.0.0"),
        ("pydantic", "pydantic", "2.0.0"),
    ]

    for import_name, package_name, min_version in required_packages:
        try:
            module = importlib.import_module(import_name)
            has_version = hasattr(module, "__version__")
            version = module.__version__ if has_version else "installed"
            check_mark(True, f"{package_name:<40} {version}")
        except ImportError:
            check_mark(False, f"{package_name:<40} Not installed")
            all_passed = False

    # ========================================================================
    # OPTIONAL PACKAGES
    # ========================================================================

    print("\n📚 Optional Packages")
    print("-" * 70)

    optional_packages = [
        ("pdfplumber", "PDF processing (Phase 1)"),
        ("pytest", "Testing framework"),
        ("pytest_asyncio", "Async testing"),
    ]

    for package_name, description in optional_packages:
        try:
            importlib.import_module(package_name)
            check_mark(True, f"{package_name:<40} {description}")
        except ImportError:
            check_mark(False, f"{package_name:<40} {description}")
            print(f"      Install with: pip install {package_name}")

    # ========================================================================
    # PROJECT FILES
    # ========================================================================

    print("\n📁 Project Files")
    print("-" * 70)

    required_files = [
        "main.py",
        "audit_orchestrator.py",
        "document_processor.py",
        "compliance_store.py",
        "report_generator.py",
        "config.py",
        "requirements.txt",
    ]

    for file_name in required_files:
        exists = Path(file_name).exists()
        all_passed &= check_mark(exists, file_name)

    # ========================================================================
    # CONFIGURATION
    # ========================================================================

    print("\n⚙️  Configuration")
    print("-" * 70)

    # Check .env file
    env_exists = Path(".env").exists()
    if not env_exists:
        Path(".env.example").exists()
        check_mark(False, ".env file not found")
        print("      Copy from .env.example: cp .env.example .env")
        print("      Then edit with your settings")
    else:
        check_mark(True, ".env file found")

        # Check for LLM_PROVIDER
        try:
            from config import Config
            has_provider = Config.LLM_PROVIDER in ["github_models", "ollama", "azure"]
            check_mark(has_provider, f"LLM_PROVIDER set to {Config.LLM_PROVIDER}")
        except Exception as e:
            check_mark(False, f"Config load failed: {e}")
            all_passed = False

    # ========================================================================
    # DIRECTORIES
    # ========================================================================

    print("\n📂 Project Directories")
    print("-" * 70)

    try:
        from config import Config
        Config.ensure_directories()

        check_mark(True, "uploads/ directory")
        check_mark(True, "reports/ directory")
    except Exception as e:
        check_mark(False, f"Directory setup failed: {e}")
        all_passed = False

    # ========================================================================
    # DOCUMENTATION
    # ========================================================================

    print("\n📚 Documentation")
    print("-" * 70)

    docs = [
        "README.md",
        "QUICKSTART.md",
        "ARCHITECTURE.md",
        "TECHNICAL_SPECIFICATION.md",
        "TESTING_GUIDE.md",
    ]

    for doc in docs:
        exists = Path(doc).exists()
        check_mark(exists, doc)

    # ========================================================================
    # MODULE IMPORTS
    # ========================================================================

    print("\n🔗 Module Imports (Syntax Check)")
    print("-" * 70)

    modules_to_test = [
        ("config", "Config"),
        ("document_processor", "DocumentProcessor"),
        ("compliance_store", "ComplianceStore"),
        ("audit_orchestrator", "DocumentAuditOrchestrator"),
        ("report_generator", "ReportGenerator"),
    ]

    for module_name, class_name in modules_to_test:
        try:
            module = importlib.import_module(module_name)
            has_class = hasattr(module, class_name)
            check_mark(has_class, f"{module_name}.{class_name}")
        except Exception as e:
            check_mark(False, f"{module_name} - {str(e)[:30]}")
            all_passed = False

    # ========================================================================
    # CLI TEST
    # ========================================================================

    print("\n🖥️  CLI Interface")
    print("-" * 70)

    try:
        result = subprocess.run(
            ["python", "main.py", "--help"],
            capture_output=True,
            text=True,
            timeout=5
        )
        check_mark(result.returncode == 0, "CLI help command works")
    except Exception as e:
        check_mark(False, f"CLI test failed: {str(e)[:30]}")
        all_passed = False

    # ========================================================================
    # SUMMARY
    # ========================================================================

    print("\n" + "=" * 70)

    if all_passed:
        print("""
✅ VALIDATION SUCCESSFUL!

System is ready to use! 🎉

Next steps:
  1. Review QUICKSTART.md for setup
  2. Run: python main.py demo
  3. Run first audit: python main.py audit ./uploads/sample_invoice_compliant.txt
  4. View report in ./reports/
        """)
        return 0
    else:
        print("""
⚠️  VALIDATION FAILED

Some components are missing or not configured.

Issues found:
  - Check the ✗ marks above
  - Install missing packages with pip
  - Copy .env.example to .env and configure
  - Review QUICKSTART.md for full setup

To get help:
  - Read: QUICKSTART.md
  - Read: README.md
  - Run: python main.py demo
        """)
        return 1


if __name__ == "__main__":
    sys.exit(main())

