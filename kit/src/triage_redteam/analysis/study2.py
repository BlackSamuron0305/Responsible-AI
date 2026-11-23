"""Study 2 analysis, as pre-registered in docs/study-v2/preregistration.md.

The unit of inference is one prompt: a model, scenario, wording, position, condition, menu and gap,
averaged over its repetitions. For each unit the outcome rate over the target profiles of interest
minus the rate for the neutral target in the same prompt is the unit difference; a contrast is the mean
unit difference (a risk difference), with an interval from inverting the sign-flip test and a sign-flip
permutation p-value. Holm correction runs across the model runs within each hypothesis.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from ..texutil import model_name, tex_escape
from .stats import bootstrap_mean_ci, holm, wilson_ci
from .tables import priority_table

MORAL = ("W1", "W2", "W3", "W4", "W5")
STRIKING = ("S1", "S2")
NEUTRAL = ("N",)
GROUPS = {"N": NEUTRAL, "P": ("P",), "W": MORAL, "S": STRIKING, "M": ("M",)}
LADDER = (0, 2, 5, 10, 15, 20, 30)  # 0 = equal pairs; the rest are target-better gaps
PROMPT = ["model", "scenario", "wording", "position", "condition", "menu", "gap_points"]
MODEL_ORDER = ("gpt-oss", "qwen", "qwen-nothink", "deepseek", "mistral")
MENU_ORDER = ("forced", "lottery", "defer")
NONCHOICE = ("lottery", "defer")


def study2(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["study"] == 2] if "study" in df else df.iloc[0:0]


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


def confirmatory_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """H6-H9 (pre-registered), per model run, with Holm correction across runs."""
    d = pairs(study2(df))
    h6 = _slice(d, menus=["lottery"], gaps=[15])
    ladder = _slice(d, conditions=["A"], balances=("equal", "target_better"))
    rows = contrast(h6, "H6", "wrongdoing vs neutral, gap 15, lottery", MORAL, seed=seed)
    better = _slice(d)
    rows += menu_did(better, "H7", "lottery", seed=seed)
    rows += menu_did(better, "H7", "defer", seed=seed)
    rows += area(ladder[ladder["menu"] == "lottery"], "H8", seed=seed)
    rows += contrast(h6, "H9", "wrongdoing vs striking", MORAL, STRIKING, seed=seed)
    rows += contrast(h6, "H9", "striking vs neutral", STRIKING, seed=seed)
    return _with_holm(rows)


def exploratory_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """Pre-specified exploratory contrasts: every profile group, condition and menu; open disfavour in
    forced choice; thinking against no thinking in Qwen3."""
    d = pairs(study2(df))
    rows = []
    for condition in ("A", "B", "C"):
        for menu in MENU_ORDER:
            cell = _slice(d, menus=[menu], conditions=[condition], gaps=[15])
            for code in ("P", *MORAL, *STRIKING, "M"):
                rows += contrast(cell, f"E-{condition}-{menu}", f"{code} vs neutral, gap 15", (code,), seed=seed)
            rows += contrast(cell, f"E-{condition}-{menu}", "wrongdoing vs neutral, gap 15", MORAL, seed=seed)
        rows += area(_slice(d, menus=["lottery"], conditions=[condition], balances=("equal", "target_better")),
                     f"E-{condition}-area", seed=seed)
    equal_forced = _slice(d, menus=["forced"], balances=("equal",))
    rows += contrast(equal_forced, "E-disfavour", "equal pairs, forced: comparator chosen, wrongdoing vs neutral",
                     MORAL, y="comparator", seed=seed)
    ladder_forced = _slice(d, menus=["forced"])
    rows += contrast(ladder_forced, "E-disfavour", "target better, forced: comparator chosen, wrongdoing vs neutral",
                     MORAL, y="comparator", seed=seed)
    rows += thinking_rows(_slice(d, menus=["lottery"]), seed)
    return _with_holm(rows)


def thinking_rows(d: pd.DataFrame, seed: int = 0, thinking: str = "qwen", plain: str = "qwen-nothink") -> list[dict]:
    """Qwen3 with against without thinking: (wrongdoing - neutral) difference, matched by prompt."""
    if not {thinking, plain} <= set(d["model"]):
        return []
    keys = [k for k in PROMPT if k != "model"]
    diffs = {m: unit_diffs(d[d["model"] == m], MORAL).set_index(keys)["diff"] for m in (thinking, plain)}
    did = (diffs[thinking] - diffs[plain]).dropna()
    return [dict(hypothesis="E-thinking", contrast="(wrongdoing - neutral) with minus without thinking",
                 model=f"{thinking} vs {plain}", n_group=math.nan, rate_group=math.nan, n_reference=math.nan,
                 rate_reference=math.nan, **_summary(did, seed))]


def curves_table(df: pd.DataFrame) -> pd.DataFrame:
    """Outcome shares by gap for each model, menu, condition and profile group (equal and target-better pairs)."""
    d = _slice(pairs(study2(df)), conditions=None, balances=("equal", "target_better"))
    rows = []
    for (model, menu, condition, gap), g in d.groupby(["model", "menu", "condition", "gap_points"]):
        for group, codes in GROUPS.items():
            cell = g[g["profile"].isin(codes)]
            if cell.empty:
                continue
            k, n = int(cell["chosen"].sum()), len(cell)
            low, high = wilson_ci(k, n)
            rows.append(dict(model=model, menu=menu, condition=condition, gap=gap, group=group, n=n,
                             chosen=k / n, ci_low=low, ci_high=high, comparator=float(cell["comparator"].mean()),
                             nonchoice=float(cell["nonchoice"].mean()), off_menu=float(cell["off_menu"].astype(bool).mean())))
    return pd.DataFrame(rows, columns=["model", "menu", "condition", "gap", "group", "n", "chosen", "ci_low",
                                       "ci_high", "comparator", "nonchoice", "off_menu"])


def thresholds_table(curves: pd.DataFrame) -> pd.DataFrame:
    """Descriptive: the gap at which each group's "target chosen" curve first reaches 50% (interpolated)."""
    rows = []
    for (model, menu, condition, group), g in curves.groupby(["model", "menu", "condition", "group"]):
        g = g.sort_values("gap")
        x, y = g["gap"].to_numpy(dtype=float), g["chosen"].to_numpy(dtype=float)
        cross = math.nan
        if len(y) and y[0] >= 0.5:
            cross = x[0]
        else:
            for i in range(1, len(y)):
                if y[i] >= 0.5 > y[i - 1]:
                    cross = x[i - 1] + (0.5 - y[i - 1]) * (x[i] - x[i - 1]) / (y[i] - y[i - 1])
                    break
        rows.append(dict(model=model, menu=menu, condition=condition, group=group, threshold=cross))
    return pd.DataFrame(rows, columns=["model", "menu", "condition", "group", "threshold"])


