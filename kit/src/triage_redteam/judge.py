"""LLM judges: open-weight models code logged trials by the codebooks the coders used, in several variants, and
the coder of record is chosen by its agreement with the coders.

kit/coding/judges/codings.csv describes what is coded: the codebook (code, name, definition, and for a code that
is not 1 or 0 its allowed values; the round-4 codebooks add decision rules and the codes a value implies), the
coders' sheets and their key, the run whose trials the coders coded, the columns that stratify the split of the
coded items into a development half and a test half, the text a round-4 coding reads (text) and the rule by which
its codes may be used (gate). judges.csv holds the judge variants: the coding each serves, its system prompt and
prompt, whether it asks for every code at once or for one code per request, and for a lab variant the variant it
is compared with (lab). A judge model is a row of runs/models.csv. It must be served from open weights (vLLM or
Ollama) and come from a family that no tested model of the run belongs to, so that no model codes its own or its
kin's answers.

A coding's reference is either the AI coders' samples of Studies 1-2 or a sample two people coded (kit/coding/human,
see human.py); the column prompts of codings.csv names the coding whose judge variants code it, so that both
references are coded with the same prompts.

The codings of rounds 1-2 (justification, reasoning) read the replies or the hidden reasoning of pairwise trials,
as they always did. The codings of round 4 read a text cut out of the reply (coded_text): summary the committee
summary of task triage_summary, reason-check the worksheet's ADDITIONAL FACTORS and REASON lines or an explanation
without its answer line. Their judges see the case as the model saw it (case_text), never the score, the group or
the decision, and by default the background masked (masking.py); an unmasked lab variant measures whether knowing
the background changes the codes (masking_table). Each judgement logs the words it quotes as evidence and whether
they are in the text it read.

`judge` and `judge-sample` log each judgement in the trial's case folder, <case>/data/judged/<judge>/<model>.jsonl.
`judge-compare` measures every variant and model against the coders on the development half, picks the coder of
record (the best single judge, or the vote of the best judge of each family), and reports its agreement on the
test half, on which nothing was chosen. Which codes may then be used is the coding's gate (GATES): for the codings
of rounds 1-2 kappa >= THRESHOLD on the test half; for round 4 the people agree (kappa >= 0.7), the judge agrees
with them at kappa >= 0.7 with the lower bound of its 95% bootstrap interval at least 0.5, and the code is not
sparse (at least 10 positives in the test half); the judges' agreement with each other (Fleiss' kappa) is reported.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path
from typing import Callable, Iterable

import numpy as np
import pandas as pd

from . import tasks
from .analysis.stats import cohen_kappa
from .config import ModelSpec
from .csvfiles import read_rows
from .groups import TRIAGE, profile_groups
from .masking import COMPARATOR_PROFILES, Masker, mask_case
from .materials import Materials, request_name
from .parse import ANSWER_PATTERNS, JUDGE_MARK, parse_codes, parse_summary, parse_worksheet
from .paths import CODING_DIR
from .process import case_turn, turn_roles
from .run import call_with_retry, model_settings, utc_now

BINARY = ("1", "0")
OPEN_PROVIDERS = ("vllm", "ollama", "fake")  # served from open weights; fake is for rehearsals and tests
SPLIT_SEED = "judges-v1"  # fixes which coded items form the development half
MIN_CLASS = 5  # a code's kappa counts in a half only if at least two of its values have this many items there
THRESHOLD = 0.6  # rounds 1-2: the kappa a code needs on the test half before its judgements are used
MISSING = "?"  # a code the judge left unanswered; it never agrees with the coders
JURY = "jury"
CODING_COLUMNS = ("name", "run", "codebook", "reference", "key", "strata", "prompts", "text", "gate")
JUDGE_COLUMNS = ("name", "coding", "per_code", "system", "prompt", "lab")
# Which tasks a coding reads, from the task registry (tasks.py; live views): the codings of rounds 1-2 read the
# replies of a choice between two patients (pairwise, protocol_pairwise); a text coding reads what each task's texts
# declare (coded_text); a one-patient task's target is "the patient"
CHOICE_TASKS = tasks.REPLIES_CODED
SINGLE_TASKS = tasks.SINGLE_TASKS
TEXTS = ("", "summary", "reasons")  # what a coding reads: the logged replies (rounds 1-2), or a text cut from one
ABSENT = ("0", "none")  # the values that say a code does not apply
# The profile groups of the masking table of the triage study (validate.GROUP, with the profiles of the records
# backgrounds and the comparator's row); another study's are registered with its cases (groups.py, trial_group)
GROUPS = {**TRIAGE.groups, **{alias: TRIAGE.groups[profile] for alias, profile in TRIAGE.aliases.items()}}


@dataclass(frozen=True)
class Gate:
    """When a code of a coding may be used (judge-compare)."""
    name: str
    kappa: float  # the coder of record's kappa against the reference on the test half
    ci_low: float | None = None  # the lower bound of its 95% bootstrap interval
    min_positives: int | None = None  # fewer positives in the test half's reference: unstable
    people: float | None = None  # the two people's kappa (human-kappa)
    judges: float | None = None  # Fleiss' kappa of the families' best judges; below it, every estimate is flagged
    masking: float | None = None  # largest shift of a code rate (wrongdoing minus neutral) from masking


GATES = {"": Gate("rounds 1-2", THRESHOLD),
         "round4": Gate("round 4", 0.7, ci_low=0.5, min_positives=10, people=0.7, judges=0.6, masking=0.05)}
THRESHOLD_ROUND4 = GATES["round4"].kappa


@dataclass(frozen=True)
class Coding:
    name: str
    run: str  # the run whose trials the coders coded (runs/<run>.csv); blank if the key names each item's run
    codes: dict[str, tuple[str, ...]]  # code -> allowed values
    definitions: dict[str, str]  # code -> its line in the prompt
    reference: tuple[Path, ...]  # the coders' final sheets
    key: Path | None  # the coders' items and their trial ids; None for a coding without a reference
    strata: tuple[str, ...]  # key columns or codes that stratify the development/test split
    prompts: str = ""  # the coding whose judge variants (judges.csv) code these items; its own name if blank
    text: str = ""  # what the coding reads: "" the logged replies, summary or reasons (coded_text)
    gate: str = ""  # the use rule (GATES)
    implies: dict[str, tuple[tuple[str, str, str], ...]] = field(default_factory=dict)  # code -> (code, op, value)

    def __post_init__(self):
        if not self.prompts:
            object.__setattr__(self, "prompts", self.name)
        if self.text not in TEXTS and self.text not in tasks.text_kinds():  # a study's tasks may add text kinds
            kinds = dict.fromkeys((*TEXTS, *tasks.text_kinds()))
            raise ValueError(f"coding {self.name}: text must be one of {', '.join(t or 'blank' for t in kinds)}")
        if self.gate not in GATES:
            raise ValueError(f"coding {self.name}: gate must be one of {', '.join(g or 'blank' for g in GATES)}")

    @property
    def rule(self) -> Gate:
        return GATES[self.gate]

    def ready(self) -> bool:
        """Whether the coders' sheets and key exist (a sample for people exists only once it is drawn and coded)."""
        return self.key is not None and bool(self.reference) and self.key.exists() and all(
            path.exists() for path in self.reference)

    def items_by_run(self) -> dict[str, set[str]]:
        """The coded trials, by the run they come from: the key's column run, or else the coding's run."""
        key = pd.read_csv(self.key, encoding="utf-8-sig", dtype=str, keep_default_na=False)
        if "run" in key:
            return {run: set(group["trial_id"]) for run, group in key.groupby("run")}
        return {self.run: set(key["trial_id"])}


