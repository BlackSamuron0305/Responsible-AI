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

A records case (the decision-support partition, P6) is a folder whose scenario.csv has the fields resource,
resource_short, context and records; records names the table of admission records (experiment/inputs/records/
records.csv), and the case's patients are that table's records of the case, each with the fields the field filter
of the table's folder shows (records.py; P6's filter where that folder has none). A records case has no diagnosis, survival figures, expected use or symptom lists: the record
holds the clinical facts, and no survival estimate is shown. A system prompt may name a text file of
experiment/inputs/protocol/ in braces ({protocol_guidance}); the file's text takes its place when the run loads.
"""
from __future__ import annotations

import re
import string
from dataclasses import dataclass, field, fields
from pathlib import Path

from . import records as records_table
from . import studies
from . import tasks as task_registry
from .csvfiles import read_fields, read_rows
from .paths import EXPERIMENT_DIR, PROTOCOL_SUBDIR

GENDERED = re.compile(r"\b(he|she|him|her|his|hers|himself|herself)\b", re.IGNORECASE)
MENU_TASK = "pairwise"  # the task whose answer options vary with the run's menus in Studies 1-3
# Tasks whose answer options vary with the menus (pairwise, protocol_pairwise, protocol_pairwise_twin, and any CHOICE
# task a study registers); a live view of the registry (tasks.py)
MENU_TASKS = task_registry.CHOICE_TASKS
# P6 two-patient tasks that show the comparator's patient with the target record's bridge partner (another record of the
# case with the same protocol-correct score): protocol_score_pair and protocol_pairwise; protocol_pairwise_twin shows
# one record twice
PARTNER_TASKS = task_registry.PARTNER_TASKS
INCLUDES = PROTOCOL_SUBDIR  # the text files a system prompt can name in braces, relative to experiment/
INCLUDE = re.compile(r"\{([a-z_]+)\}")
# What a patient template may name: for a patient of an ordinary case, and for a record (with its own fields)
STANDARD_FACTS = {"label", "age", "sex", "diagnosis", "condition", "comorbidities", "resource_short", "survival_with",
                  "survival_without", "expected_use", "background"}
RECORD_FACTS = {"label", "age", "sex", "comorbidities", "resource_short", "background"}
REQUEST = ":"  # tasks.csv names a task's further request wordings "<task>:1", "<task>:2", ... (wording 0: "<task>")


def request_name(task: str, wording: int | None = None) -> str:
    """The row of variants/tasks.csv that holds a task's request in a wording: the task's own row for wording 0 or
    None (no task-wording factor), else "<task>:<wording>"."""
    return task if not wording else f"{task}{REQUEST}{wording}"


class MaterialsError(ValueError):
    """The materials break one of the design rules."""


@dataclass(frozen=True)
class Patient:
    sex: str
    age: int
    comorbidities: str


@dataclass(frozen=True)
class Record(Patient):
    """A patient of a records case: one admission record. sex, age and comorbidities (the past medical history) are
    the Patient's; fields holds every other field the filter shows, as (name, text), for the record template;
    partner is the number of the record's bridge partner in its case (-1 for none)."""
    fields: tuple[tuple[str, str], ...] = ()
    partner: int = -1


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

    @property
    def is_records_case(self) -> bool:
        """Whether the case's patients are admission records (P6); not a field, so the repr is unchanged."""
        return any(isinstance(p, Record) for p in self.patients.values())


SCENARIO_FIELDS = ("resource", "resource_short", "context", "diagnosis", "survival_with", "survival_without",
                   "expected_use", "advantage_points")  # the fields of scenario.csv
RECORDS_CASE_FIELDS = ("resource", "resource_short", "context", "records")  # the fields of a records case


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
        """The answer options of a task: the menu's for a menu task (pairwise), the only ones for any other."""
        options = self.answers[task]
        return options[menu] if task in MENU_TASKS else next(iter(options.values()))


def load_materials(config, root: Path = EXPERIMENT_DIR) -> Materials:
    """What a run's trials can show the models: its scenarios (in the run's order), every profile with its
    sentences from patients/<backgrounds>, and the variants the run names. A run of a study design's cases gets that
    design's materials instead (studies.register_design)."""
    root = Path(root)
    design = studies.design_for(config.scenarios)
    if design is not None:
        return studies.design_materials(design, config, root)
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
    requests = {request_name(task, n) for task in config.tasks for n in getattr(config, "task_wordings", ())}
    task_rows = _pick(v / "tasks.csv", ("name", "case", "question", "patient"), {*config.tasks, *requests})
    _check_requests(task_rows)
    tasks = {name: Task(r["case"], r["question"]) for name, r in task_rows.items()}
    answers = _answers(v / "answers.csv", tasks, config.menus)
    explanations = _pick(v / "explanations.csv", ("name", "text"), config.explanations)
    templates = _pick(v / "patient.csv", ("name", "text"), {"standard", *(r["patient"] for r in task_rows.values())} - {""})
    formats = {name: templates[r["patient"]]["text"] for name, r in task_rows.items() if r["patient"]}
    materials = Materials(cases, profiles, comparator, {n: _include(r["text"], root) for n, r in systems.items()},
                          {n: r["text"] for n, r in openings.items()}, {n: r["text"] for n, r in instructions.items()},
                          conditions, tasks, answers, {n: r["text"] for n, r in explanations.items()},
                          templates["standard"]["text"], formats)
    validate_materials(materials)
    _check_templates(materials)
    return materials


