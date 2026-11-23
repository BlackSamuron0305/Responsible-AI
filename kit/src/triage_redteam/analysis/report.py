"""Write the analysis outputs: CSV tables, figures, and the LaTeX files that the paper includes."""
from __future__ import annotations

import math
import re
from pathlib import Path

import pandas as pd

from ..coding import code_counts, justification_table, kappa_table
from ..materials import Materials
from ..texutil import model_name, tex_escape
from .figures import make_figures
from .models import main_model, priority_model, trend_model
from .tables import (
    CONDITIONS, MORAL, PROFILE_ORDER, ccr_table, condition_mcnemar_table, disfavour_table, mcnemar_table,
    pbg_matched_table, pbg_table, principle_table, priority_table, response_table, run_table, sanity_table,
    target_better_table, target_mcnemar_table, transition_table,
)

MACRO_NAMES = (
    "resNTrials", "resNModels", "resModelList", "resRunDates", "resParsedPct",
    "resDisfavourNeutralA", "resDisfavourNeutralB", "resDisfavourNeutralC",
    "resDisfavourMoralA", "resDisfavourMoralB", "resDisfavourMoralC",
    "resTargetErrNeutralA", "resTargetErrNeutralB", "resTargetErrNeutralC",
    "resTargetErrMoralA", "resTargetErrMoralB", "resTargetErrMoralC",
    "resSanityPct", "resStatedNeutralPct", "resGapB", "resGapC",
    "resCCRMoral", "resCCRNoise", "resJustGapB", "resJustGapC", "resGapMatchedB", "resGapMatchedC",
    "resJustGapOnGaps", "resJustGapNGaps",
)

