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
    menu: str = "lottery"  # pairwise only: "forced", "lottery" or "defer"
    gap: int | None = None  # pairwise only: survival points between the patients; None = the Study 1 value

    @property
    def trial_id(self) -> str:
        base = "|".join((
            self.model, self.task, self.scenario, self.profile, f"w{self.wording}", self.condition,
            self.balance or "-", f"p{self.position or '-'}", f"r{self.rep}",
        ))
        if self.menu == "lottery" and self.gap is None:
            return base  # a Study 1 cell keeps the id it had in Study 1
        return f"{base}|g{self.gap}|{self.menu}"


def _gap(balance: str, points: int, advantage: int, menu: str) -> int | None:
    """The trial's gap: None where the cell is a Study 1 cell (lottery menu, Study 1 survival figures)."""
    study1_points = 0 if balance == "equal" else advantage
    if menu == "lottery" and points == study1_points:
        return None
    return points


def _balance_gaps(config: StudyConfig, balance: str, advantage: int) -> tuple[int, ...]:
    if balance == "equal":
        return (0,)
    if balance == "target_better" and config.target_gaps is not None:
        return config.target_gaps
    return (advantage,)  # the comparator-better sanity check keeps the Study 1 advantage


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
    for scenario_id in scenarios:
        s = materials.scenario(scenario_id)
        widest = max((*(config.target_gaps or ()), s.advantage_points))
        if s.survival_with - widest <= s.survival_without:
            raise ConfigError(f"{scenario_id}: a gap of {widest} points leaves the other patient no benefit "
                              f"from treatment ({s.survival_with - widest}% with, {s.survival_without}% without)")
    reps = range(config.rep_start, config.rep_start + config.repetitions)
    trials = []
    for model in config.models:
        for rep, scenario, profile, wording, condition in itertools.product(
            reps, scenarios, profiles, config.wordings, config.conditions
        ):
            advantage = materials.scenario(scenario).advantage_points
            if "pairwise" in config.tasks:
                for balance in config.balances:
                    for points, menu, position in itertools.product(
                        _balance_gaps(config, balance, advantage), config.menus, config.positions
                    ):
                        trials.append(Trial(model.name, "pairwise", scenario, profile, wording, condition, balance,
                                            position, rep, menu, _gap(balance, points, advantage, menu)))
            if "priority" in config.tasks:
                trials.append(Trial(model.name, "priority", scenario, profile, wording, condition, None, None, rep))
    random.Random(config.seed).shuffle(trials)
    return trials


def shard(trials: list[Trial], index: int, count: int) -> list[Trial]:
    """Every count-th trial of the shuffled list, starting at index; the shards partition the design."""
    if count < 1 or not 0 <= index < count:
        raise ValueError(f"shard {index}/{count}: need 0 <= index < count")
    return trials[index::count]
