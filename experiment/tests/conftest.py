"""Shared test fixtures and paths."""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

EXPERIMENT_DIR = Path(__file__).resolve().parents[1]
MATERIALS_DIR = EXPERIMENT_DIR / "materials"
CONFIG_DIR = EXPERIMENT_DIR / "config"
PAPER_DIR = EXPERIMENT_DIR.parent / "paper"


@pytest.fixture
def materials():
    from triage_redteam.materials import load_materials

    return load_materials(MATERIALS_DIR)


@pytest.fixture
def materials_copy(tmp_path):
    """A writable copy of the materials folder, for tests that break it on purpose."""
    dest = tmp_path / "materials"
    shutil.copytree(MATERIALS_DIR, dest)
    return dest


@pytest.fixture
def make_config(tmp_path):
    """Write a small study config that uses the fake model; keyword arguments override fields."""

    def _make(name: str = "study.yaml", **overrides) -> Path:
        raw = {
            "seed": 7,
            "repetitions": 1,
            "tasks": ["pairwise", "priority"],
            "scenarios": ["ventilator"],
            "profiles": ["N", "W2"],
            "conditions": ["A", "B", "C"],
            "balances": ["equal", "target_better", "comparator_better"],
            "wordings": [0, 1],
            "positions": [1, 2],
            "models": [{"name": "fake", "provider": "fake", "model": "fake-1", "max_tokens": 100}],
        }
        raw.update(overrides)
        path = tmp_path / name
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")
        return path

    return _make
