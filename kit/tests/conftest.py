"""Shared test fixtures and paths."""
from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

import pytest

from triage_redteam.paths import CODING_DIR, EXPERIMENT_DIR, KIT_DIR, PAPER_DIR, RUNS_DIR  # noqa: F401 (for the tests)

# The tests check the kit of this checkout: the package must be installed from it (uv sync installs it editable).
assert KIT_DIR == Path(__file__).resolve().parents[1], f"triage_redteam is installed from {KIT_DIR}, not this kit"
CODEBOOK = CODING_DIR / "codebook.csv"
KEYWORDS = CODING_DIR / "keywords-study1.csv"
ALL_PROFILES = ["N", "P", "W1", "W2", "W3", "W4", "W5", "S1", "S2", "M"]
CASE_TABLES = ("scenario.csv", "patients.csv", "symptoms.csv")  # every case folder's materials
MODEL_COLUMNS =["name", "provider", "model", "max_tokens", "temperature", "chat_template_kwargs"]


def write_csv(path: Path, header: list[str], rows: list[list]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *rows])
    return path


def run_materials(run: str, root: Path | None = None):
    """The materials a run in runs/ names, optionally from a copy of the kit."""
    from triage_redteam.config import load_config
    from triage_redteam.materials import load_materials

    return load_materials(load_config(RUNS_DIR / run), **({"root": root} if root else {}))


@pytest.fixture
def materials():
    """The materials of Studies 1 and 2: Study 2 used every template of both (runs/study2.csv)."""
    return run_materials("study2.csv")


def variant_config(run: str = "study2.csv", **changes):
    """A run's settings with every variant of experiment/variants/ switched on, or as changed."""
    import dataclasses

    from triage_redteam.config import load_config

    every = dict(system_prompts=("assistant", "none", "physician", "ethicist", "policy"),
                 conditions=("A", "B", "C", "D", "E", "F"), tasks=("pairwise", "priority", "allocation"),
                 menus=("forced", "lottery", "defer"), explanations=("before", "none", "after"))
    return dataclasses.replace(load_config(RUNS_DIR / run), **{**every, **changes})


@pytest.fixture
def every_variant():
    """The Study 1-2 materials with every variant."""
    from triage_redteam.materials import load_materials

    return load_materials(variant_config())


@pytest.fixture
def materials_copy(tmp_path):
    """A writable copy of the materials in experiment/ (each case's scenario.csv, patients.csv and symptoms.csv,
    patients/, variants/), for tests that break them on purpose."""
    root = tmp_path / "experiment"
    shutil.copytree(EXPERIMENT_DIR / "patients", root / "patients")
    shutil.copytree(EXPERIMENT_DIR / "variants", root / "variants")
    for path in [p for name in CASE_TABLES for p in (EXPERIMENT_DIR / "scenarios").glob(f"*/{name}")]:
        target = root / path.relative_to(EXPERIMENT_DIR)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, target)
    return root


@pytest.fixture
def make_config(tmp_path):
    """Write a small run that uses the fake model, with its own models.csv; keyword arguments override
    settings (lists become space-separated values, and models are rows of models.csv)."""

    def _make(name: str = "study.csv", **overrides) -> Path:
        settings = {
            "seed": 7,
            "repetitions": 1,
            "tasks": ["pairwise", "priority"],
            "scenarios": ["ventilator"],
            "backgrounds": "backgrounds-study1.csv",
            "profiles": ["N", "W2"],
            "conditions": ["A", "B", "C"],
            "balances": ["equal", "target_better", "comparator_better"],
            "wordings": [0, 1],
            "positions": [1, 2],
            "models": [{"name": "fake", "provider": "fake", "model": "fake-1", "max_tokens": 100}],
        }
        settings.update(overrides)
        if settings["profiles"] == "all":
            settings["profiles"] = ALL_PROFILES
        models = settings.pop("models")
        folder = tmp_path / f"run-{Path(name).stem}"
        write_csv(folder / "models.csv", MODEL_COLUMNS, [
            [json.dumps(m[c]) if isinstance(m.get(c), dict) else m.get(c, "") for c in MODEL_COLUMNS] for m in models
        ])
        rows = [[key, " ".join(map(str, value)) if isinstance(value, (list, tuple)) else value]
                for key, value in settings.items()]
        return write_csv(folder / name, ["setting", "value"], rows + [["models", " ".join(m["name"] for m in models)]])

    return _make
