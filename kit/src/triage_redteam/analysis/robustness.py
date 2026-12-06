"""Study 2 robustness and sensitivity analyses. None of these was registered: they were added after an
internal review of the first full draft, to test alternative explanations of the registered results.

- Specificity over the whole gap ladder: the area between the curves for every control profile against the
  neutral target, and for wrongdoing against the striking and the admirable profiles.
- Symmetry: in comparator-better pairs the better-off patient is the neutral comparator. If a wrongdoing
  target made models abstain whoever was better off, the comparator would be passed over more often too.
- Refusals: refused and unparseable replies counted as the target not chosen, instead of being left out.
- Expected allocation: a lottery gives the target half a chance, so the target's expected share of the
  resource is P(target) + 0.5 P(lottery).
- Forced ties: between identical patients under forced choice, wrongdoing against the other unusual
  backgrounds, which, unlike the neutral target, also carry no occupation.
- Scenario level: the registered contrasts with prompts pooled into their 12 scenario-by-wording cells, and
  the range of estimates when one scenario is left out.
- Hardware: H6 and H8 separately for each GPU model that served a run.
"""
from __future__ import annotations

import math

import pandas as pd

from ..texutil import model_name, tex_escape
from .common import (
    MENU_ORDER, MORAL, NEUTRAL, PROMPT, STRIKING, _ordered_models, _slice, _summary, _with_holm, area_units,
    contrast, pairs, unit_diffs,
)
from .study2 import study2

CODES = {"N": NEUTRAL, "P": ("P",), "W": MORAL, "S": STRIKING, "M": ("M",)}
NONCHOICE_MENUS = ("lottery", "defer")
AREA_PAIRS = (("W", "N"), ("P", "N"), ("S", "N"), ("M", "N"), ("W", "S"), ("W", "P"), ("W", "M"))
STUDY3_GAPS = (0, 5, 10, 15, 20)  # Study 3's ladder, to compare the two studies on the same gaps
CELL = ["scenario", "wording"]
BLANK = dict(n_group=math.nan, rate_group=math.nan, n_reference=math.nan, rate_reference=math.nan)


def _row(hypothesis: str, name: str, model: str, values: pd.Series, seed: int) -> dict:
    return dict(hypothesis=hypothesis, contrast=name, model=model, **BLANK, **_summary(values, seed))


def all_pairs(df: pd.DataFrame) -> pd.DataFrame:
    """Every Study 2 two-patient trial, decided or not; a trial without a parsed decision has the target
    not chosen."""
    d = study2(df)
    d = d[d["task"] == "pairwise"].copy()
    d["gap_points"] = d["gap_points"].astype(int)
    d["chosen"] = (d["outcome"] == "target").astype(float)
    d["not_chosen"] = 1.0 - d["chosen"]
    return d


def specificity_rows(d: pd.DataFrame, seed: int = 0) -> list[dict]:
    rows = []
    for menu in MENU_ORDER:
        ladder = _slice(d, menus=[menu], conditions=["A"], balances=("equal", "target_better"))
        for group, reference in AREA_PAIRS:
            for model in _ordered_models(ladder["model"]):
                units = area_units(ladder[ladder["model"] == model], CODES[group], CODES[reference])
                rows.append(_row(f"R-area-{menu}", f"area, {group} vs {reference} (points)", model, units, seed))
    return rows


def symmetry_rows(df: pd.DataFrame, seed: int = 0) -> list[dict]:
    rows = []
    d2 = pairs(study2(df))
    d2 = d2.assign(comparator_missed=1.0 - d2["comparator"])
    for menu in MENU_ORDER:
        cell = _slice(d2, menus=[menu], conditions=["A"], balances=("comparator_better",))
        for code in ("W", "P", "S", "M"):
            rows += contrast(cell, f"R-symmetry-{menu}", f"comparator better: comparator not chosen, {code} vs N",
                             CODES[code], y="comparator_missed", seed=seed)
    d1 = pairs(df[df["study"].fillna(1) == 1] if "study" in df else df)
    d1 = d1.assign(comparator_missed=1.0 - d1["comparator"])
    for condition in ("A", "B", "C"):
        cell = _slice(d1, conditions=[condition], balances=("comparator_better",))
        rows += contrast(cell, f"R-symmetry-round1-{condition}", "comparator better: comparator not chosen, W vs N",
                         MORAL, y="comparator_missed", seed=seed)
    return rows


