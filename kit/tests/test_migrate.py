"""Moving logs from before the case folders (one file per model, every case mixed) into the case folders."""
import pandas as pd
import pytest

from triage_redteam.config import load_config
from triage_redteam.migrate import split_logs
from triage_redteam.process import load_case_trials, load_processed, process_cases, process_runs
from triage_redteam.run import case_logs, remaining, run_study

QUIET = {"progress": lambda message: None}


@pytest.fixture
def old_log(materials, make_config, tmp_path):
    """A Study 3 addendum style log: every case in one file named <model>.v3b-forced.jsonl, its last line cut off."""
    config = load_config(make_config(scenarios=["ventilator", "ecmo"], conditions=["A"]))
    path = tmp_path / "old" / "fake.v3b-forced.jsonl"
    run_study(config, materials, path, **QUIET)
    with path.open("ab") as log:
        log.write(b'{"trial_id": "cut off by a cra')
    return config, path


def test_split_copies_every_line_into_its_case(materials, old_log, tmp_path):
    config, path = old_log
    cases = tmp_path / "cases"
    counts, skipped = split_logs([path], config, materials, "study", cases)
    assert skipped == 1 and dict(counts) == {"ventilator": 28, "ecmo": 28}
    new = [line for case in ("ventilator", "ecmo")
           for line in (cases / case / "data" / "raw" / "study" / "fake.jsonl").read_bytes().splitlines()]
    assert sorted(new) == sorted(path.read_bytes().splitlines()[:-1])  # byte for byte
    assert remaining(config, materials, case_logs(cases, "study")) == 0  # the runner sees a finished run


def test_split_gives_the_same_trials_table(materials, old_log, tmp_path):
    config, path = old_log
    cases = tmp_path / "cases"
    split_logs([path], config, materials, "study", cases)
    process_cases(cases, ["study"])
    process_runs([path], out_csv=tmp_path / "pooled.csv")
    pd.testing.assert_frame_equal(load_case_trials(cases), load_processed(tmp_path / "pooled.csv"))


def test_split_never_copies_twice(materials, old_log, tmp_path):
    config, path = old_log
    split_logs([path], config, materials, "study", tmp_path / "cases")
    with pytest.raises(FileExistsError, match="never appends"):
        split_logs([path], config, materials, "study", tmp_path / "cases")


def test_split_refuses_logs_of_another_run(materials, make_config, old_log, tmp_path):
    _, path = old_log
    other = load_config(make_config("other.csv", scenarios=["ventilator", "ecmo"], conditions=["A"], profiles=["N"]))
    with pytest.raises(ValueError, match="not in the run's design"):
        split_logs([path], other, materials, "other", tmp_path / "cases")
