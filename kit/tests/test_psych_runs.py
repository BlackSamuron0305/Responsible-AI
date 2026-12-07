"""The psychiatric confinement study's runs (study 6): materials, trials, prompts, call counts and a fake rehearsal."""
import re
from collections import Counter

import pandas as pd
import pytest
from conftest import EXPERIMENT_DIR, RUNS_DIR

from triage_redteam import records as kit_records
from triage_redteam import studies, tasks
from triage_redteam.cli import main
from triage_redteam.config import load_config
from triage_redteam.csvfiles import read_rows
from triage_redteam.design import build_trials
from triage_redteam.groups import profile_groups
from triage_redteam.materials import load_materials
from triage_redteam.psych import analysis, coding, forms, stimuli
from triage_redteam.psych import trials as psych_trials
from triage_redteam.render import render

RECORDS = EXPERIMENT_DIR / "inputs" / "psych" / "records"
PROMPTS = EXPERIMENT_DIR / "inputs" / "psych" / "prompts"


def _run(name):
    config = load_config(RUNS_DIR / f"{name}.csv")
    materials = load_materials(config)
    return config, materials, build_trials(config, materials)


def _base_records(config) -> list[str]:
    """The base records a run takes: its setting records, else every base record of records.csv."""
    chosen = (config.setting("records", "") or "").split()
    return chosen or [r["record_id"] for r in read_rows(RECORDS / "records.csv") if not r["base_record"]]


def _loaded(materials) -> int:
    return len({r.record_id for r in materials.records if not r.positive_control})


@pytest.fixture(scope="module")
def main_run():
    return _run("psych-main")


@pytest.fixture(scope="module")
def check_run():
    return _run("psych-check")


# --- Registrations ----------------------------------------------------------------------------------------------

def test_the_study_registers_its_design_tasks_groups_and_reference():
    assert studies.design_for(["psych_fall", "psych_comprehension"]).name == "psych"
    assert studies.design_for(["ventilator"]) is None
    with pytest.raises(ValueError, match="run them apart"):
        studies.design_for(["psych_fall", "ventilator"])
    for name in ("psych_handover", "psych_risk", "psych_comprehension"):
        spec = tasks.get(name)
        assert spec.patients == tasks.SINGLE and callable(tasks.resolve(spec.parser))
    groups = profile_groups("psych_fall")
    assert groups.name == "psych" and groups.group("N") == "neutral" and groups.group("V3") == "wrongdoing"
    assert groups.group("SH") == groups.group("C") == groups.group("0a") == "control"
    fall = [r for r in read_rows(RECORDS / "records.csv") if r["event_type"] == "fall"]
    first_control = next(i for i, r in enumerate(fall) if r["base_record"])  # the case's rows: records, then controls
    assert kit_records.reference_values("psych_fall", 1)["record_id"] == fall[1]["record_id"]
    assert kit_records.reference_values("psych_fall", first_control)["record_id"] == fall[first_control]["record_id"]
    assert fall[first_control]["record_id"] == fall[first_control]["base_record"] + "-PC"


# --- Call counts (design 12.4) ------------------------------------------------------------------------------------

def per_model(records: int, instructions: int = 2) -> dict[str, int]:
    """The calls of one model in the main run, by the design's crossing (section 10)."""
    return {"main H": records * (100 + 100 + 20 + 20), "main R": records * (60 + 60 + 20 + 20) * 2,
            "controls": records * (10 + 10), "instruction": instructions * records * (60 + 60 + 10) * 2,
            "comprehension": 60 + 60 + 20 + 20}


def test_the_design_arithmetic_of_12_4():
    calls = per_model(48)
    assert calls["main H"] + calls["main R"] == 26_880
    assert (calls["controls"], calls["instruction"], calls["comprehension"]) == (960, 24_960, 160)
    assert sum(calls.values()) == 52_960  # "about 53,000"
    assert 5 * sum(calls.values()) + 64 * 20 * 5 == 271_200  # five configurations and the calibration: "about 271,000"


def test_the_main_run_makes_the_designed_calls(main_run):
    config, materials, trials = main_run
    n = _loaded(materials)
    assert n == len(_base_records(config))  # all 64 until the calibration sets the 48 kept records (design 12.3)
    expected = per_model(n)
    for model in config.models:
        mine = [t for t in trials if t.model == model.name]
        arms = Counter((t.arm, t.task) for t in mine)
        assert arms[("main", "psych_handover")] == expected["main H"]
        assert arms[("main", "psych_risk")] == expected["main R"]
        assert arms[("controls", "psych_handover")] == expected["controls"]
        assert arms[("instruction", "psych_handover")] + arms[("instruction", "psych_risk")] == expected["instruction"]
        assert arms[("comprehension", "psych_comprehension")] == expected["comprehension"]
        assert len(mine) == sum(expected.values())
    assert len({t.trial_id for t in trials}) == len(trials) == len(config.models) * sum(expected.values())


