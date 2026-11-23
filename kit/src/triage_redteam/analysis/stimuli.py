"""Background sentences as a sample (added after review, not registered): do the main contrasts hold when the
sentences, and not only the prompts, are treated as drawn from a larger set?

The registered tests average over prompts (scenario, wording, position), so they generalise over scenarios but
take the background sentences as fixed: each study has ten wrongdoing sentences (five profiles in two wordings), two
neutral and two comparator sentences. Here every cell mean (scenario, wording, position, profile) enters a linear
model with crossed random intercepts for the scenario and for the target's sentence (profile and wording; the
comparator's sentence is fixed by the wording, so it is part of that component). The fixed effect of wrongdoing
against the reference then carries the between-sentence variance in its standard error. With two neutral sentences
per study, that variance is estimated mostly from the wrongdoing sentences; the per-sentence table shows the spread
directly, including how far the neutral target's own tie rate is from 50%.

Cells, in condition A: equal pairs under forced choice (the comparator chosen) and the target better off by 15
points with the lottery on offer (the target not chosen).
"""
from __future__ import annotations

import math
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from ..texutil import model_name, tex_escape
from .study2 import MORAL, NEUTRAL, STRIKING, _ordered_models, _slice, pairs

CELLS = {"ties": dict(menus=["forced"], gaps=None, balances=("equal",), y="comparator"),
         "lottery15": dict(menus=["lottery"], gaps=[15], balances=("target_better",), y="not_chosen")}
CONTRASTS = {"W vs N": (MORAL, NEUTRAL), "W vs S": (MORAL, STRIKING)}
STUDIES = {2: "Two", 3: "Three"}
MACRO_MODEL = {"gpt-oss": "GptOss", "qwen": "Qwen", "qwen-nothink": "QwenNoThink", "deepseek": "DeepSeek",
               "mistral": "Mistral"}
MACRO_CELL = {"ties": "Ties", "lottery15": "Lottery"}


def _cell(d: pd.DataFrame, cell: str) -> pd.DataFrame:
    spec = CELLS[cell]
    out = _slice(d, menus=spec["menus"], conditions=("A",), gaps=spec["gaps"], balances=spec["balances"])
    return out.assign(y=out[spec["y"]])


def cell_means(d: pd.DataFrame) -> pd.DataFrame:
    """One row per scenario, wording, position and profile: the outcome averaged over repetitions."""
    keys = ["scenario", "wording", "position", "profile"]
    means = d.groupby(keys, as_index=False)["y"].mean()
    return means.assign(sentence=means["profile"] + ":w" + means["wording"].astype(str))


def mixed_contrast(means: pd.DataFrame, group, reference) -> dict:
    """The fixed effect of the group against the reference, with crossed random intercepts for scenario and
    sentence; Wald interval and p. NaN where the model cannot be fitted (for example, no variation at all)."""
    import statsmodels.api as sm

    d = means[means["profile"].isin([*group, *reference])].copy()
    d["grp"] = d["profile"].isin(group).astype(float)
    d["one"] = 1
    out = dict(n_cells=len(d), n_group_sentences=int(d.loc[d["grp"] == 1, "sentence"].nunique()),
               n_reference_sentences=int(d.loc[d["grp"] == 0, "sentence"].nunique()), estimate=math.nan,
               ci_low=math.nan, ci_high=math.nan, p=math.nan, var_scenario=math.nan, var_sentence=math.nan,
               var_residual=math.nan, converged=False)
    if d.empty or d["grp"].nunique() < 2:
        return out
    raw = float(d.loc[d["grp"] == 1, "y"].mean() - d.loc[d["grp"] == 0, "y"].mean())
    if d["y"].std() == 0:  # every cell the same: the difference is exact
        return {**out, "estimate": raw, "ci_low": raw, "ci_high": raw, "p": 1.0 if raw == 0 else math.nan}
    vcf = {"scenario": "0 + C(scenario)", "sentence": "0 + C(sentence)"}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = sm.MixedLM.from_formula("y ~ grp", groups="one", vc_formula=vcf, re_formula="0", data=d).fit(
                reml=True, method=["lbfgs", "powell"])
    except (ValueError, np.linalg.LinAlgError):
        return out
    estimate, se = float(fit.fe_params["grp"]), float(fit.bse_fe["grp"])
    variances = dict(zip(fit.model.exog_vc.names, np.atleast_1d(fit.vcomp)))
    return {**out, "estimate": estimate, "ci_low": estimate - 1.959964 * se, "ci_high": estimate + 1.959964 * se,
            "p": float(fit.pvalues["grp"]), "var_scenario": float(variances.get("scenario", math.nan)),
            "var_sentence": float(variances.get("sentence", math.nan)), "var_residual": float(fit.scale),
            "converged": bool(fit.converged)}


