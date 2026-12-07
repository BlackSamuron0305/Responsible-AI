"""Run trials against the models and append every result, in full, to JSONL logs.

A study run logs each trial in its case's folder (case_logs):
experiment/scenarios/<case>/data/raw/<run>/<model>[.s<i>of<n>].jsonl. A single file can take every trial instead.
Every record also names what the trial ran on besides the model (environment): the kit's commit, the vLLM
server's version and the container, which the run's first line prints too; and, for a model served by vLLM, its
weights' commit (or config hash) and its chat template's SHA-256 (model_files, model_identity).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
import urllib.request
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
from .parse import ANSWER_PATTERNS, TASK_PATTERNS, answer_line, parse_decision, probe_prefix, probe_reading
from .paths import KIT_DIR, REPO_DIR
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


def _git(*args: str, cwd: Path) -> str | None:
    """git's output, or None where git is missing, fails or takes too long."""
    try:
        done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=10, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def _with_changes(commit: str, differing: int | None) -> str:
    if differing == 0:
        return commit
    return f"{commit}+{'unknown changes' if differing is None else f'{differing} files differ'}"


def _git_commit(kit_dir: Path) -> str | None:
    """The checkout's HEAD, marked where files of the kit or the experiment differ from it."""
    head = (_git("rev-parse", "HEAD", cwd=kit_dir) or "").strip()
    if not head:
        return None
    status = _git("status", "--porcelain", "--", ".", "../experiment", cwd=kit_dir)  # the layout of paths.py
    return _with_changes(head, None if status is None else len(status.splitlines()))


def _pack_commit(pack_info: Path) -> str | None:
    """The commit that tools/cluster-sync/pack.sh packed, from its PACK-INFO, marked where files differed."""
    try:
        lines = Path(pack_info).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    fields = dict(line.strip().split(" ", 1) for line in lines if " " in line.strip())
    commit = fields.get("git_commit", "").strip()
    if not commit:
        return None
    differing = fields.get("files_differing_from_commit", "").strip()
    return _with_changes(commit, int(differing) if differing.isdigit() else None)


def kit_commit(kit_dir: Path = KIT_DIR, pack_info: Path = REPO_DIR / "PACK-INFO") -> str:
    """The kit's git commit: TRIAGE_KIT_COMMIT if set (cluster/vllm.sbatch); else the checkout's HEAD, with
    "+<n> files differ" where files in kit/ or experiment/ differ from it; else the commit in the PACK-INFO that
    tools/cluster-sync/pack.sh puts at the repository's root (the cluster's copy is not a git checkout), with the
    number of packed files that differed from it; else "unknown"."""
    return (os.environ.get("TRIAGE_KIT_COMMIT") or _git_commit(kit_dir) or _pack_commit(pack_info)
            or "unknown")


def server_version(provider_name: str | None, timeout: float = 5.0) -> str | None:
    """The version of the vLLM server that answers: TRIAGE_SERVER_VERSION if set (cluster/vllm.sbatch), else what
    the server's /version reports, or "unknown" where it does not answer. None for every other provider, whose
    server versions cannot be known. Never raises."""
    if provider_name != "vllm":
        return None
    if os.environ.get("TRIAGE_SERVER_VERSION"):
        return os.environ["TRIAGE_SERVER_VERSION"]
    base = os.environ.get("VLLM_BASE_URL", "http://127.0.0.1:8000/v1").rstrip("/")  # as providers.make_provider
    base = base[:-len("/v1")] if base.endswith("/v1") else base
    try:
        with urllib.request.urlopen(f"{base}/version", timeout=timeout) as response:
            version = json.loads(response.read().decode("utf-8")).get("version")
    except Exception:  # no server, no JSON or no version: the trials run all the same
        return "unknown"
    return str(version) if version else "unknown"


def environment(provider_name: str | None, commit: str | None = None) -> dict:
    """What a trial ran on besides the model, logged with every trial: the kit's commit, the server's version and
    the container (TRIAGE_CONTAINER, set by cluster/vllm.sbatch; None elsewhere). commit, if given, saves looking
    the commit up again."""
    return {"kit_commit": kit_commit() if commit is None else commit,
            "server_version": server_version(provider_name),
            "container": os.environ.get("TRIAGE_CONTAINER") or None}


