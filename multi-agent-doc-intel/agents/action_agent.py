"""
Action & Dependency Extraction Agent — extracts structured action items
with owners, deadlines, priorities, and dependencies.
"""

from __future__ import annotations

import config
from agents.base_agent import BaseAgent


class ActionAgent(BaseAgent):

    @property
    def name(self) -> str:
        return config.ACTION_AGENT

    @property
    def role(self) -> str:
        return "Action Item Extraction Specialist"

    @property
    def goal(self) -> str:
        return (
            "Extract every actionable task from the document with structured "
            "metadata including owners, deadlines, priorities, and dependencies."
        )

    @property
    def prompt_file(self) -> str:
        return "action_prompt.txt"

    # ── task construction ────────────────────────────────────────────────

    def _build_task_description(self, context: dict) -> str:
        doc_text = context["raw_document"]
        summary = context.get("summary", "Not available.")

        return (
            f"Extract all action items from the following document.\n\n"
            f"DOCUMENT SUMMARY (from prior agent):\n{summary}\n\n"
            f"--- DOCUMENT START ---\n{doc_text}\n--- DOCUMENT END ---"
        )
