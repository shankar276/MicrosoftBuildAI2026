"""
Report generation and export module
Handles saving and formatting audit reports in JSON, PDF, and HTML formats
"""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime
from config import Config
from audit_orchestrator import AuditReport


class ReportGenerator:
    """Generate and export audit reports in various formats"""

    def __init__(self):
        Config.ensure_directories()

    def save_json_report(self, report: AuditReport) -> str:
        """Save report as JSON"""
        report_dict = {
            "document_name": report.document_name,
            "timestamp": report.timestamp,
            "overall_risk_level": report.overall_risk_level,
            "compliance_score": report.compliance_score,
            "total_findings": report.total_findings,
            "critical_findings": report.critical_findings,
            "high_findings": report.high_findings,
            "medium_findings": report.medium_findings,
            "low_findings": report.low_findings,
            "findings": [
                {
                    "rule_id": f.rule_id,
                    "rule_text": f.rule_text,
                    "severity": f.severity,
                    "status": f.status,
                    "reason": f.reason,
                    "evidence": f.evidence
                }
                for f in report.findings
            ],
            "recommendations": report.recommendations,
            "raw_analysis": report.raw_analysis
        }

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        doc_name = Path(report.document_name).stem
        filename = f"{doc_name}_audit_{timestamp}.json"
        filepath = Path(Config.REPORTS_DIR) / filename

        # Save to file
        with open(filepath, "w") as f:
            json.dump(report_dict, f, indent=2)

        return str(filepath)

    def save_text_report(self, report: AuditReport) -> str:
        """Save report as text file"""
        text_content = report.raw_analysis

        text_content += "\n\nRECOMMENDATIONS\n" + "=" * 60 + "\n"
        for i, rec in enumerate(report.recommendations, 1):
            text_content += f"{i}. {rec}\n"

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        doc_name = Path(report.document_name).stem
        filename = f"{doc_name}_audit_{timestamp}.txt"
        filepath = Path(Config.REPORTS_DIR) / filename

        # Save to file
        with open(filepath, "w") as f:
            f.write(text_content)

        return str(filepath)

    def save_html_report(self, report: AuditReport) -> str:
        """Save report as HTML"""

        # Determine risk color
        risk_colors = {
            "CRITICAL": "#dc3545",
            "HIGH": "#fd7e14",
            "MEDIUM": "#ffc107",
            "LOW": "#28a745"
        }
        risk_color = risk_colors.get(report.overall_risk_level, "#6c757d")

        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Audit Report - {report.document_name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid {risk_color};
            padding-bottom: 10px;
        }}
        .risk-badge {{
            display: inline-block;
            background-color: {risk_color};
            color: white;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
            margin-right: 10px;
        }}
        .score {{
            font-size: 36px;
            font-weight: bold;
            color: {risk_color};
        }}
        .summary {{
            display: grid;
            grid-template-columns: 1fr 1fr 1fr 1fr;
            gap: 15px;
            margin-bottom: 30px;
        }}
        .summary-item {{
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 4px;
            text-align: center;
        }}
        .summary-value {{
            font-size: 24px;
            font-weight: bold;
            color: {risk_color};
        }}
        .summary-label {{
            color: #666;
            font-size: 12px;
            margin-top: 5px;
        }}
        .findings {{
            margin-top: 30px;
        }}
        .finding {{
            margin-bottom: 20px;
            padding: 15px;
            border-left: 4px solid {risk_color};
            background-color: #f8f9fa;
        }}
        .finding.critical {{
            border-left-color: #dc3545;
            background-color: #f8d7da;
        }}
        .finding.high {{
            border-left-color: #fd7e14;
            background-color: #fff3cd;
        }}
        .finding.medium {{
            border-left-color: #ffc107;
            background-color: #fffaec;
        }}
        .finding.low {{
            border-left-color: #28a745;
            background-color: #e8f5e9;
        }}
        .finding-title {{
            font-weight: bold;
            margin-bottom: 10px;
        }}
        .finding-severity {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 12px;
            font-weight: bold;
            margin-right: 10px;
        }}
        .finding-severity.critical {{
            background-color: #dc3545;
            color: white;
        }}
        .finding-severity.high {{
            background-color: #fd7e14;
            color: white;
        }}
        .finding-severity.medium {{
            background-color: #ffc107;
            color: #333;
        }}
        .finding-severity.low {{
            background-color: #28a745;
            color: white;
        }}
        .recommendations {{
            background-color: #e3f2fd;
            padding: 20px;
            border-radius: 4px;
            margin-top: 30px;
        }}
        .recommendations h3 {{
            color: #1976d2;
            margin-top: 0;
        }}
        .recommendations ul {{
            margin: 10px 0;
            padding-left: 20px;
        }}
        .recommendations li {{
            margin-bottom: 8px;
        }}
        .footer {{
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 50px;
            border-top: 1px solid #ddd;
            padding-top: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📋 Document Audit Report</h1>
        <p><strong>Document:</strong> {report.document_name}</p>
        <p><strong>Generated:</strong> {report.timestamp}</p>
        
        <div style="margin-top: 20px;">
            <span class="risk-badge">{report.overall_risk_level} RISK</span>
            <div style="margin-top: 20px;">
                <div>Compliance Score:</div>
                <div class="score">{report.compliance_score:.1f}/100</div>
            </div>
        </div>
        
        <div class="summary">
            <div class="summary-item">
                <div class="summary-value">{report.total_findings}</div>
                <div class="summary-label">Total Findings</div>
            </div>
            <div class="summary-item">
                <div class="summary-value" style="color: #dc3545;">{report.critical_findings}</div>
                <div class="summary-label">Critical</div>
            </div>
            <div class="summary-item">
                <div class="summary-value" style="color: #fd7e14;">{report.high_findings}</div>
                <div class="summary-label">High</div>
            </div>
            <div class="summary-item">
                <div class="summary-value" style="color: #28a745;">{report.medium_findings + report.low_findings}</div>
                <div class="summary-label">Medium/Low</div>
            </div>
        </div>
        
        <div class="findings">
            <h2>Detailed Findings</h2>
"""

        if report.findings:
            for finding in report.findings:
                html_content += f"""
            <div class="finding {finding.severity.lower()}">
                <div class="finding-title">
                    <span class="finding-severity {finding.severity.lower()}">{finding.severity.upper()}</span>
                    {finding.rule_text}
                </div>
                <div><strong>Status:</strong> {finding.status}</div>
                <div><strong>Reason:</strong> {finding.reason}</div>
                <div><strong>Evidence:</strong> {finding.evidence}</div>
            </div>
"""
        else:
            html_content += "<p>✅ No findings - document appears compliant</p>"

        html_content += """
        </div>
        
        <div class="recommendations">
            <h3>📌 Recommendations</h3>
            <ul>
"""

        for rec in report.recommendations:
            html_content += f"<li>{rec}</li>"

        html_content += f"""
            </ul>
        </div>
        
        <div class="footer">
            <p>This audit report was generated by the Document Audit System</p>
            <p>Generated on {report.timestamp}</p>
        </div>
    </div>
</body>
</html>
"""

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        doc_name = Path(report.document_name).stem
        filename = f"{doc_name}_audit_{timestamp}.html"
        filepath = Path(Config.REPORTS_DIR) / filename

        # Save to file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)

        return str(filepath)


async def generate_and_save_reports(report: AuditReport) -> dict:
    """Generate all report formats and save them"""
    generator = ReportGenerator()

    results = {
        "json": generator.save_json_report(report),
        "text": generator.save_text_report(report),
        "html": generator.save_html_report(report)
    }

    return results