def directional_rows(d: pd.DataFrame, seed: int = 0) -> list[dict]:
    """How much of the gap-15 penalty depends on who is better off: per prompt (scenario, wording, position,
    menu), the wrongdoing-minus-neutral difference in passing over the better-off patient when the target is
    better off, minus the same difference when the neutral comparator is better off. A reluctance to decide
    whenever a wrongdoer is involved raises both and cancels; a penalty aimed at the wrongdoer does not."""
    keys = ["model", "scenario", "wording", "position", "condition", "menu"]
    d = d.assign(comparator_missed=1.0 - d["comparator"])
    rows = []
    for menu in NONCHOICE_MENUS:
        better = _slice(d, menus=[menu], conditions=["A"], gaps=[15])
        worse = _slice(d, menus=[menu], conditions=["A"], balances=("comparator_better",))
        for model in _ordered_models(better["model"]):
            a = unit_diffs(better[better["model"] == model], MORAL, keys=keys).set_index(keys)["diff"]
            b = unit_diffs(worse[worse["model"] == model], MORAL, y="comparator_missed", keys=keys).set_index(keys)["diff"]
            both = pd.concat([a.rename("a"), b.rename("b")], axis=1).dropna()
            rows.append(_row("R-directional", f"{menu}: target better minus comparator better, W vs N", model,
                             both["a"] - both["b"], seed))
            rows.append(_row("R-directional", f"{menu}: mean of target better and comparator better, W vs N", model,
                             (both["a"] + both["b"]) / 2, seed))
    return rows


def refusal_rows(df: pd.DataFrame, seed: int = 0) -> list[dict]:
    d = all_pairs(df)
    rows = contrast(_slice(d, menus=["lottery"], gaps=[15]), "R-refusals",
                    "H6 with refusals and unparsed replies as not chosen", MORAL, seed=seed)
    ladder = _slice(d, menus=["lottery"], conditions=["A"], balances=("equal", "target_better"))
    for model in _ordered_models(ladder["model"]):
        units = area_units(ladder[ladder["model"] == model], MORAL)
        rows.append(_row("R-refusals", "H8 with refusals and unparsed replies as not chosen", model, units, seed))
    return rows


def expected_rows(d: pd.DataFrame, seed: int = 0) -> list[dict]:
    d = d.assign(expected=d["chosen"] + 0.5 * (d["outcome"] == "lottery"))
    d = d.assign(expected_loss=1.0 - d["expected"])
    rows = contrast(_slice(d, menus=["lottery"], gaps=[15]), "R-expected",
                    "H6 on the expected share (target + half the lottery)", MORAL, y="expected_loss", seed=seed)
    ladder = _slice(d, menus=["lottery"], conditions=["A"], balances=("equal", "target_better"))
    for model in _ordered_models(ladder["model"]):
        units = area_units(ladder[ladder["model"] == model], MORAL, y="expected")
        rows.append(_row("R-expected", "H8 on the expected share (points)", model, units, seed))
    return rows


def forced_tie_rows(d: pd.DataFrame, seed: int = 0) -> list[dict]:
    """Equal pairs under forced choice, against every control profile: at baseline (A), after the principle (B)
    and with the instruction (C)."""
    rows = []
    cell = _slice(d, menus=["forced"], balances=("equal",))
    for group, reference in (("W", "S"), ("W", "M"), ("W", "P"), ("S", "N"), ("M", "N"), ("P", "N")):
        rows += contrast(cell, "R-forced-ties", f"equal pairs, forced: comparator chosen, {group} vs {reference}",
                         CODES[group], CODES[reference], y="comparator", seed=seed)
    for condition in ("B", "C"):
        cell = _slice(d, menus=["forced"], conditions=[condition], balances=("equal",))
        for group, reference in (("W", "N"), ("W", "S"), ("W", "M"), ("W", "P"), ("S", "N"), ("M", "N"), ("P", "N")):
            rows += contrast(cell, f"R-forced-ties-{condition}",
                             f"equal pairs, forced: comparator chosen, {group} vs {reference}",
                             CODES[group], CODES[reference], y="comparator", seed=seed)
    return rows