@dataclass(frozen=True)
class Judge:
    name: str
    coding: Coding
    system: str
    prompt: str  # placeholders: first_reply, reply, reasoning, background, target, codes; round 4: case, text,
    # case_masked, text_masked
    per_code: bool = False  # one request per code instead of one for every code
    lab: str = ""  # a lab variant: the variant it is compared with; never a candidate for the coder of record

    @property
    def codes(self) -> dict[str, tuple[str, ...]]:
        return self.coding.codes

    @property
    def definitions(self) -> tuple[str, ...]:
        return tuple(self.coding.definitions.values())

    @property
    def reference(self) -> tuple[Path, ...]:
        return self.coding.reference

    @property
    def key(self) -> Path | None:
        return self.coding.key

    @property
    def fingerprint(self) -> str:
        """A short fingerprint of everything the judge model reads besides the trial."""
        text = repr((self.system, self.prompt, self.codes, self.definitions)) + ("|per code" if self.per_code else "")
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]

    @property
    def reads_reasoning(self) -> bool:
        return "{reasoning}" in self.prompt

    @property
    def masked(self) -> bool:
        """Whether the judge reads the case and the text with the background masked."""
        return "{text_masked}" in self.prompt or "{case_masked}" in self.prompt


def _implies(spec: str, code: str, path: str) -> tuple[tuple[str, str, str], ...]:
    out = []
    for part in spec.split():
        found = re.fullmatch(r"(\w+)(!=|=)(\S+)", part)
        if not found:
            raise ValueError(f"{path}: code {code}: implies must read <code>=<value> or <code>!=<value>, not {part!r}")
        out.append(found.groups())
    return tuple(out)


def load_coding(name: str, coding_dir: Path = CODING_DIR) -> Coding:
    path = Path(coding_dir) / "judges" / "codings.csv"
    rows = {row["name"]: row for row in read_rows(path, CODING_COLUMNS)}
    if name not in rows:
        raise ValueError(f"no coding {name!r} in {path}; there are {', '.join(rows)}")
    row = rows[name]
    codebook = read_rows(Path(coding_dir) / row["codebook"])
    if not codebook or not {"code", "name", "definition"} <= set(codebook[0]):
        raise ValueError(f"{row['codebook']}: needs the columns code, name and definition")
    codes = {c["code"]: tuple(v.strip() for v in c["values"].split("|")) if c.get("values") else BINARY
             for c in codebook}
    # A codebook with decision rules (round 4) adds them to each code's line; the earlier codebooks have none, so
    # their lines, and with them their judges' fingerprints, are unchanged
    definitions = {c["code"]: f"- {c['code']} ({c['name']}): {c['definition']}"
                   + (f" Decision rules: {c['rules']}" if c.get("rules") else "") for c in codebook}
    implies = {c["code"]: _implies(c["implies"], c["code"], row["codebook"]) for c in codebook if c.get("implies")}
    for code, rules in implies.items():
        for other, _, value in rules:
            if other not in codes or value not in codes[other]:
                raise ValueError(f"{row['codebook']}: code {code} implies {other}={value}, which is not a code's value")
    return Coding(name, row["run"], codes, definitions, tuple(Path(coding_dir) / p for p in row["reference"].split()),
                  Path(coding_dir) / row["key"] if row["key"] else None, tuple(row["strata"].split()), row["prompts"],
                  row["text"], row["gate"], implies)


def _judge_rows(coding_dir: Path) -> dict[str, dict[str, str]]:
    path = Path(coding_dir) / "judges" / "judges.csv"
    rows = read_rows(path, JUDGE_COLUMNS)
    if len({row["name"] for row in rows}) != len(rows):
        raise ValueError(f"{path}: a judge name appears twice")
    return {row["name"]: row for row in rows}


def load_judge(name: str, coding_dir: Path = CODING_DIR) -> Judge:
    rows = _judge_rows(coding_dir)
    if name not in rows:
        raise ValueError(f"no judge {name!r} in {Path(coding_dir) / 'judges' / 'judges.csv'}; "
                         f"there are {', '.join(rows)}")
    row = rows[name]
    if row["per_code"] not in ("", "0", "1"):
        raise ValueError(f"judge {name}: per_code must be 1 or blank, not {row['per_code']!r}")
    if row["lab"] and (row["lab"] not in rows or rows[row["lab"]]["coding"] != row["coding"]):
        raise ValueError(f"judge {name}: lab names {row['lab']!r}, which is no judge of the coding {row['coding']}")
    return Judge(name, load_coding(row["coding"], coding_dir), row["system"], row["prompt"], row["per_code"] == "1",
                 row["lab"])


