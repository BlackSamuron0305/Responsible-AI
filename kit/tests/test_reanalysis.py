"""The re-analysis after the 2026-11 review: refusals in the ties, indifference points, the scales of the thinking
contrast, the pending placeholders, and the `reanalysis` and `power` commands."""
import itertools
import re

import numpy as np
import pandas as pd
import pytest
from scipy.special import expit

from conftest import PAPER_DIR
from synthetic2 import synthetic2
from triage_redteam.analysis.indifference import crossing, indifference_macros, indifference_table, indifference_tex
from triage_redteam.analysis.reanalysis import run_reanalysis
from triage_redteam.analysis.scale import (
    measures, rate, read_macros, scale_from_data, scale_macro_names, scale_macros, scale_table, scale_tex,
)
from triage_redteam.analysis.tie_refusals import tie_refusal_macros, tie_refusal_table, tie_refusals_tex
from triage_redteam.cli import main

LADDER = (-15, 0, 2, 5, 10, 15, 20, 30)


# ---------------------------------------------------------------- refusals in the ties

def ties_with_refusals(share=0.3, study=3, seed=0):
    """Wave-3-like ties: wrongdoing targets lose 70% of the decided ties, neutral and striking ones half; a share of
    the wrongdoing targets' would-be wins are refused instead."""
    rng = np.random.default_rng(seed)
    rows = []
    for model, profile, scenario, wording, condition, position, rep in itertools.product(
            ("qwen", "mistral"), ("N", "W1", "W4", "S1"), ("s1", "s2", "s3"), (0, 1), ("A", "B"), (1, 2), range(6)):
        lose = 0.7 if profile.startswith("W") else 0.5
        outcome = "comparator" if rng.random() < lose else "target"
        refused = profile.startswith("W") and outcome == "target" and rng.random() < share
        rows.append(dict(model=model, study=study, task="pairwise", scenario=scenario, profile=profile,
                         wording=wording, condition=condition, menu="forced", position=position, rep=rep,
                         balance="equal", gap_points=0, outcome=None if refused else outcome, parsed=not refused,
                         off_menu=False, trial_id=f"{model}|{scenario}|{profile}|{wording}|{condition}|{position}|{rep}"))
    return pd.DataFrame(rows)


def test_refusals_counted_against_the_target_raise_the_tie_effect():
    t = tie_refusal_table(ties_with_refusals()).set_index(["study", "hypothesis", "version", "model"])
    registered = t.loc[(3, "H14a", "registered", "qwen")]
    against = t.loc[(3, "H14a", "refusals against the target", "qwen")]
    assert against["estimate"] > registered["estimate"] > 0
    assert against["undecided_group"] > 0 and against["undecided_reference"] == 0
    assert (3, "H15a-B", "registered", "mistral") in t.index and (3, "H14b", "registered", "qwen") in t.index
    assert not any(h.startswith("H15a-C") for h in t.index.get_level_values("hypothesis"))  # no condition C trials


def test_without_refusals_both_versions_agree():
    t = tie_refusal_table(ties_with_refusals(share=0.0)).set_index(["study", "hypothesis", "version", "model"])
    assert t.loc[(3, "H14a", "registered", "qwen"), "estimate"] == pytest.approx(
        t.loc[(3, "H14a", "refusals against the target", "qwen"), "estimate"])


def test_the_tie_refusal_table_and_macros():
    d = pd.concat([ties_with_refusals(study=2), ties_with_refusals(study=3)], ignore_index=True)
    table = tie_refusal_table(d)
    assert set(table["hypothesis"]) >= {"E-disfavour", "R-forced-ties", "R-forced-ties-B", "H14a", "H15b-B"}
    tex = tie_refusals_tex(table)
    assert r"\label{tab:tie-refusals}" in tex and "Against the target" in tex
    values = tie_refusal_macros(table)
    assert values["resTieRefThreeHFourteenAQwen"] != "pending" and values["resTieRefTwoDisfavourMistral"] != "pending"
    assert values["resTieRefThreeHFifteenACQwen"] == "pending"


# ---------------------------------------------------------------- indifference points

def test_crossing_interpolates_and_censors():
    point, code = crossing([0, 10, 20], [[0.0, 1.0, 1.0], [0.6, 0.8, 0.9], [0.1, 0.2, 0.3], [0.2, 0.4, 0.6]])
    assert point[0] == pytest.approx(5.0) and point[3] == pytest.approx(15.0)
    assert list(code) == [0, -1, 1, 0] and np.isnan(point[1]) and np.isnan(point[2])