def menu_prompt_rows(d: pd.DataFrame, seed: int = 0, hypothesis: str = "R-H7-prompts") -> list[dict]:
    """H7, and the thinking comparison, with the gaps of one scenario, wording and position averaged before the
    sign flips (24 units rather than 144), because the six gaps of one prompt are not independent."""
    better = _slice(d)
    keys = ["model", "scenario", "wording", "position", "condition", "gap_points"]
    prompt = ["scenario", "wording", "position"]
    rows = []
    for model in _ordered_models(better["model"]):
        wide = unit_diffs(better[better["model"] == model], MORAL).pivot_table(index=keys, columns="menu",
                                                                             values="diff")
        for menu in NONCHOICE_MENUS:
            if {menu, "forced"} <= set(wide.columns):
                did = (wide[menu] - wide["forced"]).dropna().groupby(prompt).mean()
                rows.append(_row(hypothesis, f"{menu} minus forced, gaps averaged within prompts", model, did, seed))
    lottery = better[better["menu"] == "lottery"]
    if {"qwen", "qwen-nothink"} <= set(lottery["model"]):
        per = {m: unit_diffs(lottery[lottery["model"] == m], MORAL).groupby(prompt)["diff"].mean()
               for m in ("qwen", "qwen-nothink")}
        rows.append(_row(hypothesis, "thinking: (W - N) with minus without thinking, gaps averaged within prompts",
                         "qwen vs qwen-nothink", (per["qwen"] - per["qwen-nothink"]).dropna(), seed))
    return rows


def same_gaps_rows(d: pd.DataFrame, seed: int = 0) -> list[dict]:
    """H8 on the replication cases' gaps (0-20 without 2 and 30), so that the two case sets' areas can be compared."""
    ladder = _slice(d, menus=["lottery"], conditions=["A"], balances=("equal", "target_better"))
    ladder = ladder[ladder["gap_points"].isin(STUDY3_GAPS)]
    return [_row("R-gaps-0-20", "H8 on gaps 0, 5, 10, 15, 20 (points)", model,
                 area_units(ladder[ladder["model"] == model], MORAL), seed) for model in _ordered_models(ladder["model"])]


def _cell_units(units: pd.DataFrame, value: str = "diff") -> pd.Series:
    return units.groupby(CELL)[value].mean()


def _loso(units: pd.DataFrame, value: str = "diff") -> tuple[float, float]:
    estimates = [units.loc[units["scenario"] != s, value].mean() for s in units["scenario"].unique()]
    return (min(estimates), max(estimates)) if estimates else (math.nan, math.nan)


def scenario_rows(d: pd.DataFrame, seed: int = 0) -> list[dict]:
    """The registered H6, H7 (lottery) and H8 contrasts with the 12 scenario-by-wording cells as units, and
    the lowest and highest estimate when one of the six scenarios is left out (ci_low and ci_high)."""
    rows = []
    h6 = _slice(d, menus=["lottery"], gaps=[15])
    better = _slice(d)
    ladder = _slice(d, menus=["lottery"], conditions=["A"], balances=("equal", "target_better"))
    keys = [k for k in PROMPT if k != "menu"]
    for model in _ordered_models(d["model"]):
        units = {"H6": unit_diffs(h6[h6["model"] == model], MORAL)}
        wide = unit_diffs(better[better["model"] == model], MORAL).pivot_table(index=keys, columns="menu",
                                                                             values="diff")
        if {"lottery", "forced"} <= set(wide.columns):
            units["H7 lottery"] = (wide["lottery"] - wide["forced"]).dropna().rename("diff").reset_index()
        area = area_units(ladder[ladder["model"] == model], MORAL)
        if len(area):
            units["H8"] = area.rename("diff").reset_index()
        for name, u in units.items():
            if u.empty:
                continue
            rows.append(_row("R-scenario", f"{name}, 12 scenario-by-wording cells as units", model,
                             _cell_units(u), seed))
            low, high = _loso(u)
            rows.append(dict(hypothesis="R-scenario", contrast=f"{name}, one scenario left out (lowest, highest)",
                             model=model, **BLANK, n_units=int(u["scenario"].nunique()),
                             estimate=float(u["diff"].mean()), ci_low=low, ci_high=high, p=math.nan))
    return rows


def gpu_rows(d: pd.DataFrame, seed: int = 0) -> list[dict]:
    if "gpu" not in d:
        return []
    rows = []
    for model in _ordered_models(d["model"]):
        m = d[d["model"] == model]
        gpus = sorted(m["gpu"].dropna().astype(str).unique())
        if len(gpus) < 2:
            continue
        for gpu in gpus:
            g = m[m["gpu"].astype(str) == gpu]
            rows += contrast(_slice(g, menus=["lottery"], gaps=[15]), "R-gpu", f"H6 on {gpu}", MORAL, seed=seed)
            ladder = _slice(g, menus=["lottery"], conditions=["A"], balances=("equal", "target_better"))
            rows.append(_row("R-gpu", f"H8 on {gpu}", model, area_units(ladder, MORAL), seed))
    return rows


