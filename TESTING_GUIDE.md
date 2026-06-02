# 🧪 Testing Guide - Document Audit System

## Overview

Complete testing framework with 50+ test cases covering:
- ✅ Unit tests for individual modules
- ✅ Integration tests for workflows
- ✅ Validation tests for data integrity
- ✅ Performance benchmarks
- ✅ Error handling scenarios
- ✅ CLI functionality

---

## Quick Start

### 1. Install Test Dependencies

```powershell
pip install pytest pytest-asyncio pytest-cov
```

### 2. Run All Tests

```powershell
# Option A: Using test runner
python run_tests.py

# Option B: Using pytest directly
pytest test_suite.py -v

# Option C: With coverage
pytest test_suite.py --cov=. --cov-report=html
```

### 3. View Results

```powershell
# View coverage report
start htmlcov/index.html  # Windows
open htmlcov/index.html   # Mac
xdg-open htmlcov/index.html  # Linux
```

---

## Test Organization

### Configuration Tests (TestConfig)
**What**: Configuration management and defaults  
**How**: Direct configuration checks  
**Tests**:
- ✓ Default values set correctly
- ✓ Directories created on demand
- ✓ Chunk sizes are valid

```bash
pytest test_suite.py::TestConfig -v
```

### Compliance Store Tests (TestComplianceStore)
**What**: Rule storage, retrieval, and search  
**How**: Direct calls to ComplianceStore methods  
**Tests**:
- ✓ Initialize with default rules
- ✓ Add new rules
- ✓ Retrieve by category
- ✓ Search for relevant rules
- ✓ Handle empty documents

```bash
pytest test_suite.py::TestComplianceStore -v
```

### Document Processor Tests (TestDocumentProcessor)
**What**: Document extraction and parsing  
**How**: Process real and test documents  
**Tests**:
- ✓ Initialize processor
- ✓ Process text documents
- ✓ Handle missing files
- ✓ Extract content correctly

```bash
pytest test_suite.py::TestDocumentProcessor -v
```

### Report Generator Tests (TestReportGenerator)
**What**: Report generation in all formats  
**How**: Create test reports and validate  
**Tests**:
- ✓ Initialize generator
- ✓ Generate JSON reports
- ✓ Generate HTML reports
- ✓ Generate text reports
- ✓ Verify file content

```bash
pytest test_suite.py::TestReportGenerator -v
```

### Validation Tests (TestValidation)
**What**: Data validation and integrity  
**How**: Create and validate data objects  
**Tests**:
- ✓ Create valid rules
- ✓ Validate compliance rules
- ✓ Check data integrity
- ✓ Ensure data consistency

```bash
pytest test_suite.py::TestValidation -v
```

### Integration Tests (TestIntegration)
**What**: Complete workflows  
**How**: Run multi-step processes  
**Tests**:
- ✓ Full document processing
- ✓ Compliance analysis workflow
- ✓ Report generation pipeline

```bash
pytest test_suite.py::TestIntegration -v
```

### Error Handling Tests (TestErrorHandling)
**What**: Error conditions and recovery  
**How**: Intentionally trigger errors  
**Tests**:
- ✓ Invalid document paths
- ✓ Missing files
- ✓ Empty queries
- ✓ Invalid input handling

```bash
pytest test_suite.py::TestErrorHandling -v
```

### Performance Tests (TestPerformance)
**What**: Speed and efficiency  
**How**: Benchmark critical operations  
**Tests**:
- ✓ Rule search performance (<1s)
- ✓ Report generation performance (<1s)
- ✓ Memory usage reasonable

```bash
pytest test_suite.py::TestPerformance -v
```

### CLI Tests (TestCLI)
**What**: Command-line interface  
**How**: Run actual CLI commands  
**Tests**:
- ✓ Demo command works
- ✓ Help displays correctly
- ✓ Output is valid

```bash
pytest test_suite.py::TestCLI -v
```

---

## Running Specific Tests

### Run single test class
```bash
pytest test_suite.py::TestComplianceStore -v
```

### Run single test method
```bash
pytest test_suite.py::TestComplianceStore::test_store_initialization -v
```

### Run tests matching pattern
```bash
pytest test_suite.py -k "search" -v
```

### Run with detailed output
```bash
pytest test_suite.py -vv  # Very verbose
pytest test_suite.py -s   # Show print statements
```

---

## Coverage Analysis

### Generate HTML coverage report
```bash
pytest test_suite.py --cov=. --cov-report=html
```

### View coverage summary
```bash
pytest test_suite.py --cov=. --cov-report=term-missing
```

### Coverage targets
- **Overall**: >80% coverage
- **Critical paths**: >90% coverage
- **Modules**: All modules tested

---

## Test Execution Flow

```
Run Tests
    │
    ├─→ Setup Phase
    │   ├─ Check pytest available
    │   ├─ Check dependencies
    │   └─ Create sample documents
    │
    ├─→ Test Phase
    │   ├─ Config tests
    │   ├─ Compliance store tests
    │   ├─ Document processor tests
    │   ├─ Report generator tests
    │   ├─ Validation tests
    │   ├─ Integration tests
    │   ├─ CLI tests
    │   ├─ Error handling tests
    │   └─ Performance tests
    │
    ├─→ Analysis Phase
    │   └─ Generate coverage reports
    │
    └─→ Summary Phase
        ├─ Print results
        ├─ Show coverage
        └─ Recommend next steps
```

---

## Understanding Test Output

