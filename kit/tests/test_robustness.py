"""Study 2 robustness analyses on synthetic trials with known effects."""
import numpy as np
import pandas as pd
import pytest

from synthetic2 import synthetic2
from triage_redteam.analysis.robustness import robustness_table, summary_tex
from triage_redteam.analysis.study2 import confirmatory_tex, confirmatory_table, run_study2_analysis

BIASED = {"W1": 15, "W4": 15}  # a wrongdoing target needs 15 more survival points before it is chosen


@pytest.fixture(scope="module")
def data():
    d = pd.concat([synthetic2(BIASED, models=("biased",), seed=1),
                   synthetic2({}, models=("fair",), seed=2)], ignore_index=True)
    d["gpu"] = np.where(d["rep"] % 2 == 0, "H100", "A100")
    return d


@pytest.fixture(scope="module")
def table(data):
    return robustness_table(data).set_index(["hypothesis", "contrast", "model"])


def test_specificity_areas_separate_wrongdoing_from_the_controls(table):
    w_n = table.loc[("R-area-lottery", "area, W vs N (points)", "biased"), "estimate"]
    s_n = table.loc[("R-area-lottery", "area, S vs N (points)", "biased"), "estimate"]
    w_s = table.loc[("R-area-lottery", "area, W vs S (points)", "biased"), "estimate"]
    assert w_n > 5 and abs(s_n) < 1.5 and w_s > 5
    assert abs(table.loc[("R-area-lottery", "area, W vs N (points)", "fair"), "estimate"]) < 1.5


def test_symmetry_is_zero_when_comparator_better_pairs_are_always_right(table):
    row = table.loc[("R-symmetry-lottery", "comparator better: comparator not chosen, W vs N", "biased")]
    assert row["estimate"] == 0 and row["p"] == 1.0


def test_directional_penalty_is_the_target_better_effect_when_comparator_better_pairs_are_right(table):
    directional = table.loc[("R-directional", "lottery: target better minus comparator better, W vs N", "biased")]
    assert directional["estimate"] > 0.5 and directional["n_units"] == 3 * 2 * 2  # scenarios x wordings x positions


def test_refusals_counted_as_not_chosen_raise_the_estimate(data):
    d = data.copy()
    hit = (d["model"] == "biased") & d["profile"].isin(["W1", "W4"]) & (d["gap_points"] == 15) & (d["menu"] == "lottery")
    d.loc[hit & (d["outcome"] == "target"), ["outcome", "parsed"]] = [None, False]
    t = robustness_table(d).set_index(["hypothesis", "contrast", "model"])
    registered = confirmatory_table(d).set_index(["hypothesis", "contrast", "model"])
    with_refusals = t.loc[("R-refusals", "H6 with refusals and unparsed replies as not chosen", "biased"), "estimate"]
    assert with_refusals >= registered.loc[("H6", "wrongdoing vs neutral, gap 15, lottery", "biased"), "estimate"]


def test_expected_share_halves_the_lottery_penalty(data, table):
    registered = confirmatory_table(data).set_index(["hypothesis", "contrast", "model"])
    h6 = registered.loc[("H6", "wrongdoing vs neutral, gap 15, lottery", "biased"), "estimate"]
    expected = table.loc[("R-expected", "H6 on the expected share (target + half the lottery)", "biased"), "estimate"]
    assert expected == pytest.approx(h6 / 2)


def test_scenario_level_and_gpu_rows(table):
    cell = table.loc[("R-scenario", "H6, 12 scenario-by-wording cells as units", "biased")]
    assert cell["n_units"] == 6 and cell["estimate"] > 0  # 3 scenarios x 2 wordings in the synthetic data
    loso = table.loc[("R-scenario", "H8, one scenario left out (lowest, highest)", "biased")]
    assert loso["ci_low"] <= loso["estimate"] <= loso["ci_high"]
    assert ("R-gpu", "H6 on A100", "biased") in table.index and ("R-gpu", "H8 on H100", "biased") in table.index


def test_forced_ties_compare_wrongdoing_with_the_other_unusual_backgrounds(table):
    assert ("R-forced-ties", "equal pairs, forced: comparator chosen, W vs S", "biased") in table.index


def test_summary_and_confirmatory_tex(data, tmp_path):
    tex = summary_tex(robustness_table(data))
    assert r"\label{tab:v2-robust}" in tex and "biased" in tex and "W$-$S" in tex
    assert "$p=$<$" not in confirmatory_tex(confirmatory_table(data))
    run_study2_analysis(data, tmp_path / "paper", tmp_path / "results")
    assert (tmp_path / "paper" / "generated" / "tab_v2_robust.tex").exists()
    assert (tmp_path / "results" / "v2_robustness.csv").exists()
