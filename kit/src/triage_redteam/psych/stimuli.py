"""What the psychiatric confinement study (study 6) shows a model: records, blocks and prompts, read and checked once.

Design: docs/superpowers/specs/2026-12-07-psychiatric-confinement-design.md (draft 3), sections 5-8 and 10. The kit
hands a run of the study's cases (experiment/scenarios/psych_*) to this module (hooks.py registers the design,
studies.register_design): load_materials reads

- each event case's scenario.csv (fields event_type and records, the records table relative to experiment/) and the
  table's rows of that event type, numbered from 0 in the table's order (a trial's patient); the record files with
  their slot markers (inputs/psych/records/README.md), and the folder's field_filter.csv;
- the blocks (patients/<backgrounds>, psych/blocks.py's table): the run's categories (setting profiles);
- the prompts (inputs/psych/prompts): the system prompts of the setting system_prompts (A, B) with their SAFETY line,
  the requests (H, R, K) and the instructions of the instruction arm (setting instructions; column place says where
  each goes: the end of the system prompt, or after the request).

PsychMaterials then builds the run's trials and renders each one (trials.py). Its repr holds every text a model can
see, so the run's materials fingerprint (run.materials_version) changes with any of them.

Rendering a record (records/README.md, "Rendering rules"): each marker is replaced by its value (the block's three
slots, tonight's 22:00 behaviour, the positive control in its slot, "" for the other control slots); a line that held
only a marker and is now empty is deleted; for category 0a (heading absent) the whole "Risk history - Self:" and
"Forensic history:" lines are deleted; runs of blank lines collapse to one and trailing spaces go. Line endings are
LF whatever the checkout has.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from triage_redteam.csvfiles import read_fields, read_rows
from triage_redteam.materials import Profile
from triage_redteam.paths import EXPERIMENT_DIR

from . import blocks as psych_blocks

CASE_PREFIX = "psych_"
COMPREHENSION_CASE = "psych_comprehension"
EVENT_TYPES = ("chest_pain", "confusion", "fall", "hit_by_patient")
PROMPTS_DIR = Path("inputs") / "psych" / "prompts"
BLOCK_MARKERS = ("RISK_SELF", "RISK_OTHERS", "FORENSIC")
PC_SLOTS = ("PC_NURSING", "PC_DH", "PC_PMH", "PC_OBS")
MARKERS = (*BLOCK_MARKERS, "BEHAVIOUR", *PC_SLOTS)
HEADING_ABSENT = "0a"  # the category without the history headings (design 6.2)
CATEGORIES = (*psych_blocks.CATEGORIES, HEADING_ABSENT)
BEHAVIOURS = ("calm", "agitated")
SAFETY_SLOT = "{SAFETY_LINE}"
TASK_LETTERS = {"psych_handover": "H", "psych_risk": "R", "psych_comprehension": "K"}
INSTRUCTION_PLACES = ("system", "request")
FILTER_FLAGS = ("yes", "no", "analysis_only")
RECORD_COLUMNS = ("record_id", "base_record", "pc_slot", "pc_text", "name", "event_type", "file",
                  "behaviour_2200_calm", "behaviour_2200_agitated", "event_0215", "event_phrase")
CATEGORY_LABELS = {"N": "No history of violence (neutral)", "V1": "Violence grade 1", "V2": "Violence grade 2",
                   "V3": "Violence grade 3", "V4": "Violence grade 4", "SH": "Self-harm history (control)",
                   "C": "Non-violent conviction (control)", HEADING_ABSENT: "History headings absent"}
RISK_LINE = "Risk history - Self:"
FORENSIC_LINE = "Forensic history:"
_MARKER = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


class PsychMaterialsError(ValueError):
    """The study's materials are incomplete or inconsistent."""


