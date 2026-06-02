# 📐 Technical Specification

## Document Audit System - API & Data Models

---

## Table of Contents

1. [Data Models](#data-models)
2. [Module APIs](#module-apis)
3. [CLI Interface](#cli-interface)
4. [Configuration Schema](#configuration-schema)
5. [Error Handling](#error-handling)
6. [Extension Points](#extension-points)

---

## Data Models

### DocumentAnalysis

Represents a processed document with extracted content.

```python
@dataclass
class DocumentAnalysis:
    file_name: str              # "invoice.pdf"
    raw_text: str               # Full extracted text
    tables: List[Dict]          # Extracted table data
    checkboxes: Dict[str, bool] # Form checkbox values
    form_fields: Dict[str, str] # Form field values
    confidence_score: float     # 0.0-1.0 extraction confidence
    page_count: int             # Total pages processed
```

**Example:**
```python
{
    "file_name": "invoice.pdf",
    "raw_text": "INVOICE #INV-2026-001...",
    "tables": [{"rows": 3, "cols": 2, "data": [...]}],
    "checkboxes": {"approved": True},
    "form_fields": {"invoice_number": "INV-2026-001"},
    "confidence_score": 0.92,
    "page_count": 1
}
```

---

### ComplianceRule

Represents a single compliance rule or guideline.

```python
@dataclass
class ComplianceRule:
    id: str                 # "rule_001" (unique)
    category: str           # "Financial", "Contracts", etc.
    rule_text: str          # Human-readable rule description
    severity: str           # "critical", "high", "medium", "low"
    audit_question: str     # Question to ask LLM
```

**Example:**
```python
{
    "id": "fin_001",
    "category": "Financial",
    "rule_text": "All invoices must have a purchase order number",
    "severity": "high",
    "audit_question": "Does the document contain a valid PO number?"
}
```

**Severity Levels:**
- `critical`: Legal/security/compliance risk - must fix
- `high`: Significant risk - address before processing
- `medium`: Moderate risk - address soon
- `low`: Minor issue - nice to have

---

### AuditFinding

Represents a single audit finding from rule analysis.

```python
@dataclass
class AuditFinding:
    rule_id: str        # Reference to ComplianceRule.id
    rule_text: str      # Copy of rule text for report
    severity: str       # Copied from rule
    status: str         # "COMPLIANT", "NON_COMPLIANT", "REVIEW_REQUIRED"
    reason: str         # Why this status was assigned
    evidence: str       # Quote or description from document
```

**Status Values:**
- `COMPLIANT`: Document meets this requirement
- `NON_COMPLIANT`: Document fails this requirement
- `REVIEW_REQUIRED`: Insufficient confidence for automatic determination

**Example:**
```python
{
    "rule_id": "fin_001",
    "rule_text": "All invoices must have a purchase order number",
    "severity": "high",
    "status": "NON_COMPLIANT",
    "reason": "No PO number found in document",
    "evidence": "Document contains invoice number but no mention of PO"
}
```

---

### AuditReport

Complete audit report for a document.

```python
@dataclass
class AuditReport:
    document_name: str           # Original filename
    timestamp: str               # ISO 8601 datetime
    overall_risk_level: str      # "CRITICAL", "HIGH", "MEDIUM", "LOW"
    compliance_score: float      # 0-100
    total_findings: int
    critical_findings: int
    high_findings: int
    medium_findings: int
    low_findings: int
    findings: List[AuditFinding]
    recommendations: List[str]
    raw_analysis: str            # Text summary of analysis
```

**Risk Level Calculation:**
```
if any CRITICAL findings:
    risk_level = "CRITICAL"
elif high_findings >= 2:
    risk_level = "HIGH"
elif high_findings > 0 or medium_findings >= 3:
    risk_level = "MEDIUM"
else:
    risk_level = "LOW"
```

**Compliance Score Calculation:**
```
compliant_rules = total_rules_checked - len(findings)
score = (compliant_rules / total_rules_checked) * 100
```

**Example:**
```json
{
    "document_name": "invoice.pdf",
    "timestamp": "2026-06-02T10:30:00.000Z",
    "overall_risk_level": "HIGH",
    "compliance_score": 75.0,
    "total_findings": 2,
    "critical_findings": 0,
    "high_findings": 2,
    "medium_findings": 0,
    "low_findings": 0,
    "findings": [...],
    "recommendations": [...],
    "raw_analysis": "..."
}
```

---

## Module APIs

### audit_orchestrator.py

#### Class: DocumentAuditOrchestrator

Main orchestration engine using Semantic Kernel.

```python
class DocumentAuditOrchestrator:
    def __init__(self):
        """Initialize with Semantic Kernel setup"""
        
    async def audit_document(
        self, 
        file_path: str
    ) -> AuditReport:
        """
        Execute complete audit pipeline: Ingest → Process → Reason → Act
        
        Args:
            file_path: Path to document to audit (PDF/TXT/DOCX)
            
        Returns:
            Complete AuditReport with findings and recommendations
            
        Raises:
            FileNotFoundError: Document not found
            RuntimeError: Processing failed
        """
```

**Example Usage:**
```python
orchestrator = await create_audit_orchestrator()
report = await orchestrator.audit_document("./uploads/invoice.pdf")
print(f"Risk: {report.overall_risk_level}")
print(f"Score: {report.compliance_score}/100")
```

---

### document_processor.py

#### Class: DocumentProcessor

Handles document extraction and parsing.

```python
class DocumentProcessor:
    async def process_document(
        self,
        file_path: str
    ) -> DocumentAnalysis:
        """
        Process document and extract structure.
        
        Supports:
        - Local PDF parsing (pdfplumber)
        - Azure Document Intelligence (Phase 2)
        
        Args:
            file_path: Path to document
            
        Returns:
            DocumentAnalysis with extracted content
            
        Raises:
            FileNotFoundError: File not found
            RuntimeError: Processing failed
        """
```

**Supported Formats:**
- `.pdf` - PDF files (text + scanned)
- `.txt` - Plain text files
- `.docx` - Word documents (if docx library installed)

**Example Usage:**
```python
processor = await get_processor()
analysis = await processor.process_document("document.pdf")
print(f"Pages: {analysis.page_count}")
print(f"Tables: {len(analysis.tables)}")
print(f"Confidence: {analysis.confidence_score:.1%}")
```

---

### compliance_store.py

#### Class: ComplianceStore

Manages compliance rules database.

```python
class ComplianceStore:
    def add_rule(self, rule: ComplianceRule) -> None:
        """Add a rule to the store"""
        
    async def search_relevant_rules(
        self,
        document_text: str,
        top_k: int = 5
    ) -> List[ComplianceRule]:
        """
        Find most relevant rules for document.
        
        Algorithm:
        - Phase 1: Keyword matching (Jaccard similarity)
        - Phase 2: Vector search (Azure AI Search)
        
        Args:
            document_text: Text to search against
            top_k: Number of results to return
            
        Returns:
            List of relevant ComplianceRule objects, sorted by relevance
        """
        
    def get_rules_by_category(
        self, 
        category: str
    ) -> List[ComplianceRule]:
        """Get all rules in a specific category"""
        
    def get_all_rules(self) -> List[ComplianceRule]:
        """Get all rules in store"""
```

**Example Usage:**
```python
store = await get_compliance_store()

# Search for relevant rules
rules = await store.search_relevant_rules(document_text, top_k=5)
print(f"Found {len(rules)} relevant rules")

# Get all rules by category
financial_rules = store.get_rules_by_category("Financial")
```

---

### report_generator.py

#### Class: ReportGenerator

Generates audit reports in multiple formats.

```python
class ReportGenerator:
    def save_json_report(
        self,
        report: AuditReport
    ) -> str:
        """
        Save report as JSON file.
        
        Returns:
            Path to generated JSON file
        """
        
    def save_text_report(
        self,
        report: AuditReport
    ) -> str:
        """
        Save report as text file.
        
        Returns:
            Path to generated text file
        """
        
    def save_html_report(
        self,
        report: AuditReport
    ) -> str:
        """
        Save report as HTML file with styling.
        
        Returns:
            Path to generated HTML file
        """
```

**Output Locations:**
```
./reports/
├── document_audit_20260602_103000.json
├── document_audit_20260602_103000.txt
└── document_audit_20260602_103000.html
```

**Example Usage:**
```python
generator = ReportGenerator()
json_path = generator.save_json_report(report)
html_path = generator.save_html_report(report)
print(f"Reports saved to {json_path}")
```

---

## CLI Interface

### Command Structure

```
python main.py <command> [options]
```

### Commands

#### demo
Show system capabilities and setup instructions.

```bash
python main.py demo
```

#### audit
Audit a single document.

```bash
python main.py audit <file> [-f/--format {json|text|html|all}]
```

**Options:**
- `file` (required): Path to document to audit
- `-f, --format` (optional): Report format (default: all)

**Examples:**
```bash
python main.py audit ./uploads/invoice.pdf
python main.py audit ./uploads/contract.pdf -f html
python main.py audit ./uploads/form.txt -f json
```

#### batch
Audit all documents in a directory.

```bash
python main.py batch <directory> [-p/--pattern <pattern>]
```

**Options:**
- `directory` (required): Directory containing documents
- `-p, --pattern` (optional): File pattern (default: *.pdf)

**Examples:**
```bash
python main.py batch ./uploads/
python main.py batch ./documents/ -p "*.pdf"
python main.py batch ./contracts/ -p "*.{pdf,docx}"
```

### Exit Codes

- `0` - Success
- `1` - Error (invalid args, processing failed)
- `2` - User interrupt (Ctrl+C)

---

## Configuration Schema

### Environment Variables

All configuration is via `.env` file with these variables:

```env
# LLM Configuration (Required)
LLM_PROVIDER=github_models|ollama|azure
LLM_MODEL=gpt-4o|llama2|etc
LLM_API_KEY=your_api_key_here

# Document Intelligence (Optional - Phase 2)
DOCUMENT_INTELLIGENCE_ENDPOINT=https://...cognitiveservices.azure.com/
DOCUMENT_INTELLIGENCE_KEY=your_key

# AI Search (Optional - Phase 2)
SEARCH_ENDPOINT=https://...search.windows.net/
SEARCH_KEY=your_admin_key
SEARCH_INDEX_NAME=compliance-rules

# Azure OpenAI (Optional)
AZURE_OPENAI_ENDPOINT=https://...openai.azure.com/
AZURE_OPENAI_KEY=your_key
AZURE_OPENAI_DEPLOYMENT=gpt-4o

# Application Settings (Optional)
PDF_UPLOAD_DIR=./uploads
REPORTS_DIR=./reports
CHUNK_SIZE=2000
CHUNK_OVERLAP=200
```

### Configuration Priority

1. Environment variables (`.env` file)
2. System environment variables
3. Hard-coded defaults in `config.py`

---

## Error Handling

### Exception Hierarchy

```python
Exception (base)
├── FileNotFoundError
│   └── Document not found error
├── RuntimeError
│   ├── Document processing failed
│   ├── LLM connection failed
│   └── Azure service failure
└── ValueError
    ├── Invalid configuration
    └── Unsupported file format
```

### Error Recovery

**Document Processing Errors:**
```python
try:
    doc = await processor.process_document(file_path)
except FileNotFoundError:
    print("Document not found")
except RuntimeError as e:
    print(f"Processing failed: {e}")
    # Fallback: continue with empty extraction
```

**LLM Connection Errors:**
```python
try:
    result = await kernel.invoke_prompt(prompt)
except Exception as e:
    print(f"LLM analysis failed: {e}")
    # Fallback: mark finding as REVIEW_REQUIRED
```

### User-Friendly Messages

System provides clear, actionable error messages:

```
❌ Error: File not found: ./uploads/missing.pdf
   Please check the file path and try again

❌ Error: Cannot connect to LLM endpoint
   Check your .env file and verify API keys are correct
   Run: python main.py demo
```

---

## Extension Points

### Adding Custom Compliance Rules

```python
from compliance_store import ComplianceRule, ComplianceStore

# Create custom rule
rule = ComplianceRule(
    id="custom_001",
    category="My Category",
    rule_text="My custom rule",
    severity="high",
    audit_question="How to check?"
)

# Add to store
store = await get_compliance_store()
store.add_rule(rule)
```

See `custom_rules.py` for 15+ example rules.

### Adding Custom LLM Provider

```python
from semantic_kernel import Kernel
from config import Config

def setup_kernel(kernel: Kernel):
    if Config.LLM_PROVIDER == "custom":
        from custom_llm import CustomLLM
        kernel.add_service(CustomLLM(
            api_key=Config.LLM_API_KEY,
            model=Config.LLM_MODEL
        ))
    # ... other providers
```

### Adding Semantic Kernel Plugins

```python
from semantic_kernel.functions.kernel_function_decorator import kernel_function

class MyPlugin:
    @kernel_function(
        description="My custom function",
        name="my_function"
    )
    async def my_function(self, param1: str) -> str:
        """Custom logic here"""
        return "result"

# Register with kernel
kernel.add_plugin(MyPlugin(), plugin_name="my_plugin")
```

### Custom Document Processor

```python
class CustomDocumentProcessor(DocumentProcessor):
    async def _process_with_custom_backend(self, file_path):
        # Custom parsing logic
        return DocumentAnalysis(...)

processor = CustomDocumentProcessor()
```

---

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Typical Time |
|-----------|-----------|--------------|
| Document parsing | O(n) | 2-10s |
| Rule search | O(m) | <1s |
| LLM analysis | O(n*m) | 15-30s |
| Report generation | O(m) | <1s |
| **Total** | **O(n*m)** | **15-60s** |

*n = document size, m = number of rules*

### Space Complexity

| Component | Typical Usage |
|-----------|---------------|
| Document in memory | 1-50 MB |
| Compliance rules | 1-5 MB |
| LLM context | 10-50 MB |
| Generated reports | 0.1-1 MB |
| **Total per audit** | **15-100 MB** |

### Scaling Limits (Phase 1 - Local)

- **Max document size:** 500 pages (limited by LLM context)
- **Max rules:** 100-200 (in-memory)
- **Concurrent documents:** 1 (single process)
- **Storage:** Unlimited (by disk)

### Scaling Power (Phase 2 - Azure)

- **Max document size:** 1000+ pages
- **Max rules:** 10,000+ (Azure Search)
- **Concurrent documents:** 100+ (App Service scale)
- **Storage:** Unlimited (Blob Storage)

---

## Testing Guide

### Unit Test Template

```python
import pytest
from document_processor import DocumentProcessor

@pytest.mark.asyncio
async def test_document_processor_pdf():
    processor = DocumentProcessor()
    analysis = await processor.process_document("test.pdf")
    
    assert analysis.file_name == "test.pdf"
    assert analysis.page_count > 0
    assert 0 <= analysis.confidence_score <= 1.0
```

### Integration Test Template

```python
@pytest.mark.asyncio
async def test_audit_document_end_to_end():
    orchestrator = await create_audit_orchestrator()
    report = await orchestrator.audit_document("./uploads/test_doc.txt")
    
    assert report.total_findings >= 0
    assert 0 <= report.compliance_score <= 100
    assert report.overall_risk_level in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-06-02 | Initial release - Phase 1 complete |
| 2.0.0 | (TBD) | Azure integration - Phase 2 ready |
| 3.0.0 | (TBD) | Web UI and enterprise features |

---

## API Examples

### Complete Single Audit

```python
import asyncio
from audit_orchestrator import create_audit_orchestrator
from report_generator import generate_and_save_reports

async def main():
    # Create orchestrator
    orchestrator = await create_audit_orchestrator()
    
    # Audit document
    report = await orchestrator.audit_document("./uploads/invoice.pdf")
    
    # Generate reports
    paths = await generate_and_save_reports(report)
    
    # Display results
    print(f"Risk Level: {report.overall_risk_level}")
    print(f"Score: {report.compliance_score:.1f}/100")
    print(f"Reports: {paths}")
    
    return report

asyncio.run(main())
```

### Batch Processing with Custom Rules

```python
import asyncio
from pathlib import Path
from audit_orchestrator import create_audit_orchestrator
from compliance_store import get_compliance_store
from custom_rules import get_custom_rules

async def batch_audit_custom():
    # Setup
    orchestrator = await create_audit_orchestrator()
    store = await get_compliance_store()
    
    # Add custom rules
    for rule in get_custom_rules():
        store.add_rule(rule)
    
    # Process documents
    docs = Path("./uploads").glob("*.pdf")
    for doc in docs:
        report = await orchestrator.audit_document(str(doc))
        print(f"{doc.name}: {report.overall_risk_level}")

asyncio.run(batch_audit_custom())
```

---

## Conclusion

This technical specification provides:

✅ Complete data model definitions  
✅ Module API documentation  
✅ CLI interface specification  
✅ Configuration schema  
✅ Error handling patterns  
✅ Extension points  
✅ Testing guidelines  
✅ Performance characteristics  

Use this document as a reference for:
- Integrating with other systems
- Building custom extensions
- Contributing new features
- Troubleshooting issues
- Performance optimization

For implementation details, see individual module docstrings.

