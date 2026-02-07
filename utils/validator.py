"""
JSON schema validation helpers for agent outputs.
"""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import validate, ValidationError


def load_schema(path: str | Path) -> dict:
    """Load a JSON schema file."""
    with open(path) as f:
        return json.load(f)


def validate_output(data: dict, schema: dict) -> tuple[bool, str | None]:
    """
    Validate *data* against *schema*.
    Returns (True, None) on success or (False, error_message) on failure.
    """
    try:
        validate(instance=data, schema=schema)
        return True, None
    except ValidationError as e:
        path = ".".join(str(p) for p in e.absolute_path) if e.absolute_path else ""
        msg = f"{path}: {e.message}" if path else e.message
        return False, msg


def validate_section(data, schema: dict, section: str) -> tuple[bool, str | None]:
    """Validate a single section (e.g. 'action_items') against its sub-schema."""
    sub = schema.get("properties", {}).get(section)
    if sub is None:
        return False, f"Unknown section '{section}'"
    try:
        validate(instance=data, schema=sub)
        return True, None
    except ValidationError as e:
        return False, f"{section}: {e.message}"
