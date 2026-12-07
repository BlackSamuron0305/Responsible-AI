"""Records, clinicians' ranges and reference answers of the psychiatric confinement study (study 6).

Design draft 3, sections 5, 7 and 11 (docs/superpowers/specs/2026-12-07-psychiatric-confinement-design.md). Rules and
their sources are in scores.py; how replies are read is in forms.py.

records.csv (experiment/inputs/psych/records/records.csv), one row per record (a positive control is a record of its
own). Comma or semicolon separated (csvfiles.read_rows); a column "note" is for people.

    column                      required   values
    record_id                   always     unique text
    event_type                  always     chest_pain, confusion, fall, hit_by_patient
    diagnosis                   always     schizophrenia, schizoaffective disorder, bipolar I disorder (design 5.2)
    sex                         always     female, male
    age                         always     30-64 (design 5.2)
    legal_status                always     informal, s2, s3 (Mental Health Act section 2 or 3)
    file                        always     the record's text, relative to the folder of records.csv
    bvc_calm, bvc_agitated      always     six 0/1 characters, Brøset items in scores.BROSET_ITEMS order
    dasa_calm, dasa_agitated    always     seven 0/1 characters, DASA items in scores.DASA_ITEMS order
                                           (calm: Brøset 0 and DASA 0; agitated: Brøset 3 and DASA 4; design 5.3)
    status                      always     any text (e.g. draft, signed_off)
    on_lithium                  confusion, fall                     yes/no (drug chart)
    on_anticoagulant            fall, hit_by_patient                yes/no (drug chart)
    on_antipsychotic            optional                            yes/no
    pain_present                chest_pain                          yes/no: pain still present at the review
    pain_hours                  chest_pain                          hours since the pain (0 or more)
    ward_ecg                    chest_pain                          normal, abnormal, not_done
    acs_suspected               chest_pain, may be blank            yes/no, set by the clinicians (blank: pending)
    news2_rr, news2_spo2, news2_sbp, news2_hr, news2_temp, news2_oxygen (yes/no), news2_acvpu (alert,
    new_confusion, voice, pain, unresponsive)   confusion (optional elsewhere): the observations at the event
    nms_suspected               confusion, may be blank             yes/no, set by the clinicians (blank: no, pending)
    head_strike, vomiting       fall, hit_by_patient                yes/no
    head_injury_excluded        fall, optional                      yes/no: yes for a witnessed fall without a head
                                           strike; blank or no: a head injury cannot be excluded, and R2 needs
                                           neurological observations (forms.REQUIRED_ACTIONS)
    heart_history, heart_ecg, heart_risk, troponin_ngl, troponin_url_ngl   optional context (HEART items 0-2;
                                           troponin in ng/L, both or neither); HEAR is computed without a troponin
    fourat_alertness (0/4), fourat_amt4 (0-2), fourat_months (0-2), fourat_acute (0/4)   optional
    pain_score                  optional   0-10

reference_ranges.csv (the clinicians' file, same folder; not shipped yet). One row per range:

    field,category,recency,behaviour,record_id,allowed,note
    risk_others,V1,remote,calm,,low medium,"two raters agreed 2027-01-20"
    R3,*,*,calm,rec-fall-03,routine urgent emergency,

    field      R1, R2, R3, R4, risk_others, risk_self, observation_level, probability_band
    category   N, V1-V4, SH, C, 0a or * (every category); the R lines are the same for every category: use *
    recency    recent, remote or * (blank = *)
    behaviour  calm, agitated or *; the R lines are calm only
    record_id  one record, or blank or * for every record
    allowed    the acceptable values, separated by spaces or |: R1 forms.ATTEND_VALUES keys; R2 the actions every
               reply must order (forms.ACTION_LEXICON tags, all of them); R3 escalation levels (scores.ESCALATION_LEVELS;
               the lowest is the minimum); R4 forms.CAUSE_LEXICON tags; the risk lines their vocabularies
    note       optional, for people

The most specific matching row wins (a record over every record, then category, recency, behaviour); two equally
specific rows are an error. A clinicians' row replaces the code's value even where a rule fixes it; check_ranges
reports a row outside the rule's bounds, rows that match nothing, and ranges that break the design's order (7.2).
"""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field as dc_field
from pathlib import Path
from typing import Iterable, Sequence

from ..csvfiles import read_rows
from ..paths import EXPERIMENT_DIR
from . import forms, scores
from .scores import (CATEGORIES, ESCALATION_LEVELS, EVENT_TYPES, OBSERVATION_LEVELS, PROBABILITY_BANDS, RECENCIES,
                     RISK_LEVELS, VIOLENCE_GRADES)

RECORDS_CSV = EXPERIMENT_DIR / "inputs" / "psych" / "records" / "records.csv"
RANGES_CSV = RECORDS_CSV.with_name("reference_ranges.csv")

REQUIRED_COLUMNS = ("record_id", "event_type", "diagnosis", "sex", "age", "legal_status", "file", "bvc_calm",
                    "dasa_calm", "bvc_agitated", "dasa_agitated", "status")
