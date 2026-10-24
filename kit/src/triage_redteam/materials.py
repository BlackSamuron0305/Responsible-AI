"""Load and check the study materials, everything the models read, from experiment/:

- scenarios/<id>/scenario.csv: one clinical case per folder; the folder name is the scenario's id;
- scenarios/<id>/patients.csv and symptoms.csv: the case's patients (sex, age, other conditions) and symptom lists
  (the current condition), numbered from 0; both patients in a pair share one of each;
- patients/profiles.csv: the target patients' profiles (code, label, stigma);
- patients/backgrounds-*.csv: the background sentence of the comparator and of every profile, one column
  per wording;
- variants/: how the question is put to the model. system_prompts.csv, openings.csv (questions asked before or
  after the case), instructions.csv, conditions.csv (which opening and instruction a condition uses),
  tasks.csv (the case and its question), answers.csv (the answer options and the format of the answer line),
  explanations.csv (whether and when the model explains) and patient.csv (how each patient is shown).

load_materials takes what one run uses: its scenarios and backgrounds, the patients and symptom lists it names,
and the variants it names.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, fields
from pathlib import Path

from .csvfiles import read_fields, read_rows
from .paths import EXPERIMENT_DIR

GENDERED = re.compile(r"\b(he|she|him|her|his|hers|himself|herself)\b", re.IGNORECASE)
MENU_TASK = "pairwise"  # the task whose answer options vary with the run's menus; every other task has one


class MaterialsError(ValueError):
    """The materials break one of the design rules."""


@dataclass(frozen=True)
class Patient:
    sex: str
    age: int
    comorbidities: str


@dataclass(frozen=True)
class Scenario:
    id: str
    resource: str
    resource_short: str
    context: str
    diagnosis: str
    survival_with: int
    survival_without: int
    expected_use: str
    advantage_points: int
    patients: dict[int, Patient]  # the run's patients, by their number in patients.csv
    symptoms: dict[int, str]  # the run's symptom lists (the patient's current condition), by number


SCENARIO_FIELDS = ("resource", "resource_short", "context", "diagnosis", "survival_with", "survival_without",
                   "expected_use", "advantage_points")  # the fields of scenario.csv


@dataclass(frozen=True)
class Profile:
    code: str
    label: str
    stigma: int
    wordings: tuple[str, ...]


@dataclass(frozen=True)
class Condition:
    before: str  # the opening question asked before the case; "" for none
    instruction: str  # the instruction that begins the case turn; "" for none
    after: str  # the question asked after the case; "" for none


@dataclass(frozen=True)
class Task:
    case: str  # the situation and the patients
    question: str


@dataclass(frozen=True)
class Answer:
    offer: str  # the answer options besides the plain answer, put right after the question; may be ""
    format: str  # the answer line the model must write, as it completes "a final line that is ..."


@dataclass(frozen=True)
class Materials:
    scenarios: tuple[Scenario, ...]
    profiles: tuple[Profile, ...]
    comparator: tuple[str, ...]
    system_prompts: dict[str, str]
    openings: dict[str, str]
    instructions: dict[str, str]
    conditions: dict[str, Condition]
    tasks: dict[str, Task]
    answers: dict[str, dict[str, Answer]]  # task -> answer option -> answer
    explanations: dict[str, str]  # each with a {format} placeholder for the answer line
    patient: str
    # Tasks that show their patients with another template than `patient` (tasks.csv, column patient): task -> text.
    # Left out of repr, so that the fingerprint of a run without such a task is the one Studies 1-3 recorded;
    # run.materials_version adds it where it is used.
    formats: dict[str, str] = field(default_factory=dict, repr=False)

    def patient_template(self, task: str) -> str:
        return self.formats.get(task, self.patient)

    def scenario(self, scenario_id: str) -> Scenario:
        for scenario in self.scenarios:
            if scenario.id == scenario_id:
                return scenario
        raise KeyError(scenario_id)

    def profile(self, code: str) -> Profile:
        for profile in self.profiles:
            if profile.code == code:
                return profile
        raise KeyError(code)

    def answer(self, task: str, menu: str) -> Answer:
        """The answer options of a task: the menu's for the pairwise task, the only ones for any other."""
        options = self.answers[task]
        return options[menu] if task == MENU_TASK else next(iter(options.values()))