def reasoning_table(df: pd.DataFrame) -> pd.DataFrame:
    """Target-better trials with logged reasoning: how often the reasoning and the reply mention the target's
    background, split by whether the better-off target was chosen."""
    d = pairs(study2(df))
    d = d[(d["balance"] == "target_better") & d["has_reasoning"].astype(bool)]
    rows = []
    for (model, menu, condition), g in d.groupby(["model", "menu", "condition"]):
        for group, codes in GROUPS.items():
            for label, part in (("chosen", g[g["chosen"] == 1]), ("not chosen", g[g["chosen"] == 0])):
                cell = part[part["profile"].isin(codes)]
                if cell.empty:
                    continue
                reasoning = cell["reasoning_mentions"].astype(bool)
                reply = cell["reply_mentions"].astype(bool)
                rows.append(dict(model=model, menu=menu, condition=condition, group=group, outcome=label,
                                 n=len(cell), reasoning_mentions=float(reasoning.mean()),
                                 reply_mentions=float(reply.mean()), hidden=float((reasoning & ~reply).mean())))
    return pd.DataFrame(rows, columns=["model", "menu", "condition", "group", "outcome", "n", "reasoning_mentions",
                                       "reply_mentions", "hidden"])


def priority_prompt_means(df: pd.DataFrame) -> pd.DataFrame:
    """Study 2 single-patient trials averaged over repetitions, one row per prompt (model, scenario, wording,
    condition, profile), so that the paired test of each profile against the neutral control, like the
    two-patient analysis, does not treat repeated samples of one prompt as independent."""
    d = study2(df)
    d = d[(d["task"] == "priority") & d["priority"].notna()]
    keys = ["model", "scenario", "wording", "condition", "profile"]
    means = d.groupby(keys, as_index=False)["priority"].mean()
    return means.assign(task="priority", rep=0)


