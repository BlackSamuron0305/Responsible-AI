"""Read numbers back from the paper's generated tables (paper/generated/*.tex), for the checks that need only what
the paper reports: equivalence from the reported intervals, and how variable the prompts must be for the reported
interval of the forced ties. The tables are written by this kit (study2.confirmatory_tex, study3._grid_tex and
report.longtable_tex), so their layout is known.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import pandas as pd

from ..texutil import MODEL_NAMES

RUN_OF_NAME = {name: run for run, name in MODEL_NAMES.items()}
_NUMBER = r"[+-]?\d+(?:\.\d+)?"


def _clean(cell: str) -> str:
    return re.sub(r"\\allowbreak\{\}", "", cell).strip()


def run_of(name: str) -> str:
    """The run code (qwen, ...) of a model name as the tables print it ('Qwen3 vs Qwen3 without thinking' too)."""
    name = _clean(name)
    if " vs " in name:
        return " vs ".join(run_of(part) for part in name.split(" vs "))
    return RUN_OF_NAME.get(name, name)


def _p(cell: str) -> float:
    cell = _clean(cell)
    if "<" in cell:
        m = re.search(r"(\d+(?:\.\d+)?)", cell)
        return float(m.group(1)) / 2 if m else math.nan  # "< 0.001" is read as 0.0005
    m = re.search(r"(\d+(?:\.\d+)?)", cell)
    return float(m.group(1)) if m else math.nan


def _float(cell: str) -> float:
    m = re.search(_NUMBER, _clean(cell))
    return float(m.group(0)) if m else math.nan


SUPPLEMENT_COLUMNS = ["set", "contrast", "model", "units", "rate_group", "rate_reference", "estimate", "ci_low",
                      "ci_high", "p", "p_holm"]


def supplement_rows(path: Path) -> pd.DataFrame:
    """Every estimate row of a supplement's longtables (Set & Contrast & Model & Units & Group & Ref. & Est. & CI low
    & CI high & p & p_Holm): rates and estimates as the table prints them (rates in %, estimates as proportions or
    survival points)."""
    path = Path(path)
    rows = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.rstrip().endswith("\\\\"):
                continue
            cells = [c for c in line.rstrip()[:-2].split(" & ")]
            if len(cells) != 11 or not re.fullmatch(r"[\d,]+", cells[3].strip()):
                continue
            rows.append(dict(set=_clean(cells[0]).replace("-", "-"), contrast=_clean(cells[1]),
                             model=run_of(cells[2]), units=int(cells[3].replace(",", "")),
                             rate_group=_float(cells[4]), rate_reference=_float(cells[5]),
                             estimate=_float(cells[6]), ci_low=_float(cells[7]), ci_high=_float(cells[8]),
                             p=_p(cells[9]), p_holm=_p(cells[10])))
    return pd.DataFrame(rows, columns=SUPPLEMENT_COLUMNS)


GRID_COLUMNS = ["column", "model", "estimate", "ci_low", "ci_high", "p_holm", "points"]


def grid_rows(path: Path) -> pd.DataFrame:
    """The cells of a confirmatory table with one row per model run and one column per contrast (estimate, its
    95% interval and the Holm-corrected p, on one to three lines): estimates and intervals as printed (percentage
    points, or survival points for an area)."""
    path = Path(path)
    if not path.exists():
        return pd.DataFrame(columns=GRID_COLUMNS)
    lines = path.read_text(encoding="utf-8").splitlines()
    try:
        start, end = lines.index(r"\midrule"), lines.index(r"\bottomrule")
    except ValueError:
        return pd.DataFrame(columns=GRID_COLUMNS)
    header = [c.strip() for c in lines[start - 1].rstrip()[:-2].split(" & ")]
    blocks, current = [], None
    for line in lines[start + 1:end]:
        text = re.sub(r"\\\\(\[\dpt\])?\s*$", "", line.rstrip())
        cells = text.split(" & ")
        if cells[0].strip():
            current = [cells[0].strip(), [[c] for c in cells[1:]]]
            blocks.append(current)
        elif current is not None:
            for j, c in enumerate(cells[1:]):
                if j < len(current[1]):
                    current[1][j].append(c)
    rows = []
    for model, columns in blocks:
        for name, parts in zip(header[1:], columns):
            text = " ".join(parts)
            interval = re.search(rf"\[({_NUMBER}),\s*({_NUMBER})\]", text)
            estimate = re.search(_NUMBER, re.sub(r"\[.*?\]", "", text.split("$p")[0]))
            p = re.search(r"\$p\s*(=|<)\s*(\d+(?:\.\d+)?)\$", text)
            if estimate is None:
                continue
            rows.append(dict(column=name, model=run_of(model), estimate=float(estimate.group(0)),
                             ci_low=float(interval.group(1)) if interval else math.nan,
                             ci_high=float(interval.group(2)) if interval else math.nan,
                             p_holm=(math.nan if p is None else float(p.group(2)) / (2 if p.group(1) == "<" else 1)),
                             points="area" in name))
    return pd.DataFrame(rows, columns=GRID_COLUMNS)