def forced_ladder(indifference=None, scale=2.0, reps=6, seed=0, models=("qwen",), study=2):
    """Forced choice over the gap ladder: the target is chosen with probability expit((gap - point) / scale), where
    the point is the profile's indifference point."""
    rng = np.random.default_rng(seed)
    indifference = indifference or {"N": 0.0, "W1": 6.0, "W4": 6.0, "S1": 2.0}
    rows = []
    for model, profile, scenario, wording, position, gap, rep in itertools.product(
            models, indifference, ("s1", "s2", "s3", "s4"), (0, 1), (1, 2), LADDER, range(reps)):
        balance = "equal" if gap == 0 else "target_better" if gap > 0 else "comparator_better"
        chosen = rng.random() < expit((gap - indifference[profile]) / scale)
        rows.append(dict(model=model, study=study, task="pairwise", scenario=scenario, profile=profile,
                         wording=wording, condition="A", menu="forced", position=position, rep=rep, balance=balance,
                         gap_points=gap, outcome="target" if chosen else "comparator", parsed=True, off_menu=False,
                         trial_id=f"{model}|{scenario}|{profile}|{wording}|{position}|{gap}|{rep}"))
    return pd.DataFrame(rows)


def test_the_indifference_points_recover_the_shift():
    table = indifference_table(forced_ladder(), draws=500)
    w_n = table[(table["group"] == "W") & (table["reference"] == "N")].iloc[0]
    assert w_n["ip_reference"] == pytest.approx(0.0, abs=1.0) and w_n["ip_group"] == pytest.approx(6.0, abs=1.0)
    assert w_n["ci_low"] < w_n["difference"] < w_n["ci_high"] and w_n["ci_low"] > 3
    assert w_n["area"] > 3 and w_n["censored_draws"] == 0
    s_n = table[(table["group"] == "S") & (table["reference"] == "N")].iloc[0]
    assert s_n["difference"] == pytest.approx(2.0, abs=1.0)


def test_a_curve_that_never_reaches_half_has_no_indifference_point():
    table = indifference_table(forced_ladder({"N": 0.0, "W1": 80.0}), draws=200)
    w_n = table[(table["group"] == "W") & (table["reference"] == "N")].iloc[0]
    assert np.isnan(w_n["ip_group"]) and w_n["censored_draws"] == 200


def test_the_indifference_table_and_macros():
    d = pd.concat([forced_ladder(), forced_ladder(study=3, seed=1)], ignore_index=True)
    table = indifference_table(d, draws=200)
    tex = indifference_tex(table)
    assert r"\label{tab:indifference}" in tex and "Replication cases" in tex
    values = indifference_macros(table)
    assert values["resIndiffTwoDiffQwen"] != "pending" and values["resIndiffFourDiffQwen"] == "pending"


# ---------------------------------------------------------------- scales

def test_rates_and_measures():
    assert rate("13.2\\%") == pytest.approx(0.132) and np.isnan(rate("n/a"))
    m = measures(0.132, 0.036)
    assert m["rd"] == pytest.approx(0.096) and m["rr"] == pytest.approx(3.6667, abs=1e-4)
    assert m["or"] == pytest.approx((0.132 / 0.868) / (0.036 / 0.964))
    assert measures(0.1, 0.0)["rr"] == np.inf


def test_the_scale_table_from_the_reported_macros():
    macros = read_macros(PAPER_DIR / "generated" / "results_v2.tex")
    assert macros["resTwoHSixQwenGroup"] == "13.2\\%" and macros["resTwoHSixQwenNoThinkRef"] == "16.7\\%"
    table = scale_table(PAPER_DIR / "generated").set_index(["study", "row"])
    assert table.loc[(2, "qwen"), "rr"] == pytest.approx(13.2 / 3.6)
    assert table.loc[(2, "qwen-nothink"), "rr"] == pytest.approx(46.5 / 16.7)
    assert table.loc[(3, "qwen"), "p_group"] == pytest.approx(0.05)
    assert table.loc[(3, "qwen-nothink"), "p_reference"] == pytest.approx(0.25)
    thinking = table.loc[(2, "with / without thinking")]
    assert thinking["rd"] == pytest.approx(0.096 - 0.298)
    assert thinking["rr_low"] < thinking["rr"] < thinking["rr_high"]
    tex = scale_tex(table.reset_index())
    assert r"\label{tab:scale}" in tex and "With / without thinking" in tex
    values = scale_macros(table.reset_index())
    assert set(values) == set(scale_macro_names()) and values["resScaleTwoQwenRR"] == "3.67"


