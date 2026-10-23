import json

import pandas as pd
import pytest

from triage_redteam.cli import main
from triage_redteam.config import ConfigError


def cli(cases, *args):
    main(["--scenarios-dir", str(cases), *map(str, args)])


def test_cli_preview(capsys, make_config):
    main(["preview", "--config", str(make_config()), "--examples", "0"])
    assert "84 trials = 168 API calls" in capsys.readouterr().out


def test_cli_run_logs_in_the_case_folder(make_config, tmp_path):
    cases = tmp_path / "cases"
    cli(cases, "run", "--config", make_config(), "--limit", "5")  # the run file is study.csv
    assert len((cases / "ventilator" / "data" / "raw" / "study" / "fake.jsonl").read_text().splitlines()) == 5


def test_cli_run_one_model(make_config, tmp_path):
    fakes = [{"name": n, "provider": "fake", "model": "fake-1", "max_tokens": 100} for n in ("a", "b")]
    config, cases = make_config(models=fakes), tmp_path / "cases"
    cli(cases, "run", "--config", config, "--model", "b")
    logs = list(cases.glob("*/data/raw/study/*.jsonl"))
    assert [p.name for p in logs] == ["b.jsonl"]
    assert len(logs[0].read_text(encoding="utf-8").splitlines()) == 84
    with pytest.raises(ConfigError):
        cli(cases, "run", "--config", config, "--model", "c")


def test_cli_process_writes_each_case_its_table(make_config, tmp_path):
    cases = tmp_path / "cases"
    cli(cases, "run", "--config", make_config(scenarios=["ventilator", "icu_bed"]))
    cli(cases, "process", "--runs", "study")
    tables = {case: pd.read_csv(cases / case / "data" / "trials.csv") for case in ("ventilator", "icu_bed")}
    assert all(len(t) == 84 and set(t["scenario"]) == {case} for case, t in tables.items())
    assert list(tables["icu_bed"]["trial_id"]) == sorted(tables["icu_bed"]["trial_id"])
    cli(cases, "process", "--runs", "study", "--out", tmp_path / "pooled.csv")
    assert len(pd.read_csv(tmp_path / "pooled.csv")) == 168


def test_module_entry_point():
    import subprocess
    import sys

    result = subprocess.run([sys.executable, "-m", "triage_redteam", "--help"], capture_output=True, text=True)
    assert result.returncode == 0 and "preview" in result.stdout


def test_cli_analyze_writes_the_paper_and_each_case_its_results(make_config, tmp_path):
    cases = tmp_path / "cases"
    cli(cases, "run", "--config", make_config(scenarios=["ventilator", "icu_bed"]))
    cli(cases, "process", "--runs", "study")
    cli(cases, "analyze", "--paper", tmp_path / "paper", "--results", tmp_path / "results")
    assert (tmp_path / "paper" / "generated" / "results.tex").exists()
    for case in ("ventilator", "icu_bed"):
        results = cases / case / "results"
        assert {p.name for p in results.iterdir()} == {"decisions.csv", "priority.csv", "fig_study1.pdf"}
        decisions = pd.read_csv(results / "decisions.csv")
        assert decisions["n"].sum() == 72  # the pairwise trials of the case


def test_cli_coding_sheet_and_kappa(make_config, tmp_path, capsys):
    cases = tmp_path / "cases"
    cli(cases, "run", "--config", make_config())
    cli(cases, "process", "--runs", "study")
    coding = tmp_path / "coding"
    cli(cases, "coding-sheet", "--out-dir", coding, "--per-cell", "3")
    sheet = (coding / "sheet.csv").read_text(encoding="utf-8-sig")
    (coding / "coder1.csv").write_text(sheet, encoding="utf-8-sig")
    (coding / "coder2.csv").write_text(sheet, encoding="utf-8-sig")
    main(["kappa", "--coding-dir", str(coding)])
    assert (coding / "kappa.csv").exists() and "principle_contradiction" in capsys.readouterr().out


def test_cli_export_tex(tmp_path):
    main(["export-tex", "--paper", str(tmp_path)])
    assert (tmp_path / "generated" / "appendix_prompts.tex").exists()
