"""
Central configuration — loads .env and exposes project-wide constants.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ── Paths ────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
PROMPTS_DIR = BASE_DIR / "prompts"
SCHEMAS_DIR = BASE_DIR / "schemas"
OUTPUTS_DIR = BASE_DIR / "outputs"
SAMPLE_DOCS_DIR = BASE_DIR / "tests" / "sample_documents"

# ── Load .env ────────────────────────────────────────────────────────────
load_dotenv(BASE_DIR / ".env")

# ── LLM ──────────────────────────────────────────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o")
MODEL_TEMPERATURE = float(os.getenv("MODEL_TEMPERATURE", "0.2"))
MODEL_MAX_TOKENS = int(os.getenv("MODEL_MAX_TOKENS", "4096"))

# ── Chunking ─────────────────────────────────────────────────────────────
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "3000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))

# ── Agent Identities ─────────────────────────────────────────────────────
SUMMARY_AGENT = "Context-Aware Summary Agent"
ACTION_AGENT = "Action & Dependency Extraction Agent"
RISK_AGENT = "Risk & Open-Issues Agent"

# ── Thresholds ───────────────────────────────────────────────────────────
MIN_DOCUMENT_WORDS = 100
OUTPUT_SCHEMA_PATH = SCHEMAS_DIR / "output_schema.json"


def validate_config() -> bool:
    """Quick sanity check — call at startup."""
    ok = True
    if not OPENAI_API_KEY or OPENAI_API_KEY == "your-openai-api-key-here":
        print("  ⚠  OPENAI_API_KEY not set in .env")
        ok = False
    if not PROMPTS_DIR.exists():
        print(f"  ⚠  Prompts dir missing: {PROMPTS_DIR}")
        ok = False
    if not SCHEMAS_DIR.exists():
        print(f"  ⚠  Schemas dir missing: {SCHEMAS_DIR}")
        ok = False
    if ok:
        print("  ✅ Config valid")
        print(f"     Model     : {MODEL_NAME}")
        print(f"     Chunk size: {CHUNK_SIZE} tokens  |  Overlap: {CHUNK_OVERLAP}")
    return ok


if __name__ == "__main__":
    validate_config()
