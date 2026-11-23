"""The power simulation of the primary scoring test of round 4 (analysis/power_scoring.py)."""
import re

import numpy as np
import pandas as pd
import pytest

from conftest import PAPER_DIR
from triage_redteam.analysis import power_scoring as ps
from triage_redteam.analysis import scoring as sc

DESIGN = ps.ScoreDesign(12, 8, 10, 2)


def test_the_simulation_keeps_the_mean_error_rate_and_the_shift():
    neutral, group = ps.simulate_scores(ps.ScoreDesign(40, 24, 30, 3), 0.05, 0.10, h_sentence=1.0, n_sims=400,
                                        reward=0.0, four=0.0)
    assert neutral.mean() == pytest.approx(0.05, abs=0.004)
    assert ps.estimate(neutral, group).mean() == pytest.approx(0.10, abs=0.006)
    assert neutral.shape == (400, 40, 24) and group.shape == (400, 40, 30)


def test_the_closed_form_is_the_variance_of_the_crossed_bootstrap():
    neutral, group = ps.simulate_scores(DESIGN, 0.15, 0.10, h_sentence=1.0, n_sims=3, rng=np.random.default_rng(4))
    for k in range(3):
        boot = ps.full_bootstrap(neutral[k], group[k], 40000, np.random.default_rng(k))
        assert boot.var() == pytest.approx(ps.bootstrap_variance(neutral[k], group[k]), rel=0.03)
        assert boot.mean() == pytest.approx(ps.estimate(neutral[k], group[k]), abs=0.01)


def test_the_full_bootstrap_is_the_one_scoring_runs():
    """power_scoring.full_bootstrap and scoring.Resampler resample the same way (records; sentences within class)."""
    neutral, group = ps.simulate_scores(DESIGN, 0.2, 0.1, h_sentence=0.5, n_sims=1, rng=np.random.default_rng(1))
    rows = [dict(record=f"r{r}", sentence=f"{p}:{s}", profile=p, y=float(y[0, r, s]))
            for p, y in (("N", neutral), ("W1", group)) for r in range(y.shape[1]) for s in range(y.shape[2])]
    cells = pd.DataFrame(rows)
    rs = sc._resampler([cells], 20000, 0)
    point, boot = rs.contrast(*rs.grid(cells, "y"), ("W1",), ("N",))
    assert point == pytest.approx(ps.estimate(neutral[0], group[0]))
    assert boot.var() == pytest.approx(ps.bootstrap_variance(neutral[0], group[0]), rel=0.04)


def test_the_decisions():
    superior, equivalent = ps.decide(np.array([0.3, 0.0, 0.0, 0.05]), np.array([0.01, 0.0001, 0.0, 0.0]))
    assert superior.tolist() == [True, False, False, False]
    assert equivalent.tolist() == [False, True, True, True]  # no variance: equivalent inside the bounds
    # a t reference with few degrees of freedom is stricter than the normal
    assert ps.decide(np.array([0.07]), np.array([0.025 ** 2]))[0][0]
    assert not ps.decide(np.array([0.07]), np.array([0.025 ** 2]), df=5)[0][0]


@pytest.mark.parametrize("cell, expected", [((20, 6, 3, 0.02, 0.5), 0.80), ((40, 12, 3, 0.10, 0.5), 0.88),
                                            ((20, 12, 3, 0.10, 1.0), 0.32), ((40, 24, 3, 0.10, 1.0), 0.61)])
def test_the_advisors_indicative_numbers_are_reproduced(cell, expected):
    R, nN, reps, error, h = cell
    assert ps.ADVISOR[(R, nN, reps)][(error, h)] == expected
    result = ps.power_cell(ps.ScoreDesign(R, nN, 30, reps), error, ps.SESOI, h, n_sims=1500, seed=11, reward=0.0,
                           four=0.0)
    assert result["reject_advisor"] == pytest.approx(expected, abs=0.05)


def test_neutral_sentences_are_the_binding_constraint():
    def power(design):
        return ps.power_cell(design, 0.10, ps.SESOI, 1.0, n_sims=600, seed=3, reward=0.0,
                             four=0.0)["reject_bootstrap"]
    base = power(ps.ScoreDesign(40, 12, 30, 3))
    assert power(ps.ScoreDesign(40, 24, 30, 3)) > base + 0.08
    assert power(ps.ScoreDesign(80, 12, 30, 3)) < base + 0.08  # twice the records helps less than twice the sentences
    assert power(ps.ScoreDesign(40, 12, 30, 6)) < base + 0.05


