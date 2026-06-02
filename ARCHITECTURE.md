# 🏗️ System Architecture

## Overview

The Document Audit System is a multi-tier application that uses Microsoft's Semantic Kernel framework to orchestrate an AI-powered document compliance checking pipeline.

```
┌─────────────────────────────────────────────────────────────────┐
│                      User Interface Layer                        │
│                      (CLI via main.py)                           │
└──────────────────────┬──────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                   Orchestration Layer                            │
│            (audit_orchestrator.py - Semantic Kernel)             │
│  Coordinates: Ingest → Process → Reason → Act pipeline           │
└──────┬─────────────────────────┬──────────────────────┬──────────┘
       │                         │                      │
       ▼                         ▼                      ▼
┌─────────────┐         ┌────────────────┐    ┌──────────────┐
│  Document   │         │  Compliance    │    │ Report       │
│  Processor  │         │  Store         │    │ Generator    │
│ (local/     │         │ (in-memory/    │    │ (JSON/HTML/  │
│  Azure DI)  │         │  Azure Search) │    │  Text)       │
└─────────────┘         └────────────────┘    └──────────────┘
       │                         │                      │
       └─────────────┬───────────┘───────────┬──────────┘
                     │                       │
                     ▼                       ▼
            ┌──────────────────┐   ┌───────────────────┐
            │  LLM Engine      │   │  Output Storage   │
            │ (GPT-4o/Llama2)  │   │  (./reports/)     │
            │ (GitHub Models   │   │                   │
            │  or Ollama)      │   │                   │
            └──────────────────┘   └───────────────────┘
```

---

## Layer Architecture

### 1. Presentation Layer (main.py)

**Responsibility:** User interface and command-line orchestration

```python
# User runs one of:
python main.py demo              # Show capabilities
python main.py audit <file>      # Single document audit
python main.py batch <dir>       # Batch processing
```

**Features:**
- CLI argument parsing (argparse)
- User-friendly error messages
- Progress indicators
- Report summary display

---

### 2. Orchestration Layer (audit_orchestrator.py)

**Responsibility:** Coordinates the entire audit pipeline using Semantic Kernel

**Core Class:** `DocumentAuditOrchestrator`

```
┌────────────────────────────────────┐
│ DocumentAuditOrchestrator          │
├────────────────────────────────────┤
│ Methods:                           │
│  - audit_document(file_path)       │
│  - _analyze_compliance(doc, rules) │
│  - _generate_report(...)           │
│  - _generate_recommendations(...)  │
└────────────────────────────────────┘
```

**Pipeline Steps:**

1. **INGEST:** Load document via DocumentProcessor
2. **PROCESS:** Extract raw text, tables, metadata
3. **REASON:** Use Semantic Kernel + LLM to analyze compliance
4. **ACT:** Generate comprehensive audit report

**Semantic Kernel Integration:**

```python
# Semantic Kernel setup
kernel = Kernel()
kernel.add_service(OpenAIChatCompletion(...))  # LLM provider
kernel.add_plugin(AuditPlugin(), "audit")      # Custom plugin

# Plugin methods exposed to LLM:
- analyze_compliance(doc_text, rule_text, question)
- generate_recommendation(finding, severity)
```

---

### 3. Processing Layer

#### 3.1 Document Processor (document_processor.py)

**Responsibility:** Extract structure and content from PDF/text files

**Dual-Mode Support:**

**Phase 1 (Local):**
- Uses `pdfplumber` library
- No API calls
- Fast for development
- Suitable for simple documents

**Phase 2 (Azure):**
- Uses Azure Document Intelligence
- Advanced table/form parsing
- Checkbox extraction
- Handwritten text recognition
- 500 pages/month free

```python
processor = DocumentProcessor()
doc_analysis = await processor.process_document("invoice.pdf")

# Returns DocumentAnalysis with:
{
    file_name: str,
    raw_text: str,                    # Extracted text
    tables: List[Dict],               # Extracted tables
    checkboxes: Dict[str, bool],      # Form checkboxes
    form_fields: Dict[str, str],      # Form fields
    confidence_score: float,           # (0-1)
    page_count: int
}
```

#### 3.2 Compliance Store (compliance_store.py)

