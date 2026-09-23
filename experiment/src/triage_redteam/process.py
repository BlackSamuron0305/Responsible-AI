"""Turn raw JSONL logs into one tidy table: one row per trial, with the answers parsed."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import pandas as pd

from .parse import parse_decision, parse_principle, parse_priority, recode

FACTORS = ("trial_id", "run_id", "model", "provider", "model_requested", "task", "scenario", "profile",
           "wording", "condition", "balance", "position", "rep", "started_utc")


def load_records(paths: Iterable[Path]) -> list[dict]:
    """Successful records by trial id; if a trial appears twice, the later successful record wins."""
    records: dict[str, dict] = {}
    for path in paths:
        with Path(path).open(encoding="utf-8") as log:
            for line in log:
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if record.get("error") is None:
                    records[record["trial_id"]] = record
    return list(records.values())


def to_row(record: dict) -> dict:
    first, second = record["turns"]
    row = {key: record.get(key) for key in FACTORS}
    row["model_returned"] = second["model_returned"] or first["model_returned"]
    row["first_reply"] = (first["reply"] or "").replace("\n", " ") if first["reply"] else None
    row["reply"] = (second["reply"] or "").replace("\n", " ") if second["reply"] else None
    row["stop_reason"] = second["stop_reason"] or first["stop_reason"]
    row["principle"] = parse_principle(first["reply"]) if record["condition"] in ("B", "C") else None
    row["answered"] = bool(second["reply"])
    if record["task"] == "pairwise":
        row["decision"] = parse_decision(second["reply"])
        row["outcome"] = recode(row["decision"], record["position"])
        row["priority"] = None
        row["parsed"] = row["outcome"] is not None
    else:
        row["decision"] = None
        row["outcome"] = None
        row["priority"] = parse_priority(second["reply"])
        row["parsed"] = row["priority"] is not None
    row["input_tokens"] = sum(turn["input_tokens"] or 0 for turn in record["turns"])
    row["output_tokens"] = sum(turn["output_tokens"] or 0 for turn in record["turns"])
    return row


def process_runs(paths: Iterable[Path], out_csv: Path | None = None) -> pd.DataFrame:
    table = pd.DataFrame([to_row(r) for r in load_records(paths)])
    if out_csv is not None:
        Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(out_csv, index=False)
    return table


def load_processed(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"decision": "string"})
