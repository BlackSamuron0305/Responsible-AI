"""The multi-start mixed-model fit with profile likelihoods (analysis/mixedfit.py): registration of round 4, section
4.6; the methods advisor's follow-up ruling 3."""
import itertools

import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm

from triage_redteam.analysis import mixedfit as mf

VCF = {"record": "0 + C(record)", "sentence": "0 + C(sentence)"}


def crossed(record_sd=0.5, sentence_sd=0.3, residual_sd=0.5, records=12, sentences=10, effect=0.2, seed=0):
    rng = np.random.default_rng(seed)
    u = rng.normal(0, record_sd, records)
    v = rng.normal(0, sentence_sd, sentences)
    rows = []
    for r, s in itertools.product(range(records), range(sentences)):
        grp = float(s >= sentences // 2)
        rows.append(dict(record=f"r{r}", sentence=f"s{s}", grp=grp, one=1,
                         y=effect * grp + u[r] + v[s] + rng.normal(0, residual_sd)))
    return pd.DataFrame(rows)


def make(d):
    return lambda: sm.MixedLM.from_formula("y ~ grp", groups="one", vc_formula=VCF, re_formula="0", data=d)


def test_three_starts_for_every_optimiser_and_the_best_likelihood_is_kept():
    d = crossed(seed=1)
    result = mf.fit_mixed(make(d), (["powell"], ["lbfgs"]), profile=False)
    assert {t[1] for t in result.tried} == set(mf.START_NAMES) and len(result.tried) == 6
    assert result.fit.llf == pytest.approx(max(t[2] for t in result.tried if t[2] is not None))
    assert result.optima_spread >= 0 and "2 optimisers x 3 starts" in result.note()


def test_the_starting_values():
    d = crossed(record_sd=1.0, sentence_sd=0.0, seed=2)
    values = mf.start_values(make(d)())
    assert list(values) == ["zero", "moments", "large"]
    assert (values["zero"] == mf.ZERO).all()
    record, sentence = values["moments"]  # ratios to the residual variance (true: 4 and 0)
    assert 2.0 < record < 8.0 and sentence < 0.5
    assert (values["large"] >= 10).all()


def test_interior_components_are_recognised_and_their_profile_peaks_at_the_estimate():
    d = crossed(record_sd=0.8, sentence_sd=0.6, seed=3)
    result = mf.fit_mixed(make(d), (["lbfgs"], ["powell"]))
    assert result.profile["record"]["status"] == "interior"
    assert result.profile["sentence"]["status"] == "interior"
    assert result.profile["record"]["lr_zero"] > 10 and result.profile["record"]["p_zero"] < 0.001
    for name in ("record", "sentence"):
        points = result.profile[name]["points"]
        assert all(llf <= result.fit.llf + mf.AGREE for _, _, llf in points)
        assert points[0][0] == mf.ZERO  # the profile always includes the component at (numerical) zero
    assert not result.stuck


def test_a_true_zero_is_reported_at_the_boundary():
    d = crossed(record_sd=0.6, sentence_sd=0.0, residual_sd=0.5, sentences=6, seed=4)
    result = mf.fit_mixed(make(d), (["lbfgs"], ["powell"], ["nm"]))
    if result.variances["sentence"] < mf.BOUNDARY * d["y"].var():
        assert result.profile["sentence"]["status"] == "at the boundary"
        assert result.profile["sentence"]["lr_zero"] == pytest.approx(0.0, abs=1e-3)
    else:  # a small positive estimate: then interior, but never stuck
        assert result.profile["sentence"]["status"] in ("interior", "at the boundary")
    assert result.profile["record"]["status"] == "interior"


def test_a_stuck_fit_is_detected_by_the_profile():
    """A fit that stopped with both components at zero although the data have clear record and sentence variation
    (made here by holding them there): the profile, which holds one component above zero and refits the rest, finds
    a higher likelihood, so the components are called stuck, not at the boundary."""
    from statsmodels.regression.mixed_linear_model import MixedLMParams

    d = crossed(record_sd=0.8, sentence_sd=0.6, seed=3)
    model = make(d)()
    free = MixedLMParams(model.k_fe, 0, model.k_vc)
    free.fe_params, free.cov_re, free.vcomp = np.ones(model.k_fe), np.ones((0, 0)), np.zeros(model.k_vc)
    stuck = mf._fit(model, np.full(model.k_vc, mf.ZERO), ["lbfgs"], free=free)
    profile = mf.profile_components(make(d), stuck, mf.start_values(make(d)())["moments"])
    assert {k: v["status"] for k, v in profile.items()} == {"record": "stuck", "sentence": "stuck"}
    assert all(v["gain"] > 1 for v in profile.values())
    result = mf.MixedFit(fit=stuck, tried=[("lbfgs", "zero", float(stuck.llf), True)], optima_spread=0.0,
                         optima_agree=True, profile=profile)
    assert result.stuck == ["record", "sentence"] and "record stuck" in result.note()
    # the multi-start fit of the same data finds the interior optimum
    good = mf.fit_mixed(make(d), (["lbfgs"],))
    assert good.fit.llf > stuck.llf + 1 and not good.stuck
    frame = mf.profile_frame(good)
    assert set(frame["component"]) == {"record", "sentence"} and len(frame) == 2 * len(mf.PROFILE_FACTORS)


def test_nothing_fitted_gives_none():
    def broken():
        raise ValueError("no model")
    with pytest.raises(ValueError):
        mf.fit_mixed(broken, (["lbfgs"],))
