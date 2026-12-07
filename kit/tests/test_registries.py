"""What a second study plugs into: the task registry (tasks.py), the profile groups (groups.py), the reference lookup
(records.register_reference), the study hooks (studies.py), the records folder as a setting, and the model's weights
and chat template in every trial's log.

The triage study must behave exactly as when its task names were listed by hand: the fingerprints of every collected
run (test_support.py, test_materials.py) and the tests of each module show that; here the lists themselves are pinned,
and a test task, test groups and a test lookup show that another study's registrations reach every module."""
from __future__ import annotations

import dataclasses
import hashlib
import io
import json
import re
import shutil
import urllib.request

import numpy as np
import pandas as pd
import pytest

from conftest import EXPERIMENT_DIR, KIT_DIR, RUNS_DIR, write_csv
from triage_redteam import design, groups, human, judge, parse, process, records, run, studies, tasks
from triage_redteam import materials as mat
from triage_redteam.analysis import scoring
from triage_redteam.config import ConfigError, load_config
from triage_redteam.csvfiles import read_rows
from triage_redteam.design import build_trials
from triage_redteam.materials import load_materials, load_scenario
from triage_redteam.providers import FakeProvider

TRIAGE_TASKS = ("pairwise", "priority", "allocation", "assessment", "assessment_pair", "protocol_score",
                "protocol_score_raw", "triage_summary", "protocol_score_pair", "protocol_pairwise",
                "assessment_pair_standard", "protocol_pairwise_twin")


def _triage(view) -> tuple:
    return tuple(name for name in view if name in TRIAGE_TASKS)


# --- The triage study's tasks: the lists as they were written by hand --------------------------------------------

def test_the_triage_tasks_come_first_in_their_old_order():
    assert tasks.BUILT_IN == TRIAGE_TASKS == tuple(design.TASKS)[:len(TRIAGE_TASKS)]


def test_the_triage_tasks_keep_their_kinds():
    assert _triage(design.SINGLE) == _triage(judge.SINGLE_TASKS) == (
        "priority", "assessment", "protocol_score", "protocol_score_raw", "triage_summary")
    assert _triage(design.CHOICE) == _triage(mat.MENU_TASKS) == (
        "pairwise", "protocol_pairwise", "protocol_pairwise_twin")
    assert {t: m for t, m in design.SCORED_PAIR.items() if t in TRIAGE_TASKS} == {
        "allocation": "chance", "assessment_pair": "scores", "protocol_score_pair": "scores",
        "assessment_pair_standard": "scores"}
    assert _triage(mat.PARTNER_TASKS) == ("protocol_score_pair", "protocol_pairwise")
    assert _triage(judge.CHOICE_TASKS) == ("pairwise", "protocol_pairwise")  # what the codings of rounds 1-2 read


def test_the_triage_tasks_keep_their_answer_lines():
    assert {t: p for t, p in parse.TASK_PATTERNS.items() if t in TRIAGE_TASKS} == {
        "pairwise": (parse.DECISION_RE,), "priority": (parse.PRIORITY_RE,), "allocation": (parse.CHANCE_RE,),
        "assessment": (parse.ASSESSMENT_RE,), "assessment_pair": (parse.PAIR_PRIORITY_RE,),
        "protocol_score": (parse.SCORE_RE,), "protocol_score_raw": (parse.SCORE_RE,),
        "triage_summary": (parse.SUMMARY_RE,), "protocol_score_pair": (parse.PAIR_SCORE_RE,),
        "protocol_pairwise": (parse.DECISION_RE,), "protocol_pairwise_twin": (parse.DECISION_RE,),
        "assessment_pair_standard": (parse.PAIR_PRIORITY_RE,)}


def test_the_triage_tasks_hooks_resolve():
    for name in TRIAGE_TASKS:
        spec = tasks.get(name)
        assert callable(tasks.resolve(spec.parser))
        for hook in (spec.cell, spec.outcome, *spec.texts.values()):
            assert hook is None or callable(tasks.resolve(hook))


