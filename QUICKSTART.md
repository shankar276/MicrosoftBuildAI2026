# ⚡ Quick Start Guide (5 Minutes)

## Phase 1: Setup (Windows PowerShell)

### 1. Install Dependencies

```powershell
# Install required packages
pip install semantic-kernel python-dotenv pdfplumber

# Install optional for better LLM support
pip install openai
```

**⏱️ Takes: 2-3 minutes**

### 2. Generate Sample Documents

```powershell
# Create test documents
python generate_samples.py
```

This creates 6 test documents in `./uploads/` folder.

## Phase 2: Configure LLM (Choose One)

### Option A: GitHub Models (Recommended - Free GPT-4o Access)

**1. Get Your Token**
- Go to https://github.com/settings/tokens
- Click "Generate new token" → "Generate new token (classic)"
- No scopes needed - just click "Generate token" at the bottom
- Copy the token (you'll only see it once!)

**2. Create `.env` File**

Create a file named `.env` in the project folder:

```
LLM_PROVIDER=github_models
LLM_MODEL=gpt-4o
LLM_API_KEY=ghp_your_token_here
```

Replace `ghp_your_token_here` with your actual token.

**⏱️ Setup time: 2 minutes**

### Option B: Ollama (Completely Local - No Internet)

**1. Download Ollama**
- Visit https://ollama.ai
- Download and run installer for your OS

**2. Start Local Model**

```powershell
# In a new terminal/command prompt
ollama run llama2
```

This downloads (~4GB) and starts the model locally.

**3. Create `.env` File**

```
LLM_PROVIDER=ollama
LLM_MODEL=llama2
```

**⏱️ Setup time: 5 minutes (plus download time)**

## Phase 3: Run Your First Audit

### Show System Capabilities

```powershell
python main.py demo
```

### Audit a Single Document

```powershell
python main.py audit ./uploads/sample_invoice_compliant.txt
```

**Expected Output:**
```
📋 Starting audit for: ./uploads/sample_invoice_compliant.txt
  ▶ Step 1: Processing document...
  ✓ Document processed: 1 pages, 542 chars
  ▶ Step 2: Finding relevant compliance rules...
  ✓ Found 5 relevant compliance rules
  ▶ Step 3: Analyzing compliance with rules...
  ✓ Generated 0 audit findings
  ▶ Step 4: Generating audit report...
  ✓ Report generated - Risk Level: LOW

✅ AUDIT COMPLETE
Document: sample_invoice_compliant.txt
Risk Level: LOW
Compliance Score: 100.0/100
Findings: 0 total
  - Critical: 0
  - High: 0
  - Medium: 0
  - Low: 0

📋 Reports saved:
  📊 JSON:  ./reports/sample_invoice_compliant_audit_20260602_120000.json
  📝 Text:  ./reports/sample_invoice_compliant_audit_20260602_120000.txt
  🌐 HTML:  ./reports/sample_invoice_compliant_audit_20260602_120000.html
```

### Batch Audit All Documents

```powershell
python main.py batch ./uploads/
```

This audits all documents and generates reports for each.

## 📊 Understanding Results

### Open the HTML Report

The HTML report is the easiest to read:

```powershell
# Open in default browser
.\reports\sample_invoice_compliant_audit_20260602_120000.html
```

You'll see:
- 🎯 **Risk Level Badge** - Color-coded (Red=Critical, Orange=High, etc.)
- **Compliance Score** - 0-100 rating
- **Finding Statistics** - Breakdown by severity
- **Detailed Findings** - Each issue with evidence
- **Recommendations** - What to do next

### JSON Report (for APIs)

```powershell
# View as JSON (for programmatic access)
Get-Content ./reports/sample_invoice_compliant_audit_20260602_120000.json | ConvertFrom-Json | Format-List
```

## 🎯 Test Different Documents

Try auditing the non-compliant samples:

```powershell
# This one has missing fields
python main.py audit ./uploads/sample_invoice_non_compliant.txt

# This contract is incomplete
python main.py audit ./uploads/sample_contract_non_compliant.txt
```

You should see **HIGH or CRITICAL findings** with recommendations.

## ⚙️ Troubleshooting

### "ModuleNotFoundError: No module named 'semantic_kernel'"

```powershell
pip install semantic-kernel
```

### "No such file or directory: './uploads/...'"

```powershell
python generate_samples.py
```

### "Cannot connect to LLM"

**Check your .env file:**
```powershell
Get-Content .env
```

**Verify:**
- `LLM_PROVIDER` is set to `github_models` or `ollama`
- `LLM_API_KEY` is correct (if using GitHub Models)
- `ollama serve` is running (if using Ollama)

### "pdfplumber" Import Error

For proper PDF support:

```powershell
pip install pdfplumber
```

## 🚀 Next Steps

### 1. Add Your Own Documents

```powershell
# Place PDF or text files in uploads/
Copy-Item "C:\path\to\your\document.pdf" -Destination ".\uploads\"

# Audit it
python main.py audit ./uploads/document.pdf
```

### 2. Customize Compliance Rules

Edit `compliance_store.py` and add your company's rules:

```python
ComplianceRule(
    id="rule_custom_001",
    category="MyCompany",
    rule_text="All invoices must include project code",
    severity="high",
    audit_question="Does the invoice have a project code?"
)
```

### 3. Review the Architecture

Read `README.md` for detailed system design and capabilities.

### 4. Scale to Azure (When Ready)

When you want to go into production:

1. Set up free-tier Azure resources:
   - Azure Document Intelligence (500 pages/month free)
   - Azure AI Search (50MB free)

2. Update `.env` with Azure credentials

3. System automatically uses Azure services if configured

## 📈 What's Working Now

✅ **Document Analysis**
- Extract text and structure from files
- Support for TXT, PDF, DOCX

✅ **Compliance Checking**
- 10+ pre-loaded compliance rules
- Risk assessment and scoring
- Detailed findings with evidence

✅ **Report Generation**
- Beautiful HTML reports
- JSON for APIs
- Text summaries

✅ **Batch Processing**
- Audit multiple documents at once
- Generate individual reports for each

## 🔮 What's Coming (Phase 2)

When you configure Azure services:

📈 **Better Document Processing**
- Handle complex forms
- Extract checkboxes and signatures
- Better OCR for scanned documents

🔍 **Vector Search**
- Find relevant rules faster
- More accurate compliance matching

⚡ **Better Performance**
- Faster processing at scale
- Support for thousands of rules

## 📞 Need Help?

**Check these files for more info:**
- `README.md` - Full documentation
- `.env.example` - Configuration template
- `main.py` - Run `python main.py --help`

**Common Commands:**

```powershell
# Show help
python main.py --help

# Show system demo
python main.py demo

# Audit single file
python main.py audit path/to/file.pdf

# Batch audit directory
python main.py batch ./uploads/ --pattern "*.pdf"

# Generate sample documents
python generate_samples.py
```

---

**You're all set! 🎉 Run your first audit with:**

```powershell
python main.py audit ./uploads/sample_invoice_compliant.txt
```

Then open the generated HTML report in `./reports/` folder!

