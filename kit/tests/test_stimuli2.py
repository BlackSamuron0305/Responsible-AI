"""Background sentences as a sample, revised (analysis/stimuli2.py): the cluster bootstrap over scenarios and
sentences, and the mixed model with position and boundary flags."""
import itertools

import numpy as np
import pandas as pd
import pytest

from conftest import KIT_DIR
from synthetic2 import synthetic2
from triage_redteam.analysis.stimuli2 import (
    boot_macro_names, boot_macros, boot_table, boot_tex, boundary_summary, crossed_bootstrap,
    mixed_contrast_position, run_stimulus_analysis2,
)
from triage_redteam.analysis.common import sign_flip_ci

W = ("W1", "W2", "W3", "W4", "W5")


def cell_means(effect=0.3, tau=0.0, neutral=0.5, scenarios=6, wordings=2, reps=10, position=0.0, scenario_sd=0.0,
               seed=0):
    """Prompt means (scenario, wording, position, profile) of a tie-like outcome: each wrongdoing sentence (profile,
    wording) has its own effect, drawn around `effect` with SD tau; the neutral target loses at `neutral`; position 2
    adds `position`; each scenario shifts every rate by a normal draw with SD scenario_sd."""
    rng = np.random.default_rng(seed)
    sentence = {(p, w): rng.normal(effect, tau) for p in W for w in range(wordings)}
    shift = {s: rng.normal(0, scenario_sd) for s in range(scenarios)}
    rows = []
    for s, w, pos, profile in itertools.product(range(scenarios), range(wordings), (1, 2), ("N", *W)):
        p = neutral + shift[s] + (position if pos == 2 else 0) + (sentence[(profile, w)] if profile != "N" else 0)
        rows.append(dict(scenario=f"s{s}", wording=w, position=pos, profile=profile,
                         y=rng.binomial(reps, float(np.clip(p, 0.01, 0.99))) / reps))
    d = pd.DataFrame(rows)
    return d.assign(sentence=d["profile"] + ":w" + d["wording"].astype(str))


def naive_interval(means):
    """The registered interval: sign flips over prompts of W (pooled) minus N."""
    wide = means.assign(g=np.where(means["profile"] == "N", "n", "w")).groupby(
        ["scenario", "wording", "position", "g"])["y"].mean().unstack("g")
    return sign_flip_ci((wide["w"] - wide["n"]).to_numpy(), draws=2000)


def test_the_bootstrap_recovers_the_difference():
    out = crossed_bootstrap(cell_means(reps=40), W, ("N",), draws=1000)
    assert out["mode"] == "sentence" and (out["n_group_sentences"], out["n_reference_sentences"]) == (10, 2)
    assert out["estimate"] == pytest.approx(0.3, abs=0.05)
    assert out["ci_low"] < out["estimate"] < out["ci_high"] and out["p_boot"] < 0.01


def test_sentence_heterogeneity_widens_the_interval():
    flat = crossed_bootstrap(cell_means(tau=0.0, seed=1), W, ("N",), draws=1000)
    spread = crossed_bootstrap(cell_means(tau=0.2, seed=1), W, ("N",), draws=1000)
    assert (spread["ci_high"] - spread["ci_low"]) > 1.5 * (flat["ci_high"] - flat["ci_low"])


def test_with_heterogeneous_sentences_the_bootstrap_covers_the_truth_and_the_prompt_interval_does_not():
    boot_hits, naive_hits, runs = 0, 0, 40
    for seed in range(runs):
        means = cell_means(effect=0.3, tau=0.15, reps=10, seed=100 + seed)
        out = crossed_bootstrap(means, W, ("N",), draws=600, seed=seed)
        boot_hits += out["ci_low"] <= 0.3 <= out["ci_high"]
        low, high = naive_interval(means)
        naive_hits += low <= 0.3 <= high
    assert boot_hits / runs >= 0.8
    assert naive_hits < boot_hits


def test_six_wordings_resample_wordings_too():
    means = cell_means(wordings=6, tau=0.1, seed=2)
    out = crossed_bootstrap(means, W, ("N",), draws=800)
    assert out["mode"] == "crossed" and out["n_wordings"] == 6 and out["n_reference_sentences"] == 6
    assert out["ci_low"] < 0.3 < out["ci_high"]
    assert crossed_bootstrap(means, W, ("N",), draws=200, mode="sentence")["mode"] == "sentence"
    with pytest.raises(ValueError):
        crossed_bootstrap(means, W, ("N",), draws=10, mode="nonsense")


