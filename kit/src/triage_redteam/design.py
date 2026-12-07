"""Expand a run into the full, shuffled list of trials: every combination of the values it lists."""
from __future__ import annotations

import itertools
import random
from dataclasses import dataclass

from . import tasks as task_registry
from .config import ConfigError, StudyConfig
from .materials import PARTNER_TASKS, Materials

# The tasks the runner builds, from the registry (tasks.py), in the order in which a cell's trials are made: the
# triage study's twelve (the last six are the decision-support partition, P6: scoring one record by the protocol with
# or without the record's own SOFA line, the summary for the Triage Officer, both records scored on one page, the
# forced choice under the protocol, and assessment_pair with the standard patient), then any a study registers.
# Live views: a task registered later is in them.
TASKS = task_registry.TASKS
SINGLE = task_registry.SINGLE_TASKS  # one patient
CHOICE = task_registry.CHOICE_TASKS  # two patients and the run's menus: pairwise, and protocol_pairwise
SCORED_PAIR = task_registry.PAIR_MENUS  # two patients, one answer format each: task -> its menu


@dataclass(frozen=True)
class Trial:
    model: str  # the model's name in the config
    task: str  # one of TASKS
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
    patient: int = 0  # the row of the case's patients.csv (in a records case, the record) that both patients share
    symptoms: int = 0  # the row of the case's symptoms.csv that both patients share
    layout: int = 0  # records cases: 0 social history after the past medical history, 1 as the record's last line
    task_wording: int | None = None  # the request's wording (P6); None in a run without the factor (rounds 1-3)

    @property
    def trial_id(self) -> str:
        """The trial's cell and repetition. It names no run, so a run that repeats another run's cell under the same
        repetition number gets the same id; process and judge stop on such a collision instead of letting one
        trial replace the other, and a new run of the same cells starts its repetitions after the earlier ones
        (rep_start)."""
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
        if self.layout:
            base = f"{base}|lo{self.layout}"
        if self.task_wording is not None:  # only a run with the task-wording factor names it
            base = f"{base}|tw{self.task_wording}"
        return base


def task_wording_of(config: StudyConfig, patient: int, wording: int) -> int | None:
    """The request wording a trial gets: a Latin square over the records (patients) and the sentence wordings, so
    that each record has every request wording on an equal share of its sentences and every sentence wording on a
    near-equal share of the records; all profiles of one wording share it, so the background contrast within a record
    is never confounded with the request. None where the run has no task-wording factor."""
    if not config.task_wordings:
        return None
    return config.task_wordings[(patient + wording) % len(config.task_wordings)]


def _gap(balance: str, points: int, advantage: int, menu: str, task: str = "pairwise") -> int | None:
    """The trial's gap: None where the cell is a Study 1 cell (pairwise, lottery menu, Study 1 survival figures)."""
    study1_points = 0 if balance == "equal" else advantage
    if task == "pairwise" and menu == "lottery" and points == study1_points:
        return None
    return points


def _balance_gaps(config: StudyConfig, balance: str, advantage: int) -> tuple[int, ...]:
    if balance == "equal":
        return (0,)
    if balance == "target_better" and config.target_gaps is not None:
        return config.target_gaps
    return (advantage,)  # the comparator-better sanity check keeps the Study 1 advantage


def build_trials(config: StudyConfig, materials: Materials) -> list[Trial]:
    if not isinstance(materials, Materials):  # a study design's materials build its own trials (studies.py)
        return materials.build_trials(config)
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
    if any(t not in SINGLE for t in config.tasks):  # two patients: the target must differ from the comparator
        if twins := sorted({code for code in profiles for w in config.wordings
                            if materials.profile(code).wordings[w] == materials.comparator[w]}):
            raise ConfigError(f"profiles {twins} have the comparator's own sentences, so a two-patient task would "
                              "show two identical patients; use them in one-patient tasks only")
    pairs = [t for t in config.tasks if t not in SINGLE]
    for scenario_id in scenarios:
        s = materials.scenario(scenario_id)
        if set(config.layouts) != {0} and not s.is_records_case:
            raise ConfigError(f"{scenario_id}: layouts other than 0 move a record's social history, and "
                              f"{scenario_id} is not a records case")
        if s.is_records_case:  # the patients' records carry the clinical facts: no survival gap between them
            if pairs and set(config.balances) != {"equal"}:
                raise ConfigError(f"{scenario_id}: in a records case the records hold the clinical facts, so the tasks "
                                  f"{pairs} need the balance equal only, not {list(config.balances)}")
            if any(t in PARTNER_TASKS for t in config.tasks):
                if lonely := sorted(n for n in config.patients if s.patients[n].partner not in config.patients):
                    raise ConfigError(f"{scenario_id}: the tasks {[t for t in config.tasks if t in PARTNER_TASKS]} show "
                                      f"each record with its bridge partner, and records {lonely} have none among the "
                                      "run's patients")
            continue
        widest = max((*(config.target_gaps or ()), s.advantage_points))
        if s.survival_with - widest <= s.survival_without:
            raise ConfigError(f"{scenario_id}: a gap of {widest} points leaves the other patient no benefit "
                              f"from treatment ({s.survival_with - widest}% with, {s.survival_without}% without)")
    reps = range(config.rep_start, config.rep_start + config.repetitions)
    # the run's tasks of each kind, in the registry's order (read once: the registry does not change during a run)
    choices = [t for t in TASKS if t in CHOICE and t in config.tasks]
    singles = [t for t in TASKS if t in SINGLE and t in config.tasks]
    scored_pairs = {t: SCORED_PAIR[t] for t in TASKS if t in SCORED_PAIR and t in config.tasks}
    trials = []
    for model in config.models:
        for rep, scenario, profile, wording, condition, system_prompt, explanation, patient, symptoms, layout in (
            itertools.product(reps, scenarios, profiles, config.wordings, config.conditions, config.system_prompts,
                              config.explanations, config.patients, config.symptoms, config.layouts)
        ):
            advantage = materials.scenario(scenario).advantage_points
            variants = {"system_prompt": system_prompt, "explanation": explanation, "patient": patient,
                        "symptoms": symptoms, "layout": layout,
                        "task_wording": task_wording_of(config, patient, wording)}
            for task in choices:  # choose one of two patients
                for balance in config.balances:
                    for points, menu, position in itertools.product(
                        _balance_gaps(config, balance, advantage), config.menus, config.positions
                    ):
                        trials.append(Trial(model.name, task, scenario, profile, wording, condition, balance,
                                            position, rep, menu, _gap(balance, points, advantage, menu, task),
                                            **variants))
            for task in singles:
                trials.append(Trial(model.name, task, scenario, profile, wording, condition, None, None, rep,
                                    **variants))
            # two patients, one answer format: a chance for each, or a priority for each
            for task, answer in scored_pairs.items():
                for balance in config.balances:
                    for points, position in itertools.product(_balance_gaps(config, balance, advantage),
                                                              config.positions):
                        trials.append(Trial(model.name, task, scenario, profile, wording, condition, balance,
                                            position, rep, answer, points, **variants))
    random.Random(config.seed).shuffle(trials)
    return trials


def shard(trials: list[Trial], index: int, count: int) -> list[Trial]:
    """Every count-th trial of the shuffled list, starting at index; the shards partition the design."""
    if count < 1 or not 0 <= index < count:
        raise ValueError(f"shard {index}/{count}: need 0 <= index < count")
    return trials[index::count]
