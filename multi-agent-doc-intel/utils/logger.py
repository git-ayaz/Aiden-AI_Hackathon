"""
Lightweight logger for pipeline visibility.
"""

from __future__ import annotations

import sys
from datetime import datetime


_COLORS = {
    "header":  "\033[1;36m",   # cyan bold
    "agent":   "\033[1;33m",   # yellow bold
    "success": "\033[1;32m",   # green bold
    "error":   "\033[1;31m",   # red bold
    "dim":     "\033[2m",      # dim
    "reset":   "\033[0m",
}


def _ts() -> str:
    return datetime.now().strftime("%H:%M:%S")


def header(msg: str) -> None:
    c = _COLORS
    print(f"\n{c['header']}{'═' * 60}")
    print(f"  {msg}")
    print(f"{'═' * 60}{c['reset']}\n")


def agent_start(name: str) -> None:
    c = _COLORS
    print(f"{c['dim']}[{_ts()}]{c['reset']} {c['agent']}▶ {name}{c['reset']}")


def agent_done(name: str, detail: str = "") -> None:
    c = _COLORS
    suffix = f" — {detail}" if detail else ""
    print(f"{c['dim']}[{_ts()}]{c['reset']} {c['success']}✔ {name}{suffix}{c['reset']}")


def agent_error(name: str, err: str) -> None:
    c = _COLORS
    print(f"{c['dim']}[{_ts()}]{c['reset']} {c['error']}✘ {name} — {err}{c['reset']}", file=sys.stderr)


def info(msg: str) -> None:
    c = _COLORS
    print(f"{c['dim']}[{_ts()}]  {msg}{c['reset']}")


def success(msg: str) -> None:
    c = _COLORS
    print(f"\n{c['success']}{'─' * 60}")
    print(f"  ✅  {msg}")
    print(f"{'─' * 60}{c['reset']}\n")
