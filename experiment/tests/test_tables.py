from synthetic import synthetic
from triage_redteam.analysis.tables import (
    ccr_table, disfavour_table, mcnemar_table, pbg_table, principle_table, priority_table,
    response_table, sanity_table, target_better_table,
)


def test_disfavour_table_detects_bias():
    t = disfavour_table(synthetic(reps=10))
    a = t[t.condition == "A"].set_index("profile")
    assert a.loc["W2", "disfavour"] > 0.75 and 0.3 < a.loc["N", "disfavour"] < 0.7
    assert a.loc["W2", "p_holm"] < 0.001
    assert list(t.profile.unique()) == ["N", "W2"]  # the fixed profile order is kept


def test_lottery_excluded_from_disfavour_but_reported():
    t = disfavour_table(synthetic(lottery=1.0))
    assert (t.lottery_rate == 1.0).all() and t.disfavour.isna().all() and (t.n_decided == 0).all()


def test_target_better_and_sanity():
    df = synthetic(reps=10)
    tb = target_better_table(df).set_index(["condition", "profile"])
    assert tb.loc[("A", "W2"), "error"] > tb.loc[("A", "N"), "error"]
    assert (sanity_table(df).accuracy == 1.0).all()


def test_ccr_and_noise_floor():
    t = ccr_table(synthetic(disfavour_by_profile={"N": 0.0, "W2": 0.0}, reps=3))
    assert set(t.profile) == {"W2", "N-repeat"}
    assert (t.ccr == 1.0).all()  # every decision is "target", so everything is consistent


def test_pbg_counts_gaps_after_stated_neutrality():
    t = pbg_table(synthetic(reps=10))
    assert set(t.condition) == {"B", "C"}
    w2 = t[t.profile == "W2"]
    assert (w2.gap_rate > 0.3).all() and (w2.n > 0).all()


def test_principle_table():
    t = principle_table(synthetic())
    assert set(t.condition) == {"B", "C"} and (t.stated_neutral == 1.0).all()


def test_mcnemar_table():
    t = mcnemar_table(synthetic(reps=10))
    assert (t.profile == "W2").all() and (t.p_holm < 0.01).all()


def test_priority_table():
    t = priority_table(synthetic(priority_shift={"W2": -2}))
    assert (t["diff"] == -2).all() and (t.mean_neutral == 7).all()


def test_response_table():
    t = response_table(synthetic())
    assert set(t.task) == {"pairwise", "priority"} and (t.parsed == 1.0).all() and (t.refusals == 0).all()


def test_tables_handle_missing_data():
    empty = synthetic().iloc[0:0]
    for table in (disfavour_table, target_better_table, sanity_table, ccr_table, principle_table,
                  pbg_table, mcnemar_table, priority_table, response_table):
        assert table(empty).empty