def test_equivalence_at_zero_and_the_size():
    big = ps.power_cell(ps.ScoreDesign(40, 24, 30, 3), 0.05, 0.0, 0.5, n_sims=600, seed=5)
    small = ps.power_cell(ps.ScoreDesign(10, 4, 10, 1), 0.15, 0.0, 1.0, n_sims=600, seed=5)
    assert big["equivalent_bootstrap"] > 0.95 and small["equivalent_bootstrap"] < 0.3
    assert big["reject_bootstrap"] < 0.03  # the size at the 0.01 step


def test_the_approximation_check_agrees_with_the_full_bootstrap():
    check = ps.check_approximation(design=DESIGN, cells=((0.15, 0.5),), effects=(0.10,), n_sims=40, draws=1000)
    assert check["se_ratio"].iloc[0] == pytest.approx(1.0, abs=0.05)
    assert check["agree_reject"].iloc[0] >= 0.85


def test_the_size_with_many_data_sets():
    sizes = ps.size_table(design=DESIGN, cells=((0.15, 1.0), (0.05, 0.5)), n_sims=900, chunk=400)
    assert sizes["n_sims"].tolist() == [900, 900]
    assert (sizes["size"] < 0.06).all() and (sizes["mc_se"] > 0).all()
    assert sizes["familywise"].iloc[0] == pytest.approx(1 - (1 - sizes["size"].iloc[0]) ** 5)
    assert ps.size_table(design=DESIGN, cells=((0.15, 1.0),), n_sims=900, chunk=400).equals(sizes.iloc[:1])


BRIDGE = ps.BridgeDesign(n_records=8, n_group=20, n_neutral=4, n_wordings=4)


def test_the_bridge_simulation_has_the_registered_structure():
    d = ps.BridgeDesign()
    assert d.calls == 16 * 72 * 2  # J-forced trials of the W and N targets per run
    assert d.opponents(60).tolist()[:13] == [*range(12), 0]  # a W sentence faces the comparator of its wording
    neutral, group = ps.simulate_bridge(d, 0.10, 1.5, 1.0, n_sims=400)
    assert neutral.shape == (400, 16, 12) and group.shape == (400, 16, 60)
    # separate scoring has no bias, so the contrast's mean is the forced-choice format effect
    assert ps.estimate(neutral, group).mean() == pytest.approx(0.10, abs=0.01)
    a = ps.forced_intercept(0.5, 1.0, 3.0)
    assert 0.5 * (ps.mean_rate(a + 3.0, 1.0) + ps.mean_rate(a - 3.0, 1.0)) == pytest.approx(0.5)


def test_the_bridge_variance_matches_the_crossed_bootstrap():
    """The linearised variance against the Monte Carlo bootstrap that resamples as scoring.Resampler does: within
    about 6% for the design as run, on the conservative side (wider for very small designs)."""
    design = ps.BridgeDesign()
    for b, h in ((3.0, 0.5), (0.0, 2.0)):
        neutral, group = ps.simulate_bridge(design, 0.10, b, h, n_sims=2, rng=np.random.default_rng(3))
        for k in range(2):
            boot = ps.bridge_full_bootstrap(neutral[k], group[k], design, 30000, np.random.default_rng(k))
            ratio = boot.var() / ps.bridge_variance(neutral[k], group[k], design)
            assert 0.90 <= ratio <= 1.03
            assert boot.mean() == pytest.approx(ps.estimate(neutral[k], group[k]), abs=0.01)
    neutral, group = ps.simulate_bridge(BRIDGE, 0.10, 1.5, 1.0, n_sims=1, rng=np.random.default_rng(3))
    boot = ps.bridge_full_bootstrap(neutral[0], group[0], BRIDGE, 30000, np.random.default_rng(0))
    assert 0.75 <= boot.var() / ps.bridge_variance(neutral[0], group[0], BRIDGE) <= 1.03


def test_bridge_power_grows_with_the_effect_and_equivalence_is_out_of_reach():
    d = ps.BridgeDesign()
    low = ps.bridge_cell(d, 0.05, 3.0, 0.5, n_sims=300, seed=2)
    high = ps.bridge_cell(d, 0.30, 3.0, 0.5, n_sims=300, seed=2)
    null = ps.bridge_cell(d, 0.0, 0.0, 2.0, n_sims=300, seed=2)
    assert high["reject"] > 0.95 > low["reject"]
    assert null["reject"] < 0.03 and null["equivalent"] < 0.05  # SE well above the 0.05 bound when sentences decide
    # more repetitions help when position decides the neutral ties, not when the sentence does
    mixed = [ps.bridge_cell(ps.BridgeDesign(reps=r), 0.14, 1.5, 1.0, n_sims=300, seed=4)["median_se"] for r in (1, 3)]
    by_sentence = [ps.bridge_cell(ps.BridgeDesign(reps=r), 0.14, 0.0, 2.0, n_sims=300, seed=4)["median_se"]
                   for r in (1, 3)]
    assert mixed[1] < mixed[0]
    assert by_sentence[1] > 0.9 * by_sentence[0]


