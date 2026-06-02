# ✅ Deployment Checklist

## Phase 1: Local Development Setup ($0)

### Initial Setup (5 minutes)

- [ ] Clone or extract project files
- [ ] Read `QUICKSTART.md`
- [ ] Read `README.md` overview section

### Dependencies (2 minutes)

```powershell
pip install semantic-kernel python-dotenv pdfplumber
```

- [ ] semantic-kernel >= 1.13.0
- [ ] python-dotenv >= 1.0.0  
- [ ] pdfplumber >= 0.10.0

### LLM Configuration (2 minutes)

**Choose One:**

**Option A: GitHub Models (Recommended)**
- [ ] Go to https://github.com/settings/tokens
- [ ] Create classic token (no scopes needed)
- [ ] Copy token value
- [ ] Create `.env` file:
  ```
  LLM_PROVIDER=github_models
  LLM_API_KEY=ghp_your_token_here
  LLM_MODEL=gpt-4o
  ```
- [ ] Test connection by running: `python main.py demo`

**Option B: Ollama (Completely Local)**
- [ ] Download from https://ollama.ai
- [ ] Install and run
- [ ] In terminal: `ollama run llama2`
- [ ] Create `.env` file:
  ```
  LLM_PROVIDER=ollama
  LLM_MODEL=llama2
  ```
- [ ] Test connection by running: `python main.py demo`

### Project Setup (1 minute)

```powershell
python generate_samples.py
```

- [ ] Creates `./uploads/` directory with 6 test documents
- [ ] Creates `./reports/` directory for output

### First Audit (1 minute)

```powershell
python main.py audit ./uploads/sample_invoice_compliant.txt
```

- [ ] Run completes without errors
- [ ] Risk level shows as "LOW"
- [ ] Reports generated in `./reports/`
- [ ] Open HTML report in browser

### Validation

- [ ] HTML report displays beautifully
- [ ] JSON report is valid and complete
- [ ] Text report contains summary
- [ ] Recommendations are present
- [ ] Compliance score is shown (100/100 for compliant doc)

### ✅ Phase 1 Complete!

You now have a fully functioning AI document audit system running locally.

---

## Phase 2: Free Azure Integration (Optional, Cost: $0)

### When to Upgrade

Phase 2 recommended when:
- [ ] Phase 1 is working smoothly
- [ ] Ready to handle complex/scanned PDFs
- [ ] Want vector-based rule matching
- [ ] Planning production deployment
- [ ] Processing 10+ documents per day

### Prerequisites

- [ ] Azure subscription (free tier)
- [ ] Azure CLI installed
- [ ] Basic familiarity with Azure Portal

### Azure Setup (30 minutes)

#### 1. Create Resource Group

```powershell
az group create -n "audit-system" -l "eastus"
```

- [ ] Resource group created in Azure Portal

#### 2. Deploy Document Intelligence

```powershell
az cognitiveservices account create `
  -g audit-system `
  -n "doc-intel-free" `
  --kind DocumentIntelligence `
  --sku free `
  -l eastus
```

- [ ] Service created in Portal
- [ ] Endpoint: `https://doc-intel-free.cognitiveservices.azure.com/`
- [ ] Retrieve API Key from Keys & Endpoint section

#### 3. Deploy AI Search (Free Tier)

```powershell
az search service create `
  -g audit-system `
  -n "audit-search" `
  --sku free
```

- [ ] Service created (note: only 1 free index allowed, will be shared)
- [ ] Endpoint: `https://audit-search.search.windows.net/`
- [ ] Retrieve Admin Key from Keys section

#### 4. Get Credentials

In Azure Portal:
- [ ] Document Intelligence:
  - [ ] Copy Endpoint to DOCUMENT_INTELLIGENCE_ENDPOINT
  - [ ] Copy Key 1 to DOCUMENT_INTELLIGENCE_KEY
- [ ] AI Search:
  - [ ] Copy Endpoint to SEARCH_ENDPOINT
  - [ ] Copy Primary Admin Key to SEARCH_KEY

### Configuration Update (5 minutes)

Update `.env` file:

```env
# Phase 2: Azure Services
DOCUMENT_INTELLIGENCE_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
DOCUMENT_INTELLIGENCE_KEY=your_api_key_here

SEARCH_ENDPOINT=https://your-search.search.windows.net/
SEARCH_KEY=your_admin_key_here
SEARCH_INDEX_NAME=compliance-rules

# Keep Phase 1 LLM settings (or use Azure OpenAI)
LLM_PROVIDER=github_models  # Or: azure
LLM_API_KEY=your_github_token
LLM_MODEL=gpt-4o
```

