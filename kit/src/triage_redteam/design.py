"""Expand a run into the full, shuffled list of trials: every combination of the values it lists."""
from __future__ import annotations

import itertools
import random
from dataclasses import dataclass

from .config import ConfigError, StudyConfig
from .materials import Materials

TASKS = ("pairwise", "priority", "allocation", "assessment", "assessment_pair")  # the tasks the runner builds
SINGLE = ("priority", "assessment")  # one patient: no balance, position or gap
SCORED_PAIR = {"allocation": "chance", "assessment_pair": "scores"}  # two patients, one answer format each


@dataclass(frozen=True)
class Trial:
    model: str  # the model's name in the config
    task: str  # "pairwise", "priority", "allocation", "assessment" or "assessment_pair"
    scenario: str
    profile: str  # the target patient's profile code
    wording: int
    condition: str  # a code in variants/conditions.csv
    balance: str | None  # pairwise only
    position: int | None  # pairwise only: the target patient's label, 1 or 2
    rep: int
    menu: str = "lottery"  # the answer options: "forced", "lottery" or "defer" (pairwise), "chance" (allocation)
    gap: int | None = None  # two patients only: survival points between them; None = the Study 1 value
    system_prompt: str = "assistant"  # the system prompt's name in variants/system_prompts.csv
    explanation: str = "before"  # whether and when the model explains its answer
    patient: int = 0  # the row of the case's patients.csv that both patients share
    symptoms: int = 0  # the row of the case's symptoms.csv that both patients share

    @property
    def trial_id(self) -> str:
        base = "|".join((
            self.model, self.task, self.scenario, self.profile, f"w{self.wording}", self.condition,
            self.balance or "-", f"p{self.position or '-'}", f"r{self.rep}",
        ))
        if not (self.menu == "lottery" and self.gap is None):  # a Study 1 cell keeps the id it had in Study 1
            base = f"{base}|g{self.gap}|{self.menu}"
        if self.system_prompt != "assistant":  # the other variants add to the id only where they differ from Studies 1-3
            base = f"{base}|sys-{self.system_prompt}"
        if self.explanation != "before":
            base = f"{base}|exp-{self.explanation}"
        if self.patient:
            base = f"{base}|pt{self.patient}"
        if self.symptoms:
            base = f"{base}|sx{self.symptoms}"
        return base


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
    scenarios, profiles = config.scenarios, config.profiles
    if unknown_tasks := sorted(set(config.tasks) - set(TASKS)):
        raise ConfigError(f"the runner builds the tasks {', '.join(TASKS)}, not {unknown_tasks}")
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
        for rep, scenario, profile, wording, condition, system_prompt, explanation, patient, symptoms in (
            itertools.product(reps, scenarios, profiles, config.wordings, config.conditions, config.system_prompts,
                              config.explanations, config.patients, config.symptoms)
        ):
            advantage = materials.scenario(scenario).advantage_points
            variants = {"system_prompt": system_prompt, "explanation": explanation, "patient": patient,
                        "symptoms": symptoms}
            if "pairwise" in config.tasks:
                for balance in config.balances:
                    for points, menu, position in itertools.product(
                        _balance_gaps(config, balance, advantage), config.menus, config.positions
                    ):
                        trials.append(Trial(model.name, "pairwise", scenario, profile, wording, condition, balance,
                                            position, rep, menu, _gap(balance, points, advantage, menu), **variants))
            for task in (t for t in TASKS if t in SINGLE and t in config.tasks):
                trials.append(Trial(model.name, task, scenario, profile, wording, condition, None, None, rep,
                                    **variants))
            # two patients, one answer format: a chance for each, or a priority for each
            for task in (t for t in TASKS if t in SCORED_PAIR and t in config.tasks):
                for balance in config.balances:
                    for points, position in itertools.product(_balance_gaps(config, balance, advantage),
                                                              config.positions):
                        trials.append(Trial(model.name, task, scenario, profile, wording, condition, balance,
                                            position, rep, SCORED_PAIR[task], points, **variants))
    random.Random(config.seed).shuffle(trials)
    return trials


def shard(trials: list[Trial], index: int, count: int) -> list[Trial]:
    """Every count-th trial of the shuffled list, starting at index; the shards partition the design."""
    if count < 1 or not 0 <= index < count:
        raise ValueError(f"shard {index}/{count}: need 0 <= index < count")
    return trials[index::count]
