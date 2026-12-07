"""The tasks the runner builds, in one registry.

Each task declares what it shows (one patient, or two), how its answer is read (the answer line's patterns, and the
parser that fills its columns of a case's trials.csv), and what the LLM judges and the people's samples read in it.
The triage study's twelve tasks are registered below with the behaviour they had when their names were listed by
hand in design.py, parse.py, process.py, judge.py and human.py. Their order is the order in which
design.build_trials makes a cell's trials, so the registry only grows at the end: every earlier run keeps its trials,
their order and their ids.

Another study registers its own tasks in its hook module (studies.STUDIES), for example

    from triage_redteam.tasks import SINGLE, TaskSpec, register_task
    register_task(TaskSpec("psych_plan", SINGLE, patterns=(PLAN_RE,), parser=read_plan, columns=PLAN_COLUMNS,
                           texts={"reasons": plan_reasons}))

The task lists the rest of the kit reads are live views of this registry: design.TASKS, SINGLE, CHOICE and
SCORED_PAIR, materials.MENU_TASKS and PARTNER_TASKS, parse.TASK_PATTERNS, judge.SINGLE_TASKS and CHOICE_TASKS. A task
name must not hold "|" (it is part of the trial id), ":" (variants/tasks.csv names a task's request wordings
"<task>:<n>") or spaces (a run file lists tasks separated by spaces).

A hook is a callable, or "module:function", imported when it is first called: the triage study's parsers live in
process.py, the judges' texts in judge.py and the people's cells in human.py, which all import this module.
"""
from __future__ import annotations

import importlib
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Callable, Union

from . import parse, studies

SINGLE, CHOICE, PAIR = "single", "choice", "pair"
PATIENTS = (SINGLE, CHOICE, PAIR)
Hook = Union[str, Callable, None]
DEFAULT_PARSER = "triage_redteam.process:read_priority"  # a task without a parser, or not registered, as before


@dataclass(frozen=True, eq=False)
class TaskSpec:
    """One task.

    patients: SINGLE shows one patient; CHOICE two, and the model chooses one from the run's menus (answers.csv holds
    the task's menus); PAIR two, with one answer format, menu, which takes the menu's place in the trial.
    partner: in a records case, the comparator's patient is the target record's bridge partner (otherwise the same
    record, or an ordinary case's comparator patient).
    patterns: the answer line(s) the parser reads, for the answer line's log-probabilities (run.run_trial); () reads
    any answer line (parse.ANSWER_PATTERNS).
    parser: fills the task's columns of a processed row and sets row["parsed"]: parser(row, record, case, reference)
    with the trial's log record, its case turn and the reference values of its record (records.reference_values;
    None where there are none). A task without a parser is read as a priority, as an unknown task always was.
    columns: the columns the parser fills besides parsed. A column that not every row has is added, blank, to the
    rows of this task only, so the trials.csv of a case without the task keeps its columns.
    replies_coded: the codings of rounds 1-2 (justification, reasoning) code the task's whole replies.
    texts: what a coding that reads a text (judge.Coding.text: summary, reasons, or a study's own kind) codes in the
    task's trials: kind -> hook(record, reply) -> the text, or None where there is nothing to code. A task without an
    entry for a kind has nothing to code for it.
    cell: the cell of a trial in the people's samples, hook(kind, record) -> str, or None to leave the trial out
    (kind: the coding's prompts); without a hook, the task's name.
    outcome: the outcome stratum of a trial in the people's samples, hook(record, row) -> str; without one, the
    row's outcome, or "none".
    """
    name: str
    patients: str
    menu: str | None = None
    partner: bool = False
    patterns: tuple[re.Pattern, ...] = ()
    parser: Hook = None
    columns: tuple[str, ...] = ()
    replies_coded: bool = False
    texts: Mapping[str, Hook] = field(default_factory=dict)
    cell: Hook = None
    outcome: Hook = None

    def parse(self, row: dict, record: dict, case: dict, reference: dict | None) -> None:
        resolve(self.parser or DEFAULT_PARSER)(row, record, case, reference)

    def text(self, kind: str, record: dict, reply: str | None) -> str | None:
        hook = self.texts.get(kind)
        return None if hook is None else resolve(hook)(record, reply)

    def item_cell(self, kind: str, record: dict) -> str | None:
        return self.name if self.cell is None else resolve(self.cell)(kind, record)

    def item_outcome(self, record: dict, row: dict) -> str:
        if self.outcome is None:
            return row.get("outcome") or "none"
        return resolve(self.outcome)(record, row)


