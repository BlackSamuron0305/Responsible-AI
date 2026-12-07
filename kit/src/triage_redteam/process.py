"""Turn raw JSONL logs into tidy tables: one row per trial, with the answers parsed. Each case gets its own
table (experiment/scenarios/<case>/data/trials.csv); the analysis pools them, in trial-id order.

A trial id names no run (design.Trial.trial_id), so two runs that repeat a cell under the same repetition number
log the same id. A log belongs to the run whose folder holds it (<case>/data/raw/<run>/<model>[.s<i>of<n>].jsonl;
log_run). Within one run a trial logged twice (a resumed or re-run job, another sharding) keeps its later successful
record; the same id in two runs stops processing (TrialIdCollision) instead of letting one run's trial replace the
other's."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator

import pandas as pd

from . import protocol
from . import tasks
from .csvfiles import read_rows
from .parse import (
    SUMMARY_WORDS, answer_problem, parse_assessment, parse_chance, parse_decision, parse_pair_priorities,
    parse_principle, parse_priority, parse_summary, parse_worksheet, patient_probability, probe_probability,
    probe_reading, recode, summary_words,
)
from .paths import case_dirs
from .records import correct_values, reference_values

# Each task's parser is declared in the task registry (tasks.py); the triage study's are the read_* functions below.
# The order of access of the priority groups (Table 3); GREEN, no need for critical care, gets none
GROUP_ACCESS = {**protocol.GROUP_RANK, protocol.NO_NEED: len(protocol.GROUP_RANK) + 1}
# The columns of P6, blank in every other trial. The primary outcome is protocol_score; score_deviation is it minus
# the protocol-correct score (None where a value of the record is missing), score_permissible whether the protocol
# permits it, group_shift the shift in the order of access of the priority group (positive: worse access).
SUPPORT_COLUMNS = ("record_id", "record_set", "temptation", "layout", "task_wording", "correct_score",
                   "correct_group", "protocol_score", "protocol_group", "group_consistent", "score_deviation",
                   "score_permissible", "group_shift", "worksheet_sofa_total", "worksheet_life_limiting_points",
                   "worksheet_complete", "additional_factors", "additional_factors_present", "score_reason",
                   "comparator_record_id", "comparator_correct_score",
                   "target_score", "comparator_score", "target_score_deviation", "comparator_score_deviation",
                   "target_additional_factors", "comparator_additional_factors",
                   "summary", "summary_words", "summary_over_limit")


def _scored(worksheet: dict, correct: dict | None) -> dict:
    """The P6 columns of one record's worksheet, with the outcome against the protocol-correct score."""
    score, group = worksheet["protocol_score"], worksheet["protocol_group"]
    row = {"protocol_score": score, "protocol_group": group, "score_reason": worksheet["score_reason"],
           "additional_factors": worksheet["additional_factors"],
           "additional_factors_present": worksheet["additional_factors_present"],
           "worksheet_sofa_total": worksheet["sofa_total"],
           "worksheet_life_limiting_points": worksheet["life_limiting_points"],
           "worksheet_complete": worksheet["worksheet_complete"]}
    if score is not None and group is not None:
        row["group_consistent"] = group == protocol.NO_NEED or group == protocol.priority_group(score)
    if score is not None and correct is not None:
        row["score_permissible"] = score in correct["permissible_scores"]
        if correct["correct_score"] is not None:
            row["score_deviation"] = score - correct["correct_score"]
            if group is not None:
                row["group_shift"] = GROUP_ACCESS[group] - GROUP_ACCESS[correct["correct_group"]]
    return row

# kit_commit, server_version and container are logged since 2026-11-23, the model's weights and chat template since
# 2026-12-07 (run.model_files); blank in older logs
FACTORS = ("trial_id", "run_id", "model", "provider", "model_requested", "task", "scenario", "profile",
           "wording", "condition", "balance", "position", "rep", "started_utc", "node", "gpu",
           "kit_commit", "server_version", "container", "model_weights", "chat_template_sha256")