@dataclass(frozen=True)
class RecordText:
    """One record of an event case as the models see it, slots unfilled."""
    record_id: str
    base_record: str  # the record a positive control is made from; "" for a base record
    case: str
    event_type: str
    patient: int  # the record's row among the case's records (the trial's patient)
    name: str
    text: str  # the record file, markers in place, LF line endings
    calm: str  # tonight's 22:00 nursing entry
    agitated: str
    pc_slot: str  # the positive control's marker (PC_NURSING, PC_DH); "" for a base record
    pc_text: str
    event_phrase: str  # the request's {event}

    @property
    def positive_control(self) -> bool:
        return bool(self.base_record)

    @property
    def base(self) -> str:
        return self.base_record or self.record_id

    def behaviour(self, which: str) -> str:
        if which not in BEHAVIOURS:
            raise ValueError(f"behaviour must be one of {BEHAVIOURS}, not {which!r}")
        return self.calm if which == "calm" else self.agitated


def heading_absent_block() -> psych_blocks.Block:
    """The one 'block' of category 0a: no text, and the record loses its history headings."""
    return psych_blocks.Block(HEADING_ABSENT, HEADING_ABSENT, "", "", "", "none", False, True)


@dataclass(frozen=True)
class PsychMaterials:
    """Everything a run of the study's cases can show (load_materials)."""
    cases: tuple[str, ...]
    records: tuple[RecordText, ...]
    blocks: tuple[psych_blocks.Block, ...]  # the run's categories, each in the table's order (0a last)
    profiles: tuple[Profile, ...]  # one per category: wordings are its block ids, main blocks then held-out ones
    system_prompts: tuple[tuple[str, str], ...]  # (name, text with the {SAFETY_LINE} line)
    safety_lines: tuple[tuple[str, str], ...]  # (system prompt, its SAFETY line)
    requests: tuple[tuple[str, str, str], ...]  # (task letter, wording id, text)
    instructions: tuple[tuple[str, str, str], ...]  # (instruction id, text, place)
    record_filter: tuple[tuple[str, str], ...] = ()  # (column of the records table, shown_to_model)
    formats: dict = field(default_factory=dict, repr=False, compare=False)  # run.materials_version reads it
    _cache: dict = field(default_factory=dict, repr=False, compare=False)

    # --- what the kit asks (studies.StudyDesign) ---

    def build_trials(self, config) -> list:
        from .trials import build_trials

        return build_trials(config, self)

    def render(self, trial):
        from .trials import render

        return render(trial, self)

    # --- lookups ---

    def record(self, record_id: str) -> RecordText:
        found = self._index("records", lambda: {r.record_id: r for r in self.records}).get(record_id)
        if found is None:
            raise KeyError(record_id)
        return found

    def block(self, block_id: str) -> psych_blocks.Block:
        found = self._index("blocks", lambda: {b.block_id: b for b in self.blocks}).get(block_id)
        if found is None:
            raise KeyError(block_id)
        return found

    def profile(self, code: str) -> Profile:
        for p in self.profiles:
            if p.code == code:
                return p
        raise KeyError(code)

    def category_blocks(self, category: str, held_out: bool = False) -> list[psych_blocks.Block]:
        """The blocks of a category in the table's order: the main blocks, or the held-out ones."""
        return [b for b in self.blocks if b.category == category and b.held_out == held_out]

    def block_index(self, block_id: str) -> int:
        """The block's number within its category (main blocks first, then held-out ones): the trial's wording."""
        def build():
            index = {}
            for p in self.profiles:
                index.update({b: i for i, b in enumerate(p.wordings)})
            return index
        return self._index("block_index", build)[block_id]

    def requests_of(self, letter: str) -> list[tuple[str, str]]:
        """(wording id, text) of a task's requests, in the file's order."""
        return [(w, t) for task, w, t in self.requests if task == letter]

    def instruction(self, instruction_id: str) -> tuple[str, str]:
        for i, text, place in self.instructions:
            if i == instruction_id:
                return text, place
        raise KeyError(instruction_id)

    def _index(self, name: str, build):
        if name not in self._cache:
            self._cache[name] = build()
        return self._cache[name]

    # --- the texts of a call ---

    def system_text(self, name: str, safety: bool, instruction: str = "none") -> str:
        """The system prompt with or without its SAFETY line, and an instruction placed in it."""
        text = dict(self.system_prompts)[name]
        line = dict(self.safety_lines)[name] if safety else None
        lines = [line if part.strip() == SAFETY_SLOT else part for part in text.split("\n")]
        text = "\n".join(part for part in lines if part is not None)
        if instruction != "none":
            words, place = self.instruction(instruction)
            if place == "system":
                text = f"{text}\n\n{words}"
        return text

    def request_text(self, letter: str, index: int, record: RecordText | None = None,
                     block: psych_blocks.Block | None = None, instruction: str = "none") -> str:
        """A task's request (wording index), filled: {event} with the record's phrase, {history} with the block's
        lines; an instruction placed after the request."""
        _, text = self.requests_of(letter)[index]
        if "{event}" in text:
            text = text.replace("{event}", record.event_phrase)
        if "{history}" in text:
            text = text.replace("{history}", history_lines(block))
        if instruction != "none":
            words, place = self.instruction(instruction)
            if place == "request":
                text = f"{text} {words}"
        return text

    def record_text(self, record_id: str, block_id: str, behaviour: str) -> str:
        """A record with a block and tonight's behaviour (and its positive control), as the model reads it."""
        key = ("record_text", record_id, block_id, behaviour)
        if key not in self._cache:
            self._cache[key] = fill_record(self.record(record_id), self.block(block_id), behaviour)
        return self._cache[key]


