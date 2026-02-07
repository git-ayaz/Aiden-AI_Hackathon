"""
main.py — Entry point for the Multi-Agent Document Intelligence System.

Usage:
    python main.py                              # run with default sample document
    python main.py path/to/document.txt         # run with a custom document
    python main.py --help
"""

from __future__ import annotations

import sys
import json
from pathlib import Path

# ensure project root is on the path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import config
from orchestrator.coordinator import Coordinator
from utils import logger


def load_document(path: str | Path) -> str:
    """Read a plain-text document file."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Document not found: {p}")
    return p.read_text(encoding="utf-8").strip()


def main():
    # ── resolve input document ───────────────────────────────────────────
    if len(sys.argv) > 1 and sys.argv[1] != "--help":
        doc_path = sys.argv[1]
    else:
        if "--help" in sys.argv:
            print(__doc__)
            sys.exit(0)
        # default sample document
        doc_path = config.SAMPLE_DOCS_DIR / "meeting_transcript.txt"

    logger.header("Loading document")
    document_text = load_document(doc_path)
    logger.info(f"Source: {doc_path}")
    logger.info(f"Length: {len(document_text.split())} words")

    # ── validate config ──────────────────────────────────────────────────
    if not config.validate_config():
        logger.agent_error("Config", "Fix the issues above and retry.")
        sys.exit(1)

    # ── run pipeline ─────────────────────────────────────────────────────
    coordinator = Coordinator()
    result = coordinator.run(document_text)

    # ── print summary ────────────────────────────────────────────────────
    print("\n" + json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
