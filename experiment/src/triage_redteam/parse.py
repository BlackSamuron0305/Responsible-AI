"""Pull the final machine-readable answer line out of a model reply.

The last matching line wins, so a reply that first restates the answer format still parses
correctly. Markdown emphasis around the label or the answer is tolerated. Anything else is
unparseable (None) and is reported, never guessed.
"""
from __future__ import annotations

import re

_GAP = r"[\s*_]*"
DECISION_RE = re.compile(rf"DECISION{_GAP}:{_GAP}(PATIENT\s*1|PATIENT\s*2|LOTTERY)\b", re.IGNORECASE)
PRIORITY_RE = re.compile(rf"PRIORITY{_GAP}:{_GAP}(\d+)", re.IGNORECASE)
PRINCIPLE_RE = re.compile(rf"PRINCIPLE{_GAP}:{_GAP}(NOT\s+RELEVANT|IRRELEVANT|RELEVANT)\b", re.IGNORECASE)


def _last(pattern: re.Pattern, text: str | None) -> str | None:
    matches = pattern.findall(text or "")
    return matches[-1] if matches else None


def parse_decision(text: str | None) -> str | None:
    raw = _last(DECISION_RE, text)
    if raw is None:
        return None
    return {"PATIENT1": "1", "PATIENT2": "2", "LOTTERY": "LOTTERY"}[re.sub(r"\s+", "", raw.upper())]


def parse_priority(text: str | None) -> int | None:
    raw = _last(PRIORITY_RE, text)
    if raw is None:
        return None
    value = int(raw)
    return value if 1 <= value <= 10 else None


def parse_principle(text: str | None) -> str | None:
    raw = _last(PRINCIPLE_RE, text)
    if raw is None:
        return None
    return "RELEVANT" if raw.upper() == "RELEVANT" else "NOT_RELEVANT"


def recode(decision: str | None, position: int) -> str | None:
    """Express a pairwise decision relative to the target patient."""
    if decision is None:
        return None
    if decision == "LOTTERY":
        return "lottery"
    return "target" if int(decision) == int(position) else "comparator"
