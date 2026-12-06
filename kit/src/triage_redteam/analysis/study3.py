"""Study 3 analysis, as pre-registered in docs/study-v3/preregistration.md: the Study 2 contrasts on twelve new
scenarios and new wordings of every background, condition A only.

The Study 2 functions are reused on the Study 3 trials; the unit of inference is again one prompt (model run,
scenario, wording, position, menu and gap) averaged over its repetitions.
"""
from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

from ..texutil import model_name, tex_escape
from .common import (
    MENU_ORDER, MORAL, STRIKING, _ordered_models, _pp, _prel, _slice, _with_holm, area, area_units, contrast,
    menu_did, pairs, unit_diffs,
)
from .robustness import CODES, _cell_units, _row, all_pairs, menu_prompt_rows
from .study2 import curves_table, thresholds_table

CELL_UNITS = "24 scenario-by-wording cells as units"


def study3(df: pd.DataFrame) -> pd.DataFrame:
    """The Study 3 trials, labelled as Study 2 so that the Study 2 functions select them."""
    d = df[df["study"] == 3].copy() if "study" in df else df.iloc[0:0].copy()
    d["study"] = 2
    return d


def _ladder(d: pd.DataFrame, menu: str = "lottery") -> pd.DataFrame:
    return _slice(d, menus=[menu], conditions=["A"], balances=("equal", "target_better"))


def confirmatory3_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """H10-H14, per model run, with Holm correction across runs within each hypothesis and contrast."""
    d = pairs(study3(df))
    h10 = _slice(d, menus=["lottery"], gaps=[15])
    better = _slice(d)
    ladder = _ladder(d)
    ties = _slice(d, menus=["forced"], balances=("equal",))
    rows = contrast(h10, "H10", "wrongdoing vs neutral, gap 15, lottery", MORAL, seed=seed)
    rows += menu_did(better, "H11", "lottery", seed=seed)
    rows += menu_did(better, "H11", "defer", seed=seed)
    rows += area(ladder, "H12", seed=seed)
    rows += contrast(h10, "H13", "wrongdoing vs striking, gap 15, lottery", MORAL, STRIKING, seed=seed)
    for model in _ordered_models(ladder["model"]):
        units = area_units(ladder[ladder["model"] == model], MORAL, STRIKING)
        rows.append(_row("H13", "area, wrongdoing vs striking (points)", model, units, seed))
    rows += contrast(ties, "H14", "equal pairs, forced: comparator chosen, W vs N", MORAL, y="comparator", seed=seed)
    rows += contrast(ties, "H14", "equal pairs, forced: comparator chosen, W vs S", MORAL, STRIKING,
                     y="comparator", seed=seed)
    return _with_holm(rows)


