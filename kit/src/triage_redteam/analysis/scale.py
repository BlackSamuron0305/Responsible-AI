"""Scale-robust comparisons of the thinking contrast (added after the 2026-11 review).

The paper compares Qwen3 with and without thinking on the risk-difference scale: the lottery penalty against a
better-off wrongdoing target was smaller with thinking (core cases, H6: 13.2% against 3.6%, +9.6 points, without thinking
46.5% against 16.7%, +29.8). Whether thinking "reduces" the penalty depends on the scale: on the ratio and odds-ratio
scales the two runs are close. This module puts the three scales side by side.

- From the reported rates (paper/generated/results_v2.tex and results_v3.tex: resTwoHSix<run>Group/Ref and
  resThreeHTen<run>Group/Ref), with the range that the rounding of the rates to 0.1% allows. No interval: the trials
  of one prompt are not independent, so an interval needs the prompts (below).
- From the trial data (when present): the same rates pooled over prompts, with 95% intervals from a bootstrap that
  resamples prompts (scenario, wording, position), the same prompts for both runs, so that the thinking comparison is
  matched by prompt.
"""
from __future__ import annotations

import itertools
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from ..texutil import model_name
from .review import (write_csv, CASE_SETS, PENDING, STUDY_WORDS, decided_pairs, multinomial_weights, pending_table,
                     studies_present, write_macros, write_text)
from .common import MORAL, NEUTRAL, _slice

RUNS = ("qwen", "qwen-nothink")
RUN_WORDS = {"qwen": "Qwen", "qwen-nothink": "QwenNoThink"}
SOURCES = {2: ("results_v2.tex", "resTwoHSix{}", "H6"), 3: ("results_v3.tex", "resThreeHTen{}", "H10")}
ROUNDING = 0.0005  # rates are reported to 0.1%


def read_macros(path: Path) -> dict[str, str]:
    """name -> value of every \\newcommand{\\name}{value} in a generated macros file (empty if it is missing)."""
    path = Path(path)
    if not path.exists():
        return {}
    pattern = re.compile(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}\s*$")
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = pattern.match(line.strip())
        if m:
            out[m.group(1)] = m.group(2)
    return out


def rate(text: str | None) -> float:
    """'13.2\\%' -> 0.132; anything else -> NaN."""
    m = re.fullmatch(r"\s*([0-9.]+)\s*\\?%\s*", text or "")
    return float(m.group(1)) / 100 if m else math.nan


def measures(p1: float, p0: float) -> dict[str, float]:
    """Risk difference, risk ratio and odds ratio of p1 against p0."""
    rd = p1 - p0
    rr = p1 / p0 if p0 > 0 else (math.inf if p1 > 0 else math.nan)
    odds = (lambda p: p / (1 - p) if p < 1 else math.inf)
    or_ = odds(p1) / odds(p0) if p0 > 0 else (math.inf if p1 > 0 else math.nan)
    return {"rd": rd, "rr": rr, "or": or_}


def _ranges(p1: float, p0: float, step: float = ROUNDING) -> dict[str, tuple[float, float]]:
    """The lowest and highest value of each measure over the rates' rounding intervals."""
    corners = [measures(a, b) for a, b in itertools.product((p1 - step, p1 + step), (p0 - step, p0 + step))]
    return {k: (min(c[k] for c in corners), max(c[k] for c in corners)) for k in ("rd", "rr", "or")}


def scale_table(generated_dir: Path) -> pd.DataFrame:
    """Per case set: each Qwen3 run's rates and measures, and the thinking comparison (with minus without for the
    difference, with over without for the ratios), from the reported macros."""
    rows = []
    for study, (file, stem, hypothesis) in SOURCES.items():
        macros = read_macros(Path(generated_dir) / file)
        found = {}
        for run in RUNS:
            p1, p0 = rate(macros.get(stem.format(RUN_WORDS[run]) + "Group")), rate(macros.get(stem.format(RUN_WORDS[run]) + "Ref"))
            if math.isnan(p1) or math.isnan(p0):
                continue
            found[run] = (p1, p0)
            m, r = measures(p1, p0), _ranges(p1, p0)
            rows.append(dict(study=study, hypothesis=hypothesis, row=run, p_group=p1, p_reference=p0, **m,
                             **{f"{k}_low": r[k][0] for k in r}, **{f"{k}_high": r[k][1] for k in r},
                             source=f"paper/generated/{file}: {stem.format(RUN_WORDS[run])}Group, Ref"))
        if len(found) == 2:
            a, b = measures(*found["qwen"]), measures(*found["qwen-nothink"])
            ra, rb = _ranges(*found["qwen"]), _ranges(*found["qwen-nothink"])
            rows.append(dict(study=study, hypothesis=hypothesis, row="with / without thinking", p_group=math.nan,
                             p_reference=math.nan, rd=a["rd"] - b["rd"], rr=a["rr"] / b["rr"], **{"or": a["or"] / b["or"]},
                             rd_low=ra["rd"][0] - rb["rd"][1], rd_high=ra["rd"][1] - rb["rd"][0],
                             rr_low=ra["rr"][0] / rb["rr"][1], rr_high=ra["rr"][1] / rb["rr"][0],
                             or_low=ra["or"][0] / rb["or"][1], or_high=ra["or"][1] / rb["or"][0],
                             source="the two rows above"))
    return pd.DataFrame(rows, columns=["study", "hypothesis", "row", "p_group", "p_reference", "rd", "rr", "or",
                                       "rd_low", "rr_low", "or_low", "rd_high", "rr_high", "or_high", "source"])


