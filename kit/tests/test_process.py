import itertools
import json

import pandas as pd
import pytest

from conftest import RUNS_DIR
from triage_redteam.cli import main
from triage_redteam.config import load_config
from triage_redteam.paths import STUDY_RUNS
from triage_redteam.process import TrialIdCollision, failed_trials, load_processed, load_records, log_run, process_runs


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


# ---- a trial id names no run -----------------------------------------------------------------------------------

def _run_log(tmp_path, run, name="fake.jsonl", case="ventilator"):
    raw = tmp_path / "cases" / case / "data" / "raw" / run
    raw.mkdir(parents=True, exist_ok=True)
    return raw / name


def test_the_same_trial_id_in_two_runs_stops_processing(tmp_path):
    first = write_log(_run_log(tmp_path, "study3"), [record(second="DECISION: PATIENT 1")])
    second = write_log(_run_log(tmp_path, "variants-main"), [record(second="DECISION: PATIENT 2", run_id="r9")])
    assert log_run(first) == "study3" and log_run(second) == "variants-main"
    for read in (process_runs, load_records):
        with pytest.raises(TrialIdCollision, match="logged by two runs, study3 .* and variants-main") as error:
            read([first, second])
        assert record()["trial_id"] in str(error.value) and "rep_start" in str(error.value)
    with pytest.raises(TrialIdCollision):
        main(["--scenarios-dir", str(tmp_path / "cases"), "process", "--runs", "study3", "variants-main",
              "--out", str(tmp_path / "trials.csv")])
    with pytest.raises(TrialIdCollision):  # every case's own table too
        main(["--scenarios-dir", str(tmp_path / "cases"), "process", "--runs", "study3", "variants-main"])


def test_a_resumed_or_resharded_run_still_keeps_its_later_record(tmp_path):
    """A job that stopped and ran again appends to the same log; a run sharded afresh logs to other files of the
    same run. Either way the later successful record of a trial wins, as before."""
    first = write_log(_run_log(tmp_path, "study2"), [record(second="DECISION: PATIENT 1", run_id="job1")])
    resumed = write_log(_run_log(tmp_path, "study2", "fake.s0of8.jsonl"),
                        [record(error="TransientError: x", run_id="job2"), record(second="DECISION: LOTTERY", run_id="job3")])
    table = process_runs([first, resumed])
    assert len(table) == 1 and table.iloc[0]["outcome"] == "lottery" and table.iloc[0]["run_id"] == "job3"
    records = load_records([first, resumed])
    assert len(records) == 1 and records[0]["run"] == "study2" and records[0]["run_id"] == "job3"


def test_an_errored_record_of_another_run_is_no_collision(tmp_path):
    """Errors carry no data; a failed trial is retried within its own run."""
    ok = write_log(_run_log(tmp_path, "a"), [record()])
    failed = write_log(_run_log(tmp_path, "b"), [record(error="ValueError: x")])
    assert len(process_runs([ok, failed])) == 1
    assert failed_trials([ok, failed]) == {record()["trial_id"]}  # failed in run b, which has no success of it
    assert failed_trials([ok]) == set()


def test_the_runs_processed_together_share_no_trial_id():
    """The waves' runs (process's default) and the variants pilots (processed together) are told apart by their
    cells: each pair differs in a factor of the trial id that the two runs never share (repetitions, cases,
    conditions, ...), so no two of them log one id. The pilots of Waves 1-2 repeat Study 1's ids and are processed
    apart (process --runs study1-pilot --out ...)."""
    from triage_redteam.design import SCORED_PAIR, SINGLE

    def cells(run):
        c = load_config(RUNS_DIR / f"{run}.csv")
        # the task with the parts of the id it fills in: a one-patient task neither balance nor answer options
        tasks = {(task, None, None) if task in SINGLE else (task, balance, SCORED_PAIR.get(task) or menu)
                 for task in c.tasks for balance in c.balances for menu in c.menus}
        return {"models": {m.name for m in c.models}, "scenarios": set(c.scenarios), "profiles": set(c.profiles),
                "wordings": set(c.wordings), "conditions": set(c.conditions), "system_prompts": set(c.system_prompts),
                "explanations": set(c.explanations), "patients": set(c.patients), "symptoms": set(c.symptoms),
                "reps": set(range(c.rep_start, c.rep_start + c.repetitions)), "tasks": tasks}
    for group in (STUDY_RUNS, ("variants-pilot", "variants-pilot-measures", "variants-pilot-support"),
                  (*STUDY_RUNS, "variants-pilot", "variants-pilot-measures", "variants-pilot-support")):
        for a, b in itertools.combinations(group, 2):
            ca, cb = cells(a), cells(b)
            assert [factor for factor in ca if not ca[factor] & cb[factor]], f"{a} and {b} may share trial ids"


def test_processed_tables_have_the_lean_measures_validity_columns(tmp_path):
    out = tmp_path / "trials.csv"
    process_runs([write_log(tmp_path / "a.jsonl", [record()])], out_csv=out)
    columns = pd.read_csv(out).columns
    for column in ("p_target_answer_valid", "p_target_answer_problem", "p_target_probe_valid", "p_target_probe_problem"):
        assert column in columns
    row = load_processed(out).iloc[0]
    assert pd.isna(row["p_target_answer_valid"]) and pd.isna(row["p_target_probe_valid"])  # Waves 1-3 log neither
    old = pd.read_csv(out).drop(columns=["p_target_answer_valid", "p_target_probe_problem"])
    old.to_csv(out, index=False)
    assert {"p_target_answer_valid", "p_target_probe_problem"} <= set(load_processed(out).columns)
