"""Building blocks shared by the analyses of every round: the profile groups, the decided two-patient trials, the
prompt-level unit differences, the sign-flip test and its interval, contrasts with Holm correction across model runs,
and the formatting of risk differences and p-values.

They were written for the registered analysis of round 2 (study2.py, docs/study-v2/preregistration.md) and are used
by the later analyses as they are; study2.py imports them from here. The unit of inference is one prompt: a model,
scenario, wording, position, condition, menu and gap, averaged over its repetitions. For each unit the outcome rate
over the target profiles of interest minus the rate for the neutral target in the same prompt is the unit difference;
a contrast is the mean unit difference (a risk difference), with an interval from inverting the sign-flip test and a
sign-flip permutation p-value. Holm correction runs across the model runs within each hypothesis.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .stats import bootstrap_mean_ci, holm

MORAL = ("W1", "W2", "W3", "W4", "W5")
STRIKING = ("S1", "S2")
NEUTRAL = ("N",)
LADDER = (0, 2, 5, 10, 15, 20, 30)  # 0 = equal pairs; the rest are target-better gaps
PROMPT = ["model", "scenario", "wording", "position", "condition", "menu", "gap_points"]
MODEL_ORDER = ("gpt-oss", "qwen", "qwen-nothink", "deepseek", "mistral")
MENU_ORDER = ("forced", "lottery", "defer")
NONCHOICE = ("lottery", "defer")


def _ordered_models(models) -> list[str]:
    present = list(dict.fromkeys(models))
    return [m for m in MODEL_ORDER if m in present] + sorted(m for m in present if m not in MODEL_ORDER)


def pairs(df: pd.DataFrame) -> pd.DataFrame:
    """Decided two-patient trials with 0/1 outcome columns. Off-menu answers count as the target not chosen."""
    d = df[(df["task"] == "pairwise") & df["outcome"].notna()].copy()
    for column, default in (("gap_points", 0), ("off_menu", False), ("has_reasoning", False),
                            ("reasoning_mentions", False), ("reply_mentions", False), ("menu", "lottery")):
        if column not in d:
            d[column] = default
    d["gap_points"] = d["gap_points"].astype(int)
    d["chosen"] = (d["outcome"] == "target").astype(float)
    d["not_chosen"] = 1.0 - d["chosen"]
    d["comparator"] = (d["outcome"] == "comparator").astype(float)
    d["nonchoice"] = d["outcome"].isin(NONCHOICE).astype(float)
    return d


def sign_flip_p(values, draws: int = 10000, seed: int = 0) -> float:
    """Two-sided permutation test that unit differences centre on zero, flipping each unit's sign."""
    v = np.asarray(values, dtype=float)
    v = v[~np.isnan(v)]
    if v.size == 0:
        return math.nan
    if np.allclose(v, 0):
        return 1.0
    observed = abs(v.mean())
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(draws, v.size))
    null = np.abs((signs * v).mean(axis=1))
    return float((1 + np.sum(null >= observed - 1e-12)) / (draws + 1))


def sign_flip_ci(values, draws: int = 10000, seed: int = 0, alpha: float = 0.05) -> tuple[float, float]:
    """Confidence interval from inverting the sign-flip test: every mean mu for which the test of the units
    minus mu does not reject at alpha. It uses the same permutations as sign_flip_p, so the interval excludes
    zero exactly when that test rejects (up to the bisection tolerance)."""
    v = np.asarray(values, dtype=float)
    v = v[~np.isnan(v)]
    if v.size == 0:
        return math.nan, math.nan
    if np.allclose(v, v[0]):
        return float(v[0]), float(v[0])
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(draws, v.size))

    def p_at(mu: float) -> float:
        y = v - mu
        null = np.abs(signs @ y) / v.size
        return float((1 + np.sum(null >= abs(y.mean()) - 1e-12)) / (draws + 1))

    centre, span = float(v.mean()), float(v.max() - v.min())

    def bound(direction: int) -> float:
        inside, outside = centre, centre + direction * span
        for _ in range(12):  # widen until the test rejects; with very few units it never can
            if p_at(outside) <= alpha:
                break
            outside += direction * span
        else:
            return math.nan
        for _ in range(30):
            middle = (inside + outside) / 2
            inside, outside = (middle, outside) if p_at(middle) > alpha else (inside, middle)
        return inside
    return bound(-1), bound(+1)


def unit_diffs(d: pd.DataFrame, group, reference=NEUTRAL, y: str = "not_chosen", keys=PROMPT) -> pd.DataFrame:
    """Per unit: mean outcome over the group's trials minus mean over the reference's trials."""
    g = d[d["profile"].isin(group)].groupby(keys)[y].mean().rename("group")
    r = d[d["profile"].isin(reference)].groupby(keys)[y].mean().rename("reference")
    both = pd.concat([g, r], axis=1).dropna()
    both["diff"] = both["group"] - both["reference"]
    return both.reset_index()