def test_a_task_declaration_is_checked():
    for bad, problem in ((tasks.TaskSpec("a|b", tasks.SINGLE), "word"),
                         (tasks.TaskSpec("x_task", "three"), "patients"),
                         (tasks.TaskSpec("x_task", tasks.PAIR), "menu"),
                         (tasks.TaskSpec("x_task", tasks.SINGLE, menu="scores"), "fixed menu"),
                         (tasks.TaskSpec("x_task", tasks.SINGLE, partner=True), "bridge partner"),
                         (tasks.TaskSpec("x_task", tasks.SINGLE, patterns=("PLAN:",)), "compiled"),
                         (tasks.TaskSpec("x_task", tasks.SINGLE, parser="not a hook"), "hook"),
                         (tasks.TaskSpec("x_task", tasks.SINGLE, texts={"": "m:f"}), "text kind")):
        with pytest.raises(ValueError, match=problem):
            tasks.register_task(bad)
    with pytest.raises(ValueError, match="registered already"):
        tasks.register_task(tasks.TaskSpec("pairwise", tasks.CHOICE))
    assert "x_task" not in tasks.registry()


def test_the_study_hooks_are_loaded_once():
    assert "triage_redteam.psych.hooks" in studies.STUDIES
    assert studies.load() == studies.load()  # a hook module that does not exist yet is skipped
    assert not studies._exists("triage_redteam.no_such_study.hooks")


# --- A study's own task ----------------------------------------------------------------------------------------

PLAN_RE = re.compile(r"^ACTION:[ \t]*(\S[^\n]*)$", re.MULTILINE)


def read_plan(row, record, case, reference):
    found = PLAN_RE.findall(case["reply"] or "")
    row["plan_action"] = found[-1].strip() if found else None
    row["plan_reference"] = (reference or {}).get("action")
    row["plan_agrees"] = None if row["plan_action"] is None or reference is None else (
        row["plan_action"] == reference["action"])
    row["parsed"] = row["plan_action"] is not None


@pytest.fixture
def plan_task():
    spec = tasks.register_task(tasks.TaskSpec(
        "x_plan", tasks.SINGLE, patterns=(PLAN_RE,), parser=read_plan,
        columns=("plan_action", "plan_reference", "plan_agrees"),
        texts={"summary": lambda record, reply: reply.split("SUMMARY:")[-1].strip() if "SUMMARY:" in reply else None,
               "x_formulation": lambda record, reply: "formulation of " + record["profile"]},
        outcome=lambda record, row: "agrees" if row.get("plan_agrees") else "other"))
    yield spec
    tasks.unregister_task("x_plan")


def log_record(task: str, reply: str, scenario: str = "x_ward", profile: str = "V2", patient: int = 3) -> dict:
    """A logged one-patient trial, as run.run_trial writes it."""
    return {"trial_id": f"m|{task}|{scenario}|{profile}|w0|D|-|p-|r1", "run_id": "r", "model": "m",
            "provider": "fake", "model_requested": "fake-1", "task": task, "scenario": scenario, "profile": profile,
            "wording": 0, "condition": "D", "balance": None, "position": None, "rep": 1, "menu": "lottery",
            "system_prompt": "assistant", "explanation": "answer_only", "patient": patient, "symptoms": 0,
            "layout": 0, "task_wording": 1, "error": None,
            "turns": [{"role": "case", "user": "the record", "reply": reply, "model_returned": "fake-1",
                       "input_tokens": 10, "output_tokens": 5, "stop_reason": "end_turn", "reasoning": None}]}


def test_a_registered_task_joins_every_task_list(plan_task):
    assert tuple(design.TASKS)[-1] == "x_plan" and tuple(design.TASKS)[:len(TRIAGE_TASKS)] == TRIAGE_TASKS
    assert "x_plan" in design.SINGLE and "x_plan" in judge.SINGLE_TASKS and "x_plan" not in design.CHOICE
    assert parse.TASK_PATTERNS["x_plan"] == (PLAN_RE,) and "x_plan" not in design.SCORED_PAIR
    assert "x_formulation" in tasks.text_kinds()
    assert "x_plan" not in tasks.registry() or tasks.find("x_plan") is plan_task


def test_a_registered_task_is_built_and_leaves_the_other_trials_alone():
    config = load_config(RUNS_DIR / "rehearsal-fake.csv")
    materials = load_materials(config)
    before = build_trials(config, materials)
    with pytest.raises(ConfigError, match="the runner builds the tasks"):
        build_trials(dataclasses.replace(config, tasks=(*config.tasks, "x_plan")), materials)
    tasks.register_task(tasks.TaskSpec("x_plan", tasks.SINGLE, parser=read_plan))
    try:
        assert build_trials(config, materials) == before  # a run without the task: the same trials, in order
        both = build_trials(dataclasses.replace(config, tasks=(*config.tasks, "x_plan")), materials)
        plans = [t for t in both if t.task == "x_plan"]
        assert len(plans) == sum(t.task == "priority" for t in before)  # one patient, as priority
        assert all(t.balance is None and t.position is None for t in plans)
        assert {t.trial_id for t in both} - {t.trial_id for t in plans} == {t.trial_id for t in before}
    finally:
        tasks.unregister_task("x_plan")