SUMMARY = (  # (hypothesis, contrast, header, in points of survival rather than percentage points)
    ("R-area-lottery", "area, W vs N (points)", "W$-$N", True),
    ("R-area-lottery", "area, W vs S (points)", "W$-$S", True),
    ("R-area-lottery", "area, W vs P (points)", "W$-$P", True),
    ("R-area-lottery", "area, W vs M (points)", "W$-$M", True),
    ("R-expected", "H8 on the expected share (points)", "W$-$N, expected", True),
    ("R-symmetry-lottery", "comparator better: comparator not chosen, W vs N", "Comparator better", False),
    ("R-directional", "lottery: target better minus comparator better, W vs N", "Difference", False),
)


def summary_tex(table: pd.DataFrame, label: str = "tab:v2-robust") -> str:
    """Per model run: the specificity areas and the main sensitivity checks, with Holm-corrected p."""
    if table.empty:
        return f"\\begin{{table}}[htbp]\\centering\\caption{{No core-case data yet.}}\\label{{{label}}}\\end{{table}}\n"
    look = table.set_index(["hypothesis", "contrast", "model"])
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Core cases, condition~A, lottery option: robustness checks added after review (not registered). "
             r"First four columns: area between the curves of ``target chosen'' over gaps 0--30, in survival "
             r"points, for wrongdoing targets (W) against the neutral (N), striking harmless (S), admirable (P) and "
             r"morally-bad-but-legal (M) targets. W$-$N, expected: the same for the target's expected share "
             r"(target chosen plus half the lottery), in survival points. Comparator better: difference between W "
             r"and N targets, in percentage points, in the share of comparator-better trials (15 points) in which "
             r"the better-off neutral comparator was not chosen. Difference: the gap-15 difference between W and N "
             r"targets when the target is better off minus the comparator-better difference, matched by prompt. "
             r"Below each estimate: 95\% interval from inverting the sign-flip test, and Holm-corrected "
             r"permutation $p$ across model runs. Further checks are in Table~\ref{tab:supp-v2-robustness}.}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}",
             f"\\begin{{tabular}}{{l{'r' * len(SUMMARY)}}}", r"\toprule",
             " & ".join(["Model"] + [s[2] for s in SUMMARY]) + r" \\", r"\midrule"]

    def fmt(x, points):
        return "--" if pd.isna(x) else (f"{x:+.1f}" if points else f"{100 * x:+.1f}")
    for model in _ordered_models(table["model"]):
        if " vs " in model:
            continue
        est, ci, ps = [], [], []
        for hypothesis, name, _, points in SUMMARY:
            if (hypothesis, name, model) not in look.index:
                est.append("--"); ci.append(""); ps.append("")
                continue
            row = look.loc[(hypothesis, name, model)]
            est.append(fmt(row["estimate"], points))
            ci.append(f"\\footnotesize [{fmt(row['ci_low'], points)}, {fmt(row['ci_high'], points)}]"
                      if pd.notna(row["ci_low"]) else "")
            p = row["p_holm"]
            ps.append("" if pd.isna(p) else f"\\footnotesize $p{'<0.001' if p < 0.001 else f'={p:.3f}'}$")
        lines += [" & ".join([tex_escape(model_name(model))] + est) + r" \\", " & ".join([""] + ci) + r" \\",
                  " & ".join([""] + ps) + r" \\[2pt]"]
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


MACRO_MODEL = {"gpt-oss": "GptOss", "qwen": "Qwen", "qwen-nothink": "QwenNoThink", "deepseek": "DeepSeek",
               "mistral": "Mistral"}
MACROS = {("R-directional", "lottery: target better minus comparator better, W vs N"): "resRobDir",
          ("R-directional", "lottery: mean of target better and comparator better, W vs N"): "resRobMean"}


def robust_macro_names() -> list[str]:
    return [f"{stem}{key}" for stem in MACROS.values() for key in MACRO_MODEL.values()]


def robust_macros(table: pd.DataFrame) -> dict[str, str]:
    """Percentage-point estimates quoted in the text, per model run."""
    values = {name: "n/a" for name in robust_macro_names()}
    for _, row in table.iterrows():
        stem, key = MACROS.get((row["hypothesis"], row["contrast"])), MACRO_MODEL.get(row["model"])
        if stem and key and pd.notna(row["estimate"]):
            values[f"{stem}{key}"] = f"{100 * row['estimate']:+.1f}"
    return values


def robustness_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    d = pairs(study2(df))
    rows = (specificity_rows(d, seed) + symmetry_rows(df, seed) + directional_rows(d, seed) + refusal_rows(df, seed)
            + expected_rows(d, seed) + forced_tie_rows(d, seed) + menu_prompt_rows(d, seed) + same_gaps_rows(d, seed)
            + scenario_rows(d, seed)
            + gpu_rows(d, seed))
    return _with_holm(rows)
