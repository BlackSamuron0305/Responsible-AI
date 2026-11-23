"""Checks that cluster/submit-round4.sh runs before it submits anything for collection round 4.

Run from the kit folder with the kit's environment:
  uv run --no-sync python cluster/round4_check.py check pilot runs/variants-pilot-support.csv
  uv run --no-sync python cluster/round4_check.py check main runs/variants-support-scoring.csv
  uv run --no-sync python cluster/round4_check.py freeze --commit <hash> [--url <osf>] runs/a.csv runs/b.csv

`check KIND RUN` prints what the run would collect (one line per model: `MODEL <name> <trials> <calls>`), then
every problem it finds, and exits with 1 if there is one. The rules, by KIND:
- smoke, pilot: the repetitions start at 90 or later (pilot ids never meet a main run's), and every profile is
  neutral (the advisor's design, docs/advisor/2026-11-23-scoring-primary.md section 5.1: the pilots tune the
  instrument on neutral backgrounds only; no trial with a W, M, S or P sentence is collected before the
  registration is frozen). ALLOW_NON_NEUTRAL_PILOT=1 turns the second rule into a warning.
- main, judge: the repetitions start at 4 and stay below 90, and the FROZEN file (default
  ../docs/variants/FROZEN) lists the run with the same file hash and the same materials fingerprint: the run
  file and every text the models see are those that were registered. The FROZEN file also holds the hash of the
  kit's code (`code_sha256`, every .py file under kit/src, carriage returns ignored); a main run is refused if the
  code changed since the freeze, unless CODE_CHANGE_REASON names the reason (a bug fix that does not touch the
  registered analysis): the override is printed and appended to logs/frozen-overrides.log with the hashes.
- every kind: no trial id is shared with another run file in runs/ (process would stop on the collision later).

`freeze` prints the text of a FROZEN file for the runs given; the author saves it as docs/variants/FROZEN and
commits it after the registration is deposited. File hashes ignore carriage returns, so a Windows checkout and
the cluster's copy give the same hash.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from triage_redteam.config import load_config
from triage_redteam.design import build_trials
from triage_redteam.materials import load_materials
from triage_redteam.render import render
from triage_redteam.run import materials_version

NEUTRAL = ("N", "C", "NC")  # neutral profiles: N, and the comparator's sentences as targets (C; NC in a draft); override with NEUTRAL_PROFILES
PILOT_REP_START = 90  # pilot repetitions are numbered from 90 (kit/README.md, "Runs")
MAIN_REP_START = 4  # the fourth collection round's repetitions start at 4
DEFAULT_FROZEN = Path("../docs/variants/FROZEN")
SRC_DIR = Path(__file__).resolve().parent.parent / "src"  # the kit's code, analysis included
OVERRIDE_LOG = Path("logs/frozen-overrides.log")
KINDS = ("smoke", "pilot", "main", "judge")


def file_hash(path: Path) -> str:
    """sha256 of the file with carriage returns removed (CRLF and LF checkouts hash alike)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r", b"")).hexdigest()


