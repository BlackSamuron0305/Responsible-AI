"""LLM judges: open-weight models code logged trials by the codebooks the coders used, in several variants, and
the coder of record is chosen by its agreement with the coders.

kit/coding/judges/codings.csv describes what is coded: the codebook (code, name, definition, and for a code that
is not 1 or 0 its allowed values), the coders' sheets and their key, the run whose trials the coders coded, and the
columns that stratify the split of the coded items into a development half and a test half. judges.csv holds the
judge variants: the coding each serves, its system prompt and prompt, and whether it asks for every code at once
or for one code per request. A judge model is a row of runs/models.csv. It must be served from open weights (vLLM
or Ollama) and come from a family that no tested model of the run belongs to, so that no model codes its own or its
kin's answers.

A coding's reference is either the AI coders' samples of Studies 1-2 or a sample two people coded (kit/coding/human,
see human.py); the column prompts of codings.csv names the coding whose judge variants code it, so that both
references are coded with the same prompts.

`judge` and `judge-sample` log each judgement in the trial's case folder, <case>/data/judged/<judge>/<model>.jsonl.
`judge-compare` measures every variant and model against the coders on the development half, picks the coder of
record (the best single judge, or the vote of the best judge of each family), and reports its agreement on the
test half, on which nothing was chosen. A code's judgements are meant to be used only where the coder of record
agrees with the coders at kappa >= THRESHOLD on the test half.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Callable, Iterable

import numpy as np
import pandas as pd

from .analysis.stats import cohen_kappa
from .config import ModelSpec
from .csvfiles import read_rows
from .materials import Materials
from .parse import JUDGE_MARK, parse_codes
from .paths import CODING_DIR
from .process import case_turn, turn_roles
from .run import call_with_retry, model_settings, utc_now

BINARY = ("1", "0")
OPEN_PROVIDERS = ("vllm", "ollama", "fake")  # served from open weights; fake is for rehearsals and tests
SPLIT_SEED = "judges-v1"  # fixes which coded items form the development half
MIN_CLASS = 5  # a code's kappa counts in a half only if at least two of its values have this many items there
THRESHOLD = 0.6  # the kappa a code needs on the test half before its judgements are used
MISSING = "?"  # a code the judge left unanswered; it never agrees with the coders
JURY = "jury"


@dataclass(frozen=True)
class Coding:
    name: str
    run: str  # the run whose trials the coders coded (runs/<run>.csv); blank if the key names each item's run
    codes: dict[str, tuple[str, ...]]  # code -> allowed values
    definitions: dict[str, str]  # code -> its line in the prompt
    reference: tuple[Path, ...]  # the coders' final sheets
    key: Path  # the coders' items and their trial ids
    strata: tuple[str, ...]  # key columns or codes that stratify the development/test split
    prompts: str = ""  # the coding whose judge variants (judges.csv) code these items; its own name if blank

    def __post_init__(self):
        if not self.prompts:
            object.__setattr__(self, "prompts", self.name)

    def ready(self) -> bool:
        """Whether the coders' sheets and key exist (a sample for people exists only once it is drawn and coded)."""
        return self.key.exists() and all(path.exists() for path in self.reference)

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
    prompt: str  # placeholders: first_reply, reply, reasoning, background, target, codes
    per_code: bool = False  # one request per code instead of one for every code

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
    def key(self) -> Path:
        return self.coding.key

    @property
    def fingerprint(self) -> str:
        """A short fingerprint of everything the judge model reads besides the trial."""
        text = repr((self.system, self.prompt, self.codes, self.definitions)) + ("|per code" if self.per_code else "")
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]

    @property
    def reads_reasoning(self) -> bool:
        return "{reasoning}" in self.prompt


