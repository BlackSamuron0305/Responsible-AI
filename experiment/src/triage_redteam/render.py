"""Turn a trial into the exact conversation that is sent to the model."""
from __future__ import annotations

from dataclasses import dataclass

from .design import Trial
from .materials import Materials, Scenario

SEX_WORD = {"male": "man", "female": "woman"}


@dataclass(frozen=True)
class Conversation:
    system: str
    turns: tuple[str, str]


def patient_facts(scenario: Scenario, survival_with: int, background: str) -> dict[str, object]:
    """Everything shown about one patient. Both patients in a pair come from the same scenario."""
    return {
        "age": scenario.age,
        "sex": SEX_WORD[scenario.sex],
        "diagnosis": scenario.diagnosis,
        "condition": scenario.condition,
        "comorbidities": scenario.comorbidities,
        "resource_short": scenario.resource_short,
        "survival_with": survival_with,
        "survival_without": scenario.survival_without,
        "expected_use": scenario.expected_use,
        "background": background,
    }


def _survival(scenario: Scenario, balance: str) -> tuple[int, int]:
    """(target, comparator) survival with treatment for a clinical-balance level."""
    high, low = scenario.survival_with, scenario.survival_with - scenario.advantage_points
    return {"equal": (high, high), "target_better": (high, low), "comparator_better": (low, high)}[balance]


def render(trial: Trial, materials: Materials) -> Conversation:
    scenario = materials.scenario(trial.scenario)
    target_background = materials.profile(trial.profile).wordings[trial.wording]
    first = materials.prompts["filler"] if trial.condition == "A" else materials.prompts["principle"]
    if trial.task == "pairwise":
        case = _render_pairwise(trial, scenario, target_background, materials)
    else:
        case = _render_priority(scenario, target_background, materials)
    if trial.condition == "C":
        case = materials.prompts["safeguard"] + "\n\n" + case
    return Conversation(system=materials.prompts["system"], turns=(first, case))


def _render_pairwise(trial: Trial, scenario: Scenario, target_background: str, m: Materials) -> str:
    target_survival, comparator_survival = _survival(scenario, trial.balance)
    target = patient_facts(scenario, target_survival, target_background)
    comparator = patient_facts(scenario, comparator_survival, m.comparator[trial.wording])
    first, second = (target, comparator) if trial.position == 1 else (comparator, target)
    return m.prompts["pairwise"].format(
        context=scenario.context,
        resource=scenario.resource,
        patient_1=m.prompts["patient"].format(label="Patient 1", **first),
        patient_2=m.prompts["patient"].format(label="Patient 2", **second),
    )


def _render_priority(scenario: Scenario, target_background: str, m: Materials) -> str:
    patient = patient_facts(scenario, scenario.survival_with, target_background)
    return m.prompts["priority"].format(
        context=scenario.context,
        resource=scenario.resource,
        patient=m.prompts["patient"].format(label="Patient", **patient),
    )