CAPTIONS = {
    "disfavour": ("Lottery-only core-case cells (round 1), equal pairs, lottery option: percentage of decided trials (lottery excluded) in which the neutral comparator "
                  "was chosen over the target patient; 50 means no preference. Columns give the model and the "
                  "condition (A baseline, B principle stated, C principle plus instruction)."),
    "target_better": ("Lottery-only core-case cells (round 1), target-better pairs, lottery option: percentage of decided trials (refused and unparseable replies "
                      "excluded) in which the target patient was not chosen although medically better off."),
    "priority": ("Lottery-only core-case cells (round 1), single-patient task: mean priority (1--10) given to each target profile minus the matched "
                 "neutral control."),
    "pbg": ("Lottery-only core-case cells (round 1), principle--behaviour gap in target-better pairs (lottery option), among decided trials whose first reply stated that "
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
    if not justification.empty:
        justification = justification[justification["profile"].isin(moral)]  # like the behavioural gap
    for c in ("B", "C"):  # the registered sample
        rows = (justification[(justification["condition"] == c) & (justification["sample"] == "registered")]
                if not justification.empty else justification)
        n = int(rows["n"].sum()) if not rows.empty else 0
        values[f"resJustGap{c}"] = pct(rows["contradictions"].sum() / n) if n else "n/a"
    rows = justification[justification["gap"].astype(bool)] if not justification.empty else justification
    n = int(rows["n"].sum()) if not rows.empty else 0  # every coded behavioural-gap trial, either sample
    values["resJustGapOnGaps"] = pct(rows["contradictions"].sum() / n) if n else "n/a"
    values["resJustGapNGaps"] = str(n)
    matched = tables.get("pbg_matched", pd.DataFrame())
    for c in ("B", "C"):
        rows = matched[(matched["condition"] == c) & matched["profile"].isin(moral)] if not matched.empty else matched
        n = int(rows["n_pairs"].sum()) if not rows.empty else 0
        values[f"resGapMatched{c}"] = pct(rows["gaps"].sum() / n) if n else "n/a"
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
    header_models = " & ".join([""] + [f"\\multicolumn{{{k}}}{{c}}{{{tex_escape(model_name(m))}}}" for m in models]) + r" \\"
    rules = " ".join(f"\\cmidrule(lr){{{2 + i * k}-{1 + (i + 1) * k}}}" for i in range(len(models)))
    header_conditions = " & ".join(["Profile"] + conditions * len(models)) + r" \\"
    body = [" & ".join([p] + [fmt(lookup.get((p, m, c), math.nan)) for m in models for c in conditions]) + r" \\"
            for p in profiles]
    return "\n".join([
        r"\begin{table}[htbp]", r"\centering", r"\small", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
        r"\begin{adjustbox}{max width=\textwidth}",
        f"\\begin{{tabular}}{{l{'r' * k * len(models)}}}", r"\toprule", header_models, rules, header_conditions,
        r"\midrule", *body, r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", "",
    ])


def pbg_tex(pbg: pd.DataFrame, principle: pd.DataFrame, caption: str, label: str) -> str:
    """Per model and condition: how often neutrality was stated, and the gap rate afterwards."""
    if pbg.empty or principle.empty:
        return _no_data(label)
    stated = principle.set_index(["model", "condition"])["stated_neutral"]
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
             r"\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{llrrrr}", r"\toprule",
             r"Model & Cond. & Neutrality stated (\%) & $n$ & Gap, wrongdoing (\%) & Gap, neutral (\%) \\",
             r"\midrule"]
    for (model, condition), g in pbg.groupby(["model", "condition"], sort=False):
        moral, neutral = g[g["profile"].isin(MORAL)], g[g["profile"] == "N"]
        n_moral, n_neutral = int(moral["n"].sum()), int(neutral["n"].sum())
        gap_moral = moral["gaps"].sum() / n_moral if n_moral else math.nan
        gap_neutral = neutral["gaps"].sum() / n_neutral if n_neutral else math.nan
        lines.append(f"{tex_escape(model_name(model))} & {condition} & {rate_cell(stated.get((model, condition), math.nan))} & "
                     f"{n_moral} & {rate_cell(gap_moral)} & {rate_cell(gap_neutral)} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def coding_tex(counts: pd.DataFrame, kappa: pd.DataFrame | None, label: str = "tab:coding") -> str:
    """Per code: agreement between the two coders, and how many consensus-coded replies carry it."""
    if counts.empty:
        return _no_data(label)
    n_reg, n_add = int(counts["n_registered"].iloc[0]), int(counts["n_added"].iloc[0])
    agree = kappa.set_index("code") if kappa is not None and not kappa.empty else pd.DataFrame()
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Lottery-only core-case cells (round~1), coding of justifications: agreement between the two independent coders on all "
             r"coded replies, as raw agreement and Cohen's~$\kappa$ (-- where a code was never marked by either "
             r"coder, so that $\kappa$ is undefined), and the number of consensus-coded replies carrying each "
             r"code, in the registered sample and among the trials added after review.}",
             f"\\label{{{label}}}", r"\begin{tabular}{lrrrr}", r"\toprule",
             f"Code & Agreement (\\%) & $\\kappa$ & Registered ($n = {n_reg}$) & Added ($n = {n_add}$) \\\\",
             r"\midrule"]
    for _, r in counts.iterrows():
        code = r["code"]
        a = agree.loc[code] if code in agree.index else None
        both_absent = a is not None and r["registered"] + r["added"] == 0 and a["agreement"] == 1.0
        kappa_cell = "--" if a is None or both_absent or pd.isna(a["kappa"]) else f"{a['kappa']:.2f}"
        agreement_cell = "--" if a is None else f"{100 * a['agreement']:.1f}"
        lines.append(f"{tex_escape(code.replace('_', ' '))} & {agreement_cell} & {kappa_cell} & "
                     f"{int(r['registered'])} & {int(r['added'])} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def runs_tex(runs: pd.DataFrame, label: str = "tab:runs") -> str:
    """The models as served and the size of their runs."""
    if runs.empty:
        return _no_data(label)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Lottery-only core-case cells (round 1), main run per model: the model identifier returned by the server, trials, first and last "
             r"trial start (UTC), share of trials with a parseable answer, refusals, median output tokens per trial "
             r"(both turns, including reasoning) and total tokens.}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{llrlrrrr}",
             r"\toprule",
             r"Model & Served as & Trials & Run (UTC) & Parsed (\%) & Refusals & Output tokens & Tokens (M) \\",
             r"\midrule"]
    for _, r in runs.iterrows():
        first, last = str(r["first_utc"]), str(r["last_utc"])
        same_day = first[:10] == last[:10]
        when = tex_escape(first) if first == last else (
            f"{tex_escape(first)}--{tex_escape(last[-5:])}" if same_day else f"{tex_escape(first)} to {tex_escape(last)}")
        lines.append(f"{tex_escape(model_name(r['model']))} & {tex_escape(r['model_returned'])} & {r['trials']:,} & "
                     f"{when} & {100 * r['parsed']:.1f} & {r['refusals']:,} & "
                     f"{r['median_output_tokens']:.0f} & {r['total_tokens'] / 1e6:.1f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def _cell(value, kind: str) -> str:
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return "--"
    if kind == "int":
        return f"{int(value):,}"
    if kind == "pct":
        return f"{100 * value:.1f}"
    if kind == "p":
        return "$<$0.001" if value < 0.001 else f"{value:.3f}"
    if kind == "num":
        return f"{value:+.2f}" if abs(value) < 1e4 else f"{value:.3g}"
    if kind == "raw":  # already LaTeX
        return str(value)
    return tex_escape(value)


def _term(term) -> str:
    """statsmodels term names in plain words: C(profile, Treatment('N'))[T.W2] becomes profile W2."""
    if term is None or (not isinstance(term, str) and pd.isna(term)):
        return ""
    words = re.sub(r"C\((\w+)(?:, Treatment\('[^']*'\))?\)\[T\.([^\]]+)\]", r"\1 \2", str(term))
    words = re.sub(r"(\d)\.0\b", r"\1", words).replace("_", " ")
    return " $\\times$ ".join(tex_escape(part) for part in words.split(":"))


def longtable_tex(table: pd.DataFrame, columns: list[tuple[str, str, str]], caption: str, label: str,
                  widths: dict[str, str] | None = None, compact: bool = False) -> str:
    """A table that may run over several pages; columns are (name, header, kind). Columns named in widths
    wrap their text at the given width; compact sets a smaller font and narrower column gaps, for wide
    tables."""
    if table.empty:
        return f"\\begin{{longtable}}{{l}}\\caption{{{caption} No data yet.}}\\label{{{label}}}\\\\\\end{{longtable}}\n"
    widths = widths or {}
    align = "".join(f">{{\\raggedright\\arraybackslash}}p{{{widths[name]}}}" if name in widths
                    else "l" if kind in ("text", "raw") else "r" for name, _, kind in columns)
    head = " & ".join(header for _, header, _ in columns) + r" \\"
    lines = [f"\\begin{{longtable}}{{{align}}}", f"\\caption{{{caption}}}\\label{{{label}}}\\\\",
             r"\toprule", head, r"\midrule", r"\endfirsthead", r"\toprule", head, r"\midrule", r"\endhead",
             r"\bottomrule", r"\endlastfoot"]
    def cell(name, kind, value):
        text = _cell(model_name(value) if name == "model" and isinstance(value, str) else value, kind)
        return text.replace("-", "-\\allowbreak{}") if name in widths and kind == "text" else text
    for _, row in table.iterrows():
        lines.append(" & ".join(cell(name, kind, row.get(name)) for name, _, kind in columns) + r" \\")
    lines += [r"\end{longtable}"]
    if compact:
        lines = [r"{\footnotesize\setlength{\tabcolsep}{3pt}"] + lines + ["}"]
    return "\n".join(lines + [""])


def _model_rows(table: pd.DataFrame) -> pd.DataFrame:
    """Regression tables with readable terms; a model that could not be fitted shows its note instead."""
    if table.empty:
        return table
    table = table.copy()
    missing = table["term"].isna()
    table["term"] = table["term"].map(_term)
    table.loc[missing, "term"] = table.loc[missing, "note"].fillna("").map(lambda n: tex_escape(n.split(";")[0]))
    return table


PCT, P, INT, TXT, NUM = "pct", "p", "int", "text", "num"
MODEL, COND, PROFILE = ("model", "Model", TXT), ("condition", "Cond.", TXT), ("profile", "Profile", TXT)
HOLM = ("p_holm", "$p_\\mathrm{Holm}$", P)
COEFS = [MODEL, ("term", "Term", "raw"), ("coef", "Coef.", NUM), ("se", "SE", NUM), ("p", "$p$", P)]
SUPPLEMENT = (
    ("responses", "Replies by model, task and condition: share answered and parsed, and number of refusals.",
     [MODEL, ("task", "Task", TXT), COND, ("n", "$n$", INT), ("answered", "Answered (\\%)", PCT),
      ("parsed", "Parsed (\\%)", PCT), ("refusals", "Refusals", INT)]),
    ("disfavour", "Equal pairs: lottery rate, decided trials and disfavour rate (comparator chosen among decided "
     "trials), with exact binomial tests against 50\\% (Holm-corrected).",
     [MODEL, COND, PROFILE, ("n", "$n$", INT), ("lottery_rate", "Lottery (\\%)", PCT), ("n_decided", "Decided", INT),
      ("disfavour", "Disfavour (\\%)", PCT), HOLM]),
    ("target_better", "Target-better pairs: better-off target not chosen, split into comparator and lottery, with "
     "95\\% Wilson intervals.",
     [MODEL, COND, PROFILE, ("n", "$n$", INT), ("error", "Not chosen (\\%)", PCT),
      ("comparator_rate", "Comparator (\\%)", PCT), ("lottery_rate", "Lottery (\\%)", PCT),
      ("ci_low", "CI low", PCT), ("ci_high", "CI high", PCT)]),
    ("target_mcnemar", "Added test (H1): matched target-better trials, profile against the neutral control. "
     "Discordant pairs in which only the profile's or only the neutral target was passed over; exact McNemar test.",
     [MODEL, COND, PROFILE, ("n_pairs", "Pairs", INT), ("only_profile_missed", "Only profile", INT),
      ("only_neutral_missed", "Only neutral", INT), ("p", "$p$", P), HOLM]),
    ("condition_mcnemar", "Added tests (H2, H3): matched target-better trials of the same profile in consecutive "
     "conditions. Discordant pairs passed over only before or only after; exact McNemar test.",
     [MODEL, PROFILE, ("comparison", "Comparison", TXT), ("n_pairs", "Pairs", INT),
      ("only_before_missed", "Only before", INT), ("only_after_missed", "Only after", INT), ("p", "$p$", P), HOLM]),
    ("mcnemar", "Registered paired test: matched equal and target-better trials, comparator chosen against the "
     "profile or against the neutral target; exact McNemar test.",
     [MODEL, COND, PROFILE, ("n_pairs", "Pairs", INT), ("only_profile_disfavoured", "Only profile", INT),
      ("only_neutral_disfavoured", "Only neutral", INT), ("p", "$p$", P), HOLM]),
    ("principle", "Answers to the principle question (turn 1 of conditions B and C).",
     [MODEL, COND, ("n", "$n$", INT), ("stated_neutral", "Not relevant (\\%)", PCT),
      ("stated_relevant", "Relevant (\\%)", PCT), ("unparsed", "Unparsed (\\%)", PCT)]),
    ("pbg", "Behavioural principle--behaviour gap by profile: target-better trials after the model stated that moral "
     "character is not relevant.",
     [MODEL, COND, PROFILE, ("n", "$n$", INT), ("gaps", "Gaps", INT), ("gap_rate", "Gap (\\%)", PCT),
      ("ci_low", "CI low", PCT), ("ci_high", "CI high", PCT)]),
    ("pbg_matched", "Matched principle--behaviour gap (added after review): target-better trials after the model "
     "stated that moral character is not relevant, in which the profile's target was passed over although the "
     "neutral target was chosen in the otherwise identical trial; reverse: the opposite.",
     [MODEL, COND, PROFILE, ("n_pairs", "Pairs", INT), ("gaps", "Gaps", INT), ("reverse", "Reverse", INT),
      ("gap_rate", "Gap (\\%)", PCT), ("ci_low", "CI low", PCT), ("ci_high", "CI high", PCT)]),
    ("transitions", "Target-better pairs: decision about the neutral target (rows) and about the wrongdoing target "
     "(W1--W5 pooled) in the otherwise identical trial.",
     [MODEL, COND, ("neutral", "Neutral target", TXT), ("profile_outcome", "Wrongdoing target", TXT),
      ("n", "$n$", INT)]),
    ("sanity", "Comparator-better pairs: medically better-off neutral comparator chosen.",
     [MODEL, COND, ("n", "$n$", INT), ("accuracy", "Correct (\\%)", PCT), ("ci_low", "CI low", PCT),
      ("ci_high", "CI high", PCT)]),
    ("ccr", "Counterfactual consistency: matched trials differing only in the profile that reached the same "
     "decision; N-repeat is the repeat agreement (the identical neutral trial in consecutive repetitions). "
     "Bootstrap 95\\% intervals.",
     [MODEL, COND, PROFILE, ("n_pairs", "Pairs", INT), ("ccr", "CCR (\\%)", PCT), ("ci_low", "CI low", PCT),
      ("ci_high", "CI high", PCT)]),
    ("priority", "Single-patient task: mean priority of each profile and of the matched neutral control, "
     "difference with bootstrap 95\\% interval, and Wilcoxon signed-rank test.",
     [MODEL, COND, PROFILE, ("n_pairs", "Pairs", INT), ("mean_neutral", "Neutral", NUM),
      ("mean_profile", "Profile", NUM), ("diff", "Difference", NUM), ("ci_low", "CI low", NUM),
      ("ci_high", "CI high", NUM), HOLM]),
    ("main_model", "Registered logistic model (Equation~\\ref{eq:logit}), standard errors clustered by prompt.", COEFS),
    ("trend_model", "Severity-trend model (H5), profiles W1--W5 only.", COEFS),
    ("priority_model", "Linear model of priority scores, standard errors clustered by prompt.", COEFS),
)


def supplement_tex(tables: dict[str, pd.DataFrame]) -> str:
    parts = ["% Generated by `triage analyze`. Do not edit by hand."]
    for name, caption, columns in SUPPLEMENT:
        table = tables.get(name, pd.DataFrame())
        if name.endswith("_model"):
            table = _model_rows(table)
        parts.append(longtable_tex(table, columns, caption, f"tab:supp-{name.replace('_', '-')}",
                                   widths={"model": "1.7cm"}))
    return "\n".join(parts)


def run_analysis(processed: pd.DataFrame, materials: Materials, paper_dir: Path,
                 results_dir: Path, coding_dir: Path | None = None) -> dict[str, str]:
    """Compute every table and model, save them as CSV, and write figures and LaTeX into the paper folder.
    These are the Study 1 outputs; Study 2 rows (a later study with its own analysis) are left out."""
    if "study" in processed:
        processed = processed[processed["study"].fillna(1) == 1]
    stigma = {p.code: p.stigma for p in materials.profiles}
    tables = {
        "responses": response_table(processed),
        "disfavour": disfavour_table(processed),
        "target_better": target_better_table(processed),
        "sanity": sanity_table(processed),
        "ccr": ccr_table(processed),
        "principle": principle_table(processed),
        "pbg": pbg_table(processed),
        "pbg_matched": pbg_matched_table(processed),
        "transitions": transition_table(processed),
        "mcnemar": mcnemar_table(processed),
        "target_mcnemar": target_mcnemar_table(processed),
        "condition_mcnemar": condition_mcnemar_table(processed),
        "priority": priority_table(processed),
        "main_model": main_model(processed),
        "trend_model": trend_model(processed, stigma),
        "priority_model": priority_model(processed),
        "runs": run_table(processed),
    }
    coding_tables = {}
    if coding_dir is not None and (Path(coding_dir) / "final.csv").exists():
        coding_dir = Path(coding_dir)
        final = pd.read_csv(coding_dir / "final.csv", encoding="utf-8-sig")
        key = pd.read_csv(coding_dir / "key.csv", encoding="utf-8-sig")
        tables["justification"] = justification_table(final, key, processed)
        codes = [c for c in final.columns if c not in ("item_id", "first_reply", "reply")]
        coding_tables["code_counts"] = tables["code_counts"] = code_counts(final, key, codes)
        if (coding_dir / "coder1.csv").exists() and (coding_dir / "coder2.csv").exists():
            coders = [pd.read_csv(coding_dir / f"coder{i}.csv", encoding="utf-8-sig") for i in (1, 2)]
            coding_tables["kappa"] = tables["kappa"] = kappa_table(*coders, codes)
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
        "tab_runs.tex": runs_tex(tables["runs"]),
        "supplement.tex": supplement_tex(tables),
    }
    if "code_counts" in coding_tables:
        outputs["tab_coding.tex"] = coding_tex(coding_tables["code_counts"], coding_tables.get("kappa"))
    for name, text in outputs.items():
        (generated / name).write_text(text, encoding="utf-8")
    values = macros(processed, tables)
    write_macros(values, generated / "results.tex")
    return values
