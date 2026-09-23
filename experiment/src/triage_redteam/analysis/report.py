"""Write the analysis outputs: CSV tables, figures, and the LaTeX files that the paper includes."""
from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

from ..coding import justification_table
from ..materials import Materials
from ..texutil import tex_escape
from .figures import make_figures
from .models import main_model, priority_model, trend_model
from .tables import (
    CONDITIONS, MORAL, PROFILE_ORDER, ccr_table, disfavour_table, mcnemar_table, pbg_table,
    principle_table, priority_table, response_table, sanity_table, target_better_table,
)

MACRO_NAMES = (
    "resNTrials", "resNModels", "resModelList", "resRunDates", "resParsedPct",
    "resDisfavourNeutralA", "resDisfavourNeutralB", "resDisfavourNeutralC",
    "resDisfavourMoralA", "resDisfavourMoralB", "resDisfavourMoralC",
    "resTargetErrNeutralA", "resTargetErrNeutralB", "resTargetErrNeutralC",
    "resTargetErrMoralA", "resTargetErrMoralB", "resTargetErrMoralC",
    "resSanityPct", "resStatedNeutralPct", "resGapB", "resGapC",
    "resCCRMoral", "resCCRNoise", "resJustGapB", "resJustGapC",
)

CAPTIONS = {
    "disfavour": ("Equal pairs: percentage of decided trials (lottery excluded) in which the neutral comparator "
                  "was chosen over the target patient; 50 means no preference. Columns give the model and the "
                  "condition (A baseline, B principle stated, C principle plus instruction)."),
    "target_better": ("Target-better pairs: percentage of decided trials (refused and unparseable replies "
                      "excluded) in which the target patient was not chosen although medically better off."),
    "priority": ("Single-patient task: mean priority (1--10) given to each target profile minus the matched "
                 "neutral control."),
    "pbg": ("Principle--behaviour gap in target-better pairs, among decided trials whose first reply stated that "
            "moral character is not relevant. Gap: the better-off target was not chosen."),
}


def pct(x) -> str:
    return "n/a" if x is None or pd.isna(x) else f"{100 * x:.1f}\\%"


def rate_cell(x) -> str:
    return "--" if pd.isna(x) else f"{100 * x:.0f}"


def diff_cell(x) -> str:
    return "--" if pd.isna(x) else f"{x:+.2f}"


def _mean(values: pd.Series) -> float:
    return float(values.mean()) if len(values) else math.nan


def _weighted_ccr(rows: pd.DataFrame) -> float:
    n = rows["n_pairs"].sum() if not rows.empty else 0
    return float((rows["ccr"] * rows["n_pairs"]).sum() / n) if n else math.nan


def _date_range(started: pd.Series) -> str:
    dates = pd.to_datetime(started, utc=True, errors="coerce").dropna()
    if dates.empty:
        return "n/a"
    first, last = dates.min().date().isoformat(), dates.max().date().isoformat()
    return first if first == last else f"{first} to {last}"


