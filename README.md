# 📋 Document Audit System

## Overview

An AI-powered document compliance checking system built with **Microsoft Semantic Kernel** that automatically audits PDFs, invoices, contracts, and compliance forms against company policies and regulations.

**Theme:** "AI at Work" - Automating corporate workflows to reduce manual friction and cut through chaotic corporate communications.

**Budget:** $0 using free tier Azure services and free LLM access

---

## System Architecture

```
[Messy PDF Uploaded]
         │
         ▼
[Document Processor]
  (Azure Document Intelligence or local pdfplumber)
         │
    [Extract Text, Tables, Forms]
         │
         ▼
[Compliance Store]
  (Azure AI Search or in-memory)
         │
    [Retrieve Matching Rules]
         │
         ├────────────────────┐
         │                    │
         ▼                    ▼
[Semantic Kernel]        [LLM Engine]
  (Microsoft)              (GPT-4o, Llama2, etc.)
         │
         ▼
[Audit Analysis]
  - Risk Assessment
  - Compliance Gaps
  - Recommendations
         │
         ▼
[Report Generator]
  (JSON, HTML, Text)
```

---

## ✨ Key Features

### 🔄 Complete Pipeline
- **Ingest:** Process PDFs to extract text, tables, and metadata
- **Process:** Identify relevant compliance rules
- **Reason:** Use AI to analyze compliance gaps
- **Act:** Generate comprehensive audit reports with recommendations

### 📊 Comprehensive Reporting
- **Risk Assessment:** Automatic severity classification
- **Compliance Score:** 0-100 rating
- **Detailed Findings:** Evidence-based audit findings
- **Actionable Recommendations:** Next steps for remediation

### 🎯 Pre-loaded Compliance Rules
- Financial documents (invoices, POs)
- Contracts (signatures, terms, conditions)
- Data Privacy (PII protection, redaction)
- General compliance (dating, ownership, approvals)

### 💰 Free Tier Only
- **Phase 1:** Local Python backend, free LLM access
- **Phase 2:** Azure free tiers (500 pages/month, 50MB storage)

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.8+
- pip package manager

### 2. Clone and Setup

```bash
# Clone the repository
cd C:\Savio\MicrosoftBuildAI2026

# Create virtual environment (optional but recommended)
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Mac/Linux

# Install base dependencies
pip install -r requirements.txt
pip install pdfplumber  # For local PDF parsing

# Install Semantic Kernel
pip install semantic-kernel
```

### 3. Configure LLM (Choose One)

#### Option A: GitHub Models (Recommended for Free Tier)

1. Get a GitHub token:
   - Go to https://github.com/settings/tokens
   - Create a classic token with `no scope restrictions required`

2. Create `.env` file:
```env
LLM_PROVIDER=github_models
LLM_MODEL=gpt-4o
LLM_API_KEY=your_github_token
```

3. Install dependencies:
```bash
pip install openai
```

#### Option B: Ollama (Completely Local, No Internet)

1. Download and install:
   - Visit https://ollama.ai
   - Download and run the installer

2. Start the local model:
```bash
ollama run llama2
```

3. Create `.env` file:
```env
LLM_PROVIDER=ollama
LLM_MODEL=llama2
```

### 4. Create Sample Documents

Create test PDFs in the `./uploads/` folder:

**Invoice Example:**
```
INVOICE #INV-2026-001
Date: June 2, 2026
Customer: ACME Corp
Amount: $50,000
PO Number: PO-XYZABC-123
Payment Terms: Net 30
Signed: John Smith, Finance Manager
```

**Contract Example:**
```
SERVICE AGREEMENT
This agreement between Company A and Company B
Contract Term: 1 Year (June 1, 2026 - June 1, 2027)
Renewal: Automatic unless terminated with 30 days notice
Termination Clause: Either party may terminate with 30 days written notice
Authorized Signatory: Jane Doe, VP of Operations
Signature: [Signed]
Date: June 1, 2026
```

### 5. Run the Audit

```bash
# Show demo and capabilities
python main.py demo

# Audit a single document
python main.py audit ./uploads/sample_invoice.pdf

# Batch audit all PDFs in a directory
python main.py batch ./uploads/

# Get help
python main.py --help
```

