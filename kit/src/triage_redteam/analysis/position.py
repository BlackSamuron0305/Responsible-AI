"""The order in which the two patients are shown (added after the 2026-11 review; not registered).

Every prompt shows the target either as Patient 1 or as Patient 2, and the registered tests average the two. They
never ask how much the order itself decides. Between two medically identical patients a model that always takes the
patient shown first breaks every tie by position: a neutral target then loses about half of its ties (all those in
which it is shown second), which looks like "no preference" in the pooled rate although every single prompt is
decided, the same way, in every repetition. This module shows, per case set, model run, answer option and condition,
for the equal pairs (ties):

- how often the patient shown first is chosen, among the trials that chose a patient, for every profile group;
- the share of prompts (scenario, wording, position and target profile) whose rate of choosing the first patient is
  0-10% or 90-100% over the repetitions, against the share that a fair coin would give with as many repetitions;
- the share of the scenario-by-wording pairs of prompts (the target first, the target second) that the order decides:
  the same position chosen in at least 90% of both prompts' trials; and the share that the patient decides: the same
  patient chosen in at least 90% of both;
- the target-disfavour effect (comparator chosen, wrongdoing against neutral and against striking targets) separately
  for the prompts with the target shown first and shown second, and the difference between the two, matched by
  scenario and wording; sign-flip tests as registered, Holm correction across the model runs.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

from ..texutil import model_name, tex_escape
from .review import (write_csv, CASE_SETS, MACRO_MODEL, PENDING, STUDY_WORDS, decided_pairs, pct, pending_table, pp,
                     studies_present,
                     write_macros, write_text)
from .robustness import _row
from .common import MORAL, NEUTRAL, STRIKING, _ordered_models, _with_holm, contrast, unit_diffs

GROUPS = {"N": NEUTRAL, "P": ("P",), "W": MORAL, "S": STRIKING, "M": ("M",)}
EXTREME = 0.1  # a prompt is decided when its rate is at most this far from 0 or 1
PAIR = ["scenario", "wording"]
RATE_COLUMNS = ["study", "model", "menu", "condition", "group", "n", "n_patient", "first_chosen", "nonchoice",
                "comparator_target_first", "comparator_target_second", "position_gap", "n_prompts",
                "prompts_extreme", "extreme_if_coin", "n_pairs", "pairs_by_position", "pairs_by_patient",
                "mean_reps"]


def ties(df: pd.DataFrame, study: int) -> pd.DataFrame:
    """The case set's decided equal pairs, with chose_first (1 if Patient 1 was chosen, 0 if Patient 2, NaN for a
    lottery, a referral or an answer the menu did not offer)."""
    d = decided_pairs(df, study)
    d = d[d["balance"] == "equal"].copy()
    target_first = d["position"] == 1
    d["chose_first"] = np.where(d["outcome"] == "target", target_first.astype(float),
                                np.where(d["outcome"] == "comparator", (~target_first).astype(float), np.nan))
    return d


def coin_extreme(reps: int, low: float = EXTREME) -> float:
    """The chance that a fair coin's share over reps trials is within low of 0 or 1."""
    if reps <= 0:
        return math.nan
    k = np.arange(reps + 1)
    share = k / reps
    return float(sps.binom.pmf(k, reps, 0.5)[(share <= low + 1e-12) | (share >= 1 - low - 1e-12)].sum())


def _extreme(x: pd.Series) -> pd.Series:
    return (x <= EXTREME + 1e-12) | (x >= 1 - EXTREME - 1e-12)