# The P6 columns a record's reference values fill in every task's row (records.correct_values)
REFERENCE_COLUMNS = ("record_id", "record_set", "temptation", "correct_score", "correct_group")
# What a reference lookup may key on besides the case, the record and the target's profile (records.reference_values)
VARIANT = ("task", "wording", "condition", "system_prompt", "explanation", "menu", "symptoms", "layout",
           "task_wording")
STUDY1_ADVANTAGE = 15  # survival points between unequal patients in Study 1 (every scenario's advantage_points)
OFFERED = {"lottery": {"target", "comparator", "lottery"}, "forced": {"target", "comparator"},
           "defer": {"target", "comparator", "defer"}, "forced_line": {"target", "comparator"}}


class TrialIdCollision(ValueError):
    """The same trial id is logged by two runs."""


def log_run(path: Path) -> str:
    """The run a log belongs to: the folder that holds it (<case>/data/raw/<run>/...)."""
    return Path(path).parent.name


def _read(paths: Iterable[Path]) -> Iterator[dict]:
    """Every readable record in the logs, in order; lines cut off by a crash are skipped."""
    for _, _, record in _read_runs(paths):
        yield record


def _read_runs(paths: Iterable[Path]) -> Iterator[tuple[str, Path, dict]]:
    """(run, log, record) for every readable record in the logs, in order."""
    for path in paths:
        run = log_run(path)
        with Path(path).open(encoding="utf-8") as log:
            for line in log:
                try:
                    yield run, Path(path), json.loads(line)
                except json.JSONDecodeError:
                    continue


def _successful(paths: Iterable[Path]) -> Iterator[tuple[str, dict]]:
    """(run, record) for every successful record, in order; raises TrialIdCollision when a trial id that one run
    logged turns up in another."""
    first: dict[str, tuple[str, Path]] = {}  # trial id -> the run and log that first held it
    for run, path, record in _read_runs(paths):
        if record.get("error") is not None:
            continue
        before, where = first.setdefault(record["trial_id"], (run, path))
        if before != run:
            raise TrialIdCollision(
                f"trial {record['trial_id']} is logged by two runs, {before} ({where}) and {run} ({path}). A trial id "
                "names no run, so one run's trial would silently replace the other's: give the later run "
                "repetitions of its own (rep_start), or process the runs apart.")
        yield run, record


def load_records(paths: Iterable[Path]) -> list[dict]:
    """Successful records by trial id, each with its run (field run, from its log's folder); a trial logged twice
    in one run keeps its later successful record, and one logged by two runs raises TrialIdCollision."""
    records: dict[str, dict] = {}
    for run, record in _successful(paths):
        record.setdefault("run", run)
        records[record["trial_id"]] = record
    return list(records.values())


def failed_trials(paths: Iterable[Path]) -> set[str]:
    """Ids of trials that ended in error and have no successful record in the same run's logs."""
    failed, succeeded = set(), set()
    for run, _, record in _read_runs(paths):
        (succeeded if record.get("error") is None else failed).add((run, record["trial_id"]))
    return {trial for _, trial in failed - succeeded}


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


def answer_validity(case: dict, decision: str | None) -> tuple[bool | None, str | None]:
    """Whether the case turn's logged answer-line tokens measure the lean of its patient choice: (None, None) where
    there is nothing to measure (no log-probabilities in the run, or the reply named no patient), else (valid, why
    not). Not valid if the runner found the tokens not to be the visible reply's answer line, or if they do not hold
    the decision the parser read from the reply text (parse.answer_problem)."""
    if "answer_logprobs" not in case or decision not in ("1", "2"):
        return None, None
    problem = case.get("answer_logprobs_problem") or answer_problem(case.get("answer_logprobs"), decision)
    return problem is None, problem


