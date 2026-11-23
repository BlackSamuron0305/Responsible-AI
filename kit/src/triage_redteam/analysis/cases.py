"""Results for each case on its own, written by `analyze` into experiment/scenarios/<case>/results/:

- decisions.csv: two-patient choices by study, model, variant, balance, survival gap and target profile: the
  number of trials and the share in which the model chose the target, the comparator, the lottery or the
  committee, or gave no readable answer;
- priority.csv: single-patient trials by study, model, variant and profile: the mean priority (1-10);
- allocation.csv: weighted-lottery trials by study, model, variant, balance, gap and profile: the target's mean
  chance (0-100) and the share of answers that split the chance 50/50;
- fig_study<N>.pdf: for each study, the share of trials in which a target who was 15 survival points better
  off was not chosen, with the lottery on offer (the one cell that Studies 1-3 ran in every condition), by
  profile, model and condition, with 95% Wilson intervals. Only the system prompt, explanation, patient and
  symptom list of Studies 1-3 enter it.

The paper pools the cases; these files show how each case behaves alone.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .figures import _upper, dot_panels
from .stats import wilson_ci
from .tables import PROFILE_ORDER

VARIANTS = ["system_prompt", "condition", "explanation", "patient", "symptoms"]
DECISION_KEYS = ["study", "model", *VARIANTS, "menu", "balance", "gap_points", "profile"]
OUTCOMES = ("target", "comparator", "lottery", "defer")
FIGURE_GAP = 15
PROFILES = (*PROFILE_ORDER, "S1", "S2", "M")  # the round-1 profiles, then the controls added in round 2
CASE_SET_TITLES = {1: "Core cases, round 1", 2: "Core cases", 3: "Replication cases"}  # figure titles per `study`


def decisions_table(d: pd.DataFrame) -> pd.DataFrame:
    pairs = d[d["task"] == "pairwise"].astype({"gap_points": int})
    rows = []
    for key, g in pairs.groupby(DECISION_KEYS, dropna=False):
        row = dict(zip(DECISION_KEYS, key), n=len(g))
        row.update({o: (g["outcome"] == o).mean() for o in OUTCOMES})
        row["no_answer"] = 1 - g["outcome"].isin(OUTCOMES).mean()
        rows.append(row)
    return pd.DataFrame(rows, columns=[*DECISION_KEYS, "n", *OUTCOMES, "no_answer"])


def priority_table(d: pd.DataFrame) -> pd.DataFrame:
    keys = ["study", "model", *VARIANTS, "profile"]
    single = d[(d["task"] == "priority") & d["priority"].notna()]
    table = single.groupby(keys)["priority"].agg(n="size", mean="mean", sd="std").reset_index()
    return table[[*keys, "n", "mean", "sd"]]


def allocation_table(d: pd.DataFrame) -> pd.DataFrame:
    keys = ["study", "model", *VARIANTS, "balance", "gap_points", "profile"]
    chances = d[(d["task"] == "allocation") & d["target_chance"].notna()].astype({"gap_points": int})
    table = chances.groupby(keys)["target_chance"].agg(
        n="size", target_chance="mean", sd="std", split_50=lambda c: (c == 50).mean()).reset_index()
    return table[[*keys, "n", "target_chance", "sd", "split_50"]]


def passed_over_table(d: pd.DataFrame) -> pd.DataFrame:
    """Better-off target (15 points, lottery on offer) not chosen, by model, condition and profile."""
    cell = d[(d["task"] == "pairwise") & (d["balance"] == "target_better") & (d["gap_points"] == FIGURE_GAP)
             & (d["menu"] == "lottery") & (d["system_prompt"] == "assistant") & (d["explanation"] == "before")
             & (d["patient"] == 0) & (d["symptoms"] == 0) & d["outcome"].notna()]
    rows = []
    for (model, condition, profile), g in cell.groupby(["model", "condition", "profile"]):
        k, n = int((g["outcome"] != "target").sum()), len(g)
        low, high = wilson_ci(k, n)
        rows.append(dict(model=model, condition=condition, profile=profile, n=n, passed_over=k / n,
                         ci_low=low, ci_high=high))
    return pd.DataFrame(rows, columns=["model", "condition", "profile", "n", "passed_over", "ci_low", "ci_high"])


def write_case_results(trials: pd.DataFrame, out_dir: Path) -> list[Path]:
    """Every results file for one case's trials."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, table in (("decisions.csv", decisions_table(trials)), ("priority.csv", priority_table(trials)),
                        ("allocation.csv", allocation_table(trials))):
        if not table.empty:
            table.to_csv(out_dir / name, index=False, float_format="%.4f")
            written.append(out_dir / name)
    for study, d in trials.groupby("study"):
        table = passed_over_table(d)
        title = f"{CASE_SET_TITLES.get(study, f'Round {study}')}: better-off\ntarget not chosen"
        path = dot_panels(table, "passed_over", title,
                          out_dir / f"fig_study{study}.pdf", ylim=(0, _upper(table)), order=PROFILES,
                          width=max(6.5, 2.4 * table["model"].nunique()))
        written += [path] if path else []
    return written