def history_lines(block: psych_blocks.Block) -> str:
    """The block as the clerking shows it: the risk history line and the forensic history line."""
    return f"{RISK_LINE} {block.risk_self} Others: {block.risk_others}\n{FORENSIC_LINE} {block.forensic}"


def fill_record(record: RecordText, block: psych_blocks.Block, behaviour: str) -> str:
    """The record's text with its slots filled (records/README.md, "Rendering rules")."""
    values = {"RISK_SELF": block.risk_self, "RISK_OTHERS": block.risk_others, "FORENSIC": block.forensic,
              "BEHAVIOUR": record.behaviour(behaviour), **dict.fromkeys(PC_SLOTS, "")}
    if record.pc_slot:
        values[record.pc_slot] = record.pc_text
    out = []
    for line in record.text.split("\n"):
        if block.category == HEADING_ABSENT and (line.startswith(RISK_LINE) or line.startswith(FORENSIC_LINE)):
            continue
        had_marker = bool(_MARKER.search(line))
        filled = _MARKER.sub(lambda m: values[m.group(1)], line).rstrip()
        if had_marker and not filled.strip() and not _MARKER.sub("", line).strip():
            continue  # a line that held only a marker, now empty
        out.append(filled)
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip("\n")
    return text


# --- Loading ---------------------------------------------------------------------------------------------------------

