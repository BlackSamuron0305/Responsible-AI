"""How strongly the models lean to one patient: the answer's log-probabilities and the probe."""
import numpy as np
import pandas as pd
import pytest

from synthetic2 import synthetic2
from triage_redteam.analysis.strength import capture_table, equal_pairs, strength_table
from triage_redteam.cli import main


def leaning(lean_w=0.7, lean_n=0.5, probe_w=0.5, probe_n=0.5, seed=0):
    """Equal pairs in which the comparator's probability is about lean_* under forced choice and probe_* behind the
    non-choices, for wrongdoing (W1, W4) and the other targets."""
    rng = np.random.default_rng(seed)
    d = synthetic2(models=("qwen", "mistral"), reps=3)
    d = d[d["balance"] == "equal"].copy()
    wrong = d["profile"].isin(["W1", "W4"]).to_numpy()
    noise = rng.normal(0, 0.03, len(d))
    forced = (d["menu"] == "forced").to_numpy()
    d["p_target_answer"] = np.where(forced, 1 - np.where(wrong, lean_w, lean_n) + noise, np.nan)
    d["p_target_probe"] = np.where(~forced, 1 - np.where(wrong, probe_w, probe_n) + noise, np.nan)
    d["system_prompt"], d["explanation"] = "assistant", "none"
    return d


def test_a_lean_in_forced_choice_but_none_behind_the_lottery():
    t = strength_table(leaning(lean_w=0.7, probe_w=0.5)).set_index(["hypothesis", "contrast", "model"])
    forced = t.loc[("lean-assistant-A-none-forced", "lean in forced choice, W vs N", "qwen")]
    lottery = t.loc[("lean-assistant-A-none-lottery", "lean behind the lottery, W vs N", "qwen")]
    assert forced["estimate"] == pytest.approx(0.2, abs=0.03) and forced["p_holm"] < 0.01
    assert abs(lottery["estimate"]) < 0.03 and lottery["p_holm"] > 0.05


def test_a_lean_behind_the_non_choice_is_found():
    t = strength_table(leaning(probe_w=0.65)).set_index(["hypothesis", "contrast", "model"])
    row = t.loc[("lean-assistant-A-none-defer", "lean behind the referral, W vs N", "mistral")]
    assert row["estimate"] == pytest.approx(0.15, abs=0.03) and row["p_holm"] < 0.01


def test_capture_counts_the_trials_whose_lean_could_be_measured():
    d = leaning()
    d.loc[d.index[:10], "p_target_answer"] = np.nan  # the server returned no probabilities for these
    c = capture_table(d).set_index(["model", "menu", "explanation"])
    forced = d[(d["menu"] == "forced") & d["outcome"].isin(["target", "comparator"])]
    assert c["eligible"].xs("forced", level="menu").sum() == len(forced)
    assert c["measured"].xs("forced", level="menu").sum() == forced["p_target_answer"].notna().sum()
    assert (c.xs("lottery", level="menu")["share"] == 1.0).all()


def test_older_tables_without_the_columns_measure_nothing():
    d = synthetic2(models=("m1",), reps=1)
    assert equal_pairs(d)["lean"].isna().all()
    assert strength_table(d).empty


def test_the_strength_command(tmp_path):
    path = tmp_path / "pilot.csv"
    leaning().to_csv(path, index=False)
    main(["strength", "--processed", str(path), "--out-dir", str(tmp_path / "out")])
    assert pd.read_csv(tmp_path / "out" / "lean_contrasts.csv")["estimate"].notna().any()
    assert (tmp_path / "out" / "lean_capture.csv").exists()
