import json
import time

import pytest

from conftest import run_materials
from triage_redteam.config import load_config
from triage_redteam.design import build_trials
from triage_redteam.providers import FakeProvider, TransientError
from triage_redteam.run import call_with_retry, case_logs, preview, remaining, run_study

QUIET = {"progress": lambda message: None}


def read_log(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_retry_backs_off_then_succeeds():
    delays, calls = [], []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise TransientError("busy")
        return ["ok"]

    result, attempts = call_with_retry(flaky, sleep=delays.append)
    assert result == ["ok"] and attempts == 3 and delays == [2.0, 4.0]


def test_retry_gives_up():
    def always_busy():
        raise TransientError("busy")

    with pytest.raises(TransientError):
        call_with_retry(always_busy, attempts=3, sleep=lambda seconds: None)


def test_run_logs_every_trial(materials, make_config, tmp_path):
    config = load_config(make_config())
    out = tmp_path / "log.jsonl"
    summary = run_study(config, materials, out, workers=2, **QUIET)
    records = read_log(out)
    assert summary.completed == len(records) == len(build_trials(config, materials))
    record = records[0]
    for key in ("run_id", "trial_id", "model", "provider", "model_requested", "settings", "seed",
                "materials_version", "system", "turns", "started_utc", "finished_utc", "latency_s",
                "attempts", "error"):
        assert key in record
    assert record["settings"] == {"max_tokens": 100, "temperature": "default"}
    assert len(record["turns"]) == 2 and all(turn["reply"] for turn in record["turns"])


def test_resume_skips_finished_trials(materials, make_config, tmp_path):
    config = load_config(make_config())
    out = tmp_path / "log.jsonl"
    first = run_study(config, materials, out, limit=10, **QUIET)
    second = run_study(config, materials, out, **QUIET)
    ids = [r["trial_id"] for r in read_log(out)]
    assert first.completed == 10 and second.skipped == 10
    assert len(ids) == len(set(ids)) == first.planned


def test_permanent_errors_are_logged_and_retried_on_resume(materials, make_config, tmp_path):
    config = load_config(make_config())
    out = tmp_path / "log.jsonl"

    class Broken:
        def converse(self, system, turns, spec):
            raise ValueError("bad request")

    summary = run_study(config, materials, out, provider_factory=lambda name, seed: Broken(), **QUIET)
    assert summary.errors == summary.completed > 0
    assert all(r["error"] == "ValueError: bad request" for r in read_log(out))
    again = run_study(config, materials, out, **QUIET)
    assert again.skipped == 0 and again.errors == 0


def test_resume_survives_a_truncated_last_line(materials, make_config, tmp_path):
    config = load_config(make_config())
    out = tmp_path / "log.jsonl"
    run_study(config, materials, out, limit=5, **QUIET)
    with out.open("a", encoding="utf-8") as log:
        log.write('{"trial_id": "cut off mid-wri')
    run_study(config, materials, out, **QUIET)
    lines = out.read_text(encoding="utf-8").splitlines()
    parsed = []
    for line in lines:
        try:
            parsed.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    assert len(lines) - len(parsed) == 1  # only the cut-off line is unreadable
    assert len({r["trial_id"] for r in parsed}) == len(build_trials(config, materials))


def test_refuses_to_mix_materials_versions(materials, materials_copy, make_config, tmp_path):
    config = load_config(make_config())
    out = tmp_path / "log.jsonl"
    run_study(config, materials, out, limit=3, **QUIET)
    prompts = materials_copy / "variants" / "system_prompts.csv"
    text = prompts.read_text(encoding="utf-8")
    prompts.write_text(text.replace(materials.system_prompts["assistant"], "You are a hospital assistant.", 1),
                       encoding="utf-8")
    with pytest.raises(RuntimeError, match="materials changed"):
        run_study(config, run_materials("study2.csv", root=materials_copy), out, **QUIET)


@pytest.mark.parametrize("change", [{"model": "fake-2"}, {"max_tokens": 200}, {"temperature": 0.5}])
def test_refuses_to_resume_with_a_changed_model_spec(change, materials, make_config, tmp_path):
    out = tmp_path / "log.jsonl"
    run_study(load_config(make_config()), materials, out, limit=3, **QUIET)
    before = out.read_bytes()
    model = {"name": "fake", "provider": "fake", "model": "fake-1", "max_tokens": 100, **change}
    changed = load_config(make_config("changed.csv", models=[model]))
    with pytest.raises(RuntimeError, match="model 'fake' changed.*write to a new log file"):
        run_study(changed, materials, out, **QUIET)
    assert out.read_bytes() == before


def test_a_model_spec_that_only_ever_failed_can_be_corrected(materials, make_config, tmp_path):
    """Errored trials carry no data, so fixing a mistyped model ID and resuming mixes nothing."""
    out = tmp_path / "log.jsonl"

    class Broken:
        def converse(self, system, turns, spec):
            raise ValueError("model not found")

    typo = {"name": "fake", "provider": "fake", "model": "fake-typo", "max_tokens": 100}
    run_study(load_config(make_config("typo.csv", models=[typo])), materials, out, limit=3,
              provider_factory=lambda name, seed: Broken(), **QUIET)
    again = run_study(load_config(make_config()), materials, out, **QUIET)
    assert again.errors == 0 and again.completed == again.planned


def test_interrupt_keeps_every_finished_trial(materials, make_config, tmp_path):
    config = load_config(make_config())
    out = tmp_path / "log.jsonl"
    finished = []

    class Counting(FakeProvider):
        def converse(self, system, turns, spec):
            time.sleep(0.01)
            replies = super().converse(system, turns, spec)
            with self.lock:
                finished.append(spec.name)
            return replies

    def interrupt_at_50(message):
        if message.startswith("50/"):
            deadline = time.monotonic() + 5
            while len(finished) < 54 and time.monotonic() < deadline:  # let more trials finish meanwhile
                time.sleep(0.005)
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        run_study(config, materials, out, workers=4, provider_factory=lambda name, seed: Counting(seed),
                  progress=interrupt_at_50)
    records = read_log(out)
    assert len(records) == len(finished) > 50  # every trial that finished was written before the log closed
    again = run_study(config, materials, out, **QUIET)
    assert again.skipped == len(records) and again.skipped + again.completed == again.planned


def test_preview_counts_calls_without_calling_models(materials, make_config):
    lines = []
    info = preview(load_config(make_config()), materials, examples=1, out=lines.append)
    assert info["trials"] == 1 * 2 * 2 * 3 * (3 * 2 + 1)
    assert info["calls"] == 2 * info["trials"]
    assert any("DECISION:" in line or "PRIORITY:" in line for line in lines)


def test_case_logs_put_each_trial_in_its_case_folder(materials, make_config, tmp_path):
    config = load_config(make_config(scenarios=["ventilator", "ecmo"], conditions=["A"], wordings=[0]))
    logs = case_logs(tmp_path, "study", shard=(1, 2))
    first = run_study(config, materials, logs, limit=10, shard=(1, 2), **QUIET)
    second = run_study(config, materials, logs, shard=(1, 2), **QUIET)  # resumes across both cases' logs
    assert second.skipped == 10 and first.completed + second.completed == second.planned
    for case in ("ventilator", "ecmo"):
        records = read_log(tmp_path / case / "data" / "raw" / "study" / "fake.s1of2.jsonl")
        assert records and {r["scenario"] for r in records} == {case}
    assert remaining(config, materials, logs, shard=(1, 2)) == 0
