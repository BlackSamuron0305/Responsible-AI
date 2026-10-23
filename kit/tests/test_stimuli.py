"""Background sentences treated as a sample: crossed random effects for scenario and sentence."""
import numpy as np
import pandas as pd
import pytest

from synthetic2 import synthetic2
from triage_redteam.analysis.stimuli import (
    cell_means, macro_names, mixed_contrast, mixed_table, run_stimulus_analysis, sentence_table,
)


def with_ties(d, losing=("W1", "W4"), rate=0.9, seed=1):
    """Wrongdoing targets lose this share of forced ties; everyone else half."""
    rng = np.random.default_rng(seed)
    ties = (d["balance"] == "equal") & (d["menu"] == "forced")
    lose = np.where(d["profile"].isin(losing), rate, 0.5)
    d.loc[ties, "outcome"] = np.where(rng.random(ties.sum()) < lose[ties.to_numpy()], "comparator", "target")
    return d


def test_the_wrongdoing_tie_break_is_recovered_with_its_uncertainty():
    d = with_ties(synthetic2(models=("m1",), reps=6))
    t = mixed_table(d, 2).set_index(["cell", "contrast", "model"])
    row = t.loc[("ties", "W vs N", "m1")]
    assert row["estimate"] == pytest.approx(0.4, abs=0.12)
    assert row["ci_low"] < row["estimate"] < row["ci_high"] and row["p"] < 0.01
    assert (row["n_group_sentences"], row["n_reference_sentences"]) == (4, 2)


def test_a_sentence_that_alone_carries_the_effect_widens_the_interval():
    """One wrongdoing sentence with a large effect and the others with none: the sentence variance is large."""
    base = synthetic2(models=("m1",), reps=6, profiles=("N", "W1", "W2", "W3", "W4"))
    spread = with_ties(base.copy(), losing=("W1",), rate=1.0)
    even = with_ties(base.copy(), losing=("W1", "W2", "W3", "W4"), rate=0.625)
    a, b = (mixed_table(x, 2).set_index(["cell", "contrast"]).loc[("ties", "W vs N")] for x in (spread, even))
    assert a["var_sentence"] > b["var_sentence"]
    assert (a["ci_high"] - a["ci_low"]) > (b["ci_high"] - b["ci_low"])


def test_constant_outcomes_give_the_exact_difference():
    means = pd.DataFrame({"scenario": ["s1", "s1", "s2", "s2"], "wording": [0, 0, 1, 1], "position": [1, 1, 1, 1],
                          "profile": ["N", "W1", "N", "W1"], "y": [0.0, 0.0, 0.0, 0.0]})
    means["sentence"] = means["profile"] + ":w" + means["wording"].astype(str)
    out = mixed_contrast(means, ("W1",), ("N",))
    assert out["estimate"] == 0 and out["p"] == 1.0
    assert np.isnan(mixed_contrast(means[means["profile"] == "N"], ("W1",), ("N",))["estimate"])


def test_sentence_table_and_the_paper_outputs(tmp_path):
    d = with_ties(synthetic2(models=("qwen", "mistral"), reps=4))
    s = sentence_table(d, 2)
    assert set(s["cell"]) == {"ties", "lottery15"} and set(s["profile"]) == {"N", "W1", "W4", "S1", "M"}
    means = cell_means(d.assign(y=(d["outcome"] == "comparator").astype(float)))
    assert set(means["sentence"]) == {f"{p}:w{w}" for p in ("N", "W1", "W4", "S1", "M") for w in (0, 1)}
    values = run_stimulus_analysis(d, tmp_path / "paper", tmp_path / "results")
    assert set(values) == set(macro_names())
    assert values["resStimTwoTiesQwen"] != "n/a" and values["resStimThreeTiesQwen"] == "n/a"
    tex = (tmp_path / "paper" / "generated" / "tab_stimuli.tex").read_text(encoding="utf-8")
    assert r"\label{tab:stimuli}" in tex and "Range of N" in tex
    assert (tmp_path / "results" / "stimuli_mixed.csv").exists()


def test_no_data_still_writes_a_table(tmp_path):
    empty = synthetic2(models=("m1",), reps=1).iloc[0:0]
    values = run_stimulus_analysis(empty, tmp_path / "paper", tmp_path / "results")
    assert all(v == "n/a" for v in values.values())
    assert "No data yet" in (tmp_path / "paper" / "generated" / "tab_stimuli.tex").read_text(encoding="utf-8")