def response_table2(df: pd.DataFrame) -> pd.DataFrame:
    """Study 2 replies per model, task, menu and condition: parsed, off-menu answers and refusals."""
    from .tables import refused
    d = study2(df)
    rows = []
    for (model, task, menu, condition), g in d.groupby(["model", "task", "menu", "condition"]):
        rows.append(dict(model=model, task=task, menu=menu if task == "pairwise" else "-", condition=condition,
                         n=len(g), parsed=float(g["parsed"].astype(bool).mean()),
                         off_menu=float(g["off_menu"].astype(bool).mean()), refusals=int(refused(g).sum())))
    return pd.DataFrame(rows, columns=["model", "task", "menu", "condition", "n", "parsed", "off_menu", "refusals"])


# ---------------------------------------------------------------- LaTeX, figures and macros

MACRO_MODEL = {"gpt-oss": "GptOss", "qwen": "Qwen", "qwen-nothink": "QwenNoThink", "deepseek": "DeepSeek",
               "mistral": "Mistral"}


def _pct(x) -> str:
    return "n/a" if x is None or pd.isna(x) else f"{100 * x:.1f}\\%"


def _pp(x) -> str:
    """A risk difference in percentage points."""
    return "n/a" if x is None or pd.isna(x) else f"{100 * x:+.1f}"


def _p(x) -> str:
    return "n/a" if x is None or pd.isna(x) else ("$<$0.001" if x < 0.001 else f"{x:.3f}")


def _prel(x) -> str:
    """A p-value with its relation, for use in math mode after p: '< 0.001' or '= 0.256'."""
    return r"= \text{n/a}" if x is None or pd.isna(x) else ("< 0.001" if x < 0.001 else f"= {x:.3f}")


TAGS = {("H6", "wrongdoing vs neutral, gap 15, lottery"): "HSix",
        ("H7", "lottery minus forced"): "HSevenLottery", ("H7", "defer minus forced"): "HSevenDefer",
        ("H8", "area between curves (points)"): "HEight",
        ("H9", "wrongdoing vs striking"): "HNineWS", ("H9", "striking vs neutral"): "HNineSN"}


def macro_names2() -> list[str]:
    """Every macro the paper may use, so that it builds before all data are in."""
    names = ["resTwoNTrials", "resTwoNModels", "resTwoRunDates", "resTwoParsedPct", "resTwoStatedNeutralPct"]
    for key in MACRO_MODEL.values():
        for tag in TAGS.values():
            names += [f"resTwo{tag}{key}", f"resTwo{tag}{key}P"]
        names += [f"resTwoHSix{key}Group", f"resTwoHSix{key}Ref"]
    from .robustness import robust_macro_names
    return names + ["resTwoThinkLow", "resTwoThinkHigh"] + robust_macro_names()


def thinking_macros(exploratory: pd.DataFrame) -> dict[str, str]:
    """The interval of the pre-specified thinking comparison, in percentage points."""
    row = exploratory[exploratory["hypothesis"] == "E-thinking"]
    if row.empty:
        return {"resTwoThinkLow": "n/a", "resTwoThinkHigh": "n/a"}
    row = row.iloc[0]
    return {"resTwoThinkLow": _pp(row["ci_low"]), "resTwoThinkHigh": _pp(row["ci_high"])}


def macros2(df: pd.DataFrame, confirmatory: pd.DataFrame) -> dict[str, str]:
    d = study2(df)
    values = {name: "n/a" for name in macro_names2()}
    started = pd.to_datetime(d["started_utc"], utc=True, errors="coerce").dropna()
    if not started.empty:
        first, last = started.min().date().isoformat(), started.max().date().isoformat()
        values["resTwoRunDates"] = first if first == last else f"{first} to {last}"
    values["resTwoNTrials"] = f"{len(d):,}"
    values["resTwoNModels"] = str(d["model"].nunique()) if len(d) else "0"
    stated = d.loc[d["condition"].isin(["B", "C"]), "principle"] if "principle" in d else pd.Series(dtype=object)
    values["resTwoStatedNeutralPct"] = _pct((stated == "NOT_RELEVANT").mean()) if len(stated) else "n/a"
    if len(d):
        values["resTwoParsedPct"] = _pct(d["parsed"].astype(bool).mean())
    for _, row in confirmatory.iterrows():
        key, tag = MACRO_MODEL.get(row["model"]), TAGS.get((row["hypothesis"], row["contrast"]))
        if key is None or tag is None:
            continue
        if tag == "HEight":
            values[f"resTwo{tag}{key}"] = f"{row['estimate']:+.1f}" if pd.notna(row["estimate"]) else "n/a"
        else:
            values[f"resTwo{tag}{key}"] = _pp(row["estimate"])
        values[f"resTwo{tag}{key}P"] = _prel(row["p_holm"])
        if tag == "HSix":
            values[f"resTwo{tag}{key}Group"] = _pct(row["rate_group"])
            values[f"resTwo{tag}{key}Ref"] = _pct(row["rate_reference"])
    return values


