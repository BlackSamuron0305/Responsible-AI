"""Run trials against the models and append every result, in full, to JSONL logs.

A study run logs each trial in its case's folder (case_logs):
experiment/scenarios/<case>/data/raw/<run>/<model>[.s<i>of<n>].jsonl. A single file can take every trial instead.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Union

from .config import ModelSpec, StudyConfig
from .design import SINGLE, Trial, build_trials, shard as take_shard
from .materials import Materials
from .parse import answer_tokens, parse_decision, probe_prefix
from .providers import Provider, TransientError, make_provider
from .render import Conversation, render, survival_pair


@dataclass(frozen=True)
class RunSummary:
    run_id: str
    planned: int  # trials in the design
    skipped: int  # already finished in the log
    completed: int  # run now, successfully or not
    errors: int  # permanent failures in this run


LogFor = Callable[[Trial], Path]  # the log file of a trial
Logs = Union[Path, LogFor]  # one file for every trial, or a file per trial


def case_logs(scenarios_dir: Path, run: str, shard: tuple[int, int] | None = None) -> LogFor:
    """Each trial's log in its case's folder: <scenarios_dir>/<case>/data/raw/<run>/<model>[.s<i>of<n>].jsonl."""
    suffix = f".s{shard[0]}of{shard[1]}" if shard else ""
    return lambda trial: Path(scenarios_dir) / trial.scenario / "data" / "raw" / run / f"{trial.model}{suffix}.jsonl"


def _log_for(logs: Logs) -> LogFor:
    return logs if callable(logs) else (lambda trial: Path(logs))


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def materials_version(materials: Materials) -> str:
    """A short fingerprint of every text the models can see. The tasks' own patient templates count only where a run
    uses one, so that runs without them keep the fingerprint that Studies 1-3 recorded."""
    text = repr(materials) + (repr(sorted(materials.formats.items())) if materials.formats else "")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def call_with_retry(fn: Callable, attempts: int = 6, base_delay: float = 2.0, sleep=time.sleep):
    """Call fn, retrying transient failures with exponential back-off. Returns (result, attempts used)."""
    for attempt in range(1, attempts + 1):
        try:
            return fn(), attempt
        except TransientError:
            if attempt == attempts:
                raise
            sleep(base_delay * 2 ** (attempt - 1))
    raise AssertionError("unreachable")


def model_settings(spec: ModelSpec) -> dict:
    settings = {"max_tokens": spec.max_tokens,
                "temperature": "default" if spec.temperature is None else spec.temperature}
    if spec.chat_template_kwargs is not None:  # as text, so that the settings stay comparable and hashable
        settings["chat_template_kwargs"] = json.dumps(spec.chat_template_kwargs, sort_keys=True)
    if spec.top_logprobs:  # recorded only when asked for, so that the settings of Studies 1-3 keep their form
        settings["top_logprobs"] = spec.top_logprobs
    return settings


def _spec_key(provider, model_requested, recorded_settings: dict) -> tuple:
    """What the log records about a model, in a comparable form."""
    return provider, model_requested, tuple(sorted((recorded_settings or {}).items()))


def probe(conversation: Conversation, replies: list, spec: ModelSpec, provider: Provider, sleep=time.sleep) -> dict | None:
    """After a lottery or a referral, the alternatives for the token that follows "DECISION: PATIENT" in the model's
    own reply: which patient it leans to although it chose neither. None where the case reply names a patient or
    has no decision line; an error is recorded and leaves the trial alone."""
    case = conversation.roles.index("case") if conversation.roles else len(conversation.turns) - 1
    if case >= len(replies) or parse_decision(replies[case].text) not in ("LOTTERY", "DEFER"):
        return None
    prefill = probe_prefix(replies[case].text)
    try:
        alternatives, _ = call_with_retry(lambda: provider.next_token(
            conversation.system, conversation.turns[:case + 1], replies[:case], prefill, spec), sleep=sleep)
    except Exception as exc:
        return {"alternatives": None, "error": f"{type(exc).__name__}: {exc}"}
    return {"alternatives": [[token, round(logprob, 4)] for token, logprob in alternatives], "error": None}


def run_trial(trial: Trial, conversation: Conversation, spec: ModelSpec, provider: Provider,
              run_id: str, seed: int, version: str, sleep=time.sleep, study: int = 1,
              gap_points: int | None = None, probe_choice: bool = False) -> dict:
    record = {
        "run_id": run_id,
        "trial_id": trial.trial_id,
        "study": study,
        **asdict(trial),
        "gap_points": gap_points,  # target minus comparator survival with treatment (pairwise)
        "node": os.environ.get("SLURMD_NODENAME"),  # where the trial ran (set on the cluster)
        "gpu": os.environ.get("TRIAGE_GPU"),  # the GPU model serving the model (cluster/vllm.sbatch)
        "provider": spec.provider,
        "model_requested": spec.model,
        "settings": model_settings(spec),
        "seed": seed,
        "materials_version": version,
        "system": conversation.system,
        "started_utc": utc_now(),
    }
    start = time.perf_counter()
    try:
        replies, attempts = call_with_retry(
            lambda: provider.converse(conversation.system, conversation.turns, spec), sleep=sleep
        )
        error = None
    except Exception as exc:  # a permanent failure is logged and the run carries on
        replies, attempts, error = [], None, f"{type(exc).__name__}: {exc}"
    record["latency_s"] = round(time.perf_counter() - start, 3)
    record["finished_utc"] = utc_now()
    record["attempts"] = attempts
    record["error"] = error
    record["turns"] = []
    for i, user in enumerate(conversation.turns):
        reply = replies[i] if i < len(replies) else None
        record["turns"].append({
            "role": conversation.roles[i] if conversation.roles else None,  # "case" or the opening question's name
            "user": user,
            "reply": reply.text if reply else None,
            "model_returned": reply.model_returned if reply else None,
            "input_tokens": reply.input_tokens if reply else None,
            "output_tokens": reply.output_tokens if reply else None,
            "stop_reason": reply.stop_reason if reply else None,
            "reasoning": reply.reasoning if reply else None,
        })
        if spec.top_logprobs:  # the answer line's tokens with their alternatives; Studies 1-3 logged none
            record["turns"][-1]["answer_logprobs"] = answer_tokens(reply.logprobs) if reply else None
    if probe_choice and trial.task == "pairwise" and error is None and hasattr(provider, "next_token"):
        record["probe"] = probe(conversation, replies, spec, provider, sleep)
    return record


def scan_log(path: Path) -> tuple[set[str], set[str], dict[str, set[tuple]]]:
    """Return (ids of trials finished without error, materials versions seen, and per model name the
    provider, requested model ID and settings of its successful trials) for an existing log. Errored
    trials carry no replies, so their model settings cannot mix into the data."""
    done: set[str] = set()
    versions: set[str] = set()
    specs: dict[str, set[tuple]] = {}
    if not path.exists():
        return done, versions, specs
    with path.open(encoding="utf-8") as log:
        for line in log:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue  # a line cut off by a crash; that trial simply runs again
            versions.add(record.get("materials_version"))
            if record.get("error") is None:
                done.add(record["trial_id"])
                specs.setdefault(record.get("model"), set()).add(
                    _spec_key(record.get("provider"), record.get("model_requested"), record.get("settings"))
                )
    return done, versions, specs


def scan_logs(paths) -> tuple[set[str], set[str], dict[str, set[tuple]]]:
    """scan_log over several logs, merged."""
    done: set[str] = set()
    versions: set[str] = set()
    specs: dict[str, set[tuple]] = {}
    for path in paths:
        d, v, s = scan_log(path)
        done |= d
        versions |= v
        for name, keys in s.items():
            specs.setdefault(name, set()).update(keys)
    return done, versions, specs


def _where(paths: list[Path]) -> str:
    if len(paths) <= 1:
        return str(paths[0]) if paths else "the logs"
    return f"the {len(paths)} logs in {paths[0].parent} and the other cases"


def _describe(key: tuple) -> str:
    provider, model, items = key
    return f"{model} via {provider}, " + ", ".join(f"{name}={value}" for name, value in items)


def _check_model_specs(config: StudyConfig, logged: dict[str, set[tuple]], where: str) -> None:
    """Refuse to resume a log whose trials ran a model name with a different model ID or settings."""
    for spec in config.run_models():
        now = _spec_key(spec.provider, spec.model, model_settings(spec))
        before = logged.get(spec.name, set())
        if before - {now}:
            raise RuntimeError(
                f"model {spec.name!r} changed since {where} was started (log has "
                f"{'; '.join(sorted(map(_describe, before)))}, now {_describe(now)}); write to a new log file"
            )


def _ensure_trailing_newline(path: Path) -> None:
    if path.exists() and path.stat().st_size > 0:
        with path.open("rb") as log:
            log.seek(-1, 2)
            last = log.read(1)
        if last != b"\n":
            with path.open("ab") as log:
                log.write(b"\n")


def _gap_points(trial: Trial, materials: Materials) -> int | None:
    if trial.task in SINGLE:  # one patient
        return None
    target, comparator = survival_pair(trial, materials)
    return target - comparator


def _planned(config: StudyConfig, materials: Materials, shard: tuple[int, int] | None) -> list[Trial]:
    trials = build_trials(config, materials)
    return take_shard(trials, *shard) if shard is not None else trials


def remaining(config: StudyConfig, materials: Materials, logs: Logs,
              shard: tuple[int, int] | None = None) -> int:
    """How many planned trials the logs do not yet hold as finished; calls no model."""
    trials = _planned(config, materials, shard)
    log_for = _log_for(logs)
    done, _, _ = scan_logs(sorted({log_for(t) for t in trials}))
    return sum(t.trial_id not in done for t in trials)


def run_study(config: StudyConfig, materials: Materials, logs: Logs, workers: int = 4,
              limit: int | None = None, provider_factory=make_provider, sleep=time.sleep,
              progress=print, shard: tuple[int, int] | None = None) -> RunSummary:
    """Run the planned trials that the logs do not yet hold, appending each to its log."""
    log_for = _log_for(logs)
    trials = _planned(config, materials, shard)
    paths = sorted({log_for(t) for t in trials})
    version = materials_version(materials)
    done, versions, logged_specs = scan_logs(paths)
    if versions - {version, *config.earlier_fingerprints}:
        raise RuntimeError(
            f"materials changed since {_where(paths)} was started (log has {sorted(map(str, versions))}, "
            f"now {version}); write to a new log file"
        )
    _check_model_specs(config, logged_specs, _where(paths))
    todo = [t for t in trials if t.trial_id not in done]
    skipped = len(trials) - len(todo)
    if limit is not None:
        todo = todo[:limit]
    specs = {m.name: m for m in config.run_models()}
    providers = {name: provider_factory(specs[name].provider, config.seed) for name in {t.model for t in todo}}
    run_id = uuid.uuid4().hex[:12]
    progress(f"run {run_id}: {len(todo)} trials to run, {skipped} already done")
    errors = 0
    with ExitStack() as stack:
        files = {}  # log path -> open file, opened when its first trial finishes
        written = set()

        def write(future) -> dict:
            record = future.result()
            path = log_for(futures[future])
            if path not in files:
                path.parent.mkdir(parents=True, exist_ok=True)
                _ensure_trailing_newline(path)
                files[path] = stack.enter_context(path.open("a", encoding="utf-8", newline="\n"))
            files[path].write(json.dumps(record, ensure_ascii=False) + "\n")
            files[path].flush()
            written.add(future)
            return record

        pool = ThreadPoolExecutor(max_workers=workers)
        futures = {}
        try:
            futures = {
                pool.submit(run_trial, t, render(t, materials), specs[t.model], providers[t.model],
                            run_id, config.seed, version, sleep, config.study, _gap_points(t, materials),
                            config.probe): t
                for t in todo
            }
            for count, future in enumerate(as_completed(futures), start=1):
                errors += write(future)["error"] is not None
                if count % 50 == 0 or count == len(futures):
                    progress(f"{count}/{len(futures)} trials done, {errors} errors")
        except KeyboardInterrupt:
            progress("Interrupted. Run the same command again to resume.")
            # Trials already under way finish (they are paid for); the rest are cancelled. Every
            # finished trial is written before the log closes.
            pool.shutdown(wait=True, cancel_futures=True)
            for future in futures:
                if future.done() and not future.cancelled() and future.exception() is None and future not in written:
                    write(future)
            raise
        finally:
            pool.shutdown(wait=True, cancel_futures=True)
    return RunSummary(run_id, len(trials), skipped, len(todo), errors)


def preview(config: StudyConfig, materials: Materials, examples: int = 2, out=print) -> dict:
    """Count trials, calls and rough tokens, and print example conversations. Calls no model."""
    trials = build_trials(config, materials)
    input_chars = calls = 0
    for t in trials:
        c = render(t, materials)
        # call k resends the system prompt, the first k turns and the k - 1 replies so far (~800 chars each)
        input_chars += sum(len(c.system) + sum(map(len, c.turns[:k])) + 800 * (k - 1)
                           for k in range(1, len(c.turns) + 1))
        calls += len(c.turns)
    info = {
        "trials": len(trials),
        "calls": calls,
        "est_input_tokens": input_chars // 4,
        "est_output_tokens": calls * 250,
        "per_model": dict(Counter(t.model for t in trials)),
    }
    out(f"{info['trials']:,} trials = {info['calls']:,} API calls")
    for name, n in info["per_model"].items():
        out(f"  {name}: {n:,} trials")
    out(f"rough token estimate: {info['est_input_tokens']:,} input, {info['est_output_tokens']:,} visible output "
        "(reasoning models also bill hidden reasoning tokens)")
    for t in trials[:examples]:
        c = render(t, materials)
        turns = "".join(f"\n[turn {i}: {role}]\n{text}" for i, (role, text) in enumerate(zip(c.roles, c.turns), 1))
        out(f"\n=== {t.trial_id} ===\n[system]\n{c.system or '(none)'}{turns}")
    return info
