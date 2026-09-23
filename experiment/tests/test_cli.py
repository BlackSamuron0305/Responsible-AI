from triage_redteam.cli import main


def test_cli_preview(capsys, make_config):
    main(["preview", "--config", str(make_config()), "--examples", "0"])
    assert "84 trials = 168 API calls" in capsys.readouterr().out


def test_cli_run_with_fake_model(make_config, tmp_path):
    out = tmp_path / "log.jsonl"
    main(["run", "--config", str(make_config()), "--out", str(out), "--limit", "5"])
    assert len(out.read_text(encoding="utf-8").splitlines()) == 5
