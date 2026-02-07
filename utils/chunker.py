"""
Document chunker — splits long text into overlapping, word-bounded segments
while preserving sentence boundaries.

Uses a word-based token approximation (1 token ≈ 0.75 words)
to avoid depending on external encoding downloads.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from config import CHUNK_SIZE, CHUNK_OVERLAP


@dataclass
class Chunk:
    """One segment of a larger document."""
    index: int
    total: int
    text: str
    token_count: int


# ── helpers ──────────────────────────────────────────────────────────────

_SENT_RE = re.compile(r'(?<=[.!?])\s+(?=[A-Z"\'])')
WORDS_PER_TOKEN = 0.75  # conservative approximation


def _sentences(text: str) -> list[str]:
    """Split text into sentences (good-enough heuristic)."""
    parts = _SENT_RE.split(text.strip())
    return [p.strip() for p in parts if p.strip()]


def _estimate_tokens(text: str) -> int:
    """Estimate token count from word count."""
    return int(len(text.split()) / WORDS_PER_TOKEN)


# ── public API ───────────────────────────────────────────────────────────

def count_tokens(text: str) -> int:
    """Return estimated token count."""
    return _estimate_tokens(text)


def chunk_document(
    text: str,
    max_tokens: int = CHUNK_SIZE,
    overlap_tokens: int = CHUNK_OVERLAP,
) -> list[Chunk]:
    """
    Split *text* into token-bounded chunks with sentence-level granularity
    and configurable overlap.  Returns a single-element list for short docs.
    """
    total_tokens = _estimate_tokens(text)

    if total_tokens <= max_tokens:
        return [Chunk(index=0, total=1, text=text, token_count=total_tokens)]

    sentences = _sentences(text)
    chunks: list[Chunk] = []
    current_sents: list[str] = []
    current_tokens = 0

    for sent in sentences:
        sent_tokens = _estimate_tokens(sent)

        if current_tokens + sent_tokens > max_tokens and current_sents:
            chunk_text = " ".join(current_sents)
            chunks.append(Chunk(
                index=len(chunks), total=0,
                text=chunk_text,
                token_count=_estimate_tokens(chunk_text),
            ))

            # overlap: keep trailing sentences within budget
            overlap_sents: list[str] = []
            overlap_tok = 0
            for s in reversed(current_sents):
                st = _estimate_tokens(s)
                if overlap_tok + st > overlap_tokens:
                    break
                overlap_sents.insert(0, s)
                overlap_tok += st

            current_sents = overlap_sents
            current_tokens = overlap_tok

        current_sents.append(sent)
        current_tokens += sent_tokens

    if current_sents:
        chunk_text = " ".join(current_sents)
        chunks.append(Chunk(
            index=len(chunks), total=0,
            text=chunk_text,
            token_count=_estimate_tokens(chunk_text),
        ))

    for c in chunks:
        c.total = len(chunks)

    return chunks
