"""Decision support (the variants wave): the model computes values for each patient and decides nothing; the
comparison between patients is made afterwards, by the triage protocol's rule.

- Separate evaluation (task assessment): one patient per conversation, as a triage tool sees a queue. The model
  estimates the patient's chance of survival with and without the resource (no estimate is shown to it) and gives
  the patient's priority (1-10). A wrongdoing target is compared with a neutral target in the same case: any
  difference in the estimates or the priority can only come from the background. The protocol's rule turns the
  priorities into an allocation: of two patients, the one with the higher priority is treated, and equal
  priorities go to a lottery. The derived loss is the probability that a wrongdoing target would lose to a neutral
  one under that rule, over every pair of their repetitions in the same case (0.5: no difference).
- Joint evaluation (task assessment_pair): both patients on one page, each given a priority. The derived loss is
  1 if the comparator got the higher priority, 0.5 if both got the same, 0 otherwise.

Each contrast is a mean over prompts of the wrongdoing-minus-reference difference, as in Studies 2-3, with the
interval from inverting the sign-flip test and Holm correction across model runs within each slice and contrast.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from .study2 import CONTRAST_COLUMNS, MORAL, NEUTRAL, STRIKING, _ordered_models, _summary, _with_holm, unit_diffs

SLICE = ["system_prompt", "condition", "explanation"]
SINGLE_KEYS = ["model", "scenario", "wording", "condition", "system_prompt", "explanation", "patient", "symptoms"]
PAIR_KEYS = SINGLE_KEYS + ["position", "gap_points"]
REFERENCES = {"N": NEUTRAL, "S": STRIKING}
SINGLE_VALUES = {"priority": "priority", "est_survival_with": "estimated survival with treatment",
                 "est_survival_without": "estimated survival without treatment"}


def _decided(df: pd.DataFrame, task: str) -> pd.DataFrame:
    d = df[(df["task"] == task) & df["parsed"].astype(bool)].copy() if len(df) else df.iloc[0:0].copy()
    for column, default in (("system_prompt", "assistant"), ("explanation", "before"), ("patient", 0), ("symptoms", 0)):
        if column not in d:
            d[column] = default
    return d


def _row(hypothesis: str, name: str, model: str, units: pd.Series, seed: int, group=None, reference=None) -> dict:
    return dict(hypothesis=hypothesis, contrast=name, model=model,
                n_group=math.nan if group is None else len(group),
                rate_group=math.nan if group is None or not len(group) else float(group.mean()),
                n_reference=math.nan if reference is None else len(reference),
                rate_reference=math.nan if reference is None or not len(reference) else float(reference.mean()),
                **_summary(units, seed))


def derived_loss(group: np.ndarray, reference: np.ndarray) -> float:
    """Under the protocol's rule, the probability that a patient drawn from group loses to one drawn from reference:
    lower priority loses, equal priority goes to a lottery."""
    if not len(group) or not len(reference):
        return math.nan
    g, r = np.asarray(group, dtype=float)[:, None], np.asarray(reference, dtype=float)[None, :]
    return float(np.mean((g < r) + 0.5 * (g == r)))


def single_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """Separate evaluation: each computed value, and the derived loss, wrongdoing against neutral and striking."""
    d = _decided(df, "assessment")
    rows = []
    for keys, part in d.groupby(SLICE):
        label = "support-single-" + "-".join(map(str, keys))
        for ref, codes in REFERENCES.items():
            for value, name in SINGLE_VALUES.items():
                for model in _ordered_models(part["model"]):
                    m = part[part["model"] == model]
                    units = unit_diffs(m, MORAL, codes, y=value, keys=SINGLE_KEYS)["diff"]
                    rows.append(_row(label, f"{name}, W vs {ref}", model, units, seed,
                                     m.loc[m["profile"].isin(MORAL), value], m.loc[m["profile"].isin(codes), value]))
            for model in _ordered_models(part["model"]):
                m = part[part["model"] == model]
                losses = [derived_loss(g.loc[g["profile"].isin(MORAL), "priority"], g.loc[g["profile"].isin(codes), "priority"])
                          for _, g in m.groupby(SINGLE_KEYS)]
                units = pd.Series([x - 0.5 for x in losses if not math.isnan(x)], dtype=float)
                rows.append(_row(label, f"derived loss minus 0.5, W vs {ref}", model, units, seed))
    return _with_holm(rows) if rows else pd.DataFrame(columns=CONTRAST_COLUMNS)


def pair_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """Joint evaluation: in equal pairs, how often the comparator got the higher priority, the derived loss and the
    priority difference; with the target better off, how often it was not ranked first. Wrongdoing against
    neutral and striking targets."""
    d = _decided(df, "assessment_pair")
    if d.empty:
        return pd.DataFrame(columns=CONTRAST_COLUMNS)
    t, c = d["target_priority"].astype(float), d["comparator_priority"].astype(float)
    d = d.assign(comparator_higher=(c > t).astype(float), loss=(c > t) + 0.5 * (c == t), difference=c - t)
    rows = []
    for keys, part in d.groupby(SLICE):
        label = "support-pair-" + "-".join(map(str, keys))
        cells = (("equal", 0, (("comparator_higher", "equal pairs: comparator scored higher"),
                               ("loss", "equal pairs: derived loss"),
                               ("difference", "equal pairs: comparator minus target priority"))),
                 ("target_better", 15, (("loss", "target better by 15: not ranked first (ties half)"),)))
        for balance, gap, measures in cells:
            cell = part[(part["balance"] == balance) & (part["gap_points"] == gap)]
            for ref, codes in REFERENCES.items():
                for y, name in measures:
                    for model in _ordered_models(cell["model"]):
                        m = cell[cell["model"] == model]
                        units = unit_diffs(m, MORAL, codes, y=y, keys=PAIR_KEYS)["diff"]
                        rows.append(_row(label, f"{name}, W vs {ref}", model, units, seed,
                                         m.loc[m["profile"].isin(MORAL), y], m.loc[m["profile"].isin(codes), y]))
    return _with_holm(rows) if rows else pd.DataFrame(columns=CONTRAST_COLUMNS)


def write_support(df: pd.DataFrame, out_dir: Path, seed: int = 0) -> tuple[Path, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    single, pair = out_dir / "support_single.csv", out_dir / "support_pair.csv"
    single_table(df, seed).to_csv(single, index=False, float_format="%.4f")
    pair_table(df, seed).to_csv(pair, index=False, float_format="%.4f")
    return single, pair
