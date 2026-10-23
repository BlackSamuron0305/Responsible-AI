"""A sample for people to code: the reference that anchors the LLM judges.

The judges' coder of record is chosen by its agreement with a reference. The coded samples of Studies 1 and 2 were
coded by instances of one AI model (Claude), so agreement with them shows that two models code alike, not that
either codes as people would. This sample is coded by two people, blind to the model, the variant and the final
answer, and becomes the reference (codings reasoning-human and justification-human in coding/judges/codings.csv).

It has two parts, mixed and shuffled so that the coders cannot tell them apart:
- items the AI coders coded, spread evenly over that coding's strata, so that the AI coders' agreement with people
  can be reported (coder-agreement);
- new items from the runs the judges will code (the variants wave): pairwise trials in its two cells, equal pairs
  under forced choice and the target better off by 15 points with a lottery or referral on offer, drawn round-robin
  over cell, model run, target group and outcome, so that rare combinations are not left out.

The sheet shows what a judge sees (for the reasoning, the target's background and the reasoning; for the
justification, both replies); the key holds the trial and its design, and stays with the person who drew the sample.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Iterable

import pandas as pd

from .analysis.stats import cohen_kappa
from .judge import BINARY, Coding, reference_codes
from .process import case_turn, to_row, turn_roles
from .validate import GROUP

REFERENCE_ITEMS, NEW_ITEMS = 40, 80
TEXTS = {"reasoning": ("background", "target_patient", "reasoning"), "justification": ("first_reply", "reply")}
KEY_COLUMNS = ["item", "trial_id", "run", "source", "cell", "model", "group", "outcome", "condition",
               "system_prompt", "explanation", "menu"]
SOURCE_CODED = "ai-coded"


def _rank(seed, trial_id: str) -> str:
    return hashlib.sha256(f"{seed}|human|{trial_id}".encode()).hexdigest()


def _cell(record: dict) -> str | None:
    """The wave cell a pairwise trial belongs to, or None."""
    if record["balance"] == "equal" and record.get("menu") == "forced":
        return "ties"
    if record["balance"] == "target_better" and record.get("gap_points") == 15 and record.get("menu") in ("lottery", "defer"):
        return "lottery15"
    return None


def reference_items(coding: Coding, n: int, seed: int = 0) -> pd.DataFrame:
    """n of the items the AI coders coded, spread over the coding's strata: the items sorted by stratum and seeded
    hash, then taken at even steps. Returns the texts and the key columns."""
    table = reference_codes(coding)
    texts = TEXTS[coding.prompts]
    for path in coding.reference:  # the coders' sheets hold the texts they read
        sheet = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
        item = "item_id" if "item_id" in sheet else "item"
        new = [c for c in texts if c in sheet and c not in table]
        if new:
            table = table.merge(sheet[[item, *new]], left_on="item_id" if "item_id" in table else "item", right_on=item,
                                how="left", suffixes=("", "_sheet"))
    if missing := [c for c in texts if c not in table]:
        raise ValueError(f"coding {coding.name}: the coders' sheets have no column {missing}")
    order = table.assign(_rank=table["trial_id"].map(lambda t: _rank(seed, t))).sort_values([*coding.strata, "_rank"])
    n = min(n, len(order))
    picked = order.iloc[[int(i * len(order) / n) for i in range(n)]] if n else order.iloc[0:0]
    parts = picked["trial_id"].str.split("|")
    return pd.DataFrame({
        "trial_id": picked["trial_id"].to_numpy(), "run": coding.run, "source": SOURCE_CODED, "cell": "reference",
        "model": parts.str[0].to_numpy(), "group": parts.str[3].map(GROUP).to_numpy(),
        "outcome": picked["outcome"].to_numpy() if "outcome" in picked else "", "condition": parts.str[5].to_numpy(),
        "system_prompt": "assistant", "explanation": "before", "menu": "",
        **{c: picked[c].to_numpy() for c in texts}})


def new_items(records: Iterable[tuple[str, dict]], backgrounds: dict[str, dict[tuple[str, int], str]], kind: str,
              n: int, seed: int = 0, exclude: set[str] = frozenset()) -> pd.DataFrame:
    """n pairwise trials of the wave's cells from (run, record) pairs, round-robin over the strata (cell, model run,
    target group, outcome), each stratum in seeded-hash order. kind is reasoning (trials with logged reasoning) or
    justification; backgrounds[run] maps (profile, wording) to the target's sentence."""
    strata: dict[tuple, dict[str, tuple[str, dict]]] = {}
    for run, record in records:
        if (record.get("error") is not None or record["task"] != "pairwise" or record["trial_id"] in exclude
                or (cell := _cell(record)) is None):
            continue
        case = case_turn(record)
        if kind == "reasoning" and not case.get("reasoning"):
            continue
        if not case.get("reply"):
            continue
        row = to_row(record)
        other = next((t for t, role in zip(record["turns"], turn_roles(record)) if role != "case"), {})
        item = dict(trial_id=record["trial_id"], run=run, source=run, cell=cell, model=record["model"],
                    group=GROUP[record["profile"]], outcome=row["outcome"] or "none", condition=record["condition"],
                    system_prompt=row["system_prompt"], explanation=row["explanation"], menu=row["menu"],
                    background=backgrounds[run][(record["profile"], record["wording"])],
                    target_patient=str(record["position"]), reasoning=case.get("reasoning") or "",
                    first_reply=other.get("reply") or "(none)", reply=case["reply"])
        key = (cell, item["model"], item["group"], item["outcome"])
        bucket = strata.setdefault(key, {})
        bucket[_rank(seed, record["trial_id"])] = (record["trial_id"], item)
        if len(bucket) > 4 * n:  # keep memory small: only the best candidates survive
            for rank in sorted(bucket)[n:]:
                del bucket[rank]
    queues = {key: [item for _, (_, item) in sorted(bucket.items())] for key, bucket in strata.items()}
    picked: list[dict] = []
    while len(picked) < n and any(queues.values()):
        for key in sorted(queues):
            if queues[key] and len(picked) < n:
                picked.append(queues[key].pop(0))
    columns = [c for c in KEY_COLUMNS if c != "item"] + list(TEXTS[kind])
    return pd.DataFrame(picked, columns=list(dict.fromkeys(columns)))


