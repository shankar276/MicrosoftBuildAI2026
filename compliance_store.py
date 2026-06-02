"""
Compliance and Guidelines Vector Store
Handles storage and retrieval of compliance rules, regulatory checklists, and company guidelines.
For Phase 1: Uses in-memory storage with simple similarity search
For Phase 2: Integrates with Azure AI Search
"""

import json
import asyncio
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
from config import Config


@dataclass
class ComplianceRule:
    """Represents a compliance rule or guideline"""
    id: str
    category: str
    rule_text: str
    severity: str  # critical, high, medium, low
    audit_question: str


class ComplianceStore:
    """
    Stores and retrieves compliance rules.
    For Phase 1: In-memory storage
    For Phase 2: Can integrate with Azure AI Search for vector storage
    """

    def __init__(self):
        self.rules: Dict[str, ComplianceRule] = {}
        self.categories: Dict[str, List[str]] = {}  # category -> rule_ids
        self.use_azure_search = bool(Config.SEARCH_ENDPOINT)

        if self.use_azure_search:
            self._init_azure_search()

        # Initialize with sample compliance rules
        self._load_sample_rules()

    def _init_azure_search(self):
        """Initialize Azure AI Search client for Phase 2"""
        try:
            from azure.search.documents import SearchClient
            from azure.core.credentials import AzureKeyCredential

            self.search_client = SearchClient(
                endpoint=Config.SEARCH_ENDPOINT,
                index_name=Config.SEARCH_INDEX_NAME,
                credential=AzureKeyCredential(Config.SEARCH_KEY)
            )
        except ImportError:
            print("Azure Search SDK not available. Using in-memory storage.")
            self.use_azure_search = False

    def _load_sample_rules(self):
        """Load sample compliance rules for demonstration"""
        sample_rules = [
            ComplianceRule(
                id="rule_001",
                category="Financial",
                rule_text="All invoices must have a purchase order number",
                severity="high",
                audit_question="Does the document contain a valid PO number?"
            ),
            ComplianceRule(
                id="rule_002",
                category="Financial",
                rule_text="Invoice must be signed or have digital approval",
                severity="critical",
                audit_question="Is the invoice signed or approved?"
            ),
            ComplianceRule(
                id="rule_003",
                category="Financial",
                rule_text="Payment terms must be specified (Net 30, Net 60, etc.)",
                severity="high",
                audit_question="Are payment terms clearly stated?"
            ),
            ComplianceRule(
                id="rule_004",
                category="Contracts",
                rule_text="Contract must include authorized signatory",
                severity="critical",
                audit_question="Is the contract signed by authorized personnel?"
            ),
            ComplianceRule(
                id="rule_005",
                category="Contracts",
                rule_text="Contract must include termination clause",
                severity="high",
                audit_question="Does the contract have a termination clause?"
            ),
            ComplianceRule(
                id="rule_006",
                category="Contracts",
                rule_text="Contract term and renewal dates must be specified",
                severity="medium",
                audit_question="Are contract dates clearly defined?"
            ),
            ComplianceRule(
                id="rule_007",
                category="Data Privacy",
                rule_text="All documents containing employee PII must be marked confidential",
                severity="critical",
                audit_question="Is the document marked as confidential if it contains PII?"
            ),
            ComplianceRule(
                id="rule_008",
                category="Data Privacy",
                rule_text="Customer data must not be visible without redaction",
                severity="critical",
                audit_question="Are customer details properly redacted?"
            ),
            ComplianceRule(
                id="rule_009",
                category="Compliance",
                rule_text="All documents must include creation or last modification date",
                severity="medium",
                audit_question="Is the document dated?"
            ),
            ComplianceRule(
                id="rule_010",
                category="Compliance",
                rule_text="Document must indicate the department or business unit responsible",
                severity="medium",
                audit_question="Is the responsible department identified?"
            ),
        ]

        for rule in sample_rules:
            self.add_rule(rule)

    def add_rule(self, rule: ComplianceRule):
        """Add a compliance rule to the store"""
        self.rules[rule.id] = rule

        if rule.category not in self.categories:
            self.categories[rule.category] = []
        self.categories[rule.category].append(rule.id)

        if self.use_azure_search:
            self._add_rule_to_azure_search(rule)

    def _add_rule_to_azure_search(self, rule: ComplianceRule):
        """Add rule to Azure Search index (Phase 2)"""
        try:
            document = {
                "id": rule.id,
                "category": rule.category,
                "rule_text": rule.rule_text,
                "severity": rule.severity,
                "audit_question": rule.audit_question
            }
            # In Phase 2, upload to Azure Search
            # self.search_client.upload_documents([document])
        except Exception as e:
            print(f"Failed to add rule to Azure Search: {e}")

    async def search_relevant_rules(self, document_text: str, top_k: int = 5) -> List[ComplianceRule]:
        """
        Find the most relevant compliance rules for a document.
        For Phase 1: Simple keyword-based matching
        For Phase 2: Vector similarity search via Azure AI Search

        Args:
            document_text: The document content to search against
            top_k: Number of top results to return

        Returns:
            List of relevant ComplianceRule objects
        """
        if self.use_azure_search:
            return await self._search_azure_search(document_text, top_k)
        else:
            return await self._search_local(document_text, top_k)

    async def _search_azure_search(self, document_text: str, top_k: int) -> List[ComplianceRule]:
        """Search using Azure AI Search (Phase 2)"""
        # This would implement vector similarity search
        # For now, fallback to local search
        return await self._search_local(document_text, top_k)

    async def _search_local(self, document_text: str, top_k: int) -> List[ComplianceRule]:
        """Search locally using keyword matching"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self._search_local_sync,
            document_text,
            top_k
        )

    def _search_local_sync(self, document_text: str, top_k: int) -> List[ComplianceRule]:
        """Synchronous local keyword search"""
        # Simple TF-IDF style relevance scoring
        doc_words = set(document_text.lower().split())

        scored_rules: List[Tuple[ComplianceRule, float]] = []

        for rule in self.rules.values():
            rule_words = set(rule.rule_text.lower().split()) | set(rule.audit_question.lower().split())

            # Calculate Jaccard similarity
            if rule_words:
                intersection = len(doc_words & rule_words)
                union = len(doc_words | rule_words)
                similarity = intersection / union if union > 0 else 0.0

                scored_rules.append((rule, similarity))

        # Sort by score and return top_k
        scored_rules.sort(key=lambda x: x[1], reverse=True)
        return [rule for rule, _ in scored_rules[:top_k]]

    def get_rules_by_category(self, category: str) -> List[ComplianceRule]:
        """Get all rules in a specific category"""
        rule_ids = self.categories.get(category, [])
        return [self.rules[rid] for rid in rule_ids if rid in self.rules]

    def get_all_rules(self) -> List[ComplianceRule]:
        """Get all compliance rules"""
        return list(self.rules.values())


# Global store instance
_store: Optional[ComplianceStore] = None


async def get_compliance_store() -> ComplianceStore:
    """Get or create the compliance store instance"""
    global _store
    if _store is None:
        _store = ComplianceStore()
    return _store

