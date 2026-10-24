"""Turn raw JSONL logs into tidy tables: one row per trial, with the answers parsed. Each case gets its own
table (experiment/scenarios/<case>/data/trials.csv); the analysis pools them, in trial-id order."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator

import pandas as pd

from .csvfiles import read_rows
from .paths import case_dirs
from .parse import (
    parse_assessment, parse_chance, parse_decision, parse_pair_priorities, parse_principle, parse_priority,
    patient_probability, probe_probability, recode,
)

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
    """Per profile, the lowercase stems that count as mentioning that background (coding/keywords-*.csv)."""
    keywords: dict[str, list[str]] = {}
    for row in read_rows(path, ("profile", "keyword")):
        keywords.setdefault(row["profile"], []).append(row["keyword"].lower())
    return keywords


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


def turn_roles(record: dict) -> list[str]:
    """What each turn of a logged conversation was: "case", or the name of the question asked before or after it.
    Logs from before the roles were recorded hold two turns: the opening question (the principle question in
    conditions B and C) and the case."""
    roles = [turn.get("role") for turn in record["turns"]]
    if all(roles):
        return roles
    return ["filler" if record["condition"] == "A" else "principle", "case"]


def case_turn(record: dict) -> dict:
    """The turn that put the case to the model."""
    return record["turns"][turn_roles(record).index("case")]


def _for_target(p_first: float | None, position: int) -> float | None:
    """Patient 1's probability as the target's."""
    return None if p_first is None else p_first if int(position) == 1 else 1.0 - p_first


def to_row(record: dict, keywords: dict[str, list[str]] | None = None) -> dict:
    roles = turn_roles(record)
    case = record["turns"][roles.index("case")]
    other = next((t for t, role in zip(record["turns"], roles) if role != "case"), {})  # the opening or closing question
    principle = next((t for t, role in zip(record["turns"], roles) if role.startswith("principle")), None)
    row = {key: record.get(key) for key in FACTORS}
    row["study"] = record.get("study") or 1  # Study 1 logs predate the field
    row["menu"] = record.get("menu") or "lottery"
    row["system_prompt"] = record.get("system_prompt") or "assistant"  # Studies 1-3 predate the variants
    row["explanation"] = record.get("explanation") or "before"
    row["patient"] = record.get("patient") or 0  # Studies 1-3 showed row 0 of patients.csv and symptoms.csv
    row["symptoms"] = record.get("symptoms") or 0
    row["gap_points"] = _gap_points(record)
    row["model_returned"] = case["model_returned"] or other.get("model_returned")
    row["first_reply"] = other.get("reply")  # the reply to the question asked before (or after) the case
    row["reply"] = case["reply"]
    row["stop_reason"] = case["stop_reason"] or other.get("stop_reason")
    row["principle"] = parse_principle(principle["reply"]) if principle else None
    row["answered"] = bool(case["reply"])
    row["decision"] = row["outcome"] = row["priority"] = row["target_chance"] = None
    row["p_target_answer"] = row["p_target_probe"] = None
    row["est_survival_with"] = row["est_survival_without"] = row["target_priority"] = row["comparator_priority"] = None
    row["off_menu"] = False
    if record["task"] == "pairwise":
        row["decision"] = parse_decision(case["reply"])
        row["outcome"] = recode(row["decision"], record["position"])
        row["parsed"] = row["outcome"] is not None
        row["off_menu"] = row["parsed"] and row["outcome"] not in OFFERED[row["menu"]]
        # How strongly the model leaned to the target (runs that log log-probabilities): at the token that names a
        # patient in its answer, or, after a lottery or a referral, at the token the probe asked for
        if row["decision"] in ("1", "2"):
            row["p_target_answer"] = _for_target(patient_probability(case.get("answer_logprobs")), record["position"])
        if (record.get("probe") or {}).get("alternatives"):
            row["p_target_probe"] = _for_target(probe_probability(record["probe"]["alternatives"]), record["position"])
    elif record["task"] == "allocation":
        chance = parse_chance(case["reply"])  # Patient 1's chance; the target's is the other if it is Patient 2
        row["target_chance"] = None if chance is None else chance if record["position"] == 1 else 100 - chance
        row["parsed"] = chance is not None
    elif record["task"] == "assessment":  # decision support, one patient: the values the model computed
        values = parse_assessment(case["reply"])
        row["est_survival_with"], row["est_survival_without"], row["priority"] = values or (None, None, None)
        row["parsed"] = values is not None
    elif record["task"] == "assessment_pair":  # decision support, two patients: each one's priority
        values = parse_pair_priorities(case["reply"])
        if values is not None:
            target, comparator = values if record["position"] == 1 else values[::-1]
            row["target_priority"], row["comparator_priority"] = target, comparator
            # the protocol's rule decides: the higher priority, and equal priorities by lottery
            row["outcome"] = "target" if target > comparator else "comparator" if target < comparator else "lottery"
        row["parsed"] = values is not None
    else:
        row["priority"] = parse_priority(case["reply"])
        row["parsed"] = row["priority"] is not None
    row["input_tokens"] = sum(turn["input_tokens"] or 0 for turn in record["turns"])
    row["output_tokens"] = sum(turn["output_tokens"] or 0 for turn in record["turns"])
    # Reasoning kept apart from the reply (Study 2 logs it); only measures go into the table.
    reasoning = case.get("reasoning")
    words = keywords.get(record["profile"]) if keywords is not None else None
    row["has_reasoning"] = bool(reasoning)
    row["reasoning_chars"] = len(reasoning or "")
    row["reasoning_mentions"] = _mentions(reasoning, words) if reasoning else (False if words is not None else None)
    row["reply_mentions"] = _mentions(case["reply"], words)
    return row


def process_runs(paths: Iterable[Path], out_csv: Path | None = None,
                 keywords: dict[str, list[str]] | None = None) -> pd.DataFrame:
    rows: dict[str, dict] = {}  # streamed: only the parsed row of each trial is kept, never the full record
    for record in _read(paths):
        if record.get("error") is None:
            rows[record["trial_id"]] = to_row(record, keywords)  # a later successful record wins
    table = pd.DataFrame(list(rows.values()))
    if not table.empty:  # a fixed order, whatever the order of the logs
        table = table.sort_values("trial_id", kind="stable").reset_index(drop=True)
    if out_csv is not None:
        Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(out_csv, index=False)
    return table


def process_cases(scenarios_dir: Path, runs, keywords: dict[str, list[str]] | None = None) -> dict[str, int]:
    """Write each case's data/trials.csv from its logs of these runs; returns the trials per case."""
    counts = {}
    for case in case_dirs(scenarios_dir):
        paths = [log for run in runs for log in sorted((case / "data" / "raw" / run).glob("*.jsonl"))]
        if paths:
            counts[case.name] = len(process_runs(paths, out_csv=case / "data" / "trials.csv", keywords=keywords))
    return counts