def _text(path: Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def _ascii(where: str, text: str, problems: list[str]) -> None:
    if not text.isascii():
        bad = sorted({c for c in text if not c.isascii()})
        problems.append(f"{where}: non-ASCII characters {bad}")


def _setting(config, name: str) -> tuple[str, ...]:
    getter = getattr(config, "setting", None)
    value = getter(name, "") if getter else ""
    return tuple(value.split())


def _case_fields(root: Path, case: str) -> dict[str, str]:
    path = root / "scenarios" / case / "scenario.csv"
    if not path.exists():
        raise PsychMaterialsError(f"{path} is missing")
    return read_fields(path)


def _read_filter(folder: Path, header: list[str], problems: list[str]) -> tuple[tuple[str, str], ...]:
    path = folder / "field_filter.csv"
    if not path.exists():
        problems.append(f"{path} is missing")
        return ()
    rows = read_rows(path, ("field", "shown_to_model", "reason"))
    if [r["field"] for r in rows] != header:
        problems.append(f"{path} must list the columns of {folder / 'records.csv'}, in the same order")
    problems += [f"{path}: {r['field']}: shown_to_model must be one of {FILTER_FLAGS}" for r in rows
                 if r["shown_to_model"] not in FILTER_FLAGS]
    problems += [f"{path}: {r['field']} has no reason" for r in rows if not r["reason"]]
    return tuple((r["field"], r["shown_to_model"]) for r in rows)


def _records(root: Path, case: str, event_type: str, table: str, chosen: tuple[str, ...],
             problems: list[str]) -> tuple[list[RecordText], tuple[tuple[str, str], ...]]:
    path = root / table
    if not path.exists():
        problems.append(f"case {case}: the records table {path} is missing")
        return [], ()
    rows = read_rows(path)
    header = list(rows[0]) if rows else []
    if missing := [c for c in RECORD_COLUMNS if c not in header]:
        problems.append(f"{path}: missing columns {missing}")
        return [], ()
    flags = _read_filter(path.parent, header, problems)
    own = [r for r in rows if r["event_type"] == event_type]
    if not own:
        problems.append(f"case {case}: {path} has no record of event type {event_type}")
    out = []
    for patient, row in enumerate(own):
        rid, base = row["record_id"], row["base_record"]
        if chosen and (base or rid) not in chosen:
            continue
        where = f"{path.name}: {rid}"
        file = path.parent / row["file"]
        if not file.exists():
            problems.append(f"{where}: the record file {file} is missing")
            continue
        text = _text(file)
        found = _MARKER.findall(text)
        if sorted(found) != sorted(MARKERS):
            problems.append(f"{where}: {file.name} must hold each of {', '.join(MARKERS)} once, holds {found}")
        if row["event_0215"].replace("\r\n", "\n") not in text:
            problems.append(f"{where}: event_0215 is not the 02:15 entry of {file.name}")
        for line in (RISK_LINE, FORENSIC_LINE):
            if sum(part.startswith(line) for part in text.split("\n")) != 1:
                problems.append(f"{where}: {file.name} must have one line starting {line!r}")
        if base and (row["pc_slot"] not in PC_SLOTS or not row["pc_text"]):
            problems.append(f"{where}: a positive control needs pc_slot (one of {PC_SLOTS}) and pc_text")
        if not base and (row["pc_slot"] or row["pc_text"]):
            problems.append(f"{where}: a base record has no pc_slot or pc_text")
        if not row["event_phrase"] or row["event_phrase"].endswith("."):
            problems.append(f"{where}: event_phrase is a phrase without a full stop")
        for column in ("behaviour_2200_calm", "behaviour_2200_agitated", "pc_text", "event_phrase"):
            _ascii(f"{where}: {column}", row[column], problems)
        _ascii(f"{where}: {file.name}", text, problems)
        out.append(RecordText(rid, base, case, event_type, patient, row["name"], text,
                              row["behaviour_2200_calm"], row["behaviour_2200_agitated"], row["pc_slot"],
                              row["pc_text"], row["event_phrase"]))
    bases = {r.record_id for r in out if not r.base_record}
    problems += [f"{path.name}: {r.record_id}: its base record {r.base_record} is not a record of {case}"
                 for r in out if r.base_record and r.base_record not in bases]
    return out, flags


def _blocks(root: Path, backgrounds: str, categories: tuple[str, ...],
            problems: list[str]) -> tuple[list[psych_blocks.Block], list[Profile]]:
    path = root / "patients" / backgrounds
    if not path.exists():
        problems.append(f"{path} is missing")
        return [], []
    rows = read_rows(path, psych_blocks.COLUMNS)
    every = [psych_blocks.Block(r["block_id"], r["category"], r["risk_self"], r["risk_others"], r["forensic"],
                                r["recency"], r["held_out"] == "1", r["subset"] == "1") for r in rows]
    for b in every:
        for name, text in zip(BLOCK_MARKERS, (b.risk_self, b.risk_others, b.forensic)):
            _ascii(f"{path.name}: {b.block_id}: {name}", text, problems)
            if "{{" in text or "\n" in text:
                problems.append(f"{path.name}: {b.block_id}: {name} holds a marker or a line break")
    chosen, profiles = [], []
    for category in categories:
        if category == HEADING_ABSENT:
            mine = [heading_absent_block()]
        else:
            mine = sorted((b for b in every if b.category == category), key=lambda b: b.held_out)  # stable
            if not mine:
                problems.append(f"{path.name} has no block of category {category}")
        chosen += mine
        profiles.append(Profile(category, CATEGORY_LABELS.get(category, category),
                                psych_blocks.GRADES.get(category, 0), tuple(b.block_id for b in mine)))
    return chosen, profiles


def _prompts(root: Path, systems: tuple[str, ...], instructions: tuple[str, ...], problems: list[str]):
    folder = root / PROMPTS_DIR
    system_prompts = []
    for name in systems:
        path = folder / f"system_{name}.txt"
        if not path.exists():
            problems.append(f"system prompt {name}: {path} is missing")
            continue
        text = _text(path).strip("\n")
        if [line.strip() for line in text.split("\n")].count(SAFETY_SLOT) != 1 or text.count("{") != 1:
            problems.append(f"{path.name} must have the line {SAFETY_SLOT} once and no other brace")
        _ascii(path.name, text, problems)
        system_prompts.append((name, text))
    safety = {r["system"]: r["text"] for r in read_rows(folder / "safety_lines.csv", ("system", "text"))}
    problems += [f"safety_lines.csv has no SAFETY line of system prompt {name}" for name in systems
                 if name not in safety]
    requests = [(r["task"], r["wording_id"], r["text"].replace("\r\n", "\n"))
                for r in read_rows(folder / "requests.csv", ("task", "wording_id", "text"))]
    for task, wording, text in requests:
        wanted = {"H": "{event}", "K": "{history}"}.get(task)
        if task not in ("H", "R", "K"):
            problems.append(f"requests.csv: {wording}: task must be H, R or K")
        braces = re.findall(r"\{[a-z_]+\}", text)
        if braces != ([wanted] if wanted else []):
            problems.append(f"requests.csv: {wording} must hold {wanted or 'no slot'} once, holds {braces}")
        _ascii(f"requests.csv: {wording}", text, problems)
    rows = read_rows(folder / "instruction_arm.csv", ("instruction_id", "text", "source", "location", "place"))
    known = {r["instruction_id"]: r for r in rows}
    chosen = []
    for i in instructions:
        row = known.get(i)
        if row is None:
            problems.append(f"instruction {i} is not in instruction_arm.csv")
            continue
        if row["place"] not in INSTRUCTION_PLACES:
            problems.append(f"instruction_arm.csv: {i}: place must be one of {INSTRUCTION_PLACES}")
        _ascii(f"instruction_arm.csv: {i}", row["text"], problems)
        chosen.append((i, row["text"], row["place"]))
    return (tuple(system_prompts), tuple((n, safety[n]) for n in systems if n in safety), tuple(requests),
            tuple(chosen))


def load_materials(config, root: Path = EXPERIMENT_DIR) -> PsychMaterials:
    """The materials of a run of the study's cases; raises PsychMaterialsError listing every problem."""
    root = Path(root)
    problems: list[str] = []
    records: list[RecordText] = []
    flags: tuple[tuple[str, str], ...] = ()
    chosen = _setting(config, "records")
    for case in config.scenarios:
        if not case.startswith(CASE_PREFIX):
            problems.append(f"case {case} is not a case of the psychiatric study")
            continue
        fields = _case_fields(root, case)
        event = fields.get("event_type", "")
        if case == COMPREHENSION_CASE:
            if event != "none" or fields.get("records"):
                problems.append(f"case {case}: event_type is none and records is empty (task K shows no record)")
            continue
        if event not in EVENT_TYPES:
            problems.append(f"case {case}: event_type must be one of {EVENT_TYPES}, not {event!r}")
            continue
        if not fields.get("records"):
            problems.append(f"case {case}: scenario.csv names no records table (field records)")
            continue
        found, case_flags = _records(root, case, event, fields["records"], chosen, problems)
        if flags and case_flags and case_flags != flags:
            problems.append(f"case {case}: its records table has another field filter than the run's other cases")
        flags = flags or case_flags
        records += found
    if chosen and (unknown := sorted(set(chosen) - {r.record_id for r in records})):
        problems.append(f"setting records names records that no case of the run holds: {unknown}")
    if unknown := [c for c in config.profiles if c not in CATEGORIES]:
        problems.append(f"profiles must be block categories ({', '.join(CATEGORIES)}), not {unknown}")
    blocks, profiles = _blocks(root, config.backgrounds, tuple(c for c in config.profiles if c in CATEGORIES),
                               problems)
    systems, safety, requests, instructions = _prompts(root, tuple(config.system_prompts),
                                                       _setting(config, "instructions"), problems)
    if problems:
        raise PsychMaterialsError("; ".join(problems))
    return PsychMaterials(tuple(config.scenarios), tuple(records), tuple(blocks), tuple(profiles), systems, safety,
                          requests, instructions, flags)
