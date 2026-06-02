"""
Quick Start Setup Script
Automates the initial setup of the Document Audit System
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def run_command(cmd, description=""):
    """Run a shell command and handle errors"""
    if description:
        print(f"\n▶ {description}...")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error: {e.stderr if e.stderr else e}")
        return False


def setup():
    """Run initial setup"""

    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║        📋 Document Audit System - Setup Wizard 📋              ║
║                                                                ║
║  This script will:                                            ║
║  1. Create project directories                                ║
║  2. Install Python dependencies                               ║
║  3. Generate sample documents                                 ║
║  4. Create configuration file                                 ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)

    # Step 1: Create directories
    print("\n✓ Step 1: Creating project directories...")
    directories = ["uploads", "reports"]
    for dir_name in directories:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"  ✓ Created {dir_name}/")

    # Step 2: Create virtual environment
    print("\n✓ Step 2: Setting up Python environment...")
    venv_created = False
    if not Path("venv").exists():
        if run_command("python -m venv venv", "Creating virtual environment"):
            venv_created = True
            print("  ✓ Virtual environment created")
    else:
        print("  ✓ Virtual environment already exists")

    # Step 3: Install dependencies
    print("\n✓ Step 3: Installing dependencies...")

    pip_cmd = "pip" if sys.platform == "win32" else "pip3"

    # Determine pip executable based on venv
    if sys.platform == "win32" and venv_created:
        pip_cmd = ".\\venv\\Scripts\\pip"

    dependencies = [
        "semantic-kernel>=1.13.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.0.0",
        "pdfplumber>=0.10.0"
    ]

    for dep in dependencies:
        print(f"  ▶ Installing {dep.split('>=')[0]}...", end=" ", flush=True)
        if run_command(f"{pip_cmd} install {dep}"):
            print("✓")
        else:
            print("⚠ (skipping)")

    # Step 4: Create .env file
    print("\n✓ Step 4: Creating configuration file...")
    if not Path(".env").exists():
        shutil.copy(".env.example", ".env")
        print("  ✓ Created .env (copy of .env.example)")
        print("  ℹ Edit .env with your API keys")
    else:
        print("  ✓ .env already exists")

    # Step 5: Generate sample documents
    print("\n✓ Step 5: Generating sample documents...")
    if run_command(f"{pip_cmd if '\\' not in pip_cmd else 'python'} generate_samples.py"):
        print("  ✓ Sample documents created")

    # Step 6: Show next steps
    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║              ✅ Setup Complete!                               ║
║                                                                ║
║  Next Steps:                                                  ║
║                                                                ║
║  1. Configure LLM Provider:                                   ║
║     Edit .env file and set LLM_PROVIDER and LLM_API_KEY       ║
║                                                                ║
║     Option A: GitHub Models (recommended)                     ║
║       - Get token: https://github.com/settings/tokens         ║
║       - Set LLM_PROVIDER=github_models                        ║
║       - Set LLM_API_KEY=your_token                            ║
║                                                                ║
║     Option B: Ollama (completely local)                       ║
║       - Download: https://ollama.ai                           ║
║       - Run: ollama run llama2                                ║
║       - Set LLM_PROVIDER=ollama                               ║
║                                                                ║
║  2. Run the system:                                           ║
║     python main.py demo              # Show capabilities      ║
║     python main.py audit ./uploads/sample_invoice_compliant.txt  ║
║     python main.py batch ./uploads/   # Batch audit           ║
║                                                                ║
║  3. Check results:                                            ║
║     Reports are generated in ./reports/                       ║
║                                                                ║
║  📚 Full documentation: See README.md                         ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)


if __name__ == "__main__":
    try:
        setup()
        print("\n✅ Setup wizard completed successfully!")
    except Exception as e:
        print(f"\n❌ Setup wizard failed: {e}")
        sys.exit(1)

