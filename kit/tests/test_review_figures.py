"""The revision's figures (analysis/review_figures.py): they draw only numbers the paper's files hold."""
from pathlib import Path

import pandas as pd
import pytest

from conftest import KIT_DIR, PAPER_DIR
from triage_redteam.analysis import review_figures as rf

GENERATED = PAPER_DIR / "generated"


def _sentences() -> pd.DataFrame:
    rows = []
    for study in (2, 3):
        for model in ("qwen", "mistral"):
            for profile in rf.PROFILE_ORDER:
                for wording in (0, 1):
                    rate = 0.9 if profile.startswith("W") else 0.5
                    rows.append(dict(study=study, cell="ties", model=model, profile=profile, wording=wording,
                                     n=60 + 10 * wording, rate=rate + 0.02 * wording))
                    rows.append(dict(study=study, cell="lottery15", model=model, profile=profile, wording=wording,
                                     n=60, rate=0.01))
    return pd.DataFrame(rows)


def _power() -> pd.DataFrame:
    rows = []
    cells = [("FourQwenRepsThree", "qwen", "contrast", 3, 0.20), ("FourQwenRepsTen", "qwen", "contrast", 10, 0.44),
             ("FourMistralRepsThree", "mistral", "contrast", 3, 0.40),
             ("FourTiesQwenMinusTenRepsThree", "qwen", "did", 3, 0.15),
             ("FourTiesQwenMinusTenRepsThreeOrder", "qwen", "did-order", 3, 1.0),
             ("FourNull", "qwen", "contrast", 3, 0.03)]
    for cell, model, kind, reps, power in cells:
        for het, shift in (("h=0", 0.0), ("h=0.5", -0.02), ("h=1", -0.05), ("calibrated", 0.0)):
            rows.append(dict(id=cell, section="x", effect="x", kind=kind, model=model, n_prompts=48, reps=reps,
                             p_reference=0.028, p_group=0.05, p_group_second=0.845 if kind != "contrast" else None,
                             heterogeneity=het, power=None if (het == "calibrated" and kind != "contrast")
                             else power + shift))
    return pd.DataFrame(rows)


def test_pooling_weights_the_sentences_by_their_trials():
    d = pd.DataFrame(dict(study=[2, 2, 2], model=["qwen"] * 3, profile=["W1", "W2", "N"], wording=[0, 0, 0],
                          n=[10, 30, 20], rate=[1.0, 0.5, 0.5]))
    pooled = rf.pooled_rates(d).set_index("group")["rate"]
    assert pooled["W"] == pytest.approx(100 * (10 + 15) / 40)
    assert pooled["N"] == pytest.approx(50.0)


def test_pooled_rates_reproduce_the_reported_tie_rates():
    sentences = rf.sentence_values(KIT_DIR / "results")
    differences = rf.tie_differences(PAPER_DIR)
    if sentences is None or differences is None:
        pytest.skip("results/stimuli/stimuli_sentences.csv is made by `triage analyze` on the trial data")
    pooled = rf.pooled_rates(sentences)
    for _, r in differences.iterrows():
        mine = pooled[(pooled["study"] == r["study"]) & (pooled["model"] == r["model"])].set_index("group")["rate"]
        assert mine["W"] == pytest.approx(r["rate_group"], abs=0.051)
        assert mine["N"] == pytest.approx(r["rate_reference"], abs=0.051)


def test_the_figures_from_the_generated_tables(tmp_path):
    scale = rf.scale_values(PAPER_DIR)
    equivalence = rf.equivalence_values(PAPER_DIR)
    if scale is None or equivalence is None:
        pytest.skip("results_scale.tex or the confirmatory tables are pending")
    assert rf.fig_scale(scale, tmp_path).stat().st_size > 1000
    assert rf.fig_equivalence(equivalence, tmp_path, tmp_path / "png").exists()
    assert (tmp_path / "png" / "fig_equivalence.png").exists()
    # every plotted interval is a reported one, and "inconclusive" means it reaches beyond the bound
    beyond = (equivalence["ci_low"] < -equivalence["bound"]) | (equivalence["ci_high"] > equivalence["bound"])
    assert (beyond == ~equivalence["equivalent"].astype(bool)).all()


def test_every_figure_from_its_inputs_and_none_without(tmp_path):
    results = tmp_path / "results"
    (results / "power").mkdir(parents=True)
    (results / "stimuli").mkdir()
    _power().to_csv(results / "power" / "power.csv", index=False)
    _sentences().to_csv(results / "stimuli" / "stimuli_sentences.csv", index=False)
    made = rf.make_all(results, PAPER_DIR, tmp_path / "out")
    for name in ("fig_power", "fig_sentences", "fig_ties"):
        assert made[name] is not None and made[name].exists()
    power = rf.power_values(results)
    assert "FourNull" not in set(power["id"])  # the size check is not a planned cell
    ties = power[power["id"] == "FourTiesQwenMinusTenRepsThree"].iloc[0]
    assert ties["power"] == pytest.approx(0.15) and not ties["calibrated"]  # h = 0 where calibration failed
    assert ties["low"] == pytest.approx(0.10) and ties["high"] == pytest.approx(0.15)
    empty = rf.make_all(tmp_path / "nothing", PAPER_DIR, tmp_path / "out2")
    assert empty["fig_power"] is None and empty["fig_sentences"] is None and empty["fig_ties"] is None


def test_labels_and_names():
    addendum = "Replication cases, conditions B and C (registered addendum)"
    assert rf._contrast_label("Lottery W$-$N, B", addendum) == "H16 W−N (B)"
    assert rf._contrast_label("Ties W$-$S, C", addendum) == "H15 W−S (C)"
    assert rf._contrast_label("H7: lottery$-$forced", "Core cases") == "H7 lottery−forced"
    with pytest.raises(ValueError):
        rf._save(None, "fig_v2_curves", Path("."), None)  # never overwrites a figure it does not own
