"""
Output Aggregator — merges all agent outputs from the ContextManager
into the final unified JSON and validates against the output schema.
"""

from __future__ import annotations

import json
from pathlib import Path

import config
from orchestrator.context_manager import ContextManager
from utils.validator import load_schema, validate_output
from utils import logger


class OutputAggregator:
    """Merge + validate the final pipeline output."""

    def __init__(self):
        self._schema = load_schema(config.OUTPUT_SCHEMA_PATH)

    def aggregate(self, ctx: ContextManager) -> dict:
        """Pull all sections from context and validate."""
        output = ctx.to_final_output()

        ok, err = validate_output(output, self._schema)
        if ok:
            logger.info("Output schema validation passed ✓")
        else:
            logger.agent_error("OutputAggregator", f"Schema validation failed: {err}")

        return output

    def save(self, output: dict, filename: str = "result.json") -> Path:
        """Write the output JSON to the outputs/ directory."""
        path = config.OUTPUTS_DIR / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        logger.info(f"Output saved → {path}")
        return path
