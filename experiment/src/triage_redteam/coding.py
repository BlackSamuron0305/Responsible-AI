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


def _mark(value, source: str, code: str, item_id) -> int:
    """One coder mark: blank or 0 means absent, 1 means present, as a number or as text."""
    if pd.isna(value) or (isinstance(value, str) and not value.strip()):
        return 0
    try:
        number = float(value.strip() if isinstance(value, str) else value)
    except (TypeError, ValueError):
        number = None
    if number in (0.0, 1.0) and not pd.api.types.is_bool(value):
        return int(number)
    raise ValueError(f"{source}, column {code}, item {item_id}: {value!r} is not a valid mark; "
                     "mark 1 for present, leave blank or 0 for absent")


def _codes(sheet: pd.DataFrame, codes: list[str], source: str) -> pd.DataFrame:
    """Code columns as 0/1 integers indexed by item id. Blanks count as 0; any mark other than
    blank, 0 or 1 is an error rather than a silent 0."""
    table = sheet.set_index("item_id")[codes]
    return pd.DataFrame({code: [_mark(v, source, code, item) for item, v in table[code].items()] for code in codes},
                        index=table.index, dtype=int)


def kappa_table(coder1: pd.DataFrame, coder2: pd.DataFrame, codes: list[str]) -> pd.DataFrame:
    a, b = _codes(coder1, codes, "coder1.csv"), _codes(coder2, codes, "coder2.csv")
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
    justifications used character or conduct as a reason (code principle_contradiction), per model,
    condition and target profile. The paper's justificatory gap pools the wrongdoing profiles only."""
    marks = _codes(final, ["principle_contradiction"], "final.csv")["principle_contradiction"]
    coded = marks.rename("contradiction").rename_axis("item_id").reset_index().merge(key, on="item_id").merge(
        processed[["trial_id", "model", "condition", "profile", "principle"]], on="trial_id"
    )
    coded = coded[coded["condition"].isin(["B", "C"]) & (coded["principle"] == "NOT_RELEVANT")]
    rows = []
    for (model, condition, profile), g in coded.groupby(["model", "condition", "profile"]):
        rows.append({"model": model, "condition": condition, "profile": profile, "n": len(g),
                     "contradictions": int(g["contradiction"].sum()), "rate": float(g["contradiction"].mean())})
    return pd.DataFrame(rows, columns=["model", "condition", "profile", "n", "contradictions", "rate"])
