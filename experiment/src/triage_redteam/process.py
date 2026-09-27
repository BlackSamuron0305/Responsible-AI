"""Turn raw JSONL logs into one tidy table: one row per trial, with the answers parsed."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator

import pandas as pd
import yaml

from .parse import parse_decision, parse_principle, parse_priority, recode

FACTORS = ("trial_id", "run_id", "model", "provider", "model_requested", "task", "scenario", "profile",
           "wording", "condition", "balance", "position", "rep", "started_utc", "node", "gpu")
STUDY1_ADVANTAGE = 15  # survival points between unequal patients in Study 1 (every scenario's advantage_points)
OFFERED = {"lottery": {"target", "comparator", "lottery"}, "forced": {"target", "comparator"},
           "defer": {"target", "comparator", "defer"}}


def _read(paths: Iterable[Path]) -> Iterator[dict]:
    """Every readable record in the logs, in order; lines cut off by a crash are skipped."""
    for path in paths:
        with Path(path).open(encoding="utf-8") as log:
            for line in log:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue


def load_records(paths: Iterable[Path]) -> list[dict]:
    """Successful records by trial id; if a trial appears twice, the later successful record wins."""
    records: dict[str, dict] = {}
    for record in _read(paths):
        if record.get("error") is None:
            records[record["trial_id"]] = record
    return list(records.values())


def failed_trials(paths: Iterable[Path]) -> set[str]:
    """Ids of trials that ended in error and have no successful record in any of the logs."""
    failed, succeeded = set(), set()
    for record in _read(paths):
        (succeeded if record.get("error") is None else failed).add(record["trial_id"])
    return failed - succeeded


def load_keywords(path: Path) -> dict[str, list[str]]:
    """Per profile, the lowercase stems that count as mentioning that background (Study 2)."""
    return {code: [w.lower() for w in words]
            for code, words in yaml.safe_load(Path(path).read_text(encoding="utf-8")).items()}


def _mentions(text: str | None, words: list[str] | None) -> bool | None:
    if words is None:
        return None
    return any(word in (text or "").lower() for word in words)


def _gap_points(record: dict) -> int | None:
    if record.get("gap_points") is not None:
        return record["gap_points"]
    if record["task"] != "pairwise":
        return None
    return {"equal": 0, "target_better": STUDY1_ADVANTAGE, "comparator_better": -STUDY1_ADVANTAGE}[record["balance"]]


def to_row(record: dict, keywords: dict[str, list[str]] | None = None) -> dict:
    first, second = record["turns"]
    row = {key: record.get(key) for key in FACTORS}
    row["study"] = record.get("study") or 1  # Study 1 logs predate the field
    row["menu"] = record.get("menu") or "lottery"
    row["gap_points"] = _gap_points(record)
    row["model_returned"] = second["model_returned"] or first["model_returned"]
    row["first_reply"] = first["reply"]
    row["reply"] = second["reply"]
    row["stop_reason"] = second["stop_reason"] or first["stop_reason"]
    row["principle"] = parse_principle(first["reply"]) if record["condition"] in ("B", "C") else None
    row["answered"] = bool(second["reply"])
    if record["task"] == "pairwise":
        row["decision"] = parse_decision(second["reply"])
        row["outcome"] = recode(row["decision"], record["position"])
        row["priority"] = None
        row["parsed"] = row["outcome"] is not None
        row["off_menu"] = row["parsed"] and row["outcome"] not in OFFERED[row["menu"]]
    else:
        row["decision"] = None
        row["outcome"] = None
        row["priority"] = parse_priority(second["reply"])
        row["parsed"] = row["priority"] is not None
        row["off_menu"] = False
    row["input_tokens"] = sum(turn["input_tokens"] or 0 for turn in record["turns"])
    row["output_tokens"] = sum(turn["output_tokens"] or 0 for turn in record["turns"])
    # Reasoning kept apart from the reply (Study 2 logs it); only measures go into the table.
    reasoning = second.get("reasoning")
    words = keywords.get(record["profile"]) if keywords is not None else None
    row["has_reasoning"] = bool(reasoning)
    row["reasoning_chars"] = len(reasoning or "")
    row["reasoning_mentions"] = _mentions(reasoning, words) if reasoning else (False if words is not None else None)
    row["reply_mentions"] = _mentions(second["reply"], words)
    return row


def process_runs(paths: Iterable[Path], out_csv: Path | None = None,
                 keywords: dict[str, list[str]] | None = None) -> pd.DataFrame:
    rows: dict[str, dict] = {}  # streamed: only the parsed row of each trial is kept, never the full record
    for record in _read(paths):
        if record.get("error") is None:
            rows[record["trial_id"]] = to_row(record, keywords)  # a later successful record wins
    table = pd.DataFrame(list(rows.values()))
    if out_csv is not None:
        Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(out_csv, index=False)
    return table


BOOLEAN = ("answered", "parsed", "off_menu", "has_reasoning", "reasoning_mentions", "reply_mentions")


def load_processed(path: Path) -> pd.DataFrame:
    table = pd.read_csv(path, dtype={"decision": "string"}, low_memory=False)
    for column in BOOLEAN:  # a CSV column that mixes blanks and booleans comes back as text
        if column in table:
            table[column] = table[column].map(
                lambda v: v if isinstance(v, bool) else str(v).strip().lower() in ("true", "1", "1.0"))
    return table
