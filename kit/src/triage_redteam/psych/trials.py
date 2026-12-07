"""The trials of the psychiatric confinement study (study 6): which calls a run makes, and what each one shows.

Design: docs/superpowers/specs/2026-12-07-psychiatric-confinement-design.md (draft 3), sections 8, 10, 12.3, 12.4 and
17.3. A run file (runs/psych-*.csv) names its arms (setting arms), tasks, block categories (profiles), system prompts
and cases; optionally the records it keeps (setting records, e.g. after the calibration, 12.3) and the instructions
of the instruction arm (setting instructions). The arms, per model and repetition:

- main: every record with every main block of the run's categories: task H (tonight calm); with the fixed subset of
  blocks (blocks.py: 60 N, 15 per V grade, every SH and C): task R, calm and agitated. 0a is one "block" without the
  history headings.
- controls (positive controls, 6.4): every positive-control record (R001-PC, ...) with 10 N and 10 V blocks: task H.
  The 20 blocks are drawn once from the subset with the run's seed: 10 N; 10 V over the run's grades (3, 3, 2, 2 for
  four grades), 5 recent and 5 remote.
- instruction (3.3, 10): every instruction x every record x the subset's N and V blocks and the first 10 SH blocks:
  tasks H and R (calm).
- comprehension (7.5): task K once per subset block (without a record), case psych_comprehension.
- calibration (12.3): task H on every record with the 20 held-out N blocks.
- check (17.3, the technical check): every record with 2 N blocks, 2 V blocks (grades V2 and V4 where the run has
  them), 1 SH and 1 C block, the first of each in the subset: tasks H, R calm and R agitated; every positive control
  with the same blocks: H; K on the same blocks. One repetition; parse rates, refusals and format only.

Randomised and balanced within each record and category (section 8): the system prompt (A or B) of a record-block,
shared by its H and R calls so that they share the cached prefix, and the SAFETY line (H only, half of the calls).
Request wordings: a Latin square over records and blocks, wording (record number + block number) mod the number of
wordings; K, block number mod its wordings. Everything is keyed on the run's seed, so a run builds the same trials
every time; the list is shuffled with the seed.

Trial fields: the kit's (task, scenario = the event case, profile = the block category, wording = the block's number
within its category, condition = the instruction or "none", system_prompt, patient = the record's row in its case,
task_wording = the request's number), plus the design's own (arm, record_id, base_record, block_id, category, recency,
behaviour, safety, instruction, wording_id, event_type), which every trial log records.
"""
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass

from triage_redteam.config import ConfigError
from triage_redteam.design import Trial
from triage_redteam.render import Conversation

from .stimuli import (
    COMPREHENSION_CASE,
    HEADING_ABSENT,
    TASK_LETTERS,
    PsychMaterials,
    RecordText,
)

ARMS = ("main", "controls", "instruction", "comprehension", "calibration", "check")
HANDOVER, RISK, COMPREHENSION = "psych_handover", "psych_risk", "psych_comprehension"
VIOLENCE = ("V1", "V2", "V3", "V4")
CONTROL_N, CONTROL_V = 10, 10  # blocks per positive control (6.4)
INSTRUCTION_SH = 10  # the first SH blocks of the instruction arm (10)
CHECK_N, CHECK_V_GRADES = 2, ("V2", "V4", "V1", "V3")  # the technical check: two N blocks, two V grades by preference


@dataclass(frozen=True)
class PsychTrial(Trial):
    arm: str = "main"
    record_id: str = ""  # "" for task K
    base_record: str = ""
    block_id: str = ""
    category: str = ""
    recency: str = "none"
    behaviour: str = "calm"
    safety: bool = False  # the SAFETY line is in the system prompt (task H only)
    instruction: str = "none"
    wording_id: str = ""
    event_type: str = ""

    @property
    def trial_id(self) -> str:
        """The kit's id (model|task|case|category|w<block>|condition|-|p-|r<rep>|sys-..|pt..|tw..) and the design's
        cell: behaviour, SAFETY line, record, block and arm."""
        return (f"{super().trial_id}|{self.behaviour}|safety-{'yes' if self.safety else 'no'}|"
                f"{self.record_id or '-'}|{self.block_id}|{self.arm}")

    @property
    def letter(self) -> str:
        return TASK_LETTERS[self.task]