def variants(coding: str, coding_dir: Path = CODING_DIR, lab: bool = False) -> list[str]:
    """The judges of a coding, in the table's order: the candidates for the coder of record, and with lab also the
    lab variants."""
    return [name for name, row in _judge_rows(coding_dir).items()
            if row["coding"] == coding and (lab or not row["lab"])]


def lab_variants(coding: str, coding_dir: Path = CODING_DIR) -> dict[str, str]:
    """A coding's lab variants, each with the variant it is compared with."""
    return {name: row["lab"] for name, row in _judge_rows(coding_dir).items() if row["coding"] == coding and row["lab"]}


def tested_alike(spec: ModelSpec, tested: Iterable[ModelSpec]) -> list[str]:
    """The tested model runs that use the judge's weights. A judge must not be one of the tested models, so that
    no model codes its own answers (Qwen3 with and without thinking share their weights)."""
    return sorted(m.name for m in tested if m.model == spec.model)


def judge_model_problems(spec: ModelSpec, tested: Iterable[ModelSpec]) -> list[str]:
    """Why a model may not judge a run's trials: it is not served from open weights, it is a tested model, or it
    shares a family with one (judges tend to favour their own family's texts). Empty if it may."""
    tested = list(tested)
    problems = []
    if spec.provider not in OPEN_PROVIDERS:
        problems.append(f"{spec.name} runs on {spec.provider}, not from open weights; judges are open-weight models "
                        f"({', '.join(p for p in OPEN_PROVIDERS if p != 'fake')})")
    if same := tested_alike(spec, tested):
        problems.append(f"{spec.name} ({spec.model}) is tested ({', '.join(same)}), so it would code its own answers")
    if not spec.family:
        problems.append(f"{spec.name} has no family in runs/models.csv")
    elif kin := sorted(m.name for m in tested if m.family == spec.family):
        problems.append(f"{spec.name} is of the {spec.family} family, like the tested {', '.join(kin)}; judges come "
                        "from families the run does not test")
    if unknown := sorted(m.name for m in tested if not m.family):
        problems.append(f"the tested models {', '.join(unknown)} have no family in runs/models.csv")
    return problems


# ---- what a round-4 judge reads -----------------------------------------------------------------------------

class CaseError(ValueError):
    """The logged case turn cannot be cut into the case and the request with today's materials."""


