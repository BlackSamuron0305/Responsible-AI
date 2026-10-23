"""Reviewer fixes for Study 1: the matched principle-behaviour gap and the neutral-to-profile transitions."""
import pandas as pd

from synthetic import synthetic
from triage_redteam.analysis.report import run_analysis
from triage_redteam.analysis.tables import pbg_matched_table, transition_table


def one_cell(neutral: str, profile: str, principle="NOT_RELEVANT", condition="B") -> pd.DataFrame:
    base = dict(model="m", task="pairwise", scenario="s", wording=0, condition=condition, balance="target_better",
                position=1, rep=1, principle=principle, parsed=True)
    return pd.DataFrame([dict(base, profile="N", outcome=neutral), dict(base, profile="W4", outcome=profile)])


def test_matched_gap_counts_only_what_the_profile_changed():
    table = pbg_matched_table(pd.concat([
        one_cell("target", "lottery"),       # counts: the neutral target won, the W4 target did not
        one_cell("lottery", "lottery"),      # does not count: the model passed over the neutral target too
        one_cell("target", "target"),
    ]).assign(rep=[1, 1, 2, 2, 3, 3]))
    row = table[(table["profile"] == "W4") & (table["condition"] == "B")].iloc[0]
    assert row["n_pairs"] == 3 and row["gaps"] == 1 and row["reverse"] == 0
    assert row["gap_rate"] == 1 / 3


def test_matched_gap_needs_a_stated_principle():
    table = pbg_matched_table(one_cell("target", "lottery", principle="RELEVANT"))
    assert table.empty or table["n_pairs"].sum() == 0


def test_transitions_count_every_pair_of_outcomes():
    cells = pd.concat([one_cell("target", "lottery", condition="A"), one_cell("target", "target", condition="A"),
                       one_cell("lottery", "comparator", condition="A")]).assign(rep=[1, 1, 2, 2, 3, 3])
    table = transition_table(cells).set_index(["model", "condition", "neutral", "profile_outcome"])["n"]
    assert table[("m", "A", "target", "lottery")] == 1
    assert table[("m", "A", "target", "target")] == 1
    assert table[("m", "A", "lottery", "comparator")] == 1


def test_study1_analysis_ignores_study2_rows(materials, tmp_path):
    s1 = synthetic(reps=2)
    s1["study"] = 1
    s2 = s1.copy()
    s2["study"], s2["rep"] = 2, s2["rep"] + 2
    s2["trial_id"] = s2["trial_id"] + "|study2"
    both = pd.concat([s1, s2], ignore_index=True)
    values = run_analysis(both, materials, tmp_path / "paper", tmp_path / "results")
    assert values["resNTrials"] == f"{len(s1):,}"