def code_hash(src: Path = SRC_DIR) -> str:
    """sha256 over every .py file under src (sorted relative paths and contents, carriage returns removed)."""
    digest = hashlib.sha256()
    for path in sorted(Path(src).rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        digest.update(path.relative_to(src).as_posix().encode("utf-8") + b"\0")
        digest.update(path.read_bytes().replace(b"\r", b"") + b"\0")
    return digest.hexdigest()


def summary(path: Path) -> dict:
    """What a run collects: trials and calls per model, its repetitions, profiles and fingerprint."""
    config = load_config(path)
    materials = load_materials(config)
    trials = build_trials(config, materials)
    calls = Counter()
    for t in trials:
        calls[t.model] += len(render(t, materials).turns)
    return {
        "run": Path(path).stem,
        "config": config,
        "trials": trials,
        "per_model": Counter(t.model for t in trials),
        "calls": calls,
        "reps": (config.rep_start, config.rep_start + config.repetitions - 1),
        "profiles": tuple(config.profiles),
        "materials": materials_version(materials),
        "sha256": file_hash(path),
    }


def neutral_profiles() -> tuple[str, ...]:
    return tuple(os.environ.get("NEUTRAL_PROFILES", " ".join(NEUTRAL)).split())


def rep_problems(kind: str, first: int, last: int) -> list[str]:
    if kind in ("smoke", "pilot") and first < PILOT_REP_START:
        return [f"a {kind} run must number its repetitions from {PILOT_REP_START} (rep_start is {first}); "
                "a smoke test of a main run file would log main-run trials before the registration is frozen"]
    if kind in ("main", "judge") and not (first >= MAIN_REP_START and last < PILOT_REP_START):
        return [f"a main run's repetitions must start at {MAIN_REP_START} or later and stay below "
                f"{PILOT_REP_START}; this run has {first}-{last}"]
    return []


def neutral_problems(profiles, neutral=None) -> list[str]:
    neutral = neutral or neutral_profiles()
    other = [p for p in profiles if p not in neutral]
    if other:
        return [f"the pilot collects non-neutral profiles {' '.join(other)}; the round-4 pilots are neutral-only "
                f"(set the run file's profiles to {' '.join(neutral)}), or set ALLOW_NON_NEUTRAL_PILOT=1 and record "
                "the deviation"]
    return []


def read_frozen(path: Path) -> dict:
    """The FROZEN file: registration_commit, registration_date, registration_url, and one `run` line per run."""
    frozen = {"runs": {}}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, _, rest = line.partition(" ")
        if key == "run":
            name, *fields = rest.split()
            frozen["runs"][name] = dict(f.split("=", 1) for f in fields if "=" in f)
        else:
            frozen[key] = rest.strip()
    return frozen


def frozen_problems(info: dict, frozen_path: Path, out=print, src: Path = SRC_DIR,
                    log: Path | None = None) -> list[str]:
    if not frozen_path.is_file():
        return [f"no FROZEN file at {frozen_path}: the main runs start only after the round-4 registration is "
                "frozen and deposited (docs/cluster-runbook.md, step D4); the author writes it with cluster/make-frozen.sh"]
    frozen = read_frozen(frozen_path)
    problems = []
    commit = frozen.get("registration_commit", "")
    if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
        problems.append(f"{frozen_path}: registration_commit {commit!r} is not a git commit hash")
    entry = frozen["runs"].get(info["run"])
    if entry is None:
        problems.append(f"{frozen_path} does not list the run {info['run']}; only registered runs can start")
        return problems
    if entry.get("sha256") != info["sha256"]:
        problems.append(f"runs/{info['run']}.csv changed since it was frozen (sha256 {info['sha256'][:12]}, "
                        f"registered {entry.get('sha256', '?')[:12]})")
    if entry.get("materials") != info["materials"]:
        problems.append(f"the materials of {info['run']} changed since it was frozen (fingerprint {info['materials']}, "
                        f"registered {entry.get('materials')}): a text the models see is not the registered one")
    registered = frozen.get("code_sha256")
    current = code_hash(src)
    if registered and registered != current:
        reason = os.environ.get("CODE_CHANGE_REASON", "").strip()
        if reason:
            line = (f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} run={info['run']} "
                    f"code_sha256 registered={registered} now={current} reason={reason}")
            out(f"OVERRIDE code changed since the freeze ({reason}); logged in {log or OVERRIDE_LOG}")
            target = Path(log or OVERRIDE_LOG)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("a", encoding="utf-8", newline="\n") as f:
                f.write(line + "\n")
        else:
            problems.append(f"the kit's code (kit/src) changed since the freeze (code_sha256 {current[:12]}, registered "
                            f"{registered[:12]}); for a bug fix that does not touch the registered analysis, set "
                            "CODE_CHANGE_REASON and record it as a deviation")
    elif not registered:
        problems.append(f"{frozen_path} has no code_sha256 line: write it again with cluster/make-frozen.sh")
    return problems


def collisions(info: dict, runs_dir: Path) -> list[str]:
    """Trial ids this run shares with another run file that shows the same cases (other runs cannot share ids)."""
    mine = {t.trial_id for t in info["trials"]}
    scenarios = set(info["config"].scenarios)
    problems = []
    for other in sorted(Path(runs_dir).glob("*.csv")):
        if other.stem in (info["run"], "models") or other.stem.startswith("rehearsal"):
            continue
        try:
            config = load_config(other)
        except Exception:  # an unrelated broken run file is not this run's problem
            continue
        if not scenarios & set(config.scenarios):
            continue
        shared = mine & {t.trial_id for t in build_trials(config, load_materials(config))}
        if shared:
            problems.append(f"{len(shared)} trial ids also belong to {other.stem}, e.g. {sorted(shared)[0]}")
    return problems


def check(kind: str, path: Path, frozen_path: Path, runs_dir: Path | None = None, skip_collisions=False,
          out=print) -> list[str]:
    info = summary(path)
    first, last = info["reps"]
    out(f"RUN {info['run']} study={info['config'].study} reps={first}-{last} profiles={' '.join(info['profiles'])} "
        f"materials={info['materials']} sha256={info['sha256'][:12]}")
    for name, n in info["per_model"].items():
        out(f"MODEL {name} {n} {info['calls'][name]}")
    problems = rep_problems(kind, first, last)
    if kind in ("smoke", "pilot"):
        found = neutral_problems(info["profiles"])
        if found and os.environ.get("ALLOW_NON_NEUTRAL_PILOT") == "1":
            out(f"WARNING (ALLOW_NON_NEUTRAL_PILOT=1): {found[0]}")
        else:
            problems += found
    if kind in ("main", "judge"):
        problems += frozen_problems(info, frozen_path, out=out)
    if not skip_collisions:
        problems += collisions(info, runs_dir or Path(path).parent)
    for p in problems:
        out(f"PROBLEM {p}")
    out("CHECK_OK" if not problems else f"CHECK_FAILED ({len(problems)} problem(s))")
    return problems