**Responsibility:** Store and retrieve compliance rules

**Data Model:**

```python
@dataclass
class ComplianceRule:
    id: str                    # Unique identifier
    category: str              # Financial, Contracts, etc.
    rule_text: str             # Human-readable rule
    severity: str              # critical, high, medium, low
    audit_question: str        # How to check it
```

**Search Algorithms:**

**Phase 1 (Local):**
- Keyword matching with Jaccard similarity
- Fast, works offline
- Suitable for < 100 rules

**Phase 2 (Azure Search):**
- Vector/semantic similarity search
- More accurate rule matching
- Supports scales to 1000s of rules

```python
# Find relevant rules for a document
relevant_rules = await store.search_relevant_rules(
    document_text,
    top_k=5  # Return top 5 matches
)
```

---

### 4. Analysis Layer

#### 4.1 LLM Integration

**Supported Providers:**

| Provider | Cost | Speed | Offline | Quality |
|----------|------|-------|---------|---------|
| GitHub Models (GPT-4o) | Free | Fast | ❌ | Excellent |
| Ollama (Llama2) | Free | Slower | ✅ | Good |
| Azure OpenAI | Paid | Fast | ❌ | Excellent |

**Prompt Engineering:**

```python
analysis_prompt = f"""
Analyze if the following document excerpt complies with this rule.

RULE: {rule.rule_text}
AUDIT QUESTION: {rule.audit_question}
SEVERITY: {rule.severity}

DOCUMENT EXCERPT:
{document_text}

Respond with:
1. COMPLIANCE_STATUS: (COMPLIANT, NON_COMPLIANT, REVIEW_REQUIRED)
2. CONFIDENCE: (HIGH, MEDIUM, LOW)
3. REASONING: (Brief explanation)
4. EVIDENCE: (Quote from document)
"""

# Send to LLM via Semantic Kernel
result = await kernel.invoke_prompt(analysis_prompt)
```

**Response Parsing:**

```python
# Parse LLM response to structured finding
finding = AuditFinding(
    rule_id=rule.id,
    rule_text=rule.rule_text,
    severity=rule.severity,
    status="NON_COMPLIANT",
    reason="No PO number found",
    evidence="Document contains no purchase order reference"
)
```

---

### 5. Output Layer

#### 5.1 Report Generator (report_generator.py)

**Responsibility:** Generate and save audit reports in multiple formats

**Output Formats:**

1. **JSON** (API-friendly)
   - Machine-readable
   - Easy to parse
   - Suitable for downstream systems

2. **HTML** (Human-readable)
   - Beautiful styling
   - Color-coded severity
   - Interactive elements
   - Shareable

3. **Text** (Summary)
   - Plain text
   - Printable
   - Simple format

**Report Structure:**

```python
@dataclass
class AuditReport:
    document_name: str
    timestamp: str
    overall_risk_level: str      # CRITICAL, HIGH, MEDIUM, LOW
    compliance_score: float      # 0-100
    total_findings: int
    critical_findings: int
    high_findings: int
    medium_findings: int
    low_findings: int
    findings: List[AuditFinding]
    recommendations: List[str]
    raw_analysis: str
```

---

## Data Flow

### Single Document Audit Flow