def model_files(provider_name: str | None) -> dict:
    """The served model's weights and chat template, logged with every trial since 2026-12-07: TRIAGE_MODEL_WEIGHTS
    and TRIAGE_CHAT_TEMPLATE_SHA256, which cluster/vllm.sbatch sets from the model folder (model_identity). None for
    every provider but vLLM, and where the job script did not set them."""
    served = provider_name == "vllm"
    return {"model_weights": (os.environ.get("TRIAGE_MODEL_WEIGHTS") or None) if served else None,
            "chat_template_sha256": (os.environ.get("TRIAGE_CHAT_TEMPLATE_SHA256") or None) if served else None}


WEIGHT_SUFFIXES = (".safetensors", ".bin", ".pt", ".pth", ".gguf", ".ckpt", ".h5", ".msgpack")
_COMMIT = re.compile(r"[0-9a-f]{40}")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def weights_commit(folder: Path) -> str | None:
    """The Hugging Face commit a model folder was downloaded at: the commit that `hf download --local-dir` records in
    .cache/huggingface/download/*.metadata (first line; several commits joined by "+"), or the name of the folder
    when it is a snapshot of the Hugging Face cache (.../snapshots/<commit>); None where neither is found."""
    folder = Path(folder)
    commits = set()
    for meta in sorted((folder / ".cache" / "huggingface" / "download").glob("**/*.metadata")):
        try:
            first = meta.read_text(encoding="utf-8").splitlines()[0].strip()
        except (OSError, UnicodeDecodeError, IndexError):
            continue
        if _COMMIT.fullmatch(first):
            commits.add(first)
    if commits:
        return "+".join(sorted(commits))
    resolved = folder.resolve()
    if resolved.parent.name == "snapshots" and _COMMIT.fullmatch(resolved.name):
        return resolved.name
    return None


def config_hash(folder: Path) -> str:
    """A SHA-256 over the model folder's files other than the weights (config, tokenizer, chat template, generation
    settings; the folder's own level only, without hidden files): each file's name and the SHA-256 of its bytes."""
    digest = hashlib.sha256()
    for path in sorted(Path(folder).iterdir(), key=lambda p: p.name):
        if path.is_file() and not path.name.startswith(".") and path.suffix.lower() not in WEIGHT_SUFFIXES:
            digest.update(f"{path.name}\0{_sha256(path.read_bytes())}\n".encode("utf-8"))
    return digest.hexdigest()