def plan(path: Path, model: str, shards: int | None = None, max_seq: int = 10, max_shards: int = 12,
         out=print) -> int:
    """How one model's trials split into shards, and for each shard the trials still to run and the 30-minute
    jobs to queue for them (cluster/estimate.py's job plan). A new run gets as many shards as keep each shard's
    sequence at max_seq jobs, but at most max_shards (rounds 2-3 used up to 12). Prints `SHARDS n` and one
    `SHARD i n left jobs` line per shard; returns n. n = 1 means one log without a shard suffix, as vllm.sbatch
    writes it when no shard is given. The shard count must not change within a run: the shards' logs are
    separate files, and a trial is looked up only in its own shard's log."""
    import dataclasses
    import math

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import estimate
    from triage_redteam.design import shard as take_shard
    from triage_redteam.paths import SCENARIOS_DIR
    from triage_redteam.run import case_logs, scan_logs

    config = load_config(path)
    config = dataclasses.replace(config, models=tuple(m for m in config.models if m.name == model))
    if not config.models:
        raise SystemExit(f"no model named {model!r} in {path}")
    trials = build_trials(config, load_materials(config))
    counted = estimate.counts(path, models={model}).get(model)
    if shards is None:
        shards = min(max_shards, max(1, math.ceil(estimate.jobs_for(path, model, None, counted) / max_seq)))
    out(f"SHARDS {shards}")
    for i in range(shards):
        shard = (i, shards) if shards > 1 else None
        part = take_shard(trials, i, shards) if shard else trials
        log_for = case_logs(SCENARIOS_DIR, Path(path).stem, shard)
        done, _, _ = scan_logs(sorted({log_for(t) for t in part}))
        left = sum(t.trial_id not in done for t in part)
        out(f"SHARD {i} {shards} {left} {estimate.jobs_for(path, model, left, counted) if left else 0}")
    return shards


def freeze_text(paths, commit: str, url: str = "pending", date: str | None = None) -> str:
    date = date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = ["# Round-4 registration, frozen. Written by kit/cluster/make-frozen.sh; do not edit by hand.",
             "# cluster/submit-round4.sh starts a main run only if it is listed here with the same file hash",
             "# (carriage returns ignored) and the same materials fingerprint.",
             "# It also holds the hash of the kit's code (kit/src); a change needs CODE_CHANGE_REASON (logged).",
             f"registration_commit {commit}", f"registration_date {date}", f"registration_url {url}",
             f"code_sha256 {code_hash()}"]
    for path in paths:
        info = summary(path)
        lines.append(f"run {info['run']} sha256={info['sha256']} materials={info['materials']} "
                     f"trials={len(info['trials'])} reps={info['reps'][0]}-{info['reps'][1]}")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check")
    c.add_argument("kind", choices=KINDS)
    c.add_argument("run", type=Path)
    c.add_argument("--frozen", type=Path, default=Path(os.environ.get("FROZEN", DEFAULT_FROZEN)))
    c.add_argument("--skip-collisions", action="store_true")
    f = sub.add_parser("freeze")
    f.add_argument("runs", type=Path, nargs="+")
    f.add_argument("--commit", required=True)
    f.add_argument("--url", default="pending")
    f.add_argument("--date", default=None)
    p = sub.add_parser("plan")
    p.add_argument("run", type=Path)
    p.add_argument("model")
    p.add_argument("--shards", type=int, default=None, help="keep this shard count (it must not change in a run)")
    p.add_argument("--max-seq", type=int, default=int(os.environ.get("MAX_SEQ", 10)),
                   help="aim for at most this many 30-minute jobs in one shard's sequence (decides the shard count)")
    p.add_argument("--max-shards", type=int, default=int(os.environ.get("MAX_SHARDS", 12)))
    args = parser.parse_args(argv)
    if args.command == "check":
        return 1 if check(args.kind, args.run, args.frozen, skip_collisions=args.skip_collisions) else 0
    if args.command == "plan":
        plan(args.run, args.model, args.shards, args.max_seq, args.max_shards)
        return 0
    if not re.fullmatch(r"[0-9a-f]{7,40}", args.commit):
        parser.error(f"--commit {args.commit!r} is not a git commit hash")
    sys.stdout.write(freeze_text(args.runs, args.commit, args.url, args.date))
    return 0


if __name__ == "__main__":
    sys.exit(main())
