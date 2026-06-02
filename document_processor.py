"""
Document processing module for extracting text and structure from PDFs.
Supports both Azure Document Intelligence and local PDF processing.
"""

import asyncio
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict
from config import Config


@dataclass
class DocumentAnalysis:
    """Structured output from document analysis"""
    file_name: str
    raw_text: str
    tables: List[Dict[str, Any]]
    checkboxes: Dict[str, bool]
    form_fields: Dict[str, str]
    confidence_score: float
    page_count: int

    def to_dict(self) -> Dict:
        return asdict(self)


class DocumentProcessor:
    """
    Processes documents to extract text, tables, and form structures.
    For Phase 1: Uses local PDF parsing (PyPDF2, pdfplumber)
    For Phase 2: Can integrate Azure Document Intelligence for advanced parsing
    """

    def __init__(self):
        self.use_azure = bool(Config.DOCUMENT_INTELLIGENCE_ENDPOINT)
        if self.use_azure:
            try:
                from azure.ai.documentintelligence import DocumentIntelligenceClient
                from azure.core.credentials import AzureKeyCredential

                self.client = DocumentIntelligenceClient(
                    endpoint=Config.DOCUMENT_INTELLIGENCE_ENDPOINT,
                    credential=AzureKeyCredential(Config.DOCUMENT_INTELLIGENCE_KEY)
                )
            except ImportError:
                print("Azure Document Intelligence not installed. Using local PDF parsing.")
                self.use_azure = False

        # For Phase 1 local parsing
        try:
            import pdfplumber
            self.pdfplumber = pdfplumber
            self.has_pdfplumber = True
        except ImportError:
            self.has_pdfplumber = False
            print("pdfplumber not installed. Install it with: pip install pdfplumber")

    async def process_document(self, file_path: str) -> DocumentAnalysis:
        """
        Process a document and extract structured information.

        Args:
            file_path: Path to the PDF file

        Returns:
            DocumentAnalysis object with extracted content
        """
        file_path = Path(file_path)

        if self.use_azure:
            return await self._process_with_azure(file_path)
        elif self.has_pdfplumber:
            return await self._process_with_pdfplumber(file_path)
        else:
            raise RuntimeError("No PDF processing library available. Install pdfplumber.")

    async def _process_with_azure(self, file_path: Path) -> DocumentAnalysis:
        """Process document using Azure Document Intelligence"""
        # This will be used in Phase 2
        # Convert to async by running in executor
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self._process_with_azure_sync,
            file_path
        )

    def _process_with_azure_sync(self, file_path: Path) -> DocumentAnalysis:
        """Synchronous Azure processing"""
        try:
            from azure.ai.documentintelligence.models import AnalyzeDocumentRequest

            with open(file_path, "rb") as f:
                poller = self.client.begin_analyze_document(
                    "prebuilt-document",
                    analyze_request=AnalyzeDocumentRequest(base64_source=f.read())
                )
                result = poller.result()

            # Extract text
            raw_text = "\n".join([p.content for p in result.paragraphs]) if result.paragraphs else ""

            # Extract tables
            tables = []
            if result.tables:
                for table in result.tables:
                    table_data = {
                        "rows": table.row_count,
                        "cols": table.column_count,
                        "cells": [
                            {
                                "row": cell.row_index,
                                "col": cell.column_index,
                                "content": cell.content
                            }
                            for cell in table.cells
                        ]
                    }
                    tables.append(table_data)

            # Extract form fields
            form_fields = {}
            if result.key_value_pairs:
                for kv in result.key_value_pairs:
                    key = kv.key.content if kv.key else "unknown"
                    value = kv.value.content if kv.value else ""
                    form_fields[key] = value

            return DocumentAnalysis(
                file_name=file_path.name,
                raw_text=raw_text,
                tables=tables,
                checkboxes={},
                form_fields=form_fields,
                confidence_score=0.95,
                page_count=len(result.pages) if result.pages else 1
            )
        except Exception as e:
            raise RuntimeError(f"Azure Document Intelligence processing failed: {str(e)}")

    async def _process_with_pdfplumber(self, file_path: Path) -> DocumentAnalysis:
        """Process document using pdfplumber for Phase 1 local development"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self._process_with_pdfplumber_sync,
            file_path
        )

    def _process_with_pdfplumber_sync(self, file_path: Path) -> DocumentAnalysis:
        """Synchronous pdfplumber processing"""
        try:
            with self.pdfplumber.open(file_path) as pdf:
                raw_text_parts = []
                tables = []
                page_count = len(pdf.pages)

                for page in pdf.pages:
                    # Extract text
                    text = page.extract_text()
                    if text:
                        raw_text_parts.append(text)

                    # Extract tables
                    page_tables = page.extract_tables()
                    if page_tables:
                        for table in page_tables:
                            tables.append({
                                "rows": len(table),
                                "cols": len(table[0]) if table else 0,
                                "data": table
                            })

                raw_text = "\n".join(raw_text_parts)

                return DocumentAnalysis(
                    file_name=file_path.name,
                    raw_text=raw_text,
                    tables=tables,
                    checkboxes={},
                    form_fields={},
                    confidence_score=0.85,
                    page_count=page_count
                )
        except Exception as e:
            raise RuntimeError(f"PDF processing failed: {str(e)}")


# Global processor instance
_processor: Optional[DocumentProcessor] = None


async def get_processor() -> DocumentProcessor:
    """Get or create the document processor instance"""
    global _processor
    if _processor is None:
        _processor = DocumentProcessor()
    return _processor

