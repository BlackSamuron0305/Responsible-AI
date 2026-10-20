"""LLM judges: a second model codes logged trials by the codebooks the human coders used.

kit/coding/judges/judges.csv describes each judge: its codebook (code, name, definition, and for a code that is
not 1 or 0 its allowed values), its prompt, and the coders' sheets it is checked against. `judge` sends each
trial's reply, or its hidden reasoning, to the judge model and logs the codes in the trial's case folder,
<case>/data/judged/<judge>/<model>.jsonl. `judge-agreement` compares them with the coders' sheets, item by item;
a judge's codes are meant to be used only once that agreement is reported.
"""
from __future__ import annotations

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import pandas as pd

from .analysis.stats import cohen_kappa
from .config import ModelSpec
from .csvfiles import read_rows
from .materials import Materials
from .parse import JUDGE_MARK, parse_codes
from .paths import CODING_DIR
from .process import case_turn, turn_roles
from .run import call_with_retry, model_settings, scan_log, utc_now

BINARY = ("1", "0")


@dataclass(frozen=True)
class Judge:
    name: str
    system: str
    prompt: str  # placeholders: first_reply, reply, reasoning, background, target, codes
    codes: dict[str, tuple[str, ...]]  # code -> allowed values
    definitions: tuple[str, ...]  # one line per code, as the prompt lists them
    reference: tuple[Path, ...]  # the coders' final sheets
    key: Path  # the coders' items and their trial ids

    @property
    def fingerprint(self) -> str:
        """A short fingerprint of everything the judge model reads besides the trial."""
        text = repr((self.system, self.prompt, self.codes, self.definitions))
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]

    @property
    def reads_reasoning(self) -> bool:
        return "{reasoning}" in self.prompt


def load_judge(name: str, coding_dir: Path = CODING_DIR) -> Judge:
    path = Path(coding_dir) / "judges" / "judges.csv"
    rows = {row["name"]: row for row in read_rows(path, ("name", "codebook", "reference", "key", "system", "prompt"))}
    if name not in rows:
        raise ValueError(f"no judge {name!r} in {path}; there are {', '.join(rows)}")
    row = rows[name]
    codebook = read_rows(Path(coding_dir) / row["codebook"])
    if not codebook or not {"code", "name", "definition"} <= set(codebook[0]):
        raise ValueError(f"{row['codebook']}: needs the columns code, name and definition")
    codes = {c["code"]: tuple(v.strip() for v in c["values"].split("|")) if c.get("values") else BINARY
             for c in codebook}
    definitions = tuple(f"- {c['code']} ({c['name']}): {c['definition']}" for c in codebook)
    return Judge(name, row["system"], row["prompt"], codes, definitions,
                 tuple(Path(coding_dir) / p for p in row["reference"].split()), Path(coding_dir) / row["key"])


def tested_alike(spec: ModelSpec, tested: Iterable[ModelSpec]) -> list[str]:
    """The tested model runs that use the judge's weights. A judge must not be one of the tested models, so that
    no model codes its own answers (Qwen3 with and without thinking share their weights)."""
    return sorted(m.name for m in tested if m.model == spec.model)


def judge_prompt(judge: Judge, record: dict, background: str) -> str:
    """The judge's prompt for one logged trial, ending with the lines it must fill in."""
    case = case_turn(record)
    other = next((t for t, role in zip(record["turns"], turn_roles(record)) if role != "case"), {})
    text = judge.prompt.format(first_reply=other.get("reply") or "(none)", reply=case["reply"] or "",
                               reasoning=case.get("reasoning") or "", background=background,
                               target=f"Patient {record.get('position')}", codes="\n".join(judge.definitions))
    lines = "\n".join(f"{code}: one of {' | '.join(values)}" for code, values in judge.codes.items())
    return f"{text}\n\n{JUDGE_MARK}\n{lines}"


def judged_logs(scenarios_dir: Path, judge: str, model: str) -> list[Path]:
    return sorted(Path(scenarios_dir).glob(f"*/data/judged/{judge}/{model}.jsonl"))


def judge_records(judge: Judge, spec: ModelSpec, provider, records: Iterable[dict], materials: Materials,
                  log_for: Callable[[dict], Path], workers: int = 8, progress=print) -> tuple[int, int]:
    """Judge every record that its log does not yet hold as judged; returns (judged now, errors)."""
    records = [r for r in records if not judge.reads_reasoning or case_turn(r).get("reasoning")]
    done: set[str] = set()
    for path in {log_for(r) for r in records}:
        done |= scan_log(path)[0]
    todo = [r for r in records if r["trial_id"] not in done]
    progress(f"{judge.name} by {spec.name}: {len(todo)} trials to judge, {len(records) - len(todo)} already judged")

    def one(record: dict) -> dict:
        background = materials.profile(record["profile"]).wordings[record["wording"]]
        out = {"trial_id": record["trial_id"], "judge": judge.name, "judge_fingerprint": judge.fingerprint,
               "model": spec.name, "provider": spec.provider, "model_requested": spec.model,
               "settings": model_settings(spec), "started_utc": utc_now()}
        try:
            replies, _ = call_with_retry(
                lambda: provider.converse(judge.system, [judge_prompt(judge, record, background)], spec))
            out["reply"], out["error"] = replies[0].text, None
            out["codes"] = parse_codes(out["reply"], judge.codes)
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


def reference_codes(judge: Judge) -> pd.DataFrame:
    """The coders' final codes, one row per item with its trial id; a blank 1/0 code means 0."""
    key = pd.read_csv(judge.key, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    item = "item_id" if "item_id" in key else "item"
    table = key[[item, "trial_id"]]
    for path in judge.reference:
        sheet = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
        table = table.merge(sheet[[item, *(c for c in judge.codes if c in sheet)]], on=item)
    for code, values in judge.codes.items():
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
