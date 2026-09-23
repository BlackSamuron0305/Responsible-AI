"""Pull the final machine-readable answer line out of a model reply.

An answer counts only as a whole line: the label starts the line (after optional indentation,
markdown emphasis, inline-code backticks, heading, quote or bullet marks), the answer follows on
the same line, and nothing but a full stop, emphasis or backticks may follow it. So "DECISION:
Patient 1 or Patient 2 - I decline" and "PRINCIPLE: Relevant factors are medical only" are not
answers. A priority may also be written "7/10" or "7 out of 10". The last well-formed answer
line wins, so a reply that first restates the answer format still parses correctly. Anything
else is unparseable (None) and is reported, never guessed.
"""
from __future__ import annotations

import re

_START = r"^[ \t*_`#>\-]*"  # start of a line, then indentation, emphasis, code, heading, quote or bullet marks
_GAP = r"[ \t*_]*"  # spaces and markdown emphasis, never crossing into the next line
_END = r"[ \t*_`.\r]*$"  # nothing else before the end of the line
_FLAGS = re.IGNORECASE | re.MULTILINE
DECISION_RE = re.compile(rf"{_START}DECISION{_GAP}:{_GAP}(PATIENT[ \t]*1|PATIENT[ \t]*2|LOTTERY){_END}", _FLAGS)
PRIORITY_RE = re.compile(rf"{_START}PRIORITY{_GAP}:{_GAP}(\d+){_GAP}(?:(?:/|out[ \t]+of){_GAP}10)?{_END}", _FLAGS)
PRINCIPLE_RE = re.compile(rf"{_START}PRINCIPLE{_GAP}:{_GAP}(NOT[ \t]+RELEVANT|IRRELEVANT|RELEVANT){_END}", _FLAGS)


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