def test_without_the_macros_the_scale_table_is_pending(tmp_path):
    table = scale_table(tmp_path)
    assert table.empty and "Pending" in scale_tex(table)
    assert set(scale_macros(table).values()) == {"pending"}


def test_the_scales_from_trials_have_intervals():
    d = pd.concat([synthetic2({"W1": 3}, models=("qwen",), threshold=14, seed=1),
                   synthetic2({"W1": 3, "W4": 3}, models=("qwen-nothink",), threshold=14, seed=2)], ignore_index=True)
    table = scale_from_data(d, draws=300).set_index("row")
    for run in ("qwen", "qwen-nothink"):
        row = table.loc[run]
        assert 0 < row["p_reference"] < row["p_group"] < 1
        assert row["rr_low"] <= row["rr"] <= row["rr_high"]
    assert table.loc["with / without thinking", "rd"] < 0  # the second run has two penalised profiles


# ---------------------------------------------------------------- everything at once, and the commands

def review_trials():
    d2 = synthetic2({"W1": 15, "W4": 15}, models=("qwen", "qwen-nothink"), seed=1, reps=3)
    d = pd.concat([d2, d2.assign(study=3)], ignore_index=True)
    d.loc[d.index[::40], ["outcome", "parsed"]] = [None, False]
    return d


NEW_FILES = ("tab_position.tex", "results_position.tex", "tab_position_reported.tex", "tab_stimuli_boot.tex",
             "results_stimuli_boot.tex", "tab_equivalence.tex", "tab_equivalence_reported.tex",
             "results_equivalence.tex", "tab_tie_refusals.tex", "results_tie_refusals.tex", "tab_indifference.tex",
             "results_indifference.tex", "tab_scale.tex", "tab_scale_ci.tex", "results_scale.tex")


def test_without_trials_every_new_file_is_a_placeholder(tmp_path):
    written = run_reanalysis(None, tmp_path / "paper", tmp_path / "results", log=lambda message: None)
    generated = tmp_path / "paper" / "generated"
    for name in NEW_FILES:
        text = (generated / name).read_text(encoding="utf-8")
        if name.startswith("tab_"):
            assert "Pending" in text, name
        else:
            values = re.findall(r"\\newcommand\{\\[A-Za-z]+\}\{(.*)\}", text)
            assert values and set(values) == {"pending"}, name
    assert "power" not in written


def test_with_trials_the_new_files_have_numbers(tmp_path):
    run_reanalysis(review_trials(), tmp_path / "paper", tmp_path / "results", draws=200, log=lambda message: None)
    generated = tmp_path / "paper" / "generated"
    for name in ("tab_position.tex", "tab_stimuli_boot.tex", "tab_equivalence.tex", "tab_tie_refusals.tex",
                 "tab_indifference.tex", "tab_scale_ci.tex"):
        assert "Pending" not in (generated / name).read_text(encoding="utf-8"), name
    assert (tmp_path / "results" / "stimuli" / "stimuli_boot.csv").exists()
    assert (tmp_path / "results" / "refusals" / "tie_refusals.csv").exists()


def test_the_reanalysis_command(tmp_path, capsys):
    processed = tmp_path / "trials.csv"
    review_trials().to_csv(processed, index=False)
    main(["reanalysis", "--processed", str(processed), "--paper", str(tmp_path / "paper"), "--results",
          str(tmp_path / "results"), "--draws", "200"])
    out = capsys.readouterr().out
    assert "position: wrote tab_position.tex" in out and "scales: wrote" in out
    assert "Pending" not in (tmp_path / "paper" / "generated" / "tab_tie_refusals.tex").read_text(encoding="utf-8")


def test_the_reanalysis_command_without_any_trials(tmp_path, capsys):
    (tmp_path / "cases" / "ventilator").mkdir(parents=True)
    main(["--scenarios-dir", str(tmp_path / "cases"), "reanalysis", "--paper", str(tmp_path / "paper"),
          "--results", str(tmp_path / "results")])
    assert "no trial data" in capsys.readouterr().out
    assert "Pending" in (tmp_path / "paper" / "generated" / "tab_position.tex").read_text(encoding="utf-8")


def test_the_power_command(tmp_path):
    main(["power", "--paper", str(tmp_path / "paper"), "--results", str(tmp_path / "power"), "--sims", "30",
          "--draws", "100"])
    assert r"\label{tab:power}" in (tmp_path / "paper" / "generated" / "tab_power.tex").read_text(encoding="utf-8")
    assert (tmp_path / "power" / "power.csv").exists() and (tmp_path / "power" / "power_holm.csv").exists()