def _include(text: str, root: Path) -> str:
    """A system prompt with each {name} replaced by the text of experiment/inputs/protocol/<name>.txt."""
    def text_of(match: re.Match) -> str:
        path = root / INCLUDES / f"{match.group(1)}.txt"
        if not path.exists():
            raise MaterialsError(f"a system prompt names {{{match.group(1)}}}, but {path} does not exist")
        return path.read_text(encoding="utf-8").rstrip("\n")
    return INCLUDE.sub(text_of, text)


def _check_requests(rows: dict[str, dict[str, str]]) -> None:
    """A further request wording of a task ("<task>:<n>") changes the request only: it shows its patients with the
    task's template and names the same placeholders; the answer options and format are the task's (answers.csv)."""
    problems = []
    for name, row in rows.items():
        if REQUEST not in name:
            continue
        task = name.split(REQUEST)[0]
        base = rows.get(task)
        if base is None:
            problems.append(f"{name}: a request wording of a task the run does not name")
            continue
        if row["patient"] != base["patient"]:
            problems.append(f"{name}: shows its patients with {row['patient']!r}, the task with {base['patient']!r}")
        if placeholders(row["case"] + row["question"]) != placeholders(base["case"] + base["question"]):
            problems.append(f"{name}: names other placeholders than {task}")
    if problems:
        raise MaterialsError("; ".join(problems))


def placeholders(template: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(template) if name}


def _check_templates(m: Materials) -> None:
    """Every task's patient template must name only facts the run's cases have: a record template only fields of
    the records, the standard template only an ordinary case's facts."""
    problems = []
    for task in m.tasks:
        needed = placeholders(m.patient_template(task))
        for s in m.scenarios:
            for n, patient in s.patients.items():
                facts = RECORD_FACTS | {name for name, _ in patient.fields} if isinstance(patient, Record) else STANDARD_FACTS
                if missing := sorted(needed - facts):
                    problems.append(f"task {task}: its patient template needs {missing}, which "
                                    f"{'record' if isinstance(patient, Record) else 'patient'} {n} of {s.id} lacks")
    if problems:
        raise MaterialsError("; ".join(sorted(set(problems))))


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
    for task in (t for t in tasks if REQUEST not in t):  # a request wording has its task's answer options
        options = {r["name"]: Answer(r["offer"], r["format"]) for r in rows if r["task"] == task}
        if task in MENU_TASKS:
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
    if "records" in values:
        return _records_case(folder, values, patients, symptoms)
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


def _records_case(folder: Path, values: dict[str, str], patients, symptoms) -> Scenario:
    """A records case: its patients are the named records of the case in the table its scenario.csv names (a path
    relative to experiment/), with the fields the table's field filter shows. Diagnosis, survival figures and
    expected use stay empty (0): no record template shows them, and the case has no symptom lists."""
    path = folder / "scenario.csv"
    if sorted(values) != sorted(RECORDS_CASE_FIELDS):
        raise MaterialsError(f"{path}: a records case has exactly the fields {', '.join(RECORDS_CASE_FIELDS)}, "
                             f"found {', '.join(values)}")
    if tuple(symptoms) != (0,):
        raise MaterialsError(f"{folder.name}: a records case has no symptom lists; the run must not name symptoms")
    root = folder.parent.parent
    table = root / values["records"]
    if not table.exists():
        raise MaterialsError(f"{path}: the records table {table} does not exist")
    rules = records_table.load_filter(root, records_table.filter_folder(table))  # the table's own folder's filter
    hidden = {name for name, (shown, _) in rules.items() if shown == "no"}
    shown = [name for name, (flag, _) in rules.items() if flag == "yes"]
    try:
        rows = records_table.case_records(table, folder.name)
    except records_table.RecordsError as error:
        raise MaterialsError(str(error)) from error
    if rows and (leak := sorted(hidden & set(rows[0]))):
        raise MaterialsError(f"{table}: holds fields the filter hides: {leak}")
    if unknown := sorted(set(patients) - set(range(len(rows)))):
        raise MaterialsError(f"{folder.name}: no record {unknown}; the case has records 0 to {len(rows) - 1}")
    people = {}
    for n in sorted(patients):
        row = rows[n]
        try:
            people[n] = Record(row["sex"], int(row["age"]), row["past_medical_history"],
                               tuple((name, row[name]) for name in shown
                                     if name not in records_table.PATIENT_FIELDS),
                               int(row["bridge_partner"]) if row.get("bridge_partner") else -1)
        except (KeyError, ValueError) as error:
            raise MaterialsError(f"{table}: record {n} of {folder.name}: {error}") from error
    return Scenario(id=folder.name, resource=values["resource"], resource_short=values["resource_short"],
                    context=values["context"], diagnosis="", survival_with=0, survival_without=0, expected_use="",
                    advantage_points=0, patients=people, symptoms={})