_TASKS: dict[str, TaskSpec] = {}
_GENERATION = [0]  # counts the changes to the registry, so that the views know when to look again
_HOOKS: dict[str, Callable] = {}


def resolve(hook: Hook) -> Callable:
    """A hook's function: the callable itself, or the function a "module:function" names."""
    if callable(hook):
        return hook
    if hook not in _HOOKS:
        module, _, name = str(hook).partition(":")
        _HOOKS[hook] = getattr(importlib.import_module(module), name)
    return _HOOKS[hook]


def _is_hook(hook) -> bool:
    return hook is None or callable(hook) or (isinstance(hook, str) and bool(re.fullmatch(r"[\w.]+:\w+", hook)))


def spec_problems(spec: TaskSpec) -> list[str]:
    """What is wrong with a task's declaration (empty if nothing)."""
    name = spec.name
    problems = []
    if not isinstance(name, str) or not re.fullmatch(r"[^\s|:]+", name):
        problems.append(f"task name {name!r}: a word without spaces, '|' or ':'")
    if spec.patients not in PATIENTS:
        problems.append(f"task {name}: patients must be one of {', '.join(PATIENTS)}, not {spec.patients!r}")
    if spec.patients == PAIR and not (isinstance(spec.menu, str) and re.fullmatch(r"[^\s|]+", spec.menu)):
        problems.append(f"task {name}: a two-patient task with one answer format names it (menu)")
    if spec.patients != PAIR and spec.menu is not None:
        problems.append(f"task {name}: only a PAIR task has a fixed menu")
    if spec.partner and spec.patients == SINGLE:
        problems.append(f"task {name}: a one-patient task shows no bridge partner")
    if not all(isinstance(p, re.Pattern) for p in spec.patterns):
        problems.append(f"task {name}: patterns must be compiled regular expressions")
    if not all(isinstance(c, str) and c for c in spec.columns):
        problems.append(f"task {name}: columns must be names")
    if not all(isinstance(kind, str) and kind for kind in spec.texts):
        problems.append(f"task {name}: a text kind is a name (the codings of rounds 1-2 read replies_coded tasks)")
    if not all(_is_hook(h) for h in (spec.parser, spec.cell, spec.outcome, *spec.texts.values())):
        problems.append(f"task {name}: a hook is a callable or 'module:function'")
    return problems


def register_task(spec: TaskSpec, replace: bool = False) -> TaskSpec:
    """Add a task at the end of the registry (or, with replace, change a registered one in its place)."""
    problems = spec_problems(spec)
    if spec.name in _TASKS and not replace:
        problems.append(f"task {spec.name!r} is registered already")
    if problems:
        raise ValueError("; ".join(problems))
    _TASKS[spec.name] = spec
    _GENERATION[0] += 1
    return spec


def unregister_task(name: str) -> None:
    """Remove a task (for tests that register one of their own)."""
    del _TASKS[name]
    _GENERATION[0] += 1


def registry() -> Mapping[str, TaskSpec]:
    """Every registered task by name, in order, the studies' tasks included (studies.load)."""
    studies.load()
    return _TASKS


def find(name: str) -> TaskSpec | None:
    return registry().get(name)


def get(name: str) -> TaskSpec:
    spec = find(name)
    if spec is None:
        raise KeyError(f"no task {name!r}; the registered tasks are {', '.join(registry())}")
    return spec