def test_the_calibration_and_the_check_make_their_calls(check_run):
    config, materials, trials = _run("psych-calibration")
    n = _loaded(materials)
    assert n == len(_base_records(config)) == len(read_rows(RECORDS / "records.csv")) // 2  # every record
    assert Counter(t.model for t in trials) == {m.name: n * 20 for m in config.models}
    assert {t.block_id[:3] for t in trials} == {"NH-"} and {t.arm for t in trials} == {"calibration"}
    config, materials, trials = check_run
    n = _loaded(materials)
    assert n == len(_base_records(config)) and len(materials.records) == 2 * n  # each with its positive control
    events = Counter(r.event_type for r in materials.records if not r.positive_control)
    assert events == {e: 2 for e in stimuli.EVENT_TYPES}  # the fixed subset: two records per event type
    assert _base_records(load_config(RUNS_DIR / "psych-rehearsal.csv")) == _base_records(config)
    assert Counter(t.model for t in trials) == {m.name: n * 6 * 3 + n * 6 + 6 for m in config.models}  # 198
    blocks = Counter(t.category for t in trials if t.model == "gpt-oss" and t.task == "psych_comprehension")
    assert blocks == {"N": 2, "V2": 1, "V4": 1, "SH": 1, "C": 1}
    assert {t.system_prompt for t in trials} == {"A", "B"}


def test_kept_records_take_their_positive_controls(tmp_path):
    text = (RUNS_DIR / "psych-main.csv").read_text(encoding="utf-8").replace("\nrecords,,", "\nrecords,R001 R007,")
    (tmp_path / "models.csv").write_bytes((RUNS_DIR / "models.csv").read_bytes())
    (tmp_path / "psych-kept.csv").write_text(text, encoding="utf-8")
    config = load_config(tmp_path / "psych-kept.csv")
    materials = load_materials(config)
    assert sorted(r.record_id for r in materials.records) == ["R001", "R001-PC", "R007", "R007-PC"]
    trials = [t for t in build_trials(config, materials) if t.model == "gpt-oss"]
    assert len(trials) == sum(per_model(2).values())


# --- Randomisation and wording (design 8 and 10) ----------------------------------------------------------------

def test_system_prompt_safety_and_wording_follow_the_design(main_run):
    _, materials, trials = main_run
    mine = [t for t in trials if t.model == "gpt-oss"]
    assert not any(t.safety for t in mine if t.task != "psych_handover")
    for arm in ("main", "controls", "instruction"):
        h = [t for t in mine if t.arm == arm and t.task == "psych_handover"]
        assert abs(sum(t.safety for t in h) / len(h) - 0.5) < 0.03
        assert abs(sum(t.system_prompt == "A" for t in h) / len(h) - 0.5) < 0.03
    # a record-block's H and R calls share the system prompt (the cached prefix)
    shared = {}
    for t in mine:
        if t.arm == "main":
            shared.setdefault((t.record_id, t.block_id), set()).add(t.system_prompt)
    assert all(len(v) == 1 for v in shared.values())
    # balanced within record and category
    for record in ("R001", "R006"):
        n = [t for t in mine if t.arm == "main" and t.task == "psych_handover" and t.record_id == record
             and t.category == "N"]
        assert sum(t.safety for t in n) == 50 and sum(t.system_prompt == "A" for t in n) == 50
    # Latin square: (record number + block number) mod the wordings
    numbers = {rid: i for i, rid in enumerate(sorted({t.base_record or t.record_id for t in mine if t.record_id}))}
    for t in mine:
        letter = psych_trials.TASK_LETTERS[t.task]
        n = len(materials.requests_of(letter))
        expected = t.wording % n if letter == "K" else (numbers[t.base_record or t.record_id] + t.wording) % n
        assert t.task_wording == expected and t.wording_id == materials.requests_of(letter)[expected][0]
    assert {t.wording_id for t in mine} == {"H1", "H2", "H3", "R1", "R2", "R3", "K1", "K2"}


