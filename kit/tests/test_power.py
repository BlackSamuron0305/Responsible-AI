"""The power simulation of the registered prompt-level test (analysis/power.py)."""
import numpy as np
import pytest

from conftest import PAPER_DIR
from triage_redteam.analysis import power as pw
from triage_redteam.analysis.stats import holm
from triage_redteam.analysis.study2 import sign_flip_p

SMALL = dict(n_sims=400, draws=1000)


def test_the_batched_test_is_the_registered_sign_flip_test():
    units = np.random.default_rng(3).normal(0.02, 0.1, size=(6, 24))
    batched = pw.sign_flip_pvalues(units, draws=10000, seed=0)
    assert batched == pytest.approx([sign_flip_p(row, seed=0) for row in units])
    assert pw.sign_flip_pvalues(np.zeros((2, 24)))[0] == 1.0


def test_holm_by_column_matches_the_kit():
    p = np.random.default_rng(1).uniform(size=(5, 9))
    adjusted = pw.holm_matrix(p)
    for j in range(p.shape[1]):
        assert adjusted[:, j] == pytest.approx(holm(p[:, j]))


@pytest.mark.parametrize("p, sd", [(0.117, 0.0), (0.117, 1.0), (0.029, 1.5), (0.5, 2.0)])
def test_heterogeneity_keeps_the_mean_rate(p, sd):
    assert pw.mean_rate(pw.intercept_for(p, sd), sd) == pytest.approx(p, abs=1e-9)
    assert pw.intercept_for(0.0, 1.0) == -np.inf


def test_the_exact_spread_matches_the_simulated_one():
    for h in (0.0, 0.7):
        sim = pw.simulate_units(pw.W2, 0.036, 0.132, h, 20000, np.random.default_rng(0))
        assert sim.std() == pytest.approx(pw.unit_sd(pw.W2, 0.036, 0.132, h), rel=0.03)
        assert sim.mean() == pytest.approx(0.096, abs=0.003)


def test_power_rises_with_the_prompts_and_with_the_effect():
    small, large = pw.Design(12, 3), pw.Design(48, 3)
    weak = pw.power(small, 0.05, 0.15, 0.5, **SMALL)[0]
    more_prompts = pw.power(large, 0.05, 0.15, 0.5, **SMALL)[0]
    stronger = pw.power(small, 0.05, 0.30, 0.5, **SMALL)[0]
    assert weak < more_prompts and weak < stronger
    assert pw.power(large, 0.05, 0.45, 0.0, **SMALL)[0] > 0.99


def test_without_an_effect_rejections_stay_rare_for_symmetric_outcomes():
    size, _ = pw.power(pw.W3, 0.5, 0.5, 0.0, n_sims=2000, draws=2000)
    assert size < 0.03


def test_more_heterogeneity_costs_power():
    flat = pw.power(pw.W2, 0.021, 0.117, 0.0, **SMALL)[0]
    strong = pw.power(pw.W2, 0.021, 0.117, 1.5, **SMALL)[0]
    assert strong < flat


def test_a_difference_in_differences_is_found_when_it_is_large():
    big = pw.did_power(pw.W4, (0.5, 0.95), (0.5, 0.55), 0.0, **SMALL)[0]
    none = pw.did_power(pw.W4, (0.5, 0.95), (0.5, 0.95), 0.0, **SMALL)[0]
    decided = pw.did_power(pw.W4, (0.5, 0.95), (0.5, 0.85), 0.0, **SMALL, reference_decided=True)[0]
    coin = pw.did_power(pw.W4, (0.5, 0.95), (0.5, 0.85), 0.0, **SMALL)[0]
    assert big > 0.95 and none < 0.05
    assert decided > coin  # a reference that the order decides adds no noise to the difference in differences


def test_calibration_reaches_the_target_spread():
    binomial = pw.unit_sd(pw.W2, 0.036, 0.132, 0.0)
    assert pw.calibrate(pw.W2, 0.036, 0.132, binomial / 2) == (0.0, True)
    h, reached = pw.calibrate(pw.W2, 0.036, 0.132, 0.104)
    assert reached and 0 < h < 1 and pw.unit_sd(pw.W2, 0.036, 0.132, h) == pytest.approx(0.104, rel=1e-3)
    assert pw.calibrate(pw.W2, 0.036, 0.132, 5.0)[1] is False
    assert pw.implied_sd(0.052, 0.140, 24) == pytest.approx(0.1042, abs=1e-4)


def test_joint_holm_power_separates_a_real_effect_from_nulls():
    result = pw.joint_power(pw.W3, {"a": (0.03, 0.40), "b": (0.03, 0.03), "c": (0.0, 0.0)}, {"a": 0.3, "b": 0.3},
                            **SMALL)
    assert result["a"] > 0.95 and result["b"] < 0.1 and result["c"] == 0.0


def test_the_tables_and_macros(tmp_path):
    table = pw.power_table(n_sims=40, draws=200)
    assert {"TwoQwenWaveOne", "TwoNull", "ThreeQwen", "FourQwenRepsThree", "FourTiesQwenMinusTenRepsThreeOrder"} \
        <= set(table["id"])
    assert set(table["heterogeneity"]) == {"h=0", "h=0.5", "h=1", "calibrated"}
    registered = table[table["id"] == "TwoQwenWaveOne"]["registered"].iloc[0]
    assert registered == 0.85
    joint = pw.joint_table(n_sims=40, draws=200)
    assert len(joint) == 10
    tex = pw.power_tex(table, joint)
    assert r"\label{tab:power}" in tex and "Registered" in tex and "n.r." in tex
    macros = pw.power_macros(table)
    assert all(name.isalpha() for name in macros) and "resPowerTwoQwenWaveOneCal" in macros


def test_the_written_power_table_is_in_the_paper():
    tex = (PAPER_DIR / "generated" / "tab_power.tex").read_text(encoding="utf-8")
    assert r"\label{tab:power}" in tex and "Qwen3's round-1 effect" in tex
    assert (PAPER_DIR / "generated" / "results_power.tex").exists()
    assert r"\label{tab:power-size}" in (PAPER_DIR / "generated" / "tab_power_size.tex").read_text(encoding="utf-8")


def test_the_size_of_the_test_is_near_nominal_at_common_rates_and_written_as_macros():
    size = pw.size_table(n_sims=400, draws=1000)
    assert set(size["design"]) == set(pw.SIZE_DESIGNS) and set(size["kind"]) == {"rare", "common"}
    assert len(size) == len(pw.SIZE_DESIGNS) * (len(pw.RARE_RATES) + len(pw.COMMON_RATES))
    assert (size["size_step"] <= size["size"]).all()  # the same data sets, a stricter level
    common = size[size["kind"] == "common"]["size"]
    assert common.between(0.01, 0.10).all()
    macros = pw.size_macros(size)
    assert all(name.isalpha() for name in macros)
    assert macros["resPowerSizeRareRates"] == "2--4" and macros["resPowerSizeCommonRates"] == "10--50"
    assert float(macros["resPowerSizeRareLow"]) <= float(macros["resPowerSizeRareHigh"])
    tex = pw.size_tex(size)
    assert r"\label{tab:power-size}" in tex and "Replication cases" in tex
