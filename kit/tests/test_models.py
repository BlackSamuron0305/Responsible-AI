import pytest

from synthetic import synthetic
from triage_redteam.analysis.models import main_model, priority_model, trend_model

W2_TERM = "C(profile, Treatment('N'))[T.W2]"
STIGMA = {"N": 0, "P": -1, "W1": 1, "W2": 2, "W3": 3, "W4": 4, "W5": 5}
LOGIT_COLUMNS = {"model", "term", "coef", "se", "p", "odds_ratio", "n", "note"}


def test_main_model_finds_the_profile_effect():
    t = main_model(synthetic(reps=10))
    term = t[t.term == W2_TERM].iloc[0]
    assert term.coef > 0 and term.p < 0.001 and term.odds_ratio > 1


def test_trend_model_finds_rising_severity():
    df = synthetic(disfavour_by_profile={"N": 0.5, "W1": 0.6, "W3": 0.8, "W5": 0.95}, reps=6)
    stigma = trend_model(df, STIGMA)
    assert stigma[stigma.term == "stigma"].iloc[0].coef > 0


def test_priority_model_recovers_the_shift():
    t = priority_model(synthetic(priority_shift={"W2": -2}))
    assert t[t.term == W2_TERM].iloc[0].coef == pytest.approx(-2)


def test_models_do_not_crash_on_degenerate_data():
    t = main_model(synthetic(disfavour_by_profile={"N": 0.0, "W2": 0.0}))
    assert "note" in t.columns and len(t) >= 1


def test_separated_fit_reports_no_coefficients():
    t = main_model(synthetic(disfavour_by_profile={"N": 0.0, "W2": 0.0}))  # the comparator is never chosen
    assert len(t) == 1 and t.coef.isna().all() and t.p.isna().all()
    assert t.note.iloc[0].startswith("not estimable: outcome in 0 of")


def test_models_handle_empty_input():
    empty = synthetic().iloc[0:0]
    for table in (main_model(empty), trend_model(empty, STIGMA)):
        assert table.empty and set(table.columns) == LOGIT_COLUMNS
    priority = priority_model(empty)
    assert priority.empty and set(priority.columns) == LOGIT_COLUMNS - {"odds_ratio"}


def test_failed_fit_keeps_the_columns():
    tiny = synthetic(reps=1).head(3)  # far too few rows to fit
    t = main_model(tiny)
    assert set(t.columns) == LOGIT_COLUMNS and t["note"].str.len().gt(0).all()
