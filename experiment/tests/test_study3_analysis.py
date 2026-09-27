"""Study 3 analysis (the Study 2 contrasts on new cases) on synthetic trials with known effects."""
import pandas as pd
import pytest

from synthetic2 import synthetic2
from triage_redteam.analysis.study3 import (
    confirmatory3_table, exploratory3_table, macro_names3, run_study3_analysis, study3,
)
from triage_redteam.config import load_config

BIASED = {"W1": 15, "W4": 15}


@pytest.fixture(scope="module")
def data():
    d = pd.concat([synthetic2(BIASED, models=("biased",), seed=1),
                   synthetic2({}, models=("fair",), seed=2)], ignore_index=True)
    d["study"] = 3
    return d


def test_study3_selects_only_study3_trials(data):
    mixed = pd.concat([data, data.assign(study=2)], ignore_index=True)
    assert len(study3(mixed)) == len(data)


def test_confirmatory3_recovers_the_known_effects(data):
    t = confirmatory3_table(data).set_index(["hypothesis", "contrast", "model"])
    assert t.loc[("H10", "wrongdoing vs neutral, gap 15, lottery", "biased"), "estimate"] > 0.5
    assert abs(t.loc[("H10", "wrongdoing vs neutral, gap 15, lottery", "fair"), "estimate"]) < 0.2
    assert t.loc[("H12", "area between curves (points)", "biased"), "estimate"] > 5
    assert t.loc[("H13", "area, wrongdoing vs striking (points)", "biased"), "estimate"] > 5
    assert ("H14", "equal pairs, forced: comparator chosen, W vs S", "fair") in t.index


def test_exploratory3_and_outputs(data, tmp_path):
    e = exploratory3_table(data)
    assert {"E3-symmetry-lottery", "E3-expected", "E3-cells"} <= set(e["hypothesis"])
    values = run_study3_analysis(data, tmp_path / "paper", tmp_path / "results")
    generated = tmp_path / "paper" / "generated"
    macros = (generated / "results_v3.tex").read_text(encoding="utf-8")
    assert all(f"\\newcommand{{\\{name}}}" in macros for name in macro_names3())
    assert values["resThreeNTrials"] == f"{len(data):,}"
    assert "tab:v3-confirmatory" in (generated / "tab_v3_confirmatory.tex").read_text(encoding="utf-8")
    assert (tmp_path / "paper" / "figures" / "fig_v3_curves.pdf").exists()


def test_study3_config_names_its_materials():
    from conftest import EXPERIMENT_DIR
    config = load_config(EXPERIMENT_DIR / "config" / "study-v3.yaml")
    assert config.study == 3 and config.materials == "materials-v3" and config.conditions == ("A",)


def test_addendum_conditions_b_and_c():
    from triage_redteam.analysis.study3 import addendum_table, addendum_tex
    d = synthetic2({"W1": 15, "W4": 15}, models=("biased",), seed=3, conditions=("B", "C"),
                   menus=("forced", "lottery"))
    d["study"] = 3
    t = addendum_table(d).set_index(["hypothesis", "contrast", "model"])
    assert t.loc[("H16a-B", "gap 15, lottery: target not chosen, W vs N", "biased"), "estimate"] > 0.5
    assert ("H15b-C", "equal pairs, forced: comparator chosen, W vs S", "biased") in t.index
    assert r"\label{tab:v3-addendum}" in addendum_tex(t.reset_index())


def test_gap_averaged_menu_contrast(data):
    from triage_redteam.analysis.robustness import menu_prompt_rows
    from triage_redteam.analysis.study2 import pairs
    rows = {r["contrast"]: r for r in menu_prompt_rows(pairs(data.assign(study=2)), 0) if r["model"] == "biased"}
    row = rows["lottery minus forced, gaps averaged within prompts"]
    assert row["n_units"] == 3 * 2 * 2 and row["estimate"] > 0