---

## 📖 Usage Guide

### Audit Single Document

```bash
python main.py audit path/to/document.pdf
```

**Output:**
- Risk Level (CRITICAL, HIGH, MEDIUM, LOW)
- Compliance Score (0-100)
- Detailed findings with evidence
- Recommendations
- Reports in JSON, HTML, and text formats

### Batch Audit

```bash
python main.py batch ./documents/ --pattern "*.pdf"
```

Audits all matching documents and generates individual reports for each.

### Demo Mode

```bash
python main.py demo
```

Shows system capabilities and setup instructions.

---

## 📊 Understanding the Audit Report

### Risk Levels

| Risk Level | Trigger | Action |
|-----------|---------|--------|
| **CRITICAL** | Any critical finding | Stop processing, immediate remediation |
| **HIGH** | 2+ high findings | Address before processing |
| **MEDIUM** | 3+ medium findings | Review and address |
| **LOW** | Mostly low findings | Monitor and improve over time |

### Compliance Score

- **90-100:** Excellent - minimal issues
- **70-89:** Good - some gaps to address
- **50-69:** Fair - significant improvements needed
- **0-49:** Poor - critical gaps in compliance

### Finding Components

Each finding contains:
- **Rule:** The compliance requirement
- **Severity:** Critical, High, Medium, Low
- **Status:** Compliant, Non-Compliant, Review Required
- **Reason:** Why it was flagged
- **Evidence:** Supporting quote from the document

---

## 🔌 Phase 2: Azure Integration (Ready for Production)

When ready to scale to production, integrate with Azure free tiers:

### Azure Document Intelligence

```env
DOCUMENT_INTELLIGENCE_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
DOCUMENT_INTELLIGENCE_KEY=your_api_key
```

**Benefits:**
- Understand complex forms and tables
- Extract checkbox values
- 500 pages/month free
- Handles messy, handwritten documents

### Azure AI Search

```env
SEARCH_ENDPOINT=https://your-search.search.windows.net/
SEARCH_KEY=your_admin_key
SEARCH_INDEX_NAME=compliance-rules
```

**Benefits:**
- Store and search compliance rules with vector similarity
- 50MB free storage
- 3 free indexes
- Lightning-fast rule retrieval

### Azure OpenAI (Optional)

```env
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_KEY=your_api_key
AZURE_OPENAI_DEPLOYMENT=gpt-4o
```

---

## 🏗️ Project Structure

```
MicrosoftBuildAI2026/
├── main.py                 # CLI entry point
├── config.py              # Configuration management
├── document_processor.py   # PDF extraction and parsing
├── compliance_store.py    # Compliance rules database
├── audit_orchestrator.py  # Semantic Kernel orchestration
├── report_generator.py    # Report generation (JSON/HTML/Text)
├── requirements.txt       # Python dependencies
├── .env.example          # Configuration template
└── .gitignore
```

---

## 🔬 How It Works

### 1. Document Processing

```python
# Extract structure from messy PDFs
doc = await processor.process_document("invoice.pdf")
# Returns: raw_text, tables, form_fields, confidence_score
```

**Supports:**
- Local parsing with pdfplumber (Phase 1)
- Azure Document Intelligence (Phase 2)

### 2. Rule Retrieval

```python
# Find relevant compliance rules for this document
rules = await store.search_relevant_rules(doc_text, top_k=5)
# Returns: List of most relevant ComplianceRule objects
```

**Algorithm:**
- Phase 1: Keyword matching with Jaccard similarity
- Phase 2: Vector search via Azure AI Search

### 3. Semantic Kernel Analysis

```python
# Use Semantic Kernel to reason about compliance
findings = await orchestrator.analyze_compliance(
    doc_analysis=doc,
    rules=rules
)
# Returns: List of detailed audit findings
```

**Process:**
1. Create prompts for each rule
2. Send to LLM with document context
3. Parse LLM responses for compliance status
4. Extract evidence and reasoning

### 4. Report Generation

```python
# Generate comprehensive report
report = await orchestrator.generate_report(...)
# Returns: AuditReport with findings, score, recommendations
```

**Output Formats:**
- JSON: Machine-readable, API-friendly
- HTML: Beautiful, shareable reports
- Text: Simple, printable summary