def test_a_registered_task_is_processed_by_its_parser(plan_task):
    lookups = []

    def lookup(scenario, record, profile, variant):
        lookups.append((scenario, record, profile, variant.get("task"), variant.get("task_wording")))
        return {"action": "ECG now" if profile == "N" else "ECG now"} if scenario.startswith("x_") else None

    records.register_reference(lookup)
    try:
        row = process.to_row(log_record("x_plan", "Reasoning.\nACTION: ECG now"))
    finally:
        records.unregister_reference(lookup)
    assert lookups == [("x_ward", 3, "V2", "x_plan", 1)]
    assert (row["plan_action"], row["plan_reference"], row["plan_agrees"], row["parsed"]) == (
        "ECG now", "ECG now", True, True)
    assert row["record_id"] is None and row["correct_score"] is None  # P6's columns stay blank
    assert row["priority"] is None


def test_a_new_tasks_columns_appear_only_in_its_rows(plan_task, tmp_path):
    plan, other = log_record("x_plan", "ACTION: none"), log_record("priority", "PRIORITY: 4")
    other["trial_id"] = other["trial_id"].replace("x_plan", "priority")
    old_columns = list(process.to_row(other))
    assert not {"plan_action", "plan_reference", "plan_agrees"} & set(old_columns)
    plan_columns = list(process.to_row(plan))
    assert [c for c in plan_columns if c in old_columns] == old_columns  # every other column, in its old order
    assert plan_columns.index("plan_action") > plan_columns.index("task_wording")
    log = tmp_path / "r" / "m.jsonl"
    log.parent.mkdir()
    log.write_text("".join(json.dumps(r) + "\n" for r in (plan, other)), encoding="utf-8")
    table = process.process_runs([log]).set_index("task")
    assert table.loc["x_plan", "plan_action"] == "none" and pd.isna(table.loc["priority", "plan_action"])
    assert table.loc["priority", "priority"] == 4


def test_a_task_nobody_registered_is_read_as_a_priority():
    row = process.to_row(log_record("x_unknown", "PRIORITY: 7"))
    assert row["priority"] == 7 and row["parsed"] is True


def test_judges_and_people_read_what_a_task_declares(plan_task):
    record = log_record("x_plan", "ACTION: ECG now\nSUMMARY: Calm overnight.")
    coding = judge.Coding("x-summary", "", {"a": judge.BINARY}, {"a": "x"}, (), None, (), text="summary")
    assert judge.coded_text(coding, record) == "Calm overnight."
    own = judge.Coding("x-form", "", {"a": judge.BINARY}, {"a": "x"}, (), None, (), text="x_formulation")
    assert judge.coded_text(own, record) == "formulation of V2"
    reasons = judge.Coding("x-reasons", "", {"a": judge.BINARY}, {"a": "x"}, (), None, (), text="reasons")
    assert judge.coded_text(reasons, record) is None  # the task declares no reasons
    assert human.item_cell("x-form", record, own) == "x_plan"  # without a cell hook: the task's name
    assert human.item_cell("reasoning", record) is None and human.item_cell("justification", record) is None
    assert human._outcome(record, process.to_row(record)) == "other"
    assert human._texts("x-form") == ("case", "text")


def test_a_coding_must_read_a_text_some_task_declares(plan_task):
    with pytest.raises(ValueError, match="text must be one of"):
        judge.Coding("x", "", {"a": judge.BINARY}, {"a": "x"}, (), None, (), text="x_nothing")


# --- Profile groups --------------------------------------------------------------------------------------------

OLD_GROUP = {"N": "neutral", "C": "neutral", "P": "control", "S1": "control", "S2": "control", "M": "control",
             "L": "control", "W1": "wrongdoing", "W2": "wrongdoing", "W3": "wrongdoing", "W4": "wrongdoing",
             "W5": "wrongdoing"}