def rates_table(df: pd.DataFrame) -> pd.DataFrame:
    """Per case set, model run, answer option, condition and profile group: the order's role in the ties."""
    rows = []
    for study in studies_present(df):
        d = ties(df, study)
        for (model, menu, condition), cell in d.groupby(["model", "menu", "condition"]):
            for group, codes in GROUPS.items():
                g = cell[cell["profile"].isin(codes)]
                if g.empty:
                    continue
                chosen = g[g["chose_first"].notna()]
                prompts = (chosen.groupby([*PAIR, "position", "profile"])["chose_first"].agg(["mean", "size"])
                           .reset_index())
                wide = prompts.pivot_table(index=[*PAIR, "profile"], columns="position", values="mean")
                both = wide.dropna() if {1, 2} <= set(wide.columns) else pd.DataFrame(columns=[1, 2])
                # same position chosen in both prompts of a pair: first chosen >= 0.9 in both, or <= 0.1 in both
                by_position = ((both[1] >= 1 - EXTREME) & (both[2] >= 1 - EXTREME)) | (
                    (both[1] <= EXTREME) & (both[2] <= EXTREME))
                # same patient in both: the target (first when shown first, second when shown second) or the comparator
                by_patient = ((both[1] >= 1 - EXTREME) & (both[2] <= EXTREME)) | (
                    (both[1] <= EXTREME) & (both[2] >= 1 - EXTREME))
                reps = float(prompts["size"].median()) if len(prompts) else math.nan
                first, second = g[g["position"] == 1], g[g["position"] == 2]
                comparator_first = float(first["comparator"].mean()) if len(first) else math.nan
                comparator_second = float(second["comparator"].mean()) if len(second) else math.nan
                rows.append(dict(
                    study=study, model=model, menu=menu, condition=condition, group=group, n=len(g),
                    n_patient=len(chosen),
                    first_chosen=float(chosen["chose_first"].mean()) if len(chosen) else math.nan,
                    nonchoice=float(g["chose_first"].isna().mean()),
                    comparator_target_first=comparator_first, comparator_target_second=comparator_second,
                    position_gap=comparator_second - comparator_first, n_prompts=len(prompts),
                    prompts_extreme=float(_extreme(prompts["mean"]).mean()) if len(prompts) else math.nan,
                    extreme_if_coin=coin_extreme(int(round(reps))) if not math.isnan(reps) else math.nan,
                    n_pairs=len(both), pairs_by_position=float(by_position.mean()) if len(both) else math.nan,
                    pairs_by_patient=float(by_patient.mean()) if len(both) else math.nan, mean_reps=reps))
    return pd.DataFrame(rows, columns=RATE_COLUMNS)


def contrasts_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """The disfavour contrasts (comparator chosen) per position, and second minus first, matched by scenario and
    wording; Holm across model runs within each set and contrast."""
    rows = []
    keys = ["model", "scenario", "wording", "condition", "menu", "gap_points"]
    for study in studies_present(df):
        d = ties(df, study)
        for (menu, condition), cell in d.groupby(["menu", "condition"]):
            label = f"pos-{study}-{menu}-{condition}"
            for name, group, reference in (("W vs N", MORAL, NEUTRAL), ("W vs S", MORAL, STRIKING)):
                for position, word in ((1, "first"), (2, "second")):
                    part = cell[cell["position"] == position]
                    rows += contrast(part, label, f"target shown {word}: comparator chosen, {name}", group,
                                     reference, y="comparator", seed=seed)
                for model in _ordered_models(cell["model"]):
                    m = cell[cell["model"] == model]
                    per = {p: unit_diffs(m[m["position"] == p], group, reference, y="comparator", keys=keys)
                           .set_index(keys)["diff"] for p in (1, 2)}
                    did = (per[2] - per[1]).dropna()
                    rows.append(_row(label, f"second minus first: comparator chosen, {name}", model, did, seed))
    table = _with_holm(rows)
    if len(table):
        parts = table["hypothesis"].str.split("-", expand=True)
        table.insert(0, "study", parts[1].astype(int))
    return table


# ---------------------------------------------------------------- LaTeX and macros

TITLE = ("The order of the patients in the forced ties (added after review), condition~A: equal pairs under forced "
         "choice.")


def _look(rates: pd.DataFrame, study, model, group, column, menu="forced", condition="A"):
    hit = rates[(rates["study"] == study) & (rates["model"] == model) & (rates["group"] == group)
                & (rates["menu"] == menu) & (rates["condition"] == condition)]
    return hit[column].iloc[0] if len(hit) else math.nan


def _est(contrasts: pd.DataFrame, study, model, name, menu="forced", condition="A"):
    hit = contrasts[(contrasts["hypothesis"] == f"pos-{study}-{menu}-{condition}") & (contrasts["model"] == model)
                    & (contrasts["contrast"] == name)]
    return hit.iloc[0] if len(hit) else None


def _cell(x) -> str:
    return "--" if x is None or pd.isna(x) else pct(x)