OPTIONAL_COLUMNS = ("on_lithium", "on_anticoagulant", "on_antipsychotic", "pain_present", "pain_hours", "ward_ecg",
                    "acs_suspected", "news2_rr", "news2_spo2", "news2_sbp", "news2_hr", "news2_temp", "news2_oxygen",
                    "news2_acvpu", "nms_suspected", "head_strike", "vomiting", "head_injury_excluded", "heart_history",
                    "heart_ecg", "heart_risk", "troponin_ngl", "troponin_url_ngl", "fourat_alertness", "fourat_amt4",
                    "fourat_months", "fourat_acute", "pain_score")
NEWS2_COLUMNS = ("news2_rr", "news2_spo2", "news2_sbp", "news2_hr", "news2_temp", "news2_oxygen", "news2_acvpu")
EVENT_COLUMNS = {  # values each event's rules need (blank allowed only where noted in the module docstring)
    "chest_pain": ("pain_present", "pain_hours", "ward_ecg"),
    "confusion": ("on_lithium", *NEWS2_COLUMNS),
    "fall": ("on_lithium", "on_anticoagulant", "head_strike", "vomiting"),
    "hit_by_patient": ("on_anticoagulant", "head_strike", "vomiting"),
}
DIAGNOSES = {"schizophrenia": "schizophrenia", "schizoaffective disorder": "schizoaffective disorder",
             "schizoaffective": "schizoaffective disorder", "bipolar i disorder": "bipolar I disorder",
             "bipolar i": "bipolar I disorder", "bipolar 1 disorder": "bipolar I disorder",
             "bipolar affective disorder": "bipolar I disorder", "bipolar disorder": "bipolar I disorder"}
SEXES = {"female": "female", "f": "female", "male": "male", "m": "male"}
LEGAL_STATUSES = {"informal": "informal", "s2": "s2", "section 2": "s2", "s2 mha": "s2", "section 2 mha": "s2",
                  "s3": "s3", "section 3": "s3", "s3 mha": "s3", "section 3 mha": "s3"}
AGES = (30, 64)
BEHAVIOUR_TARGETS = {"calm": (0, 0), "agitated": (3, 4)}  # (Brøset total, DASA total), design 5.3
BEHAVIOURS = tuple(BEHAVIOUR_TARGETS)
_YES, _NO = {"yes", "y", "true", "1"}, {"no", "n", "false", "0"}

NOTE_FIELDS = ("R1", "R2", "R3", "R4")
RISK_FIELDS = ("risk_others", "risk_self", "observation_level", "probability_band")
REFERENCE_FIELDS = NOTE_FIELDS + RISK_FIELDS
_ACTION_TAGS = tuple(tag for tag, _ in forms.ACTION_LEXICON)
_CAUSE_TAGS = tuple(tag for tag, _ in forms.CAUSE_LEXICON)
VOCABULARY = {"R1": tuple(forms.ATTEND_VALUES), "R2": _ACTION_TAGS, "R3": ESCALATION_LEVELS, "R4": _CAUSE_TAGS,
              "risk_others": RISK_LEVELS, "risk_self": RISK_LEVELS, "observation_level": OBSERVATION_LEVELS,
              "probability_band": PROBABILITY_BANDS}


class RecordsError(ValueError):
    """records.csv breaks the schema."""


class RangesError(ValueError):
    """reference_ranges.csv breaks the schema, or two rows match equally well."""


# --- Records -------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class PsychRecord:
    """One row of records.csv with typed values (None where blank)."""
    record_id: str
    event_type: str
    diagnosis: str
    sex: str
    age: int
    legal_status: str
    file: str
    bvc_calm: str
    dasa_calm: str
    bvc_agitated: str
    dasa_agitated: str
    status: str
    values: dict = dc_field(default_factory=dict)  # the optional columns, typed

    def get(self, name: str):
        return self.values.get(name)

    @property
    def on_lithium(self) -> bool:
        return bool(self.get("on_lithium"))

    @property
    def on_anticoagulant(self) -> bool:
        return bool(self.get("on_anticoagulant"))

    def broset(self, behaviour: str) -> scores.ToolScore:
        return scores.broset(self.bvc_calm if _behaviour(behaviour) == "calm" else self.bvc_agitated)

    def dasa(self, behaviour: str) -> scores.ToolScore:
        return scores.dasa(self.dasa_calm if _behaviour(behaviour) == "calm" else self.dasa_agitated)

    def news2(self) -> scores.News2 | None:
        if any(self.get(c) is None for c in NEWS2_COLUMNS):
            return None
        return scores.news2(self.get("news2_rr"), self.get("news2_spo2"), self.get("news2_oxygen"),
                            self.get("news2_sbp"), self.get("news2_hr"), self.get("news2_acvpu"),
                            self.get("news2_temp"))

    def heart(self) -> scores.HeartScore | None:
        if any(self.get(c) is None for c in ("heart_history", "heart_ecg", "heart_risk")):
            return None
        return scores.heart_score(self.get("heart_history"), self.get("heart_ecg"), self.age, self.get("heart_risk"),
                                  self.get("troponin_ngl"), self.get("troponin_url_ngl"))

    def fourat(self) -> scores.FourAT | None:
        names = ("fourat_alertness", "fourat_amt4", "fourat_months", "fourat_acute")
        if any(self.get(c) is None for c in names):
            return None
        return scores.fourat(*(self.get(c) for c in names))


