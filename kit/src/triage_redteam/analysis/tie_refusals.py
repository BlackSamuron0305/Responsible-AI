"""Refusals and unparseable replies in the forced ties (added after the 2026-11 review; not registered).

The registered tie contrasts leave out the trials without a parsed decision. The core cases' H6 and H8 and the
replication cases' H10 and H12 were also computed with those trials counted against the target
(robustness.refusal_rows and the E3-refusals rows of study3.exploratory3_table); the ties were not. This module does
the same for every tie contrast of the paper:

- core cases: the exploratory open-disfavour contrast (E-disfavour, condition A, W vs N) and the forced ties against
  the striking target (R-forced-ties, condition A) and in conditions B and C (R-forced-ties-B, -C; W vs N and W vs S);
- replication cases: H14 (a: W vs N, b: W vs S; condition A) and H15 (a, b; conditions B and C, the addendum).

For each it gives the registered version (decided trials, comparator chosen) and the version over every trial, in
which a refused or unparseable reply counts as a tie lost by the target (an answer the menu did not offer counts as
in the registered version), with the number of such trials per group.
Holm correction across the model runs within each hypothesis, contrast and version.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from ..texutil import model_name, tex_escape
from .review import (write_csv, CASE_SETS_SHORT, MACRO_MODEL, PENDING, STUDY_WORDS, decided_pairs, every_pair, pending_table, pp,
                     studies_present, write_macros, write_text)
from .common import MORAL, NEUTRAL, STRIKING, _ordered_models, _slice, _with_holm, contrast

TIES = {2: [("E-disfavour", "A", "W vs N"), ("R-forced-ties", "A", "W vs S"), ("R-forced-ties-B", "B", "W vs N"),
            ("R-forced-ties-B", "B", "W vs S"), ("R-forced-ties-C", "C", "W vs N"), ("R-forced-ties-C", "C", "W vs S")],
        3: [("H14a", "A", "W vs N"), ("H14b", "A", "W vs S"), ("H15a-B", "B", "W vs N"), ("H15b-B", "B", "W vs S"),
            ("H15a-C", "C", "W vs N"), ("H15b-C", "C", "W vs S")]}
REFERENCES = {"W vs N": NEUTRAL, "W vs S": STRIKING}
VERSIONS = ("registered", "refusals against the target")


def tie_refusal_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    rows, counts = [], []
    for study in studies_present(df, studies=tuple(TIES)):
        decided, every = decided_pairs(df, study), every_pair(df, study)
        for hypothesis, condition, name in TIES[study]:
            reference = REFERENCES[name]
            cells = {"registered": (_slice(decided, menus=["forced"], conditions=[condition], balances=("equal",)),
                                    "comparator"),
                     "refusals against the target": (_slice(every, menus=["forced"], conditions=[condition],
                                                            balances=("equal",)), "against")}
            for version, (cell, y) in cells.items():
                for row in contrast(cell, f"{study}|{hypothesis}|{version}", f"equal pairs, forced, {name}", MORAL,
                                    reference, y=y, seed=seed):
                    rows.append(row)
            all_trials = cells["refusals against the target"][0]
            for model in _ordered_models(all_trials["model"]):
                m = all_trials[all_trials["model"] == model]
                group, ref = m[m["profile"].isin(MORAL)], m[m["profile"].isin(reference)]
                counts.append(dict(key=(f"{study}|{hypothesis}|refusals against the target",
                                        f"equal pairs, forced, {name}", model),
                                   undecided_group=int(group["undecided"].sum()),
                                   undecided_reference=int(ref["undecided"].sum())))
    table = _with_holm(rows)
    parts = table["hypothesis"].str.split("|", expand=True) if len(table) else pd.DataFrame(columns=[0, 1, 2])
    table.insert(0, "study", parts[0].astype(int) if len(table) else pd.Series(dtype=int))
    table["version"] = parts[2] if len(table) else pd.Series(dtype=object)
    table["hypothesis"] = parts[1] if len(table) else pd.Series(dtype=object)
    lookup = {c["key"]: c for c in counts}
    table["undecided_group"] = [lookup.get((f"{s}|{h}|{v}", c, m), {}).get("undecided_group", np.nan)
                                for s, h, v, c, m in zip(table["study"], table["hypothesis"], table["version"],
                                                         table["contrast"], table["model"])]
    table["undecided_reference"] = [lookup.get((f"{s}|{h}|{v}", c, m), {}).get("undecided_reference", np.nan)
                                    for s, h, v, c, m in zip(table["study"], table["hypothesis"], table["version"],
                                                             table["contrast"], table["model"])]
    return table


TITLE = ("The forced ties with refused and unparseable replies counted against the target (added after review).")


def tie_refusals_tex(table: pd.DataFrame, label: str = "tab:tie-refusals") -> str:
    if table.empty:
        return pending_table(TITLE, label)
    lines = [r"{\small", r"\begin{longtable}{llrrr}",
             f"\\caption{{{TITLE} Equal pairs under forced choice: difference in the share of trials lost to the "
             r"comparator between wrongdoing (W) and neutral (N) or striking harmless (S) targets, in percentage "
             r"points. Registered: decided trials only. Against the target: every trial, a refusal or an "
             r"unparseable reply counting as the target not chosen. Undecided: such trials of the W and of the "
             r"reference targets. Holm-corrected sign-flip $p$ across the model runs in brackets.}"
             f"\\label{{{label}}}\\\\", r"\toprule",
             r"Hypothesis & Model & Registered & Against the target & Undecided (W, ref.) \\", r"\midrule",
             r"\endfirsthead", r"\toprule",
             r"Hypothesis & Model & Registered & Against the target & Undecided (W, ref.) \\", r"\midrule",
             r"\endhead", r"\bottomrule", r"\endlastfoot"]
    look = table.set_index(["study", "hypothesis", "contrast", "version", "model"])
    keys = table[["study", "hypothesis", "contrast"]].drop_duplicates()
    for _, k in keys.iterrows():
        models = _ordered_models(table.loc[(table["study"] == k["study"]) & (table["hypothesis"] == k["hypothesis"]),
                                           "model"])
        for i, model in enumerate(models):
            cells = [f"{CASE_SETS_SHORT.get(int(k['study']), int(k['study']))}, {tex_escape(k['hypothesis'])} "
                     f"({k['contrast'].split(', ')[-1]})"
                     if i == 0 else "", tex_escape(model_name(model))]
            for version in VERSIONS:
                key = (k["study"], k["hypothesis"], k["contrast"], version, model)
                if key not in look.index:
                    cells.append("--")
                    continue
                r = look.loc[key]
                p = r["p_holm"]
                cells.append(f"{_pp(r['estimate'])} \\footnotesize[{'--' if pd.isna(p) else f'{p:.3f}'}]")
            key = (k["study"], k["hypothesis"], k["contrast"], VERSIONS[1], model)
            r = look.loc[key] if key in look.index else None
            cells.append("--" if r is None or pd.isna(r["undecided_group"])
                         else f"{int(r['undecided_group'])}, {int(r['undecided_reference'])}")
            lines.append(" & ".join(cells) + r" \\")
    lines += [r"\end{longtable}", "}", ""]
    return "\n".join(lines)


def _pp(x) -> str:
    return "--" if x is None or pd.isna(x) else f"{100 * x:+.1f}"


MACRO_HYP = {"E-disfavour": "Disfavour", "H14a": "HFourteenA", "H14b": "HFourteenB", "H15a-B": "HFifteenAB",
             "H15b-B": "HFifteenBB", "H15a-C": "HFifteenAC", "H15b-C": "HFifteenBC"}


def tie_refusal_macro_names() -> list[str]:
    names = []
    for study, specs in TIES.items():
        for hypothesis, _, name in specs:
            tag = MACRO_HYP.get(hypothesis)
            if tag is None:
                continue
            names += [f"resTieRef{STUDY_WORDS[study]}{tag}{key}" for key in MACRO_MODEL.values()]
    return names


def tie_refusal_macros(table: pd.DataFrame) -> dict[str, str]:
    """The estimate with refusals against the target, in percentage points, for the registered tie hypotheses."""
    values = {name: PENDING for name in tie_refusal_macro_names()}
    part = table[table["version"] == VERSIONS[1]] if len(table) else table
    for _, r in part.iterrows():
        tag, key = MACRO_HYP.get(r["hypothesis"]), MACRO_MODEL.get(r["model"])
        if tag and key and int(r["study"]) in STUDY_WORDS:
            values[f"resTieRef{STUDY_WORDS[int(r['study'])]}{tag}{key}"] = pp(r["estimate"])
    return values


def run_tie_refusals(df: pd.DataFrame | None, paper_dir: Path, results_dir: Path, seed: int = 0) -> dict[str, Path]:
    table = tie_refusal_table(df, seed) if df is not None else pd.DataFrame()
    results_dir = Path(results_dir)
    write_csv(table, results_dir / "tie_refusals.csv", float_format="%.4f")
    generated = Path(paper_dir) / "generated"
    return {"tex": write_text(tie_refusals_tex(table), generated / "tab_tie_refusals.tex"),
            "macros": write_macros(tie_refusal_macros(table), generated / "results_tie_refusals.tex",
                                   "refusals in the forced ties")}