### Optional: Azure OpenAI

If you want to use Azure's LLM:

```powershell
# Create OpenAI resource (requires special request/quota)
az cognitiveservices account create `
  -g audit-system `
  -n "audit-openai" `
  --kind OpenAI `
  --sku standard
```

Update `.env`:
```env
LLM_PROVIDER=azure
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_KEY=your_api_key_here
AZURE_OPENAI_DEPLOYMENT=gpt-4o  # After deploying model
```

### Installation (5 minutes)

```powershell
pip install azure-ai-documentintelligence azure-search-documents azure-identity
```

- [ ] All Azure SDKs installed

### Testing Phase 2 (10 minutes)

```powershell
# Test with a complex PDF
python main.py audit ./uploads/sample_contract_compliant.txt
```

- [ ] Document processing works with Azure DI
- [ ] Reports show enhanced extraction
- [ ] Rule matching is faster

### Performance Monitoring (Optional)

In Azure Portal:
- [ ] Check Document Intelligence usage (Metrics)
- [ ] Check AI Search query performance
- [ ] Monitor monthly billing (should be $0 free tier)

### ✅ Phase 2 Complete!

Your system now leverages Azure services for enterprise capabilities.

---

## Phase 3: Production Deployment (Optional)

### When to Migrate to Production

- [ ] Phase 1 & 2 fully tested
- [ ] Processing 50+ documents/day
- [ ] Need audit history and trends
- [ ] Want web UI for non-technical users
- [ ] Need high availability (99.9% uptime)

### Production Architecture

```
┌─────────────────────────────────────┐
│     Azure App Service               │
│  (runs audit_orchestrator.py)       │
└────────────────────────────────────┐
     │
     ├─► Azure Blob Storage (documents)
     ├─► Azure SQL Database (audit history)
     ├─► Azure Document Intelligence
     ├─► Azure AI Search (rules)
     ├─► Azure OpenAI (LLM)
     └─► Application Insights (monitoring)
```

### Deployment Steps

- [ ] Create App Service (Linux, Python 3.9+)
- [ ] Configure Application Settings (copy from `.env`)
- [ ] Set up CI/CD with GitHub Actions
- [ ] Deploy code to App Service
- [ ] Configure SSL certificate
- [ ] Set up monitoring and alerts
- [ ] Create backup and recovery plan

### Web UI Development (Optional)

- [ ] Create FastAPI backend
- [ ] Build React frontend
- [ ] Add user authentication
- [ ] Create document upload page
- [ ] Add report viewer
- [ ] Build admin dashboard

### See `README.md` Phase 2 section for detailed production setup

---

## Testing Checklist

### Unit Tests

- [ ] `test_document_processor.py` - PDF extraction
- [ ] `test_compliance_store.py` - Rule matching  
- [ ] `test_audit_orchestrator.py` - LLM analysis
- [ ] `test_report_generator.py` - Report generation

### Integration Tests

- [ ] End-to-end audit pipeline
- [ ] Multiple document types (PDF, TXT, DOCX)
- [ ] Batch processing
- [ ] Report format validation
- [ ] Error handling and recovery

### Performance Tests

- [ ] Single document: < 60 seconds
- [ ] Batch (10 docs): < 10 minutes
- [ ] Memory usage: < 500MB
- [ ] Concurrent requests: 10+ docs

### Compliance Tests

- [ ] Sensitive data not in logs
- [ ] No credentials in reports
- [ ] GDPR-compliant data handling
- [ ] Audit trail for all operations

### User Acceptance Tests

- [ ] Reports are understandable
- [ ] Recommendations are actionable
- [ ] CLI is intuitive
- [ ] Error messages are clear

---

## Documentation Checklist

### For Users

- [ ] `QUICKSTART.md` - 5-minute setup ✓
- [ ] `README.md` - Full documentation ✓
- [ ] `.env.example` - Configuration template ✓
- [ ] Help: `python main.py --help` ✓

### For Developers

- [ ] `ARCHITECTURE.md` - System design ✓
- [ ] Code comments in key modules ✓
- [ ] Extension guide in `custom_rules.py` ✓
- [ ] API documentation (docstrings)

### For Operations

- [ ] Deployment checklist (this file) ✓
- [ ] Monitoring setup guide
- [ ] Backup and recovery procedures
- [ ] Scaling guidelines
- [ ] Support runbook