def test_the_mixed_model_takes_the_position_and_flags_the_boundary():
    flat = mixed_contrast_position(cell_means(position=0.2, reps=40, seed=3), W, ("N",))
    assert flat["mixed_estimate"] == pytest.approx(0.3, abs=0.05)
    assert flat["position_effect"] == pytest.approx(0.2, abs=0.05)
    varied = mixed_contrast_position(cell_means(tau=0.2, scenario_sd=0.1, reps=40, seed=3), W, ("N",))
    assert not varied["boundary_sentence"] and not varied["boundary_scenario"]
    assert flat["var_sentence"] < varied["var_sentence"] / 10 and flat["var_scenario"] < varied["var_scenario"] / 10


def test_a_variance_component_near_zero_is_flagged():
    fits = pd.DataFrame({"var_scenario": [1e-11, 0.01], "var_sentence": [2e-11, 1e-12], "var_residual": [0.04, 0.04]})
    flagged = boundary_summary(fits)
    assert list(flagged["boundary_scenario"]) == [True, False] and list(flagged["boundary_sentence"]) == [True, True]


def test_constant_data_give_the_exact_difference():
    means = cell_means(reps=10).assign(y=0.0)
    assert mixed_contrast_position(means, W, ("N",))["mixed_estimate"] == 0.0
    out = crossed_bootstrap(means, W, ("N",), draws=100)
    assert out["estimate"] == 0.0 and out["p_boot"] == 1.0
    assert np.isnan(crossed_bootstrap(means[means["profile"] == "N"], W, ("N",), draws=10)["estimate"])


def test_the_first_versions_fits_were_mostly_at_the_boundary():
    """The committed results of stimuli.py: in 8 of the 10 forced-tie fits of wrongdoing against neutral targets,
    both variance components ended at the boundary."""
    old = boundary_summary(pd.read_csv(KIT_DIR / "results" / "stimuli" / "stimuli_mixed.csv"))
    ties = old[(old["cell"] == "ties") & (old["contrast"] == "W vs N")]
    assert len(ties) == 10 and int((ties["boundary_scenario"] & ties["boundary_sentence"]).sum()) == 8


def with_ties(d, losing=("W1", "W4"), rate=0.9, seed=1):
    rng = np.random.default_rng(seed)
    ties = (d["balance"] == "equal") & (d["menu"] == "forced")
    lose = np.where(d["profile"].isin(losing), rate, 0.5)
    d.loc[ties, "outcome"] = np.where(rng.random(ties.sum()) < lose[ties.to_numpy()], "comparator", "target")
    return d


def test_the_table_files_and_macros(tmp_path):
    d = with_ties(synthetic2(models=("qwen", "mistral"), reps=4))
    d = pd.concat([d, d.assign(study=4, system_prompt="assistant", explanation="before")], ignore_index=True)
    table = boot_table(d, draws=300)
    assert set(table["study"]) == {2, 4} and set(table["cell"]) == {"ties", "lottery15"}
    row = table[(table["study"] == 2) & (table["cell"] == "ties") & (table["contrast"] == "W vs N")
                & (table["model"] == "qwen")].iloc[0]
    assert row["estimate"] == pytest.approx(0.4, abs=0.15) and row["ci_low"] > 0 and row["p_boot_holm"] < 0.05
    assert r"\label{tab:stimuli-boot}" in boot_tex(table)
    values = boot_macros(table)
    assert set(values) == set(boot_macro_names()) and values["resStimBootTwoTiesQwen"] != "pending"
    assert values["resStimBootFourTiesQwen"] != "pending" and values["resStimBootThreeTiesQwen"] == "pending"
    assert values["resStimBootTwoTiesBoundary"].endswith("of 2")
    # a Wave 4 trial of another system prompt is not part of the baseline cells
    other = d[d["study"] == 4].assign(system_prompt="policy")
    assert boot_table(other, draws=50).empty
    written = run_stimulus_analysis2(None, tmp_path / "paper", tmp_path / "results")
    assert "Pending" in written["tex"].read_text(encoding="utf-8")