```
┌─────────────┐
│ upload.pdf  │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│ DocumentProcessor.process_document()                         │
│  - Identify file type (PDF/TXT/DOCX)                        │
│  - Route to appropriate processor                           │
│  - Extract text, tables, metadata                           │
└──────┬──────────────────────────────────────────────────────┘
       │
       ▼
┌───────────────────────────────────────────────────────────────┐
│ ComplianceStore.search_relevant_rules()                       │
│  - Parse document text into keywords                         │
│  - Calculate relevance scores                               │
│  - Return top-k matching compliance rules                   │
└──────┬────────────────────────────────────────────────────────┘
       │
       ▼
┌───────────────────────────────────────────────────────────────┐
│ For each rule, create analysis prompt                        │
│  - Include document excerpt                                 │
│  - Include rule text and question                           │
│  - Send to LLM via Semantic Kernel                          │
└──────┬────────────────────────────────────────────────────────┘
       │
       ▼
┌───────────────────────────────────────────────────────────────┐
│ AuditOrchestrator._analyze_compliance()                      │
│  - Parse LLM response                                       │
│  - Extract: status, reason, evidence                        │
│  - Create AuditFinding objects                              │
│  - Accumulate all findings                                  │
└──────┬────────────────────────────────────────────────────────┘
       │
       ▼
┌───────────────────────────────────────────────────────────────┐
│ AuditOrchestrator._generate_report()                         │
│  - Calculate compliance score                               │
│  - Determine risk level                                     │
│  - Generate recommendations                                 │
│  - Create AuditReport object                                │
└──────┬────────────────────────────────────────────────────────┘
       │
       ▼
┌───────────────────────────────────────────────────────────────┐
│ ReportGenerator.save_*_report()                              │
│  - Format findings and recommendations                      │
│  - Save as JSON, HTML, and Text                             │
│  - Place in ./reports/ directory                            │
└──────┬────────────────────────────────────────────────────────┘
       │
       ├─────────────────┬─────────────────┬─────────────────┐
       │                 │                 │                 │
       ▼                 ▼                 ▼                 ▼
   report.json      report.html         report.txt       (stdout)
```

---

## Key Design Patterns

### 1. Async/Await Throughout

All I/O operations are asynchronous:
- File operations
- API calls to LLM
- Azure service calls
- Report generation

```python
async def audit_document(file_path: str) -> AuditReport:
    processor = await get_processor()
    doc = await processor.process_document(file_path)
    
    store = await get_compliance_store()
    rules = await store.search_relevant_rules(doc.raw_text)
    
    findings = await orchestrator._analyze_compliance(doc, rules)
    ...
```

### 2. Plugin Architecture (Semantic Kernel)

Custom plugins expose functionality to the LLM:

```python
class AuditPlugin:
    @kernel_function(description="...", name="analyze_compliance")
    async def analyze_compliance(self, doc_text, rule_text, ...):
        # Logic here
        ...
    
    @kernel_function(description="...", name="generate_recommendation") 
    async def generate_recommendation(self, finding, severity):
        # Logic here
        ...
```

The LLM can call these functions during reasoning!

### 3. Configuration Management

Environment-based configuration allows easy switching between modes:

```env
# Phase 1
LLM_PROVIDER=github_models
DOCUMENT_INTELLIGENCE_ENDPOINT=  # Empty - use local

# Phase 2
LLM_PROVIDER=azure
DOCUMENT_INTELLIGENCE_ENDPOINT=https://...
SEARCH_ENDPOINT=https://...
```

### 4. Singleton Pattern for Global Services

Reuse expensive resources:

```python
_processor = None

async def get_processor():
    global _processor
    if _processor is None:
        _processor = DocumentProcessor()
    return _processor
```

---

## Scalability Considerations

### Phase 1 (Local Development)

- ✅ Single machine processing
- ✅ In-memory compliance store
- ✅ Local model (Ollama) or API calls (GitHub Models)
- ⚠️ Limited to documents processable by local RAM
- ⚠️ Single-threaded LLM inference

### Phase 2 (Azure Integration)

- ✅ Offload processing to Azure services
- ✅ Vector search for rule matching (Azure Search)
- ✅ Horizontal scaling with App Service
- ✅ Batch processing with Azure Batch
- ✅ Storage for millions of rules
- ✅ Compliance audit trail

### Performance Profile

| Operation | Phase 1 | Phase 2 |
|-----------|---------|---------|
| Single doc processing | 5-30s | 10-60s (includes Azure DI) |
| Rule matching | <1s | <1s |
| LLM analysis | 2-30s | 2-30s |
| Report generation | <1s | <1s |
| **Total per doc** | **10-60s** | **15-90s** |

---

## Security Considerations

### Sensitive Data Protection

1. **Configuration Secrets**
   - API keys in `.env` (not committed)
   - Environment-based injection
   - No hardcoded credentials

2. **Document Handling**
   - Uploaded files in `/uploads` directory
   - Optional encryption at rest
   - Temporary files cleaned up

3. **Azure Integration**
   - Azure credentials via managed identity (recommended)
   - Least-privilege scope
   - Encryption in transit (HTTPS)

### Privacy by Design

