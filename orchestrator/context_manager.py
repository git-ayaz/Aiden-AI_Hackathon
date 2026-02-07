"""
Context Manager — the shared memory layer between agents.

Each agent reads what prior agents have written and appends its own results.
The orchestrator passes this object through the pipeline.
"""

from __future__ import annotations

from datetime import datetime
from copy import deepcopy


class ContextManager:
    """Thread-safe-ish shared state for the agent pipeline."""

    def __init__(self, raw_document: str):
        self._store: dict = {
            "raw_document": raw_document,
            "chunks": [],
            "summary": None,
            "action_items": [],
            "open_questions": [],
            "risks": [],
            "agent_log": [],
        }

    # ── write ────────────────────────────────────────────────────────────

    def update(self, key: str, value, agent_name: str) -> None:
        """Store a value and log which agent wrote it."""
        self._store[key] = value
        self._store["agent_log"].append({
            "agent": agent_name,
            "key": key,
            "timestamp": datetime.now().isoformat(),
        })

    # ── read ─────────────────────────────────────────────────────────────

    def get(self, key: str, default=None):
        return self._store.get(key, default)

    def context_for_summary_agent(self) -> dict:
        """Summary agent only needs the raw text (and chunks if any)."""
        return {
            "raw_document": self._store["raw_document"],
            "chunks": self._store["chunks"],
        }

    def context_for_action_agent(self) -> dict:
        """Action agent gets raw text + summary from the prior agent."""
        return {
            "raw_document": self._store["raw_document"],
            "summary": self._store["summary"],
        }

    def context_for_risk_agent(self) -> dict:
        """Risk agent gets everything accumulated so far."""
        return {
            "raw_document": self._store["raw_document"],
            "summary": self._store["summary"],
            "action_items": self._store["action_items"],
        }

    # ── export ───────────────────────────────────────────────────────────

    def to_final_output(self) -> dict:
        """Assemble the unified output JSON from all agent contributions."""
        return {
            "summary": self._store["summary"],
            "action_items": self._store["action_items"],
            "open_questions": self._store["open_questions"],
            "risks": self._store["risks"],
        }

    @property
    def agent_log(self) -> list[dict]:
        return deepcopy(self._store["agent_log"])
