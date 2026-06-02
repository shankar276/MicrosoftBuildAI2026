# Configuration for document audit system
# For Phase 1 (local development), use GitHub Models or Ollama
# For Phase 2 (Azure deployment), configure these with real credentials

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration management for the audit system"""

    # LLM Configuration (Phase 1: GitHub Models or Ollama)
    # For Phase 1, you can set these to use:
    # - GitHub Models API with free access to GPT-4o
    # - Or Ollama with a local model like llama2

    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "github_models")  # Options: github_models, ollama, azure
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")
    LLM_API_KEY = os.getenv("LLM_API_KEY", "")

    # Azure Document Intelligence (Phase 2)
    DOCUMENT_INTELLIGENCE_ENDPOINT = os.getenv("DOCUMENT_INTELLIGENCE_ENDPOINT", "")
    DOCUMENT_INTELLIGENCE_KEY = os.getenv("DOCUMENT_INTELLIGENCE_KEY", "")

    # Azure AI Search (Phase 2)
    SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT", "")
    SEARCH_KEY = os.getenv("SEARCH_KEY", "")
    SEARCH_INDEX_NAME = os.getenv("SEARCH_INDEX_NAME", "compliance-rules")

    # Azure OpenAI (Phase 2 - optional, can use GitHub Models instead)
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY", "")
    AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

    # Application settings
    PDF_UPLOAD_DIR = os.getenv("PDF_UPLOAD_DIR", "./uploads")
    REPORTS_DIR = os.getenv("REPORTS_DIR", "./reports")
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "2000"))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))

    @staticmethod
    def ensure_directories():
        """Create necessary directories if they don't exist"""
        os.makedirs(Config.PDF_UPLOAD_DIR, exist_ok=True)
        os.makedirs(Config.REPORTS_DIR, exist_ok=True)

