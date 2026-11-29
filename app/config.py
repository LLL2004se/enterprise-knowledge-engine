from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
DATA_DIR = ROOT / "data"
DOCS_DIR = DATA_DIR / "documents"
CATALOG_PATH = DATA_DIR / "service_catalog.csv"
GRAPH_PATH = DATA_DIR / "knowledge_graph.json"
INDEX_DIR = DATA_DIR / "indexes"
USE_SENTENCE_TRANSFORMERS = os.getenv("USE_SENTENCE_TRANSFORMERS", "false").lower() == "true"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
EMBEDDING_CACHE = os.getenv("EMBEDDING_CACHE", "true").lower() == "true"
DENSE_CANDIDATES = int(os.getenv("DENSE_CANDIDATES", "30"))
LEXICAL_CANDIDATES = int(os.getenv("LEXICAL_CANDIDATES", "30"))
RRF_K = int(os.getenv("RRF_K", "60"))
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "").rstrip("/")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")


# Phase 4: Cross-Encoder Reranking

RERANKER_ENABLED = (
    os.getenv("RERANKER_ENABLED", "false").lower() == "true"
)

CROSS_ENCODER_MODEL = os.getenv(
    "CROSS_ENCODER_MODEL",
    "cross-encoder/ms-marco-MiniLM-L-6-v2",
)

RERANKER_CANDIDATES = int(
    os.getenv("RERANKER_CANDIDATES", "20")
)
