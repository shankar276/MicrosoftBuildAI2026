"""
Custom Rules Example
Shows how to add company-specific compliance rules to the audit system
"""

from compliance_store import ComplianceRule, ComplianceStore


def get_custom_rules() -> list:
    """
    Return a list of custom compliance rules for your organization.

    This is an example showing how to define domain-specific rules.
    Copy this pattern to add your own rules!
    """

    rules = [
        # =============================================================================
        # Example: IT Security Rules
        # =============================================================================

        ComplianceRule(
            id="it_security_001",
            category="IT Security",
            rule_text="All password policies must require minimum 12 characters",
            severity="critical",
            audit_question="Does the document specify a 12+ character password requirement?"
        ),

        ComplianceRule(
            id="it_security_002",
            category="IT Security",
            rule_text="MFA (Multi-Factor Authentication) must be enabled for all accounts",
            severity="critical",
            audit_question="Is MFA explicitly required in the policy?"
        ),

        ComplianceRule(
            id="it_security_003",
            category="IT Security",
            rule_text="Encryption must be used for all data in transit",
            severity="high",
            audit_question="Does the document mention encryption requirements?"
        ),

        # =============================================================================
        # Example: HR/Employment Rules
        # =============================================================================

        ComplianceRule(
            id="hr_001",
            category="Human Resources",
            rule_text="Employment agreements must include non-disclosure clause",
            severity="high",
            audit_question="Is there a non-disclosure or confidentiality clause?"
        ),

        ComplianceRule(
            id="hr_002",
            category="Human Resources",
            rule_text="Offers must specify compensation and benefits clearly",
            severity="high",
            audit_question="Are salary, bonus, and benefits explicitly stated?"
        ),

        ComplianceRule(
            id="hr_003",
            category="Human Resources",
            rule_text="Background check authorization must be included",
            severity="medium",
            audit_question="Does the document authorize background checks?"
        ),

        # =============================================================================
        # Example: Procurement Rules
        # =============================================================================

        ComplianceRule(
            id="procurement_001",
            category="Procurement",
            rule_text="All vendor contracts > $50,000 must have legal review",
            severity="high",
            audit_question="Is there evidence of legal review for high-value contracts?"
        ),

        ComplianceRule(
            id="procurement_002",
            category="Procurement",
            rule_text="Insurance requirements must be specified for vendors",
            severity="medium",
            audit_question="Are vendor insurance requirements documented?"
        ),

        ComplianceRule(
            id="procurement_003",
            category="Procurement",
            rule_text="SLA (Service Level Agreement) must define response times",
            severity="medium",
            audit_question="Are SLA response times clearly defined?"
        ),

        # =============================================================================
        # Example: Financial Rules
        # =============================================================================

        ComplianceRule(
            id="finance_001",
            category="Financial",
            rule_text="All invoices > $10,000 must have two approvals",
            severity="high",
            audit_question="Are two approval signatures present for large amounts?"
        ),

        ComplianceRule(
            id="finance_002",
            category="Financial",
            rule_text="Budget codes must be specified for all expenses",
            severity="medium",
            audit_question="Is a budget code or cost center specified?"
        ),

        ComplianceRule(
            id="finance_003",
            category="Financial",
            rule_text="Expense reports must be submitted within 30 days",
            severity="medium",
            audit_question="Is submission deadline mentioned?"
        ),

        # =============================================================================
        # Example: Regulatory Compliance
        # =============================================================================

        ComplianceRule(
            id="regulatory_001",
            category="Regulatory",
            rule_text="GDPR: Data processing agreements required for EU data",
            severity="critical",
            audit_question="Is GDPR compliance mentioned for EU operations?"
        ),

        ComplianceRule(
            id="regulatory_002",
            category="Regulatory",
            rule_text="SOC2 compliance must be certified by third-party auditors",
            severity="high",
            audit_question="Is SOC2 certification referenced?"
        ),

        ComplianceRule(
            id="regulatory_003",
            category="Regulatory",
            rule_text="HIPAA: Healthcare data must be encrypted and logged",
            severity="critical",
            audit_question="Is HIPAA compliance addressed (if applicable)?"
        ),
    ]

    return rules


async def add_custom_rules_to_store(store: ComplianceStore):
    """
    Add custom rules to the compliance store.

    Usage:
        from compliance_store import get_compliance_store
        from custom_rules import add_custom_rules_to_store

        store = await get_compliance_store()
        await add_custom_rules_to_store(store)
    """
    custom_rules = get_custom_rules()
    for rule in custom_rules:
        store.add_rule(rule)

    print(f"✓ Added {len(custom_rules)} custom compliance rules")
    return store


def generate_rule_categories():
    """Generate a summary of all rule categories and counts"""
    rules = get_custom_rules()
    categories = {}

    for rule in rules:
        if rule.category not in categories:
            categories[rule.category] = {"count": 0, "critical": 0, "high": 0, "medium": 0, "low": 0}

        categories[rule.category]["count"] += 1
        categories[rule.category][rule.severity.lower()] += 1

    print("\n📊 Custom Compliance Rules by Category:")
    print("=" * 60)

    for category, stats in sorted(categories.items()):
        print(f"\n{category}: {stats['count']} rules")
        if stats['critical'] > 0:
            print(f"  🔴 Critical: {stats['critical']}")
        if stats['high'] > 0:
            print(f"  🟠 High: {stats['high']}")
        if stats['medium'] > 0:
            print(f"  🟡 Medium: {stats['medium']}")
        if stats['low'] > 0:
            print(f"  🟢 Low: {stats['low']}")

    print("\n" + "=" * 60)
    print(f"Total Custom Rules: {len(rules)}")


# ============================================================================
# ADDING YOUR OWN RULES
# ============================================================================
#
# To add more rules, follow this pattern:
#
# ComplianceRule(
#     id="unique_rule_id",                   # Format: "category_###"
#     category="Your Category",              # Group multiple rules
#     rule_text="The requirement or rule",   # What must be present
#     severity="critical|high|medium|low",   # Impact if violated
#     audit_question="How to check it?"      # Question LLM should answer
# )
#
# Severity Guidelines:
# - CRITICAL: Stops processing, legal/security risk
# - HIGH: Must fix before using, significant risk
# - MEDIUM: Should fix soon, moderate risk
# - LOW: Nice to have, minimal risk
#
# Tips:
# - Make audit_questions clear and specific
# - Include multiple rules per category
# - Use domain-specific terminology
# - Consider your organization's standards


if __name__ == "__main__":
    # Display all custom rules
    generate_rule_categories()

    print("\n\nExample Usage in Your Code:")
    print("=" * 60)
    print("""
from custom_rules import get_custom_rules, add_custom_rules_to_store
from compliance_store import get_compliance_store

# Option 1: Get rules directly
custom_rules = get_custom_rules()
print(f"Found {len(custom_rules)} custom rules")

# Option 2: Add to compliance store
async def setup_custom_rules():
    store = await get_compliance_store()
    await add_custom_rules_to_store(store)
    
    # Now audit will use these rules!
    rules = await store.search_relevant_rules(document_text)

# Option 3: Extend the store with more rules
for rule in custom_rules:
    store.add_rule(rule)
    """)