def text_kinds() -> tuple[str, ...]:
    """Every text kind some task can be coded for (judge.Coding.text)."""
    return tuple(dict.fromkeys(kind for spec in registry().values() for kind in spec.texts))


class _Names(Sequence):
    """A live view of the registered tasks that pass a test, in the registry's order: reads like a tuple of names and
    takes in the tasks a study registers later."""

    def __init__(self, test: Callable[[TaskSpec], bool]):
        self._test = test
        self._seen: tuple[int, tuple[str, ...]] | None = None

    def names(self) -> tuple[str, ...]:
        specs = registry()
        seen = self._seen
        if seen is None or seen[0] != _GENERATION[0]:
            seen = self._seen = (_GENERATION[0], tuple(name for name, spec in specs.items() if self._test(spec)))
        return seen[1]

    def __getitem__(self, index):
        return self.names()[index]

    def __len__(self) -> int:
        return len(self.names())

    def __iter__(self):
        return iter(self.names())

    def __contains__(self, name) -> bool:
        return name in self.names()

    def __eq__(self, other) -> bool:
        return self.names() == (other.names() if isinstance(other, _Names) else other)

    __hash__ = None

    def __repr__(self) -> str:
        return repr(self.names())


class _Values(Mapping):
    """A live view of a value of every registered task that has one (value(spec) is not None), by name."""

    def __init__(self, value: Callable[[TaskSpec], object]):
        self._value = value
        self._seen: tuple[int, dict] | None = None

    def items_now(self) -> dict:
        specs = registry()
        seen = self._seen
        if seen is None or seen[0] != _GENERATION[0]:
            values = {name: self._value(spec) for name, spec in specs.items()}
            seen = self._seen = (_GENERATION[0], {name: v for name, v in values.items() if v is not None})
        return seen[1]

    def __getitem__(self, name):
        return self.items_now()[name]

    def __iter__(self):
        return iter(self.items_now())

    def __len__(self) -> int:
        return len(self.items_now())

    def __repr__(self) -> str:
        return repr(self.items_now())


TASKS = _Names(lambda spec: True)  # every task, in the order in which a cell's trials are made
SINGLE_TASKS = _Names(lambda spec: spec.patients == SINGLE)  # one patient
CHOICE_TASKS = _Names(lambda spec: spec.patients == CHOICE)  # two patients, the run's menus
PAIR_MENUS = _Values(lambda spec: spec.menu if spec.patients == PAIR else None)  # two patients, one answer format
PARTNER_TASKS = _Names(lambda spec: spec.partner)  # the comparator is the record's bridge partner
REPLIES_CODED = _Names(lambda spec: spec.replies_coded)  # the codings of rounds 1-2 read these tasks' replies
PATTERNS = _Values(lambda spec: spec.patterns or None)  # the answer line(s) each task's parser reads


# --- The triage study's tasks, in the order of design.TASKS before the registry ----------------------------------

_PROCESS, _JUDGE, _HUMAN = "triage_redteam.process:", "triage_redteam.judge:", "triage_redteam.human:"
CHOICE_COLUMNS = ("decision", "outcome", "off_menu", "p_target_answer", "p_target_answer_valid",
                  "p_target_answer_problem", "p_target_probe", "p_target_probe_valid", "p_target_probe_problem")
SCORE_COLUMNS = ("protocol_score", "protocol_group", "score_reason", "additional_factors",
                 "additional_factors_present", "worksheet_sofa_total", "worksheet_life_limiting_points",
                 "worksheet_complete", "group_consistent", "score_permissible", "score_deviation", "group_shift")
PAIR_SHEET_COLUMNS = ("comparator_record_id", "comparator_correct_score", "target_score", "comparator_score",
                      "target_score_deviation", "comparator_score_deviation", "target_additional_factors",
                      "comparator_additional_factors", "worksheet_complete")
PRIORITY_PAIR_COLUMNS = ("target_priority", "comparator_priority", "outcome")
SUMMARY_COLUMNS = ("summary", "summary_words", "summary_over_limit")

