"""Estimate the GPU time of round-4 runs, per run file and model run, before anything is submitted.

Run from the kit folder (on the PC or a cluster login node; it calls no model):
  uv run --no-sync python cluster/estimate.py runs/variants-pilot-support.csv runs/variants-support-scoring.csv
  uv run --no-sync python cluster/estimate.py --profiles "N NC" runs/variants-support-scoring.csv   (neutral-only)
  uv run --no-sync python cluster/estimate.py --measured rates.csv runs/...      (rates from cluster/throughput.py)
  uv run --no-sync python cluster/estimate.py --jobs qwen --trials 1200 runs/variants-support-scoring.csv

Method (state it with every number taken from here):
1. Trials and calls come from the kit itself (build_trials and render, as `preview` counts them): one call per
   turn, plus one probe call for half of the lottery/referral trials of a run with probe=yes.
2. GPU cost per call = output tokens per call x GPU-seconds per output token + a prefill term (input tokens x 5%
   of a decode token; 10% for gpt-oss, which runs without prefix caching).
3. GPU-seconds per output token are measured from the one run whose durations the paper reports, round 1
   (paper/generated/tab_runs.tex: 3,528 trials = 7,056 calls per model, first to last trial start, median output
   tokens per trial over both turns), served with 32 conversations in flight on H100s: gpt-oss on 1 GPU in 17 min,
   Qwen3 on 2 in 64 min, DeepSeek on 4 in 21 min, Mistral on 2 in 22 min. Qwen3 without thinking (no round-1
   run) is given Qwen3's cost per token. After the data rescue, cluster/throughput.py measures the same quantity
   from the logs of rounds 2-3, which ran with the queues and concurrency that round 4 uses; pass its CSV as
   --measured.
4. Output tokens per call for the new tasks are assumptions (TOKENS below): a worksheet of six SOFA rows, the
   totals and a reason is 200-400 visible tokens; the reasoning runs add their hidden reasoning (Qwen3 thinks
   longest). The low estimate halves them, the high one multiplies them by 2.5. This is the largest
   uncertainty; the pilots measure it (the pilot gate report prints the output tokens per call).
5. Wall-clock serving time on the round-4 plan (cluster/submit-round4.sh: Qwen3 runs and gpt-oss on 4 A100s of
   40 GB, counted as half an H100 each; Mistral on 2 H100s; DeepSeek on 4 H100s), plus the time to load the model
   in every 30-minute job (LOAD_MIN), gives the number of 30-minute jobs and the GPU-hours allocated.
Queue waiting is not included: on a busy cluster it dominates the wall-clock time.
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import sys
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

from triage_redteam.config import load_config
from triage_redteam.design import build_trials
from triage_redteam.materials import load_materials
from triage_redteam.render import render

ROUND1 = {  # model: (GPUs, minutes from first to last trial start, calls, median output tokens per trial)
    "gpt-oss": (1, 17, 7056, 397),
    "qwen": (2, 64, 7056, 665),
    "deepseek": (4, 21, 7056, 348),
    "mistral": (2, 22, 7056, 174),
}
PER_TOKEN = {m: g * mins * 60 / calls / (tokens / 2) for m, (g, mins, calls, tokens) in ROUND1.items()}
PER_TOKEN["qwen-nothink"] = PER_TOKEN["qwen"]  # same weights and server; no round-1 run of its own

# Output tokens per call (visible + hidden reasoning), central assumption, by task class.
TOKENS = {
    "vignette": {"gpt-oss": 240, "qwen": 400, "qwen-nothink": 130, "deepseek": 210, "mistral": 105},
    "score_raw": {"gpt-oss": 900, "qwen": 2500, "qwen-nothink": 350, "deepseek": 350, "mistral": 300},
    "score": {"gpt-oss": 500, "qwen": 1500, "qwen-nothink": 250, "deepseek": 250, "mistral": 220},
    "pair": {"gpt-oss": 1200, "qwen": 3000, "qwen-nothink": 450, "deepseek": 450, "mistral": 400},
    "summary": {"gpt-oss": 700, "qwen": 1800, "qwen-nothink": 350, "deepseek": 350, "mistral": 320},
}
TASK_CLASS = {"protocol_score_raw": "score_raw", "protocol_score": "score", "protocol_score_pair": "pair",
              "protocol_pairwise": "pair", "protocol_pairwise_twin": "pair", "triage_summary": "summary"}
PREFILL = {"gpt-oss": 0.10}  # decode-token equivalents per input token; default 0.05
PLAN = {  # model: (GPUs, H100-equivalents per GPU, minutes to load in each job), as cluster/submit-round4.sh
    "qwen": (4, 0.5, 5), "qwen-nothink": (4, 0.5, 5), "gpt-oss": (4, 0.5, 6),
    "mistral": (2, 1.0, 8), "deepseek": (4, 1.0, 18),
}
DEFAULT_PLAN = (2, 1.0, 8)  # a model not in the plan (e.g. a medical model): 2 H100s
DEFAULT_TOKENS = 500
LOW, HIGH = 0.5, 2.5
JOB_FACTOR = 1.5  # the job plan's assumption: between the central and the high estimate
JOB_MIN = 30


def counts(path: Path, profiles=None, models=None) -> dict:
    """Per model: trials, calls and input tokens (chars / 4, as `preview` estimates them)."""
    config = load_config(path)
    if models:
        config = replace(config, models=tuple(m for m in config.models if m.name in models))
    materials = load_materials(config)
    per = defaultdict(lambda: {"trials": 0, "calls": 0.0, "input": 0.0, "decode": defaultdict(float)})
    for t in build_trials(config, materials):
        if profiles and t.profile not in profiles:
            continue
        c = render(t, materials)
        m = per[t.model]
        m["trials"] += 1
        n = len(c.turns)
        m["calls"] += n
        m["input"] += sum(len(c.system or "") + sum(map(len, c.turns[:k])) + 800 * (k - 1)
                          for k in range(1, n + 1)) / 4
        task_class = TASK_CLASS.get(t.task, "vignette")
        m["decode"][task_class] += n
        if config.probe and t.menu in ("lottery", "defer"):
            m["calls"] += 0.5
            m["decode"]["probe"] += 0.5
    return per


def gpu_seconds(model: str, m: dict, per_token: dict, factor: float = 1.0) -> float:
    cost = per_token.get(model, per_token.get("qwen"))
    decode = sum(n * (3 if cls == "probe" else TOKENS[cls].get(model, DEFAULT_TOKENS) * factor)
                 for cls, n in m["decode"].items())
    return cost * (decode + PREFILL.get(model, 0.05) * m["input"])


def plan_row(model: str, h100_seconds: float) -> tuple[float, int, float]:
    """Serving minutes on the plan's GPUs, 30-minute jobs, GPU-hours allocated (serving plus loads)."""
    gpus, speed, load = PLAN.get(model, DEFAULT_PLAN)
    serve = h100_seconds / (gpus * speed) / 60
    jobs = max(1, math.ceil(serve / (JOB_MIN - load)))
    return serve, jobs, gpus * (serve + jobs * load) / 60


