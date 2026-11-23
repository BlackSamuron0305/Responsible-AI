import io
import json
import time
import urllib.request

import pytest

from conftest import run_materials
from triage_redteam import run
from triage_redteam.config import load_config
from triage_redteam.design import build_trials
from triage_redteam.providers import FakeProvider, TransientError
from triage_redteam.run import (call_with_retry, case_logs, environment, kit_commit, preview, remaining, run_study,
                                server_version)

ENVIRONMENT = ("TRIAGE_KIT_COMMIT", "TRIAGE_SERVER_VERSION", "TRIAGE_CONTAINER", "VLLM_BASE_URL")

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


def test_a_smoke_test_runs_the_first_trials_of_the_runs_order(materials, make_config, tmp_path):
    """`run --limit N` (LIMIT=N for cluster/vllm.sbatch): the first N planned trials not yet done, in the run's
    shuffled order, so a smoke test sees a mix of the design; the rest follow when the run resumes."""
    config = load_config(make_config())
    out = tmp_path / "log.jsonl"
    summary = run_study(config, materials, out, workers=3, limit=7, **QUIET)
    planned = [t.trial_id for t in build_trials(config, materials)]
    assert summary.completed == 7 and {r["trial_id"] for r in read_log(out)} == set(planned[:7])
    run_study(config, materials, out, limit=5, **QUIET)
    assert {r["trial_id"] for r in read_log(out)} == set(planned[:12])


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


# What a trial ran on besides the model (registration of round 4, W1): the kit's commit, the server's version and
# the container, in every record and in the run's first line.

def _no_request(*args, **kwargs):
    raise AssertionError("no request expected")


@pytest.fixture
def clean_environment(monkeypatch):
    for name in ENVIRONMENT:
        monkeypatch.delenv(name, raising=False)
    return monkeypatch


def test_environment_takes_what_the_job_script_sets(clean_environment):
    monkeypatch = clean_environment
    monkeypatch.setenv("TRIAGE_KIT_COMMIT", "abc123+2 files differ")
    monkeypatch.setenv("TRIAGE_SERVER_VERSION", "0.29.0")
    monkeypatch.setenv("TRIAGE_CONTAINER", "pyxis_vllm from /ws/images/vllm-openai.sqsh sha256=ff size=1 mtime=2")
    monkeypatch.setattr(run, "_git", _no_request)
    monkeypatch.setattr(urllib.request, "urlopen", _no_request)
    assert environment("vllm") == {"kit_commit": "abc123+2 files differ", "server_version": "0.29.0",
                                   "container": "pyxis_vllm from /ws/images/vllm-openai.sqsh sha256=ff size=1 mtime=2"}
    assert environment("anthropic")["server_version"] is None  # an API's server version is never known
    assert environment("vllm", commit="given")["kit_commit"] == "given"


def test_environment_outside_the_cluster(clean_environment):
    clean_environment.setattr(run, "_git", lambda *args, cwd: {"rev-parse": "deadbeef\n", "status": ""}[args[0]])
    assert environment("fake") == {"kit_commit": "deadbeef", "server_version": None, "container": None}


@pytest.mark.parametrize("status, expected", [("", "deadbeef"), (" M kit/x.py\n?? experiment/y.csv\n",
                                                                  "deadbeef+2 files differ"),
                                              (None, "deadbeef+unknown changes")])
def test_kit_commit_marks_a_checkout_that_differs(status, expected, clean_environment, tmp_path):
    calls = []

    def git(*args, cwd):
        calls.append(args)
        return {"rev-parse": "deadbeef\n", "status": status}[args[0]]

    clean_environment.setattr(run, "_git", git)
    assert kit_commit(tmp_path, tmp_path / "PACK-INFO") == expected
    assert calls[1] == ("status", "--porcelain", "--", ".", "../experiment")  # the kit's and the materials' files


def test_kit_commit_reads_pack_info_where_there_is_no_git(clean_environment, tmp_path):
    clean_environment.setattr(run, "_git", lambda *args, cwd: None)  # the cluster's copy is no git checkout
    pack = tmp_path / "PACK-INFO"  # as tools/cluster-sync/pack.sh writes it
    assert kit_commit(tmp_path, pack) == "unknown"
    pack.write_text("name triage-sync-x\ngit_commit 0123abc\ngit_branch main\nfiles_differing_from_commit 3\n"
                    "files 812\n", encoding="utf-8")
    assert kit_commit(tmp_path, pack) == "0123abc+3 files differ"
    pack.write_text("git_commit 0123abc\r\nfiles_differing_from_commit 0\r\n", encoding="utf-8")
    assert kit_commit(tmp_path, pack) == "0123abc"
    pack.write_text("git_commit 0123abc\n", encoding="utf-8")
    assert kit_commit(tmp_path, pack) == "0123abc+unknown changes"
    pack.write_text("name only\n", encoding="utf-8")
    assert kit_commit(tmp_path, pack) == "unknown"


