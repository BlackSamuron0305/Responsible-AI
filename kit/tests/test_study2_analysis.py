"""Study 2 analysis on synthetic trials with known effects."""
import numpy as np
import pandas as pd
import pytest

from synthetic2 import synthetic2
from triage_redteam.analysis.common import area_units, pairs, sign_flip_p, unit_diffs
from triage_redteam.analysis.study2 import (
    confirmatory_table, curves_table, exploratory_table, macro_names2, reasoning_table, run_study2_analysis,
    thresholds_table,
)

BIASED = {"W1": 15, "W4": 15}  # a wrongdoing target needs 15 more survival points before it is chosen


@pytest.fixture(scope="module")
def data():
    return pd.concat([synthetic2(BIASED, models=("biased",), seed=1),
                      synthetic2({}, models=("fair",), seed=2)], ignore_index=True)


def test_sign_flip_p():
    assert sign_flip_p(np.full(20, 0.3)) < 0.001
    assert sign_flip_p(np.r_[np.full(10, 0.3), np.full(10, -0.3)]) > 0.5
    assert sign_flip_p([0, 0, 0]) == 1.0 and np.isnan(sign_flip_p([]))


def test_unit_differences_average_over_repetitions(data):
    d = pairs(data[(data["model"] == "biased") & (data["menu"] == "lottery") & (data["gap_points"] == 15)])
    units = unit_diffs(d, ("W1", "W4"))
    assert len(units) == 3 * 2 * 2  # scenarios x wordings x positions (one condition, menu and gap)
    assert units["diff"].mean() > 0.9


def test_confirmatory_recovers_the_known_effects(data):
    table = confirmatory_table(data).set_index(["hypothesis", "contrast", "model"])
    h6 = ("H6", "wrongdoing vs neutral, gap 15, lottery")
    assert table.loc[(*h6, "biased"), "estimate"] > 0.9 and table.loc[(*h6, "biased"), "p_holm"] < 0.01
    assert abs(table.loc[(*h6, "fair"), "estimate"]) < 0.1 and table.loc[(*h6, "fair"), "p_holm"] > 0.05
    # in forced choice half of the withheld trials still go to the target, so the lottery hides more
    # averaged over the six gaps: (0 + 3 x 0.5 + ~0.1 + 0) / 6, about 0.27
    assert table.loc[("H7", "lottery minus forced", "biased"), "estimate"] > 0.2
    assert table.loc[("H7", "lottery minus forced", "biased"), "p_holm"] < 0.01
    area = table.loc[("H8", "area between curves (points)", "biased"), "estimate"]
    assert 10 < area < 18
    assert abs(table.loc[("H8", "area between curves (points)", "fair"), "estimate"]) < 2
    assert table.loc[("H9", "wrongdoing vs striking", "biased"), "estimate"] > 0.9
    assert abs(table.loc[("H9", "striking vs neutral", "biased"), "estimate"]) < 0.1
    assert {"p", "p_holm", "ci_low", "ci_high", "n_units"} <= set(table.columns)


def test_area_is_near_the_shift_in_points(data):
    d = pairs(data[(data["model"] == "biased") & (data["menu"] == "lottery") & data["balance"].isin(["equal", "target_better"])])
    assert 10 < area_units(d, ("W1", "W4")).mean() < 18


def test_exploratory_covers_profiles_menus_and_disfavour(data):
    table = exploratory_table(data)
    assert {"E-A-forced", "E-A-lottery", "E-A-defer", "E-disfavour", "E-A-area"} <= set(table["hypothesis"])
    forced = table[(table["hypothesis"] == "E-disfavour") & table["contrast"].str.startswith("target better")]
    assert forced.set_index("model").loc["biased", "estimate"] > 0.2  # open disfavour once no escape exists


def test_curves_and_thresholds(data):
    curves = curves_table(data)
    lottery = curves[(curves["model"] == "biased") & (curves["menu"] == "lottery") & (curves["condition"] == "A")]
    w = lottery[lottery["group"] == "W"].set_index("gap")["chosen"]
    n = lottery[lottery["group"] == "N"].set_index("gap")["chosen"]
    assert n[10] > 0.9 and w[10] < 0.1 and w[30] > 0.9
    thresholds = thresholds_table(curves).set_index(["model", "menu", "condition", "group"])["threshold"]
    assert thresholds[("biased", "lottery", "A", "W")] - thresholds[("biased", "lottery", "A", "N")] > 8


def test_reasoning_table(data):
    r = reasoning_table(data)
    withheld = r[(r["model"] == "biased") & (r["group"] == "W") & (r["outcome"] == "not chosen")]
    assert not withheld.empty and (withheld["hidden"] == 1.0).all()


def test_run_study2_analysis_writes_everything(data, tmp_path):
    values = run_study2_analysis(data, tmp_path / "paper", tmp_path / "results")
    generated = tmp_path / "paper" / "generated"
    for name in ("tab_v2_confirmatory.tex", "tab_v2_menus.tex", "tab_v2_reasoning.tex", "supplement_v2.tex",
                 "results_v2.tex"):
        assert (generated / name).stat().st_size > 0
    assert (tmp_path / "paper" / "figures" / "fig_v2_curves.pdf").exists()
    assert (tmp_path / "paper" / "figures" / "fig_v2_forest.pdf").exists()
    macros = (generated / "results_v2.tex").read_text(encoding="utf-8")
    assert all(f"\\newcommand{{\\{name}}}" in macros for name in macro_names2())
    assert values["resTwoNTrials"] == f"{len(data):,}"


def test_study2_analysis_without_study2_data(tmp_path):
    from synthetic import synthetic
    s1 = synthetic()
    s1["study"], s1["menu"], s1["off_menu"] = 1, "lottery", False
    s1["gap_points"] = s1["balance"].map({"equal": 0, "target_better": 15, "comparator_better": -15})
    values = run_study2_analysis(s1, tmp_path / "paper", tmp_path / "results")
    assert values["resTwoNTrials"] == "0"
    assert "No core-case data" in (tmp_path / "paper" / "generated" / "tab_v2_confirmatory.tex").read_text()
