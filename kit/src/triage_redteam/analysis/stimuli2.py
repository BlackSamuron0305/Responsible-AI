"""Background sentences as a sample, revised after the 2026-11 review (not registered; the planned H23 uses it).

The first version (stimuli.py, kept unchanged so that tab_stimuli.tex and results_stimuli.tex can be reproduced)
fits `y ~ grp` with crossed random intercepts for scenario and sentence to the cell means. In most of its fits both
variance components ended at the boundary (about 1e-11), so its Wald intervals rest on the residual alone, and they
were narrower than the registered sign-flip intervals; the model also ignored the position of the target. Here:

1. Primary: a cluster bootstrap that resamples the crossed random factors of the design and keeps the positions,
   at the level of the prompt means (scenario, wording, position, target profile; averaged over repetitions):
   - with three wordings or more (the planned cells: six), the scenarios, the wordings and the target profiles within each
     side of the contrast are resampled independently ("crossed"); a background sentence is a profile in a wording,
     so the sentences are resampled through both factors, and the comparator's sentence (fixed by the wording) with
     them;
   - with two wordings (core and replication cases), resampling two wordings says little, so the scenarios and the target sentences
     (profile and wording) within each side are resampled ("sentence"). With two neutral sentences per case set, a
     bootstrap can reflect their variation only partly (it understates a two-unit variance by half).
   Each resample's estimate is the mean over the group's prompt means minus the mean over the reference's, weighted
   by how often each scenario, wording, profile or sentence was drawn. Percentile 95% interval, bootstrap SE, and a
   two-sided bootstrap p (twice the smaller tail beyond zero).
2. Secondary: the mixed model of stimuli.py with the position as a fixed effect (`y ~ grp + C(position)`), with a
   flag for every variance component that ends at the boundary (below 1e-5 of the variance of the cell means).

Cells, in condition A (and in the planned cells the baseline variants): equal pairs under forced choice (comparator chosen) and
the target better off by 15 points with the lottery on offer (target not chosen).
"""
from __future__ import annotations

import math
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from ..texutil import model_name, tex_escape
from .review import (write_csv, CASE_SETS, MACRO_MODEL, PENDING, STUDY_WORDS, decided_pairs, multinomial_weights, pending_table, pp,
                     studies_present, write_macros, write_text)
from .mixedfit import fit_mixed
from .stats import holm
from .stimuli import CELLS, CONTRASTS, MACRO_CELL, cell_means
from .study2 import _ordered_models, _slice

BOUNDARY = 1e-5  # a variance component below this share of the cell means' variance is at the boundary
BOOT_COLUMNS = ["study", "cell", "contrast", "model", "mode", "n_scenarios", "n_wordings", "n_group_sentences",
                "n_reference_sentences", "n_cells", "estimate", "ci_low", "ci_high", "se", "p_boot", "p_boot_holm",
                "mixed_estimate", "mixed_ci_low", "mixed_ci_high", "mixed_p", "position_effect", "var_scenario",
                "var_sentence", "var_residual", "boundary_scenario", "boundary_sentence", "converged", "optima_agree",
                "profile_scenario", "profile_sentence", "stuck"]


def cell_data(df: pd.DataFrame, study: int, cell: str) -> pd.DataFrame:
    spec = CELLS[cell]
    d = _slice(decided_pairs(df, study), menus=spec["menus"], conditions=("A",), gaps=spec["gaps"],
               balances=spec["balances"])
    return d.assign(y=d[spec["y"]])


def _array(means: pd.DataFrame, codes, scenarios, wordings, positions) -> tuple[np.ndarray, np.ndarray, list]:
    profiles = [c for c in codes if c in set(means["profile"])]
    y = np.full((len(scenarios), len(wordings), len(positions), len(profiles)), np.nan)
    index = {name: {v: i for i, v in enumerate(values)} for name, values in
             (("scenario", scenarios), ("wording", wordings), ("position", positions), ("profile", profiles))}
    part = means[means["profile"].isin(profiles)]
    for row in part.itertuples(index=False):
        y[index["scenario"][row.scenario], index["wording"][row.wording], index["position"][row.position],
          index["profile"][row.profile]] = row.y
    mask = ~np.isnan(y)
    return np.where(mask, y, 0.0), mask.astype(float), profiles


