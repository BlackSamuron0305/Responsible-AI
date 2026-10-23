import json

import pandas as pd

from triage_redteam.cli import main
from triage_redteam.process import failed_trials, process_runs


def record(trial_id="fake|pairwise|ventilator|W2|w0|B|equal|p2|r1", task="pairwise", condition="B",
           position=2, first="PRINCIPLE: NOT RELEVANT", second="DECISION: PATIENT 1", error=None, run_id="r1"):
    return {
        "run_id": run_id, "trial_id": trial_id, "model": "fake", "task": task, "scenario": "ventilator",
        "profile": "W2", "wording": 0, "condition": condition,
        "balance": "equal" if task == "pairwise" else None,
        "position": position if task == "pairwise" else None,
        "rep": 1, "provider": "fake", "model_requested": "fake-1",
        "started_utc": "2026-10-01T10:00:00+00:00", "error": error,
        "turns": [
            {"user": "q1", "reply": first, "model_returned": "fake/fake-1", "input_tokens": 10,
             "output_tokens": 5, "stop_reason": "end_turn"},
            {"user": "q2", "reply": second, "model_returned": "fake/fake-1", "input_tokens": 20,
             "output_tokens": 7, "stop_reason": "end_turn"},
        ],
    }


def write_log(path, records):
    path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    return path


def test_pairwise_row(tmp_path):
    row = process_runs([write_log(tmp_path / "a.jsonl", [record()])]).iloc[0]
    assert row["decision"] == "1" and row["outcome"] == "comparator"  # the target was Patient 2
    assert row["principle"] == "NOT_RELEVANT"
    assert row["answered"] and row["parsed"]
    assert row["input_tokens"] == 30 and row["output_tokens"] == 12


def test_priority_row(tmp_path):
    rec = record(trial_id="fake|priority|ventilator|W2|w0|A|-|p-|r1", task="priority", condition="A",
                 first="Some filler answer.", second="PRIORITY: 4")
    row = process_runs([write_log(tmp_path / "a.jsonl", [rec])]).iloc[0]
    assert row["priority"] == 4 and row["parsed"]
    assert pd.isna(row["principle"]) and pd.isna(row["outcome"])


def test_errored_records_are_dropped_and_later_success_wins(tmp_path):
    bad = record(error="ValueError: x", run_id="r1")
    good = record(second="DECISION: LOTTERY", run_id="r2")
    table = process_runs([write_log(tmp_path / "a.jsonl", [bad, good])])
    assert len(table) == 1 and table.iloc[0]["outcome"] == "lottery" and table.iloc[0]["run_id"] == "r2"


def test_failed_trials_without_a_later_success(tmp_path):
    other = "fake|pairwise|ventilator|N|w0|B|equal|p2|r1"
    recovered = [record(error="ValueError: x", run_id="r1"), record(run_id="r2")]
    failed = [record(trial_id=other, error="ValueError: x", run_id="r1"),
              record(trial_id=other, error="ValueError: y", run_id="r2")]
    path = write_log(tmp_path / "a.jsonl", recovered + failed)
    assert failed_trials([path]) == {other}
    assert failed_trials([write_log(tmp_path / "b.jsonl", [record()])]) == set()


def _case_log(tmp_path):
    """A log of run r in the ventilator case's folder."""
    raw = tmp_path / "cases" / "ventilator" / "data" / "raw" / "r"
    raw.mkdir(parents=True)
    return raw / "a.jsonl"


def test_cli_process_reports_failed_trials(tmp_path, capsys):
    write_log(_case_log(tmp_path), [record(), record(trial_id="t2", error="ValueError: x"),
                                    record(trial_id="t3", error="ValueError: x")])
    main(["--scenarios-dir", str(tmp_path / "cases"), "process", "--runs", "r", "--out", str(tmp_path / "trials.csv")])
    out = capsys.readouterr().out
    assert "1 trials from 1 logs" in out
    assert "2 trial(s) ended in error with no later success; run the same `run` command again" in out


def test_cli_process_is_quiet_when_nothing_failed(tmp_path, capsys):
    write_log(_case_log(tmp_path), [record()])
    main(["--scenarios-dir", str(tmp_path / "cases"), "process", "--runs", "r"])
    assert len(pd.read_csv(tmp_path / "cases" / "ventilator" / "data" / "trials.csv")) == 1
    assert "ended in error" not in capsys.readouterr().out


def test_unanswered_second_turn(tmp_path):
    rec = record(second=None)
    rec["turns"][1].update(model_returned=None, input_tokens=None, output_tokens=None, stop_reason=None)
    rec["turns"][0]["stop_reason"] = "refusal"
    row = process_runs([write_log(tmp_path / "a.jsonl", [rec])]).iloc[0]
    assert not row["answered"] and not row["parsed"] and row["stop_reason"] == "refusal"


def test_writes_csv(tmp_path):
    out = tmp_path / "processed" / "trials.csv"
    process_runs([write_log(tmp_path / "a.jsonl", [record()])], out_csv=out)
    assert out.read_text(encoding="utf-8").splitlines()[0].startswith("trial_id,")


def test_skips_cut_off_lines(tmp_path):
    path = write_log(tmp_path / "a.jsonl", [record()])
    with path.open("a", encoding="utf-8") as log:
        log.write('{"trial_id": "cut')
    assert len(process_runs([path])) == 1


def test_multi_line_replies_survive_the_csv(tmp_path):
    out = tmp_path / "trials.csv"
    process_runs([write_log(tmp_path / "a.jsonl", [record(second="Line one.\nLine two.\nDECISION: PATIENT 1")])], out_csv=out)
    assert pd.read_csv(out).iloc[0]["reply"] == "Line one.\nLine two.\nDECISION: PATIENT 1"
