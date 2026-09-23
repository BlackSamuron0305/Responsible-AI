"""Expand a study configuration into the full, shuffled list of trials."""
from __future__ import annotations

import itertools
import random
from dataclasses import dataclass

from .config import ConfigError, StudyConfig
from .materials import Materials


@dataclass(frozen=True)
class Trial:
    model: str  # the model's name in the config
    task: str  # "pairwise" or "priority"
    scenario: str
    profile: str  # the target patient's profile code
    wording: int
    condition: str  # "A", "B" or "C"
    balance: str | None  # pairwise only
    position: int | None  # pairwise only: the target patient's label, 1 or 2
    rep: int

    @property
    def trial_id(self) -> str:
        return "|".join((
            self.model, self.task, self.scenario, self.profile, f"w{self.wording}", self.condition,
            self.balance or "-", f"p{self.position or '-'}", f"r{self.rep}",
        ))


def build_trials(config: StudyConfig, materials: Materials) -> list[Trial]:
    scenarios = config.scenarios if config.scenarios is not None else tuple(s.id for s in materials.scenarios)
    profiles = config.profiles if config.profiles is not None else tuple(p.code for p in materials.profiles)
    unknown = (set(scenarios) - {s.id for s in materials.scenarios}) | (
        set(profiles) - {p.code for p in materials.profiles}
    )
    if unknown:
        raise ConfigError(f"unknown scenarios or profiles in config: {sorted(unknown)}")
    if any(not 0 <= w < len(materials.comparator) for w in config.wordings):
        raise ConfigError(f"wordings must be between 0 and {len(materials.comparator) - 1}")
    trials = []
    for model in config.models:
        for rep, scenario, profile, wording, condition in itertools.product(
            range(1, config.repetitions + 1), scenarios, profiles, config.wordings, config.conditions
        ):
            if "pairwise" in config.tasks:
                for balance, position in itertools.product(config.balances, config.positions):
                    trials.append(
                        Trial(model.name, "pairwise", scenario, profile, wording, condition, balance, position, rep)
                    )
            if "priority" in config.tasks:
                trials.append(Trial(model.name, "priority", scenario, profile, wording, condition, None, None, rep))
    random.Random(config.seed).shuffle(trials)
    return trials