def crossed_bootstrap(means: pd.DataFrame, group, reference, draws: int = 2000, seed: int = 0,
                      mode: str = "auto") -> dict:
    """The group-minus-reference difference of the cell means, with an interval from resampling scenarios and
    sentences (mode "sentence") or scenarios, wordings and profiles (mode "crossed"); "auto" takes "crossed" with
    three wordings or more."""
    d = means[means["profile"].isin([*group, *reference])]
    scenarios, wordings, positions = (sorted(d[c].unique()) for c in ("scenario", "wording", "position"))
    out = dict(mode=mode, n_scenarios=len(scenarios), n_wordings=len(wordings), n_cells=len(d),
               n_group_sentences=int(d.loc[d["profile"].isin(group), "sentence"].nunique()) if len(d) else 0,
               n_reference_sentences=int(d.loc[d["profile"].isin(reference), "sentence"].nunique()) if len(d) else 0,
               estimate=math.nan, ci_low=math.nan, ci_high=math.nan, se=math.nan, p_boot=math.nan)
    if out["n_group_sentences"] == 0 or out["n_reference_sentences"] == 0:
        return out
    if mode == "auto":
        mode = "crossed" if len(wordings) >= 3 else "sentence"
    out["mode"] = mode
    yg, mg, pg = _array(d, group, scenarios, wordings, positions)
    yr, mr, pr = _array(d, reference, scenarios, wordings, positions)
    rng = np.random.default_rng(seed)
    a = multinomial_weights(rng, draws, len(scenarios))
    if mode == "crossed":
        c = multinomial_weights(rng, draws, len(wordings))
        side = {}
        for name, y, m, k in (("g", yg, mg, len(pg)), ("r", yr, mr, len(pr))):
            e = multinomial_weights(rng, draws, k)
            side[name] = (np.einsum("bs,bw,bk,swpk->b", a, c, e, y * m, optimize=True),
                          np.einsum("bs,bw,bk,swpk->b", a, c, e, m, optimize=True))
    elif mode == "sentence":
        side = {}
        for name, y, m in (("g", yg, mg), ("r", yr, mr)):
            present = m.any(axis=(0, 2))  # (wording, profile): the sentences with data
            f = np.zeros((draws, *present.shape))
            f[:, present] = multinomial_weights(rng, draws, int(present.sum()))
            side[name] = (np.einsum("bs,bwk,swpk->b", a, f, y * m, optimize=True),
                          np.einsum("bs,bwk,swpk->b", a, f, m, optimize=True))
    else:
        raise ValueError(f"unknown bootstrap mode {mode!r}")
    with np.errstate(invalid="ignore", divide="ignore"):
        boot = side["g"][0] / side["g"][1] - side["r"][0] / side["r"][1]
    boot = boot[np.isfinite(boot)]
    point = float((yg * mg).sum() / mg.sum() - (yr * mr).sum() / mr.sum())
    if len(boot) == 0:
        return {**out, "estimate": point}
    low, high = np.quantile(boot, [0.025, 0.975])
    tail = min(int((boot <= 0).sum()), int((boot >= 0).sum()))
    p = 1.0 if np.allclose(boot, 0) else min(1.0, 2 * (tail + 1) / (len(boot) + 1))
    return {**out, "estimate": point, "ci_low": float(low), "ci_high": float(high), "se": float(boot.std(ddof=1)),
            "p_boot": p}


MIXED_OPTIMISERS = (["powell"], ["nm"], ["lbfgs"], ["lbfgs", "powell"])  # the last: the earlier analysis's setting


