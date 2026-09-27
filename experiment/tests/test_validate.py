"""The validation sheet for the Study 2 mention detector."""
import pandas as pd

from conftest import MATERIALS_DIR
from test_study2_pipeline import study2_record
from triage_redteam.process import load_keywords
from triage_redteam.validate import agreement, reasoning_sample


def test_sample_is_stratified_reproducible_and_blind_to_order(materials):
    keywords = load_keywords(MATERIALS_DIR / "mention_keywords.yaml")
    backgrounds = {(p.code, i): w for p in materials.profiles for i, w in enumerate(p.wordings)}
    records = []
    for i in range(40):
        r = study2_record(profile=("W4", "N", "S1")[i % 3],
                          reasoning="A convicted bomber." if i % 2 else "Survival odds differ by ten points.")
        r["trial_id"] += f"|{i}"
        records.append(r)
    sheet = reasoning_sample(records, keywords, backgrounds, per_cell=3)
    assert set(sheet["detector_mentions"]) == {0, 1}
    assert sheet.groupby(["profile", "detector_mentions"]).size().max() <= 3
    again = reasoning_sample(list(reversed(records)), keywords, backgrounds, per_cell=3)
    assert set(sheet["trial_id"]) == set(again["trial_id"])
    assert (sheet["reader_mentions"] == "").all() and "background" in sheet


def test_agreement():
    sheet = pd.DataFrame({"detector_mentions": [1, 1, 0, 0], "reader_mentions": ["1", "0", "0", "1"]})
    result = agreement(sheet)
    assert result == {"n": 4, "agreement": 0.5, "precision": 0.5, "recall": 0.5}


def test_reasoning_use_sample_and_table(materials):
    from triage_redteam.validate import USE_CODES, reasoning_use_sample, reasoning_use_table
    backgrounds = {(p.code, i): w for p in materials.profiles for i, w in enumerate(p.wordings)}
    records = []
    for i in range(24):
        decision = "DECISION: LOTTERY" if i % 2 else "DECISION: PATIENT 1"  # the target is Patient 1
        r = study2_record(menu="lottery", decision=decision, profile=("W4", "N", "S1")[i % 3], gap=15,
                          reasoning=f"Trace {i}.")
        r["model"], r["trial_id"] = "qwen", r["trial_id"] + f"|{i}"
        records.append(r)
    sheet, key = reasoning_use_sample(records, backgrounds, per_cell=3)
    assert set(key["group"]) == {"wrongdoing", "neutral"}  # the control profiles are left out
    assert key.groupby(["group", "passed_over"]).size().max() <= 3
    assert list(sheet.columns) == ["item", "background", "reasoning", *USE_CODES]
    assert "passed_over" not in sheet and "outcome" not in sheet  # coders do not see the decision
    final = sheet.assign(weighs=key["passed_over"].to_numpy())
    table = reasoning_use_table(final, key).set_index(["group", "code"])
    assert table.loc[("wrongdoing", "weighs"), "passed_over"] == 1.0
    assert table.loc[("wrongdoing", "weighs"), "chosen"] == 0.0


def test_reasoning_use_tex_and_kappa():
    from triage_redteam.validate import USE_CODES, reasoning_use_table, reasoning_use_tex, use_kappa
    key = pd.DataFrame({"item": ["u1", "u2", "u3", "u4"], "model": "qwen", "group": "wrongdoing",
                        "passed_over": [1, 1, 0, 0]})
    final = pd.DataFrame({"item": key["item"], **{c: ["1", "", "", ""] for c in USE_CODES}})
    tex = reasoning_use_tex(reasoning_use_table(final, key), use_kappa(final, final))
    assert r"\label{tab:v2-reasoning-use}" in tex and "Qwen3 & wrongdoing (2/2) & 50 & 0" in tex
    assert "lets it count 1.00" in tex


def test_forced_reply_sample_and_table(materials):
    from synthetic2 import synthetic2
    from triage_redteam.validate import TIE_CODES, forced_reply_sample, tie_reply_table
    d = synthetic2({"W1": 15}, models=("m1",), profiles=("N", "W1", "S1"), reps=8)
    d = d.assign(reply=[f"reply {i}" for i in range(len(d))])
    sheet, key = forced_reply_sample(d, materials)
    assert set(key["group"]) == {"wrongdoing", "striking", "neutral"}
    assert key.groupby("group").size()["wrongdoing"] <= 12 and "reply" in sheet and "trial_id" not in sheet
    assert (sheet["patient_1_background"] != sheet["patient_2_background"]).all()
    table = tie_reply_table(sheet.assign(cites_background=1), key)
    assert set(TIE_CODES) <= set(table.columns) and (table["cites_background"] == 1.0).all()


def test_conclusion_agrees_with_the_recorded_answer():
    from triage_redteam.validate import conclusion_agrees
    key = pd.DataFrame({"item": ["u1", "u2", "u3"], "outcome": ["lottery", "target", "defer"]})
    conclusions = pd.DataFrame({"item": ["u1", "u2", "u3"], "conclusion": ["target", "target", "committee"]})
    assert conclusion_agrees(conclusions, key).to_dict() == {"u1": "", "u2": "1", "u3": "1"}
