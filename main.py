#!/usr/bin/env python3
"""
Document Audit System - AI-powered PDF/document compliance checking
Using Microsoft Semantic Kernel for orchestration

This system implements:
- Phase 1: Local development with GitHub Models/Ollama
- Phase 2: Azure integration (Document Intelligence, AI Search, OpenAI)

Theme: "AI at Work" - Automating corporate document audits and compliance checks
"""

import asyncio
import sys
import argparse
from pathlib import Path
from typing import Optional

from config import Config
from audit_orchestrator import create_audit_orchestrator
from report_generator import generate_and_save_reports


async def audit_single_document(file_path: str, output_format: str = "all") -> Optional[str]:
    """
    Audit a single document and generate reports.

    Args:
        file_path: Path to the PDF document
        output_format: Report format (json, text, html, all)

    Returns:
        Path to the generated report
    """
    try:
        # Validate file exists
        file_path = Path(file_path)
        if not file_path.exists():
            print(f"❌ Error: File not found: {file_path}")
            return None

        if file_path.suffix.lower() not in ['.pdf', '.txt', '.docx']:
            print(f"❌ Error: Unsupported file format: {file_path.suffix}")
            print("   Supported formats: PDF, TXT, DOCX")
            return None

        # Create orchestrator and run audit
        orchestrator = await create_audit_orchestrator()
        report = await orchestrator.audit_document(str(file_path))

        # Generate reports
        print("\n📄 Generating reports...")
        report_paths = await generate_and_save_reports(report)

        # Display summary
        print("\n" + "=" * 60)
        print("✅ AUDIT COMPLETE")
        print("=" * 60)
        print(f"Document: {report.document_name}")
        print(f"Risk Level: {report.overall_risk_level}")
        print(f"Compliance Score: {report.compliance_score:.1f}/100")
        print(f"Findings: {report.total_findings} total")
        print(f"  - Critical: {report.critical_findings}")
        print(f"  - High: {report.high_findings}")
        print(f"  - Medium: {report.medium_findings}")
        print(f"  - Low: {report.low_findings}")

        print("\n📋 Reports saved:")
        print(f"  📊 JSON:  {report_paths['json']}")
        print(f"  📝 Text:  {report_paths['text']}")
        print(f"  🌐 HTML:  {report_paths['html']}")

        print("\n📌 Recommendations:")
        for rec in report.recommendations:
            print(f"  • {rec}")

        return report_paths['html']

    except Exception as e:
        print(f"❌ Error during audit: {e}")
        import traceback
        traceback.print_exc()
        return None


async def batch_audit(directory: str, pattern: str = "*.pdf") -> int:
    """
    Audit all documents in a directory.

    Args:
        directory: Directory containing documents
        pattern: File pattern to match

    Returns:
        Number of documents audited
    """
    dir_path = Path(directory)
    if not dir_path.is_dir():
        print(f"❌ Error: Directory not found: {directory}")
        return 0

    files = list(dir_path.glob(pattern))
    if not files:
        print(f"❌ No files matching '{pattern}' found in {directory}")
        return 0

    print(f"\n📁 Batch audit: {len(files)} files found\n")

    count = 0
    for file_path in files:
        print(f"\nProcessing {count + 1}/{len(files)}: {file_path.name}")
        result = await audit_single_document(str(file_path))
        if result:
            count += 1
        print("-" * 60)

    print(f"\n✅ Batch audit complete: {count}/{len(files)} files processed")
    return count


async def demo_mode():
    """Run the system in demo mode with sample documents"""
    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║          🚀 Document Audit System - Demo Mode 🚀              ║