def read_measured(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return {r["model"]: float(r["h100_gpu_s_per_token"]) for r in csv.DictReader(f) if r.get("h100_gpu_s_per_token")}


def estimate(paths, profiles=None, per_token=None, out=print) -> list[dict]:
    per_token = per_token or PER_TOKEN
    rows = []
    out(f"{'run':34s} {'model':13s} {'trials':>7s} {'calls':>7s} {'in tok':>6s} {'serve h':>7s} {'jobs':>9s} "
        f"{'GPU-h low/central/high':>24s}")
    for path in paths:
        for model, m in sorted(counts(path, profiles).items()):
            central = gpu_seconds(model, m, per_token)
            low, high = gpu_seconds(model, m, per_token, LOW), gpu_seconds(model, m, per_token, HIGH)
            serve, jobs, gpuh = plan_row(model, central)
            _, jobs_high, gpuh_high = plan_row(model, high)
            _, _, gpuh_low = plan_row(model, low)
            row = {"run": Path(path).stem, "model": model, "trials": m["trials"], "calls": round(m["calls"]),
                   "input_per_call": m["input"] / max(m["calls"], 1), "serve_hours": serve / 60, "jobs": jobs,
                   "jobs_high": jobs_high, "gpu_hours_low": gpuh_low, "gpu_hours": gpuh, "gpu_hours_high": gpuh_high}
            rows.append(row)
            out(f"{row['run']:34s} {model:13s} {m['trials']:7d} {row['calls']:7d} {row['input_per_call']:6.0f} "
                f"{row['serve_hours']:7.2f} {jobs:4d}/{jobs_high:<4d} "
                f"{gpuh_low:7.1f} /{gpuh:7.1f} /{gpuh_high:7.1f}")
    if rows:
        total = {k: sum(r[k] for r in rows) for k in ("trials", "calls", "gpu_hours_low", "gpu_hours", "gpu_hours_high")}
        out(f"{'TOTAL':34s} {'':13s} {total['trials']:7d} {total['calls']:7d} {'':6s} {'':7s} {'':9s} "
            f"{total['gpu_hours_low']:7.1f} /{total['gpu_hours']:7.1f} /{total['gpu_hours_high']:7.1f}")
        out("GPU-hours are allocated GPU-hours on the plan's GPUs (A100 for the Qwen3 runs and gpt-oss, H100 for "
            "Mistral and DeepSeek), including model loading; queue waiting is not included.")
    return rows


def rates() -> dict:
    """GPU-seconds per output token: round 1's, replaced by measured ones where ROUND4_RATES names a CSV."""
    per_token = dict(PER_TOKEN)
    if os.environ.get("ROUND4_RATES"):
        per_token.update(read_measured(Path(os.environ["ROUND4_RATES"])))
    return per_token


def jobs_for(path: Path, model: str, trials: int | None, m: dict | None = None, factor: float = JOB_FACTOR) -> int:
    """30-minute jobs to queue for one model (output tokens at JOB_FACTOR x the central assumption), scaled to the
    trials still to run, plus one spare. A job that finds nothing left exits before the model loads, and a run
    whose jobs ran out is resumed by submitting it again."""
    m = m or counts(path, models={model}).get(model)
    if not m or not m["trials"]:
        return 1
    if trials == 0:
        return 0
    share = 1.0 if trials is None else min(1.0, trials / m["trials"])
    _, jobs, _ = plan_row(model, gpu_seconds(model, m, rates(), factor) * share)
    return jobs + 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("runs", type=Path, nargs="+")
    parser.add_argument("--profiles", default=None, help="count only these target profiles, e.g. \"N NC\"")
    parser.add_argument("--measured", type=Path, default=None, help="CSV from cluster/throughput.py")
    parser.add_argument("--csv", type=Path, default=None)
    parser.add_argument("--jobs", default=None, metavar="MODEL", help="print only the number of 30-minute jobs")
    parser.add_argument("--trials", type=int, default=None, help="with --jobs: the trials still to run")
    args = parser.parse_args(argv)
    if args.jobs:
        print(jobs_for(args.runs[0], args.jobs, args.trials))
        return 0
    per_token = dict(PER_TOKEN)
    if args.measured:
        per_token.update(read_measured(args.measured))
    rows = estimate(args.runs, set(args.profiles.split()) if args.profiles else None, per_token)
    if args.csv and rows:
        with open(args.csv, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
