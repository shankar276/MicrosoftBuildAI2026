"""
Semantic Kernel Orchestration Module
Coordinates the entire audit pipeline using Microsoft's Semantic Kernel framework.
Implements: Ingest → Process → Reason → Act
"""

import asyncio
import json
from typing import Optional, Dict, Any, List
from datetime import datetime
from dataclasses import dataclass, asdict
from pathlib import Path

from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion
from semantic_kernel.connectors.ai.open_ai import AzureOpenAIChatCompletion
from semantic_kernel.connectors.ai.function_choice_behavior import FunctionChoiceBehavior
from semantic_kernel.functions.kernel_function_decorator import kernel_function
from semantic_kernel.functions.kernel_arguments import KernelArguments

from config import Config
from document_processor import get_processor, DocumentAnalysis
from compliance_store import get_compliance_store, ComplianceRule


@dataclass
class AuditFinding:
    """Represents a finding from the audit"""
    rule_id: str
    rule_text: str
    severity: str
    status: str  # pass, fail, warning, review
    reason: str
    evidence: str


@dataclass
class AuditReport:
    """Complete audit report for a document"""
    document_name: str
    timestamp: str
    overall_risk_level: str  # critical, high, medium, low
    compliance_score: float  # 0-100
    total_findings: int
    critical_findings: int
    high_findings: int
    medium_findings: int
    low_findings: int
    findings: List[AuditFinding]
    recommendations: List[str]
    raw_analysis: str


class AuditPlugin:
    """
    Semantic Kernel plugin for document audit functionality.
    Registered with the kernel to enable multi-step reasoning.
    """

    @kernel_function(
        description="Analyze document against a compliance rule",
        name="analyze_compliance"
    )
    async def analyze_compliance(
        self,
        document_text: str,
        rule_text: str,
        audit_question: str
    ) -> str:
        """Analyze if document is compliant with a rule"""
        # This is called by the LLM during reasoning
        if not document_text or not rule_text:
            return "INSUFFICIENT_DATA"

        # For Phase 1, return a simple assessment that the LLM can reason about
        has_rule_keywords = any(
            word.lower() in document_text.lower()
            for word in rule_text.lower().split()
            if len(word) > 4
        )

        return "POTENTIALLY_COMPLIANT" if has_rule_keywords else "REVIEW_REQUIRED"

    @kernel_function(
        description="Generate recommendations based on findings",
        name="generate_recommendation"
    )
    async def generate_recommendation(
        self,
        finding_summary: str,
        severity: str
    ) -> str:
        """Generate a recommendation for a specific finding"""
        recommendations = {
            "critical": f"URGENT: {finding_summary}. Immediate action required.",
            "high": f"IMPORTANT: {finding_summary}. Action required before processing.",
            "medium": f"RECOMMENDED: {finding_summary}. Review and address.",
            "low": f"INFORMATIONAL: {finding_summary}. Consider for improvement."
        }
        return recommendations.get(severity.lower(), "Review this finding.")


