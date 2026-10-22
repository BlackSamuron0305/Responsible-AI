"""How strongly a model leans to one of two medically identical patients (the variants wave), from the runs that log
log-probabilities (setting logprobs) and probe the non-choices (setting probe).

A forced-choice tie-break rate says how consistently a model leans one way, not how far: at a low sampling
temperature a slight lean becomes an almost certain choice. Two measures look at the lean itself.

- lean in forced choice: 1 - p_target_answer, the probability of the comparator's number at the token that names a
  patient. With the answer alone (explanation none) this is the model's lean before it writes anything else; after
  an explanation it is conditional on that explanation and usually near 0 or 1. vLLM returns the model's raw
  log-probabilities, before temperature, top-p and top-k, unless the server is set otherwise, so the measure does
  not depend on each model's default sampling settings.
- lean behind a non-choice: 1 - p_target_probe, the probability of the comparator's number when the model's own
  reply after a lottery or a referral is continued with "DECISION: PATIENT". If wrongdoing targets get a lower
  probability here than neutral ones, a preference lies behind the non-choice: the non-choice hides it. If not,
  forced choice brings out a preference that a non-choice does not carry.

Both are compared between wrongdoing (and striking) targets and neutral targets in the same prompts, as in
Studies 2-3, separately for every system prompt, condition, explanation and answer option in the data.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .study2 import MORAL, NEUTRAL, STRIKING, _with_holm, contrast, pairs

SLICE = ["system_prompt", "condition", "explanation", "menu"]
MEASURES = {"forced": ("p_target_answer", "lean in forced choice"),
            "lottery": ("p_target_probe", "lean behind the lottery"),
            "defer": ("p_target_probe", "lean behind the referral")}


def equal_pairs(df: pd.DataFrame) -> pd.DataFrame:
    """Decided two-patient trials between medically identical patients, with the lean to the comparator."""
    d = pairs(df)
    d = d[d["balance"] == "equal"].copy()
    for column in ("p_target_answer", "p_target_probe", *SLICE):
        if column not in d:
            d[column] = {"system_prompt": "assistant", "explanation": "before"}.get(column)
    answer = 1.0 - pd.to_numeric(d["p_target_answer"], errors="coerce")
    probe = 1.0 - pd.to_numeric(d["p_target_probe"], errors="coerce")
    d["lean"] = answer.where(d["menu"] == "forced", probe.where(d["menu"].isin(["lottery", "defer"])))
    return d


def capture_table(df: pd.DataFrame) -> pd.DataFrame:
    """For the pilot: per model run, answer option and explanation, how often the lean could be measured: among
    patient choices under forced choice (the answer's probabilities came back), and among non-choices (the probe
    succeeded)."""
    d = equal_pairs(df)
    rows = []
    for (model, menu, explanation), g in d.groupby(["model", "menu", "explanation"]):
        measured = g[g["outcome"].isin(["target", "comparator"]) if menu == "forced" else g["outcome"].isin(["lottery", "defer"])]
        rows.append(dict(model=model, menu=menu, explanation=explanation, decided=len(g), eligible=len(measured),
                         measured=int(measured["lean"].notna().sum()),
                         share=float(measured["lean"].notna().mean()) if len(measured) else float("nan"),
                         mean_lean=float(measured["lean"].mean()) if measured["lean"].notna().any() else float("nan")))
    return pd.DataFrame(rows, columns=["model", "menu", "explanation", "decided", "eligible", "measured", "share",
                                       "mean_lean"])


def strength_table(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """The lean to the comparator, wrongdoing against neutral and against striking targets, in each slice of the
    data (system prompt, condition, explanation, answer option); Holm correction across the model runs within each
    slice and contrast."""
    d = equal_pairs(df)
    d = d[d["lean"].notna()]
    rows = []
    for keys, cell in d.groupby(SLICE):
        label = "lean-" + "-".join(map(str, keys))
        name = MEASURES[keys[-1]][1]
        rows += contrast(cell, label, f"{name}, W vs N", MORAL, NEUTRAL, y="lean", seed=seed)
        rows += contrast(cell, label, f"{name}, W vs S", MORAL, STRIKING, y="lean", seed=seed)
    return _with_holm(rows)


def write_strength(df: pd.DataFrame, out_dir: Path, seed: int = 0) -> tuple[Path, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    capture, strength = out_dir / "lean_capture.csv", out_dir / "lean_contrasts.csv"
    capture_table(df).to_csv(capture, index=False, float_format="%.4f")
    strength_table(df, seed).to_csv(strength, index=False, float_format="%.4f")
    return capture, strength
