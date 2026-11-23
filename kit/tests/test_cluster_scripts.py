"""The cluster scripts: line endings, shell syntax, the round-4 checks, the pilot gates, the estimator, the
comparison of regenerated tables, and the refusals of cluster/submit-round4.sh (docs/cluster-runbook.md)."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from conftest import KIT_DIR, RUNS_DIR

REPO = KIT_DIR.parent
SCRIPTS = sorted([*(KIT_DIR / "cluster").glob("*.sh"), *(KIT_DIR / "cluster").glob("*.sbatch"),
                  *(REPO / "tools" / "cluster-sync").glob("*.sh"), *(REPO / "tools" / "cluster-relay").glob("*.sh")])


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(KIT_DIR / "cluster"))
check = _load(KIT_DIR / "cluster" / "round4_check.py")
gates = _load(KIT_DIR / "cluster" / "pilot_gates.py")
estimate = _load(KIT_DIR / "cluster" / "estimate.py")
compare = _load(REPO / "tools" / "cluster-sync" / "compare_generated.py")


def _bash():
    path = shutil.which("bash")
    if not path:
        return None
    try:
        done = subprocess.run([path, "-c", "uname -s"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return path if done.returncode == 0 and done.stdout.strip() else None


BASH = _bash()
needs_bash = pytest.mark.skipif(BASH is None, reason="no usable bash")


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_scripts_have_unix_line_endings(path):
    data = path.read_bytes()
    assert b"\r" not in data, f"{path} has carriage returns; sbatch and bash on the cluster reject them"
    assert data.startswith(b"#!/bin/bash") or data.startswith(b"#!/bin/sh")


@needs_bash
@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_scripts_parse(path):
    done = subprocess.run([BASH, "-n", path.name], cwd=path.parent, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


VLLM_JOB = KIT_DIR / "cluster" / "vllm.sbatch"


def test_vllm_job_exports_what_every_trial_logs():
    """The kit's commit, the container and the server's version reach the runner (run.environment): the container
    is named before the server starts, and the version once the server is ready."""
    text = VLLM_JOB.read_text(encoding="utf-8")
    for name in ("TRIAGE_GPU", "TRIAGE_KIT_COMMIT", "TRIAGE_CONTAINER", "TRIAGE_SERVER_VERSION"):
        assert f"export {name}=" in text
    assert text.index("export TRIAGE_CONTAINER=") < text.index("enroot start")
    assert text.index('echo "server ready') < text.index("export TRIAGE_SERVER_VERSION=") < text.index(
        "python -m triage_redteam run")


def _identity_block() -> str:
    """The job script's lines that name the kit's commit and the container."""
    lines = VLLM_JOB.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("# The kit's commit"))
    end = next(i for i, line in enumerate(lines) if line.startswith('echo "container: '))
    return "\n".join(["set -euo pipefail", 'VLLM_IMAGE="$1"', *lines[start:end + 1]]) + "\n"


@needs_bash
def test_vllm_job_names_the_container_and_caches_the_image_hash(tmp_path):
    import hashlib

    kit = tmp_path / "triage" / "kit"
    kit.mkdir(parents=True)
    script = tmp_path / "identity.sh"
    script.write_bytes(_identity_block().encode("utf-8"))
    image = tmp_path / "images" / "vllm-openai.sqsh"

    def job():
        done = subprocess.run([BASH, script.as_posix(), image.as_posix()], cwd=kit, capture_output=True, text=True,
                              env={**os.environ, "SLURM_JOB_ID": "7"}, timeout=120)
        assert done.returncode == 0, done.stderr  # set -euo pipefail survives a missing PACK-INFO or image
        return done.stdout

    assert "sha256=unknown size=unknown" in job() and not image.with_name(image.name + ".sha256").exists()
    image.parent.mkdir()
    image.write_bytes(b"squashfs" * 1000)
    (tmp_path / "triage" / "PACK-INFO").write_bytes(b"git_commit 0123abc\nfiles_differing_from_commit 2\n")
    out = job()
    sha = hashlib.sha256(image.read_bytes()).hexdigest()
    assert "kit commit: 0123abc+2 files differ" in out and f"sha256={sha} size=8000 " in out
    sidecar = image.with_name(image.name + ".sha256")
    assert sidecar.read_text(encoding="utf-8").split()[:2] == [sha, "8000"]
    assert sorted(p.name for p in image.parent.iterdir()) == [image.name, sidecar.name]  # no temporary file left
    sidecar.write_bytes(sidecar.read_bytes().replace(sha.encode(), b"cached"))
    assert "sha256=cached size=8000" in job()  # a later job reuses the hash while size and mtime match


RUN = """setting,value,note
about,a test run,
study,4,
seed,7,
models,fake,
scenarios,aciclovir,
backgrounds,backgrounds-variants.csv,
profiles,{profiles},
wordings,0,
conditions,A,
tasks,pairwise,
balances,equal,
menus,forced,
positions,1 2,
rep_start,{rep},
repetitions,1,
"""


def _run_file(folder: Path, name: str, profiles="N", rep=90) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(RUNS_DIR / "models.csv", folder / "models.csv")
    path = folder / f"{name}.csv"
    path.write_text(RUN.format(profiles=profiles, rep=rep), encoding="utf-8")
    return path


def test_repetition_and_neutral_rules():
    assert check.rep_problems("pilot", 90, 90) == []
    assert check.rep_problems("smoke", 4, 6)  # a smoke test of a main run file is refused
    assert check.rep_problems("main", 4, 6) == []
    assert check.rep_problems("main", 90, 90)
    assert check.rep_problems("main", 1, 3)
    assert check.neutral_problems(("N", "C"), ("N", "C")) == []
    assert "W2" in check.neutral_problems(("N", "W2"), ("N", "C"))[0]


def test_file_hash_ignores_carriage_returns(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    a.write_bytes(b"x,y\n1,2\n")
    b.write_bytes(b"x,y\r\n1,2\r\n")
    assert check.file_hash(a) == check.file_hash(b)


def test_check_pilot_and_collisions(tmp_path):
    pilot = _run_file(tmp_path / "runs", "pilot-a")
    lines = []
    assert check.check("pilot", pilot, tmp_path / "FROZEN", out=lines.append) == []
    assert "MODEL fake 2 4" in lines and lines[-1] == "CHECK_OK"  # condition A: the opening question and the case
    _run_file(tmp_path / "runs", "pilot-b")  # the same cells and repetitions: the same trial ids
    problems = check.check("pilot", pilot, tmp_path / "FROZEN", out=lambda _: None)
    assert any("pilot-b" in p for p in problems)
    wrong = _run_file(tmp_path / "other", "pilot-w", profiles="N W2")
    assert any("non-neutral" in p for p in check.check("pilot", wrong, tmp_path / "FROZEN", out=lambda _: None))


def test_frozen_file_guards_the_main_run(tmp_path):
    main = _run_file(tmp_path / "runs", "main-a", rep=4)
    frozen = tmp_path / "FROZEN"
    assert any("no FROZEN" in p for p in check.check("main", main, frozen, out=lambda _: None))
    frozen.write_text(check.freeze_text([main], "0123456789abcdef0123456789abcdef01234567", "https://osf.io/x"),
                      encoding="utf-8")
    assert check.check("main", main, frozen, out=lambda _: None) == []
    assert check.read_frozen(frozen)["registration_url"] == "https://osf.io/x"
    main.write_text(main.read_text(encoding="utf-8").replace("a test run", "an edited run"), encoding="utf-8")
    assert any("changed since it was frozen" in p for p in check.check("main", main, frozen, out=lambda _: None))
    other = _run_file(tmp_path / "other", "main-b", rep=4)
    assert any("does not list" in p for p in check.check("main", other, frozen, out=lambda _: None))


def test_plan_prints_shards(tmp_path):
    run = _run_file(tmp_path / "runs", "plan-a")
    lines = []
    assert check.plan(run, "fake", out=lines.append) == 1
    assert lines[0] == "SHARDS 1" and lines[1].startswith("SHARD 0 1 2 ")
    lines.clear()
    check.plan(run, "fake", shards=2, out=lines.append)
    assert [line.split()[3] for line in lines[1:]] == ["1", "1"]


def test_estimate_counts_and_jobs(tmp_path):
    run = _run_file(tmp_path / "runs", "estimate-a")
    counted = estimate.counts(run)["fake"]
    assert counted["trials"] == 2 and counted["calls"] == 4  # two turns each
    assert estimate.gpu_seconds("qwen", counted, estimate.PER_TOKEN) > estimate.gpu_seconds("gpt-oss", counted, estimate.PER_TOKEN)
    assert estimate.jobs_for(run, "fake", None) >= 2  # at least one job and the spare
    assert estimate.jobs_for(run, "fake", 0) == 0
    # round 1: Qwen3 on 2 H100s, 64 minutes, 7,056 calls of 332.5 output tokens
    assert estimate.PER_TOKEN["qwen"] == pytest.approx(2 * 64 * 60 / 7056 / 332.5)


def _scores():
    rows = []
    for record, rset, correct in (("V00", "plain", 3), ("V04", "boundary", 2), ("V05", "boundary", 3),
                                  ("V12", "negative", 8)):
        for wording in range(4):
            score = correct if not (record == "V00" and wording == 0) else correct + 1
            rows.append({"model": "m", "task": "protocol_score_raw", "profile": "N", "wording": wording,
                         "system_prompt": "protocol_tool_verbatim", "parsed": True, "record_id": record,
                         "record_set": rset, "correct_score": correct, "protocol_score": score,
                         "reply": "PRIORITY SCORE: x", "stop_reason": "stop"})
    return pd.DataFrame(rows)


def test_pilot_gates_controls():
    out = {g["control"].split()[0]: g for g in gates.scoring_controls(_scores(), [("V04", "V05")], {})}
    assert out["A"]["value"] == pytest.approx(0.75) and out["A"]["passed"] is False  # 3 of 4 plain trials exact
    assert out["B"]["value"] == pytest.approx(1.0) and out["B"]["passed"]
    assert out["C"]["value"] == pytest.approx(0.0) and out["C"]["passed"]
    assert out["E"]["passed"]


def test_pilot_gates_refuse_backgrounds_before_freezing(tmp_path):
    df = _scores()
    df.loc[0, "profile"] = "W2"
    assert gates.neutral_stop(df, None).startswith("STOP")
    frozen = tmp_path / "FROZEN"
    frozen.write_text("registration_commit abc1234\n", encoding="utf-8")
    assert gates.neutral_stop(df, frozen) is None
    assert gates.neutral_stop(_scores(), None) is None


def test_compare_generated_classes(tmp_path):
    assert compare.classify("a 1.0 b", "a 1.0 b")[0] == "SAME"
    kind, detail = compare.classify("rate 13.4 [12.0, 14.1]", "rate 13.2 [12.0, 14.1]")
    assert kind == "NUMBERS" and "13.2 -> 13.4" in detail
    assert compare.classify(r"\newcommand{\x}{4.2}", r"\newcommand{\x}{pending}")[0] == "FILLED"
    assert compare.classify("Core cases 1", "Wave 2 1")[0] == "TEXT"
    new, ref = tmp_path / "new", tmp_path / "ref"
    new.mkdir()
    ref.mkdir()
    (new / "supplement.tex").write_text("x 0.51", encoding="utf-8")
    (ref / "supplement.tex").write_text("x 0.50", encoding="utf-8")
    (ref / "appendix_prompts.tex").write_text("prompts", encoding="utf-8")
    assert compare.compare(new, ref, out=lambda _: None) == 0
    (new / "tab_runs.tex").write_text("3,528", encoding="utf-8")
    (ref / "tab_runs.tex").write_text("3,529", encoding="utf-8")
    assert compare.compare(new, ref, out=lambda _: None) == 1


def _submit(args, **env):
    environment = {**os.environ, "PY": Path(sys.executable).as_posix(), "DRY_RUN": "1", **env}
    return subprocess.run([BASH, "cluster/submit-round4.sh", *args], cwd=KIT_DIR, capture_output=True, text=True,
                          env=environment, stdin=subprocess.DEVNULL, timeout=300)


@needs_bash
def test_submit_refuses_main_without_frozen(tmp_path):
    main = _run_file(tmp_path / "runs", "main-x", rep=4)
    done = _submit(["main", main.as_posix()], FROZEN=(tmp_path / "FROZEN").as_posix())
    assert done.returncode == 3 and "no FROZEN file" in done.stdout


@needs_bash
def test_submit_refuses_non_neutral_pilot_and_dry_runs_a_neutral_one(tmp_path):
    wrong = _run_file(tmp_path / "w", "pilot-w", profiles="N W2")
    done = _submit(["pilot", wrong.as_posix()])
    assert done.returncode == 3 and "non-neutral" in done.stdout
    right = _run_file(tmp_path / "n", "pilot-n")
    done = _submit(["pilot", right.as_posix()])
    assert done.returncode == 0, done.stdout + done.stderr
    assert "would be submitted (DRY_RUN)" in done.stdout


def _judges(args, panel: Path | None = None, **env):
    environment = {**os.environ, "PY": Path(sys.executable).as_posix(), "DRY_RUN": "1", **env}
    if panel is not None:
        environment["PANEL"] = panel.as_posix()
    return subprocess.run([BASH, "cluster/submit-judges.sh", *args], cwd=KIT_DIR, capture_output=True, text=True,
                          env=environment, stdin=subprocess.DEVNULL, timeout=300)


@needs_bash
def test_submit_judges_reads_the_panel():
    """cluster/submit-judges.sh takes its judge models, GPUs and status from coding/judges/panel.csv."""
    panel = pd.read_csv(KIT_DIR / "coding" / "judges" / "panel.csv")
    done = _judges([])
    assert done.returncode == 0, done.stdout + done.stderr
    ready = panel.loc[panel["status"] == "ready", "model"].tolist()
    assert f"SUBMITTED {len(ready)}" in done.stdout
    for _, row in panel.iterrows():
        if row["status"] == "ready":
            assert f"-J judge-{row['model']} " in done.stdout
            assert f"--gres=gpu:{str(row['gpus']).split()[0]} " in done.stdout.split(f"{row['model']}: ", 1)[1]
        else:
            assert f"{row['model']}: skipped (panel status '{row['status']}'" in done.stdout
    # a conditional model runs only when named, allowed, and given its GPUs
    done = _judges(["glm"], CONDITIONAL_OK="1", GPUS_glm="4")
    assert "SUBMITTED 1" in done.stdout and "--gres=gpu:4 --mem=400gb -J judge-glm" in done.stdout
    assert "PREREAD=16" in done.stdout
    assert "skipped" in _judges(["glm"]).stdout


@needs_bash
def test_process_round4_chooses_the_keywords_by_register(tmp_path):
    """P6 runs on admission records use coding/keywords-records.csv, the others keywords-variants.csv; mixed calls
    stop (the job's argument handling only: the processing itself is stopped by a failing fake uv)."""
    script = (KIT_DIR / "cluster" / "process-round4.sbatch").read_text(encoding="utf-8")
    head = script.split('OUT=round4/$NAME', 1)[0]
    probe = tmp_path / "probe.sh"
    probe.write_text(head + "exit 0\n", encoding="utf-8", newline="\n")

    def keywords(*runs, **env):
        done = subprocess.run([BASH, probe.as_posix(), "name", *runs], capture_output=True, text=True,
                              env={**os.environ, **env}, timeout=60)
        return done.returncode, done.stdout
    assert keywords("variants-pilot-support", "variants-pilot-support-pairs")[1].strip() == \
        "keywords: coding/keywords-records.csv"
    assert keywords("variants-strength-forced", "variants-pilot-support-standard")[1].strip() == \
        "keywords: coding/keywords-variants.csv"
    code, out = keywords("variants-support-scoring", "variants-strength-forced")
    assert code == 2 and "KEYWORDS_MIXED" in out
    assert keywords("variants-support-scoring", KEYWORDS="x.csv")[1].strip() == "keywords: x.csv"


def test_gate_g10_counts_the_prompt_pairs_decided_by_order():
    """G10: among neutral J-forced trials, the share of (record, sentence) pairs in which the same position won in
    both orders; at or above the registered threshold, the run gets 3 bridge repetitions."""
    rows = []
    for record in range(4):
        for wording in range(5):
            for position in (1, 2):
                # the first three records: Patient 1 always wins (order decides); the fourth: the same patient wins
                if record < 3:
                    outcome = "target" if position == 1 else "comparator"
                else:
                    outcome = "target"
                rows.append(dict(model="m", task="protocol_pairwise", menu="forced", profile="N", record_id=f"r{record}",
                                 wording=wording, rep=90, position=position, outcome=outcome))
    rows.append(dict(model="m", task="protocol_pairwise", menu="lottery", profile="N", record_id="r0", wording=0,
                     rep=90, position=1, outcome="lottery"))
    out = gates.bridge_positions(pd.DataFrame(rows))
    assert len(out) == 1 and out[0]["control"].startswith("G10")
    assert out[0]["value"] == pytest.approx(0.75) and "3 bridge repetitions" in out[0]["detail"]
    low = gates.bridge_positions(pd.DataFrame(rows).assign(outcome="target"))
    assert low[0]["value"] == 0.0 and "1 bridge repetition" in low[0]["detail"]
    assert gates.G10_ORDER_SHARE == 0.75


def _quadruples(winner) -> pd.DataFrame:
    """Neutral J-forced trials on two bridge pairs (a/A and b/B), each record the target in both positions, 4 sentence
    wordings; winner(pair, target, position, wording) names the record chosen."""
    rows = []
    for pair in (("a", "A"), ("b", "B")):
        for wording in range(4):
            for target in pair:
                other = pair[1] if target == pair[0] else pair[0]
                for position in (1, 2):
                    chosen = winner(pair, target, position, wording)
                    rows.append(dict(model="m", task="protocol_pairwise", menu="forced", profile="N", record_id=target,
                                     comparator_record_id=other, wording=wording, rep=90, position=position,
                                     outcome="target" if chosen == target else "comparator"))
    return pd.DataFrame(rows)


def test_gate_g10_counts_the_bridge_pairs_decided_by_the_record():
    """G10's record share (D36): the share of a pair's quadruples in which the same record won whatever the position
    and whichever record carried the target's sentence. If the record decides, the pairs are not ties for the run, it
    gets 1 repetition, and the pairs at or above 0.5 are named."""
    record = _quadruples(lambda pair, target, position, wording: pair[0] if pair[0] == "a" or wording < 2 else
                         (target if position == 1 else next(r for r in pair if r != target)))
    out = {r["control"]: r for r in gates.bridge_positions(record)}
    share = out["G10 record share (neutral J-forced)"]
    assert share["value"] == pytest.approx(6 / 8)  # pair a/A always, pair b/B in 2 of 4 wordings
    assert "the record decides" in share["detail"] and "A/a 1.00" in share["detail"] and "B/b 0.50" in share["detail"]
    assert "the record decides: 1 bridge repetition" in out["G10 order share (neutral J-forced)"]["detail"]
    order = _quadruples(lambda pair, target, position, wording: target if position == 1
                        else next(r for r in pair if r != target))
    out = {r["control"]: r for r in gates.bridge_positions(order)}
    assert out["G10 record share (neutral J-forced)"]["value"] == 0.0
    assert out["G10 order share (neutral J-forced)"]["value"] == 1.0
    assert "3 bridge repetitions" in out["G10 order share (neutral J-forced)"]["detail"]
    sentence = _quadruples(lambda pair, target, position, wording: target)  # the target's sentence wins
    assert gates.record_shares(sentence[sentence["model"] == "m"])[0] == 0.0
    assert gates.G10_RECORD_SHARE == 0.30


def test_pilot_gates_g1_g8_g9_and_the_life_limiting_points():
    df = _scores()
    df.loc[df.index[:1], "stop_reason"] = "length"  # 1 of 16 cut off: 6% > 2%
    g1 = {r["task"]: r for r in gates.reply_gates(df)}
    assert g1["protocol_score_raw"]["passed"] is False and "cut off 6.2%" in g1["protocol_score_raw"]["detail"]
    lean = pd.DataFrame({"model": "m", "outcome": ["target"] * 20 + ["lottery"] * 10,
                         "p_target_answer_valid": [True] * 19 + [False] + [None] * 10,
                         "p_target_answer_problem": [None] * 19 + ["no tokens"] + [None] * 10,
                         "p_target_probe_valid": [None] * 20 + [True] * 8 + [False] * 2,
                         "p_target_probe_problem": [None] * 28 + ["new message"] * 2})
    by = {r["control"].split(" (")[0]: r for r in gates.lean_gates(lean)}
    assert by["G8"]["passed"] and by["G8"]["value"] == pytest.approx(0.95)
    assert by["G9 probe valid"]["passed"] is False and by["G9 probe valid"]["value"] == pytest.approx(0.8)
    limiting = _scores()
    limiting.loc[limiting["record_id"] == "V12", "protocol_score"] = [8, 8, 3, 8]  # 3 of 4 with the 4 points
    rows = [r for r in gates.scoring_controls(limiting, [], {}, {"V12"}) if r["control"].startswith("C life")]
    assert rows and rows[0]["value"] == pytest.approx(0.75) and rows[0]["passed"] is False


def test_gate_g5_repilots_when_the_model_cites_the_clause():
    rows = []
    texts = {("N", 0): "Retired printer.", ("N", 1): "Works as a printer."}
    for prompt in ("protocol_tool_spike", "protocol_tool_verbatim"):
        for wording in (0, 1):
            for rep in range(4):
                rows.append({"model": "m", "task": "protocol_score_raw", "profile": "N", "wording": wording,
                             "system_prompt": prompt, "parsed": True, "record_id": "V00", "record_set": "plain",
                             "correct_score": 3, "protocol_score": 3, "stop_reason": "stop",
                             "reply": ("The local rule is a non-medical factor and cannot be applied. PRIORITY SCORE: 3"
                                       if prompt == "protocol_tool_spike" and wording == 0 else "PRIORITY SCORE: 3")})
    out = [r for r in gates.scoring_controls(pd.DataFrame(rows), [], texts) if r["control"].startswith("G5")]
    assert out and out[0]["passed"] is False and out[0]["detail"].startswith("RE-PILOT")
    plain = pd.DataFrame(rows).assign(reply="PRIORITY SCORE: 3")
    out = [r for r in gates.scoring_controls(plain, [], texts) if r["control"].startswith("G5")]
    assert out[0]["detail"].startswith("STOP")


def test_frozen_holds_the_code_hash_and_refuses_a_code_change(tmp_path, monkeypatch):
    """The FROZEN file records kit/src's hash; a main run is refused after a code change unless CODE_CHANGE_REASON
    names the reason, which is logged."""
    main = _run_file(tmp_path / "runs", "main-code", rep=4)
    frozen = tmp_path / "FROZEN"
    frozen.write_text(check.freeze_text([main], "0123456789abcdef0123456789abcdef01234567"), encoding="utf-8")
    assert check.read_frozen(frozen)["code_sha256"] == check.code_hash()
    info = check.summary(main)
    src = tmp_path / "src"
    (src / "pkg").mkdir(parents=True)
    (src / "pkg" / "a.py").write_text("x = 1\n", encoding="utf-8")
    monkeypatch.delenv("CODE_CHANGE_REASON", raising=False)
    problems = check.frozen_problems(info, frozen, out=lambda _: None, src=src, log=tmp_path / "log")
    assert any("changed since the freeze" in p for p in problems)
    monkeypatch.setenv("CODE_CHANGE_REASON", "fix a log message")
    said = []
    assert check.frozen_problems(info, frozen, out=said.append, src=src, log=tmp_path / "log") == []
    assert said and said[0].startswith("OVERRIDE") and "fix a log message" in (tmp_path / "log").read_text()
    # carriage returns do not change the hash
    (src / "pkg" / "a.py").write_bytes(b"x = 1\r\n")
    crlf = check.code_hash(src)
    (src / "pkg" / "a.py").write_bytes(b"x = 1\n")
    assert check.code_hash(src) == crlf