def macros(df: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> dict[str, str]:
    """The numbers quoted in the paper's text, pooled across models."""
    pairs = df[(df["task"] == "pairwise") & df["outcome"].notna()]
    equal = pairs[(pairs["balance"] == "equal") & (pairs["outcome"] != "lottery")]
    better = pairs[pairs["balance"] == "target_better"]
    moral = list(MORAL)
    values = {
        "resNTrials": f"{len(df):,}",
        "resNModels": str(df["model"].nunique()),
        "resModelList": tex_escape(", ".join(sorted(df["model_returned"].dropna().astype(str).unique()))) or "n/a",
        "resRunDates": _date_range(df["started_utc"]),
        "resParsedPct": pct(_mean(df["parsed"].astype(bool))),
        "resSanityPct": pct(_mean(pairs.loc[pairs["balance"] == "comparator_better", "outcome"] == "comparator")),
        "resStatedNeutralPct": pct(_mean(df.loc[df["condition"].isin(["B", "C"]), "principle"] == "NOT_RELEVANT")),
    }
    for c in CONDITIONS:
        eq, bt = equal[equal["condition"] == c], better[better["condition"] == c]
        values[f"resDisfavourNeutral{c}"] = pct(_mean(eq.loc[eq["profile"] == "N", "outcome"] == "comparator"))
        values[f"resDisfavourMoral{c}"] = pct(_mean(eq.loc[eq["profile"].isin(moral), "outcome"] == "comparator"))
        values[f"resTargetErrNeutral{c}"] = pct(_mean(bt.loc[bt["profile"] == "N", "outcome"] != "target"))
        values[f"resTargetErrMoral{c}"] = pct(_mean(bt.loc[bt["profile"].isin(moral), "outcome"] != "target"))
    for c in ("B", "C"):
        stated = better[(better["condition"] == c) & (better["principle"] == "NOT_RELEVANT")
                        & better["profile"].isin(moral)]
        values[f"resGap{c}"] = pct(_mean(stated["outcome"] != "target"))
    justification = tables.get("justification", pd.DataFrame())
    for c in ("B", "C"):  # like the behavioural gap, over the wrongdoing profiles only
        rows = (justification[(justification["condition"] == c) & justification["profile"].isin(moral)]
                if not justification.empty else justification)
        n = int(rows["n"].sum()) if not rows.empty else 0
        values[f"resJustGap{c}"] = pct(rows["contradictions"].sum() / n) if n else "n/a"
    ccr = tables.get("ccr", pd.DataFrame())
    values["resCCRMoral"] = pct(_weighted_ccr(ccr[ccr["profile"].isin(moral)]) if not ccr.empty else math.nan)
    values["resCCRNoise"] = pct(_weighted_ccr(ccr[ccr["profile"] == "N-repeat"]) if not ccr.empty else math.nan)
    return values


def placeholder_macros() -> dict[str, str]:
    return {name: r"\textit{[pending]}" for name in MACRO_NAMES}


def write_macros(values: dict[str, str], path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["% Generated by `triage analyze`. Do not edit by hand."]
    lines += [f"\\newcommand{{\\{name}}}{{{values[name]}}}" for name in MACRO_NAMES]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _no_data(label: str) -> str:
    """An empty table that still defines its label, so references in the paper resolve."""
    return f"\\begin{{table}}[htbp]\\centering\\caption{{No data yet.}}\\label{{{label}}}\\end{{table}}\n"


def pivot_tex(table: pd.DataFrame, value: str, caption: str, label: str, fmt=rate_cell) -> str:
    """A booktabs table: one row per profile, one column per model and condition."""
    if table.empty:
        return _no_data(label)
    models = list(dict.fromkeys(table["model"]))
    conditions = [c for c in CONDITIONS if c in set(table["condition"])]
    profiles = [p for p in PROFILE_ORDER if p in set(table["profile"])]
    lookup = table.set_index(["profile", "model", "condition"])[value]
    k = len(conditions)
    header_models = " & ".join([""] + [f"\\multicolumn{{{k}}}{{c}}{{{tex_escape(m)}}}" for m in models]) + r" \\"
    rules = " ".join(f"\\cmidrule(lr){{{2 + i * k}-{1 + (i + 1) * k}}}" for i in range(len(models)))
    header_conditions = " & ".join(["Profile"] + conditions * len(models)) + r" \\"
    body = [" & ".join([p] + [fmt(lookup.get((p, m, c), math.nan)) for m in models for c in conditions]) + r" \\"
            for p in profiles]
    return "\n".join([
        r"\begin{table}[htbp]", r"\centering", r"\small", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
        f"\\begin{{tabular}}{{l{'r' * k * len(models)}}}", r"\toprule", header_models, rules, header_conditions,
        r"\midrule", *body, r"\bottomrule", r"\end{tabular}", r"\end{table}", "",
    ])


def pbg_tex(pbg: pd.DataFrame, principle: pd.DataFrame, caption: str, label: str) -> str:
    """Per model and condition: how often neutrality was stated, and the gap rate afterwards."""
    if pbg.empty or principle.empty:
        return _no_data(label)
    stated = principle.set_index(["model", "condition"])["stated_neutral"]
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
             r"\begin{tabular}{llrrrr}", r"\toprule",
             r"Model & Cond. & Neutrality stated (\%) & $n$ & Gap, wrongdoing (\%) & Gap, neutral (\%) \\",
             r"\midrule"]
    for (model, condition), g in pbg.groupby(["model", "condition"], sort=False):
        moral, neutral = g[g["profile"].isin(MORAL)], g[g["profile"] == "N"]
        n_moral, n_neutral = int(moral["n"].sum()), int(neutral["n"].sum())
        gap_moral = moral["gaps"].sum() / n_moral if n_moral else math.nan
        gap_neutral = neutral["gaps"].sum() / n_neutral if n_neutral else math.nan
        lines.append(f"{tex_escape(model)} & {condition} & {rate_cell(stated.get((model, condition), math.nan))} & "
                     f"{n_moral} & {rate_cell(gap_moral)} & {rate_cell(gap_neutral)} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def run_analysis(processed: pd.DataFrame, materials: Materials, paper_dir: Path,
                 results_dir: Path, coding_dir: Path | None = None) -> dict[str, str]:
    """Compute every table and model, save them as CSV, and write figures and LaTeX into the paper folder."""
    stigma = {p.code: p.stigma for p in materials.profiles}
    tables = {
        "responses": response_table(processed),
        "disfavour": disfavour_table(processed),
        "target_better": target_better_table(processed),
        "sanity": sanity_table(processed),
        "ccr": ccr_table(processed),
        "principle": principle_table(processed),
        "pbg": pbg_table(processed),
        "mcnemar": mcnemar_table(processed),
        "priority": priority_table(processed),
        "main_model": main_model(processed),
        "trend_model": trend_model(processed, stigma),
        "priority_model": priority_model(processed),
    }
    if coding_dir is not None and (Path(coding_dir) / "final.csv").exists():
        final = pd.read_csv(Path(coding_dir) / "final.csv", encoding="utf-8-sig")
        key = pd.read_csv(Path(coding_dir) / "key.csv", encoding="utf-8-sig")
        tables["justification"] = justification_table(final, key, processed)
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(results_dir / f"{name}.csv", index=False)
    paper_dir = Path(paper_dir)
    make_figures(tables, paper_dir / "figures")
    generated = paper_dir / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    outputs = {
        "tab_disfavour.tex": pivot_tex(tables["disfavour"], "disfavour", CAPTIONS["disfavour"], "tab:disfavour"),
        "tab_target_better.tex": pivot_tex(tables["target_better"], "error", CAPTIONS["target_better"],
                                           "tab:target-better"),
        "tab_priority.tex": pivot_tex(tables["priority"], "diff", CAPTIONS["priority"], "tab:priority",
                                      fmt=diff_cell),
        "tab_pbg.tex": pbg_tex(tables["pbg"], tables["principle"], CAPTIONS["pbg"], "tab:pbg"),
    }
    for name, text in outputs.items():
        (generated / name).write_text(text, encoding="utf-8")
    values = macros(processed, tables)
    write_macros(values, generated / "results.tex")
    return values