---

## ⚙️ Configuration Reference

### Environment Variables

```env
# LLM Configuration
LLM_PROVIDER          # github_models, ollama, azure
LLM_MODEL             # gpt-4o, llama2, etc.
LLM_API_KEY           # API key or token

# Azure Services (Optional)
DOCUMENT_INTELLIGENCE_ENDPOINT
DOCUMENT_INTELLIGENCE_KEY
SEARCH_ENDPOINT
SEARCH_KEY
AZURE_OPENAI_ENDPOINT
AZURE_OPENAI_KEY

# Application Settings
PDF_UPLOAD_DIR        # Default: ./uploads
REPORTS_DIR           # Default: ./reports
CHUNK_SIZE            # Default: 2000
CHUNK_OVERLAP         # Default: 200
```

---

## 🧪 Testing

### Test with Sample Documents

Create sample files in `./uploads/`:

```bash
# Invoice
python main.py audit ./uploads/invoice.pdf

# Contract
python main.py audit ./uploads/contract.pdf

# Compliance Form
python main.py audit ./uploads/form.pdf
```

### Batch Testing

```bash
# Audit entire directory
python main.py batch ./uploads/
```

---

## 🐛 Troubleshooting

### PDF Processing Fails

```
Error: pdfplumber not installed
```

**Solution:**
```bash
pip install pdfplumber
```

### LLM Connection Error

```
Error: Failed to connect to LLM endpoint
```

**Solutions:**
1. Check `.env` file has correct API key
2. Verify GitHub token with scopes
3. Or switch to Ollama (completely local)

### Slow Analysis

**Optimization tips:**
- Reduce `CHUNK_SIZE` in .env
- Reduce number of rules searched (`top_k` parameter)
- Use Ollama for instant local inference

### Memory Issues

**For large documents:**
- Process in chunks (already handled)
- Use Azure Document Intelligence for better extraction
- Reduce concurrent batch operations

---

## 🎯 Use Cases

### Financial Auditing
- Invoice verification (PO, signatures, amounts)
- Expense report compliance
- Payment term validation

### Contract Management
- Signature verification
- Term and renewal tracking
- Clause completeness checks

### Data Privacy
- PII identification and redaction
- Confidentiality marking
- Privacy policy compliance

### Regulatory Compliance
- Document dating and versioning
- Approval chain verification
- Policy adherence checks

---

## 📈 Hackathon Scoring

This project hits the **"AI at Work"** theme perfectly:

### ✅ Automated Workflows (25%)
- Fully automated document audit pipeline
- Reduces manual review by hours per document
- Eliminates human error in compliance checking

### ✅ System Architecture (25%)
- "Ingest → Process → Reason → Act" pipeline
- Multi-step orchestration with Semantic Kernel
- Integration of multiple Azure services

### ✅ Real-World Impact (25%)
- Solves actual corporate pain point (document auditing)
- Saves thousands in manual labor
- Reduces compliance risk

### ✅ Technical Excellence (25%)
- Modern async Python
- Production-ready error handling
- Multiple output formats
- Free tier from day one

---

## 🚀 Future Enhancements

### Phase 2 Features
- [ ] Web UI for document upload
- [ ] Real-time progress tracking
- [ ] Scheduled batch audits
- [ ] Audit history and trends
- [ ] Custom rule creation UI

### Advanced Features
- [ ] Multi-language support
- [ ] Custom ML models for domain-specific rules
- [ ] Integration with document management systems
- [ ] Audit trail and compliance dashboard
- [ ] Export to compliance platforms (Domo, Tableau)

---

## 📝 License

This is a hackathon project. Use freely for educational and commercial purposes.

---

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- More compliance rules by domain
- Better LLM prompting techniques
- Performance optimizations
- UI/UX improvements

---

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review .env configuration
3. Check that all dependencies are installed
4. See the `demo` command for system overview

---

**Built with:** Python, Semantic Kernel, Azure AI Services, Async/Await

**Team:** Microsoft Build AI 2026 Hackathon

**Status:** ✅ Ready for Production (Phase 1 - Local) | 🔜 Upgrade to Phase 2 (Azure)