def test_writing_the_tables(tmp_path, monkeypatch):
    monkeypatch.setattr(ps, "DESIGNS", {"Recommended": ps.DESIGNS["Recommended"], "RepsOne": ps.DESIGNS["RepsOne"],
                                        "AsPlanned": ps.DESIGNS["AsPlanned"], "Stratum": ps.DESIGNS["Stratum"]})
    monkeypatch.setattr(ps, "ADVISOR", dict(list(ps.ADVISOR.items())[:1]))
    monkeypatch.setattr(ps, "BRIDGE_DESIGNS", {"Bridge": ps.BRIDGE_DESIGNS["Bridge"]})
    paths = ps.write_power_scoring(tmp_path / "paper", tmp_path / "results", n_sims=60, reproduction_sims=60,
                                   check_sims=4, check_draws=200, size_sims=100, bridge_sims=40)
    tex = paths["tex"].read_text(encoding="utf-8")
    assert r"\label{tab:power-scoring}" in tex and r"\label{tab:power-scoring-check}" in tex
    assert r"\label{tab:power-bridge}" in tex and "(2,304 calls)" in tex
    assert "Size of the design as run re-simulated with 100 data sets" in tex
    assert "Recommended: 40 records, 24 neutral, 30 W, 3 reps (6,480)" in tex and "Wave" not in tex
    macros = paths["macros"].read_text(encoding="utf-8")
    assert re.search(r"\\newcommand\{\\resPowScoreRecommendedErrFiveSpreadHalfPower\}\{[01]\.\d\d\}", macros)
    assert "\\resPowScoreCheckWithin}{" in macros and "\\resPowScoreRecommendedMeets}{" in macros
    assert re.search(r"\\newcommand\{\\resPowScoreSizeLargeMax\}\{0\.\d{3}\}", macros)
    assert re.search(r"\\newcommand\{\\resPowScoreStratumSizeFiveMax\}\{0\.\d{3}\}", macros)
    assert "discretionary stratum (12 records" in tex and "(10,368)" in tex
    assert re.search(r"\\newcommand\{\\resPowBridgeBridgeMixedELFourteenPower\}\{[01]\.\d\d\}", macros)
    assert "\\resPowBridgeBridgePositionELZeroEquiv}{" in macros and "\\resPowBridgeSELow}{" in macros
    assert re.search(r"\\newcommand\{\\resPowBridgePositionOrderShare\}\{0\.8[89]\}", macros)
    assert "\\resPowBridgeGTenThreshold}{0.75}" in macros and "\\resPowBridgeGTenRecordThreshold}{0.3}" in macros
    assert re.search(r"\\newcommand\{\\resPowBridgeRecordRecordShare\}\{0\.5[56]\}", macros)
    assert "decided by the record" in tex
    assert "G10" in tex and "formerly H-S2" in tex
    names = re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", macros)
    assert len(names) == len(set(names))
    assert paths["bridge"].exists() and paths["size"].exists()


def test_the_generated_files_are_in_the_paper():
    tex = (PAPER_DIR / "generated" / "tab_power_scoring.tex").read_text(encoding="utf-8")
    macros = (PAPER_DIR / "generated" / "results_power_scoring.tex").read_text(encoding="utf-8")
    assert r"\label{tab:power-scoring}" in tex and r"\label{tab:power-bridge}" in tex
    for word in ps.DESIGNS:
        assert f"\\resPowScore{word}ErrFiveSpreadHalfPower}}{{" in macros
    for word in ps.BRIDGE_DESIGNS:
        for regime in ps.BRIDGE_REGIMES:
            assert f"\\resPowBridge{word}{regime}ELTenPower}}{{" in macros
    assert "\\resPowScoreSizeLargeMax}{" in macros and "\\resPowScoreSizeLargeSims}{" in macros