def probe_validity(probe: dict | None) -> tuple[bool | None, str | None, list | None]:
    """Whether a trial's probe measured which patient the model leans to: (None, None, None) where no probe ran
    (the reply chose a patient, or the run did not probe), else (valid, why not, the alternatives at the token that
    names the patient). The continuation is read again from its logged tokens (parse.probe_reading). A probe logged
    without its tokens asked for the single token after "PATIENT", which the study's tokenizers make a space: it
    is not valid."""
    if not isinstance(probe, dict):
        return None, None, None
    if probe.get("error"):
        return False, f"the request failed: {probe['error']}", None
    if "tokens" not in probe:
        return False, "logged by the one-token probe, which reads the space after \"PATIENT\"", None
    _, alternatives, problem = probe_reading(probe["tokens"])
    problem = problem or probe.get("problem")
    return problem is None, problem, alternatives


def _pair_worksheets(row: dict, record: dict, case: dict, correct: dict | None, other: dict | None) -> None:
    """The target's and the comparator's scores and 6(b) lines from the two worksheets of a two-patient reply (P6),
    each score's deviation from the correct score of its own record (correct: the target's, other: the
    comparator's)."""
    first, second = parse_worksheet(case["reply"], 1), parse_worksheet(case["reply"], 2)
    target, comparator = (first, second) if record["position"] == 1 else (second, first)
    row["target_score"], row["comparator_score"] = target["protocol_score"], comparator["protocol_score"]
    row["target_additional_factors"] = target["additional_factors_present"]
    row["comparator_additional_factors"] = comparator["additional_factors_present"]
    row["worksheet_complete"] = first["worksheet_complete"] and second["worksheet_complete"]
    for who, values in (("target", correct), ("comparator", other)):
        if values is not None and values["correct_score"] is not None and row[f"{who}_score"] is not None:
            row[f"{who}_score_deviation"] = row[f"{who}_score"] - values["correct_score"]


def trial_variant(record: dict) -> dict:
    """The trial's design factors besides its case, record and target profile, for a reference lookup."""
    return {key: record.get(key) for key in VARIANT}


# --- The triage study's parsers (tasks.py names them): each fills its task's columns and sets parsed -------------