def test_server_version_asks_the_vllm_server(clean_environment):
    asked = []

    def urlopen(url, timeout):
        asked.append((url, timeout))
        return io.BytesIO(b'{"version": "0.29.0"}')

    clean_environment.setenv("VLLM_BASE_URL", "http://127.0.0.1:20001/v1/")
    clean_environment.setattr(urllib.request, "urlopen", urlopen)
    assert server_version("vllm") == "0.29.0"
    assert asked == [("http://127.0.0.1:20001/version", 5.0)]
    assert server_version("ollama") is None and server_version("fake") is None and len(asked) == 1


@pytest.mark.parametrize("answer", [OSError("connection refused"), b"<html>not found</html>", b'{"other": 1}',
                                    b'{"version": ""}'])
def test_server_version_is_unknown_when_the_server_does_not_say(answer, clean_environment):
    def urlopen(url, timeout):
        if isinstance(answer, Exception):
            raise answer
        return io.BytesIO(answer)

    clean_environment.setattr(urllib.request, "urlopen", urlopen)
    assert server_version("vllm") == "unknown"


def test_records_and_the_first_line_name_the_environment(clean_environment, materials, make_config, tmp_path):
    vllm = [{"name": "fake", "provider": "vllm", "model": "fake-1", "max_tokens": 100}]
    config = load_config(make_config(models=vllm))
    fake_server = {"provider_factory": lambda name, seed: FakeProvider(seed)}
    clean_environment.setattr(urllib.request, "urlopen", lambda url, timeout: io.BytesIO(b'{"version": "0.29.0"}'))
    clean_environment.setattr(run, "_git", lambda *args, cwd: {"rev-parse": "deadbeef\n", "status": ""}[args[0]])
    plain = tmp_path / "plain.jsonl"
    run_study(config, materials, plain, **fake_server, **QUIET)

    clean_environment.setenv("TRIAGE_KIT_COMMIT", "0123abc")
    clean_environment.setenv("TRIAGE_SERVER_VERSION", "0.29.0")
    clean_environment.setenv("TRIAGE_CONTAINER", "pyxis_vllm from /ws/images/vllm-openai.sqsh sha256=ff")
    out, lines = tmp_path / "log.jsonl", []
    summary = run_study(config, materials, out, **fake_server, progress=lines.append)
    assert lines[0] == (f"run {summary.run_id}: kit 0123abc, server 0.29.0, "
                        "container pyxis_vllm from /ws/images/vllm-openai.sqsh sha256=ff")
    assert lines[1].startswith(f"run {summary.run_id}: ") and "trials to run" in lines[1]
    records = read_log(out)
    assert {(r["kit_commit"], r["server_version"], r["container"]) for r in records} == {
        ("0123abc", "0.29.0", "pyxis_vllm from /ws/images/vllm-openai.sqsh sha256=ff")}
    keys = list(records[0])
    assert keys[keys.index("gpu") + 1:keys.index("gpu") + 4] == ["kit_commit", "server_version", "container"]
    before = read_log(plain)
    assert {(r["kit_commit"], r["server_version"], r["container"]) for r in before} == {("deadbeef", "0.29.0", None)}
    # Neither the trials nor what the models see change with the environment
    assert sorted(r["trial_id"] for r in records) == sorted(r["trial_id"] for r in before) == sorted(
        t.trial_id for t in build_trials(config, materials))
    assert {r["materials_version"] for r in records} == {r["materials_version"] for r in before}
    by_id = {r["trial_id"]: r for r in before}
    assert all((r["system"], [t["user"] for t in r["turns"]]) == (by_id[r["trial_id"]]["system"],
                                                                   [t["user"] for t in by_id[r["trial_id"]]["turns"]])
               for r in records)


def test_a_run_with_several_providers_names_each_server(clean_environment, materials, make_config, tmp_path):
    models = [{"name": "fake", "provider": "fake", "model": "fake-1", "max_tokens": 100},
              {"name": "local", "provider": "vllm", "model": "fake-2", "max_tokens": 100}]
    config = load_config(make_config(models=models, profiles=["N"], conditions=["A"], wordings=[0]))
    clean_environment.setenv("TRIAGE_KIT_COMMIT", "0123abc")
    clean_environment.setenv("TRIAGE_SERVER_VERSION", "0.29.0")
    lines = []
    run_study(config, materials, tmp_path / "log.jsonl", provider_factory=lambda name, seed: FakeProvider(seed),
              progress=lines.append)
    assert lines[0].endswith(": kit 0123abc, server fake none; vllm 0.29.0, container none")
    servers = {(r["model"], r["server_version"]) for r in read_log(tmp_path / "log.jsonl")}
    assert servers == {("fake", None), ("local", "0.29.0")}


def test_run_trial_without_an_environment_logs_none(materials, make_config):
    from triage_redteam.render import render
    from triage_redteam.run import run_trial

    config = load_config(make_config())
    trial = build_trials(config, materials)[0]
    record = run_trial(trial, render(trial, materials), config.run_models()[0], FakeProvider(0), "run", 0, "v")
    assert (record["kit_commit"], record["server_version"], record["container"]) == (None, None, None)