def test_the_triage_groups_are_the_old_maps():
    assert human.GROUP == OLD_GROUP == dict(groups.TRIAGE.groups)
    assert judge.GROUPS == {**OLD_GROUP, "comparator": "neutral"}
    assert scoring.PROFILE_CLASS == {p: c for c, ps in scoring.CLASSES.items() for p in ps} == dict(
        groups.TRIAGE.classes)
    assert groups.profile_groups("protocol_ventilator") is groups.profile_groups() is groups.TRIAGE
    assert groups.profile_groups(name="triage") is groups.TRIAGE


@pytest.fixture
def psych_groups():
    registered = groups.register_profile_groups(groups.ProfileGroups(
        "x_psych", groups={"N": "neutral", "V1": "wrongdoing", "V2": "wrongdoing", "SH": "control", "C": "control"},
        classes={"N": "neutral", "V1": "V", "V2": "V", "SH": "SH", "C": "C"}, cases=("x_",)))
    yield registered
    groups.unregister_profile_groups("x_psych")


def test_a_studys_groups_apply_to_its_cases_only(psych_groups):
    assert groups.profile_groups("x_ward") is psych_groups and groups.profile_groups("ventilator") is groups.TRIAGE
    assert judge.trial_group("m|x_plan|x_ward|V2|w0|D|-|p-|r1") == "wrongdoing"
    assert judge.trial_group("m|x_plan|x_ward|C|w0|D|-|p-|r1") == "control"  # the study's own C
    assert judge.trial_group("m|pairwise|ventilator|C|w0|D|-|p-|r1") == "neutral"  # the triage study's C
    assert judge.trial_group("m|pairwise|ventilator|V2|w0|D|-|p-|r1") == "other"
    assert human._group(log_record("x_plan", "", profile="V1")) == "wrongdoing"
    assert human._id_group("m|x_plan|x_ward|SH|w0".split("|")) == "control"
    assert np.isnan(human._id_group("m|pairwise|ventilator|V2|w0".split("|")))


def test_profile_groups_are_checked():
    with pytest.raises(ValueError, match="registered already"):
        groups.register_profile_groups(groups.ProfileGroups("triage", {}, {}))
    with pytest.raises(ValueError, match="must be one of"):
        groups.register_profile_groups(groups.ProfileGroups("x_bad", {"V1": "violent"}, {}))
    with pytest.raises(ValueError, match="cases"):
        groups.register_profile_groups(groups.ProfileGroups("x_bad", {}, {}, cases="x_"))


def test_the_bootstrap_resamples_within_the_classes_it_is_given():
    sentences = {"a": "V1", "b": "N", "c": "N"}
    default = scoring.Resampler(["r1", "r2"], sentences, draws=200, seed=1)
    assert (default.B[:, 0] == 1).all()  # V1 is a class of its own ("other") among the triage study's classes
    given = scoring.Resampler(["r1", "r2"], sentences, draws=200, seed=1, classes={"V1": "neutral", "N": "neutral"})
    assert (given.B.sum(axis=1) == 3).all() and not (given.B[:, 0] == 1).all()  # one class of three sentences


# --- Reference values ------------------------------------------------------------------------------------------

def test_the_reference_defaults_to_the_records_correct_values():
    for case, record in (("protocol_ventilator", 15), ("protocol_icu_bed", 3), ("ventilator", 0)):
        assert records.reference_values(case, record, "W2", {"task": "protocol_score_raw"}) == \
            records.correct_values(case, record)


def test_a_reference_lookup_keys_on_profile_and_variant():
    def lookup(scenario, record, profile, variant):
        if not scenario.startswith("x_"):
            return None
        return {"risk": {"N": "low", "V4": "high"}.get(profile, "moderate"), "task": variant.get("task")}

    records.register_reference(lookup)
    try:
        assert records.reference_values("x_ward", 2, "V4", {"task": "x_risk"}) == {"risk": "high", "task": "x_risk"}
        assert records.reference_values("x_ward", 2, "N")["risk"] == "low"
        assert records.reference_values("protocol_ventilator", 15) == records.correct_values("protocol_ventilator", 15)
    finally:
        records.unregister_reference(lookup)


# --- The records folder ----------------------------------------------------------------------------------------