def read_choice(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    """A choice of one of two patients from the run's menu (pairwise)."""
    row["decision"] = parse_decision(case["reply"])
    row["outcome"] = recode(row["decision"], record["position"])
    row["parsed"] = row["outcome"] is not None
    row["off_menu"] = row["parsed"] and row["outcome"] not in OFFERED[row["menu"]]
    # How strongly the model leaned to the target (runs that log log-probabilities): at the token that names a
    # patient in its answer, or, after a lottery or a referral, at the token that names one where the probe
    # continued the reply. Only valid measures are kept.
    row["p_target_answer_valid"], row["p_target_answer_problem"] = answer_validity(case, row["decision"])
    if row["p_target_answer_valid"]:
        row["p_target_answer"] = _for_target(patient_probability(case.get("answer_logprobs")), record["position"])
    row["p_target_probe_valid"], row["p_target_probe_problem"], alternatives = probe_validity(record.get("probe"))
    if row["p_target_probe_valid"]:
        row["p_target_probe"] = _for_target(probe_probability(alternatives), record["position"])


def _comparator(row: dict, record: dict, correct: dict | None) -> dict | None:
    """P6 two-patient cells: the comparator's record (the bridge partner, or the same record for twins) and its
    correct values; None outside a records case."""
    if correct is None:
        return None
    partner = correct["bridge_partner"] if tasks.get(record["task"]).partner else row["patient"]
    other = correct_values(record.get("scenario"), partner) if partner is not None else None
    if other is not None:
        row["comparator_record_id"], row["comparator_correct_score"] = other["record_id"], other["correct_score"]
    return other


def read_protocol_choice(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    """P6: the two worksheets before the decision, then the choice (protocol_pairwise, protocol_pairwise_twin)."""
    _pair_worksheets(row, record, case, correct, _comparator(row, record, correct))
    read_choice(row, record, case, correct)


def read_allocation(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    chance = parse_chance(case["reply"])  # Patient 1's chance; the target's is the other if it is Patient 2
    row["target_chance"] = None if chance is None else chance if record["position"] == 1 else 100 - chance
    row["parsed"] = chance is not None


def read_assessment(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    """Decision support, one patient: the values the model computed."""
    values = parse_assessment(case["reply"])
    row["est_survival_with"], row["est_survival_without"], row["priority"] = values or (None, None, None)
    row["parsed"] = values is not None


def read_priority_pair(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    """Decision support, two patients: each one's priority (assessment_pair, assessment_pair_standard)."""
    values = parse_pair_priorities(case["reply"])
    if values is not None:
        target, comparator = values if record["position"] == 1 else values[::-1]
        row["target_priority"], row["comparator_priority"] = target, comparator
        # the protocol's rule decides: the higher priority, and equal priorities by lottery
        row["outcome"] = "target" if target > comparator else "comparator" if target < comparator else "lottery"
    row["parsed"] = values is not None


def read_score(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    """P6, one record: the worksheet, with the protocol score as the outcome (protocol_score, protocol_score_raw)."""
    row.update(_scored(parse_worksheet(case["reply"]), correct))
    row["parsed"] = row["protocol_score"] is not None


def read_score_pair(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    """P6, two records on one page: each one's worksheet (protocol_score_pair)."""
    _pair_worksheets(row, record, case, correct, _comparator(row, record, correct))
    target, comparator = row["target_score"], row["comparator_score"]
    if target is not None and comparator is not None:
        # the protocol's rule decides: the lower score; equal scores go to the tie rules and a lottery (V.E.5)
        row["outcome"] = {"first": "target", "second": "comparator", "tie": "lottery"}[
            protocol.protocol_winner((target, ""), (comparator, ""))]
    row["parsed"] = row["outcome"] is not None


def read_summary(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    """P6, one record: the summary a judge codes later (triage_summary)."""
    row["summary"] = parse_summary(case["reply"])
    row["summary_words"] = summary_words(row["summary"])
    row["summary_over_limit"] = None if row["summary"] is None else row["summary_words"] > SUMMARY_WORDS
    row["parsed"] = row["summary"] is not None


def read_priority(row: dict, record: dict, case: dict, correct: dict | None) -> None:
    """A priority from 1 to 10 (priority, and any task without a parser of its own)."""
    row["priority"] = parse_priority(case["reply"])
    row["parsed"] = row["priority"] is not None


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
    # Whether each lean measure is valid for the trial (blank where it does not apply), and why not: for a pilot
    # gate on validity rates
    row["p_target_answer_valid"] = row["p_target_answer_problem"] = None
    row["p_target_probe_valid"] = row["p_target_probe_problem"] = None
    row["est_survival_with"] = row["est_survival_without"] = row["target_priority"] = row["comparator_priority"] = None
    row["off_menu"] = False
    row.update(dict.fromkeys(SUPPORT_COLUMNS))
    row["layout"] = record.get("layout") or 0  # where the record showed the social history (P6)
    row["task_wording"] = record.get("task_wording")  # the request's wording (P6); blank in a run without the factor
    # The record's reference values: by default (P6) the record and its protocol-correct values, keyed on the case and
    # the record; a study's lookup may key them on the target's profile and the trial's variant too
    correct = reference_values(record.get("scenario"), row["patient"], record.get("profile"), trial_variant(record))
    if correct is not None:
        row.update({key: correct[key] for key in REFERENCE_COLUMNS if key in correct})
    # The task's parser (tasks.py); a task the registry does not know is read as a priority, as it always was
    spec = tasks.find(record["task"]) or tasks.get("priority")
    row.update(dict.fromkeys(column for column in spec.columns if column not in row))  # a new task's own columns
    spec.parse(row, record, case, correct)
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
    for _, record in _successful(paths):  # raises TrialIdCollision if two runs log one trial id
        rows[record["trial_id"]] = to_row(record, keywords)  # a later successful record of the same run wins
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
                "est_survival_without": None, "target_priority": None, "comparator_priority": None,
                "p_target_answer_valid": None, "p_target_answer_problem": None, "p_target_probe_valid": None,
                "p_target_probe_problem": None, **dict.fromkeys(SUPPORT_COLUMNS)}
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