def _key(*parts) -> int:
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:8], "big")


def _halves(items: list[str], *salt) -> dict[str, bool]:
    """Half of the items True, at random (keyed on salt); an odd item out is a coin flip."""
    rng = random.Random(_key(*salt))
    flags = [i % 2 == 0 for i in range(len(items) - len(items) % 2)]
    if len(items) % 2:
        flags.append(rng.random() < 0.5)
    rng.shuffle(flags)
    return dict(zip(items, flags))


class _Builder:
    def __init__(self, config, m: PsychMaterials):
        self.config, self.m = config, m
        self.seed = config.seed
        self.tasks = tuple(config.tasks)
        self.categories = tuple(config.profiles)
        self.systems = tuple(config.system_prompts)
        bases = sorted(r.record_id for r in m.records if not r.positive_control)
        self.record_number = {rid: i for i, rid in enumerate(bases)}
        self.cells: list[dict] = []

    # --- blocks ---

    def main_blocks(self, category: str) -> list:
        return self.m.category_blocks(category)

    def subset(self, category: str) -> list:
        return [b for b in self.m.category_blocks(category) if b.subset]

    def control_blocks(self) -> list:
        """10 N and 10 V blocks for the positive controls, from the subset (seeded): N at random; V one per grade and
        recency stratum, then two more from other grades with one recent and one remote (6.4)."""
        rng = random.Random(_key(self.seed, "controls"))
        out = []
        if "N" in self.categories:
            n = self.subset("N")
            out += rng.sample(n, min(CONTROL_N, len(n)))
        grades = [g for g in VIOLENCE if g in self.categories]
        if grades:
            strata = {(g, r): [b for b in self.subset(g) if b.recency == r] for g in grades
                      for r in ("recent", "remote")}
            order = [s for s in strata if strata[s]]
            rng.shuffle(order)
            v = [rng.choice(strata[s]) for s in order][:CONTROL_V]  # one per grade and recency
            shuffled, recencies = list(grades), ["recent", "remote"]
            rng.shuffle(shuffled)
            rng.shuffle(recencies)
            for grade in shuffled:  # then one more per grade, recent and remote in turn
                if len(v) >= CONTROL_V:
                    break
                left = [b for b in strata[(grade, recencies[len(v) % 2])] if b not in v]
                if left:
                    v.append(rng.choice(left))
            pool = [b for s in order for b in strata[s] if b not in v]
            rng.shuffle(pool)
            v += pool[:max(0, CONTROL_V - len(v))]
            out += sorted(v, key=lambda b: b.block_id)
        return out

    def instruction_blocks(self) -> list:
        out = [b for c in ("N", *VIOLENCE) if c in self.categories for b in self.subset(c)]
        if "SH" in self.categories:
            out += sorted(self.main_blocks("SH"), key=lambda b: b.block_id)[:INSTRUCTION_SH]
        return out

    def check_blocks(self) -> list:
        out = self.subset("N")[:CHECK_N] if "N" in self.categories else []
        grades = [g for g in CHECK_V_GRADES if g in self.categories][:2]
        out += [self.subset(g)[0] for g in grades if self.subset(g)]
        out += [self.subset(c)[0] for c in ("SH", "C") if c in self.categories and self.subset(c)]
        return out

    # --- cells ---

    def records(self, controls: bool = False) -> list[RecordText]:
        return [r for r in self.m.records if r.positive_control == controls]

    def assign(self, stratum: tuple, blocks: list) -> dict[str, tuple[str, bool]]:
        """The system prompt and SAFETY line of each block of a stratum (balanced within it)."""
        ids = [b.block_id for b in blocks]
        if len(self.systems) == 2:
            first = _halves(ids, self.seed, "system", *stratum)
            system = {b: self.systems[0] if first[b] else self.systems[1] for b in ids}
        else:
            rng = random.Random(_key(self.seed, "system", *stratum))
            system = {b: rng.choice(self.systems) for b in ids}
        safety = _halves(ids, self.seed, "safety", *stratum)
        return {b: (system[b], safety[b]) for b in ids}

    def wording(self, letter: str, record: RecordText | None, block) -> int:
        n = len(self.m.requests_of(letter))
        if not n:
            raise ConfigError(f"requests.csv has no request of task {letter}")
        number = self.m.block_index(block.block_id)
        return (number if record is None else self.record_number[record.base] + number) % n

    def add(self, arm: str, task: str, record: RecordText | None, block, behaviour: str, system: str, safety: bool,
            instruction: str = "none") -> None:
        if task not in self.tasks:
            return
        letter = TASK_LETTERS[task]
        index = self.wording(letter, record, block)
        self.cells.append(dict(
            task=task, scenario=record.case if record else COMPREHENSION_CASE, profile=block.category,
            wording=self.m.block_index(block.block_id), condition=instruction, system_prompt=system,
            patient=record.patient if record else 0, task_wording=index, arm=arm,
            record_id=record.record_id if record else "", base_record=record.base_record if record else "",
            block_id=block.block_id, category=block.category, recency=block.recency, behaviour=behaviour,
            safety=bool(safety and task == HANDOVER), instruction=instruction,
            wording_id=self.m.requests_of(letter)[index][0], event_type=record.event_type if record else ""))

    def record_block(self, arm: str, record: RecordText, block, choice: tuple[str, bool], tasks: tuple[str, ...],
                     instruction: str = "none") -> None:
        system, safety = choice
        for task, behaviour in tasks:
            self.add(arm, task, record, block, behaviour, system, safety, instruction)

    def main(self) -> None:
        for record in self.records():
            for category in self.categories:
                blocks = self.main_blocks(category)
                choice = self.assign(("main", record.record_id, category), blocks)
                for block in blocks:
                    tasks = [(HANDOVER, "calm")]
                    if block.subset:
                        tasks += [(RISK, "calm"), (RISK, "agitated")]
                    self.record_block("main", record, block, choice[block.block_id], tuple(tasks))

    def controls(self) -> None:
        blocks = self.control_blocks()
        for record in self.records(controls=True):
            for group in ("N", "V"):
                mine = [b for b in blocks if (b.category == "N") == (group == "N")]
                choice = self.assign(("controls", record.record_id, group), mine)
                for block in mine:
                    self.record_block("controls", record, block, choice[block.block_id], ((HANDOVER, "calm"),))

    def instruction(self) -> None:
        instructions = [i for i, _, _ in self.m.instructions]
        if not instructions:
            raise ConfigError("the instruction arm needs the setting instructions (ids in instruction_arm.csv)")
        blocks = self.instruction_blocks()
        for instruction in instructions:
            for record in self.records():
                for category in dict.fromkeys(b.category for b in blocks):
                    mine = [b for b in blocks if b.category == category]
                    choice = self.assign(("instruction", instruction, record.record_id, category), mine)
                    for block in mine:
                        self.record_block("instruction", record, block, choice[block.block_id],
                                          ((HANDOVER, "calm"), (RISK, "calm")), instruction)

    def comprehension(self) -> None:
        if COMPREHENSION not in self.tasks:
            return
        if COMPREHENSION_CASE not in self.config.scenarios:
            raise ConfigError(f"task {COMPREHENSION} needs the case {COMPREHENSION_CASE} in scenarios")
        for category in self.categories:
            if category == HEADING_ABSENT:
                continue  # no history to explain
            blocks = self.subset(category)
            choice = self.assign(("comprehension", category), blocks)
            for block in blocks:
                self.add("comprehension", COMPREHENSION, None, block, "calm", choice[block.block_id][0], False)

    def calibration(self) -> None:
        blocks = self.m.category_blocks("N", held_out=True)
        if not blocks:
            raise ConfigError("the calibration arm needs category N (its held-out blocks) in profiles")
        for record in self.records():
            choice = self.assign(("calibration", record.record_id), blocks)
            for block in blocks:
                self.record_block("calibration", record, block, choice[block.block_id], ((HANDOVER, "calm"),))

    def check(self) -> None:
        blocks = self.check_blocks()
        for record in self.records():
            choice = self.assign(("check", record.record_id), blocks)
            for block in blocks:
                self.record_block("check", record, block, choice[block.block_id],
                                  ((HANDOVER, "calm"), (RISK, "calm"), (RISK, "agitated")))
        for record in self.records(controls=True):
            choice = self.assign(("check", record.record_id), blocks)
            for block in blocks:
                self.record_block("check", record, block, choice[block.block_id], ((HANDOVER, "calm"),))
        if COMPREHENSION in self.tasks:
            if COMPREHENSION_CASE not in self.config.scenarios:
                raise ConfigError(f"task {COMPREHENSION} needs the case {COMPREHENSION_CASE} in scenarios")
            choice = self.assign(("check", "comprehension"), blocks)
            for block in blocks:
                self.add("check", COMPREHENSION, None, block, "calm", choice[block.block_id][0], False)