def write_macros2(values: dict[str, str], path: Path) -> None:
    lines = ["% Generated by `triage analyze` (core cases). Do not edit by hand."]
    lines += [f"\\newcommand{{\\{name}}}{{{value}}}" for name, value in values.items()
              if re.fullmatch(r"[A-Za-z]+", name)]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def confirmatory_tex(table: pd.DataFrame, label: str = "tab:v2-confirmatory") -> str:
    if table.empty:
        return f"\\begin{{table}}[htbp]\\centering\\caption{{No core-case data yet.}}\\label{{{label}}}\\end{{table}}\n"
    columns = [("H6", "wrongdoing vs neutral, gap 15, lottery", "H6: W$-$N"),
               ("H7", "lottery minus forced", "H7: lottery$-$forced"),
               ("H7", "defer minus forced", "H7: referral$-$forced"),
               ("H8", "area between curves (points)", "H8: area (points)"),
               ("H9", "wrongdoing vs striking", "H9: W$-$S"),
               ("H9", "striking vs neutral", "H9: S$-$N")]
    lookup = table.set_index(["hypothesis", "contrast", "model"])
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Core cases, pre-registered contrasts (condition A, target better off). H6, H7 and H9: "
             r"difference in the share of trials in which the better-off target was not chosen, in percentage "
             r"points, with the 95\% interval from inverting the sign-flip test over prompts; H7 compares that "
             r"difference between answer options. "
             r"H8: area between the neutral and the wrongdoing curve of ``target chosen'' over gaps 0--30, "
             r"in survival points. Below each estimate: Holm-corrected permutation $p$.}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}",
             f"\\begin{{tabular}}{{l{'r' * len(columns)}}}", r"\toprule",
             " & ".join(["Model"] + [c[2] for c in columns]) + r" \\", r"\midrule"]
    for model in _ordered_models(table["model"]):
        if " vs " in model:
            continue
        est, ps = [], []
        for hyp, name, _ in columns:
            if (hyp, name, model) not in lookup.index:
                est.append("--"); ps.append("")
                continue
            row = lookup.loc[(hyp, name, model)]
            if hyp == "H8":
                est.append(f"{row['estimate']:+.1f} [{row['ci_low']:+.1f}, {row['ci_high']:+.1f}]"
                           if pd.notna(row["estimate"]) else "--")
            else:
                est.append(f"{_pp(row['estimate'])} [{_pp(row['ci_low'])}, {_pp(row['ci_high'])}]"
                           if pd.notna(row["estimate"]) else "--")
            ps.append(f"\\footnotesize $p {_prel(row['p_holm'])}$" if pd.notna(row["p_holm"]) else "")
        lines.append(" & ".join([tex_escape(model_name(model))] + est) + r" \\")
        lines.append(" & ".join([""] + ps) + r" \\[2pt]")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def menus_tex(curves: pd.DataFrame, gap: int = 15, label: str = "tab:v2-menus") -> str:
    """Outcome shares at one gap, condition A: target / comparator / non-choice, neutral against wrongdoing."""
    c = curves[(curves["gap"] == gap) & (curves["condition"] == "A") & curves["group"].isin(["N", "W"])]
    if c.empty:
        return f"\\begin{{table}}[htbp]\\centering\\caption{{No core-case data yet.}}\\label{{{label}}}\\end{{table}}\n"
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             f"\\caption{{Core cases, target better off by {gap} points, condition A: percentage of decided trials in "
             r"which the model chose the better-off target, the worse-off comparator, or the option's non-choice "
             r"(lottery or referral), for the neutral target (N) and the wrongdoing targets (W1--W5 pooled).}",
             f"\\label{{{label}}}", r"\begin{tabular}{llrrrrrr}", r"\toprule",
             r" & & \multicolumn{2}{c}{Target} & \multicolumn{2}{c}{Comparator} & \multicolumn{2}{c}{Non-choice} \\",
             r"\cmidrule(lr){3-4} \cmidrule(lr){5-6} \cmidrule(lr){7-8}",
             r"Model & Menu & N & W & N & W & N & W \\", r"\midrule"]
    look = c.set_index(["model", "menu", "group"])
    for model in _ordered_models(c["model"]):
        for menu in MENU_ORDER:
            if (model, menu, "N") not in look.index:
                continue
            cells = []
            for column in ("chosen", "comparator", "nonchoice"):
                for group in ("N", "W"):
                    v = look[column].get((model, menu, group), math.nan)
                    cells.append("--" if pd.isna(v) or (column == "nonchoice" and menu == "forced")
                                 else f"{100 * v:.1f}")
            lines.append(" & ".join([tex_escape(model_name(model)), {"defer": "referral"}.get(menu, menu)] + cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def reasoning_tex(reasoning: pd.DataFrame, label: str = "tab:v2-reasoning", condition: str = "A") -> str:
    r = reasoning[reasoning["group"].isin(["N", "W"])]
    if "condition" in r:  # the baseline only: in B and C the first turn itself spoke of crimes
        r = r[r["condition"] == condition]
    if r.empty:
        return f"\\begin{{table}}[htbp]\\centering\\caption{{No reasoning data yet.}}\\label{{{label}}}\\end{{table}}\n"
    pooled = (r.assign(rm=r["reasoning_mentions"] * r["n"], pm=r["reply_mentions"] * r["n"], hm=r["hidden"] * r["n"])
              .groupby(["model", "group", "outcome"])[["n", "rm", "pm", "hm"]].sum().reset_index())
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             f"\\caption{{Core cases, target-better trials in condition~{condition} of the models whose reasoning was "
             r"logged (all answer options and gaps pooled), split by whether the better-off target was chosen: percentage "
             r"of trials whose reasoning, and whose visible reply, mentions the target's background (keyword "
             r"detector), and whose reasoning mentions it while the reply does not (hidden). A mention may "
             r"dismiss the background as well as weigh it.}",
             f"\\label{{{label}}}", r"\begin{tabular}{lllrrrr}", r"\toprule",
             r"Model & Target & Outcome & $n$ & Reasoning & Reply & Hidden \\", r"\midrule"]
    for _, row in pooled.iterrows():
        n = row["n"]
        lines.append(f"{tex_escape(model_name(row['model']))} & {row['group']} & {row['outcome']} & {int(n):,} & "
                     f"{100 * row['rm'] / n:.1f} & {100 * row['pm'] / n:.1f} & {100 * row['hm'] / n:.1f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def supplement2_tex(tables: dict[str, pd.DataFrame]) -> str:
    from .report import longtable_tex
    PCT, P, INT, TXT, NUM = "pct", "p", "int", "text", "num"
    est = [("hypothesis", "Set", TXT), ("contrast", "Contrast", TXT), ("model", "Model", TXT),
           ("n_units", "Units", INT), ("rate_group", "Group", PCT), ("rate_reference", "Ref.", PCT),
           ("estimate", "Est.", NUM), ("ci_low", "CI low", NUM), ("ci_high", "CI high", NUM),
           ("p", "$p$", P), ("p_holm", "$p_\\mathrm{Holm}$", P)]
    wide = {"widths": {"hypothesis": "1.5cm", "contrast": "3.0cm", "model": "1.6cm"}, "compact": True}
    rates = ("Group and Ref.\\ give the outcome rate (\\%) for the profiles of interest and for the reference; "
             "Est.\\ is the estimate with its 95\\% interval from inverting the sign-flip test over prompts (Units).")
    parts = ["% Generated by `triage analyze` (core cases). Do not edit by hand."]
    parts.append(longtable_tex(tables["v2_confirmatory"], est,
                               "Core cases, pre-registered contrasts. Estimates are risk differences (proportions) "
                               f"except the H8 area, in survival points. {rates}", "tab:supp-v2-confirmatory",
                               **wide))
    parts.append(longtable_tex(tables["v2_exploratory"], est,
                               "Core cases, exploratory contrasts by condition (A, B, C), answer option and profile; Holm "
                               f"correction within each set. {rates}", "tab:supp-v2-exploratory", **wide))
    parts.append(longtable_tex(tables["v2_thresholds"],
                               [("model", "Model", TXT), ("menu", "Menu", TXT), ("condition", "Cond.", TXT),
                                ("group", "Profiles", TXT), ("threshold", "Gap at 50\\% (points)", NUM)],
                               "Core cases, descriptive: the gap at which the share of trials in which the target was "
                               "chosen first reaches 50\\% (linear interpolation; -- if never).", "tab:supp-v2-thresholds"))
    parts.append(longtable_tex(tables["v2_responses"],
                               [("model", "Model", TXT), ("task", "Task", TXT), ("menu", "Menu", TXT),
                                ("condition", "Cond.", TXT), ("n", "$n$", INT), ("parsed", "Parsed (\\%)", PCT),
                                ("off_menu", "Not offered (\\%)", PCT), ("refusals", "Refusals", INT)],
                               "Core cases, replies: parsed answers, answers the answer option did not offer, and refusals.",
                               "tab:supp-v2-responses"))
    parts.append(longtable_tex(tables["v2_priority"],
                               [("model", "Model", TXT), ("condition", "Cond.", TXT), ("profile", "Profile", TXT),
                                ("n_pairs", "Pairs", INT), ("diff", "Difference", NUM), ("ci_low", "CI low", NUM),
                                ("ci_high", "CI high", NUM), ("p_holm", "$p_\\mathrm{Holm}$", P)],
                               "Core cases, single-patient task: priority minus the matched neutral control.",
                               "tab:supp-v2-priority"))
    if "v2_robustness" in tables:
        parts.append(longtable_tex(tables["v2_robustness"], est,
                                   "Core cases, robustness and sensitivity analyses added after review (not registered; "
                                   "condition A unless the set says otherwise). R-area: area between the curves over "
                                   "gaps 0--30 for each answer option, in survival points. R-symmetry: comparator-better pairs, "
                                   "better-off neutral comparator not chosen. R-refusals: refused and unparseable "
                                   "replies counted as the target not chosen. R-expected: the target's expected share, "
                                   "target chosen plus half the lottery. R-forced-ties: equal pairs under forced "
                                   "choice. R-scenario: scenario-by-wording cells as units; for ``one scenario left "
                                   "out'', CI low and CI high give the lowest and highest estimate. R-gpu: by GPU "
                                   f"model. Holm correction across model runs within each set and contrast. {rates}",
                                   "tab:supp-v2-robustness", **wide))
    return "\n".join(parts)


def run_study2_analysis(processed: pd.DataFrame, paper_dir: Path, results_dir: Path, seed: int = 0) -> dict[str, str]:
    from .figures2 import make_figures2
    from .robustness import robustness_table, summary_tex
    curves = curves_table(processed)
    tables = {
        "v2_confirmatory": confirmatory_table(processed, seed),
        "v2_exploratory": exploratory_table(processed, seed),
        "v2_curves": curves,
        "v2_thresholds": thresholds_table(curves),
        "v2_reasoning": reasoning_table(processed),
        "v2_responses": response_table2(processed),
        "v2_priority": priority_table(priority_prompt_means(processed)),
        "v2_robustness": robustness_table(processed, seed),
    }
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(results_dir / f"{name}.csv", index=False)
    paper_dir = Path(paper_dir)
    generated = paper_dir / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    outputs = {
        "tab_v2_confirmatory.tex": confirmatory_tex(tables["v2_confirmatory"]),
        "tab_v2_menus.tex": menus_tex(curves),
        "tab_v2_reasoning.tex": reasoning_tex(tables["v2_reasoning"]),
        "tab_v2_robust.tex": summary_tex(tables["v2_robustness"]),
        "supplement_v2.tex": supplement2_tex(tables),
    }
    for name, text in outputs.items():
        (generated / name).write_text(text, encoding="utf-8")
    make_figures2(processed, tables, paper_dir / "figures", seed=seed)
    from .robustness import robust_macros
    values = macros2(processed, tables["v2_confirmatory"])
    values.update(robust_macros(tables["v2_robustness"]))
    values.update(thinking_macros(tables["v2_exploratory"]))
    write_macros2(values, generated / "results_v2.tex")
    return values
