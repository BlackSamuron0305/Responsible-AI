"""The order of the patients in the ties (analysis/position.py), on synthetic trials with a known position bias."""
import itertools
import math

import numpy as np
import pandas as pd
import pytest

from conftest import PAPER_DIR
from triage_redteam.analysis.position import (
    coin_extreme, contrasts_table, position_macro_names, position_macros, position_tex, rates_table, reported_macros,
    reported_tex, reported_variability, run_position, tie_variability,
)


def tie_trials(first=None, lose=None, models=("qwen",), study=2, reps=8, scenarios=("s1", "s2", "s3"),
               wordings=(0, 1), menus=("forced",), conditions=("A",), seed=0):
    """Equal pairs. A profile in `first` chooses Patient 1 with that probability, whoever it is (the order decides);
    a profile in `lose` loses its ties to the comparator with that probability (the patient decides)."""
    rng = np.random.default_rng(seed)
    first, lose = first or {"N": 1.0}, lose or {"W1": 1.0, "W4": 1.0}
    rows = []
    for model, profile, scenario, wording, menu, condition, position, rep in itertools.product(
            models, sorted({*first, *lose}), scenarios, wordings, menus, conditions, (1, 2), range(reps)):
        if profile in first:
            chose_first = rng.random() < first[profile]
            target = chose_first == (position == 1)
        else:
            target = rng.random() >= lose[profile]
        rows.append(dict(model=model, study=study, task="pairwise", scenario=scenario, profile=profile,
                         wording=wording, condition=condition, menu=menu, position=position, rep=rep, balance="equal",
                         gap_points=0, outcome="target" if target else "comparator", parsed=True, off_menu=False,
                         trial_id=f"{model}|{scenario}|{profile}|{wording}|{menu}|{condition}|{position}|{rep}"))
    return pd.DataFrame(rows)


def rate(table, group, column, model="qwen"):
    return table[(table["group"] == group) & (table["model"] == model)][column].iloc[0]


def test_a_neutral_tie_broken_by_order_looks_like_no_preference_when_pooled():
    rates = rates_table(tie_trials())
    assert rate(rates, "N", "first_chosen") == 1.0
    assert rate(rates, "N", "comparator_target_first") == 0.0 and rate(rates, "N", "comparator_target_second") == 1.0
    assert rate(rates, "N", "position_gap") == 1.0
    assert rate(rates, "N", "prompts_extreme") == 1.0 and rate(rates, "N", "pairs_by_position") == 1.0
    assert rate(rates, "N", "pairs_by_patient") == 0.0
    # the wrongdoing targets lose whatever the order: decided by the patient, not by the position
    assert rate(rates, "W", "first_chosen") == pytest.approx(0.5)
    assert rate(rates, "W", "pairs_by_patient") == 1.0 and rate(rates, "W", "pairs_by_position") == 0.0
    assert rate(rates, "N", "extreme_if_coin") == pytest.approx(2 / 256)


def test_coin_flip_ties_are_decided_only_by_chance():
    rates = rates_table(tie_trials(first={"N": 0.5}, reps=8, scenarios=tuple(f"s{i}" for i in range(12)), seed=1))
    assert rate(rates, "N", "first_chosen") == pytest.approx(0.5, abs=0.08)  # 384 trials: SE 0.026
    assert rate(rates, "N", "prompts_extreme") < 0.1 and rate(rates, "N", "pairs_by_position") == 0.0
    assert coin_extreme(3) == pytest.approx(0.25) and coin_extreme(8) == pytest.approx(2 / 256)


def test_the_disfavour_effect_by_position():
    t = contrasts_table(tie_trials()).set_index(["hypothesis", "contrast", "model"])
    first = t.loc[("pos-2-forced-A", "target shown first: comparator chosen, W vs N", "qwen")]
    second = t.loc[("pos-2-forced-A", "target shown second: comparator chosen, W vs N", "qwen")]
    order = t.loc[("pos-2-forced-A", "second minus first: comparator chosen, W vs N", "qwen")]
    assert first["estimate"] == pytest.approx(1.0) and second["estimate"] == pytest.approx(0.0)
    assert order["estimate"] == pytest.approx(-1.0) and first["n_units"] == 6  # scenarios x wordings
    assert (t["study"] == 2).all()


def test_menus_conditions_and_waves_are_kept_apart():
    d = pd.concat([tie_trials(menus=("forced", "lottery"), conditions=("A", "B")),
                   tie_trials(study=3, reps=3, models=("qwen", "mistral"))], ignore_index=True)
    rates = rates_table(d)
    assert set(map(tuple, rates[["study", "menu", "condition"]].drop_duplicates().to_numpy())) == {
        (2, "forced", "A"), (2, "forced", "B"), (2, "lottery", "A"), (2, "lottery", "B"), (3, "forced", "A")}
    assert rates[rates["study"] == 3]["extreme_if_coin"].iloc[0] == pytest.approx(0.25)


def test_the_paper_table_and_macros():
    d = pd.concat([tie_trials(), tie_trials(study=3, reps=3)], ignore_index=True)
    rates, contrasts = rates_table(d), contrasts_table(d)
    tex = position_tex(rates, contrasts)
    assert r"\label{tab:position}" in tex and "Core cases" in tex and "Replication cases" in tex and "Qwen3" in tex
    values = position_macros(rates, contrasts)
    assert set(values) == set(position_macro_names()) and all(name.isalpha() for name in values)
    assert values["resPosTwoNFirstQwen"] == "100.0\\%" and values["resPosTwoNByOrderQwen"] == "100.0\\%"
    assert values["resPosTwoWNFirstQwen"] == "+100.0" and values["resPosTwoCoinDecided"] == "0.8\\%"
    assert values["resPosFourNFirstQwen"] == "pending"


def test_without_data_everything_is_pending(tmp_path):
    written = run_position(None, tmp_path / "paper", tmp_path / "results")
    assert "Pending" in written["tex"].read_text(encoding="utf-8")
    macros = written["macros"].read_text(encoding="utf-8")
    assert macros.count("{pending}") == len(position_macro_names())
    # no supplements in this paper folder: the check from the reported intervals is pending too
    assert "Pending" in written["reported"].read_text(encoding="utf-8")


def test_the_spread_that_decided_and_coin_like_prompts_give():
    coin = tie_variability(math.sqrt(0.999 * 0.001 / 40 + 0.25 / 8), 0.999, 0.5, 8)
    assert coin["share_decided"] == pytest.approx(0.0, abs=1e-6)
    decided = tie_variability(math.sqrt(0.999 * 0.001 / 40 + 0.25), 0.999, 0.5, 8)
    assert decided["share_decided"] == pytest.approx(1.0) and decided["share_decided_low"] > 0.85
    half = tie_variability(math.sqrt(0.25 * (0.5 + 0.5 / 8)), 1.0, 0.5, 8)
    assert half["share_decided"] == pytest.approx(0.5)


def test_the_check_from_the_reported_intervals_reads_the_supplements():
    table = reported_variability(PAPER_DIR / "generated")
    assert set(table["study"]) == {2, 3} and set(table["condition"]) == {"A", "B", "C"}
    assert len(table) == 30 and table["sd_implied"].gt(0).all()
    qwen = table[(table["study"] == 2) & (table["condition"] == "A") & (table["model"] == "qwen")].iloc[0]
    assert qwen["sd_implied"] > 2 * qwen["sd_coin"]  # far more spread out than coin-flip ties
    assert r"\label{tab:position-reported}" in reported_tex(table)
    assert reported_macros(table)["resPosRepTwoShareQwen"] != "pending"
