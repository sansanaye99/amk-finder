import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Models
LLAMA_MODEL     = os.getenv("LLAMA_MODEL",     "llama3.2")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
GROQ_API_KEY    = os.getenv("GROQ_API_KEY",    "")

# Paths
CHROMA_DIR   = str(BASE_DIR / os.getenv("CHROMA_DIR",   "chroma_db"))
CSV_DATA_DIR = str(BASE_DIR / "data" / "csv_data")
PDF_DATA_DIR = str(BASE_DIR / "data" / "pdf_data")

# RAG settings
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "10"))
CHUNK_SIZE    = int(os.getenv("CHUNK_SIZE",    "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

# LLM settings
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))
LLM_MAX_TOKENS  = int(os.getenv("LLM_MAX_TOKENS",    "512"))

# Web search
WEB_SEARCH_TIMEOUT     = int(os.getenv("WEB_SEARCH_TIMEOUT",     "4"))
WEB_SEARCH_MAX_RESULTS = int(os.getenv("WEB_SEARCH_MAX_RESULTS", "3"))
WEB_CACHE_TTL          = int(os.getenv("WEB_CACHE_TTL",          "300"))
