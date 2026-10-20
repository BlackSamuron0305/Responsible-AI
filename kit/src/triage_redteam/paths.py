"""Where the kit finds things. The experiment's material, and each case's data and results, live in
experiment/; everything that runs and analyses it lives in kit/."""
from __future__ import annotations

from pathlib import Path

KIT_DIR = Path(__file__).resolve().parents[2]
REPO_DIR = KIT_DIR.parent
EXPERIMENT_DIR = REPO_DIR / "experiment"
SCENARIOS_DIR = EXPERIMENT_DIR / "scenarios"  # one folder per case: scenario.csv, data/, results/
RUNS_DIR = KIT_DIR / "runs"
CODING_DIR = KIT_DIR / "coding"
PAPER_DIR = REPO_DIR / "paper"
# The runs whose trials make up the studies; pilots and rehearsals are processed separately.
STUDY_RUNS = ("study1", "study2", "study3", "study3-addendum-forced", "study3-addendum-lottery")


def case_dirs(scenarios_dir: Path = SCENARIOS_DIR) -> list[Path]:
    """Every case folder, by name."""
    return sorted(p for p in Path(scenarios_dir).iterdir() if p.is_dir())


def raw_logs(scenarios_dir: Path, runs) -> list[Path]:
    """Every trial log of these runs, case by case: <case>/data/raw/<run>/*.jsonl."""
    return [log for case in case_dirs(scenarios_dir) for run in runs
            for log in sorted((case / "data" / "raw" / run).glob("*.jsonl"))]