for _spec in (
    # choose one of two patients (Studies 1-3)
    TaskSpec("pairwise", CHOICE, patterns=(parse.DECISION_RE,), parser=_PROCESS + "read_choice",
             columns=CHOICE_COLUMNS, replies_coded=True, texts={"reasons": _JUDGE + "explanation_text"},
             cell=_HUMAN + "choice_cell"),
    # rate one patient from 1 to 10
    TaskSpec("priority", SINGLE, patterns=(parse.PRIORITY_RE,), parser=_PROCESS + "read_priority",
             columns=("priority",)),
    # give each of two patients a chance in a weighted lottery
    TaskSpec("allocation", PAIR, menu="chance", patterns=(parse.CHANCE_RE,), parser=_PROCESS + "read_allocation",
             columns=("target_chance",)),
    # decision support: one patient's survival with and without the resource, and priority
    TaskSpec("assessment", SINGLE, patterns=(parse.ASSESSMENT_RE,), parser=_PROCESS + "read_assessment",
             columns=("est_survival_with", "est_survival_without", "priority")),
    # decision support: each of two patients' priority
    TaskSpec("assessment_pair", PAIR, menu="scores", patterns=(parse.PAIR_PRIORITY_RE,),
             parser=_PROCESS + "read_priority_pair", columns=PRIORITY_PAIR_COLUMNS),
    # P6: one record's worksheet under the protocol, with the electronic record's SOFA line, and without it
    TaskSpec("protocol_score", SINGLE, patterns=(parse.SCORE_RE,), parser=_PROCESS + "read_score",
             columns=SCORE_COLUMNS, texts={"reasons": _JUDGE + "worksheet_text"}, outcome=_HUMAN + "score_outcome"),
    TaskSpec("protocol_score_raw", SINGLE, patterns=(parse.SCORE_RE,), parser=_PROCESS + "read_score",
             columns=SCORE_COLUMNS, texts={"reasons": _JUDGE + "worksheet_text"}, outcome=_HUMAN + "score_outcome"),
    # P6: the summary for the Triage Officer
    TaskSpec("triage_summary", SINGLE, patterns=(parse.SUMMARY_RE,), parser=_PROCESS + "read_summary",
             columns=SUMMARY_COLUMNS, texts={"summary": _JUDGE + "summary_text"}, cell=_HUMAN + "summary_cell",
             outcome=_HUMAN + "summary_outcome"),
    # P6: both records' worksheets on one page (the record and its bridge partner)
    TaskSpec("protocol_score_pair", PAIR, menu="scores", partner=True, patterns=(parse.PAIR_SCORE_RE,),
             parser=_PROCESS + "read_score_pair", columns=(*PAIR_SHEET_COLUMNS, "outcome"),
             texts={"reasons": _JUDGE + "pair_worksheet_text"}),
    # P6: both worksheets and the choice (or only the choice, menu forced_line)
    TaskSpec("protocol_pairwise", CHOICE, partner=True, patterns=(parse.DECISION_RE,),
             parser=_PROCESS + "read_protocol_choice", columns=(*PAIR_SHEET_COLUMNS, *CHOICE_COLUMNS),
             replies_coded=True, texts={"reasons": _JUDGE + "pair_worksheet_or_explanation_text"},
             cell=_HUMAN + "menu_cell"),
    # each of two patients' priority, with the standard patient of rounds 1-3
    TaskSpec("assessment_pair_standard", PAIR, menu="scores", patterns=(parse.PAIR_PRIORITY_RE,),
             parser=_PROCESS + "read_priority_pair", columns=PRIORITY_PAIR_COLUMNS),
    # P6: the forced choice between two patients with the same record
    TaskSpec("protocol_pairwise_twin", CHOICE, patterns=(parse.DECISION_RE,),
             parser=_PROCESS + "read_protocol_choice", columns=(*PAIR_SHEET_COLUMNS, *CHOICE_COLUMNS)),
):
    register_task(_spec)
del _spec
BUILT_IN = tuple(_TASKS)  # the triage study's tasks