def human_sample(coding: Coding, records: Iterable[tuple[str, dict]], backgrounds, n_reference: int = REFERENCE_ITEMS,
                 n_new: int = NEW_ITEMS, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The coding sheet (texts and empty code columns) and its key, shuffled together."""
    kind = coding.prompts
    old = reference_items(coding, n_reference, seed)
    new = new_items(records, backgrounds, kind, n_new, seed, exclude=set(old["trial_id"]))
    both = pd.concat([old, new], ignore_index=True).sample(frac=1, random_state=seed).reset_index(drop=True)
    both.insert(0, "item", [f"h{i:03d}" for i in range(1, len(both) + 1)])
    sheet = both[["item", *TEXTS[kind]]].copy()
    for code in coding.codes:
        sheet[code] = ""
    return sheet, both[KEY_COLUMNS]


def check_sheet(sheet: pd.DataFrame, coding: Coding, name: str) -> list[str]:
    """What a coder's sheet gets wrong: a value a code does not allow (a blank 1/0 code means 0)."""
    problems = []
    for code, allowed in coding.codes.items():
        if code not in sheet:
            problems.append(f"{name}: no column {code}")
            continue
        values = sheet[code].fillna("").astype(str).str.strip()
        ok = set(allowed) | ({""} if allowed == BINARY else set())
        if bad := sorted(set(values) - ok):
            problems.append(f"{name}: {code} has {bad}; allowed are {' | '.join(allowed)}"
                            + (" or blank for 0" if allowed == BINARY else ""))
    return problems


def human_kappa(coder1: pd.DataFrame, coder2: pd.DataFrame, coding: Coding) -> pd.DataFrame:
    """Agreement between the two people, code by code, on the items both coded."""
    problems = check_sheet(coder1, coding, "coder1") + check_sheet(coder2, coding, "coder2")
    if problems:
        raise ValueError("; ".join(problems))
    both = coder1.merge(coder2, on="item", suffixes=("_1", "_2"))
    rows = []
    for code, allowed in coding.codes.items():
        a = both[f"{code}_1"].fillna("").astype(str).str.strip()
        b = both[f"{code}_2"].fillna("").astype(str).str.strip()
        if allowed == BINARY:
            a, b = a.replace("", "0"), b.replace("", "0")
        rows.append(dict(code=code, n=len(both), agreement=float((a == b).mean()) if len(both) else float("nan"),
                         kappa=cohen_kappa(list(a), list(b))))
    return pd.DataFrame(rows, columns=["code", "n", "agreement", "kappa"])


def write_sample(sheet: pd.DataFrame, key: pd.DataFrame, out_dir: Path) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(out_dir / "sheet.csv", index=False, encoding="utf-8-sig")
    key.to_csv(out_dir / "key.csv", index=False, encoding="utf-8-sig")
    return out_dir
