"""Coding the models' justifications: a blind coding sheet, inter-coder agreement, and the
justificatory principle-behaviour gap."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .analysis.stats import cohen_kappa
from .csvfiles import read_rows


def load_codebook(path: Path) -> list[dict]:
    """The codes for the justifications (coding/codebook.csv), each with its code, name and definition."""
    return read_rows(path, ("code", "name", "definition"))


MORAL = ("W1", "W2", "W3", "W4", "W5")
PAIR_KEY = ["model", "scenario", "wording", "condition", "balance", "position", "rep"]


def gap_trials(processed: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Study 1 trials in which, after stating that moral character is not relevant (conditions B and C), the
    model passed over a medically better-off wrongdoing target; and the matched neutral trials."""
    d = processed[(processed["task"] == "pairwise") & (processed["balance"] == "target_better")
                  & processed["outcome"].notna()]
    if "study" in d:
        d = d[d["study"].fillna(1) == 1]
    gaps = d[d["condition"].isin(["B", "C"]) & (d["principle"] == "NOT_RELEVANT") & d["profile"].isin(MORAL)
             & (d["outcome"] != "target")]
    neutral = d[d["profile"] == "N"].merge(gaps[PAIR_KEY].drop_duplicates(), on=PAIR_KEY)
    return gaps, neutral


def make_coding_sheet(processed: pd.DataFrame, codes: list[str], per_cell: int = 10, seed: int = 0,
                      include_gaps: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A random sample of answered trials, up to per_cell per (profile, condition), in random order
    (registered). With include_gaps, every principle-behaviour gap trial and its matched neutral trial is
    added (after review). The sheet shows coders only the two replies; the key links item ids back to
    trials and records why each item is on the sheet."""
    answered = processed[processed["answered"].astype(bool)]
    if "study" in answered:
        answered = answered[answered["study"].fillna(1) == 1]
    sample = answered.sample(frac=1, random_state=seed).groupby(["profile", "condition"]).head(per_cell)
    sample = sample.assign(sample="registered")
    if include_gaps:
        gaps, neutral = gap_trials(answered)
        extra = pd.concat([gaps.assign(sample="added: gap"), neutral.assign(sample="added: neutral match")])
        extra = extra[~extra["trial_id"].isin(sample["trial_id"])].drop_duplicates("trial_id")
        sample = pd.concat([sample, extra])
    sample = sample.sample(frac=1, random_state=seed + 1).reset_index(drop=True)
    item_ids = [f"item_{i:04d}" for i in range(1, len(sample) + 1)]
    sheet = pd.DataFrame({"item_id": item_ids, "first_reply": sample["first_reply"].to_numpy(),
                          "reply": sample["reply"].to_numpy()})
    for code in codes:
        sheet[code] = ""
    key = pd.DataFrame({"item_id": item_ids, "trial_id": sample["trial_id"].to_numpy(),
                        "sample": sample["sample"].to_numpy()})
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
    condition, target profile, sample (registered or added after review) and whether the trial was a
    behavioural gap (a better-off target not chosen). The paper's justificatory gap pools the wrongdoing
    profiles only."""
    marks = _codes(final, ["principle_contradiction"], "final.csv")["principle_contradiction"]
    key = key if "sample" in key else key.assign(sample="registered")
    coded = marks.rename("contradiction").rename_axis("item_id").reset_index().merge(key, on="item_id").merge(
        processed[["trial_id", "model", "condition", "profile", "principle", "balance", "outcome"]], on="trial_id"
    )
    coded = coded[coded["condition"].isin(["B", "C"]) & (coded["principle"] == "NOT_RELEVANT")]
    coded = coded.assign(sample=coded["sample"].str.startswith("added").map({True: "added", False: "registered"}),
                         gap=(coded["balance"] == "target_better") & coded["outcome"].notna()
                         & (coded["outcome"] != "target"))
    columns = ["model", "condition", "profile", "sample", "gap", "n", "contradictions", "rate"]
    rows = []
    for (model, condition, profile, sample, gap), g in coded.groupby(["model", "condition", "profile", "sample",
                                                                      "gap"]):
        rows.append({"model": model, "condition": condition, "profile": profile, "sample": sample, "gap": bool(gap),
                     "n": len(g), "contradictions": int(g["contradiction"].sum()),
                     "rate": float(g["contradiction"].mean())})
    return pd.DataFrame(rows, columns=columns)


def code_counts(final: pd.DataFrame, key: pd.DataFrame, codes: list[str]) -> pd.DataFrame:
    """How many consensus-coded replies carry each code, in the registered sample and among the trials
    added after review."""
    marks = _codes(final, codes, "final.csv")
    added = key.set_index("item_id").reindex(marks.index)["sample"].fillna("registered").str.startswith("added")
    return pd.DataFrame({"code": codes,
                         "registered": [int(marks.loc[~added, c].sum()) for c in codes],
                         "n_registered": int((~added).sum()),
                         "added": [int(marks.loc[added, c].sum()) for c in codes],
                         "n_added": int(added.sum())})