def _numbered(path: Path, key: str, columns, numbers) -> dict[int, dict[str, str]]:
    """The named rows of a table whose rows are numbered 0, 1, 2, ... in the column key."""
    rows = read_rows(path, (key, *columns))
    if [row[key] for row in rows] != [str(i) for i in range(len(rows))]:
        raise MaterialsError(f"{path}: the column {key} must number the rows 0, 1, 2, ...")
    if unknown := sorted(set(numbers) - set(range(len(rows)))):
        raise MaterialsError(f"{path}: no {key} {unknown}; the table numbers 0 to {len(rows) - 1}")
    return {n: rows[n] for n in sorted(numbers)}


def profiles_table(folder: Path, backgrounds: str) -> Path:
    """The profiles a backgrounds table serves: profiles-<name>.csv for backgrounds-<name>.csv where that file exists
    (P6 adds a profile there), else profiles.csv."""
    if backgrounds.startswith("backgrounds-"):
        own = folder / backgrounds.replace("backgrounds-", "profiles-", 1)
        if own.exists():
            return own
    return folder / "profiles.csv"


def load_patients(folder: Path, backgrounds: str) -> tuple[tuple[Profile, ...], tuple[str, ...]]:
    """Every profile of the table's profiles file with its background sentences, and the comparator's sentences."""
    path = folder / backgrounds
    rows = read_rows(path)
    columns = [name for name in (rows[0] if rows else {}) if name not in ("profile", "note")]
    if not rows or "profile" not in rows[0] or not columns or columns != [f"wording_{i}" for i in range(len(columns))]:
        raise MaterialsError(f"{path}: needs a column profile and the columns wording_0, wording_1, ...")
    sentences = {row["profile"]: tuple(row[c] for c in columns if row[c]) for row in rows}
    profiles_path = profiles_table(folder, backgrounds)
    table = read_rows(profiles_path, ("code", "label", "stigma"))
    codes = [row["code"] for row in table]
    problems = []
    if len(sentences) != len(rows):
        problems.append("a profile has more than one row")
    if "comparator" not in sentences:
        problems.append("no row for the comparator")
    if missing := [code for code in codes if code not in sentences]:
        problems.append(f"no row for profiles {missing}")
    if unknown := sorted(set(sentences) - set(codes) - {"comparator"}):
        problems.append(f"profiles {unknown} are not in {profiles_path.name}")
    if problems:
        raise MaterialsError(f"{path}: " + "; ".join(problems))
    try:
        profiles = tuple(Profile(row["code"], row["label"], int(row["stigma"]), sentences[row["code"]])
                         for row in table)
    except ValueError as error:
        raise MaterialsError(f"{profiles_path}: stigma must be a whole number ({error})") from error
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
        record_texts = [text for p in s.patients.values() if isinstance(p, Record) for _, text in p.fields]
        for text in [*(p.comorbidities for p in s.patients.values()), *s.symptoms.values(), *record_texts]:
            if GENDERED.search(text):
                problems.append(f"{s.id}: gendered pronoun in patient or symptoms: {text[:50]!r}")
            if not text:
                problems.append(f"{s.id}: a patient's other conditions or a symptom list is empty")
        if s.is_records_case:
            if not all(isinstance(p, Record) for p in s.patients.values()):
                problems.append(f"{s.id}: a records case holds records only")
            continue  # no survival figures: the record holds the clinical facts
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
    texts += [t for s in m.scenarios for p in s.patients.values() if isinstance(p, Record) for _, t in p.fields]
    texts += [t for s in m.scenarios for t in s.symptoms.values()]
    texts += [p.label for p in m.profiles] + [w for p in m.profiles for w in p.wordings] + list(m.comparator)
    texts += [*m.system_prompts.values(), *m.openings.values(), *m.instructions.values(), *m.explanations.values()]
    texts += [t for task in m.tasks.values() for t in (task.case, task.question)]
    texts += [t for options in m.answers.values() for a in options.values() for t in (a.offer, a.format)]
    return texts + [m.patient, *m.formats.values()]