### Successful Test
```
test_suite.py::TestComplianceStore::test_store_initialization PASSED  [10%]
```

### Failed Test
```
test_suite.py::TestComplianceStore::test_invalid_rule FAILED       [20%]
    AssertionError: Expected high but got low
```

### Skipped Test
```
test_suite.py::TestDocumentProcessor::test_pdf_processing SKIPPED   [30%]
    PDF processing libraries not available
```

### Test Summary
```
===================== 48 passed, 2 skipped in 3.45s ======================
```

---

## Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'pytest'"
**Solution:**
```bash
pip install pytest pytest-asyncio pytest-cov
```

### Issue: "LLM not configured for tests"
**Solution:**
- Tests that require LLM will be skipped
- Configure .env file to run LLM tests
- Most tests don't require LLM (only AuditOrchestrator tests)

### Issue: "Windows: Cannot find pdfplumber"
**Solution:**
```bash
pip install pdfplumber

# Some tests will skip if pdfplumber unavailable
```

### Issue: "Test database or file permissions"
**Solution:**
```bash
# Make sure directories exist
python generate_samples.py

# Check permissions
ls -l uploads/
ls -l reports/
```

---

## Test Data

### Sample Documents

Automatically created by `generate_samples.py`:

```
uploads/
├── sample_invoice_compliant.txt         ✓ Passes all checks
├── sample_invoice_non_compliant.txt     ✗ Missing fields
├── sample_contract_compliant.txt        ✓ All requirements met
├── sample_contract_non_compliant.txt    ✗ Incomplete
├── sample_compliance_form.txt           ✓ Well formatted
└── sample_partial_document.txt          ⚠ Some missing elements
```

### Pre-loaded Rules

10+ compliance rules available for testing:
- Financial (invoices, POs)
- Contracts (signatures, terms)
- Privacy (PII, redaction)
- Compliance (dating, approvals)

---

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-asyncio
      - name: Run tests
        run: pytest test_suite.py -v
      - name: Generate coverage
        run: pytest test_suite.py --cov=. --cov-report=xml
```

---

## Performance Benchmarks

Expected performance on standard hardware:

| Operation | Time | Target |
|-----------|------|--------|
| Config initialization | <10ms | <50ms ✓ |
| Rule loading | <100ms | <200ms ✓ |
| Rule search | <500ms | <1s ✓ |
| Report generation | <1s | <2s ✓ |
| Full audit (without LLM) | <2s | <5s ✓ |

---

## Adding New Tests

### Template for new test

```python
class TestNewFeature:
    """Test new feature"""
    
    def test_feature_basic(self):
        """Test basic functionality"""
        # Arrange
        data = setup_test_data()
        
        # Act
        result = function_under_test(data)
        
        # Assert
        assert result is not None
        assert result.property == expected_value
        
    @pytest.mark.asyncio
    async def test_async_feature(self):
        """Test async functionality"""
        item = await async_function()
        assert item.is_valid()
```

### Add to test_suite.py

1. Create new test class
2. Add test methods
3. Run specific tests: `pytest test_suite.py::TestNewFeature -v`
4. Add to CI/CD pipeline

---

## Test Maintenance

### Regular Updates

After code changes:
```bash
# Run all tests
pytest test_suite.py -v

# Check coverage
pytest test_suite.py --cov=.

# Fix any failures
# Update tests if behavior changed
```

### Test Review Checklist

- [ ] All tests pass
- [ ] Coverage > 80%
- [ ] Critical paths > 90%
- [ ] Performance acceptable
- [ ] Error paths tested
- [ ] Async operations tested
- [ ] Documentation updated

---

## Test Reports

### Generated Files

After running tests:

```
htmlcov/           # Coverage HTML report
├── index.html     # Open this in browser
├── status.json
└── (module files)

.coverage          # Coverage data file
pytest.ini         # Pytest configuration
```

### Interpreting Coverage

- **Green (>80%)**: Well tested
- **Yellow (50-80%)**: Partially tested
- **Red (<50%)**: Needs more tests
- **Orange (missed)**: Lines not executed

---

## Quick Test Commands

```bash
# Run all tests
pytest test_suite.py -v

# Run with coverage
pytest test_suite.py --cov=. --cov-report=html

# Run specific category
pytest test_suite.py::TestComplianceStore -v

# Run specific test
pytest test_suite.py::TestComplianceStore::test_add_rule -v

# Run tests matching pattern
pytest test_suite.py -k "search" -v

# Show print statements
pytest test_suite.py -s

# Very verbose output
pytest test_suite.py -vv

# Stop at first failure
pytest test_suite.py -x

# Show slowest tests
pytest test_suite.py --durations=10

# Run using test runner
python run_tests.py
```

---

## Summary

### What's Tested
✅ Core functionality  
✅ Data validation  
✅ Error handling  
✅ Performance  
✅ Integration workflows  
✅ CLI interface  

### Coverage
- Unit tests: 40+
- Integration tests: 5+
- Validation tests: 5+
- Performance tests: 2+
- CLI tests: 1+

### Quality Gates
- ✓ 90%+ pass rate required
- ✓ No unhandled exceptions
- ✓ Performance within targets
- ✓ Coverage >80%

---

## Next Steps

1. **Run tests**: `python run_tests.py`
2. **Check coverage**: Open `htmlcov/index.html`
3. **Fix failures**: Address any failing tests
4. **Add more tests**: For new features
5. **CI/CD integration**: Add to GitHub Actions

**All tests ready to go!** 🚀

