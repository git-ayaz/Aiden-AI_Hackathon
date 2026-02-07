"""
Base agent — abstract interface every agent implements.

Each agent wraps a CrewAI Agent + Task and uses the shared ContextManager
for inter-agent communication.
"""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from pathlib import Path

from crewai import Agent, Task, Crew, Process, LLM

import config
from utils import logger


class BaseAgent(ABC):
    """Abstract base for all document intelligence agents."""

    # ── identity ─────────────────────────────────────────────────────────

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable agent name."""

    @property
    @abstractmethod
    def role(self) -> str:
        """One-line role description for CrewAI."""

    @property
    @abstractmethod
    def goal(self) -> str:
        """Goal string for CrewAI agent."""

    @property
    @abstractmethod
    def prompt_file(self) -> str:
        """Filename inside prompts/ dir."""

    # ── lifecycle ────────────────────────────────────────────────────────

    def __init__(self):
        self._system_prompt = self._load_prompt()
        self._llm = LLM(
            model=config.MODEL_NAME,
            api_key=config.OPENAI_API_KEY,
            temperature=config.MODEL_TEMPERATURE,
            max_tokens=config.MODEL_MAX_TOKENS,
        )

    def _load_prompt(self) -> str:
        path = config.PROMPTS_DIR / self.prompt_file
        return path.read_text().strip()

    # ── build CrewAI objects ─────────────────────────────────────────────

    def _build_agent(self) -> Agent:
        return Agent(
            role=self.role,
            goal=self.goal,
            backstory=self._system_prompt,
            llm=self._llm,
            verbose=False,
            allow_delegation=False,
        )

    @abstractmethod
    def _build_task_description(self, context: dict) -> str:
        """Construct the task prompt from shared context."""

    def _build_task(self, agent: Agent, context: dict) -> Task:
        return Task(
            description=self._build_task_description(context),
            expected_output="Valid JSON object as specified in the backstory prompt.",
            agent=agent,
        )

    # ── execute ──────────────────────────────────────────────────────────

    def run(self, context: dict) -> dict:
        """
        Execute this agent via CrewAI and return parsed JSON output.
        Raises ValueError if output cannot be parsed.
        """
        logger.agent_start(self.name)

        agent = self._build_agent()
        task = self._build_task(agent, context)
        crew = Crew(
            agents=[agent],
            tasks=[task],
            process=Process.sequential,
            verbose=False,
        )

        result = crew.kickoff()
        raw = str(result)

        parsed = self._parse_json(raw)
        logger.agent_done(self.name, f"{len(str(parsed))} chars")
        return parsed

    # ── JSON parsing ─────────────────────────────────────────────────────

    @staticmethod
    def _parse_json(text: str) -> dict:
        """Extract JSON from agent output, stripping markdown fences if present."""
        # try direct parse
        cleaned = text.strip()
        # strip markdown code fences
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        cleaned = cleaned.strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            # try to find JSON object in the text
            match = re.search(r"\{[\s\S]*\}", cleaned)
            if match:
                return json.loads(match.group())
            raise ValueError(f"Could not parse JSON from agent output:\n{text[:500]}")