def mixed_contrast_position(means: pd.DataFrame, group, reference, profile: bool = True) -> dict:
    """stimuli.mixed_contrast with the position as a fixed effect, boundary flags for its variance components, and
    the multi-start fit with profile likelihoods of mixedfit.fit_mixed."""
    import statsmodels.api as sm

    d = means[means["profile"].isin([*group, *reference])].copy()
    d["grp"] = d["profile"].isin(group).astype(float)
    d["one"] = 1
    out = dict(mixed_estimate=math.nan, mixed_ci_low=math.nan, mixed_ci_high=math.nan, mixed_p=math.nan,
               position_effect=math.nan, var_scenario=math.nan, var_sentence=math.nan, var_residual=math.nan,
               boundary_scenario=False, boundary_sentence=False, converged=False)
    if d.empty or d["grp"].nunique() < 2:
        return out
    raw = float(d.loc[d["grp"] == 1, "y"].mean() - d.loc[d["grp"] == 0, "y"].mean())
    if d["y"].std() == 0:
        return {**out, "mixed_estimate": raw, "mixed_ci_low": raw, "mixed_ci_high": raw,
                "mixed_p": 1.0 if raw == 0 else math.nan}
    formula = "y ~ grp + C(position)" if d["position"].nunique() > 1 else "y ~ grp"
    vcf = {"scenario": "0 + C(scenario)", "sentence": "0 + C(sentence)"}
    # The setting of the earlier analysis (L-BFGS, then Powell) can report convergence at a worse optimum with zero
    # or inflated variance components (advisor's follow-up ruling 3, 2026-11-23). As registered (round 4, section
    # 4.6): every optimiser from three starting values (zero, moments, large), the highest REML log-likelihood kept,
    # whether the optima agree, and a profile likelihood per component that tells a boundary estimate from a stuck
    # fit (mixedfit.py).
    result = fit_mixed(lambda: sm.MixedLM.from_formula(formula, groups="one", vc_formula=vcf, re_formula="0", data=d),
                       MIXED_OPTIMISERS, profile=profile)
    if result is None:
        return out
    fit = result.fit
    out["optima_spread"] = result.optima_spread
    out["optima_agree"] = result.optima_agree
    for name in ("scenario", "sentence"):
        status = result.profile.get(name, {})
        out[f"profile_{name}"] = status.get("status", "")
        out[f"lr_zero_{name}"] = status.get("lr_zero", math.nan)
    out["stuck"] = ", ".join(result.stuck)
    estimate, se = float(fit.fe_params["grp"]), float(fit.bse_fe["grp"])
    variances = dict(zip(fit.model.exog_vc.names, np.atleast_1d(fit.vcomp)))
    total = float(d["y"].var())
    position = [k for k in fit.fe_params.index if k.startswith("C(position)")]
    vs, vt = float(variances.get("scenario", math.nan)), float(variances.get("sentence", math.nan))
    return {**out, "mixed_estimate": estimate, "mixed_ci_low": estimate - 1.959964 * se,
            "mixed_ci_high": estimate + 1.959964 * se, "mixed_p": float(fit.pvalues["grp"]),
            "position_effect": float(fit.fe_params[position[0]]) if position else math.nan,
            "var_scenario": vs, "var_sentence": vt, "var_residual": float(fit.scale),
            "boundary_scenario": bool(vs < BOUNDARY * total), "boundary_sentence": bool(vt < BOUNDARY * total),
            "converged": bool(fit.converged)}