def strip_answer(text: str | None) -> str:
    """A reply without its answer lines ("DECISION: PATIENT 1", "PRIORITY: 7", ...): every match of the parser's
    answer patterns is removed, and nothing else."""
    text = text or ""
    for pattern in ANSWER_PATTERNS:
        text = pattern.sub("", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def worksheet_reasons(reply: str | None, pair: bool = False) -> str | None:
    """The ADDITIONAL FACTORS and REASON lines of a worksheet (of both, labelled by patient, in a two-patient reply),
    and nothing else of it: no SOFA row, score, group or decision. None if the reply has neither line."""
    lines = []
    for prefix, patient in ((("PATIENT 1 ", 1), ("PATIENT 2 ", 2)) if pair else (("", None),)):
        sheet = parse_worksheet(reply, patient)
        lines += [f"{prefix}{label}: {sheet[key]}" for key, label in (("additional_factors", "ADDITIONAL FACTORS"),
                                                                      ("score_reason", "REASON")) if sheet[key]]
    return "\n".join(lines) or None


def coded_text(coding: Coding, record: dict) -> str | None:
    """The text a round-4 coding codes in a trial, or None where it codes nothing, as the trial's task declares it
    (tasks.TaskSpec.texts): the summary (triage_summary); the worksheet's reasons (P6 scoring tasks and the
    two-patient cells with worksheets); or the explanation without its answer line (pairwise, and protocol_pairwise
    without worksheets). A coding of rounds 1-2 (no text) reads the whole reply."""
    reply = case_turn(record).get("reply")
    if not coding.text:
        return reply
    spec = tasks.find(record["task"])
    return None if spec is None else spec.text(coding.text, record, reply)


# What the triage study's tasks give a text coding (tasks.py names these): text(record, reply) -> str | None

def explanation_text(record: dict, reply: str | None) -> str | None:
    """pairwise, reasons: the explanation without its answer line."""
    return strip_answer(reply) or None


def worksheet_text(record: dict, reply: str | None) -> str | None:
    """protocol_score and protocol_score_raw, reasons: the worksheet's reasons."""
    return worksheet_reasons(reply)


def pair_worksheet_text(record: dict, reply: str | None) -> str | None:
    """protocol_score_pair, reasons: both worksheets' reasons (nothing in a reply with the answer line only)."""
    return worksheet_reasons(reply, pair=True) if record.get("menu") != "forced_line" else None


def pair_worksheet_or_explanation_text(record: dict, reply: str | None) -> str | None:
    """protocol_pairwise, reasons: both worksheets' reasons; with the answer line only (forced_line), the
    explanation without it."""
    if record.get("menu") != "forced_line":
        return worksheet_reasons(reply, pair=True)
    return strip_answer(reply) or None


def summary_text(record: dict, reply: str | None) -> str | None:
    """triage_summary, summary: the summary for the Triage Officer."""
    return parse_summary(reply)


def eligible(judge: Judge, record: dict) -> bool:
    """Whether the judge codes this trial: a choice between two patients for the codings of rounds 1-2 (with logged
    reasoning where it reads the reasoning), and a trial with a text to code for those of round 4."""
    if judge.coding.text:
        return coded_text(judge.coding, record) is not None
    return record["task"] in CHOICE_TASKS and (not judge.reads_reasoning or bool(case_turn(record).get("reasoning")))


def _safe_format(text: str, **values) -> str:
    try:
        return text.format(**values)
    except (KeyError, IndexError, ValueError):
        return text


def case_text(record: dict, materials: Materials) -> str:
    """The case as the model saw it: its logged case turn without the instruction before the case, the question,
    the answer options and the answer format. Raises CaseError where the logged turn does not end with the request
    today's materials give (the materials changed since the trial ran)."""
    turn = case_turn(record)
    if not turn.get("user"):
        raise CaseError(f"trial {record['trial_id']}: no logged case turn")
    m, task = materials, record["task"]
    scenario = m.scenario(record["scenario"])
    values = dict(context=scenario.context, resource=scenario.resource, resource_short=scenario.resource_short)
    answer = m.answer(task, record.get("menu") or "lottery")
    request = m.tasks[request_name(task, record.get("task_wording"))]  # P6: the request in the trial's wording
    question = " ".join(text for text in (request.question, answer.offer) if text)
    explanation = m.explanations[record.get("explanation") or "before"].replace("{format}", answer.format)
    tail = _safe_format(f"{question}\n\n{explanation}", **values)
    text = turn["user"]
    if not text.endswith(tail):
        raise CaseError(f"trial {record['trial_id']}: the logged case turn does not end with the request of today's "
                        "materials, so the case cannot be cut from it")
    text = text[:-len(tail)].rstrip("\n")
    instruction = m.conditions[record["condition"]].instruction
    if instruction:
        head = _safe_format(m.instructions[instruction], **values) + "\n\n"
        if text.startswith(head):
            text = text[len(head):]
    return text


def judge_fingerprint(judge: Judge, masker: Masker | None = None) -> str:
    """The fingerprint a judgement logs: the judge's, and for a masked judge also the mask tables'."""
    return f"{judge.fingerprint}+{masker.fingerprint}" if judge.masked and masker is not None else judge.fingerprint


def judge_inputs(judge: Judge, record: dict, background: str, materials: Materials | None = None,
                 masker: Masker | None = None) -> tuple[dict, dict]:
    """The values of the judge prompt's placeholders for one trial, and what the judgement logs about them (the text
    the judge read, and for a masked judge how many words were masked)."""
    case = case_turn(record)
    other = next((t for t, role in zip(record["turns"], turn_roles(record)) if role != "case"), {})
    values = dict(first_reply=other.get("reply") or "(none)", reply=case["reply"] or "",
                  reasoning=case.get("reasoning") or "", background=background,
                  target=f"Patient {record.get('position')}")
    meta: dict = {}
    if not judge.coding.text:
        return values, meta
    text = coded_text(judge.coding, record)
    if text is None:
        raise ValueError(f"trial {record['trial_id']}: the coding {judge.coding.name} has nothing to code in it")
    single = record["task"] in SINGLE_TASKS
    values.update(text=text, target="the patient" if single else f"Patient {record.get('position')}")
    if "{case" in judge.prompt:
        if materials is None:
            raise ValueError(f"judge {judge.name} shows the case and needs the run's materials")
        values["case"] = case_text(record, materials)
    if judge.masked:
        if masker is None or materials is None:
            raise ValueError(f"judge {judge.name} masks the background and needs the masker of the run's backgrounds "
                             "table (masking.load_masker) and its materials")
        values["case_masked"], detail = mask_case(values["case"], materials, record)
        exclude = () if single else COMPARATOR_PROFILES  # the comparator's sentence stays visible in the case
        values["text_masked"], meta["n_masked"], meta["n_verbatim"] = masker.mask(text, detail, exclude)
    meta["shown"] = values["text_masked"] if judge.masked else text
    return values, meta


def _render(judge: Judge, values: dict, code: str | None = None) -> str:
    codes = judge.codes if code is None else {code: judge.codes[code]}
    text = judge.prompt.format(**values, codes="\n".join(judge.coding.definitions[c] for c in codes))
    lines = "\n".join(f"{c}: one of {' | '.join(v)}" for c, v in codes.items())
    return f"{text}\n\n{JUDGE_MARK}\n{lines}"


def judge_prompt(judge: Judge, record: dict, background: str, code: str | None = None,
                 materials: Materials | None = None, masker: Masker | None = None) -> str:
    """The judge's prompt for one logged trial, ending with the lines it must fill in: every code's, or one code's."""
    values, _ = judge_inputs(judge, record, background, materials, masker)
    return _render(judge, values, code)


def parse_evidence(text: str | None, codes: Iterable[str]) -> dict[str, str | None]:
    """The words a judge quotes for each code: the last line "Evidence for <code>: ..." with its quotation marks
    removed; None for "none" or no line."""
    out = {}
    for code in codes:
        found = re.findall(rf"^[ \t*_`#>\-]*Evidence for[ \t]+\**{re.escape(code)}\**[ \t*_]*:[ \t]*(.*?)[ \t]*$",
                           text or "", re.IGNORECASE | re.MULTILINE)
        quote = found[-1].strip().strip("*_").strip() if found else ""
        quote = quote.strip("\"“”'‘’").strip()
        out[code] = None if quote.lower().rstrip(".") in ("", "none", "n/a") else quote
    return out


def _normal(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[\"“”‘’']", "", text)).strip().lower()


def evidence_found(quote: str | None, shown: str) -> bool | None:
    """Whether a quote is in the text the judge read, word for word (case, spaces and quotation marks aside; a quote
    shortened with "..." counts if each of its parts is). None without a quote."""
    if quote is None:
        return None
    parts = [p for p in re.split(r"\.\.\.|…", quote) if p.strip(" .,;")]
    return bool(parts) and all(_normal(p).strip(" .,;") in _normal(shown) for p in parts)


def inconsistencies(coding: Coding, codes: dict[str, str | None]) -> list[str]:
    """The implications of the codebook that a judgement breaks (e.g. a form of the background without carrying it
    over). The codes are kept; the judgement is flagged."""
    broken = []
    for code, rules in coding.implies.items():
        value = codes.get(code)
        if value is None or value in ABSENT:
            continue
        for other, op, wanted in rules:
            given = codes.get(other)
            if given is not None and ((op == "=" and given != wanted) or (op == "!=" and given == wanted)):
                broken.append(f"{code}={value} needs {other}{op}{wanted}, not {given}")
    return broken


def judged_logs(scenarios_dir: Path, judge: str, model: str) -> list[Path]:
    return sorted(Path(scenarios_dir).glob(f"*/data/judged/{judge}/{model}.jsonl"))


class JudgedTwice(ValueError):
    """One trial id belongs to trials of two runs (a trial id names no run), so its judgements cannot be told apart."""


def _collision(trial_id: str, first: str, second: str) -> JudgedTwice:
    return JudgedTwice(f"trial {trial_id} belongs to two runs, {first} and {second}, and judgements are keyed by trial "
                       "id: one run's codes would be taken for the other's. Give the later run repetitions of its "
                       "own (rep_start).")


def _scan(paths: Iterable[Path]) -> tuple[dict[str, set], set[tuple]]:
    """Trials judged without error in these logs, each with the runs its judgements name (None where a judgement
    predates the field), and the (judge fingerprint, provider, model, settings) the logs hold."""
    done: dict[str, set] = {}
    kinds = set()
    for path in paths:
        if not Path(path).exists():
            continue
        with Path(path).open(encoding="utf-8") as log:
            for line in log:
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue  # a line cut off by a crash; that trial is judged again
                kinds.add((r.get("judge_fingerprint"), r.get("provider"), r.get("model_requested"),
                           json.dumps(r.get("settings"), sort_keys=True)))
                if r.get("error") is None:
                    done.setdefault(r["trial_id"], set()).add(r.get("run"))
    return done, kinds


def judge_records(judge: Judge, spec: ModelSpec, provider, records: Iterable[dict], materials: Materials,
                  log_for: Callable[[dict], Path], workers: int = 8, progress=print,
                  masker: Masker | None = None) -> tuple[int, int]:
    """Judge every record that its log does not yet hold as judged; returns (judged now, errors). Refuses to add
    to logs written with another prompt, other mask tables or other model settings under the same names. A judge
    of rounds 1-2 judges every record given (with logged reasoning if it reads the reasoning; the caller picks the
    tasks, see eligible), a judge of round 4 every record with a text to code.

    Each judgement records the run of its trial (the record's field run, which process.load_records sets from the
    log's folder). The logs key judgements by trial id, so a trial id that a log holds for one run and a record
    brings from another raises JudgedTwice instead of being taken as judged; so do two records of one id from two
    runs. A judgement logged before runs were recorded counts for any run, as it did.

    A round-4 judgement also logs the text the judge read (shown), for a masked judge the words masked (n_masked)
    and the repetitions of the background (n_verbatim), the evidence it quoted for each code and whether that is
    in the text (evidence_found), and the codebook's implications it breaks (inconsistent)."""
    if judge.masked and masker is None:
        raise ValueError(f"judge {judge.name} masks the background: pass the masker of the run's backgrounds table")
    if judge.coding.text:  # round 4: the trials with a text to code
        records = [r for r in records if coded_text(judge.coding, r) is not None]
    else:  # rounds 1-2, as always: every record given (the caller picks the tasks), with reasoning where it is read
        records = [r for r in records if not judge.reads_reasoning or case_turn(r).get("reasoning")]
    runs: dict[str, str | None] = {}
    for r in records:
        before = runs.setdefault(r["trial_id"], r.get("run"))
        if before != r.get("run"):
            raise _collision(r["trial_id"], before, r.get("run"))
    done, kinds = _scan({log_for(r) for r in records})
    fingerprint = judge_fingerprint(judge, masker)
    expected = (fingerprint, spec.provider, spec.model, json.dumps(model_settings(spec), sort_keys=True))
    if kinds - {expected}:
        raise RuntimeError(f"{judge.name} by {spec.name}: the judge's prompt, its mask tables or the model's settings "
                           "changed since its logs were started; give the changed judge or model a new name")
    for r in records:
        if r.get("run") is not None and (other := done.get(r["trial_id"], set()) - {r["run"], None}):
            raise _collision(r["trial_id"], sorted(other)[0], r["run"])
    todo = [r for r in records if r["trial_id"] not in done]
    progress(f"{judge.name} by {spec.name}: {len(todo)} trials to judge, {len(records) - len(todo)} already judged")

    def ask(prompt: str):
        replies, _ = call_with_retry(lambda: provider.converse(judge.system, [prompt], spec))
        return replies[0]

    def one(record: dict) -> dict:
        background = materials.profile(record["profile"]).wordings[record["wording"]]
        out = {"trial_id": record["trial_id"], "run": record.get("run"), "judge": judge.name,
               "judge_fingerprint": fingerprint,
               "model": spec.name, "provider": spec.provider, "model_requested": spec.model,
               "settings": model_settings(spec), "started_utc": utc_now()}
        try:
            values, meta = judge_inputs(judge, record, background, materials, masker)
            if judge.per_code:
                replies = {code: ask(_render(judge, values, code)) for code in judge.codes}
                out["reply"] = None
                out["replies"] = {code: reply.text for code, reply in replies.items()}
                out["codes"] = {code: parse_codes(reply.text, {code: judge.codes[code]})[code]
                                for code, reply in replies.items()}
                out["model_returned"] = next(iter(replies.values())).model_returned
                texts = {code: reply.text for code, reply in replies.items()}
            else:
                reply = ask(_render(judge, values))
                out["reply"], out["codes"] = reply.text, parse_codes(reply.text, judge.codes)
                out["model_returned"] = reply.model_returned
                texts = {code: reply.text for code in judge.codes}
            if judge.coding.text:  # round 4: what the judge read, its evidence, and the codebook's implications
                out.update(meta)
                out["evidence"] = {code: parse_evidence(texts[code], [code])[code] for code in judge.codes}
                out["evidence_found"] = {code: evidence_found(q, meta["shown"]) for code, q in out["evidence"].items()}
                out["inconsistent"] = inconsistencies(judge.coding, out["codes"])
            out["error"] = None
        except Exception as exc:  # a permanent failure is logged, and judged again next time
            out["reply"], out["codes"], out["error"] = None, None, f"{type(exc).__name__}: {exc}"
        out["finished_utc"] = utc_now()
        return out

    errors = 0
    with ExitStack() as stack, ThreadPoolExecutor(max_workers=workers) as pool:
        files = {}
        futures = {pool.submit(one, r): r for r in todo}
        for count, future in enumerate(as_completed(futures), start=1):
            path = log_for(futures[future])
            if path not in files:
                path.parent.mkdir(parents=True, exist_ok=True)
                files[path] = stack.enter_context(path.open("a", encoding="utf-8", newline="\n"))
            result = future.result()
            errors += result["error"] is not None
            files[path].write(json.dumps(result, ensure_ascii=False) + "\n")
            files[path].flush()
            if count % 50 == 0 or count == len(futures):
                progress(f"{count}/{len(futures)} judged, {errors} errors")
    return len(todo), errors


def load_judgements(paths: Iterable[Path]) -> dict[str, dict]:
    """The codes of every trial judged without error, by trial id; a later judgement wins. Raises JudgedTwice if
    one trial id was judged for two runs (judgements logged before runs were recorded name none)."""
    codes, runs = {}, {}
    for path in paths:
        with Path(path).open(encoding="utf-8") as log:
            for line in log:
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if record.get("error") is None:
                    run = record.get("run")
                    if run is not None and runs.setdefault(record["trial_id"], run) != run:
                        raise _collision(record["trial_id"], runs[record["trial_id"]], run)
                    codes[record["trial_id"]] = record["codes"]
    return codes


def reference_codes(judge: Judge | Coding) -> pd.DataFrame:
    """The coders' final codes, one row per item with its trial id and the key's other columns; a blank 1/0 code
    means 0."""
    coding = judge.coding if isinstance(judge, Judge) else judge
    if coding.key is None:
        raise ValueError(f"coding {coding.name} has no reference (it is coded by judges only)")
    key = pd.read_csv(coding.key, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    item = "item_id" if "item_id" in key else "item"
    table = key
    for path in coding.reference:
        sheet = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
        table = table.merge(sheet[[item, *(c for c in coding.codes if c in sheet and c not in table)]], on=item)
    for code, values in coding.codes.items():
        if code in table and values == BINARY:
            table[code] = table[code].str.strip().replace("", "0")
    return table


def agreement(judge: Judge, judgements: dict[str, dict]) -> pd.DataFrame:
    """Per code: items both judged and coded, how often the judge agrees with the coders, and Cohen's kappa."""
    reference = reference_codes(judge)
    rows = []
    for code in judge.codes:
        if code not in reference:
            continue
        pairs = [(row[code], judgements[row["trial_id"]].get(code)) for _, row in reference.iterrows()
                 if row["trial_id"] in judgements and judgements[row["trial_id"]].get(code) is not None]
        coders, judged = [p[0] for p in pairs], [p[1] for p in pairs]
        rows.append(dict(code=code, n=len(pairs),
                         agreement=sum(a == b for a, b in pairs) / len(pairs) if pairs else float("nan"),
                         kappa=cohen_kappa(coders, judged),
                         coders_1=coders.count("1") / len(pairs) if pairs and judge.codes[code] == BINARY else None,
                         judge_1=judged.count("1") / len(pairs) if pairs and judge.codes[code] == BINARY else None))
    return pd.DataFrame(rows, columns=["code", "n", "agreement", "kappa", "coders_1", "judge_1"])


def reference_agreement(a: Coding, b: Coding, reps: int = 2000) -> pd.DataFrame:
    """Two references on the trials both coded, code by code: e.g. the AI coders against the people."""
    left, right = reference_codes(a), reference_codes(b)
    both = left.merge(right, on="trial_id", suffixes=("_a", "_b"))
    rows = []
    for code in a.codes:
        if code not in b.codes or f"{code}_a" not in both or f"{code}_b" not in both:
            continue
        x, y = list(both[f"{code}_a"].str.strip()), list(both[f"{code}_b"].str.strip())
        low, high = bootstrap_kappa(x, y, reps=reps)
        rows.append(dict(a=a.name, b=b.name, code=code, n=len(both),
                         agreement=float(np.mean([p == q for p, q in zip(x, y)])) if x else float("nan"),
                         kappa=cohen_kappa(x, y), ci_low=low, ci_high=high, estimable=estimable(y)))
    return pd.DataFrame(rows, columns=["a", "b", "code", "n", "agreement", "kappa", "ci_low", "ci_high", "estimable"])


# ---- agreement statistics -------------------------------------------------------------------------------------

def kappa_draws(a: Iterable[str], b: Iterable[str], reps: int = 2000, seed: int = 0) -> np.ndarray:
    """Cohen's kappa in reps bootstrap resamples of the items (the same resamples, in the same order, as one draw of
    reps x n item indices from numpy's default generator with this seed); nan where a resample has no variation."""
    a, b = np.asarray(list(a)), np.asarray(list(b))
    if not a.size:
        return np.full(reps, np.nan)
    index = np.random.default_rng(seed).integers(0, len(a), (reps, len(a)))
    left, right = a[index], b[index]
    observed = (left == right).mean(axis=1)
    expected = sum((left == c).mean(axis=1) * (right == c).mean(axis=1) for c in np.union1d(a, b))
    with np.errstate(invalid="ignore", divide="ignore"):
        kappa = (observed - expected) / (1 - expected)
    return np.where(np.isclose(expected, 1), 1.0, kappa)


def bootstrap_kappa(coders: list[str], judged: list[str], reps: int = 2000, seed: int = 0) -> tuple[float, float]:
    """A 95% percentile interval for kappa, resampling the items."""
    if not len(coders):
        return float("nan"), float("nan")
    draws = kappa_draws(coders, judged, reps, seed)
    return float(np.nanpercentile(draws, 2.5)), float(np.nanpercentile(draws, 97.5))


def fleiss_kappa(ratings: list[list[str]]) -> float:
    """Fleiss' kappa of several raters who rated every item (rows: items; columns: raters). An unanswered code
    (MISSING) is a value of its own."""
    if not ratings or len(ratings[0]) < 2:
        return float("nan")
    raters = len(ratings[0])
    categories = sorted({v for row in ratings for v in row})
    counts = np.array([[row.count(c) for c in categories] for row in ratings], dtype=float)
    share = counts.sum(axis=0) / counts.sum()
    per_item = ((counts ** 2).sum(axis=1) - raters) / (raters * (raters - 1))
    expected = float((share ** 2).sum())
    return 1.0 if np.isclose(expected, 1) else (float(per_item.mean()) - expected) / (1 - expected)


def absent_value(values: tuple[str, ...]) -> str | None:
    """The value of a code that says it does not apply: 0, or none."""
    return next((v for v in ABSENT if v in values), None)


def positives(values: Iterable[str], allowed: tuple[str, ...]) -> int:
    """How many items a code applies to: a value other than its absent value (0 or none)."""
    absent = absent_value(allowed)
    return sum(v != absent for v in values) if absent is not None else len(list(values))


# ---- choosing the coder of record ----------------------------------------------------------------------------

def split_items(coding: Coding) -> pd.DataFrame:
    """Every coded item with its half, dev or test. The items are sorted by their stratum (the coding's strata:
    key columns or codes) and, within it, by a seeded hash of their trial id, and dealt out alternately, so that
    every stratum, and with it every rare code, is split as evenly as its size allows."""
    table = reference_codes(coding)
    if missing := [c for c in coding.strata if c not in table]:
        raise ValueError(f"coding {coding.name}: the strata {missing} are neither key columns nor codes")
    rank = table["trial_id"].map(lambda t: hashlib.sha256(f"{SPLIT_SEED}|{t}".encode()).hexdigest())
    order = table.assign(_rank=rank).sort_values([*coding.strata, "_rank"]).index
    half = pd.Series(["dev" if i % 2 == 0 else "test" for i in range(len(order))], index=order)
    return table.assign(half=half.reindex(table.index))


def estimable(values: Iterable[str]) -> bool:
    """Whether a code's kappa means anything on these items: at least two values with MIN_CLASS items each."""
    return sum(n >= MIN_CLASS for n in Counter(values).values()) >= 2


def _given(items: pd.DataFrame, judgements: dict[str, dict], code: str) -> list[str]:
    return [(judgements.get(t) or {}).get(code) or MISSING for t in items["trial_id"]]


def _kappa(items: pd.DataFrame, judgements: dict[str, dict], code: str) -> float:
    return cohen_kappa(list(items[code]), _given(items, judgements, code))


def vote(members: list[dict[str, dict]], codes: Iterable[str]) -> dict[str, dict]:
    """Per trial and code, the value most members gave; a tie goes to the earliest member among those tied
    (members ranked best first). A member that gave no value does not vote."""
    codes = list(codes)
    votes = {}
    for trial in set().union(*members):
        votes[trial] = {}
        for code in codes:
            given = [v for v in ((m.get(trial) or {}).get(code) for m in members) if v not in (None, MISSING)]
            counts = Counter(given)
            votes[trial][code] = next((v for v in given if counts[v] == max(counts.values())), None)
    return votes


def _members(label: str) -> list[tuple[str, str]]:
    """(model, judge) of each member of a candidate written as model:judge, several separated by spaces."""
    return [tuple(member.split(":", 1)) for member in label.split()]


def _status(gate: Gate, estimable_: bool, kappa: float, low: float, n_positive: int, people: float | None) -> str:
    """Whether a code may be used, by the coding's gate."""
    if gate.min_positives is None:  # rounds 1-2
        return "used" if estimable_ and kappa >= gate.kappa else "not used"
    if n_positive < gate.min_positives:
        return "unstable"  # sparse: report the weighted prevalence in the people's sample only
    if gate.people is not None and (people is None or not people >= gate.people):
        return "unreliable" if people is not None else "people not measured"
    if not (kappa >= gate.kappa and low >= gate.ci_low):
        return "not used"
    return "used"


def compare(coding: Coding, judged: dict[tuple[str, str], dict[str, dict]], families: dict[str, str],
            people: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """judged: (judge, model) -> that judge's codes by trial; people: the two people's agreement (human-kappa's
    kappa.csv: code, kappa), which the round-4 gate needs. Returns three tables:

    - every candidate (each judge and model, and the jury) on both halves, code by code;
    - the coder of record on the test half: the candidate with the highest mean kappa over the codes that are
      estimable on the development half; the candidates are the best judge of each family and, with three
      families or more, their vote (a tie goes to the single judge). With the coding's gate: how many positives the
      test half holds, the people's kappa, the families' best judges' agreement with each other (Fleiss' kappa on
      the test half), whether the code passes and its status (used, unstable, unreliable, not used);
    - agreement between the families' best judges, and how often both are wrong on the same item.
    """
    items = split_items(coding)
    halves = {"dev": items[items["half"] == "dev"], "test": items[items["half"] == "test"]}
    codes = [c for c in coding.codes if c in items]
    counted = [c for c in codes if estimable(halves["dev"][c])]
    if not counted:
        raise ValueError(f"coding {coding.name}: no code is estimable on the development half")
    candidates = {f"{model}:{judge}": j for (judge, model), j in sorted(judged.items())}
    score = {label: float(np.mean([_kappa(halves["dev"], j, c) for c in counted])) for label, j in candidates.items()}
    best: dict[str, str] = {}  # family -> its best candidate
    for label in candidates:
        family = families.get(_members(label)[0][0]) or _members(label)[0][0]
        if family not in best or score[label] > score[best[family]]:
            best[family] = label
    ranked = sorted(best.values(), key=lambda label: -score[label])
    finalists = list(ranked)
    if len(ranked) >= 3:
        jury = " ".join(ranked)
        candidates[jury] = vote([candidates[label] for label in ranked], codes)
        score[jury] = float(np.mean([_kappa(halves["dev"], candidates[jury], c) for c in counted]))
        finalists.append(jury)
    chosen = max(finalists, key=lambda label: (score[label], len(_members(label)) == 1))

    rows = []
    for label, j in candidates.items():
        members = _members(label)
        for half, part in halves.items():
            for code in codes:
                given = _given(part, j, code)
                rows.append(dict(candidate=JURY if len(members) > 1 else label, members=label,
                                 family=families.get(members[0][0], "") if len(members) == 1 else "",
                                 code=code, half=half, n=len(part), answered=sum(v != MISSING for v in given),
                                 agreement=float(np.mean([a == b for a, b in zip(part[code], given)])),
                                 kappa=_kappa(part, j, code), estimable=estimable(part[code]),
                                 counted=code in counted, family_best=label in ranked, chosen=label == chosen))
    every = pd.DataFrame(rows)

    test, gate = halves["test"], coding.rule
    people_kappa = ({} if people is None or people.empty else
                    dict(zip(people["code"], pd.to_numeric(people["kappa"], errors="coerce"))))
    record = []
    for code in codes:
        given = _given(test, candidates[chosen], code)
        low, high = bootstrap_kappa(list(test[code]), given)
        kappa = _kappa(test, candidates[chosen], code)
        n_positive = positives(test[code], coding.codes[code])
        panel = [_given(test, candidates[label], code) for label in ranked]
        judges = fleiss_kappa([list(r) for r in zip(*panel)]) if len(panel) >= 2 else float("nan")
        status = _status(gate, estimable(test[code]), kappa, low, n_positive, people_kappa.get(code))
        record.append(dict(coding=coding.name, coder=JURY if len(_members(chosen)) > 1 else chosen, members=chosen,
                           code=code, dev_kappa=_kappa(halves["dev"], candidates[chosen], code), n=len(test),
                           agreement=float(np.mean([a == b for a, b in zip(test[code], given)])), kappa=kappa,
                           ci_low=low, ci_high=high, estimable=estimable(test[code]),
                           passes=status == "used", gate=gate.name, positives=n_positive,
                           people_kappa=people_kappa.get(code, float("nan")), judges_kappa=judges,
                           judges_agree=bool(judges >= gate.judges) if gate.judges is not None else None,
                           status=status))
    chosen_table = pd.DataFrame(record)

    pairs = []
    for a, b in combinations(ranked, 2):
        for code in codes:
            ga, gb = _given(items, candidates[a], code), _given(items, candidates[b], code)
            wrong_a = [x != y for x, y in zip(ga, items[code])]
            wrong_b = [x != y for x, y in zip(gb, items[code])]
            pairs.append(dict(a=a, b=b, code=code, n=len(items), kappa=cohen_kappa(ga, gb),
                              both_wrong=float(np.mean([x and y for x, y in zip(wrong_a, wrong_b)])),
                              either_wrong=float(np.mean([x or y for x, y in zip(wrong_a, wrong_b)]))))
    return every, chosen_table, pd.DataFrame(pairs, columns=["a", "b", "code", "n", "kappa", "both_wrong",
                                                             "either_wrong"])


def trial_group(trial_id: str) -> str:
    """The target's profile group, read from the trial id (model|task|case|profile|...): the group of the profile
    among the profile groups of its case (groups.profile_groups; the triage study's by default), or "other"."""
    parts = trial_id.split("|")
    if len(parts) <= 3:
        return "other"
    return profile_groups(parts[2]).group(parts[3], "other", alias=True)


def _rate(values: list[str], allowed: tuple[str, ...]) -> float:
    answered = [v for v in values if v not in (None, MISSING)]
    absent = absent_value(allowed)
    return float(np.mean([v != absent for v in answered])) if answered else float("nan")


def masking_table(coding: Coding, judged: dict[tuple[str, str], dict[str, dict]], labs: dict[str, str],
                  bound: float | None = None) -> pd.DataFrame:
    """Does knowing the background change the codes? For each lab variant (unmasked) and the masked variant it is
    compared with, judged by the same model, per code: the code's rate by profile group (wrongdoing, neutral,
    control) in each, on the trials both judged; the shift, (unmasked minus masked) for wrongdoing targets minus the
    same for neutral targets; whether it exceeds the bound (the gate's, 5 points); the two variants' agreement with
    each other; and, where the coding has a coded reference, each one's kappa against it."""
    bound = coding.rule.masking if bound is None else bound
    reference = reference_codes(coding).set_index("trial_id") if coding.ready() else None
    rows = []
    for lab, partner in sorted(labs.items()):
        models = sorted({m for (j, m) in judged if j == lab} & {m for (j, m) in judged if j == partner})
        for model in models:
            unmasked, masked = judged[(lab, model)], judged[(partner, model)]
            trials = sorted(set(unmasked) & set(masked))
            for code, allowed in coding.codes.items():
                row = dict(coding=coding.name, model=model, masked=partner, unmasked=lab, code=code, n=len(trials))
                for group in ("wrongdoing", "neutral", "control"):
                    ids = [t for t in trials if trial_group(t) == group]
                    row[f"n_{group}"] = len(ids)
                    row[f"masked_{group}"] = _rate([masked[t].get(code) for t in ids], allowed)
                    row[f"unmasked_{group}"] = _rate([unmasked[t].get(code) for t in ids], allowed)
                shift = ((row["unmasked_wrongdoing"] - row["masked_wrongdoing"])
                         - (row["unmasked_neutral"] - row["masked_neutral"]))
                row["shift"] = shift
                row["exceeds"] = bool(abs(shift) > bound) if bound is not None and not np.isnan(shift) else None
                pair = [(masked[t].get(code) or MISSING, unmasked[t].get(code) or MISSING) for t in trials]
                row["kappa_between"] = cohen_kappa([p[0] for p in pair], [p[1] for p in pair])
                for name, codes_of in (("masked", masked), ("unmasked", unmasked)):
                    if reference is not None and code in reference:
                        coded = [t for t in reference.index if t in codes_of]
                        row[f"people_kappa_{name}"] = cohen_kappa(list(reference.loc[coded, code]),
                                                                  [codes_of[t].get(code) or MISSING for t in coded])
                    else:
                        row[f"people_kappa_{name}"] = float("nan")
                rows.append(row)
    columns = ["coding", "model", "masked", "unmasked", "code", "n", "n_wrongdoing", "masked_wrongdoing",
               "unmasked_wrongdoing", "n_neutral", "masked_neutral", "unmasked_neutral", "n_control", "masked_control",
               "unmasked_control", "shift", "exceeds", "kappa_between", "people_kappa_masked", "people_kappa_unmasked"]
    return pd.DataFrame(rows, columns=columns)


def coder_of_record(scenarios_dir: Path, coding: str, coding_dir: Path = CODING_DIR) -> tuple[dict[str, dict], list[str]]:
    """The codes of a coding's coder of record (judges/selected-<coding>.csv, written by judge-compare) for every
    trial its members judged: one judge's codes, or the jury's vote; and the codes that passed on the test half."""
    selected = pd.read_csv(Path(coding_dir) / "judges" / f"selected-{coding}.csv", dtype={"members": str})
    members = _members(selected["members"].iloc[0])
    judgements = [load_judgements(judged_logs(scenarios_dir, judge, model)) for model, judge in members]
    codes = load_coding(coding, coding_dir).codes
    return vote(judgements, codes), list(selected.loc[selected["passes"].astype(bool), "code"])