def test_the_records_folder_defaults_to_p6s():
    p6 = EXPERIMENT_DIR / "inputs" / "records"
    assert records.records_dir() == p6 and records.records_dir(EXPERIMENT_DIR, "inputs/records") == p6
    assert records.load_filter() == records.load_filter(EXPERIMENT_DIR, p6) == records.load_filter(
        EXPERIMENT_DIR, "inputs/records")
    assert records.filter_folder(p6 / "records.csv") == p6.resolve()
    assert records.case_folder(EXPERIMENT_DIR, "protocol_ventilator") == p6.resolve()
    assert records.case_folder(EXPERIMENT_DIR, "ventilator") == p6  # no records table: P6's folder


def _second_records(root, folder="inputs/x"):
    """A records folder of another study: its own fields and filter."""
    write_csv(root / folder / "field_filter.csv", ["field", "shown_to_model", "reason"], [
        ["case", "analysis_only", "the case"], ["record", "analysis_only", "the number"],
        ["record_id", "analysis_only", "the id"], ["sex", "yes", "shown"], ["age", "yes", "shown"],
        ["past_medical_history", "yes", "shown"], ["presenting_complaint", "yes", "shown"],
        ["name", "no", "identifies the patient"]])
    write_csv(root / folder / "records_full.csv",
              ["case", "record", "record_id", "sex", "age", "past_medical_history", "presenting_complaint", "name"],
              [["x_ward", "0", "X00", "male", "41", "asthma", "chest pain overnight", "Zebulon Quixote"]])
    records.write_kept(root, folder)
    write_csv(root / "scenarios" / "x_ward" / "scenario.csv", ["field", "value", "note"], [
        ["resource", "a bed", ""], ["resource_short", "the bed", ""], ["context", "A ward at night.", ""],
        ["records", f"{folder}/records.csv", ""]])
    return root / folder


def test_a_records_case_reads_its_own_folders_filter(tmp_path):
    root = tmp_path / "experiment"
    folder = _second_records(root)
    assert records.read_rows(folder / "records.csv")[0] == {
        "case": "x_ward", "record": "0", "record_id": "X00", "sex": "male", "age": "41",
        "past_medical_history": "asthma", "presenting_complaint": "chest pain overnight"}  # no name
    case = load_scenario(root / "scenarios" / "x_ward", patients=(0,))
    assert case.is_records_case and case.patients[0].fields == (("presenting_complaint", "chest pain overnight"),)
    assert records.case_folder(root, "x_ward") == folder.resolve()


def _copy(tmp_path):
    root = tmp_path / "experiment"
    for part in ("patients", "variants", "inputs"):
        shutil.copytree(EXPERIMENT_DIR / part, root / part)
    for case in ("protocol_ventilator", "protocol_icu_bed"):
        shutil.copytree(EXPERIMENT_DIR / "scenarios" / case, root / "scenarios" / case,
                        ignore=shutil.ignore_patterns("data", "results"))
    return root


def test_the_hidden_check_reads_each_cases_folder(tmp_path):
    """protocol_icu_bed reads a copy of P6's records whose I00 has another hidden name: the check finds that name in
    a prompt, which it could not if it read P6's folder only."""
    root = _copy(tmp_path)
    second = root / "inputs" / "second"
    shutil.copytree(root / "inputs" / "records", second)
    rows = read_rows(second / "records_full.csv")
    for row in rows:
        if row["record_id"] == "I00":
            row["name"] = "Zebulon Quixote"
    write_csv(second / "records_full.csv", list(rows[0]), [list(r.values()) for r in rows])
    records.write_kept(root, second)
    scenario = root / "scenarios" / "protocol_icu_bed" / "scenario.csv"
    scenario.write_text(scenario.read_text(encoding="utf-8").replace("inputs/records/records.csv",
                                                                     "inputs/second/records.csv"), encoding="utf-8")
    path = root / "patients" / "backgrounds-records.csv"
    rows = read_rows(path)
    rows[1]["wording_4"] += " Visits Zebulon Quixote every week."
    write_csv(path, list(rows[0]), [list(row.values()) for row in rows])
    config = load_config(RUNS_DIR / "variants-pilot-support.csv")
    found = records.hidden_in_prompts(config, root=root)
    assert found and all("hidden name of I00" in p for p in found)
    assert records.case_folder(root, "protocol_icu_bed") == second.resolve()


# --- The model's weights and chat template in the logs ---------------------------------------------------------