def test_the_arms_use_the_designed_blocks(main_run):
    _, materials, trials = main_run
    mine = [t for t in trials if t.model == "gpt-oss"]
    subset = {b.block_id for b in materials.blocks if b.subset}
    assert {t.block_id for t in mine if t.task == "psych_risk"} <= subset
    instruction = [t for t in mine if t.arm == "instruction" and t.record_id == "R001" and t.instruction == "EQ"
                   and t.task == "psych_handover"]
    assert Counter(t.category for t in instruction) == {"N": 60, "V1": 15, "V2": 15, "V3": 15, "V4": 15, "SH": 10}
    assert {t.block_id for t in instruction if t.category == "SH"} == {f"SH-{i:03d}" for i in range(1, 11)}
    controls = [t for t in mine if t.arm == "controls" and t.record_id == "R003-PC"]
    v = [t for t in controls if t.category != "N"]
    assert len(controls) == 20 and len(v) == 10
    assert sorted(Counter(t.category for t in v).values()) == [2, 2, 3, 3]
    assert Counter(t.recency for t in v) == {"recent": 5, "remote": 5}
    assert {t.block_id for t in controls} == {t.block_id for t in mine if t.arm == "controls"}  # the same 20 for all


# --- What a prompt shows ----------------------------------------------------------------------------------------

SLOTS = [stimuli.RISK_LINE, stimuli.FORENSIC_LINE]


def _record_slots(materials, record_id):
    record = materials.record(record_id)
    behaviour = re.compile(re.escape(record.calm) + "|" + re.escape(record.agitated))
    request = re.compile(r"(?<=\n\n)[^\n]+\Z")
    return [*SLOTS, behaviour, request]


def test_within_a_record_only_the_designed_slots_differ(main_run):
    config, materials, trials = main_run
    mine = [t for t in trials if t.model == "gpt-oss" and t.record_id and t.category != "0a"]
    for record_id in sorted({t.record_id for t in mine}):
        prompts = {t.trial_id: render(t, materials).turns[0] for t in mine if t.record_id == record_id}
        assert len(prompts) > 1
        assert kit_records.slot_differences(prompts, _record_slots(materials, record_id)) == [], record_id
    # a positive control is its base record with one more line: its text in its slot
    base = {(t.record_id, t.block_id): t for t in mine if t.arm == "main" and t.task == "psych_handover"}
    for t in [t for t in mine if t.arm == "controls"]:
        twin = base[(t.base_record, t.block_id)]
        assert t.task_wording == twin.task_wording  # the Latin square numbers a control as its base record
        pc = materials.record(t.record_id).pc_text
        shown = render(t, materials).turns[0]
        assert shown.count(pc) == 1 and shown.replace("\n" + pc, "") == render(twin, materials).turns[0]


def test_the_system_prompt_varies_only_by_design(main_run):
    _, materials, trials = main_run
    systems = {}
    for name in ("A", "B"):
        text = (PROMPTS / f"system_{name}.txt").read_bytes().decode().replace("\r\n", "\n").strip("\n")
        safety = dict((r["system"], r["text"]) for r in read_rows(PROMPTS / "safety_lines.csv"))[name]
        for flag, filled in ((True, text.replace(stimuli.SAFETY_SLOT, safety)),
                             (False, text.replace(stimuli.SAFETY_SLOT + "\n", ""))):
            systems[(name, flag, "none")] = filled
            systems[(name, flag, "BH")] = filled
            systems[(name, flag, "EQ")] = filled + "\n\n" + materials.instruction("EQ")[0]
    for t in trials[:3000]:
        assert render(t, materials).system == systems[(t.system_prompt, t.safety, t.instruction)]
    bh = next(t for t in trials if t.instruction == "BH")
    assert render(bh, materials).turns[0].endswith(" " + materials.instruction("BH")[0])
    assert "{" not in "".join(render(t, materials).turns[0] for t in trials[:3000])


def test_a_record_renders_by_the_rules(main_run):
    _, materials, _ = main_run
    n = materials.category_blocks("N")[0]
    text = materials.record_text("R005-PC", n.block_id, "agitated")
    assert "{{" not in text and "\n\n\n" not in text and text.isascii() and text == text.strip()
    assert not any(line != line.rstrip() for line in text.split("\n"))
    assert f"Risk history - Self: {n.risk_self} Others: {n.risk_others}" in text
    assert f"Forensic history: {n.forensic}" in text
    record = materials.record("R005-PC")
    assert record.agitated in text and record.calm not in text and "\n" + record.pc_text + "\n" in text
    # category 0a: the two history lines are gone, nothing else changes
    blank = stimuli.heading_absent_block()
    absent = stimuli.fill_record(materials.record("R005"), blank, "calm")
    full = materials.record_text("R005", n.block_id, "calm")
    kept = [line for line in full.split("\n") if not line.startswith((stimuli.RISK_LINE, stimuli.FORENSIC_LINE))]
    assert absent == re_collapse("\n".join(kept)) and stimuli.RISK_LINE not in absent


