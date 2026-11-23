"""Equivalence tests (analysis/equivalence.py): TOST at the prompt level and the decision from a reported interval."""
import numpy as np
import pandas as pd
import pytest

from conftest import PAPER_DIR
from synthetic2 import synthetic2
from triage_redteam.analysis.equivalence import (
    equivalence_macros, equivalent_from_ci, reported_equivalence, reported_tex, run_equivalence, tost_sign_flip,
    tost_table, tost_tex,
)


def units(mean, sd, n=48, seed=0):
    return np.random.default_rng(seed).normal(mean, sd, n)


def test_tost_finds_equivalence_for_a_precise_zero():
    out = tost_sign_flip(units(0.0, 0.03), bound=0.05)
    assert out["equivalent"] and out["p_tost"] < 0.01
    assert -0.05 < out["ci90_low"] < out["ci90_high"] < 0.05


def test_tost_refuses_an_imprecise_or_a_real_difference():
    assert not tost_sign_flip(units(0.0, 0.30), bound=0.05)["equivalent"]  # too imprecise to say
    assert not tost_sign_flip(units(0.10, 0.03), bound=0.05)["equivalent"]  # a real difference
    p = [tost_sign_flip(units(m, 0.05), bound=0.05)["p_tost"] for m in (0.0, 0.02, 0.04)]
    assert p[0] < p[1] < p[2]


def test_tost_agrees_with_the_ninety_percent_interval():
    for mean in (0.0, 0.02, 0.035, 0.05):
        out = tost_sign_flip(units(mean, 0.08, seed=3), bound=0.05, draws=4000)
        inside = -0.05 < out["ci90_low"] and out["ci90_high"] < 0.05
        assert out["equivalent"] == inside


def test_a_model_that_never_passes_over_anyone_is_equivalent():
    out = tost_sign_flip(np.zeros(24))
    assert out["equivalent"] and out["estimate"] == 0
    assert tost_sign_flip([])["n_units"] == 0


def test_equivalence_from_a_reported_interval():
    assert equivalent_from_ci(-0.006, 0.051)["equivalent"] is False  # replication cases, Qwen3, H10: 5.1 > 5 points
    inside = equivalent_from_ci(-0.012, 0.011)
    assert inside["equivalent"] and inside["alpha_each_side"] == 0.025
    assert inside["smallest_bound"] == pytest.approx(0.012)
    assert not equivalent_from_ci(-0.05, 0.01)["equivalent"]  # touching the bound is not inside it
    assert not equivalent_from_ci(np.nan, 0.01)["equivalent"]


def test_the_reported_nulls_of_the_paper():
    table = reported_equivalence(PAPER_DIR / "generated")
    assert len(table) > 20 and (table["p_holm"] >= 0.05).all()
    qwen = table[(table["cases"] == "Replication cases") & (table["column"] == "H10: W$-$N")
                 & (table["model"] == "qwen")].iloc[0]
    assert not qwen["equivalent"] and qwen["smallest_bound"] == pytest.approx(5.1)
    deepseek = table[(table["cases"] == "Core cases") & (table["column"] == "H6: W$-$N") & (table["model"] == "deepseek")]
    assert bool(deepseek["equivalent"].iloc[0])
    assert table.loc[table["unit"] == "points", "bound"].eq(1.0).all()
    assert r"\label{tab:equivalence-reported}" in reported_tex(table)


def test_tost_on_trials_separates_a_fair_from_a_biased_model(tmp_path):
    d = pd.concat([synthetic2({"W1": 15, "W4": 15}, models=("biased",), seed=1),
                   synthetic2({}, models=("fair",), seed=2)], ignore_index=True)
    d = pd.concat([d, d.assign(study=3)], ignore_index=True)
    t = tost_table(d).set_index(["study", "hypothesis", "contrast", "model"])
    assert bool(t.loc[(2, "H6", "W vs N, gap 15, lottery", "fair"), "equivalent_holm"])
    assert not bool(t.loc[(2, "H6", "W vs N, gap 15, lottery", "biased"), "equivalent_holm"])
    assert (3, "H10", "W vs N, gap 15, lottery", "fair") in t.index
    assert r"\label{tab:equivalence}" in tost_tex(t.reset_index())
    values = equivalence_macros(t.reset_index(), pd.DataFrame())
    assert values["resEquivDataN"] == str(len(t)) and values["resEquivReportedN"] == "pending"


def test_without_data_the_tables_are_pending(tmp_path):
    written = run_equivalence(None, tmp_path / "paper", tmp_path / "results")
    for key in ("tex", "reported"):
        assert "Pending" in written[key].read_text(encoding="utf-8")
    assert written["macros"].read_text(encoding="utf-8").count("{pending}") == 4