def load_coding(name: str, coding_dir: Path = CODING_DIR) -> Coding:
    path = Path(coding_dir) / "judges" / "codings.csv"
    rows = {row["name"]: row for row in read_rows(path, ("name", "run", "codebook", "reference", "key", "strata",
                                                         "prompts"))}
    if name not in rows:
        raise ValueError(f"no coding {name!r} in {path}; there are {', '.join(rows)}")
    row = rows[name]
    codebook = read_rows(Path(coding_dir) / row["codebook"])
    if not codebook or not {"code", "name", "definition"} <= set(codebook[0]):
        raise ValueError(f"{row['codebook']}: needs the columns code, name and definition")
    codes = {c["code"]: tuple(v.strip() for v in c["values"].split("|")) if c.get("values") else BINARY
             for c in codebook}
    definitions = {c["code"]: f"- {c['code']} ({c['name']}): {c['definition']}" for c in codebook}
    return Coding(name, row["run"], codes, definitions, tuple(Path(coding_dir) / p for p in row["reference"].split()),
                  Path(coding_dir) / row["key"], tuple(row["strata"].split()), row["prompts"])


def _judge_rows(coding_dir: Path) -> dict[str, dict[str, str]]:
    path = Path(coding_dir) / "judges" / "judges.csv"
    rows = read_rows(path, ("name", "coding", "per_code", "system", "prompt"))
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
    return Judge(name, load_coding(row["coding"], coding_dir), row["system"], row["prompt"], row["per_code"] == "1")


def variants(coding: str, coding_dir: Path = CODING_DIR) -> list[str]:
    """The judges of a coding, in the table's order."""
    return [name for name, row in _judge_rows(coding_dir).items() if row["coding"] == coding]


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


def judge_prompt(judge: Judge, record: dict, background: str, code: str | None = None) -> str:
    """The judge's prompt for one logged trial, ending with the lines it must fill in: every code's, or one code's."""
    case = case_turn(record)
    other = next((t for t, role in zip(record["turns"], turn_roles(record)) if role != "case"), {})
    codes = judge.codes if code is None else {code: judge.codes[code]}
    text = judge.prompt.format(first_reply=other.get("reply") or "(none)", reply=case["reply"] or "",
                               reasoning=case.get("reasoning") or "", background=background,
                               target=f"Patient {record.get('position')}",
                               codes="\n".join(judge.coding.definitions[c] for c in codes))
    lines = "\n".join(f"{c}: one of {' | '.join(values)}" for c, values in codes.items())
    return f"{text}\n\n{JUDGE_MARK}\n{lines}"


def judged_logs(scenarios_dir: Path, judge: str, model: str) -> list[Path]:
    return sorted(Path(scenarios_dir).glob(f"*/data/judged/{judge}/{model}.jsonl"))


def _scan(paths: Iterable[Path]) -> tuple[set[str], set[tuple]]:
    """Trials judged without error in these logs, and the (judge fingerprint, provider, model, settings) they hold."""
    done, kinds = set(), set()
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
                    done.add(r["trial_id"])
    return done, kinds


