"""
Sample Document Generator
Creates test PDF documents for demonstrating the audit system
"""

import os
from pathlib import Path


def create_sample_documents():
    """Create sample documents for testing"""

    # Create uploads directory
    uploads_dir = Path("./uploads")
    uploads_dir.mkdir(exist_ok=True)

    # Sample Invoice (Compliant)
    invoice_compliant = """
INVOICE

Invoice Number: INV-2026-001
Date: June 2, 2026
From: Tech Solutions Inc.
To: ACME Corporation

Description of Services:
  - Software Development Services: $40,000
  - Support and Maintenance: $10,000

Total Amount: $50,000.00

Purchase Order Number: PO-XYZ-2026-001234
Payment Terms: Net 30 Days
Payment Due Date: July 2, 2026

Authorized By: John Smith
Title: Finance Manager
Signature: [SIGNED]

Contact: billing@techsolutions.com
"""

    with open(uploads_dir / "sample_invoice_compliant.txt", "w") as f:
        f.write(invoice_compliant)

    # Sample Invoice (Non-Compliant)
    invoice_non_compliant = """
INVOICE

Invoice Number: INV-2026-002
From: Quick Services LLC
To: ACME Corporation

Services Rendered:
  - Consulting Services: $25,000
  - Implementation: $15,000

Total: $40,000

Note: Payment terms to be discussed
No PO number available

Submitted by: Jane Doe
"""

    with open(uploads_dir / "sample_invoice_non_compliant.txt", "w") as f:
        f.write(invoice_non_compliant)

    # Sample Contract (Compliant)
    contract_compliant = """
SERVICE AGREEMENT

This Agreement is entered into on June 1, 2026, between:

Provider: Technology Partners LLC
Client: Global Industries Inc.

SCOPE OF WORK:
Cloud infrastructure management and support services

CONTRACT TERM:
Start Date: June 1, 2026
End Date: June 1, 2027
Duration: One (1) Year

RENEWAL TERMS:
This Agreement shall automatically renew for additional one-year terms
unless either party provides written notice of non-renewal at least
30 days prior to the expiration date.

TERMINATION:
Either party may terminate this Agreement with 30 days written notice.
Upon termination, all work shall cease and final invoices shall be issued.

SERVICE LEVEL AGREEMENT:
99.5% uptime guarantee
24/7 support availability
1-hour response time for critical issues

PRICING:
$5,000 per month for managed services

AUTHORIZED SIGNATORIES:
Provider: Robert Johnson, VP of Operations
         Signature: [SIGNED]
         Date: June 1, 2026

Client: Sarah Williams, Director of IT
        Signature: [SIGNED]
        Date: June 1, 2026

CONFIDENTIALITY:
All information shared under this agreement is confidential and
should not be disclosed to third parties without written consent.

Effective Date: June 1, 2026
"""

    with open(uploads_dir / "sample_contract_compliant.txt", "w") as f:
        f.write(contract_compliant)

    # Sample Contract (Non-Compliant)
    contract_non_compliant = """
SERVICES AGREEMENT

Between: WorkForce Solutions and CompanyX

Starting: June 2026

Work: Staff augmentation and consulting

Cost: To be determined

This agreement may be terminated if either party wishes to do so.

Prepared by: Admin
"""

    with open(uploads_dir / "sample_contract_non_compliant.txt", "w") as f:
        f.write(contract_non_compliant)

    # Sample Compliance Form
    compliance_form = """
COMPANY DATA HANDLING COMPLIANCE FORM

Department: Human Resources
Report Date: June 2, 2026
Prepared By: Michael Chen
Reviewed By: Legal Department

SECTION 1: DOCUMENT INVENTORY
Files containing employee records: 47 files
Customer contact information: 12 databases
Financial records: 8 archive systems

SECTION 2: PII PROTECTION
[✓] All documents marked as CONFIDENTIAL
[✓] Access restricted to authorized personnel
[✓] Encrypted storage implemented
[✓] Regular backup procedures in place

SECTION 3: DATA RETENTION
Retention Policy: 5 years after employee termination
Disposal Method: Secure shredding and digital erasure

SECTION 4: INCIDENTS
No data breaches reported in Q2 2026

SECTION 5: APPROVALS
Compliance Officer Signature: [SIGNED]
Date: June 2, 2026

GDPR Compliance Status: COMPLIANT
Last Audit: May 15, 2026
Next Audit: August 15, 2026
"""

    with open(uploads_dir / "sample_compliance_form.txt", "w") as f:
        f.write(compliance_form)

    # Sample Partial Document (for testing mixed compliance)
    partial_document = """
INVOICE #INV-2026-003

Date: June 3, 2026
Customer: NewTech Industries
Amount: $75,000

Services:
  - System Integration: $50,000
  - Training: $25,000

Payment Terms: Net 45

Note: Signed by authorized representative

Missing: PO Number, signatory name clearly identified
"""

    with open(uploads_dir / "sample_partial_document.txt", "w") as f:
        f.write(partial_document)

    print("✅ Sample documents created in ./uploads/")
    print("\nGenerated files:")
    print("  1. sample_invoice_compliant.txt - Passes all checks")
    print("  2. sample_invoice_non_compliant.txt - Missing required fields")
    print("  3. sample_contract_compliant.txt - Complete contract")
    print("  4. sample_contract_non_compliant.txt - Minimal contract")
    print("  5. sample_compliance_form.txt - Compliance documentation")
    print("  6. sample_partial_document.txt - Mixed compliance")

    print("\n📋 To test the audit system:")
    print("  python main.py audit ./uploads/sample_invoice_compliant.txt")
    print("  python main.py batch ./uploads/")


if __name__ == "__main__":
    create_sample_documents()