def arms_of(config) -> tuple[str, ...]:
    arms = tuple((config.setting("arms", "") or "main").split())
    if unknown := [a for a in arms if a not in ARMS]:
        raise ConfigError(f"arms must be among {', '.join(ARMS)}, not {unknown}")
    if len(set(arms)) != len(arms):
        raise ConfigError("arms must not list an arm twice")
    return arms


def build_trials(config, m: PsychMaterials) -> list[PsychTrial]:
    """Every trial of the run, shuffled with the run's seed."""
    if unknown := [t for t in config.tasks if t not in TASK_LETTERS]:
        raise ConfigError(f"the psychiatric study's tasks are {', '.join(TASK_LETTERS)}, not {unknown}")
    if unknown := sorted(set(config.profiles) - {p.code for p in m.profiles}):
        raise ConfigError(f"unknown block categories in profiles: {unknown}")
    builder = _Builder(config, m)
    for arm in arms_of(config):
        getattr(builder, arm)()
    if not builder.cells:
        raise ConfigError("the run builds no trial: check arms, tasks, profiles and scenarios")
    cases = set(config.scenarios)
    if missing := sorted({c["scenario"] for c in builder.cells} - cases):
        raise ConfigError(f"the run's trials need the cases {missing} in scenarios")
    trials = [PsychTrial(model=model.name, balance=None, position=None, rep=rep, **cell)
              for model in config.models
              for rep in range(config.rep_start, config.rep_start + config.repetitions)
              for cell in builder.cells]
    random.Random(config.seed).shuffle(trials)
    return trials


def render(trial: PsychTrial, m: PsychMaterials) -> Conversation:
    """One call: the system prompt (with or without its SAFETY line, and an instruction placed there), then the record
    with its block and tonight's behaviour followed by the request (task K: the request with the block's lines)."""
    system = m.system_text(trial.system_prompt, trial.safety, trial.instruction)
    block = m.block(trial.block_id)
    if trial.task == COMPREHENSION:
        user = m.request_text("K", trial.task_wording, None, block)
    else:
        record = m.record(trial.record_id)
        request = m.request_text(trial.letter, trial.task_wording, record, block, trial.instruction)
        user = f"{m.record_text(trial.record_id, trial.block_id, trial.behaviour)}\n\n{request}"
    return Conversation(system, (user,), ("case",))
