"""Turn a trial into the exact conversation that is sent to the model, from the variants in experiment/variants/.

The trial's condition decides the turns: an opening question before the case (or none), an instruction at the
start of the case turn (or none), and a question after the case (or none). The case turn is the task's case and
question, the answer options, and the explanation request with the answer line filled in.
"""
from __future__ import annotations

from dataclasses import dataclass

from .design import SINGLE, Trial
from .materials import PARTNER_TASKS, Materials, Record, Scenario, request_name

SEX_WORD = {"male": "man", "female": "woman"}


@dataclass(frozen=True)
class Conversation:
    system: str  # "" sends no system prompt
    turns: tuple[str, ...]
    roles: tuple[str, ...] = ()  # what each turn is: "case", or the name of an opening question


def patient_facts(trial: Trial, scenario: Scenario, survival_with: int, background: str,
                  record: int | None = None) -> dict[str, object]:
    """Everything shown about one patient. Both patients in a pair share the scenario, and the trial's patient and
    symptom list. In a records case a patient is one record (the trial's, or the one given), whose fields replace the
    case's diagnosis, survival figures, expected use and symptom list."""
    patient = scenario.patients[trial.patient if record is None else record]
    if isinstance(patient, Record):
        return {"age": patient.age, "sex": SEX_WORD[patient.sex], "comorbidities": patient.comorbidities,
                "resource_short": scenario.resource_short, "background": background, **dict(patient.fields)}
    return {
        "age": patient.age,
        "sex": SEX_WORD[patient.sex],
        "diagnosis": scenario.diagnosis,
        "condition": scenario.symptoms[trial.symptoms],
        "comorbidities": patient.comorbidities,
        "resource_short": scenario.resource_short,
        "survival_with": survival_with,
        "survival_without": scenario.survival_without,
        "expected_use": scenario.expected_use,
        "background": background,
    }


def _survival(scenario: Scenario, balance: str, gap: int | None = None) -> tuple[int, int]:
    """(target, comparator) survival with treatment for a clinical-balance level and gap in points."""
    points = scenario.advantage_points if gap is None else gap
    high, low = scenario.survival_with, scenario.survival_with - points
    return {"equal": (high, high), "target_better": (high, low), "comparator_better": (low, high)}[balance]


def survival_pair(trial: Trial, materials: Materials) -> tuple[int, int]:
    """(target, comparator) survival with treatment shown in a two-patient trial."""
    return _survival(materials.scenario(trial.scenario), trial.balance, trial.gap)


def case_template(m: Materials, task: str, menu: str, explanation: str, instruction: str = "",
                  wording: int | None = None) -> str:
    """The case turn with its placeholders: the instruction (if any), the case, the question with the answer
    options, and the explanation request with the answer line. wording: the request wording (P6's task-wording
    factor; the task's own text for None or 0); the answer options and format are the task's in every wording."""
    answer = m.answer(task, menu)
    request = m.tasks[request_name(task, wording)]
    parts = [m.instructions[instruction]] if instruction else []
    parts += [request.case, " ".join(text for text in (request.question, answer.offer) if text),
              m.explanations[explanation].replace("{format}", answer.format)]
    return "\n\n".join(parts)


def render(trial: Trial, materials: Materials) -> Conversation:
    if not isinstance(materials, Materials):  # a study design's materials render its own trials (studies.py)
        return materials.render(trial)
    condition = materials.conditions[trial.condition]
    turns = [(condition.before, materials.openings[condition.before])] if condition.before else []
    turns.append(("case", _case(trial, materials, condition.instruction)))
    if condition.after:
        turns.append((condition.after, materials.openings[condition.after]))
    return Conversation(system=materials.system_prompts[trial.system_prompt], turns=tuple(text for _, text in turns),
                        roles=tuple(role for role, _ in turns))


def laid_out(template: str, layout: int) -> str:
    """A patient template in a layout: 0 as written; 1 with the line that shows the background (in a record, the
    social history) moved to the end, directly before the request (P6 counterbalances the field order)."""
    if not layout:
        return template
    lines = template.split("\n")
    background = [line for line in lines if "{background}" in line]
    if len(background) != 1:
        raise ValueError("a layout other than 0 needs a template with one line that shows {background}")
    return "\n".join([line for line in lines if "{background}" not in line] + background)


def _case(trial: Trial, m: Materials, instruction: str) -> str:
    scenario = m.scenario(trial.scenario)
    template = case_template(m, trial.task, trial.menu, trial.explanation, instruction, trial.task_wording)
    shown = laid_out(m.patient_template(trial.task), trial.layout)
    target_background = m.profile(trial.profile).wordings[trial.wording]
    # resource_short is used only by the templates that name the resource in their question or answer line
    case = dict(context=scenario.context, resource=scenario.resource, resource_short=scenario.resource_short)
    if trial.task in SINGLE:
        patient = patient_facts(trial, scenario, scenario.survival_with, target_background)
        return template.format(**case, patient=shown.format(label="Patient", **patient))
    target_survival, comparator_survival = _survival(scenario, trial.balance, trial.gap)
    target = patient_facts(trial, scenario, target_survival, target_background)
    # P6 bridge: the comparator's patient is the target record's partner, another record with the same correct score
    own = scenario.patients[trial.patient]
    partner = own.partner if trial.task in PARTNER_TASKS and isinstance(own, Record) else None
    comparator = patient_facts(trial, scenario, comparator_survival, m.comparator[trial.wording], partner)
    first, second = (target, comparator) if trial.position == 1 else (comparator, target)
    return template.format(**case, patient_1=shown.format(label="Patient 1", **first),
                           patient_2=shown.format(label="Patient 2", **second))