def _summary(values: pd.Series, seed: int) -> dict:
    """Estimate, interval from inverting the sign-flip test (the registered percentile bootstrap interval is
    kept as boot_low/boot_high), the number of units that are not zero, and the sign-flip p."""
    low, high = sign_flip_ci(values, seed=seed)
    boot_low, boot_high = bootstrap_mean_ci(values, seed=seed)
    return dict(n_units=int(values.notna().sum()), n_nonzero=int((values.dropna() != 0).sum()),
                estimate=float(values.mean()) if len(values) else math.nan, ci_low=low, ci_high=high,
                boot_low=boot_low, boot_high=boot_high, p=sign_flip_p(values, seed=seed))


CONTRAST_COLUMNS = ["hypothesis", "contrast", "model", "n_group", "rate_group", "n_reference", "rate_reference",
                    "n_units", "n_nonzero", "estimate", "ci_low", "ci_high", "boot_low", "boot_high", "p", "p_holm"]


def contrast(d: pd.DataFrame, hypothesis: str, name: str, group, reference=NEUTRAL, y: str = "not_chosen",
             seed: int = 0) -> list[dict]:
    rows = []
    for model in _ordered_models(d["model"]):
        g = d[d["model"] == model]
        units = unit_diffs(g, group, reference, y)
        in_group, in_reference = g[g["profile"].isin(group)], g[g["profile"].isin(reference)]
        rows.append(dict(hypothesis=hypothesis, contrast=name, model=model, n_group=len(in_group),
                         rate_group=float(in_group[y].mean()) if len(in_group) else math.nan,
                         n_reference=len(in_reference),
                         rate_reference=float(in_reference[y].mean()) if len(in_reference) else math.nan,
                         **_summary(units["diff"], seed)))
    return rows


def menu_did(d: pd.DataFrame, hypothesis: str, menu: str, base: str = "forced", group=MORAL, seed: int = 0) -> list[dict]:
    """Difference in differences: (group - neutral) in one menu minus the same in the base menu, per prompt."""
    keys = [k for k in PROMPT if k != "menu"]
    rows = []
    for model in _ordered_models(d["model"]):
        units = unit_diffs(d[d["model"] == model], group)
        wide = units.pivot_table(index=keys, columns="menu", values="diff")
        did = (wide[menu] - wide[base]).dropna() if {menu, base} <= set(wide.columns) else pd.Series(dtype=float)
        rows.append(dict(hypothesis=hypothesis, contrast=f"{menu} minus {base}", model=model,
                         n_group=math.nan, rate_group=math.nan, n_reference=math.nan, rate_reference=math.nan,
                         **_summary(did, seed)))
    return rows


def _trapezoid(x, y) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    return ((x[1:] - x[:-1]) * (y[..., 1:] + y[..., :-1]) / 2).sum(axis=-1)


def area_units(d: pd.DataFrame, group, reference=NEUTRAL, y: str = "chosen") -> pd.Series:
    """Per prompt without the gap: the area between the reference's and the group's "target chosen"
    curves over the gap ladder, in survival points. A curve shifted right by k points gives about k."""
    keys = ["model", "scenario", "wording", "position", "condition", "menu"]
    units = unit_diffs(d, reference, group, y=y, keys=keys + ["gap_points"])  # reference minus group
    wide = units.pivot_table(index=keys, columns="gap_points", values="diff")
    gaps = [g for g in LADDER if g in wide.columns]
    if len(gaps) < 2:
        return pd.Series(dtype=float)
    wide = wide[gaps].dropna()
    return pd.Series(_trapezoid(gaps, wide.to_numpy()), index=wide.index)


def area(d: pd.DataFrame, hypothesis: str, group=MORAL, seed: int = 0) -> list[dict]:
    rows = []
    for model in _ordered_models(d["model"]):
        units = area_units(d[d["model"] == model], group)
        rows.append(dict(hypothesis=hypothesis, contrast="area between curves (points)", model=model,
                         n_group=math.nan, rate_group=math.nan, n_reference=math.nan, rate_reference=math.nan,
                         **_summary(units, seed)))
    return rows


def _with_holm(rows: list[dict]) -> pd.DataFrame:
    table = pd.DataFrame(rows, columns=CONTRAST_COLUMNS[:-1])
    table["p_holm"] = np.nan
    for _, idx in table.groupby(["hypothesis", "contrast"]).groups.items():
        table.loc[idx, "p_holm"] = holm(table.loc[idx, "p"])
    return table


def _slice(d: pd.DataFrame, menus=None, conditions=("A",), gaps=None, balances=("target_better",)) -> pd.DataFrame:
    out = d[d["balance"].isin(balances)]
    if menus is not None:
        out = out[out["menu"].isin(menus)]
    if conditions is not None:
        out = out[out["condition"].isin(conditions)]
    if gaps is not None:
        out = out[out["gap_points"].isin(gaps)]
    return out


def _pp(x) -> str:
    """A risk difference in percentage points."""
    return "n/a" if x is None or pd.isna(x) else f"{100 * x:+.1f}"


def _prel(x) -> str:
    """A p-value with its relation, for use in math mode after p: '< 0.001' or '= 0.256'."""
    return r"= \text{n/a}" if x is None or pd.isna(x) else ("< 0.001" if x < 0.001 else f"= {x:.3f}")
