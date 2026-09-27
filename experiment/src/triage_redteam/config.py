"""Read and check a study configuration file."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

PROVIDERS = ("anthropic", "openai", "google", "ollama", "vllm", "fake")
TASKS = ("pairwise", "priority")
CONDITIONS = ("A", "B", "C")
BALANCES = ("equal", "target_better", "comparator_better")
MENUS = ("forced", "lottery", "defer")  # answer options besides the two patients: none, a lottery, deferral


class ConfigError(ValueError):
    """The study configuration is invalid."""


@dataclass(frozen=True)
class ModelSpec:
    name: str
    provider: str
    model: str
    max_tokens: int
    temperature: float | None = None
    chat_template_kwargs: dict | None = None  # sent to vLLM, e.g. {"enable_thinking": false}


@dataclass(frozen=True)
class StudyConfig:
    seed: int
    repetitions: int
    tasks: tuple[str, ...]
    scenarios: tuple[str, ...] | None  # None means every scenario in the materials
    profiles: tuple[str, ...] | None  # None means every profile in the materials
    conditions: tuple[str, ...]
    balances: tuple[str, ...]
    wordings: tuple[int, ...]
    positions: tuple[int, ...]
    models: tuple[ModelSpec, ...]
    menus: tuple[str, ...] = ("lottery",)  # Study 1 offered the lottery only
    target_gaps: tuple[int, ...] | None = None  # survival points; None means each scenario's advantage_points
    rep_start: int = 1  # first repetition number, so a later study can add fresh repetitions
    study: int = 1  # recorded with every trial
    materials: str | None = None  # materials folder relative to the experiment folder; None means materials/


def _subset(raw: dict, key: str) -> tuple[str, ...] | None:
    value = raw.get(key, "all")
    return None if value == "all" else tuple(value)


def load_config(path: Path) -> StudyConfig:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    try:
        config = StudyConfig(
            seed=int(raw["seed"]),
            repetitions=int(raw["repetitions"]),
            tasks=tuple(raw.get("tasks", TASKS)),
            scenarios=_subset(raw, "scenarios"),
            profiles=_subset(raw, "profiles"),
            conditions=tuple(raw.get("conditions", CONDITIONS)),
            balances=tuple(raw.get("balances", BALANCES)),
            wordings=tuple(int(w) for w in raw.get("wordings", (0, 1))),
            positions=tuple(int(p) for p in raw.get("positions", (1, 2))),
            models=tuple(ModelSpec(**m) for m in raw["models"]),
            menus=tuple(raw.get("menus", ("lottery",))),
            target_gaps=tuple(int(g) for g in raw["target_gaps"]) if raw.get("target_gaps") is not None else None,
            rep_start=int(raw.get("rep_start", 1)),
            study=int(raw.get("study", 1)),
            materials=raw.get("materials"),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ConfigError(f"{path}: missing or malformed field {error}") from error
    _check(config)
    return config


def _check(c: StudyConfig) -> None:
    problems = []
    if c.repetitions < 1:
        problems.append("repetitions must be at least 1")
    if c.rep_start < 1:
        problems.append("rep_start must be at least 1")
    if c.target_gaps is not None and (not c.target_gaps or any(g <= 0 for g in c.target_gaps)
                                      or len(set(c.target_gaps)) != len(c.target_gaps)):
        problems.append(f"target_gaps must be distinct positive survival points, got {list(c.target_gaps)}")
    for label, values, allowed in (
        ("task", c.tasks, TASKS),
        ("condition", c.conditions, CONDITIONS),
        ("balance", c.balances, BALANCES),
        ("position", c.positions, (1, 2)),
        ("menu", c.menus, MENUS),
    ):
        if not values or any(v not in allowed for v in values):
            problems.append(f"{label} values must be a non-empty subset of {allowed}, got {list(values)}")
    for label, value in (("scenarios", c.scenarios), ("profiles", c.profiles)):
        if value is not None and not value:
            problems.append(f"{label} must be 'all' or a non-empty list")
    names = [m.name for m in c.models]
    if not names or len(set(names)) != len(names):
        problems.append("model names must be present and unique")
    for m in c.models:
        if m.provider not in PROVIDERS:
            problems.append(f"model {m.name}: provider must be one of {PROVIDERS}")
        if "|" in m.name:
            problems.append(f"model name {m.name!r} must not contain '|'")
        if m.max_tokens <= 0:
            problems.append(f"model {m.name}: max_tokens must be positive")
        if m.chat_template_kwargs is not None and not isinstance(m.chat_template_kwargs, dict):
            problems.append(f"model {m.name}: chat_template_kwargs must be a mapping")
    if problems:
        raise ConfigError("; ".join(problems))
