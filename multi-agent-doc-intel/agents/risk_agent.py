"""
Risk & Open-Issues Agent — identifies unresolved questions, missing data,
assumptions, and potential risks using the full accumulated context.
"""

from __future__ import annotations

import config
from agents.base_agent import BaseAgent


class RiskAgent(BaseAgent):

    @property
    def name(self) -> str:
        return config.RISK_AGENT

    @property
    def role(self) -> str:
        return "Risk & Issues Analyst"

    @property
    def goal(self) -> str:
        return (
            "Identify all unresolved questions, missing data, implicit "
            "assumptions, and potential risks in the document."
        )

    @property
    def prompt_file(self) -> str:
        return "risk_prompt.txt"

    # ── task construction ────────────────────────────────────────────────

    def _build_task_description(self, context: dict) -> str:
        doc_text = context["raw_document"]
        summary = context.get("summary", "Not available.")
        actions = context.get("action_items", [])

        # format action items as readable text for the agent
        if actions:
            action_lines = []
            for i, a in enumerate(actions, 1):
                owner = a.get("owner") or "unassigned"
                deadline = a.get("deadline") or "no deadline"
                deps = ", ".join(a.get("dependencies", [])) or "none"
                action_lines.append(
                    f"  {i}. [{a.get('priority','?').upper()}] {a.get('task','')} "
                    f"(owner: {owner}, deadline: {deadline}, deps: {deps})"
                )
            action_block = "\n".join(action_lines)
        else:
            action_block = "  No action items were extracted."

        return (
            f"Analyze the following document for risks, open questions, and assumptions.\n\n"
            f"PRIOR CONTEXT:\n"
            f"  Summary: {summary}\n\n"
            f"  Extracted Action Items:\n{action_block}\n\n"
            f"--- DOCUMENT START ---\n{doc_text}\n--- DOCUMENT END ---"
        )