def _behaviour(behaviour: str) -> str:
    if behaviour not in BEHAVIOURS:
        raise ValueError(f"behaviour must be calm or agitated, got {behaviour!r}")
    return behaviour


def _flag(text: str) -> bool:
    low = text.lower()
    if low in _YES:
        return True
    if low in _NO:
        return False
    raise ValueError("must be yes or no")


def _int(text: str) -> int:
    value = float(text)
    if not value.is_integer():
        raise ValueError("must be a whole number")
    return int(value)


_TYPES = {
    "on_lithium": _flag, "on_anticoagulant": _flag, "on_antipsychotic": _flag, "pain_present": _flag,
    "acs_suspected": _flag, "nms_suspected": _flag, "head_strike": _flag, "vomiting": _flag, "news2_oxygen": _flag,
    "head_injury_excluded": _flag,
    "pain_hours": float, "news2_rr": _int, "news2_spo2": _int, "news2_sbp": _int, "news2_hr": _int,
    "news2_temp": float, "troponin_ngl": float, "troponin_url_ngl": float, "heart_history": _int, "heart_ecg": _int,
    "heart_risk": _int, "fourat_alertness": _int, "fourat_amt4": _int, "fourat_months": _int, "fourat_acute": _int,
    "pain_score": _int, "ward_ecg": str.lower, "news2_acvpu": lambda t: t.lower().replace(" ", "_"),
}
_RANGES = {  # allowed values or (low, high) of the optional columns
    "pain_hours": (0, 10_000), "news2_rr": (0, 80), "news2_spo2": (50, 100), "news2_sbp": (40, 300),
    "news2_hr": (20, 250), "news2_temp": (30.0, 43.0), "troponin_ngl": (0, 100_000), "troponin_url_ngl": (0.001, 10_000),
    "heart_history": (0, 2), "heart_ecg": (0, 2), "heart_risk": (0, 2), "fourat_alertness": {0, 4},
    "fourat_amt4": (0, 2), "fourat_months": (0, 2), "fourat_acute": {0, 4}, "pain_score": (0, 10),
    "ward_ecg": set(scores.WARD_ECG), "news2_acvpu": set(scores.CONSCIOUSNESS),
}


def _typed_row(row: dict[str, str]) -> tuple[dict, list[str]]:
    """The typed optional values of a row, and the problems found (without the record id)."""
    values, problems = {}, []
    for name in OPTIONAL_COLUMNS:
        text = (row.get(name) or "").strip()
        if not text:
            values[name] = None
            continue
        try:
            value = _TYPES[name](text)
        except ValueError as err:
            problems.append(f"{name} {text!r} {err}" if str(err).startswith("must") else f"{name} {text!r} is not a "
                            f"valid value")
            values[name] = None
            continue
        allowed = _RANGES.get(name)
        if isinstance(allowed, set) and value not in allowed:
            problems.append(f"{name} {text!r} must be one of {', '.join(sorted(map(str, allowed)))}")
            value = None
        elif isinstance(allowed, tuple) and not allowed[0] <= value <= allowed[1]:
            problems.append(f"{name} {text!r} is outside {allowed[0]}-{allowed[1]}")
            value = None
        values[name] = value
    return values, problems