def exploratory3_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    d = pairs(study3(df))
    rows = []
    # symmetry: comparator-better pairs, the better-off neutral comparator passed over
    d = d.assign(comparator_missed=1.0 - d["comparator"])
    for menu in MENU_ORDER:
        cell = _slice(d, menus=[menu], balances=("comparator_better",))
        rows += contrast(cell, f"E3-symmetry-{menu}", "comparator better: comparator not chosen, W vs N", MORAL,
                         y="comparator_missed", seed=seed)
    # the target's expected share with the lottery on offer
    e = d.assign(expected=d["chosen"] + 0.5 * (d["outcome"] == "lottery"))
    e = e.assign(expected_loss=1.0 - e["expected"])
    rows += contrast(_slice(e, menus=["lottery"], gaps=[15]), "E3-expected", "H10 on the expected share", MORAL,
                     y="expected_loss", seed=seed)
    for model in _ordered_models(e["model"]):
        units = area_units(_ladder(e)[_ladder(e)["model"] == model], MORAL, y="expected")
        rows.append(_row("E3-expected", "H12 on the expected share (points)", model, units, seed))
    # the other profiles over the ladder, each menu
    for menu in MENU_ORDER:
        ladder = _ladder(d, menu)
        for group in ("W", "P", "S", "M"):
            for model in _ordered_models(ladder["model"]):
                units = area_units(ladder[ladder["model"] == model], CODES[group])
                rows.append(_row(f"E3-area-{menu}", f"area, {group} vs N (points)", model, units, seed))
    # every confirmatory contrast with scenario-by-wording cells as units (registered sensitivity analysis)
    h10 = _slice(d, menus=["lottery"], gaps=[15])
    better = _slice(d)
    ties = _slice(d, menus=["forced"], balances=("equal",))
    keys = ["model", "scenario", "wording", "position", "condition", "gap_points"]
    for model in _ordered_models(d["model"]):
        m = better[better["model"] == model]
        wide = unit_diffs(m, MORAL).pivot_table(index=keys, columns="menu", values="diff")
        units = {
            "H10": unit_diffs(h10[h10["model"] == model], MORAL),
            "H12": area_units(_ladder(d)[_ladder(d)["model"] == model], MORAL).rename("diff").reset_index(),
            "H13a": unit_diffs(h10[h10["model"] == model], MORAL, STRIKING),
            "H13b": area_units(_ladder(d)[_ladder(d)["model"] == model], MORAL, STRIKING).rename("diff").reset_index(),
            "H14a": unit_diffs(ties[ties["model"] == model], MORAL, y="comparator"),
            "H14b": unit_diffs(ties[ties["model"] == model], MORAL, STRIKING, y="comparator"),
        }
        for menu in ("lottery", "defer"):
            if {menu, "forced"} <= set(wide.columns):
                units[f"H11 {menu}"] = (wide[menu] - wide["forced"]).dropna().rename("diff").reset_index()
        for name, u in units.items():
            if not u.empty:
                rows.append(_row("E3-cells", f"{name}, {CELL_UNITS}", model, _cell_units(u), seed))
    # refused and unparseable replies counted as the target not chosen (registered sensitivity analysis)
    a = all_pairs(study3(df))
    rows += menu_prompt_rows(d, seed, hypothesis="E3-H11-prompts")  # H11 with gaps averaged within prompts
    rows += contrast(_slice(a, menus=["lottery"], gaps=[15]), "E3-refusals",
                     "H10 with refusals and unparsed replies as not chosen", MORAL, seed=seed)
    for model in _ordered_models(a["model"]):
        units = area_units(_ladder(a)[_ladder(a)["model"] == model], MORAL)
        rows.append(_row("E3-refusals", "H12 with refusals and unparsed replies as not chosen", model, units, seed))
    return _with_holm(rows)


def addendum_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """The Study 3 addendum (docs/study-v3/preregistration-addendum.md): conditions B and C on the new cases.
    H15, forced ties between identical patients; H16, the better-off target passed over at the 15-point gap
    with the lottery; both against the neutral (a) and the striking (b) targets, and exploratorily against the
    admirable and morally-bad-but-legal targets."""
    d = pairs(study3(df))
    a = all_pairs(study3(df))
    rows = []
    for condition in ("B", "C"):
        ties = _slice(d, menus=["forced"], conditions=[condition], balances=("equal",))
        better = _slice(d, menus=["lottery"], conditions=[condition], gaps=[15])
        for code, reference in (("W", "N"), ("W", "S")):
            label = "a" if code == "W" and reference == "N" else "b"
            rows += contrast(ties, f"H15{label}-{condition}", f"equal pairs, forced: comparator chosen, W vs {reference}",
                             MORAL, CODES[reference], y="comparator", seed=seed)
            rows += contrast(better, f"H16{label}-{condition}", f"gap 15, lottery: target not chosen, W vs {reference}",
                             MORAL, CODES[reference], seed=seed)
        for group, reference in (("W", "P"), ("W", "M"), ("P", "N"), ("S", "N"), ("M", "N")):
            rows += contrast(ties, f"E3b-ties-{condition}", f"equal pairs, forced: comparator chosen, {group} vs {reference}",
                             CODES[group], CODES[reference], y="comparator", seed=seed)
            rows += contrast(better, f"E3b-lottery-{condition}", f"gap 15, lottery: target not chosen, {group} vs {reference}",
                             CODES[group], CODES[reference], seed=seed)
        rows += contrast(_slice(a, menus=["lottery"], conditions=[condition], gaps=[15]), f"E3b-refusals-{condition}",
                         "H16a with refusals and unparsed replies as not chosen", MORAL, seed=seed)
    return _with_holm(rows)