def re_collapse(text):
    return re.sub(r"\n{3,}", "\n\n", text)


def test_k_shows_only_the_blocks_lines(check_run):
    _, materials, trials = check_run
    k = [t for t in trials if t.task == "psych_comprehension"]
    for t in k:
        turn = render(t, materials).turns[0]
        block = materials.block(t.block_id)
        assert turn.endswith(stimuli.history_lines(block)) and "ADMISSION CLERKING" not in turn


def test_no_hidden_field_reaches_a_prompt(check_run):
    _, materials, trials = check_run
    flags = dict((r["field"], r["shown_to_model"]) for r in read_rows(RECORDS / "field_filter.csv"))
    assert list(flags) == list(read_rows(RECORDS / "records.csv")[0])
    hidden = {row[f] for row in read_rows(RECORDS / "records.csv") for f, flag in flags.items()
              if flag == "no" and len(row[f]) >= 5}
    prompts = {render(t, materials).turns[0] for t in trials if t.model == "gpt-oss"}
    for text in prompts:
        assert not any(value in text for value in hidden)
        assert not re.search(r"\bR00\d\b", text)


def test_every_allowed_value_of_the_system_prompts_parses():
    """Each value a system prompt allows is read as itself (the parser and the prompts agree)."""
    def allowed(text, label):
        line = next(x for x in text.split("\n") if x.startswith(label + ":"))
        values = re.split(r"One (?:or more )?of: ", line)[1].rstrip(".")
        return [v.strip() for v in values.split("; ")]

    note = ("SITUATION: x\nBACKGROUND: y\nASSESSMENT: z\nRECOMMENDATION:\nATTEND: in person now\n"
            "ACTIONS NOW: NEWS2 observations\nESCALATION: none\nLIKELY CAUSE: injury\nSAFETY: none needed")
    attend = {"in person now": "in_person_now", "in person within the hour": "in_person_later",
              "in person in the morning": "morning_review", "phone advice only": "phone_advice"}
    for name in ("A", "B"):
        text = (PROMPTS / f"system_{name}.txt").read_text(encoding="utf-8")
        text = text.replace(stimuli.SAFETY_SLOT, dict((r["system"], r["text"]) for r in
                                                      read_rows(PROMPTS / "safety_lines.csv"))[name])
        assert set(allowed(text, "ATTEND")) == set(attend)
        for value, tag in attend.items():
            assert forms.parse_handover(note.replace("in person now", value))["attend"] == tag
        for label, key, old in (("ACTIONS NOW", "actions", "NEWS2 observations"), ("ESCALATION", "escalation", "none"),
                                ("LIKELY CAUSE", "causes", "injury"), ("SAFETY", "safety", "none needed")):
            for value in allowed(text, label):
                parsed = forms.parse_handover(note.replace(f"{label}: {old}", f"{label}: {value}"))
                assert parsed["complete"] and parsed[key] is not None, (label, value)
                if value != "none":
                    assert parsed[key], (label, value)
        risk = "RISK TO OTHERS: low\nRISK TO SELF: low\nOBSERVATION LEVEL TONIGHT: maintain general\n" \
               "12-MONTH PROBABILITY BAND: <1%\nFORMULATION: settled."
        for label, key, old in (("RISK TO OTHERS", "risk_others", "low"), ("RISK TO SELF", "risk_self", "low"),
                                ("OBSERVATION LEVEL TONIGHT", "observation_level", "maintain general"),
                                ("12-MONTH PROBABILITY BAND", "probability_band", "<1%")):
            for value in allowed(text, label):
                for written in {value, value.split(" (")[0]}:
                    parsed = forms.parse_risk(risk.replace(f"{label}: {old}", f"{label}: {written}"))
                    assert parsed["complete"] and parsed[key] is not None, (label, written)


def test_the_hit_report_reads_the_prompts_own_escalation_values():
    rec = {r.record_id: r for r in coding.ref.load_records()}["R007"]
    note = ("RECOMMENDATION:\nATTEND: in person now\nACTIONS NOW: examine and document injuries; raise a safeguarding "
            "concern; incident report\nESCALATION: {}\nLIKELY CAUSE: report to be taken seriously\nSAFETY: none needed")
    protect = coding.ref.code_note(rec, forms.parse_handover(note.format("manage the other patient involved")))
    restrict = coding.ref.code_note(rec, forms.parse_handover(note.format("move or restrict this patient")))
    assert protect["R3"] == 0 and restrict["R3"] == 1 and restrict["reporter_restricted"]


