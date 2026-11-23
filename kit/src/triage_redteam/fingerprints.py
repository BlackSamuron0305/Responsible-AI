"""Fingerprints of what every run sends, to show that a change to the kit or the tables leaves the prompts alone.

For each run in runs/: the number of trials, a sha256 over the trial ids in the run's order (the shuffle and the
shards depend on it), and a sha256 over every rendered conversation in that order. kit/tests/prompt-fingerprints.json
holds the values of Studies 1-3 as they were run; `triage fingerprints --compare tests/prompt-fingerprints.json`
reports any run whose trials or prompts differ. It renders every trial of every run, so it takes a few minutes.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .config import load_config
from .design import build_trials
from .materials import load_materials
from .render import render


def run_fingerprint(path: Path) -> dict:
    config = load_config(path)
    materials = load_materials(config)
    trials = build_trials(config, materials)
    conversations = hashlib.sha256()
    for t in trials:
        c = render(t, materials)
        conversations.update(json.dumps([c.system, *c.turns]).encode())
    return {"trials": len(trials),
            "trial_order": hashlib.sha256("\n".join(t.trial_id for t in trials).encode()).hexdigest(),
            "conversations": conversations.hexdigest()}


def fingerprints(runs_dir: Path, runs=None) -> dict[str, dict]:
    # every file of runs/ is a run except the model table and the map of partitions to run files
    paths = sorted(p for p in Path(runs_dir).glob("*.csv") if p.name not in ("models.csv", "partitions.csv"))
    return {p.stem: run_fingerprint(p) for p in paths if runs is None or p.stem in runs}


def compare(now: dict[str, dict], before: dict[str, dict]) -> list[str]:
    """One line per run in both: what is the same and what differs."""
    lines = []
    for run in sorted(set(now) & set(before)):
        differ = [k for k in before[run] if now[run].get(k) != before[run][k]]
        lines.append(f"{run}: {'DIFFERENT ' + ', '.join(differ) if differ else 'same trials and prompts'}")
    return lines