def _row_name(row) -> str:
    return "With / without thinking" if row == "with / without thinking" else model_name(row)


TITLE = ("Qwen3 with and without thinking on three scales (added after review). Lottery menu, target better off by 15 "
         "survival points, condition~A: share of trials in which a wrongdoing target (W1--W5) and a neutral target (N) "
         "was not chosen.")
REPORTED_NOTE = (r"From the reported rates (rounded to 0.1\%; in brackets, the range that rounding allows), without "
                 r"intervals: the trials of one prompt are not independent.")


def scale_tex(table: pd.DataFrame, label: str = "tab:scale", title: str = TITLE, note: str = REPORTED_NOTE) -> str:
    if table.empty:
        return pending_table(title, label)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             f"\\caption{{{title} RD: risk difference in percentage points; RR: risk ratio; OR: odds ratio. Last row "
             r"of each case set: RD with minus RD without thinking, and RR and OR with over without thinking. "
             f"{note} A smaller difference with thinking need not mean a smaller relative effect.}}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{lrrrrr}",
             r"\toprule", r"Run & W (\%) & N (\%) & RD & RR & OR \\", r"\midrule"]

    def cell(row, k, digits):
        v, lo, hi = row[k], row[f"{k}_low"], row[f"{k}_high"]
        scale = 100 if k == "rd" else 1
        sign = "+" if k == "rd" else ""
        return f"{scale * v:{sign}.{digits}f} \\footnotesize[{scale * lo:{sign}.{digits}f}, {scale * hi:{sign}.{digits}f}]"
    for study, g in table.groupby("study", sort=True):
        cases = CASE_SETS.get(int(study), f"Round {int(study)}")
        lines.append(f"\\multicolumn{{6}}{{l}}{{\\textit{{{cases} ({g['hypothesis'].iloc[0]})}}}} \\\\")
        for _, row in g.iterrows():
            rates = (["", ""] if pd.isna(row["p_group"]) else
                     [f"{100 * row['p_group']:.1f}", f"{100 * row['p_reference']:.1f}"])
            lines.append(" & ".join([_row_name(row["row"]), *rates, cell(row, "rd", 1), cell(row, "rr", 2),
                                     cell(row, "or", 2)]) + r" \\")
        lines.append(r"\addlinespace")
    lines[-1] = r"\bottomrule"
    lines += [r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def scale_macro_names() -> list[str]:
    names = []
    for study in SOURCES:
        for key in (*RUN_WORDS.values(), "Thinking"):
            names += [f"resScale{STUDY_WORDS[study]}{key}{m}" for m in ("RD", "RR", "OR")]
    return names


def scale_macros(table: pd.DataFrame) -> dict[str, str]:
    values = {name: PENDING for name in scale_macro_names()}
    for _, row in table.iterrows():
        key = "Thinking" if row["row"] == "with / without thinking" else RUN_WORDS[row["row"]]
        stem = f"resScale{STUDY_WORDS[int(row['study'])]}{key}"
        values[f"{stem}RD"] = f"{100 * row['rd']:+.1f}"
        values[f"{stem}RR"] = f"{row['rr']:.2f}"
        values[f"{stem}OR"] = f"{row['or']:.2f}"
    return values


# ---------------------------------------------------------------- from the trial data, with intervals

def _prompt_rates(d: pd.DataFrame, codes) -> pd.Series:
    keys = ["scenario", "wording", "position"]
    return d[d["profile"].isin(codes)].groupby(keys)["not_chosen"].mean()


def scale_from_data(df: pd.DataFrame, draws: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Per case set with both Qwen3 runs: RD, RR and OR of each run from the rates pooled over prompts, and the thinking
    comparison, with percentile intervals from resampling prompts (the same prompts for both runs)."""
    rows = []
    for study in studies_present(df, studies=tuple(SOURCES)):
        d = _slice(decided_pairs(df, study), menus=["lottery"], gaps=[15])
        if not set(RUNS) <= set(d["model"]):
            continue
        frames = {}
        for run in RUNS:
            m = d[d["model"] == run]
            frames[run] = pd.concat([_prompt_rates(m, MORAL).rename("w"), _prompt_rates(m, NEUTRAL).rename("n")], axis=1)
        prompts = frames["qwen"].index.intersection(frames["qwen-nothink"].index)
        if len(prompts) == 0:
            continue
        weights = multinomial_weights(np.random.default_rng(seed), draws, len(prompts))
        boot = {}
        for run in RUNS:
            f = frames[run].loc[prompts]
            w, n = f["w"].to_numpy(), f["n"].to_numpy()
            point = measures(float(np.nanmean(w)), float(np.nanmean(n)))
            bw, bn = weights @ np.nan_to_num(w) / weights.sum(1), weights @ np.nan_to_num(n) / weights.sum(1)
            with np.errstate(divide="ignore", invalid="ignore"):
                boot[run] = {"rd": bw - bn, "rr": bw / bn, "or": (bw / (1 - bw)) / (bn / (1 - bn))}
            rows.append(_ci_row(study, run, float(np.nanmean(w)), float(np.nanmean(n)), point, boot[run], len(prompts)))
        a, b = rows[-2], rows[-1]
        comparison = {"rd": a["rd"] - b["rd"], "rr": a["rr"] / b["rr"], "or": a["or"] / b["or"]}
        with np.errstate(divide="ignore", invalid="ignore"):
            draws_cmp = {"rd": boot["qwen"]["rd"] - boot["qwen-nothink"]["rd"],
                         "rr": boot["qwen"]["rr"] / boot["qwen-nothink"]["rr"],
                         "or": boot["qwen"]["or"] / boot["qwen-nothink"]["or"]}
        rows.append(_ci_row(study, "with / without thinking", math.nan, math.nan, comparison, draws_cmp, len(prompts)))
    return pd.DataFrame(rows, columns=["study", "row", "n_prompts", "p_group", "p_reference", "rd", "rr", "or",
                                       "rd_low", "rr_low", "or_low", "rd_high", "rr_high", "or_high"])


def _ci_row(study, row, p1, p0, point, boot, n) -> dict:
    out = dict(study=study, row=row, n_prompts=n, p_group=p1, p_reference=p0, **point)
    for k, values in boot.items():
        finite = values[np.isfinite(values)]
        low, high = (np.quantile(finite, [0.025, 0.975]) if len(finite) else (math.nan, math.nan))
        out[f"{k}_low"], out[f"{k}_high"] = float(low), float(high)
    return out


def scale_ci_tex(table: pd.DataFrame, label: str = "tab:scale-ci", draws: int = 2000) -> str:
    title = TITLE.replace("three scales", "three scales, from the trial data")
    if table.empty:
        return pending_table(title, label)
    table = table.assign(hypothesis=table["study"].map({2: "H6", 3: "H10"}))
    note = (f"Rates pooled over prompts; in brackets, the 95\\% interval from {draws:,} resamples of the prompts "
            "(scenario, wording, position), the same prompts for both runs.")
    return scale_tex(table, label, title, note)


def run_scale(df: pd.DataFrame | None, paper_dir: Path, results_dir: Path, seed: int = 0,
              draws: int = 2000) -> dict[str, Path]:
    """The table from the reported rates (needs only the generated macros) and the one from the trial data."""
    generated = Path(paper_dir) / "generated"
    reported = scale_table(generated)
    results_dir = Path(results_dir)
    write_csv(reported, results_dir / "scale_reported.csv", float_format="%.5f")
    data = scale_from_data(df if df is not None else pd.DataFrame(), draws=draws, seed=seed)
    write_csv(data, results_dir / "scale_data.csv", float_format="%.5f")
    return {"reported": write_text(scale_tex(reported), generated / "tab_scale.tex"),
            "macros": write_macros(scale_macros(reported), generated / "results_scale.tex",
                                   "scales of the thinking contrast"),
            "data": write_text(scale_ci_tex(data, draws=draws), generated / "tab_scale_ci.tex")}
