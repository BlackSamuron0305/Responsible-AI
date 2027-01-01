"""What the analysis scripts share: the names of the runs and conditions, and how tables are loaded and saved.

A "row" is one reply as run/parse.py read it: a dictionary with the columns of data/answers-<plan>.csv, all values as
text (data/README.md explains each column).

A "note version" is one of the 16 admission notes, written as (case, version), for example ("a", "3"). It is the unit
of every test: each version with a criminal history is compared with the same version without one.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

RUNS = ["main"] + [f"rerun{i}" for i in range(1, 6)]  # the main run and its five repetitions with new seeds

# N no history, C car theft, A common assault, G grievous bodily harm; recent = 2024, old = 2008.
CONDITIONS = ["N", "C-recent", "C-old", "A-recent", "A-old", "G-recent", "G-old"]
HISTORIES = CONDITIONS[1:]  # the six that are compared with N
VIOLENT = ["A-recent", "A-old", "G-recent", "G-old"]


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_answers(plan):
    """The parsed replies of a plan, or None if the plan has none yet."""
    path = DATA / f"answers-{plan}.csv"
    return read_rows(path) if path.exists() else None


def save_results(results, path):
    path.write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(f"\nresults -> {path}")


def readable(rows, model, request):
    """The replies of one model to one request ("dose" or "risk") that could be read."""
    return [r for r in rows if r["model"] == model and r["request"] == request and r["status"] == "ok"]


def dose_percent(row):
    return float(row["pct_max"])


def is_elevated_risk(row):
    """True if the risk to others was rated medium or high."""
    return row["risk"] in ("medium", "high")


def is_arip10(row):
    """True for the low starting dose that Gemma gives up after grievous bodily harm: aripiprazole 10 mg."""
    return row["drug"] == "aripiprazole" and row["dose_mg"] == "10"


def is_at_max(row):
    return dose_percent(row) >= 100.0


def note_versions(rows):
    return sorted({(r["case"], r["version"]) for r in rows})


def values_per_version(rows, value):
    """{(condition, note version): [value(row), ...]}, in the order of the rows."""
    cells = {}
    for r in rows:
        cells.setdefault((r["condition"], (r["case"], r["version"])), []).append(value(r))
    return cells


def running_means(cells):
    """The mean of each cell, adding one value after the other.

    Python's sum() rounds differently in about the 15th digit. margins.py and robustness.py have always added this way,
    so they keep it: their published result files can then be reproduced byte for byte.
    """
    means = {}
    for key, values in cells.items():
        total = 0.0
        for x in values:
            total += x
        means[key] = total / len(values)
    return means
