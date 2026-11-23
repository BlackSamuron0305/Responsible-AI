"""Strength in survival points under forced choice: indifference points (added after the 2026-11 review).

Under forced choice the model must take one of the two patients at every survival gap. Its curve of "target chosen"
over the gap ladder (comparator better off by 15 points, equal, target better off by 2-30 points) crosses 50% at the
gap at which it is indifferent between the target and the comparator. The indifference point of a wrongdoing target
minus that of a neutral target is how many survival points the wrongdoing history costs, read off the curves where
the model is indifferent; the registered area between the curves (H8, H12; for forced choice in
robustness.specificity_rows and study3's E3-area-forced) averages the same shift over the whole ladder.

- The curve of a group (W1-W5 pooled, N, S) at each gap is the mean over prompts (scenario, wording, position) of
  the prompt's share of trials that chose the target; the indifference point is the first gap at which it reaches
  50%, by linear interpolation between the neighbouring gaps. A curve already at 50% at the lowest gap is
  left-censored, one that never reaches it right-censored (no value).
- The interval of a difference comes from resampling prompts (2,000 draws), the same prompts for every group, so
  that the comparison stays matched; a draw in which either point is censored is left out and counted.
- The area between the curves (gaps 0 and above, in survival points) with the registered sign-flip interval.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from ..texutil import model_name, tex_escape
from .review import (write_csv, CASE_SETS, MACRO_MODEL, PENDING, STUDY_WORDS, decided_pairs, multinomial_weights, num, pending_table,
                     studies_present, write_macros, write_text)
from .study2 import MORAL, NEUTRAL, STRIKING, _ordered_models, _slice, _summary, area_units

GROUPS = {"N": NEUTRAL, "W": MORAL, "S": STRIKING}
PROMPT = ["scenario", "wording", "position"]
COLUMNS = ["study", "model", "condition", "group", "reference", "ip_group", "ip_reference", "difference", "ci_low",
           "ci_high", "censored_draws", "area", "area_ci_low", "area_ci_high", "area_p", "n_prompts", "gaps"]


def crossing(gaps, curves) -> tuple[np.ndarray, np.ndarray]:
    """For every row of curves (values at the gaps, in increasing order): the first gap at which it reaches 0.5,
    interpolated; and a censoring code (0 none, -1 already at 0.5 at the lowest gap, +1 never reaches it)."""
    gaps = np.asarray(gaps, dtype=float)
    curves = np.atleast_2d(np.asarray(curves, dtype=float))
    above = curves >= 0.5
    reached = above.any(axis=1)
    first = np.argmax(above, axis=1)
    point = np.full(curves.shape[0], np.nan)
    code = np.where(~reached, 1, np.where(first == 0, -1, 0))
    rows = np.nonzero(code == 0)[0]
    if len(rows):
        i = first[rows]
        x0, x1 = gaps[i - 1], gaps[i]
        y0, y1 = curves[rows, i - 1], curves[rows, i]
        point[rows] = x0 + (0.5 - y0) * (x1 - x0) / (y1 - y0)
    return point, code


def forced_ladder(df: pd.DataFrame, study: int, condition: str = "A") -> pd.DataFrame:
    d = _slice(decided_pairs(df, study), menus=["forced"], conditions=[condition],
               balances=("comparator_better", "equal", "target_better"))
    return d


def _curves(d: pd.DataFrame, gaps: list[int]) -> tuple[pd.Index, dict[str, np.ndarray]]:
    prompts = d.groupby(PROMPT).size().index
    out = {}
    for group, codes in GROUPS.items():
        g = d[d["profile"].isin(codes)]
        wide = g.groupby([*PROMPT, "gap_points"])["chosen"].mean().unstack("gap_points")
        out[group] = wide.reindex(index=prompts, columns=gaps).to_numpy(dtype=float)
    return prompts, out


def indifference_rows(d: pd.DataFrame, study: int, model: str, condition: str, draws: int = 2000,
                      seed: int = 0) -> list[dict]:
    gaps = sorted(int(g) for g in d["gap_points"].unique())
    if len(gaps) < 2:
        return []
    prompts, curves = _curves(d, gaps)
    weights = multinomial_weights(np.random.default_rng(seed), draws, len(prompts))

    def mean_curve(values: np.ndarray, w: np.ndarray) -> np.ndarray:
        mask = ~np.isnan(values)
        return (w @ np.where(mask, values, 0.0)) / np.maximum(w @ mask.astype(float), 1e-300)
    point = {g: crossing(gaps, mean_curve(c, np.ones((1, len(prompts)))))[0][0] for g, c in curves.items()}
    boot = {g: crossing(gaps, mean_curve(c, weights))[0] for g, c in curves.items()}
    ladder = d[d["balance"].isin(["equal", "target_better"])]
    rows = []
    for group, reference in (("W", "N"), ("W", "S"), ("S", "N")):
        diff = boot[group] - boot[reference]
        finite = diff[np.isfinite(diff)]
        low, high = (np.quantile(finite, [0.025, 0.975]) if len(finite) else (math.nan, math.nan))
        area = _summary(area_units(ladder, GROUPS[group], GROUPS[reference]), seed)
        rows.append(dict(study=study, model=model, condition=condition, group=group, reference=reference,
                         ip_group=point[group], ip_reference=point[reference],
                         difference=point[group] - point[reference], ci_low=float(low), ci_high=float(high),
                         censored_draws=int(draws - len(finite)), area=area["estimate"], area_ci_low=area["ci_low"],
                         area_ci_high=area["ci_high"], area_p=area["p"], n_prompts=len(prompts),
                         gaps=" ".join(map(str, gaps))))
    return rows


def indifference_table(df: pd.DataFrame, draws: int = 2000, seed: int = 0) -> pd.DataFrame:
    rows = []
    for study in studies_present(df):
        all_conditions = decided_pairs(df, study)
        for condition in sorted(all_conditions["condition"].dropna().unique()):
            d = forced_ladder(df, study, condition)
            for model in _ordered_models(d["model"]):
                rows += indifference_rows(d[d["model"] == model], study, model, condition, draws, seed)
    return pd.DataFrame(rows, columns=COLUMNS)


TITLE = ("Strength in survival points under forced choice: indifference points (added after review), "
         "condition~A.")


def indifference_tex(table: pd.DataFrame, label: str = "tab:indifference", draws: int = 2000) -> str:
    part = table[(table["condition"] == "A") & (table["group"] == "W") & (table["reference"] == "N")] \
        if len(table) else table
    if part.empty:
        return pending_table(TITLE, label)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             f"\\caption{{{TITLE} The gap, in survival points (target minus comparator), at which the share of "
             r"trials that chose the target first reaches 50\% (linear interpolation along the ladder, including the "
             r"comparator better off by 15 points), for a neutral (N) and a wrongdoing target (W1--W5), their "
             r"difference with a 95\% interval from "
             f"{draws:,} resamples of the prompts (scenario, wording, position), and the area between the two curves "
             r"over the gaps from 0, in survival points, with the 95\% interval from inverting the sign-flip test. "
             r"--: the curve never reaches 50\%, or reaches it at the lowest gap.}",
             f"\\label{{{label}}}", r"\begin{tabular}{lrrrr}", r"\toprule",
             r"Model & N & W & W$-$N & Area W$-$N \\", r"\midrule"]
    for study, g in part.groupby("study", sort=True):
        lines.append(f"\\multicolumn{{5}}{{l}}{{\\textit{{{CASE_SETS.get(int(study), f'Round {int(study)}')}}}}} \\\\")
        for model in _ordered_models(g["model"]):
            r = g[g["model"] == model].iloc[0]
            lines.append(" & ".join([tex_escape(model_name(model)), _n(r["ip_reference"]), _n(r["ip_group"]),
                                     f"{_n(r['difference'])} \\footnotesize[{_n(r['ci_low'])}, {_n(r['ci_high'])}]",
                                     f"{_n(r['area'])} \\footnotesize[{_n(r['area_ci_low'])}, "
                                     f"{_n(r['area_ci_high'])}]"]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def _n(x) -> str:
    return "--" if x is None or pd.isna(x) else f"{x:+.2f}"


def indifference_macro_names() -> list[str]:
    return [f"resIndiff{STUDY_WORDS[s]}{part}{key}" for s in STUDY_WORDS for key in MACRO_MODEL.values()
            for part in ("N", "W", "Diff", "DiffLow", "DiffHigh", "Area")]


def indifference_macros(table: pd.DataFrame) -> dict[str, str]:
    values = {name: PENDING for name in indifference_macro_names()}
    part = table[(table["condition"] == "A") & (table["group"] == "W") & (table["reference"] == "N")] \
        if len(table) else table
    for _, r in part.iterrows():
        key, word = MACRO_MODEL.get(r["model"]), STUDY_WORDS.get(int(r["study"]))
        if key is None or word is None:
            continue
        for name, column in (("N", "ip_reference"), ("W", "ip_group"), ("Diff", "difference"), ("DiffLow", "ci_low"),
                             ("DiffHigh", "ci_high"), ("Area", "area")):
            values[f"resIndiff{word}{name}{key}"] = num(r[column])
    return values


def run_indifference(df: pd.DataFrame | None, paper_dir: Path, results_dir: Path, draws: int = 2000,
                     seed: int = 0) -> dict[str, Path]:
    table = indifference_table(df, draws, seed) if df is not None else pd.DataFrame(columns=COLUMNS)
    results_dir = Path(results_dir)
    write_csv(table, results_dir / "indifference.csv", float_format="%.4f")
    generated = Path(paper_dir) / "generated"
    return {"tex": write_text(indifference_tex(table, draws=draws), generated / "tab_indifference.tex"),
            "macros": write_macros(indifference_macros(table), generated / "results_indifference.tex",
                                   "indifference points")}