---

## Troubleshooting Checklist

### Installation Issues

- [ ] Python 3.8+ installed: `python --version`
- [ ] pip working: `pip --version`
- [ ] Virtual environment activated (if using)
- [ ] All requirements installed: `pip list`
- [ ] No conflicting packages

### LLM Connection Issues

- [ ] `.env` file exists with correct values
- [ ] GitHub token valid and not expired
- [ ] Ollama running (if using): `ollama serve`
- [ ] Network connectivity to LLM provider
- [ ] API rate limits not exceeded

### Document Processing Issues

- [ ] pdfplumber installed: `pip list | grep pdfplumber`
- [ ] Sample documents exist: `ls uploads/`
- [ ] File permissions allow reading
- [ ] Disk space available (50MB+)

### Report Generation Issues

- [ ] `./reports/` directory exists and writable
- [ ] Disk space available
- [ ] PDF libraries installed (if converting)
- [ ] Browser can open HTML reports

### Azure Integration Issues

- [ ] Azure CLI installed: `az --version`
- [ ] Authenticated: `az account show`
- [ ] Resource group exists
- [ ] Credentials in `.env` are correct
- [ ] Endpoint format is valid

---

## Maintenance Checklist

### Weekly

- [ ] Review audit logs
- [ ] Check error rates
- [ ] Monitor Azure billing
- [ ] Verify backups

### Monthly

- [ ] Update compliance rules
- [ ] Review and update documentation
- [ ] Check for security updates
- [ ] Performance analysis

### Quarterly

- [ ] Audit system security
- [ ] Update dependencies
- [ ] Capacity planning review
- [ ] Cost optimization

### Annually

- [ ] Security audit
- [ ] Compliance review
- [ ] Architecture assessment
- [ ] Technology refresh

---

## Success Criteria

### Phase 1 Complete When

- [x] System installs without errors
- [x] Can audit a document end-to-end
- [x] Reports generate in 3 formats
- [x] Demo mode shows all features
- [x] Sample documents work correctly
- [x] Documentation is clear
- [x] All Python files have no syntax errors

**Status:** ✅ **PHASE 1 COMPLETE**

### Phase 2 Complete When

- [ ] Azure services provisioned (free tier)
- [ ] Credentials configured in `.env`
- [ ] Complex PDFs process correctly
- [ ] Vector search working
- [ ] Cost remains < $10/month
- [ ] Performance improved over Phase 1

### Phase 3 Complete When

- [ ] Deployed to App Service
- [ ] Web UI functional
- [ ] Database storing audit history
- [ ] Monitoring and alerts configured
- [ ] SLA met (99.9% uptime)
- [ ] User training complete

---

## Sign-Off

### Development Team

- [ ] Code review completed
- [ ] All tests passing
- [ ] Documentation reviewed
- [ ] Security audit passed
- [ ] Performance benchmarked

### Stakeholders

- [ ] Business requirements met
- [ ] Cost within budget
- [ ] Timeline achieved
- [ ] Quality acceptable
- [ ] Ready for production

### Date Completed

**Phase 1:** June 2, 2026 ✅  
**Phase 2:** (TBD)  
**Phase 3:** (TBD)  

---

## Next Steps

1. **Complete Phase 1 Installation**
   - [ ] Follow "Phase 1: Local Development Setup" section
   - [ ] Verify "Phase 1 Complete" checklist

2. **Run First Audit**
   - [ ] Execute: `python main.py audit ./uploads/sample_invoice_compliant.txt`
   - [ ] Open HTML report in browser
   - [ ] Review recommendations

3. **Explore Features**
   - [ ] Run: `python main.py batch ./uploads/`
   - [ ] Try different documents
   - [ ] Customize compliance rules

4. **Plan Phase 2** (Optional)
   - [ ] Review Azure costs
   - [ ] Get Azure subscription access
   - [ ] Follow "Phase 2: Azure Integration" section

5. **Share Results**
   - [ ] Show sample reports to stakeholders
   - [ ] Gather feedback
   - [ ] Identify customization needs

---

**Deployment Checklist Complete!** 🎉

Start with Phase 1 local setup to see the system in action, then plan for Azure integration when ready.

For questions or issues, consult:
- `QUICKSTART.md` - Quick answers
- `README.md` - Detailed reference
- `ARCHITECTURE.md` - System design
- `PROJECT_SUMMARY.md` - Overview