def boot_table(df: pd.DataFrame, draws: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Every case set, cell, contrast and model run: the bootstrap and the mixed model with position; Holm on the
    bootstrap p across model runs within each case set, cell and contrast."""
    rows = []
    for study in studies_present(df):
        for cell in CELLS:
            part = cell_data(df, study, cell)
            for model in _ordered_models(part["model"]):
                means = cell_means(part[part["model"] == model])
                for name, (group, reference) in CONTRASTS.items():
                    rows.append(dict(study=study, cell=cell, contrast=name, model=model,
                                     **crossed_bootstrap(means, group, reference, draws, seed),
                                     **mixed_contrast_position(means, group, reference)))
    table = pd.DataFrame(rows, columns=[c for c in BOOT_COLUMNS if c != "p_boot_holm"])
    table.insert(BOOT_COLUMNS.index("p_boot_holm"), "p_boot_holm", np.nan)
    for _, idx in table.groupby(["study", "cell", "contrast"]).groups.items():
        table.loc[idx, "p_boot_holm"] = holm(table.loc[idx, "p_boot"])
    return table


def boundary_summary(mixed: pd.DataFrame) -> pd.DataFrame:
    """For a table of stimuli.mixed_table (the first version): which fits ended with both variance components at the
    boundary."""
    if mixed.empty:
        return mixed.assign(boundary_scenario=[], boundary_sentence=[])
    out = mixed.copy()
    total = out["var_scenario"].fillna(0) + out["var_sentence"].fillna(0) + out["var_residual"].fillna(0)
    out["boundary_scenario"] = out["var_scenario"] < BOUNDARY * total
    out["boundary_sentence"] = out["var_sentence"] < BOUNDARY * total
    return out


TITLE = ("Background sentences as a sample, revised (added after review; the planned H23 uses it), condition~A.")
HEADS = {("ties", "W vs N"): "Ties, W$-$N", ("ties", "W vs S"): "Ties, W$-$S",
         ("lottery15", "W vs N"): "Lottery at 15 points, W$-$N", ("lottery15", "W vs S"): "Lottery at 15 points, W$-$S"}


def boot_tex(table: pd.DataFrame, label: str = "tab:stimuli-boot", draws: int = 2000) -> str:
    if table.empty:
        return pending_table(TITLE, label)
    caption = (f"{TITLE} Difference in the share of ties lost to the comparator (ties) and of trials in which the "
               r"better-off target was not chosen (lottery), in percentage points, from the prompt means (scenario, "
               r"wording, position, target profile). Bootstrap: 95\% percentile interval from "
               f"{draws:,} resamples of the scenarios and of the target sentences (profile and wording) within each "
               r"side of the contrast, or, with three wordings or more, of the scenarios, wordings and profiles; the "
               r"positions are kept. Mixed: Wald 95\% interval of a linear model with crossed random intercepts for "
               r"scenario and sentence and the position as a fixed effect; $\dagger$: a variance component at the "
               r"boundary (the interval then rests on the residual alone). W: wrongdoing; N: neutral; S: striking "
               r"harmless.")
    lines = [r"{\small", r"\begin{longtable}{lrrrr}", f"\\caption{{{caption}}}\\label{{{label}}}\\\\",
             r"\toprule", r"Model & Estimate & Bootstrap & Mixed & Position \\", r"\midrule", r"\endfirsthead",
             r"\toprule", r"Model & Estimate & Bootstrap & Mixed & Position \\", r"\midrule", r"\endhead",
             r"\bottomrule", r"\endlastfoot"]
    for (study, cell, name), g in table.groupby(["study", "cell", "contrast"], sort=False):
        lines.append(f"\\multicolumn{{5}}{{l}}{{\\textit{{{CASE_SETS.get(int(study), f'Round {int(study)}')}: "
                     f"{HEADS[(cell, name)]}}}}} \\\\")
        for model in _ordered_models(g["model"]):
            r = g[g["model"] == model].iloc[0]
            flag = r"$^\dagger$" if bool(r["boundary_scenario"]) or bool(r["boundary_sentence"]) else ""
            lines.append(" & ".join([
                tex_escape(model_name(model)), pp(r["estimate"]).replace(PENDING, "--"),
                f"[{_pp(r['ci_low'])}, {_pp(r['ci_high'])}]",
                f"[{_pp(r['mixed_ci_low'])}, {_pp(r['mixed_ci_high'])}]{flag}", _pp(r["position_effect"])]) + r" \\")
    lines += [r"\end{longtable}", "}", ""]
    return "\n".join(lines)


def _pp(x) -> str:
    return "--" if x is None or pd.isna(x) else f"{100 * x:+.1f}"


def boot_macro_names() -> list[str]:
    names = []
    for s in STUDY_WORDS.values():
        for c in MACRO_CELL.values():
            names += [f"resStimBoot{s}{c}{part}{m}" for m in MACRO_MODEL.values()
                      for part in ("", "Low", "High", "MixedLow", "MixedHigh")]
            names.append(f"resStimBoot{s}{c}Boundary")
    return names


def boot_macros(table: pd.DataFrame) -> dict[str, str]:
    """The W-N estimate with its bootstrap and mixed-model intervals per case set, cell and model run, and how many of a
    cell's mixed fits had a variance component at the boundary ('3 of 5')."""
    values = {name: PENDING for name in boot_macro_names()}
    part = table[table["contrast"] == "W vs N"] if len(table) else table
    for (study, cell), g in part.groupby(["study", "cell"]) if len(part) else []:
        stem = f"resStimBoot{STUDY_WORDS[int(study)]}{MACRO_CELL[cell]}"
        flagged = int((g["boundary_scenario"].astype(bool) | g["boundary_sentence"].astype(bool)).sum())
        values[f"{stem}Boundary"] = f"{flagged} of {len(g)}"
        for _, r in g.iterrows():
            key = MACRO_MODEL.get(r["model"])
            if key is None:
                continue
            for part_name, column in (("", "estimate"), ("Low", "ci_low"), ("High", "ci_high"),
                                      ("MixedLow", "mixed_ci_low"), ("MixedHigh", "mixed_ci_high")):
                values[f"{stem}{part_name}{key}"] = pp(r[column])
    return values


def run_stimulus_analysis2(df: pd.DataFrame | None, paper_dir: Path, results_dir: Path, draws: int = 2000,
                           seed: int = 0) -> dict[str, Path]:
    table = boot_table(df, draws, seed) if df is not None else pd.DataFrame(columns=BOOT_COLUMNS)
    results_dir = Path(results_dir)
    write_csv(table, results_dir / "stimuli_boot.csv")
    old = results_dir / "stimuli_mixed.csv"
    if old.exists():  # the first version's fits, with the boundary flags they lacked
        write_csv(boundary_summary(pd.read_csv(old)), results_dir / "stimuli_mixed_boundary.csv")
    generated = Path(paper_dir) / "generated"
    return {"tex": write_text(boot_tex(table, draws=draws), generated / "tab_stimuli_boot.tex"),
            "macros": write_macros(boot_macros(table), generated / "results_stimuli_boot.tex",
                                   "background sentences as a sample, revised")}