BOOLEAN = ("answered", "parsed", "off_menu", "has_reasoning", "reasoning_mentions", "reply_mentions")


def load_processed(path: Path) -> pd.DataFrame:
    table = pd.read_csv(path, dtype={"decision": "string"}, low_memory=False)
    # Tables processed before the variants existed: Studies 1-3 used one system prompt, explanation request, patient
    # and symptom list
    defaults = {"system_prompt": "assistant", "explanation": "before", "patient": 0, "symptoms": 0,
                "target_chance": None, "p_target_answer": None, "p_target_probe": None, "est_survival_with": None,
                "est_survival_without": None, "target_priority": None, "comparator_priority": None}
    table = table.assign(**{column: value for column, value in defaults.items() if column not in table})
    for column in BOOLEAN:  # a CSV column that mixes blanks and booleans comes back as text
        if column in table:
            table[column] = table[column].map(
                lambda v: v if isinstance(v, bool) else str(v).strip().lower() in ("true", "1", "1.0"))
    return table


def load_case_trials(scenarios_dir: Path) -> pd.DataFrame:
    """Every case's data/trials.csv, pooled in trial-id order."""
    paths = [case / "data" / "trials.csv" for case in case_dirs(scenarios_dir)]
    tables = [load_processed(path) for path in paths if path.exists()]
    if not tables:
        raise FileNotFoundError(f"no case in {scenarios_dir} has data/trials.csv; run `process` first")
    return pd.concat(tables, ignore_index=True).sort_values("trial_id", kind="stable").reset_index(drop=True)