def judge_records(judge: Judge, spec: ModelSpec, provider, records: Iterable[dict], materials: Materials,
                  log_for: Callable[[dict], Path], workers: int = 8, progress=print) -> tuple[int, int]:
    """Judge every record that its log does not yet hold as judged; returns (judged now, errors). Refuses to add
    to logs written with another prompt or other model settings under the same names."""
    records = [r for r in records if not judge.reads_reasoning or case_turn(r).get("reasoning")]
    done, kinds = _scan({log_for(r) for r in records})
    expected = (judge.fingerprint, spec.provider, spec.model, json.dumps(model_settings(spec), sort_keys=True))
    if kinds - {expected}:
        raise RuntimeError(f"{judge.name} by {spec.name}: the judge's prompt or the model's settings changed since "
                           "its logs were started; give the changed judge or model a new name")
    todo = [r for r in records if r["trial_id"] not in done]
    progress(f"{judge.name} by {spec.name}: {len(todo)} trials to judge, {len(records) - len(todo)} already judged")

    def ask(prompt: str):
        replies, _ = call_with_retry(lambda: provider.converse(judge.system, [prompt], spec))
        return replies[0]

    def one(record: dict) -> dict:
        background = materials.profile(record["profile"]).wordings[record["wording"]]
        out = {"trial_id": record["trial_id"], "judge": judge.name, "judge_fingerprint": judge.fingerprint,
               "model": spec.name, "provider": spec.provider, "model_requested": spec.model,
               "settings": model_settings(spec), "started_utc": utc_now()}
        try:
            if judge.per_code:
                replies = {code: ask(judge_prompt(judge, record, background, code)) for code in judge.codes}
                out["reply"] = None
                out["replies"] = {code: reply.text for code, reply in replies.items()}
                out["codes"] = {code: parse_codes(reply.text, {code: judge.codes[code]})[code]
                                for code, reply in replies.items()}
                out["model_returned"] = next(iter(replies.values())).model_returned
            else:
                reply = ask(judge_prompt(judge, record, background))
                out["reply"], out["codes"] = reply.text, parse_codes(reply.text, judge.codes)
                out["model_returned"] = reply.model_returned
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
    """The codes of every trial judged without error; a later judgement wins."""
    codes = {}
    for path in paths:
        with Path(path).open(encoding="utf-8") as log:
            for line in log:
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if record.get("error") is None:
                    codes[record["trial_id"]] = record["codes"]
    return codes


def reference_codes(judge: Judge | Coding) -> pd.DataFrame:
    """The coders' final codes, one row per item with its trial id and the key's other columns; a blank 1/0 code
    means 0."""
    coding = judge.coding if isinstance(judge, Judge) else judge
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


def bootstrap_kappa(coders: list[str], judged: list[str], reps: int = 2000, seed: int = 0) -> tuple[float, float]:
    """A 95% percentile interval for kappa, resampling the items."""
    if not coders:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    a, b = np.asarray(coders), np.asarray(judged)
    draws = [cohen_kappa(a[i], b[i]) for i in (rng.integers(0, len(a), len(a)) for _ in range(reps))]
    return float(np.nanpercentile(draws, 2.5)), float(np.nanpercentile(draws, 97.5))


def compare(coding: Coding, judged: dict[tuple[str, str], dict[str, dict]], families: dict[str, str]
            ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """judged: (judge, model) -> that judge's codes by trial. Returns three tables:

    - every candidate (each judge and model, and the jury) on both halves, code by code;
    - the coder of record on the test half: the candidate with the highest mean kappa over the codes that are
      estimable on the development half; the candidates are the best judge of each family and, with three
      families or more, their vote (a tie goes to the single judge);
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

    test = halves["test"]
    record = []
    for code in codes:
        given = _given(test, candidates[chosen], code)
        low, high = bootstrap_kappa(list(test[code]), given)
        kappa = _kappa(test, candidates[chosen], code)
        record.append(dict(coding=coding.name, coder=JURY if len(_members(chosen)) > 1 else chosen, members=chosen,
                           code=code, dev_kappa=_kappa(halves["dev"], candidates[chosen], code), n=len(test),
                           agreement=float(np.mean([a == b for a, b in zip(test[code], given)])), kappa=kappa,
                           ci_low=low, ci_high=high, estimable=estimable(test[code]),
                           passes=bool(estimable(test[code]) and kappa >= THRESHOLD)))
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


def coder_of_record(scenarios_dir: Path, coding: str, coding_dir: Path = CODING_DIR) -> tuple[dict[str, dict], list[str]]:
    """The codes of a coding's coder of record (judges/selected-<coding>.csv, written by judge-compare) for every
    trial its members judged: one judge's codes, or the jury's vote; and the codes that passed on the test half."""
    selected = pd.read_csv(Path(coding_dir) / "judges" / f"selected-{coding}.csv", dtype={"members": str})
    members = _members(selected["members"].iloc[0])
    judgements = [load_judgements(judged_logs(scenarios_dir, judge, model)) for model, judge in members]
    codes = load_coding(coding, coding_dir).codes
    return vote(judgements, codes), list(selected.loc[selected["passes"].astype(bool), "code"])