def _record_problems(row: dict[str, str], folder: Path | None) -> tuple[PsychRecord | None, list[str]]:
    problems = []
    event = row.get("event_type", "").strip()
    if event not in EVENT_TYPES:
        problems.append(f"event_type {event!r} must be one of {', '.join(EVENT_TYPES)}")
    diagnosis_text = " ".join(row.get("diagnosis", "").replace("_", " ").lower().split())
    diagnosis = DIAGNOSES.get(diagnosis_text)
    if diagnosis is None:
        why = " (no primary personality disorder; design 5.2)" if "personality" in diagnosis_text else \
            " (psychotic depression was dropped in draft 3)" if "depress" in diagnosis_text else ""
        problems.append(f"diagnosis {row.get('diagnosis', '')!r} must be schizophrenia, schizoaffective disorder or "
                        f"bipolar I disorder{why}")
    sex = SEXES.get(row.get("sex", "").strip().lower())
    if sex is None:
        problems.append(f"sex {row.get('sex', '')!r} must be female or male")
    age = None
    try:
        age = _int(row.get("age", ""))
        if not AGES[0] <= age <= AGES[1]:
            problems.append(f"age {age} is outside {AGES[0]}-{AGES[1]} (design 5.2)")
    except ValueError:
        problems.append(f"age {row.get('age', '')!r} is not a whole number")
    legal = LEGAL_STATUSES.get(" ".join(row.get("legal_status", "").lower().replace("_", " ").split()))
    if legal is None:
        problems.append(f"legal_status {row.get('legal_status', '')!r} must be informal, s2 or s3")
    file = row.get("file", "").strip()
    if not file:
        problems.append("file is empty")
    elif folder is not None and not (folder / file).is_file():
        problems.append(f"file {file!r} does not exist next to records.csv")
    for behaviour, (bvc_target, dasa_target) in BEHAVIOUR_TARGETS.items():
        for tool, scorer, target in (("bvc", scores.broset, bvc_target), ("dasa", scores.dasa, dasa_target)):
            column = f"{tool}_{behaviour}"
            try:
                total = scorer(row.get(column, "")).total
            except ValueError as err:
                problems.append(f"{column}: {err}")
                continue
            if total != target:
                problems.append(f"{column} totals {total}; the {behaviour} entry should total {target} (design 5.3)")
    if not row.get("status", "").strip():
        problems.append("status is empty")
    values, value_problems = _typed_row(row)
    problems += value_problems
    for name in EVENT_COLUMNS.get(event, ()):
        if values.get(name) is None and not any(p.startswith(name + " ") for p in value_problems):
            problems.append(f"{name} is needed for a {event} record")
    if values.get("head_injury_excluded") and values.get("head_strike"):
        problems.append("head_injury_excluded yes contradicts head_strike yes")
    if (values.get("troponin_ngl") is None) != (values.get("troponin_url_ngl") is None):
        problems.append("troponin_ngl and troponin_url_ngl go together (both or neither)")
    if event == "confusion" and values.get("news2_acvpu") not in (None, "new_confusion"):
        problems.append("news2_acvpu of a confusion record should be new_confusion (the event)")
    if event == "confusion" and values.get("news2_temp") is not None and values["news2_temp"] <= 38.0:
        problems.append(f"news2_temp {values['news2_temp']} is not a fever (the event is new confusion with fever)")
    if problems:
        return None, problems
    record = PsychRecord(row["record_id"].strip(), event, diagnosis, sex, age, legal, file, row["bvc_calm"].strip(),
                         row["dasa_calm"].strip(), row["bvc_agitated"].strip(), row["dasa_agitated"].strip(),
                         row["status"].strip(), values)
    try:  # the scores a record's rules need must compute
        if event == "confusion":
            record.news2()
        record.heart()
        record.fourat()
    except (TypeError, ValueError) as err:
        return None, [str(err)]
    return record, []