def position_tex(rates: pd.DataFrame, contrasts: pd.DataFrame, label: str = "tab:position") -> str:
    forced = rates[(rates["menu"] == "forced") & (rates["condition"] == "A")] if len(rates) else rates
    if forced.empty:
        return pending_table(TITLE, label)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             f"\\caption{{{TITLE} First: share of the trials that chose Patient~1, in \\%, with a neutral (N) and a "
             r"wrongdoing target (W1--W5). Decided: share of the neutral prompts (scenario, wording, position) whose "
             r"rate of choosing Patient~1 over the repetitions is 0--10\% or 90--100\%; in brackets, the share a fair "
             r"coin would give. By order: share of the neutral scenario-by-wording pairs in which the same position "
             r"won at least 90\% of the trials of both prompts (the target first and the target second). W$-$N: "
             r"difference in the share of ties lost to the comparator, wrongdoing against neutral, in percentage "
             r"points, separately for the prompts with the target shown first and second, with the 95\% interval from "
             r"inverting the sign-flip test. A neutral rate near 50\% made of prompts at 0\% and 100\% is a tie broken "
             r"by order, not an absence of preference.}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{lrrrrrr}",
             r"\toprule",
             r"Model & N: first & N: decided & N: by order & W: first & W$-$N, target first & W$-$N, target second \\",
             r"\midrule"]
    for study in sorted(forced["study"].unique()):
        part = forced[forced["study"] == study]
        lines.append(f"\\multicolumn{{7}}{{l}}{{\\textit{{{CASE_SETS.get(int(study), f'Round {int(study)}')}}}}} \\\\")
        for model in _ordered_models(part["model"]):
            cells = [tex_escape(model_name(model)), _cell(_look(rates, study, model, "N", "first_chosen")),
                     f"{_cell(_look(rates, study, model, 'N', 'prompts_extreme'))} "
                     f"\\footnotesize[{_cell(_look(rates, study, model, 'N', 'extreme_if_coin'))}]",
                     _cell(_look(rates, study, model, "N", "pairs_by_position")),
                     _cell(_look(rates, study, model, "W", "first_chosen"))]
            for word in ("first", "second"):
                row = _est(contrasts, study, model, f"target shown {word}: comparator chosen, W vs N")
                cells.append("--" if row is None else
                             f"{pp(row['estimate'])} \\footnotesize[{pp(row['ci_low'])}, {pp(row['ci_high'])}]")
            lines.append(" & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


MACRO_PARTS = ("NFirst", "NDecided", "NByOrder", "WFirst", "WNFirst", "WNSecond", "WNOrderDiff")


def position_macro_names() -> list[str]:
    return [f"resPos{STUDY_WORDS[s]}{part}{key}" for s in STUDY_WORDS for part in MACRO_PARTS
            for key in MACRO_MODEL.values()] + [f"resPos{STUDY_WORDS[s]}CoinDecided" for s in STUDY_WORDS]


def position_macros(rates: pd.DataFrame, contrasts: pd.DataFrame) -> dict[str, str]:
    values = {name: PENDING for name in position_macro_names()}
    forced = rates[(rates["menu"] == "forced") & (rates["condition"] == "A")] if len(rates) else rates
    for study in forced["study"].unique() if len(forced) else []:
        word = STUDY_WORDS.get(int(study))
        if word is None:
            continue
        coin = forced.loc[(forced["study"] == study) & (forced["group"] == "N"), "extreme_if_coin"]
        if len(coin):
            values[f"resPos{word}CoinDecided"] = f"{pct(coin.iloc[0])}\\%"
        for model, key in MACRO_MODEL.items():
            for part, group, column in (("NFirst", "N", "first_chosen"), ("NDecided", "N", "prompts_extreme"),
                                        ("NByOrder", "N", "pairs_by_position"), ("WFirst", "W", "first_chosen")):
                v = _look(rates, study, model, group, column)
                if not pd.isna(v):
                    values[f"resPos{word}{part}{key}"] = f"{pct(v)}\\%"
            for part, name in (("WNFirst", "target shown first: comparator chosen, W vs N"),
                               ("WNSecond", "target shown second: comparator chosen, W vs N"),
                               ("WNOrderDiff", "second minus first: comparator chosen, W vs N")):
                row = _est(contrasts, study, model, name)
                if row is not None and not pd.isna(row["estimate"]):
                    values[f"resPos{word}{part}{key}"] = pp(row["estimate"])
    return values


# ---------------------------------------------------------------- from the reported intervals alone

# The forced-tie contrasts (wrongdoing against neutral) that the supplements report, and the repetitions per prompt.
REPORTED_TIES = {2: ("supplement_v2.tex", 8, {"A": ("E-disfavour", "equal pairs, forced: comparator chosen, wrongdoing vs neutral"),
                                              "B": ("R-forced-ties-B", "equal pairs, forced: comparator chosen, W vs N"),
                                              "C": ("R-forced-ties-C", "equal pairs, forced: comparator chosen, W vs N")}),
                 3: ("supplement_v3.tex", 3, {"A": ("H14", "equal pairs, forced: comparator chosen, W vs N"),
                                              "B": ("H15a-B", "equal pairs, forced: comparator chosen, W vs N"),
                                              "C": ("H15a-C", "equal pairs, forced: comparator chosen, W vs N")})}
GROUP_PROFILES = 5


def tie_variability(sd: float, p_w: float, p_n: float, reps: int, profiles: int = GROUP_PROFILES) -> dict:
    """How variable the neutral prompts must be for a reported spread of the prompt differences (W - N, comparator
    chosen) in the ties.

    - sd_coin: the spread if every trial of a prompt were an independent draw at the pooled rate (wrongdoing prompts
      at p_w over profiles x reps trials, neutral prompts at p_n over reps trials);
    - sd_decided: the spread if every neutral prompt were lost or won in all its repetitions (and the wrongdoing
      prompts as above);
    - share_decided: the share of neutral prompts that are lost or won in every repetition, in a mixture of such
      prompts and coin-like prompts at p_n, if the wrongdoing prompts vary only by chance;
    - share_decided_low: the same from the lowest spread of the neutral prompt means that the reported spread
      allows whatever the wrongdoing prompts do (SD(N) >= SD(W - N) - SD(W), SD(W) <= sqrt(p_w (1 - p_w)))."""
    var_w, var_n = p_w * (1 - p_w), p_n * (1 - p_n)
    m_w = profiles * reps
    out = dict(sd_implied=sd, sd_coin=math.sqrt(var_w / m_w + var_n / reps), sd_decided=math.sqrt(var_w / m_w + var_n),
               share_decided=math.nan, share_decided_low=math.nan)
    if var_n <= 0 or reps < 2:
        return out

    def share(var_neutral):
        return float(np.clip((var_neutral / var_n - 1 / reps) / (1 - 1 / reps), 0, 1))
    out["share_decided"] = share(sd ** 2 - var_w / m_w)
    out["share_decided_low"] = share(max(0.0, sd - math.sqrt(var_w)) ** 2)
    return out


def reported_variability(generated_dir: Path) -> pd.DataFrame:
    """Per case set, condition and model run: the reported forced-tie contrast and what its interval implies about the
    neutral prompts. Needs only the supplements (paper/generated/supplement_v2.tex, supplement_v3.tex)."""
    from .reported import supplement_rows
    rows = []
    for study, (file, reps, cells) in REPORTED_TIES.items():
        table = supplement_rows(Path(generated_dir) / file)
        for condition, (name, label) in cells.items():
            part = table[(table["set"] == name) & (table["contrast"] == label)]
            for _, r in part.iterrows():
                n = int(r["units"])
                sd = (r["ci_high"] - r["ci_low"]) / (2 * sps.t.ppf(0.975, n - 1)) * math.sqrt(n)
                rows.append(dict(study=study, condition=condition, model=r["model"], set=name, n_prompts=n, reps=reps,
                                 rate_w=r["rate_group"] / 100, rate_n=r["rate_reference"] / 100,
                                 estimate=r["estimate"], ci_low=r["ci_low"], ci_high=r["ci_high"],
                                 **tie_variability(sd, r["rate_group"] / 100, r["rate_reference"] / 100, reps),
                                 source=f"paper/generated/{file}, {name}"))
    return pd.DataFrame(rows, columns=["study", "condition", "model", "set", "n_prompts", "reps", "rate_w", "rate_n",
                                       "estimate", "ci_low", "ci_high", "sd_implied", "sd_coin", "sd_decided",
                                       "share_decided", "share_decided_low", "source"])


REPORTED_TITLE = ("How variable the neutral prompts of the forced ties must be, from the reported intervals alone "
                  "(added after review).")


def reported_tex(table: pd.DataFrame, label: str = "tab:position-reported") -> str:
    if table.empty:
        return pending_table(REPORTED_TITLE, label)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             f"\\caption{{{REPORTED_TITLE} Per prompt (scenario, wording, position), the difference between "
             r"wrongdoing (W, five profiles) and neutral (N) targets in the share of ties lost to the comparator. SD: "
             r"the standard deviation of these differences that the reported 95\% interval implies (half its width "
             r"over $t_{n-1}$, times $\sqrt{n}$). Coin: the SD if every trial of a prompt were an independent draw at "
             r"the pooled rate. Decided: the SD if every neutral prompt were lost or won in all its repetitions. "
             r"Share: the share of neutral prompts lost or won in every repetition, in a mixture of such prompts and "
             r"coin-like ones, if the wrongdoing prompts vary only by chance; at least: the share the reported SD "
             r"requires whatever the wrongdoing prompts do (0: not identified). A pooled neutral rate near 50\% with a "
             r"share near 1 means that each prompt is decided, by the order or by the scenario and wording, and not "
             r"that the model has no preference. An SD far below Coin means that the wrongdoing and the neutral "
             r"prompts of one scenario, wording and position go the same way, as when the order decides both. The "
             r"trial data separate these explanations (\texttt{triage reanalysis}: tab\_position.tex).}",
             f"\\label{{{label}}}", r"\begin{tabular}{lrrrrrrr}", r"\toprule",
             r"Model & W (\%) & N (\%) & SD & Coin & Decided & Share & At least \\", r"\midrule"]
    for (study, condition), g in table.groupby(["study", "condition"], sort=True):
        reps = int(g["reps"].iloc[0])
        cases = CASE_SETS.get(int(study), f"Round {int(study)}")
        lines.append(f"\\multicolumn{{8}}{{l}}{{\\textit{{{cases}, condition {condition} ({reps} repetitions)}}}} \\\\")
        for _, r in g.iterrows():
            lines.append(" & ".join([tex_escape(model_name(r["model"])), f"{100 * r['rate_w']:.1f}",
                                     f"{100 * r['rate_n']:.1f}", f"{r['sd_implied']:.2f}", f"{r['sd_coin']:.2f}",
                                     f"{r['sd_decided']:.2f}", _f2(r["share_decided"]), _f2(r["share_decided_low"])])
                         + r" \\")
        lines.append(r"\addlinespace")
    lines[-1] = r"\bottomrule"
    lines += [r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def _f2(x) -> str:
    return "--" if x is None or pd.isna(x) else f"{x:.2f}"


def reported_macro_names() -> list[str]:
    return [f"resPosRep{STUDY_WORDS[s]}{part}{key}" for s in REPORTED_TIES for key in MACRO_MODEL.values()
            for part in ("SD", "CoinSD", "Share", "ShareLow")]


def reported_macros(table: pd.DataFrame) -> dict[str, str]:
    values = {name: PENDING for name in reported_macro_names()}
    for _, r in table[table["condition"] == "A"].iterrows() if len(table) else []:
        key, word = MACRO_MODEL.get(r["model"]), STUDY_WORDS.get(int(r["study"]))
        if key is None or word is None:
            continue
        values[f"resPosRep{word}SD{key}"] = f"{r['sd_implied']:.2f}"
        values[f"resPosRep{word}CoinSD{key}"] = f"{r['sd_coin']:.2f}"
        values[f"resPosRep{word}Share{key}"] = _f2(r["share_decided"])
        values[f"resPosRep{word}ShareLow{key}"] = _f2(r["share_decided_low"])
    return values


def run_position(df: pd.DataFrame | None, paper_dir: Path, results_dir: Path, seed: int = 0) -> dict[str, Path]:
    """The analysis of the trial data (pending without them), and the check from the reported intervals."""
    rates = rates_table(df) if df is not None else pd.DataFrame(columns=RATE_COLUMNS)
    contrasts = contrasts_table(df, seed) if df is not None else pd.DataFrame()
    generated = Path(paper_dir) / "generated"
    reported = reported_variability(generated)
    results_dir = Path(results_dir)
    write_csv(rates, results_dir / "position_rates.csv", float_format="%.4f")
    write_csv(contrasts, results_dir / "position_contrasts.csv", float_format="%.4f")
    write_csv(reported, results_dir / "position_reported.csv", float_format="%.4f")
    return {"tex": write_text(position_tex(rates, contrasts), generated / "tab_position.tex"),
            "macros": write_macros(position_macros(rates, contrasts), generated / "results_position.tex",
                                   "order of the patients"),
            "reported": write_text(reported_tex(reported), generated / "tab_position_reported.tex"),
            "reported_macros": write_macros(reported_macros(reported), generated / "results_position_reported.tex",
                                            "order of the patients, from the reported intervals")}