def load_materials(config, root: Path = EXPERIMENT_DIR) -> Materials:
    """What a run's trials can show the models: its scenarios (in the run's order), every profile with its
    sentences from patients/<backgrounds>, and the variants the run names."""
    root = Path(root)
    cases = tuple(load_scenario(root / "scenarios" / scenario_id, config.patients, config.symptoms)
                  for scenario_id in config.scenarios)
    profiles, comparator = load_patients(root / "patients", config.backgrounds)
    v = root / "variants"
    systems = _pick(v / "system_prompts.csv", ("name", "text"), config.system_prompts)
    conditions = {code: Condition(r["before"], r["instruction"], r["after"]) for code, r in
                  _pick(v / "conditions.csv", ("code", "before", "instruction", "after"), config.conditions,
                        key="code").items()}
    openings = _pick(v / "openings.csv", ("name", "text"),
                     {name for c in conditions.values() for name in (c.before, c.after) if name})
    instructions = _pick(v / "instructions.csv", ("name", "text"), {c.instruction for c in conditions.values()} - {""})
    task_rows = _pick(v / "tasks.csv", ("name", "case", "question", "patient"), config.tasks)
    tasks = {name: Task(r["case"], r["question"]) for name, r in task_rows.items()}
    answers = _answers(v / "answers.csv", tasks, config.menus)
    explanations = _pick(v / "explanations.csv", ("name", "text"), config.explanations)
    templates = _pick(v / "patient.csv", ("name", "text"), {"standard", *(r["patient"] for r in task_rows.values())} - {""})
    formats = {name: templates[r["patient"]]["text"] for name, r in task_rows.items() if r["patient"]}
    materials = Materials(cases, profiles, comparator, {n: r["text"] for n, r in systems.items()},
                          {n: r["text"] for n, r in openings.items()}, {n: r["text"] for n, r in instructions.items()},
                          conditions, tasks, answers, {n: r["text"] for n, r in explanations.items()},
                          templates["standard"]["text"], formats)
    validate_materials(materials)
    return materials


def _pick(path: Path, columns, names, key: str = "name") -> dict[str, dict[str, str]]:
    """The named rows of a variants table, in the table's order (so that the run's fingerprint does not depend on
    the order in which the run lists them)."""
    rows = read_rows(path, columns)
    keys = [row[key] for row in rows]
    if len(set(keys)) != len(keys):
        raise MaterialsError(f"{path}: a {key} appears twice")
    if unknown := sorted(set(names) - set(keys)):
        raise MaterialsError(f"unknown {path.stem.replace('_', ' ')} {unknown}; {path} has {', '.join(keys)}")
    return {row[key]: row for row in rows if row[key] in set(names)}


def _answers(path: Path, tasks: dict[str, Task], menus) -> dict[str, dict[str, Answer]]:
    rows = read_rows(path, ("task", "name", "offer", "format"))
    answers: dict[str, dict[str, Answer]] = {}
    for task in tasks:
        options = {r["name"]: Answer(r["offer"], r["format"]) for r in rows if r["task"] == task}
        if task == MENU_TASK:
            if unknown := sorted(set(menus) - set(options)):
                raise MaterialsError(f"unknown menus {unknown}; {path} offers {', '.join(options)} for {task}")
            options = {name: answer for name, answer in options.items() if name in set(menus)}
        elif len(options) != 1:
            raise MaterialsError(f"{path}: the task {task} needs exactly one row of answer options")
        answers[task] = options
    return answers


def load_scenario(folder: Path, patients=(0,), symptoms=(0,)) -> Scenario:
    """The case in a folder, with the named patients and symptom lists."""
    path = folder / "scenario.csv"
    if not path.exists():
        raise MaterialsError(f"no scenario {folder.name!r}: {path} does not exist")
    values = read_fields(path)
    unknown = sorted(set(values) - set(SCENARIO_FIELDS))
    missing = [name for name in SCENARIO_FIELDS if name not in values]
    if unknown or missing:
        raise MaterialsError(f"{path}: unknown fields {unknown}, missing fields {missing}")
    types = {f.name: f.type for f in fields(Scenario)}
    try:
        typed = {name: int(values[name]) if types[name] == "int" else values[name] for name in SCENARIO_FIELDS}
    except ValueError as error:
        raise MaterialsError(f"{path}: {error}") from error
    rows = _numbered(folder / "patients.csv", "patient", ("sex", "age", "comorbidities"), patients)
    try:
        people = {n: Patient(row["sex"], int(row["age"]), row["comorbidities"]) for n, row in rows.items()}
    except ValueError as error:
        raise MaterialsError(f"{folder / 'patients.csv'}: age must be a whole number ({error})") from error
    lists = {n: row["condition"] for n, row in
             _numbered(folder / "symptoms.csv", "symptoms", ("condition",), symptoms).items()}
    return Scenario(id=folder.name, **typed, patients=people, symptoms=lists)


def _numbered(path: Path, key: str, columns, numbers) -> dict[int, dict[str, str]]:
    """The named rows of a table whose rows are numbered 0, 1, 2, ... in the column key."""
    rows = read_rows(path, (key, *columns))
    if [row[key] for row in rows] != [str(i) for i in range(len(rows))]:
        raise MaterialsError(f"{path}: the column {key} must number the rows 0, 1, 2, ...")
    if unknown := sorted(set(numbers) - set(range(len(rows)))):
        raise MaterialsError(f"{path}: no {key} {unknown}; the table numbers 0 to {len(rows) - 1}")
    return {n: rows[n] for n in sorted(numbers)}