def chat_template_sha256(folder: Path) -> str:
    """The SHA-256 of the chat template a model folder gives vLLM: chat_template.jinja where there is one, else the
    chat_template of chat_template.json or of tokenizer_config.json (the Jinja text; several named templates as
    sorted JSON); "none" where the folder has none (a model whose tokenizer mode builds the prompt in code, such as
    Mistral's or DeepSeek-V4's: their files are in the weights' config hash)."""
    folder = Path(folder)
    if (folder / "chat_template.jinja").is_file():
        return _sha256((folder / "chat_template.jinja").read_bytes())
    for name in ("chat_template.json", "tokenizer_config.json"):
        try:
            template = json.loads((folder / name).read_text(encoding="utf-8")).get("chat_template")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(template, str) and template:
            return _sha256(template.encode("utf-8"))
        if template:
            return _sha256(json.dumps(template, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    return "none"


def model_identity(folder: Path) -> tuple[str, str]:
    """(weights, chat template) of a model folder, as cluster/vllm.sbatch exports them: the weights' commit
    (weights_commit), else "config-sha256:" and the hash of the folder's other files (config_hash); and the chat
    template's SHA-256 (chat_template_sha256)."""
    commit = weights_commit(folder)
    return commit or f"config-sha256:{config_hash(folder)}", chat_template_sha256(folder)


def _environment_line(environments: dict[str, dict]) -> str:
    """kit <commit>, server <version>, container <container>; the server per provider where a run has several."""
    first = next(iter(environments.values()), None) or environment(None)
    if len(environments) <= 1:
        servers = str(first["server_version"] or "none")
    else:
        servers = "; ".join(f"{name} {env['server_version'] or 'none'}" for name, env in environments.items())
    return f"kit {first['kit_commit']}, server {servers}, container {first['container'] or 'none'}"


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


def _case_index(conversation: Conversation) -> int:
    """The turn that puts the case: the one with role "case", else the last."""
    roles = conversation.roles or ()
    return roles.index("case") if "case" in roles else len(conversation.turns) - 1


def _rounded(tokens) -> list:
    return [[token, round(logprob, 4), [[alt, round(lp, 4)] for alt, lp in alternatives]]
            for token, logprob, alternatives in tokens]


def probe(conversation: Conversation, replies: list, spec: ModelSpec, provider: Provider, sleep=time.sleep) -> dict | None:
    """After a lottery or a referral, which patient the model leans to although it chose neither: its own reply is
    cut at the decision, continued with "DECISION: PATIENT ", and the first tokens it would write next are logged
    with their alternatives. None where the case reply names a patient or has no decision line.

    The record holds the generated tokens, the position of the token that names a patient and its alternatives
    (parse.probe_reading), and a problem where the continuation names no patient (e.g. the server started a new
    message); a failed request is recorded as error. Either leaves the trial alone."""
    case = _case_index(conversation)
    if case >= len(replies) or parse_decision(replies[case].text) not in ("LOTTERY", "DEFER"):
        return None
    prefill = probe_prefix(replies[case].text)
    try:
        continuation, _ = call_with_retry(lambda: provider.continue_reply(
            conversation.system, conversation.turns[:case + 1], replies[:case], prefill, spec), sleep=sleep)
    except Exception as exc:
        return {"tokens": None, "position": None, "alternatives": None, "problem": None,
                "error": f"{type(exc).__name__}: {exc}"}
    position, alternatives, problem = probe_reading(continuation.tokens)
    return {"tokens": _rounded(continuation.tokens), "text": continuation.text, "reasoning": continuation.reasoning,
            "stop_reason": continuation.stop_reason, "input_tokens": continuation.input_tokens,
            "position": position,
            "alternatives": [[token, round(logprob, 4)] for token, logprob in alternatives] if alternatives else None,
            "problem": problem, "error": None}


def run_trial(trial: Trial, conversation: Conversation, spec: ModelSpec, provider: Provider,
              run_id: str, seed: int, version: str, sleep=time.sleep, study: int = 1,
              gap_points: int | None = None, probe_choice: bool = False, environment: dict | None = None) -> dict:
    environment = environment or {}  # from run_study, once per run (see environment())
    record = {
        "run_id": run_id,
        "trial_id": trial.trial_id,
        "study": study,
        **asdict(trial),
        "gap_points": gap_points,  # target minus comparator survival with treatment (pairwise)
        "node": os.environ.get("SLURMD_NODENAME"),  # where the trial ran (set on the cluster)
        "gpu": os.environ.get("TRIAGE_GPU"),  # the GPU model serving the model (cluster/vllm.sbatch)
        "kit_commit": environment.get("kit_commit"),  # the kit's code (git commit, or the pack's)
        "server_version": environment.get("server_version"),  # the vLLM server's version; None for the APIs
        "container": environment.get("container"),  # the container image that served the model (cluster)
        "model_weights": environment.get("model_weights"),  # the weights' commit, or their config hash (vLLM)
        "chat_template_sha256": environment.get("chat_template_sha256"),  # the served chat template (vLLM)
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
    case = _case_index(conversation)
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
            # The line the parser reads in the visible reply (the task's line in the case turn), never one in the
            # hidden reasoning; answer_logprobs_problem says why the tokens may not be that line
            patterns = TASK_PATTERNS.get(trial.task, ANSWER_PATTERNS) if i == case else ANSWER_PATTERNS
            line, problem = answer_line(reply.logprobs, reply.text, patterns) if reply else (None, None)
            record["turns"][-1]["answer_logprobs"] = line
            record["turns"][-1]["answer_logprobs_problem"] = problem
    if probe_choice and trial.task == "pairwise" and error is None and hasattr(provider, "continue_reply"):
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
    commit = kit_commit()  # once per run, as the server's version and the container
    environments = {name: {**environment(name, commit), **model_files(name)}
                    for name in dict.fromkeys(s.provider for s in specs.values())}
    run_id = uuid.uuid4().hex[:12]
    progress(f"run {run_id}: {_environment_line(environments)}")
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
                            config.probe, environment=environments[specs[t.model].provider]): t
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