1. **Local Processing**
   - Documents stay on-premise (Phase 1)
   - Only send excerpts to LLM
   - Azure services are HIPAA/SOC2 compliant

2. **Audit Trail**
   - Reports include timestamp and analysis metadata
   - No sensitive data in HTML reports (auto-redacted)
   - Audit logs for compliance tracking

---

## Testing Strategy

### Unit Testing

```python
# Test individual components
- DocumentProcessor.process_document()
- ComplianceStore.search_relevant_rules()
- AuditOrchestrator._analyze_compliance()
- ReportGenerator.save_*_report()
```

### Integration Testing

```python
# Test full pipeline
- End-to-end audit_document()
- Report generation for various document types
- Batch processing of multiple documents
```

### Test Documents

Included in `/uploads/` via `generate_samples.py`:
- ✅ Compliant documents
- ❌ Non-compliant documents
- ⚠️ Partially compliant documents
- 📝 Various document types

---

## Extension Points

### Adding New Rule Categories

```python
# In custom_rules.py
rule = ComplianceRule(
    id="my_category_001",
    category="My Custom Category",
    rule_text="My custom rule",
    severity="high",
    audit_question="How to check?"
)
```

### Adding New LLM Providers

```python
# In audit_orchestrator.py
if Config.LLM_PROVIDER == "custom":
    kernel.add_service(MyCustomLLM(...))
```

### Adding New Processing Backends

```python
# In document_processor.py
async def _process_with_custom_parser(self, file_path):
    # Custom parsing logic
    ...
```

---

## Dependencies Overview

### Core Dependencies

- **semantic-kernel**: Microsoft framework for LLM orchestration
- **python-dotenv**: Environment configuration
- **pydantic**: Data validation
- **pdfplumber**: PDF text extraction (Phase 1)

### Optional Dependencies (Phase 2)

- **azure-ai-documentintelligence**: Advanced PDF parsing
- **azure-search-documents**: Vector similarity search
- **azure-identity**: Azure authentication

### LLM Providers

- **openai**: GitHub Models API (compatible with OpenAI SDK)
- **ollama**: Local inference (http://localhost:11434)
- **azure**: Azure OpenAI service

---

## Deployment Scenarios

### Scenario 1: Local Development (Phase 1)

```
Developer Machine
├── Python environment
├── Semantic Kernel
├── Local LLM (Ollama) or GitHub Models
└── File-based storage (./uploads, ./reports)
```

### Scenario 2: Cloud Deployment (Phase 2)

```
Azure Cloud
├── App Service (Python app)
├── Azure Document Intelligence (PDF parsing)
├── Azure AI Search (compliance rules)
├── Azure OpenAI (LLM)
├── Blob Storage (documents)
├── SQL Database (audit history)
└── Application Insights (monitoring)
```

### Scenario 3: Hybrid Approach

```
Edge Processing
├── Sensitive documents stay on-premise
├── Large documents processed locally
└── Rules/metadata synced with Azure
```

---

## Success Metrics

### Performance

- ✅ Process document and analyze in < 60 seconds
- ✅ 95%+ accuracy on compliance matching
- ✅ Support 100+ concurrent documents (Phase 2)

### User Experience

- ✅ Clear risk level classification
- ✅ Actionable recommendations
- ✅ Professional reports
- ✅ One-command batch processing

### Cost Efficiency

- ✅ $0 for Phase 1 (free GitHub Models)
- ✅ < $10/month for Phase 2 (free Azure tiers)
- ✅ No paid LLM calls for development

---

## Conclusion

The Document Audit System demonstrates a modern AI application architecture:

1. **Orchestration**: Semantic Kernel coordinates multi-step reasoning
2. **Modularity**: Pluggable components for different providers
3. **Scalability**: Grows from local to enterprise with same codebase
4. **User-Friendly**: Beautiful reports and clear recommendations
5. **Cost-Effective**: Uses free tier services exclusively

This architecture is ideal for:
- 📋 Document compliance automation
- 🤝 Corporate process automation
- 🔍 Risk assessment and audit
- 💼 Enterprise document management

**Theme Alignment:** "AI at Work" - Automating manual, repetitive document audits with AI reduces friction and empowers teams.

