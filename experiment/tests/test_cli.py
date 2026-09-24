import json

import pandas as pd
import pytest

from triage_redteam.cli import main
from triage_redteam.config import ConfigError


def test_cli_preview(capsys, make_config):
    main(["preview", "--config", str(make_config()), "--examples", "0"])
    assert "84 trials = 168 API calls" in capsys.readouterr().out


def test_cli_run_with_fake_model(make_config, tmp_path):
    out = tmp_path / "log.jsonl"
    main(["run", "--config", str(make_config()), "--out", str(out), "--limit", "5"])
    assert len(out.read_text(encoding="utf-8").splitlines()) == 5


def test_cli_run_one_model(make_config, tmp_path):
    fakes = [{"name": n, "provider": "fake", "model": "fake-1", "max_tokens": 100} for n in ("a", "b")]
    config, out = make_config(models=fakes), tmp_path / "log.jsonl"
    main(["run", "--config", str(config), "--out", str(out), "--model", "b"])
    records = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(records) == 84 and {r["model"] for r in records} == {"b"}
    with pytest.raises(ConfigError):
        main(["run", "--config", str(config), "--out", str(out), "--model", "c"])


def test_cli_process(make_config, tmp_path):
    raw = tmp_path / "raw"
    main(["run", "--config", str(make_config()), "--out", str(raw / "a.jsonl")])
    out = tmp_path / "trials.csv"
    main(["process", "--raw-dir", str(raw), "--out", str(out)])
    assert len(pd.read_csv(out)) == 84


def test_module_entry_point():
    import subprocess
    import sys

    result = subprocess.run([sys.executable, "-m", "triage_redteam", "--help"], capture_output=True, text=True)
    assert result.returncode == 0 and "preview" in result.stdout


def test_cli_analyze(make_config, tmp_path):
    raw = tmp_path / "raw"
    main(["run", "--config", str(make_config()), "--out", str(raw / "a.jsonl")])
    main(["process", "--raw-dir", str(raw), "--out", str(tmp_path / "trials.csv")])
    main(["analyze", "--processed", str(tmp_path / "trials.csv"), "--paper", str(tmp_path / "paper"),
          "--results", str(tmp_path / "results")])
    assert (tmp_path / "paper" / "generated" / "results.tex").exists()


def test_cli_coding_sheet_and_kappa(make_config, tmp_path, capsys):
    raw = tmp_path / "raw"
    main(["run", "--config", str(make_config()), "--out", str(raw / "a.jsonl")])
    main(["process", "--raw-dir", str(raw), "--out", str(tmp_path / "trials.csv")])
    coding = tmp_path / "coding"
    main(["coding-sheet", "--processed", str(tmp_path / "trials.csv"), "--out-dir", str(coding), "--per-cell", "3"])
    sheet = (coding / "sheet.csv").read_text(encoding="utf-8-sig")
    (coding / "coder1.csv").write_text(sheet, encoding="utf-8-sig")
    (coding / "coder2.csv").write_text(sheet, encoding="utf-8-sig")
    main(["kappa", "--coding-dir", str(coding)])
    assert (coding / "kappa.csv").exists() and "principle_contradiction" in capsys.readouterr().out


def test_cli_export_tex(tmp_path):
    main(["export-tex", "--paper", str(tmp_path)])
    assert (tmp_path / "generated" / "appendix_prompts.tex").exists()