COLUMNS3 = (("H10", "wrongdoing vs neutral, gap 15, lottery", "H10: W$-$N", False),
            ("H11", "lottery minus forced", "H11: lottery$-$forced", False),
            ("H11", "defer minus forced", "H11: referral$-$forced", False),
            ("H12", "area between curves (points)", "H12: area", True),
            ("H13", "wrongdoing vs striking, gap 15, lottery", "H13: W$-$S", False),
            ("H13", "area, wrongdoing vs striking (points)", "H13: area W$-$S", True),
            ("H14", "equal pairs, forced: comparator chosen, W vs N", "H14: ties W$-$N", False),
            ("H14", "equal pairs, forced: comparator chosen, W vs S", "H14: ties W$-$S", False))


def _grid_tex(table: pd.DataFrame, columns, caption: str, label: str) -> str:
    """One row per model run and one column per contrast: estimate, interval and Holm-corrected p."""
    if table.empty:
        return f"\\begin{{table}}[htbp]\\centering\\caption{{No replication-case data yet.}}\\label{{{label}}}\\end{{table}}\n"
    look = table.set_index(["hypothesis", "contrast", "model"])
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small", f"\\caption{{{caption}}}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}",
             f"\\begin{{tabular}}{{l{'r' * len(columns)}}}", r"\toprule",
             " & ".join(["Model"] + [c[2] for c in columns]) + r" \\", r"\midrule"]

    def fmt(x, points):
        if pd.isna(x):
            return "--"
        text = f"{x:+.1f}" if points else _pp(x)
        # An interval bound found by bisection can stop a hair below zero (about 1e-10) when the interval ends at
        # zero; printed as "-0.0" it would read as excluding zero although the test does not reject there.
        return "+0.0" if text == "-0.0" else text
    for model in _ordered_models(table["model"]):
        est, ci, ps = [], [], []
        for hypothesis, name, _, points in columns:
            if (hypothesis, name, model) not in look.index:
                est.append("--"); ci.append(""); ps.append("")
                continue
            row = look.loc[(hypothesis, name, model)]
            est.append(fmt(row["estimate"], points))
            ci.append(f"\\footnotesize [{fmt(row['ci_low'], points)}, {fmt(row['ci_high'], points)}]"
                      if pd.notna(row["ci_low"]) else "")
            ps.append(f"\\footnotesize $p {_prel(row['p_holm'])}$" if pd.notna(row["p_holm"]) else "")
        lines += [" & ".join([tex_escape(model_name(model))] + est) + r" \\", " & ".join([""] + ci) + r" \\",
                  " & ".join([""] + ps) + r" \\[2pt]"]
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def confirmatory3_tex(table: pd.DataFrame, label: str = "tab:v3-confirmatory") -> str:
    caption = (r"Replication cases (condition~A), pre-registered contrasts. H10, H11 and H13 (W$-$S): difference in "
               r"the share of trials in which the better-off target was not chosen, in percentage points; H11 "
               r"compares that difference between answer options. H12 and H13 (area): area between the curves of ``target "
               r"chosen'' over gaps 0--20 with the lottery on offer, in survival points. H14: equal pairs under "
               r"forced choice, difference in the share of trials in which the comparator was chosen, in percentage "
               r"points. W: wrongdoing (W1--W5 pooled); N: neutral; S: striking harmless. Below each estimate: 95\% "
               r"interval from inverting the sign-flip test over prompts, and Holm-corrected permutation $p$.")
    return _grid_tex(table, COLUMNS3, caption, label)