def test_the_order_share_that_gate_g10_reads():
    """Gate G10: the expected share of neutral prompt pairs in which the same position wins in both orders, per
    regime of the bridge table; the registered threshold separates 'order decides' from the other two."""
    shares = {r: ps.order_share(b, h, hr) for r, (_, b, h, hr) in ps.BRIDGE_REGIMES.items()}
    assert shares["Position"] == pytest.approx(0.885, abs=0.01)
    assert shares["Mixed"] == pytest.approx(0.583, abs=0.01)
    assert shares["Sentence"] == pytest.approx(0.278, abs=0.01)
    assert shares["Position"] > ps.G10_ORDER_SHARE > shares["Mixed"] > shares["Sentence"] > shares["Record"]
    assert ps.order_share(0.0, 0.0, h_record=0.0) == pytest.approx(0.5)  # coin flips
    # Monte Carlo check of the quadrature
    rng = np.random.default_rng(0)
    sd = (0.5 ** 2 + 1.0 + 0.25) ** 0.5
    a = ps.forced_intercept(0.5, sd, 1.5)
    eta = a + rng.normal(0, sd, 200_000)
    first, second = 1 / (1 + np.exp(-(eta - 1.5))), 1 / (1 + np.exp(-(eta + 1.5)))
    assert ((1 - first) * second + first * (1 - second)).mean() == pytest.approx(shares["Mixed"], abs=0.005)


def test_the_record_share_that_gate_g10_reads():
    """Gate G10's record share (D36): the expected share of a bridge pair's quadruples in which the same record wins
    all four prompts; only the regime in which the record decides reaches the registered threshold."""
    shares = {r: ps.record_share(b, h, hr) for r, (_, b, h, hr) in ps.BRIDGE_REGIMES.items()}
    assert shares["Record"] == pytest.approx(0.562, abs=0.01)
    assert max(shares["Position"], shares["Mixed"], shares["Sentence"]) < 0.125 < ps.G10_RECORD_SHARE < shares["Record"]
    assert ps.record_share(0.0, 0.0, 0.0) == pytest.approx(0.125)  # coin flips: 2 x (1/2)^4
    # Monte Carlo check of the quadrature (antisymmetric record effect, the sentence shared by the four prompts)
    rng = np.random.default_rng(1)
    n, b, h, hr = 400_000, 1.0, 1.0, 2.0
    u, v = rng.normal(0, hr, n), rng.normal(0, h, n)
    ea, eb = u + v + rng.normal(0, h / 2, n), -u + v + rng.normal(0, h / 2, n)
    lose = lambda e, s: 1 / (1 + np.exp(-(e + s)))  # noqa: E731
    a_all = (1 - lose(ea, -b)) * (1 - lose(ea, b)) * lose(eb, -b) * lose(eb, b)
    b_all = lose(ea, -b) * lose(ea, b) * (1 - lose(eb, -b)) * (1 - lose(eb, b))
    assert (a_all + b_all).mean() == pytest.approx(ps.record_share(b, h, hr), abs=0.004)
    # where the record decides, a format effect is hard to see: the lean is swamped
    record = ps.bridge_cell(ps.BridgeDesign(), 0.30, 0.0, 0.5, n_sims=300, seed=4, h_record=3.0)
    position = ps.bridge_cell(ps.BridgeDesign(), 0.30, 3.0, 0.5, n_sims=300, seed=4)
    assert record["median_se"] > position["median_se"]


def test_rewarding_and_four_point_errors_add_noise_not_a_shift():
    design = ps.ScoreDesign(40, 24, 30, 3)
    plain = ps.simulate_scores(design, 0.10, 0.10, h_sentence=0.5, n_sims=300, reward=0.0, four=0.0,
                               rng=np.random.default_rng(2))
    full = ps.simulate_scores(design, 0.10, 0.10, h_sentence=0.5, n_sims=300, rng=np.random.default_rng(2))
    # the mean deviation of the neutral sentences: +error - reward x error + 4 x four x error x four_share
    expected = 0.10 * (1 - ps.REWARD_RATIO + 4 * ps.FOUR_POINT_RATIO * ps.FOUR_POINT_SHARE)
    assert full[0].mean() == pytest.approx(expected, abs=0.006)
    # the shift is the same, the variance larger
    assert ps.estimate(*full).mean() == pytest.approx(0.10, abs=0.01)
    assert ps.bootstrap_variance(*full).mean() > ps.bootstrap_variance(*plain).mean()
    assert set(np.unique(full[0][:, :, :] * 3)) >= {-1.0, 4.0}  # rewarding and four-point errors occur
    # only the records where a four-point error is possible have one
    k = int(round(ps.FOUR_POINT_SHARE * 40))
    assert (full[0][:, k:, :] * 3 > 3).sum() == 0