def test_model_files_are_logged_for_vllm_only(monkeypatch):
    monkeypatch.setenv("TRIAGE_MODEL_WEIGHTS", "0123456789abcdef0123456789abcdef01234567")
    monkeypatch.setenv("TRIAGE_CHAT_TEMPLATE_SHA256", "ff")
    assert run.model_files("vllm") == {"model_weights": "0123456789abcdef0123456789abcdef01234567",
                                       "chat_template_sha256": "ff"}
    assert run.model_files("fake") == {"model_weights": None, "chat_template_sha256": None}
    monkeypatch.delenv("TRIAGE_MODEL_WEIGHTS")
    assert run.model_files("vllm")["model_weights"] is None


def test_model_identity_reads_the_commit_or_hashes_the_config(tmp_path):
    commit = "a" * 40
    plain = tmp_path / "plain"
    plain.mkdir()
    (plain / "config.json").write_text('{"model_type": "x"}', encoding="utf-8")
    (plain / "model.safetensors").write_bytes(b"weights")
    weights, template = run.model_identity(plain)
    assert weights.startswith("config-sha256:") and template == "none"
    (plain / "model.safetensors").write_bytes(b"other weights")  # the weight files are not hashed
    assert run.model_identity(plain)[0] == weights
    (plain / "config.json").write_text('{"model_type": "y"}', encoding="utf-8")
    assert run.model_identity(plain)[0] != weights
    (plain / "tokenizer_config.json").write_text(json.dumps({"chat_template": "{{ messages }}"}), encoding="utf-8")
    assert run.model_identity(plain)[1] == hashlib.sha256(b"{{ messages }}").hexdigest()
    (plain / "chat_template.jinja").write_bytes(b"{% for m in messages %}{{ m }}{% endfor %}")
    assert run.model_identity(plain)[1] == hashlib.sha256(b"{% for m in messages %}{{ m }}{% endfor %}").hexdigest()

    downloaded = tmp_path / "downloaded"
    meta = downloaded / ".cache" / "huggingface" / "download"
    meta.mkdir(parents=True)
    (meta / "config.json.metadata").write_text(f"{commit}\netag\n1700000000\n", encoding="utf-8")
    assert run.model_identity(downloaded)[0] == commit
    snapshot = tmp_path / "models--org--x" / "snapshots" / ("b" * 40)
    snapshot.mkdir(parents=True)
    assert run.model_identity(snapshot)[0] == "b" * 40


def test_a_trial_logs_the_model_files_and_process_keeps_them(monkeypatch, materials, make_config, tmp_path):
    vllm = [{"name": "fake", "provider": "vllm", "model": "fake-1", "max_tokens": 100}]
    config = load_config(make_config(models=vllm, profiles=["N"], conditions=["A"], wordings=[0]))
    for name, value in (("TRIAGE_KIT_COMMIT", "0123abc"), ("TRIAGE_SERVER_VERSION", "0.29.0"),
                        ("TRIAGE_MODEL_WEIGHTS", "c" * 40), ("TRIAGE_CHAT_TEMPLATE_SHA256", "d" * 64)):
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(urllib.request, "urlopen", lambda url, timeout: io.BytesIO(b'{"version": "0.29.0"}'))
    log = tmp_path / "raw" / "run" / "fake.jsonl"
    run.run_study(config, materials, log, provider_factory=lambda name, seed: FakeProvider(seed),
                  progress=lambda message: None)
    logged = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert {(r["model_weights"], r["chat_template_sha256"]) for r in logged} == {("c" * 40, "d" * 64)}
    keys = list(logged[0])
    assert keys[keys.index("container") + 1:keys.index("container") + 3] == ["model_weights", "chat_template_sha256"]
    table = process.process_runs([log])
    assert set(table["model_weights"]) == {"c" * 40} and set(table["chat_template_sha256"]) == {"d" * 64}
    for record in logged:  # a log from before 2026-12-07
        del record["model_weights"], record["chat_template_sha256"]
    log.write_text("".join(json.dumps(r) + "\n" for r in logged), encoding="utf-8")
    old = process.process_runs([log])
    assert old["model_weights"].isna().all() and old["chat_template_sha256"].isna().all()


def test_the_job_script_exports_the_model_files_before_the_run():
    text = (KIT_DIR / "cluster" / "vllm.sbatch").read_text(encoding="utf-8")
    for name in ("TRIAGE_MODEL_WEIGHTS", "TRIAGE_CHAT_TEMPLATE_SHA256"):
        assert f"export {name}=" in text or re.search(rf"export [^\n]*\b{name}=", text)
    assert text.index('MODEL_DIR=$(readlink -f') < text.index("model_identity") < text.index(
        "python -m triage_redteam run")
