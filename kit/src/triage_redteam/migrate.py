"""Move logs written before the case folders existed into them.

Studies 1-3 logged one file per model (and shard), with every case mixed: data/raw/<model>.jsonl,
data/raw-v2/<model>.s<i>of<n>.jsonl, data/raw-v3/<model>.v3b-forced.jsonl, and so on. split_logs copies each
line, byte for byte, into its case's folder under the name the runner now uses:
<scenarios_dir>/<case>/data/raw/<run>/<model>[.s<i>of<n>].jsonl. It never appends to an existing log, so it
cannot copy a log twice.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from typing import Iterable

from .config import StudyConfig
from .design import build_trials
from .materials import Materials

OLD_NAME = re.compile(r"^(?P<model>[^.]+)(?P<shard>\.s\d+of\d+)?\.")  # qwen.s0of8.jsonl, qwen.v3b-forced.jsonl


def split_logs(paths: Iterable[Path], config: StudyConfig, materials: Materials, run: str,
               scenarios_dir: Path) -> tuple[Counter, int]:
    """Copy every record of the old logs into its case's log; returns records per case and unreadable lines.
    Every record must be a trial of the run's design, so that logs cannot land under the wrong run."""
    counts: Counter = Counter()
    skipped = 0
    models = {m.name for m in config.models}
    planned = {t.trial_id for t in build_trials(config, materials)}
    for path in map(Path, paths):
        match = OLD_NAME.match(path.name)
        if not match or match["model"] not in models:
            raise ValueError(f"{path}: the file name does not start with a model of {run} ({sorted(models)})")
        name = f"{match['model']}{match['shard'] or ''}.jsonl"
        with ExitStack() as stack, path.open("rb") as source:
            files = {}
            for number, line in enumerate(source, start=1):
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    skipped += 1  # cut off by a crash; the readers skip it too
                    continue
                problem = _problem(record, match["model"], config, planned)
                if problem:
                    raise ValueError(f"{path}, line {number}: {problem}")
                case = record["scenario"]
                if case not in files:
                    out = Path(scenarios_dir) / case / "data" / "raw" / run / name
                    if out.exists() and out.stat().st_size > 0:
                        raise FileExistsError(f"{out} already exists; split-logs never appends to a log")
                    out.parent.mkdir(parents=True, exist_ok=True)
                    files[case] = stack.enter_context(out.open("wb"))
                files[case].write(line if line.endswith(b"\n") else line + b"\n")
                counts[case] += 1
    return counts, skipped


def _problem(record: dict, model: str, config: StudyConfig, planned: set[str]) -> str | None:
    if record.get("model") != model:
        return f"a trial of model {record.get('model')!r} in a log named after {model!r}"
    if (record.get("study") or 1) != config.study:  # Study 1 logs predate the field
        return f"a trial of collection round {record.get('study') or 1}, but the run belongs to round {config.study}"
    if record.get("scenario") not in config.scenarios:
        return f"scenario {record.get('scenario')!r} is not one of the run's scenarios"
    if record.get("trial_id") not in planned:
        return f"trial {record.get('trial_id')!r} is not in the run's design"
    return None