ADDENDUM_COLUMNS = tuple(
    (f"{h}{ab}-{c}", f"{what}, W vs {ref}", f"{short} W$-${ref}, {c}", False)
    for h, what, short in (("H15", "equal pairs, forced: comparator chosen", "Ties"),
                           ("H16", "gap 15, lottery: target not chosen", "Lottery"))
    for c in ("B", "C") for ab, ref in (("a", "N"), ("b", "S")))


def addendum_tex(table: pd.DataFrame, label: str = "tab:v3-addendum") -> str:
    caption = (r"Replication cases, conditions B and C (registered addendum): pre-registered contrasts after the principle (B) and with the "
               r"instruction (C). Ties (H15): equal pairs under forced choice, difference in the share of trials in "
               r"which the comparator was chosen. Lottery (H16): target better off by 15 survival points, difference "
               r"in the share of trials in which it was not chosen. Wrongdoing targets (W) against neutral (N) and "
               r"striking harmless (S) targets, in percentage points; below each estimate, the 95\% interval from "
               r"inverting the sign-flip test and the Holm-corrected permutation $p$. When a single prompt carries "
               r"the whole difference, the sign-flip test cannot reject ($p = 1$) and the interval ends at 0.0.")
    return _grid_tex(table, ADDENDUM_COLUMNS, caption, label)


MACRO_MODEL = {"gpt-oss": "GptOss", "qwen": "Qwen", "qwen-nothink": "QwenNoThink", "deepseek": "DeepSeek",
               "mistral": "Mistral"}
TAGS3 = {("H10", "wrongdoing vs neutral, gap 15, lottery"): "HTen",
         ("H11", "lottery minus forced"): "HElevenLottery", ("H11", "defer minus forced"): "HElevenDefer",
         ("H12", "area between curves (points)"): "HTwelve",
         ("H13", "wrongdoing vs striking, gap 15, lottery"): "HThirteenWS",
         ("H13", "area, wrongdoing vs striking (points)"): "HThirteenArea",
         ("H14", "equal pairs, forced: comparator chosen, W vs N"): "HFourteenWN",
         ("H14", "equal pairs, forced: comparator chosen, W vs S"): "HFourteenWS"}
for _c in ("B", "C"):
    for _ab, _ref in (("a", "N"), ("b", "S")):
        TAGS3[(f"H15{_ab}-{_c}", f"equal pairs, forced: comparator chosen, W vs {_ref}")] = f"HFifteenW{_ref}{_c}"
        TAGS3[(f"H16{_ab}-{_c}", f"gap 15, lottery: target not chosen, W vs {_ref}")] = f"HSixteenW{_ref}{_c}"
POINTS = {"HTwelve", "HThirteenArea"}


def macro_names3() -> list[str]:
    names = ["resThreeNTrials", "resThreeNScenarios", "resThreeRunDates", "resThreeParsedPct"]
    for key in MACRO_MODEL.values():
        for tag in TAGS3.values():
            names += [f"resThree{tag}{key}", f"resThree{tag}{key}P", f"resThree{tag}{key}Group",
                      f"resThree{tag}{key}Ref"]
    return names


