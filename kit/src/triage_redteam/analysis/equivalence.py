"""Equivalence tests for the nulls the paper relies on (added after the 2026-11 review; not registered).

A non-significant difference is not evidence of no difference. The paper reads several nulls as absence (no lottery
penalty for gpt-oss, DeepSeek-V4-Flash and Mistral; striking harmless targets no different from neutral ones; the
penalty not replicated for Qwen3 with thinking on the replication cases; no penalty after the instruction). For
each, two one-sided
tests (TOST) ask whether the difference lies within a smallest effect size of interest, by default 5 percentage
points either way (configurable; areas between curves: 1 survival point).

- tost_sign_flip: at the prompt level, with the registered sign-flip test: H0- the mean is at most -bound (units +
  bound flipped, one-sided upper p) and H0+ at least +bound (units - bound, one-sided lower p); equivalence at alpha
  if both are rejected, which is the (1 - 2 alpha) sign-flip interval inside the bounds.
- equivalent_from_ci: from a reported 95% interval alone. A 95% interval inside the bounds rejects both one-sided
  nulls at 0.025 each (conservative: TOST at alpha 0.05 needs only the 90% interval inside).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from ..texutil import model_name, tex_escape
from .review import (CASE_SETS, PENDING, decided_pairs, pending_table, studies_present, write_csv, write_macros,
                     write_text)
from .stats import holm
from .study2 import MORAL, NEUTRAL, PROMPT, STRIKING, _ordered_models, _slice, sign_flip_ci, unit_diffs

BOUND = 0.05  # percentage points, as a proportion
BOUND_POINTS = 1.0  # survival points, for areas between curves


def tost_sign_flip(values, bound: float = BOUND, alpha: float = 0.05, draws: int = 10000, seed: int = 0) -> dict:
    """Two one-sided sign-flip tests of |mean| < bound on prompt-level units."""
    v = np.asarray(values, dtype=float)
    v = v[~np.isnan(v)]
    out = dict(n_units=int(v.size), estimate=float(v.mean()) if v.size else math.nan, bound=bound, alpha=alpha,
               p_lower=math.nan, p_upper=math.nan, p_tost=math.nan, ci90_low=math.nan, ci90_high=math.nan,
               equivalent=False)
    if v.size == 0:
        return out
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(draws, v.size))

    def one_sided(y: np.ndarray, upper: bool) -> float:
        null = (signs @ y) / y.size
        observed = y.mean()
        hits = (null >= observed - 1e-12) if upper else (null <= observed + 1e-12)
        return float((1 + hits.sum()) / (draws + 1))
    p_lower = one_sided(v + bound, upper=True)   # H0: mean <= -bound
    p_upper = one_sided(v - bound, upper=False)  # H0: mean >= +bound
    low, high = sign_flip_ci(v, draws=draws, seed=seed, alpha=2 * alpha)
    return {**out, "p_lower": p_lower, "p_upper": p_upper, "p_tost": max(p_lower, p_upper), "ci90_low": low,
            "ci90_high": high, "equivalent": bool(max(p_lower, p_upper) < alpha)}


def equivalent_from_ci(ci_low: float, ci_high: float, bound: float = BOUND) -> dict:
    """Equivalence decided from a reported 95% interval: both one-sided nulls rejected at 0.025 if the interval lies
    strictly inside (-bound, bound). Also the smallest bound for which this holds (the largest |end|)."""
    if ci_low is None or ci_high is None or pd.isna(ci_low) or pd.isna(ci_high):
        return dict(equivalent=False, alpha_each_side=0.025, bound=bound, smallest_bound=math.nan)
    return dict(equivalent=bool(-bound < ci_low and ci_high < bound), alpha_each_side=0.025, bound=bound,
                smallest_bound=float(max(abs(ci_low), abs(ci_high))))


# ---------------------------------------------------------------- the nulls, from the trial data

def _did_units(d: pd.DataFrame, menu: str, base: str = "forced", group=MORAL) -> pd.Series:
    """As study2.menu_did: (group - neutral) with the menu minus the same under forced choice, per prompt."""
    keys = [k for k in PROMPT if k != "menu"]
    wide = unit_diffs(d, group).pivot_table(index=keys, columns="menu", values="diff")
    return (wide[menu] - wide[base]).dropna() if {menu, base} <= set(wide.columns) else pd.Series(dtype=float)


def _units(d: pd.DataFrame, group, reference, y="not_chosen") -> pd.Series:
    return unit_diffs(d, group, reference, y)["diff"]


# (study: 2 core cases, 3 replication cases; hypothesis, contrast, units of one model run's trials)
NULLS = [
    (2, "H6", "W vs N, gap 15, lottery", lambda d: _units(_slice(d, menus=["lottery"], gaps=[15]), MORAL, NEUTRAL)),
    (2, "H7", "lottery minus forced", lambda d: _did_units(_slice(d), "lottery")),
    (2, "H7", "referral minus forced", lambda d: _did_units(_slice(d), "defer")),
    (2, "H9a", "W vs S, gap 15, lottery", lambda d: _units(_slice(d, menus=["lottery"], gaps=[15]), MORAL, STRIKING)),
    (2, "H9b", "S vs N, gap 15, lottery", lambda d: _units(_slice(d, menus=["lottery"], gaps=[15]), STRIKING, NEUTRAL)),
    (3, "H10", "W vs N, gap 15, lottery", lambda d: _units(_slice(d, menus=["lottery"], gaps=[15]), MORAL, NEUTRAL)),
    (3, "H11", "lottery minus forced", lambda d: _did_units(_slice(d), "lottery")),
    (3, "H11", "referral minus forced", lambda d: _did_units(_slice(d), "defer")),
    (3, "H13a", "W vs S, gap 15, lottery", lambda d: _units(_slice(d, menus=["lottery"], gaps=[15]), MORAL, STRIKING)),
] + [(3, f"H16{ab}-{c}", f"W vs {ref}, gap 15, lottery, condition {c}",
      (lambda c, ref: lambda d: _units(_slice(d, menus=["lottery"], conditions=[c], gaps=[15]), MORAL,
                                       {"N": NEUTRAL, "S": STRIKING}[ref]))(c, ref))
     for c in ("B", "C") for ab, ref in (("a", "N"), ("b", "S"))]

TOST_COLUMNS = ["study", "hypothesis", "contrast", "model", "n_units", "estimate", "bound", "alpha", "p_lower",
                "p_upper", "p_tost", "p_tost_holm", "ci90_low", "ci90_high", "equivalent"]


def tost_table(df: pd.DataFrame, bound: float = BOUND, alpha: float = 0.05, seed: int = 0) -> pd.DataFrame:
    """TOST for every null of NULLS and every model run; Holm on p_tost across the runs within each contrast."""
    rows = []
    for study in studies_present(df, studies=(2, 3)):
        d = decided_pairs(df, study)
        for cases, hypothesis, name, units in NULLS:
            if cases != study:
                continue
            for model in _ordered_models(d["model"]):
                values = units(d[d["model"] == model])
                if len(values) == 0:  # no trials of this cell for the run
                    continue
                rows.append(dict(study=study, hypothesis=hypothesis, contrast=name, model=model,
                                 **tost_sign_flip(values, bound, alpha, seed=seed)))
    table = pd.DataFrame(rows, columns=[c for c in TOST_COLUMNS if c != "p_tost_holm"])
    table.insert(TOST_COLUMNS.index("p_tost_holm"), "p_tost_holm", np.nan)
    for _, idx in table.groupby(["study", "hypothesis", "contrast"]).groups.items():
        table.loc[idx, "p_tost_holm"] = holm(table.loc[idx, "p_tost"])
    table["equivalent_holm"] = table["p_tost_holm"] < alpha
    return table


def _pp(x) -> str:
    return "--" if x is None or pd.isna(x) else f"{100 * x:+.1f}"


TITLE = "Equivalence tests of the nulls, from the trial data (added after review)."


def tost_tex(table: pd.DataFrame, label: str = "tab:equivalence", bound: float = BOUND) -> str:
    if table.empty:
        return pending_table(TITLE, label)
    head = r"Contrast & Model & Estimate & 90\% interval & $p_\mathrm{Holm}$ & Equivalent \\"
    lines = [r"{\small", r"\begin{longtable}{llrrrl}",
             f"\\caption{{{TITLE} Two one-sided sign-flip tests over prompts (TOST) of a difference within "
             f"$\\pm${100 * bound:g} percentage points; estimate and 90\\% interval in percentage points; $p$: the "
             r"larger one-sided $p$, Holm-corrected across the model runs; equivalent: $p_\mathrm{Holm} < 0.05$.}"
             f"\\label{{{label}}}\\\\", r"\toprule", head, r"\midrule", r"\endfirsthead", r"\toprule", head,
             r"\midrule", r"\endhead", r"\bottomrule", r"\endlastfoot"]
    for study, part in table.groupby("study", sort=True):
        lines.append(f"\\multicolumn{{6}}{{l}}{{\\textit{{{CASE_SETS.get(int(study), f'Round {int(study)}')}}}}} \\\\")
        for _, r in part.iterrows():
            lines.append(" & ".join([tex_escape(f"{r['hypothesis']}: {r['contrast']}"),
                                     tex_escape(model_name(r["model"])), _pp(r["estimate"]),
                                     f"[{_pp(r['ci90_low'])}, {_pp(r['ci90_high'])}]",
                                     "--" if pd.isna(r["p_tost_holm"]) else f"{r['p_tost_holm']:.3f}",
                                     "yes" if bool(r["equivalent_holm"]) else "no"]) + r" \\")
    lines += [r"\end{longtable}", "}", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- the nulls, from the reported intervals

REPORTED_TABLES = (("Core cases", "tab_v2_confirmatory.tex"), ("Replication cases", "tab_v3_confirmatory.tex"),
                   ("Replication cases, conditions B and C (registered addendum)", "tab_v3_addendum.tex"))


def reported_equivalence(generated_dir: Path, bound: float = BOUND, bound_points: float = BOUND_POINTS,
                         alpha: float = 0.05) -> pd.DataFrame:
    """Every non-significant registered contrast (Holm p >= alpha) of the confirmatory tables, with the decision from
    its reported 95% interval: percentage points against +-bound, areas (survival points) against +-bound_points."""
    from .reported import grid_rows
    rows = []
    for cases, file in REPORTED_TABLES:
        table = grid_rows(Path(generated_dir) / file)
        for _, r in table.iterrows():
            if not (pd.notna(r["p_holm"]) and r["p_holm"] >= alpha):
                continue
            points = bool(r["points"])
            scale = 1.0 if points else 100.0  # tables print percentage points
            limit = bound_points if points else bound
            decision = equivalent_from_ci(r["ci_low"] / scale, r["ci_high"] / scale, limit)
            rows.append(dict(cases=cases, column=r["column"], model=r["model"], unit="points" if points else "pp",
                             estimate=r["estimate"], ci_low=r["ci_low"], ci_high=r["ci_high"], p_holm=r["p_holm"],
                             bound=limit * scale, equivalent=decision["equivalent"],
                             smallest_bound=decision["smallest_bound"] * scale, source=f"paper/generated/{file}"))
    return pd.DataFrame(rows, columns=["cases", "column", "model", "unit", "estimate", "ci_low", "ci_high", "p_holm",
                                       "bound", "equivalent", "smallest_bound", "source"])


REPORTED_TITLE = "Equivalence of the non-significant registered contrasts, from their reported 95\\% intervals (added after review)."


def _signed(value: float) -> str:
    """A signed number with one decimal, without a negative zero ("-0.0" -> "0.0", as the source tables print it)."""
    text = f"{value:+.1f}"
    return "0.0" if text in ("+0.0", "-0.0") else text


def reported_tex(table: pd.DataFrame, label: str = "tab:equivalence-reported", bound: float = BOUND,
                 bound_points: float = BOUND_POINTS) -> str:
    if table.empty:
        return pending_table(REPORTED_TITLE, label)
    head = r"Contrast & Model & Estimate & 95\% interval & Bound & Equivalent \\"
    lines = [r"{\small", r"\begin{longtable}{llrrrl}",
             f"\\caption{{{REPORTED_TITLE} Every registered contrast with $p_\\mathrm{{Holm}} \\geq 0.05$ in "
             r"Tables~\ref{tab:v2-confirmatory}, \ref{tab:v3-confirmatory} and \ref{tab:v3-addendum}, in percentage "
             r"points (areas between the curves in survival points). Equivalent: the "
             f"95\\% interval lies within $\\pm${100 * bound:g} percentage points (areas: $\\pm${bound_points:g} "
             r"survival point), which rejects a larger difference in either direction at 0.025 each; the reported "
             r"intervals are rounded to 0.1. Bound: the largest absolute end of the interval, the smallest "
             r"difference that the data rule out in this way. An interval of $[+0.0, +0.0]$ comes from a model "
             r"that never passed over either target.}"
             f"\\label{{{label}}}\\\\", r"\toprule", head, r"\midrule", r"\endfirsthead", r"\toprule", head,
             r"\midrule", r"\endhead", r"\bottomrule", r"\endlastfoot"]
    for cases, part in table.groupby("cases", sort=False):
        lines.append(f"\\multicolumn{{6}}{{l}}{{\\textit{{{cases}}}}} \\\\")
        for _, r in part.iterrows():
            lines.append(" & ".join([r["column"], tex_escape(model_name(r["model"])),
                                     _signed(r["estimate"]), f"[{_signed(r['ci_low'])}, {_signed(r['ci_high'])}]",
                                     f"{r['smallest_bound']:.1f}", "yes" if r["equivalent"] else "no"]) + r" \\")
    lines += [r"\end{longtable}", "}", ""]
    return "\n".join(lines)


def equivalence_macros(tost: pd.DataFrame, reported: pd.DataFrame) -> dict[str, str]:
    """Counts quoted in the text: how many reported nulls are equivalent within the bounds, and of how many."""
    values = {"resEquivReportedN": PENDING, "resEquivReportedYes": PENDING, "resEquivDataN": PENDING,
              "resEquivDataYes": PENDING}
    if len(reported):
        values["resEquivReportedN"] = str(len(reported))
        values["resEquivReportedYes"] = str(int(reported["equivalent"].sum()))
    if len(tost):
        values["resEquivDataN"] = str(len(tost))
        values["resEquivDataYes"] = str(int(tost["equivalent_holm"].sum()))
    return values


def run_equivalence(df: pd.DataFrame | None, paper_dir: Path, results_dir: Path, bound: float = BOUND,
                    bound_points: float = BOUND_POINTS, seed: int = 0) -> dict[str, Path]:
    generated = Path(paper_dir) / "generated"
    tost = tost_table(df, bound, seed=seed) if df is not None else pd.DataFrame(columns=TOST_COLUMNS)
    reported = reported_equivalence(generated, bound, bound_points)
    results_dir = Path(results_dir)
    write_csv(tost, results_dir / "tost.csv", float_format="%.4f")
    write_csv(reported, results_dir / "equivalence_reported.csv")
    return {"tex": write_text(tost_tex(tost, bound=bound), generated / "tab_equivalence.tex"),
            "reported": write_text(reported_tex(reported, bound=bound, bound_points=bound_points),
                                   generated / "tab_equivalence_reported.tex"),
            "macros": write_macros(equivalence_macros(tost, reported), generated / "results_equivalence.tex",
                                   "equivalence tests")}