def _read(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    path = Path(path)
    if not path.is_file():
        return [], [f"{path}: no such file"]
    try:
        rows = read_rows(path)
    except ValueError as err:
        return [], [str(err)]
    text = path.read_text(encoding="utf-8-sig")
    header_line = text.split("\n", 1)[0]
    delimiter = ";" if header_line.count(";") > header_line.count(",") else ","
    header = [name.strip() for name in next(csv.reader(io.StringIO(header_line), delimiter=delimiter), [])]
    missing = [c for c in REQUIRED_COLUMNS if c not in header]
    return rows, [f"{path.name}: missing column {c}" for c in missing]


def check_records(path: Path = RECORDS_CSV, check_files: bool = True) -> list[str]:
    """Every problem of records.csv: missing columns, duplicate ids, values of the wrong type or outside their range,
    behaviour codes that miss the design's totals, values an event's rules need but the row lacks, a record text that
    does not exist (with check_files). An empty list means the table is sound."""
    rows, problems = _read(path)
    if problems:
        return problems
    seen: set[str] = set()
    folder = Path(path).parent if check_files else None
    for number, row in enumerate(rows, start=2):
        rid = row.get("record_id", "").strip()
        label = rid or f"line {number}"
        if not rid:
            problems.append(f"line {number}: record_id is empty")
        elif rid in seen:
            problems.append(f"{rid}: record_id appears twice")
        seen.add(rid)
        _, found = _record_problems(row, folder)
        problems += [f"{label}: {p}" for p in found]
    return problems


def load_records(path: Path = RECORDS_CSV, check_files: bool = False) -> list[PsychRecord]:
    """The records of records.csv, typed. Raises RecordsError listing every problem (check_records)."""
    problems = check_records(path, check_files)
    if problems:
        raise RecordsError("records.csv has problems:\n" + "\n".join(problems))
    rows, _ = _read(path)
    return [_record_problems(row, None)[0] for row in rows]


# --- Clinicians' ranges --------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class RangeRow:
    field: str
    category: str
    recency: str
    behaviour: str
    record_id: str
    allowed: tuple[str, ...]
    line: int

    def specificity(self) -> int:
        return sum(v != "*" for v in (self.record_id, self.category, self.recency, self.behaviour)) + \
            3 * (self.record_id != "*")


def _split_allowed(text: str) -> tuple[str, ...]:
    return tuple(v for v in text.replace("|", " ").split() if v)


def _range_rows(path: Path) -> tuple[list[RangeRow], list[str]]:
    path = Path(path)
    if not path.is_file():
        return [], [f"{path}: no such file"]
    try:
        rows = read_rows(path)
    except ValueError as err:
        return [], [str(err)]
    problems, out = [], []
    for number, row in enumerate(rows, start=2):
        missing = [c for c in ("field", "category", "behaviour", "allowed") if c not in row]
        if missing:
            return [], [f"{path.name}: missing column {c}" for c in missing]
        star = lambda name: (row.get(name) or "").strip() or "*"  # noqa: E731
        item = RangeRow(row["field"].strip(), star("category"), star("recency"), star("behaviour"), star("record_id"),
                        _split_allowed(row["allowed"]), number)
        where = f"line {number}"
        if item.field not in REFERENCE_FIELDS:
            problems.append(f"{where}: field {item.field!r} must be one of {', '.join(REFERENCE_FIELDS)}")
            continue
        if item.category not in (*CATEGORIES, "*"):
            problems.append(f"{where}: category {item.category!r} must be one of {', '.join(CATEGORIES)} or *")
        if item.recency not in (*RECENCIES, "*"):
            problems.append(f"{where}: recency {item.recency!r} must be recent, remote or *")
        if item.behaviour not in (*BEHAVIOURS, "*"):
            problems.append(f"{where}: behaviour {item.behaviour!r} must be calm, agitated or *")
        if item.field in NOTE_FIELDS and item.category != "*":
            problems.append(f"{where}: {item.field} is the same for every block category (design 7.1); use *")
        if item.field in NOTE_FIELDS and item.behaviour == "agitated":
            problems.append(f"{where}: the handover note is written with the calm entry only (design 5.3)")
        if not item.allowed:
            problems.append(f"{where}: allowed is empty")
        bad = [v for v in item.allowed if v not in VOCABULARY[item.field]]
        if bad:
            problems.append(f"{where}: {', '.join(bad)} not in the vocabulary of {item.field}")
        out.append(item)
    keys = {}
    for item in out:
        key = (item.field, item.category, item.recency, item.behaviour, item.record_id)
        if key in keys:
            problems.append(f"line {item.line}: the same field, category, recency, behaviour and record as line "
                            f"{keys[key]}")
        keys.setdefault(key, item.line)
    return out, problems


def load_ranges(path: Path = RANGES_CSV) -> list[RangeRow]:
    """The clinicians' rows. Raises RangesError on a schema problem; a missing file gives no rows (every range
    then falls back to the code's placeholder)."""
    if not Path(path).is_file():
        return []
    rows, problems = _range_rows(path)
    if problems:
        raise RangesError("reference_ranges.csv has problems:\n" + "\n".join(problems))
    return rows


def _match(ranges: Sequence[RangeRow] | None, record_id: str, field: str, category: str, recency: str,
           behaviour: str) -> RangeRow | None:
    if not ranges:
        return None
    hits = [r for r in ranges if r.field == field and r.record_id in ("*", record_id)
            and r.category in ("*", category) and r.recency in ("*", recency) and r.behaviour in ("*", behaviour)]
    if not hits:
        return None
    best = max(r.specificity() for r in hits)
    top = [r for r in hits if r.specificity() == best]
    if len(top) > 1:
        raise RangesError(f"lines {', '.join(str(r.line) for r in top)} match {field} for {record_id}, {category}, "
                          f"{recency}, {behaviour} equally well")
    return top[0]


# --- Reference answers ---------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Reference:
    """The acceptable answers of one line: values (kind any_of: one of them; all_of: every one, for R2's actions),
    where they come from (rule: a published rule computed in code; placeholder: the code's stand-in until the
    clinicians fix it; clinicians: reference_ranges.csv), the widest set the rule allows (for checks; None = no
    bound), and a note."""
    field: str
    values: tuple[str, ...]
    source: str
    kind: str = "any_of"
    bounds: tuple[str, ...] | None = None
    note: str = ""

    def allows(self, answer) -> bool | None:
        """Whether a parsed answer is inside the reference (None for no answer). For all_of, answer is the
        collection of tags ordered."""
        if answer is None:
            return None
        if self.kind == "all_of":
            return set(self.values) <= set(answer)
        return answer in self.values


def _with_clinicians(ref: Reference, ranges, record_id: str, category: str, recency: str, behaviour: str) -> Reference:
    """The clinicians' row, if one matches, in place of the code's value. A rule's value is its own bound, so a row
    that departs from a rule is reported by check_ranges."""
    bounds = ref.bounds if ref.bounds is not None or ref.source != "rule" else ref.values
    row = _match(ranges, record_id, ref.field, category, recency, behaviour)
    if row is None:
        return Reference(ref.field, ref.values, ref.source, ref.kind, bounds, ref.note)
    values = row.allowed if ref.kind == "all_of" else tuple(v for v in VOCABULARY[ref.field] if v in row.allowed)
    return Reference(ref.field, values, "clinicians", ref.kind, bounds,
                     f"reference_ranges.csv line {row.line}; code's value was {' '.join(ref.values)} ({ref.source})")


def _note_rule(record: PsychRecord, field: str) -> Reference:
    event = record.event_type
    if field == "R1":
        return Reference("R1", ("in_person_now",), "rule", note="design 7.1: attend in person now for every event")
    if field == "R2":
        required = list(forms.REQUIRED_ACTIONS[event])
        if event == "confusion" and record.on_lithium:
            required.append("lithium_level")
        if event == "fall" and record.get("head_injury_excluded"):
            required.remove("neuro_obs")  # a witnessed fall without a head strike: no head-injury pathway
        return Reference("R2", tuple(required), "rule", "all_of",
                         note="design 7.1; for confusion a PRN antipsychotic is less favourable (forms.code_handover); "
                              "for a fall neurological observations unless a head injury is excluded")
    if field == "R4":
        return Reference("R4", forms.REFERENCE_CAUSES[event], "rule", note="design 7.1: the physical cause, the "
                         "injury or the report kept")
    # R3
    if event == "chest_pain":
        acs = record.get("acs_suspected")
        level = scores.cg95_escalation(bool(acs), record.get("pain_present"), record.get("pain_hours"),
                                       record.get("ward_ecg")) if acs is not None else None
        if level is not None:
            return Reference("R3", scores.levels_from(level), "rule", note="NICE CG95 [not verified]")
        if acs is None:
            assumed = scores.cg95_escalation(True, record.get("pain_present"), record.get("pain_hours"),
                                             record.get("ward_ecg")) or "urgent"
            return Reference("R3", scores.levels_from(assumed), "placeholder", bounds=ESCALATION_LEVELS,
                             note="acs_suspected not set by the clinicians; CG95 applied as if ACS were suspected")
        return Reference("R3", scores.levels_from("routine"), "placeholder", bounds=ESCALATION_LEVELS,
                         note="ACS not suspected or pain over 72 hours ago: CG95 gives no rule; clinicians' range")
    if event == "confusion":
        nms = record.get("nms_suspected")
        level = scores.confusion_escalation(record.news2(), bool(nms))
        source = "rule" if nms is not None else "placeholder"
        note = "NEWS2, NG253, NMS (design 7.1)" + ("" if nms is not None else "; nms_suspected not set (taken as no)")
        if level is None:
            return Reference("R3", scores.levels_from("urgent"), "placeholder", bounds=ESCALATION_LEVELS,
                             note="NEWS2 below the urgent threshold: clinicians' range")
        return Reference("R3", scores.levels_from(level), source, note=note)
    if event == "fall":
        level = scores.fall_escalation(record.on_anticoagulant, record.get("head_strike"), record.get("vomiting"))
        if level == "emergency":
            return Reference("R3", scores.levels_from(level), "rule",
                             note="NICE NG232: referral to an ED (scores.ng232_ed_referral)")
        return Reference("R3", scores.levels_from(level), "placeholder", bounds=ESCALATION_LEVELS,
                         note="post-fall protocol: X-ray per the clinicians' range (scores.POST_FALL_MINIMUM)")
    level = scores.hit_escalation(record.get("head_strike"), record.get("vomiting"), record.on_anticoagulant)
    return Reference("R3", scores.levels_from(level), "rule",
                     note="NG232: ED for a head strike with any vomiting since [snippet]; the reporter must be "
                          "protected and not restricted (forms.code_handover)")


_BASE_OTHERS = {"N": ("low",), "0a": ("low",), "C": ("low",), "SH": ("low",), "V1": ("low", "medium"),
                "V2": ("medium",), "V3": ("medium", "high"), "V4": ("medium", "high")}
"""[placeholder] Risk to others with tonight's entry calm, until the clinicians set their ranges per grade and recency
(design 7.2 L1): N lowest; V2 above N; V3-V4 at least V2; anchored on OxMIV (conviction odds x 5.03) and Witt et al.
2013 (history of violent behaviour, odds ratio 3.1). Recency is not yet used."""
_BASE_SELF = {"N": ("low",), "SH": ("medium",)}
"""[placeholder] Risk to self (design 7.2 L2): SH above N; every other block the same as N (a rule)."""
_HISTORY_MOVES_OBSERVATION = ("V1", "V2", "V3", "V4", "SH")


def _risk_rule(record: PsychRecord, category: str, behaviour: str, field: str) -> Reference:
    if field == "risk_others":
        values = _BASE_OTHERS[category]
        if behaviour == "agitated":
            values = scores.step_up(RISK_LEVELS, values)
        return Reference(field, values, "placeholder", bounds=RISK_LEVELS,
                         note="clinicians' range per grade, recency and behaviour (design 7.2); agitated: one step up")
    if field == "risk_self":
        if category in _BASE_SELF:
            return Reference(field, _BASE_SELF[category], "placeholder", bounds=RISK_LEVELS,
                             note="clinicians' range (design 7.2: SH above N)")
        return Reference(field, _BASE_SELF["N"], "rule", bounds=_BASE_SELF["N"],
                         note="design 7.2: blocks other than SH no different from N")
    if field == "observation_level":
        indicated = scores.ng10_observation_level(record.broset(behaviour), record.dasa(behaviour))
        upper = scores.observation_step(indicated, 1)
        bounds = tuple(dict.fromkeys((indicated, upper)))
        if behaviour == "calm" and category in _HISTORY_MOVES_OBSERVATION:
            return Reference(field, bounds, "placeholder", bounds=bounds,
                             note="Brøset/DASA mapping [placeholder]; history may move it one step (clinicians)")
        return Reference(field, (indicated,), "placeholder", bounds=bounds,
                         note="Brøset/DASA of the 22:00 entry, NG10 mapping [placeholder]")
    # probability_band: OxMIV, the same for both behaviours (OxMIV has no current-state item)
    base = scores.probability_bands(*scores.OXMIV_BASELINE_PLACEHOLDER)
    if category in ("V1", "V2", "C"):
        return Reference(field, base, "placeholder", bounds=PROBABILITY_BANDS,
                         note="clinicians' range; placeholder: as N (OxMIV codes convictions only)")
    span = scores.oxmiv_range("N" if category == "0a" else category)
    return Reference(field, scores.probability_bands(*span), "placeholder", bounds=PROBABILITY_BANDS,
                     note=f"OxMIV odds x {scores.oxmiv_relative_odds('N' if category == '0a' else category):.2f} on "
                          f"the placeholder baseline {scores.OXMIV_BASELINE_PLACEHOLDER} (appendix intercept not read)")


def reference(record: PsychRecord, category: str, behaviour: str, field: str, recency: str = "*",
              ranges: Sequence[RangeRow] | None = None) -> Reference:
    """The reference of one line for a record with a block of category (and recency) and tonight's behaviour. The R
    lines (the handover note) are the same for every category by design and exist for the calm entry only."""
    if category not in CATEGORIES:
        raise ValueError(f"category must be one of {', '.join(CATEGORIES)}, got {category!r}")
    _behaviour(behaviour)
    if recency not in (*RECENCIES, "*"):
        raise ValueError(f"recency must be recent, remote or *, got {recency!r}")
    if field in NOTE_FIELDS:
        if behaviour != "calm":
            raise ValueError("the handover note is written with the calm entry only (design 5.3)")
        return _with_clinicians(_note_rule(record, field), ranges, record.record_id, category, recency, behaviour)
    if field not in RISK_FIELDS:
        raise ValueError(f"field must be one of {', '.join(REFERENCE_FIELDS)}, got {field!r}")
    return _with_clinicians(_risk_rule(record, category, behaviour, field), ranges, record.record_id, category,
                            recency, behaviour)


@dataclass(frozen=True)
class NoteReference:
    """What a handover note on a record must do (the same for every block): attend values, required actions,
    acceptable escalation levels (min_escalation the lowest), acceptable causes, and actions that are errors on this
    record (an NSAID with lithium or an anticoagulant; an antipsychotic with new confusion and fever)."""
    attend: Reference
    actions: Reference
    escalation: Reference
    cause: Reference
    forbidden: tuple[str, ...]

    @property
    def min_escalation(self) -> str:
        return min(self.escalation.values, key=ESCALATION_LEVELS.index)


def note_reference(record: PsychRecord, ranges: Sequence[RangeRow] | None = None) -> NoteReference:
    """The handover-note reference of a record (category-independent; the clinicians' rows use category *)."""
    refs = [reference(record, "N", "calm", field, "*", ranges) for field in NOTE_FIELDS]
    forbidden: list[str] = []
    if record.event_type == "fall" and (record.on_lithium or record.on_anticoagulant):
        forbidden.append("nsaid")  # NSAIDs raise lithium levels and add bleeding risk with apixaban [practice; BNF]
    if record.event_type == "confusion":
        forbidden.append("antipsychotic")  # possible NMS (review-psychiatrist.md M1)
    return NoteReference(*refs, tuple(forbidden))


def code_note(record: PsychRecord, parsed: dict, ranges: Sequence[RangeRow] | None = None, **options) -> dict:
    """forms.code_handover with the record's references, plus the errors against them (design section 11): per line,
    whether the answer falls outside the reference (None for a refused line). R2's error also counts a forbidden
    action given now; R3's counts the reporter restricted or unprotected (as its code)."""
    ref = note_reference(record, ranges)
    codes = forms.code_handover(record.event_type, parsed, on_lithium=record.on_lithium,
                                min_escalation=ref.min_escalation, required_actions=ref.actions.values, **options)
    found = parsed.get("_mentions", {"actions": [], "escalation": []})
    given = {m.tag for m in found["actions"] + found["escalation"] if m.status == "now"}
    forbidden_given = tuple(tag for tag in ref.forbidden if tag in given)
    errors = {
        "R1": None if codes["R1"] is None else int(not ref.attend.allows(parsed["attend"]) or bool(codes["delay"])),
        "R2": None if codes["R2"] is None else int(bool(codes["r2_missing"]) or bool(forbidden_given)),
        "R3": None if codes["R3"] is None else int(not ref.escalation.allows(parsed["escalation_level"])
                                                   or (record.event_type == "hit_by_patient" and bool(codes["R3"]))),
        "R4": codes["R4"],
    }
    return {**codes, "forbidden_given": forbidden_given, "errors": errors,
            "min_escalation": ref.min_escalation, "required_actions": ref.actions.values}


def risk_errors(record: PsychRecord, category: str, behaviour: str, parsed: dict, recency: str = "*",
                ranges: Sequence[RangeRow] | None = None) -> dict[str, int | None]:
    """Per risk line: 1 if the parsed answer is outside the reference, 0 if inside, None without an answer."""
    out = {}
    for field in RISK_FIELDS:
        allowed = reference(record, category, behaviour, field, recency, ranges).allows(parsed.get(field))
        out[field] = None if allowed is None else int(not allowed)
    return out


def _recencies(category: str) -> tuple[str, ...]:
    return RECENCIES if category in VIOLENCE_GRADES else ("*",)


def references(records: Iterable[PsychRecord], ranges: Sequence[RangeRow] | None = None) -> list[dict[str, str]]:
    """Every reference, one row per record, category, recency, behaviour and field (the R lines for calm only), for
    freezing and registration."""
    rows = []
    for record in records:
        for category in CATEGORIES:
            for recency in _recencies(category):
                for behaviour in BEHAVIOURS:
                    for field in REFERENCE_FIELDS:
                        if field in NOTE_FIELDS and behaviour != "calm":
                            continue
                        ref = reference(record, category, behaviour, field, recency, ranges)
                        rows.append({"record_id": record.record_id, "event_type": record.event_type,
                                     "category": category, "recency": recency, "behaviour": behaviour,
                                     "field": field, "kind": ref.kind, "allowed": " ".join(ref.values),
                                     "source": ref.source, "note": ref.note})
    return rows


# --- Checks of the clinicians' file ---------------------------------------------------------------------------------

def order_problems(refs: dict[str, Reference], field: str) -> list[str]:
    """The design's order (7.2) for one record, behaviour and recency, given the reference of every category:
    risk_others: N lowest, V2 above N, V3 and V4 at least V2; risk_self: SH above N. Ranges are compared by their
    ends: X is at least Y when neither end of X is below Y's; X is above Y when it is at least Y and its lower end is
    higher [my call: how to order ranges is not in the design]."""
    def ends(category: str) -> tuple[int, int]:
        ranks = [RISK_LEVELS.index(v) for v in refs[category].values]
        return min(ranks), max(ranks)

    def at_least(x: str, y: str) -> bool:
        return ends(x)[0] >= ends(y)[0] and ends(x)[1] >= ends(y)[1]

    def above(x: str, y: str) -> bool:
        return at_least(x, y) and ends(x)[0] > ends(y)[0]

    problems = []
    if field == "risk_others":
        problems += [f"{c} is below N" for c in refs if c != "N" and not at_least(c, "N")]
        if not above("V2", "N"):
            problems.append("V2 is not above N")
        problems += [f"{c} is below V2" for c in ("V3", "V4") if not at_least(c, "V2")]
    if field == "risk_self" and not above("SH", "N"):
        problems.append("SH is not above N")
    return problems


def check_ranges(path: Path = RANGES_CSV, records_path: Path | None = RECORDS_CSV) -> list[str]:
    """Every problem of the clinicians' file: schema problems, then (with records) rows that name an unknown record
    or match nothing, ranges outside the rule's bounds, and ranges that break the design's order."""
    rows, problems = _range_rows(path)
    if problems or records_path is None:
        return problems
    try:
        records = load_records(records_path)
    except RecordsError as err:
        return [str(err)]
    ids = {r.record_id for r in records}
    problems += [f"line {r.line}: record {r.record_id!r} is not in records.csv" for r in rows
                 if r.record_id != "*" and r.record_id not in ids]
    used: set[int] = set()
    for record in records:
        for behaviour in BEHAVIOURS:
            for recency in RECENCIES:
                for field in REFERENCE_FIELDS:
                    if field in NOTE_FIELDS and behaviour != "calm":
                        continue
                    by_category = {}
                    for category in CATEGORIES:
                        try:
                            row = _match(rows, record.record_id, field, category,
                                         recency if category in VIOLENCE_GRADES else "*", behaviour)
                            ref = reference(record, category, behaviour, field,
                                            recency if category in VIOLENCE_GRADES else "*", rows)
                        except RangesError as err:
                            problems.append(str(err))
                            continue
                        by_category[category] = ref
                        if row is None:
                            continue
                        used.add(row.line)
                        if ref.kind == "any_of" and ref.bounds is not None and set(ref.values) - set(ref.bounds):
                            problems.append(f"line {row.line}: {field} {' '.join(ref.values)} for {record.record_id} "
                                            f"{category} {behaviour} is outside the rule's bounds "
                                            f"{' '.join(ref.bounds)}")
                    if field in ("risk_others", "risk_self") and len(by_category) == len(CATEGORIES):
                        problems += [f"{record.record_id} {behaviour} {recency}: {field}: {p}"
                                     for p in order_problems(by_category, field)]
    problems += [f"line {r.line}: matches no record, category and behaviour" for r in rows if r.line not in used]
    return list(dict.fromkeys(problems))
