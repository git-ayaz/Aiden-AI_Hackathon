"""
Central Coordinator — runs agents in sequence, manages context flow,
handles errors, and produces the final output.
"""

from __future__ import annotations

import time

import config
from agents.summary_agent import SummaryAgent
from agents.action_agent import ActionAgent
from agents.risk_agent import RiskAgent
from orchestrator.context_manager import ContextManager
from orchestrator.output_aggregator import OutputAggregator
from utils.chunker import chunk_document, count_tokens
from utils import logger


class Coordinator:
    """Runs the three-agent pipeline end to end."""

    MAX_RETRIES = 2

    def __init__(self):
        self.summary_agent = SummaryAgent()
        self.action_agent = ActionAgent()
        self.risk_agent = RiskAgent()
        self.aggregator = OutputAggregator()

    def run(self, document_text: str, save: bool = True) -> dict:
        """
        Full pipeline:
          1. Validate + chunk input
          2. Summary Agent
          3. Action Agent  (receives summary)
          4. Risk Agent    (receives summary + actions)
          5. Aggregate + validate + save
        """
        start = time.time()
        logger.header("Multi-Agent Document Intelligence Pipeline")

        # ── 1. Input validation & chunking ───────────────────────────────
        word_count = len(document_text.split())
        token_count = count_tokens(document_text)
        logger.info(f"Document: {word_count} words | {token_count} tokens")

        if word_count < config.MIN_DOCUMENT_WORDS:
            logger.info(
                f"⚠ Document below {config.MIN_DOCUMENT_WORDS}-word recommendation "
                f"({word_count} words). Proceeding anyway."
            )

        ctx = ContextManager(document_text)
        chunks = chunk_document(document_text)
        ctx.update("chunks", chunks, "coordinator")
        logger.info(f"Chunked into {len(chunks)} segment(s)")

        # ── 2. Summary Agent ─────────────────────────────────────────────
        summary_result = self._run_agent_safe(
            self.summary_agent,
            ctx.context_for_summary_agent(),
        )
        ctx.update("summary", summary_result.get("summary"), self.summary_agent.name)

        # ── 3. Action Agent ──────────────────────────────────────────────
        action_result = self._run_agent_safe(
            self.action_agent,
            ctx.context_for_action_agent(),
        )
        ctx.update(
            "action_items",
            action_result.get("action_items", []),
            self.action_agent.name,
        )

        # ── 4. Risk Agent ────────────────────────────────────────────────
        risk_result = self._run_agent_safe(
            self.risk_agent,
            ctx.context_for_risk_agent(),
        )
        ctx.update(
            "open_questions",
            risk_result.get("open_questions", []),
            self.risk_agent.name,
        )
        ctx.update(
            "risks",
            risk_result.get("risks", []),
            self.risk_agent.name,
        )

        # ── 5. Aggregate ─────────────────────────────────────────────────
        output = self.aggregator.aggregate(ctx)

        if save:
            self.aggregator.save(output)

        elapsed = time.time() - start
        logger.success(f"Pipeline complete in {elapsed:.1f}s")

        return output

    def _run_agent_safe(self, agent, context: dict) -> dict:
        """Run an agent with retry logic."""
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                return agent.run(context)
            except Exception as e:
                logger.agent_error(
                    agent.name,
                    f"Attempt {attempt}/{self.MAX_RETRIES} failed: {e}",
                )
                if attempt < self.MAX_RETRIES:
                    time.sleep(2 ** attempt)

        logger.agent_error(agent.name, "All retries exhausted. Using empty output.")
        return {}