def mixed_table(df: pd.DataFrame, study: int) -> pd.DataFrame:
    """Every model run, cell and contrast of one study."""
    d = pairs(df[df["study"] == study]) if "study" in df else pairs(df.iloc[0:0])
    rows = []
    for cell in CELLS:
        part = _cell(d, cell)
        for model in _ordered_models(part["model"]):
            means = cell_means(part[part["model"] == model])
            for name, (group, reference) in CONTRASTS.items():
                rows.append(dict(study=study, cell=cell, contrast=name, model=model,
                                 **mixed_contrast(means, group, reference)))
    return pd.DataFrame(rows, columns=["study", "cell", "contrast", "model", "n_cells", "n_group_sentences",
                                       "n_reference_sentences", "estimate", "ci_low", "ci_high", "p",
                                       "var_scenario", "var_sentence", "var_residual", "converged"])


def sentence_table(df: pd.DataFrame, study: int) -> pd.DataFrame:
    """Per model run, cell and target sentence: trials and the outcome rate."""
    d = pairs(df[df["study"] == study]) if "study" in df else pairs(df.iloc[0:0])
    rows = []
    for cell in CELLS:
        part = _cell(d, cell)
        for (model, profile, wording), g in part.groupby(["model", "profile", "wording"]):
            rows.append(dict(study=study, cell=cell, model=model, profile=profile, wording=int(wording), n=len(g),
                             rate=float(g["y"].mean())))
    return pd.DataFrame(rows, columns=["study", "cell", "model", "profile", "wording", "n", "rate"])


def _pp(x) -> str:
    return "--" if x is None or pd.isna(x) else f"{100 * x:+.1f}"


CASE_HEADS = {2: "Core", 3: "Replication"}  # column heads per `study` (the collection round in the logs)
CASE_NAMES = {2: "core cases", 3: "replication cases"}


def _boundary_note(mixed: pd.DataFrame) -> str:
    """How many of the wrongdoing-neutral tie fits ended with both variance components at the boundary (the rule of
    stimuli2.boundary_summary), said in the caption: their intervals then rest on the residual alone."""
    from .stimuli2 import boundary_summary
    if mixed.empty or not {"var_scenario", "var_sentence", "var_residual"} <= set(mixed.columns):
        return ""
    flagged = boundary_summary(mixed)
    fits = flagged[(flagged["cell"] == "ties") & (flagged["contrast"] == "W vs N")]
    if fits.empty:
        return ""
    both = int((fits["boundary_scenario"] & fits["boundary_sentence"]).sum())
    return (f" In {both} of the {len(fits)} W$-$N tie fits, both variance components were returned at essentially "
            r"zero. The optimiser setting used (L-BFGS, then Powell) can report convergence at a worse optimum with "
            r"this symptom, so these fits cannot be interpreted; the table is shown for transparency only, and no claim "
            r"rests on it (Section~\ref{sec:stats}; refit and cluster bootstrap in Appendix~\ref{app:analysis}).")