class DocumentAuditOrchestrator:
    """
    Main orchestrator using Semantic Kernel.
    Implements the complete audit pipeline:
    1. Ingest: Load document via DocumentProcessor
    2. Process: Extract text, tables, structure
    3. Reason: Use LLM to analyze against compliance rules
    4. Act: Generate audit report with findings and recommendations
    """

    def __init__(self):
        self.kernel = self._setup_kernel()

    def _setup_kernel(self) -> Kernel:
        """
        Set up Semantic Kernel with the appropriate LLM connector.
        For Phase 1: Uses GitHub Models or Ollama
        For Phase 2: Uses Azure OpenAI
        """
        kernel = Kernel()

        # Add the audit plugin
        kernel.add_plugin(AuditPlugin(), plugin_name="audit")

        # Configure LLM based on settings
        if Config.LLM_PROVIDER == "azure":
            # Phase 2: Azure OpenAI
            kernel.add_service(
                AzureOpenAIChatCompletion(
                    deployment_id=Config.AZURE_OPENAI_DEPLOYMENT,
                    endpoint=Config.AZURE_OPENAI_ENDPOINT,
                    api_key=Config.AZURE_OPENAI_KEY,
                )
            )
        else:
            # Phase 1: GitHub Models or other OpenAI-compatible endpoint
            kernel.add_service(
                OpenAIChatCompletion(
                    model_id=Config.LLM_MODEL,
                    api_key=Config.LLM_API_KEY,
                )
            )

        return kernel

    async def audit_document(self, file_path: str) -> AuditReport:
        """
        Execute the complete audit pipeline for a document.

        Args:
            file_path: Path to the PDF document to audit

        Returns:
            AuditReport with findings and risk assessment
        """
        print(f"\n📋 Starting audit for: {file_path}")

        # Step 1: INGEST - Load and process document
        print("  ▶ Step 1: Processing document...")
        processor = await get_processor()
        try:
            doc_analysis = await processor.process_document(file_path)
        except Exception as e:
            print(f"  ✗ Document processing failed: {e}")
            raise

        print(f"  ✓ Document processed: {doc_analysis.page_count} pages, {len(doc_analysis.raw_text)} chars")

        # Step 2: PROCESS - Retrieve relevant compliance rules
        print("  ▶ Step 2: Finding relevant compliance rules...")
        store = await get_compliance_store()
        relevant_rules = await store.search_relevant_rules(
            doc_analysis.raw_text,
            top_k=5
        )
        print(f"  ✓ Found {len(relevant_rules)} relevant compliance rules")

        # Step 3: REASON - Use Semantic Kernel to analyze compliance
        print("  ▶ Step 3: Analyzing compliance with rules...")
        findings = await self._analyze_compliance(
            doc_analysis,
            relevant_rules
        )
        print(f"  ✓ Generated {len(findings)} audit findings")

        # Step 4: ACT - Generate comprehensive audit report
        print("  ▶ Step 4: Generating audit report...")
        report = self._generate_report(
            doc_analysis,
            findings,
            relevant_rules
        )
        print(f"  ✓ Report generated - Risk Level: {report.overall_risk_level}")

        return report

    async def _analyze_compliance(
        self,
        doc_analysis: DocumentAnalysis,
        rules: List[ComplianceRule]
    ) -> List[AuditFinding]:
        """
        Use Semantic Kernel to analyze document against compliance rules.
        """
        findings = []

        # Prepare the context for the LLM
        document_excerpt = doc_analysis.raw_text[:3000]  # First 3000 chars

        for rule in rules:
            try:
                # Create a prompt for the LLM to analyze this specific rule
                analysis_prompt = f"""
Analyze if the following document excerpt complies with this compliance rule.

RULE: {rule.rule_text}
AUDIT QUESTION: {rule.audit_question}
SEVERITY: {rule.severity}

DOCUMENT EXCERPT:
{document_excerpt}

Respond with:
1. COMPLIANCE_STATUS: (COMPLIANT, NON_COMPLIANT, or REVIEW_REQUIRED)
2. CONFIDENCE: (HIGH, MEDIUM, or LOW)
3. REASONING: (Brief explanation)
4. EVIDENCE: (Quote from document or statement)
"""

                # Call the LLM via Semantic Kernel
                result = await self.kernel.invoke_prompt(analysis_prompt)
                response = str(result).strip()

                # Parse the LLM response
                finding_status = self._parse_compliance_status(response)

                if finding_status != "COMPLIANT":
                    finding = AuditFinding(
                        rule_id=rule.id,
                        rule_text=rule.rule_text,
                        severity=rule.severity,
                        status=finding_status,
                        reason=self._extract_reasoning(response),
                        evidence=self._extract_evidence(response)
                    )
                    findings.append(finding)

            except Exception as e:
                print(f"    ⚠ Error analyzing rule {rule.id}: {e}")
                # Fallback: create a finding that requires manual review
                finding = AuditFinding(
                    rule_id=rule.id,
                    rule_text=rule.rule_text,
                    severity=rule.severity,
                    status="REVIEW_REQUIRED",
                    reason=f"Automated analysis failed: {str(e)}",
                    evidence="Manual review required"
                )
                findings.append(finding)

        return findings

    def _parse_compliance_status(self, response: str) -> str:
        """Extract compliance status from LLM response"""
        response_lower = response.lower()
        if "compliant" in response_lower and "non_compliant" not in response_lower:
            return "COMPLIANT"
        elif "non_compliant" in response_lower or "not compliant" in response_lower:
            return "NON_COMPLIANT"
        else:
            return "REVIEW_REQUIRED"

    def _extract_reasoning(self, response: str) -> str:
        """Extract reasoning section from LLM response"""
        if "REASONING:" in response:
            parts = response.split("REASONING:")
            if len(parts) > 1:
                reasoning = parts[1].split("\n")[0].strip()
                if "EVIDENCE:" in reasoning:
                    reasoning = reasoning.split("EVIDENCE:")[0].strip()
                return reasoning
        return "See evidence for details"

    def _extract_evidence(self, response: str) -> str:
        """Extract evidence section from LLM response"""
        if "EVIDENCE:" in response:
            parts = response.split("EVIDENCE:")
            if len(parts) > 1:
                return parts[1].strip()[:500]
        return "Not provided"

    def _generate_report(
        self,
        doc_analysis: DocumentAnalysis,
        findings: List[AuditFinding],
        rules: List[ComplianceRule]
    ) -> AuditReport:
        """Generate comprehensive audit report"""

        # Calculate compliance statistics
        critical_count = sum(1 for f in findings if f.severity == "critical")
        high_count = sum(1 for f in findings if f.severity == "high")
        medium_count = sum(1 for f in findings if f.severity == "medium")
        low_count = sum(1 for f in findings if f.severity == "low")

        # Calculate risk level
        if critical_count > 0:
            risk_level = "CRITICAL"
        elif high_count > 2:
            risk_level = "HIGH"
        elif high_count > 0 or medium_count > 3:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        # Calculate compliance score (0-100)
        total_rules = len(rules)
        compliant_rules = total_rules - len(findings)
        compliance_score = (compliant_rules / total_rules * 100) if total_rules > 0 else 100

        # Generate recommendations
        recommendations = self._generate_recommendations(findings)

        # Create analysis summary
        raw_analysis = self._create_analysis_summary(
            doc_analysis,
            findings,
            risk_level,
            compliance_score
        )

        return AuditReport(
            document_name=doc_analysis.file_name,
            timestamp=datetime.now().isoformat(),
            overall_risk_level=risk_level,
            compliance_score=compliance_score,
            total_findings=len(findings),
            critical_findings=critical_count,
            high_findings=high_count,
            medium_findings=medium_count,
            low_findings=low_count,
            findings=findings,
            recommendations=recommendations,
            raw_analysis=raw_analysis
        )

    def _generate_recommendations(self, findings: List[AuditFinding]) -> List[str]:
        """Generate actionable recommendations from findings"""
        recommendations = []

        critical_findings = [f for f in findings if f.severity == "critical"]
        if critical_findings:
            recommendations.append(
                f"🚨 CRITICAL: Address {len(critical_findings)} critical findings before proceeding"
            )
            for finding in critical_findings[:3]:
                recommendations.append(f"  - {finding.rule_text}")

        high_findings = [f for f in findings if f.severity == "high"]
        if high_findings:
            recommendations.append(
                f"⚠️  HIGH: Review and address {len(high_findings)} high-priority items"
            )

        if not findings:
            recommendations.append("✅ Document appears compliant with all reviewed rules")

        return recommendations

    def _create_analysis_summary(
        self,
        doc_analysis: DocumentAnalysis,
        findings: List[AuditFinding],
        risk_level: str,
        compliance_score: float
    ) -> str:
        """Create a text summary of the analysis"""
        summary = f"""
DOCUMENT AUDIT ANALYSIS REPORT
{'=' * 60}

Document: {doc_analysis.file_name}
Pages: {doc_analysis.page_count}
Analysis Confidence: {doc_analysis.confidence_score:.0%}

RISK ASSESSMENT
{'=' * 60}
Overall Risk Level: {risk_level}
Compliance Score: {compliance_score:.1f}/100
Total Findings: {len(findings)}

FINDINGS BREAKDOWN
{'=' * 60}
Critical Issues: {len([f for f in findings if f.severity == 'critical'])}
High Priority: {len([f for f in findings if f.severity == 'high'])}
Medium Priority: {len([f for f in findings if f.severity == 'medium'])}
Low Priority: {len([f for f in findings if f.severity == 'low'])}

DETAILED FINDINGS
{'=' * 60}
"""

        for i, finding in enumerate(findings, 1):
            summary += f"""
{i}. [{finding.severity.upper()}] {finding.rule_text}
   Status: {finding.status}
   Reason: {finding.reason}
   Evidence: {finding.evidence}
"""

        return summary


async def create_audit_orchestrator() -> DocumentAuditOrchestrator:
    """Factory function to create an audit orchestrator"""
    return DocumentAuditOrchestrator()

