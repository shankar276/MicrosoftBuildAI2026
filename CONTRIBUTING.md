# Contributing to Document Audit System

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful, inclusive, and professional in all interactions.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear title
   - Detailed description
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment (Python version, OS, etc.)
   - Screenshots if applicable

### Suggesting Features

1. Check if the feature has been suggested in Issues
2. Create a new issue with:
   - Clear title starting with `[FEATURE]`
   - Detailed description of the feature
   - Why it would be useful
   - Possible implementation approach (optional)

### Submitting Code Changes

1. Fork the repository
2. Create a branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Write or update tests
5. Run tests locally: `pytest test_suite.py -v`
6. Commit with clear messages: `git commit -m "Add feature: description"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Create a Pull Request with:
   - Clear title
   - Description of changes
   - Related issues (if any)
   - Testing notes

### Code Standards

- Follow PEP 8 style guide
- Use meaningful variable/function names
- Add docstrings to functions and classes
- Keep functions focused and small
- Write tests for new features
- Update documentation as needed

### Testing Requirements

- All new code must have tests
- Run full test suite before submitting PR: `python run_tests.py`
- Aim for >80% code coverage
- Include both positive and negative test cases

### Documentation Requirements

- Update README.md if behavior changes
- Add docstrings to new functions
- Update relevant markdown files
- Include examples for new features

## Development Setup

```bash
# Clone the repository
git clone https://github.com/shankar276/MicrosoftBuildAI2026.git
cd MicrosoftBuildAI2026

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run tests
python run_tests.py

# Validate system
python validate_system.py
```

## Project Structure

```
MicrosoftBuildAI2026/
├── Core Application/
│   ├── main.py
│   ├── audit_orchestrator.py
│   ├── document_processor.py
│   ├── compliance_store.py
│   ├── report_generator.py
│   └── config.py
├── Testing/
│   ├── test_suite.py
│   ├── run_tests.py
│   ├── validate_system.py
│   └── TESTING_GUIDE.md
└── Documentation/
    ├── README.md
    ├── QUICKSTART.md
    ├── ARCHITECTURE.md
    └── (other docs)
```

## Release Process

1. Update version in relevant files
2. Update CHANGELOG.md
3. Create release branch
4. Run full test suite
5. Create GitHub release
6. Tag with version number

## Questions or Need Help?

- Check existing Issues and Discussions
- Review documentation files
- Ask in a GitHub Discussion
- Open an Issue with [QUESTION] tag

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

---

Thank you for contributing! 🎉