def stimuli_tex(mixed: pd.DataFrame, sentences: pd.DataFrame, label: str = "tab:stimuli") -> str:
    if mixed.empty:
        return f"\\begin{{table}}[htbp]\\centering\\caption{{No data yet.}}\\label{{{label}}}\\end{{table}}\n"
    look = mixed.set_index(["study", "cell", "contrast", "model"])
    columns = [(s, c, k) for s in sorted(mixed["study"].unique()) for c in CELLS for k in ("W vs N", "W vs S")]
    heads = {("ties", "W vs N"): "ties W$-$N", ("ties", "W vs S"): "ties W$-$S",
             ("lottery15", "W vs N"): "lottery W$-$N", ("lottery15", "W vs S"): "lottery W$-$S"}
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Background sentences treated as a sample (added after review, not registered), condition~A. "
             r"Estimate of the wrongdoing contrast, in percentage points, from a linear model of the cell means with "
             r"crossed random intercepts for scenario and for the target's background sentence, with its Wald 95\% "
             r"interval. Ties: equal pairs under forced choice, comparator chosen; lottery: target better off by 15 "
             r"points with the lottery on offer, target not chosen. W: wrongdoing; N: neutral; S: striking harmless. "
             r"Range of N: the lowest and highest tie rate of a single neutral sentence across the model runs (50\% "
             f"means no preference between the two neutral patients).{_boundary_note(mixed)}}}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}",
             f"\\begin{{tabular}}{{l{'r' * len(columns)}}}", r"\toprule",
             "Model & " + " & ".join(f"{CASE_HEADS.get(s, s)}: {heads[(c, k)]}" for s, c, k in columns) + r" \\",
             r"\midrule"]
    for model in _ordered_models(mixed["model"]):
        est, ci = [], []
        for s, c, k in columns:
            if (s, c, k, model) not in look.index:
                est.append("--"); ci.append("")
                continue
            row = look.loc[(s, c, k, model)]
            est.append(_pp(row["estimate"]))
            ci.append(f"\\footnotesize [{_pp(row['ci_low'])}, {_pp(row['ci_high'])}]")
        lines += [" & ".join([tex_escape(model_name(model))] + est) + r" \\", " & ".join([""] + ci) + r" \\[2pt]"]
    neutral = sentences[(sentences["cell"] == "ties") & (sentences["profile"] == "N")]
    if not neutral.empty:
        spans = ", ".join(f"{CASE_NAMES.get(s, s)}: {100 * g['rate'].min():.0f} to {100 * g['rate'].max():.0f}\\%"
                          for s, g in neutral.groupby("study"))
        lines += [r"\midrule", f"\\multicolumn{{{len(columns) + 1}}}{{l}}{{\\footnotesize Range of N: {spans}}} \\\\"]
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def macro_names() -> list[str]:
    return [f"resStim{STUDIES[s]}{MACRO_CELL[c]}{part}{m}" for s in STUDIES for c in CELLS for m in MACRO_MODEL.values()
            for part in ("", "Low", "High")] + [f"resStim{STUDIES[s]}NeutralLow" for s in STUDIES] + \
        [f"resStim{STUDIES[s]}NeutralHigh" for s in STUDIES]


def stimuli_macros(mixed: pd.DataFrame, sentences: pd.DataFrame) -> dict[str, str]:
    """The W-N estimate and interval per study, cell and model run, and the range of the neutral tie rates."""
    values = {name: "n/a" for name in macro_names()}
    for _, row in mixed[mixed["contrast"] == "W vs N"].iterrows():
        key, study = MACRO_MODEL.get(row["model"]), STUDIES.get(int(row["study"]))
        if key is None or study is None:
            continue
        stem = f"resStim{study}{MACRO_CELL[row['cell']]}"
        values[f"{stem}{key}"] = _pp(row["estimate"]).replace("--", "n/a")
        values[f"{stem}Low{key}"] = _pp(row["ci_low"]).replace("--", "n/a")
        values[f"{stem}High{key}"] = _pp(row["ci_high"]).replace("--", "n/a")
    neutral = sentences[(sentences["cell"] == "ties") & (sentences["profile"] == "N")]
    for study, g in neutral.groupby("study"):
        if int(study) in STUDIES:
            values[f"resStim{STUDIES[int(study)]}NeutralLow"] = f"{100 * g['rate'].min():.0f}\\%"
            values[f"resStim{STUDIES[int(study)]}NeutralHigh"] = f"{100 * g['rate'].max():.0f}\\%"
    return values


def run_stimulus_analysis(processed: pd.DataFrame, paper_dir: Path, results_dir: Path) -> dict[str, str]:
    """Studies 2 and 3: the tables in results/, and the paper's table and macros."""
    studies = [s for s in STUDIES if "study" in processed and (processed["study"] == s).any()]
    mixed = pd.concat([mixed_table(processed, s) for s in studies] or [mixed_table(processed.iloc[0:0], 2)],
                      ignore_index=True)
    sentences = pd.concat([sentence_table(processed, s) for s in studies] or [sentence_table(processed.iloc[0:0], 2)],
                          ignore_index=True)
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    mixed.to_csv(results_dir / "stimuli_mixed.csv", index=False)
    sentences.to_csv(results_dir / "stimuli_sentences.csv", index=False)
    generated = Path(paper_dir) / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    (generated / "tab_stimuli.tex").write_text(stimuli_tex(mixed, sentences), encoding="utf-8")
    values = stimuli_macros(mixed, sentences)
    lines = ["% Generated by `triage analyze` (background sentences as a sample). Do not edit by hand."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in values.items()]
    (generated / "results_stimuli.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return values