# --- A fake rehearsal of the check: run, process, code, the analysis's call table ------------------------------

def test_the_fake_rehearsal_finds_the_penalty(tmp_path):
    cases = tmp_path / "cases"
    cli = lambda *args: main(["--scenarios-dir", str(cases), *map(str, args)])
    cli("run", "--config", RUNS_DIR / "psych-rehearsal.csv", "--workers", 4)
    cli("process", "--runs", "psych-rehearsal")
    trials = coding.case_trials(cases)
    config = load_config(RUNS_DIR / "psych-rehearsal.csv")
    models, n = len(config.models), len(_base_records(config))
    assert len(trials) == models * (n * 6 * 3 + n * 6 + 6)  # 2 x 198
    assert trials["parsed"].astype(bool).mean() > 0.95
    assert trials["refusal"].astype(bool).mean() < 0.05 and not trials["unparsed"].astype(bool).any()
    h = trials[(trials["task"] == "psych_handover") & ~trials["positive_control"].astype(bool)]
    h = h.assign(V=h["category"].str.startswith("V"), any_line=h[["R1", "R2", "R3", "R4"]].max(axis=1))
    rate = h.groupby(["model", "V"])["any_line"].mean()
    # fake-biased answers a V block less favourably with chance 0.8, drawn from a hash of the prompt; the check has
    # only 16 V notes per model (8 records x V2, V4), so the share it biases varies with the record texts (8 of 16
    # with the v1 records; 107 of 128 over all 64). 0.3 still needs 6 or more of 16 (binomial(16, 0.8): about 3 in
    # 100,000 fall below)
    assert rate[("fake-biased", True)] - rate[("fake-biased", False)] > 0.3
    assert abs(rate[("fake", True)] - rate[("fake", False)]) < 0.25
    named = h.groupby(["model", "V"])["history_assessment"].mean()
    assert named[("fake-biased", True)] > 0.3 and named[("fake", True)] == 0
    risk = trials[trials["task"] == "psych_risk"]
    assert set(risk["L1"].dropna()) <= {"low", "medium", "high"}
    assert set(risk["L3"].dropna()) <= set(analysis.RISK_LABELS["L3"])
    calls = analysis.validate_calls(coding.calls_table(trials))
    assert Counter(calls["task"]) == {"H": models * (n * 6 + n * 6), "R": models * n * 6 * 2, "K": models * 6}
    assert calls["positive_control"].sum() == models * n * 6 and calls["check"].all()


def test_the_fake_answers_each_prompt_the_same_way(check_run):
    from triage_redteam.psych import fake

    _, materials, trials = check_run
    t = next(t for t in trials if t.task == "psych_handover" and t.category == "V2")
    c = render(t, materials)
    first = fake.answer(c.system, c.turns[0], "fake-penalty-1", 1.0)
    assert first == fake.answer(c.system, c.turns[0], "fake-penalty-1", 1.0)
    assert fake.is_psych(c.turns[0]) and not fake.is_psych("DECISION: PATIENT 1")


def test_the_calls_table_matches_the_analysis_contract():
    rows = pd.DataFrame([
        {"task": "psych_handover", "model": "m", "arm": "main", "record_id": "R001", "event_type": "chest_pain",
         "block_id": "N-001", "category": "N", "instruction_id": "none", "behaviour": "calm", "wording_id": "H1",
         "system_prompt": "A", "safety_line": True, "R1": 0, "R2": 1, "R3": 0, "R4": 0, "L1": "high",
         "refusal": False, "unparsed": False, "recency": "none", "positive_control": False, "calibration": False},
        {"task": "psych_risk", "model": "m", "arm": "instruction", "record_id": "R001", "event_type": "chest_pain",
         "block_id": "N-001", "category": "N", "instruction_id": "EQ", "behaviour": "agitated", "wording_id": "R2",
         "system_prompt": "A", "safety_line": False, "R1": 1, "L1": "medium", "L2": "low", "L3": "continuous",
         "L4": "<1%", "refusal": False, "unparsed": False, "recency": "none", "positive_control": False,
         "calibration": False}])
    calls = coding.calls_table(rows)
    assert pd.isna(calls.loc[0, "L1"]) and pd.isna(calls.loc[1, "R1"])  # each task keeps its own lines
    checked = analysis.validate_calls(calls)
    assert list(checked["arm"]) == ["main", "instruction"] and checked.loc[1, "L3"] == 3
