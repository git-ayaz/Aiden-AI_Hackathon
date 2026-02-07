"""
Context-Aware Summary Agent — generates a concise summary preserving
intent, constraints, and critical decisions.
"""

from __future__ import annotations

import config
from agents.base_agent import BaseAgent
from utils.chunker import Chunk
from utils import logger


class SummaryAgent(BaseAgent):

    @property
    def name(self) -> str:
        return config.SUMMARY_AGENT

    @property
    def role(self) -> str:
        return "Senior Document Analyst"

    @property
    def goal(self) -> str:
        return (
            "Produce a concise summary of the document that "
            "preserves intent, constraints, and critical decisions."
        )

    @property
    def prompt_file(self) -> str:
        return "summary_prompt.txt"

    def _build_task_description(self, context: dict) -> str:
        chunks: list[Chunk] = context.get("chunks", [])

        if len(chunks) <= 1:
            doc_text = context["raw_document"]
            return (
                f"Analyze the following document and produce a summary.\n\n"
                f"--- DOCUMENT START ---\n{doc_text}\n--- DOCUMENT END ---"
            )

        parts = []
        for c in chunks:
            parts.append(f"--- CHUNK {c.index + 1}/{c.total} ---\n{c.text}")
        joined = "\n\n".join(parts)
        return (
            f"The document has been split into {len(chunks)} chunks. "
            f"Synthesize a single unified summary.\n\n{joined}"
        )

    def run(self, context: dict) -> dict:
        chunks: list[Chunk] = context.get("chunks", [])

        if len(chunks) <= 1:
            return super().run(context)

        # Phase 1: summarize each chunk
        logger.agent_start(f"{self.name} (multi-chunk: {len(chunks)} chunks)")
        chunk_summaries = []
        for c in chunks:
            logger.info(f"  Summarizing chunk {c.index + 1}/{c.total}...")
            single_ctx = {"raw_document": c.text, "chunks": [c]}
            result = super().run(single_ctx)
            chunk_summaries.append(result.get("summary", ""))

        # Phase 2: merge
        logger.info("  Merging chunk summaries...")
        merge_ctx = {
            "raw_document": (
                "Below are section summaries of a long document. "
                "Produce ONE unified summary.\n\n"
                + "\n\n".join(
                    f"[Section {i+1}]: {s}" for i, s in enumerate(chunk_summaries)
                )
            ),
            "chunks": [],
        }
        merged = super().run(merge_ctx)
        logger.agent_done(self.name, "merged from chunks")
        return merged