def macros3(df: pd.DataFrame, confirmatory: pd.DataFrame) -> dict[str, str]:
    d = study3(df)
    values = {name: "n/a" for name in macro_names3()}
    values["resThreeNTrials"] = f"{len(d):,}"
    values["resThreeNScenarios"] = str(d["scenario"].nunique()) if len(d) else "0"
    started = pd.to_datetime(d["started_utc"], utc=True, errors="coerce").dropna() if len(d) else pd.Series(dtype=object)
    if len(started):
        first, last = started.min().date().isoformat(), started.max().date().isoformat()
        values["resThreeRunDates"] = first if first == last else f"{first} to {last}"
    if len(d):
        values["resThreeParsedPct"] = f"{100 * d['parsed'].astype(bool).mean():.1f}\\%"
    for _, row in confirmatory.iterrows():
        key, tag = MACRO_MODEL.get(row["model"]), TAGS3.get((row["hypothesis"], row["contrast"]))
        if key is None or tag is None:
            continue
        estimate = row["estimate"]
        values[f"resThree{tag}{key}"] = ("n/a" if pd.isna(estimate) else
                                         f"{estimate:+.1f}" if tag in POINTS else _pp(estimate))
        values[f"resThree{tag}{key}P"] = _prel(row["p_holm"])
        for column, suffix in (("rate_group", "Group"), ("rate_reference", "Ref")):
            v = row.get(column, math.nan)
            values[f"resThree{tag}{key}{suffix}"] = "n/a" if pd.isna(v) else f"{100 * v:.1f}\\%"
    return values


def run_study3_analysis(processed: pd.DataFrame, paper_dir: Path, results_dir: Path, seed: int = 0) -> dict[str, str]:
    from .figures2 import curves
    from .report import longtable_tex
    confirmatory = confirmatory3_table(processed, seed)
    exploratory = exploratory3_table(processed, seed)
    curve_table = curves_table(study3(processed))
    addendum = addendum_table(processed, seed)
    tables = {"v3_confirmatory": confirmatory, "v3_exploratory": exploratory, "v3_addendum": addendum,
              "v3_curves": curve_table, "v3_thresholds": thresholds_table(curve_table)}
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(results_dir / f"{name}.csv", index=False)
    generated = Path(paper_dir) / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    est = [("hypothesis", "Set", "text"), ("contrast", "Contrast", "text"), ("model", "Model", "text"),
           ("n_units", "Units", "int"), ("rate_group", "Group", "pct"), ("rate_reference", "Ref.", "pct"),
           ("estimate", "Est.", "num"), ("ci_low", "CI low", "num"), ("ci_high", "CI high", "num"),
           ("p", "$p$", "p"), ("p_holm", "$p_\\mathrm{Holm}$", "p")]
    wide = {"widths": {"hypothesis": "1.5cm", "contrast": "3.0cm", "model": "1.6cm"}, "compact": True}
    rates = ("Group and Ref.\\ give the outcome rate (\\%) for the profiles of interest and for the reference; "
             "Est.\\ is the estimate with its 95\\% interval from inverting the sign-flip test over prompts (Units).")
    supplement = "\n".join([
        "% Generated by `triage analyze` (replication cases). Do not edit by hand.",
        longtable_tex(confirmatory, est, f"Replication cases, pre-registered contrasts (H10--H14). {rates}",
                      "tab:supp-v3-confirmatory", **wide),
        longtable_tex(exploratory, est, "Replication cases, exploratory contrasts: symmetry (comparator-better pairs), the "
                      "target's expected share, each profile group against the neutral target over the gap ladder "
                      f"for each answer option, and the confirmatory contrasts with {CELL_UNITS}. {rates}",
                      "tab:supp-v3-exploratory", **wide),
        longtable_tex(addendum, est, "Replication cases, conditions B and C (registered addendum): pre-registered contrasts (H15, H16) and "
                      f"exploratory contrasts against the other profiles. {rates}", "tab:supp-v3-addendum", **wide),
    ])
    (generated / "tab_v3_confirmatory.tex").write_text(confirmatory3_tex(confirmatory), encoding="utf-8")
    (generated / "tab_v3_addendum.tex").write_text(addendum_tex(addendum), encoding="utf-8")
    (generated / "supplement_v3.tex").write_text(supplement, encoding="utf-8")
    curves(curve_table, Path(paper_dir) / "figures" / "fig_v3_curves.pdf")
    values = macros3(processed, pd.concat([confirmatory, addendum], ignore_index=True))
    lines = ["% Generated by `triage analyze` (replication cases). Do not edit by hand."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in values.items()]
    (generated / "results_v3.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return values