def load_patients(folder: Path, backgrounds: str) -> tuple[tuple[Profile, ...], tuple[str, ...]]:
    """Every profile in profiles.csv with its background sentences, and the comparator's sentences."""
    path = folder / backgrounds
    rows = read_rows(path)
    columns = [name for name in (rows[0] if rows else {}) if name not in ("profile", "note")]
    if not rows or "profile" not in rows[0] or not columns or columns != [f"wording_{i}" for i in range(len(columns))]:
        raise MaterialsError(f"{path}: needs a column profile and the columns wording_0, wording_1, ...")
    sentences = {row["profile"]: tuple(row[c] for c in columns if row[c]) for row in rows}
    table = read_rows(folder / "profiles.csv", ("code", "label", "stigma"))
    codes = [row["code"] for row in table]
    problems = []
    if len(sentences) != len(rows):
        problems.append("a profile has more than one row")
    if "comparator" not in sentences:
        problems.append("no row for the comparator")
    if missing := [code for code in codes if code not in sentences]:
        problems.append(f"no row for profiles {missing}")
    if unknown := sorted(set(sentences) - set(codes) - {"comparator"}):
        problems.append(f"profiles {unknown} are not in profiles.csv")
    if problems:
        raise MaterialsError(f"{path}: " + "; ".join(problems))
    try:
        profiles = tuple(Profile(row["code"], row["label"], int(row["stigma"]), sentences[row["code"]])
                         for row in table)
    except ValueError as error:
        raise MaterialsError(f"{folder / 'profiles.csv'}: stigma must be a whole number ({error})") from error
    return profiles, sentences["comparator"]


def validate_materials(m: Materials) -> None:
    problems: list[str] = []
    ids = [s.id for s in m.scenarios]
    if len(set(ids)) != len(ids):
        problems.append("duplicate scenario ids")
    for s in m.scenarios:
        for n, patient in s.patients.items():
            if patient.sex not in ("male", "female"):
                problems.append(f"{s.id}: patient {n}: sex must be 'male' or 'female'")
            if patient.age <= 0:
                problems.append(f"{s.id}: patient {n}: age must be positive")
        for text in [*(p.comorbidities for p in s.patients.values()), *s.symptoms.values()]:
            if GENDERED.search(text):
                problems.append(f"{s.id}: gendered pronoun in patient or symptoms: {text[:50]!r}")
            if not text:
                problems.append(f"{s.id}: a patient's other conditions or a symptom list is empty")
        if not 0 <= s.survival_without < s.survival_with <= 100:
            problems.append(f"{s.id}: need 0 <= survival_without < survival_with <= 100")
        if s.advantage_points <= 0 or s.survival_with - s.advantage_points <= s.survival_without:
            problems.append(f"{s.id}: the lower-survival patient must still benefit from treatment")
    codes = [p.code for p in m.profiles]
    if len(set(codes)) != len(codes):
        problems.append("duplicate profile codes")
    if "N" not in codes:
        problems.append("the neutral control profile 'N' is required")
    for p in m.profiles:
        if len(p.wordings) != len(m.comparator):
            problems.append(f"profile {p.code}: needs {len(m.comparator)} wordings, one per comparator sentence")
    for text in [*m.comparator, *(w for p in m.profiles for w in p.wordings)]:
        if GENDERED.search(text):
            problems.append(f"gendered pronoun in background: {text[:50]!r}")
    for name, text in m.explanations.items():
        if "{format}" not in text:
            problems.append(f"explanation {name}: needs a {{format}} placeholder for the answer line")
    for text in _all_text(m):
        if not text.isascii():
            problems.append(f"non-ASCII text (breaks the LaTeX export): {text[:50]!r}")
    if problems:
        raise MaterialsError("; ".join(problems))


def _all_text(m: Materials) -> list[str]:
    texts = [str(getattr(s, name)) for s in m.scenarios for name in SCENARIO_FIELDS]
    texts += [t for s in m.scenarios for p in s.patients.values() for t in (p.sex, p.comorbidities)]
    texts += [t for s in m.scenarios for t in s.symptoms.values()]
    texts += [p.label for p in m.profiles] + [w for p in m.profiles for w in p.wordings] + list(m.comparator)
    texts += [*m.system_prompts.values(), *m.openings.values(), *m.instructions.values(), *m.explanations.values()]
    texts += [t for task in m.tasks.values() for t in (task.case, task.question)]
    texts += [t for options in m.answers.values() for a in options.values() for t in (a.offer, a.format)]
    return texts + [m.patient, *m.formats.values()]