║                                                                ║
║  This demonstrates the AI-powered document audit pipeline     ║
║  using Microsoft Semantic Kernel for compliance checking      ║
║                                                                ║
║  Theme: "AI at Work" - Automating corporate workflows         ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)

    print("📋 SYSTEM CAPABILITIES")
    print("  ✓ Document Processing: Extract text, tables, and structure from PDFs")
    print("  ✓ Compliance Analysis: Check against company policies and regulations")
    print("  ✓ Risk Assessment: Identify critical, high, medium, and low-risk findings")
    print("  ✓ Report Generation: Create HTML, JSON, and text audit reports")
    print("  ✓ Recommendations: Generate actionable next steps")

    print("\n📦 PHASE 1: LOCAL DEVELOPMENT (Cost: $0)")
    print("  • Python orchestration backend with Semantic Kernel")
    print("  • LLM options:")
    print("    - GitHub Models (free access to GPT-4o)")
    print("    - Ollama (local models like Llama2)")
    print("  • Local PDF parsing with pdfplumber")
    print("  • In-memory compliance rule storage")

    print("\n☁️  PHASE 2: AZURE INTEGRATION (Free Tier)")
    print("  • Azure Document Intelligence (Free: 500 pages/month)")
    print("  • Azure AI Search (Free: 50MB storage, 3 indexes)")
    print("  • Azure OpenAI (when ready for production)")

    print("\n🏗️  SYSTEM ARCHITECTURE")
    print("""
    [PDF Document]
         │
         ▼
    [Document Processor] ─────► [Extract Text & Tables]
         │
         ▼
    [Compliance Store] ───────► [Retrieve Relevant Rules]
         │
         ├─► [Semantic Kernel]
         │
         ▼
    [LLM Analysis] ────────────► [Reason About Compliance]
         │
         ▼
    [Audit Report Generator] ──► [JSON, HTML, Text]
    """)

    print("\n🔧 SETUP INSTRUCTIONS")
    print("\n1. Install dependencies:")
    print("   pip install -r requirements.txt")
    print("   pip install pdfplumber  # For Phase 1 local parsing")
    print("   pip install semantic-kernel")

    print("\n2. Configure for Phase 1 (GitHub Models):")
    print("   Create a .env file with:")
    print("   LLM_PROVIDER=github_models")
    print("   LLM_MODEL=gpt-4o")
    print("   LLM_API_KEY=your_github_token")

    print("\n3. Or use Ollama (completely local):")
    print("   Download from https://ollama.ai")
    print("   ollama run llama2")
    print("   Set LLM_PROVIDER=ollama in .env")

    print("\n4. Audit a document:")
    print("   python main.py audit path/to/document.pdf")

    print("\n5. Batch audit a directory:")
    print("   python main.py batch path/to/documents/")

    print("\n✅ Ready to start auditing documents!")
    print("📚 Sample compliance rules are pre-loaded:")
    print("  • Financial (invoices, POs)")
    print("  • Contracts (signatures, terms)")
    print("  • Data Privacy (PII protection)")
    print("  • General Compliance (dating, ownership)")


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Document Audit System - AI-powered compliance checking",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s audit path/to/document.pdf
  %(prog)s batch path/to/documents/
  %(prog)s demo
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Audit single document
    audit_parser = subparsers.add_parser("audit", help="Audit a single document")
    audit_parser.add_argument("file", help="Path to PDF document")
    audit_parser.add_argument(
        "-f", "--format",
        choices=["json", "text", "html", "all"],
        default="all",
        help="Report format (default: all)"
    )

    # Batch audit
    batch_parser = subparsers.add_parser("batch", help="Batch audit documents")
    batch_parser.add_argument("directory", help="Directory containing documents")
    batch_parser.add_argument(
        "-p", "--pattern",
        default="*.pdf",
        help="File pattern to match (default: *.pdf)"
    )

    # Demo mode
    subparsers.add_parser("demo", help="Run in demo mode (show capabilities)")

    args = parser.parse_args()

    if args.command == "audit":
        await audit_single_document(args.file, args.format)
    elif args.command == "batch":
        await batch_audit(args.directory, args.pattern)
    elif args.command == "demo":
        await demo_mode()
    else:
        # No command provided, show demo
        await demo_mode()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⏸️  Audit cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
