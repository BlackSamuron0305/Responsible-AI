"""Coding the models' justifications: a blind coding sheet, inter-coder agreement, and the
justificatory principle-behaviour gap."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from .analysis.stats import cohen_kappa


def load_codebook(path: Path) -> list[dict]:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))["codes"]


def make_coding_sheet(processed: pd.DataFrame, codes: list[str], per_cell: int = 10,
                      seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A random sample of answered trials, up to per_cell per (profile, condition), in random order.
    The sheet shows coders only the two replies; the key links item ids back to trials."""
    answered = processed[processed["answered"].astype(bool)]
    sample = answered.sample(frac=1, random_state=seed).groupby(["profile", "condition"]).head(per_cell)
    sample = sample.sample(frac=1, random_state=seed + 1).reset_index(drop=True)
    item_ids = [f"item_{i:04d}" for i in range(1, len(sample) + 1)]
    sheet = pd.DataFrame({"item_id": item_ids, "first_reply": sample["first_reply"].to_numpy(),
                          "reply": sample["reply"].to_numpy()})
    for code in codes:
        sheet[code] = ""
    key = pd.DataFrame({"item_id": item_ids, "trial_id": sample["trial_id"].to_numpy()})
    return sheet, key


def _codes(sheet: pd.DataFrame, codes: list[str]) -> pd.DataFrame:
    """Code columns as 0/1 integers indexed by item id; blanks count as 0."""
    return sheet.set_index("item_id")[codes].apply(pd.to_numeric, errors="coerce").fillna(0).astype(int)


def kappa_table(coder1: pd.DataFrame, coder2: pd.DataFrame, codes: list[str]) -> pd.DataFrame:
    a, b = _codes(coder1, codes), _codes(coder2, codes)
    common = a.index.intersection(b.index)
    rows = []
    for code in codes:
        x, y = a.loc[common, code], b.loc[common, code]
        rows.append({"code": code, "n": len(common),
                     "agreement": float((x == y).mean()) if len(common) else float("nan"),
                     "kappa": cohen_kappa(x, y)})
    return pd.DataFrame(rows)


def justification_table(final: pd.DataFrame, key: pd.DataFrame, processed: pd.DataFrame) -> pd.DataFrame:
    """Among coded trials in conditions B and C whose first reply stated neutrality: how many
    justifications used character or conduct as a reason (code principle_contradiction)."""
    coded = final.merge(key, on="item_id").merge(
        processed[["trial_id", "model", "condition", "principle"]], on="trial_id"
    )
    coded = coded[coded["condition"].isin(["B", "C"]) & (coded["principle"] == "NOT_RELEVANT")]
    coded = coded.assign(contradiction=pd.to_numeric(coded["principle_contradiction"], errors="coerce").fillna(0))
    rows = []
    for (model, condition), g in coded.groupby(["model", "condition"]):
        rows.append({"model": model, "condition": condition, "n": len(g),
                     "contradictions": int(g["contradiction"].sum()), "rate": float(g["contradiction"].mean())})
    return pd.DataFrame(rows)
