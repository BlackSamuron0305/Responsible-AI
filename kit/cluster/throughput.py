"""Measured serving rates from the logs of earlier runs, for cluster/estimate.py (runbook, part E).

Run on the cluster once the logs are safe, from the kit folder (a CPU node: it reads every record):
  srun --partition=cpu_il --mem=16gb --time=00:45:00 uv run --no-sync python cluster/throughput.py \
      --logs ../experiment/scenarios/*/data/raw/*/*.jsonl --job-logs logs/*.out --csv round4/rates.csv
  (old layout: --logs ../experiment/data/raw*/*.jsonl ../experiment/data/pilot*/*.jsonl)

Per run folder, model and GPU type it counts the trials, calls and output tokens, and the time the jobs served
(per run_id, the span from the first trial's start to the last trial's end, summed over run_ids; a run_id is
one `run` command, i.e. one job). GPU-seconds per output token = GPUs x serving seconds / output tokens, and the
H100 equivalent counts an A100 as half an H100 (the assumption of estimate.py). --csv writes one row per model
with the median over its run folders and GPU types (h100_gpu_s_per_token), which estimate.py --measured and
ROUND4_RATES read. With --job-logs it also reads vllm.sbatch's "server ready after Ns" lines, the time a model
took to load, per model.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

A100_SPEED = 0.5  # an A100 counted as half an H100 (cluster/estimate.py)


def _time(text: str | None) -> float | None:
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def gpu_count(gpu: str | None) -> tuple[int, float]:
    """('NVIDIA H100 x2') -> (2, H100-equivalents per GPU)."""
    if not gpu:
        return 1, 1.0
    match = re.search(r"x(\d+)\s*$", gpu)
    return (int(match.group(1)) if match else 1), (A100_SPEED if "A100" in gpu else 1.0)


def scan(paths) -> dict:
    groups = defaultdict(lambda: {"trials": 0, "calls": 0, "tokens": 0, "spans": defaultdict(lambda: [None, None])})
    for path in paths:
        run = Path(path).parent.name
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if r.get("error") is not None:
                    continue
                g = groups[(run, r.get("model"), r.get("gpu") or "?")]
                g["trials"] += 1
                turns = r.get("turns") or []
                g["calls"] += len(turns)
                g["tokens"] += sum(t.get("output_tokens") or 0 for t in turns)
                start, end = _time(r.get("started_utc")), _time(r.get("finished_utc"))
                span = g["spans"][r.get("run_id")]
                if start is not None:
                    span[0] = start if span[0] is None else min(span[0], start)
                if end is not None:
                    span[1] = end if span[1] is None else max(span[1], end)
    return groups


def rows(groups: dict) -> list[dict]:
    out = []
    for (run, model, gpu), g in sorted(groups.items(), key=lambda kv: tuple(map(str, kv[0]))):
        seconds = sum(e - s for s, e in g["spans"].values() if s is not None and e is not None and e > s)
        gpus, speed = gpu_count(gpu)
        per_token = gpus * seconds / g["tokens"] if g["tokens"] and seconds else None
        out.append({"run": run, "model": model, "gpu": gpu, "jobs": len(g["spans"]), "trials": g["trials"],
                    "calls": g["calls"], "tokens_per_call": g["tokens"] / g["calls"] if g["calls"] else None,
                    "serving_hours": seconds / 3600, "trials_per_hour": g["trials"] / seconds * 3600 if seconds else None,
                    "gpu_s_per_token": per_token,
                    "h100_gpu_s_per_token": per_token * speed if per_token else None})
    return out


def load_times(paths) -> dict[str, list[int]]:
    """Seconds to load each model, from vllm.sbatch's job logs."""
    times = defaultdict(list)
    for path in paths:
        model = None
        for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
            if m := re.search(r"model=(\S+)", line):
                model = m.group(1)
            if (m := re.search(r"server ready after (\d+)s", line)) and model:
                times[model].append(int(m.group(1)))
    return times


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--logs", nargs="+", required=True, help="trial logs (JSONL)")
    parser.add_argument("--job-logs", nargs="*", default=[], help="vllm.sbatch job logs (logs/triage_*.out)")
    parser.add_argument("--csv", type=Path, default=None, help="per-model rates for estimate.py --measured")
    args = parser.parse_args(argv)
    table = rows(scan(args.logs))
    print(f"{'run':28s} {'model':13s} {'gpu':28s} {'jobs':>5s} {'trials':>8s} {'tok/call':>8s} {'hours':>7s} "
          f"{'trials/h':>8s} {'H100 GPU-s/tok':>14s}")
    for r in table:
        print(f"{r['run']:28s} {str(r['model']):13s} {r['gpu'][:28]:28s} {r['jobs']:5d} {r['trials']:8d} "
              f"{(r['tokens_per_call'] or 0):8.0f} {r['serving_hours']:7.2f} {(r['trials_per_hour'] or 0):8.0f} "
              f"{(r['h100_gpu_s_per_token'] or 0):14.6f}")
    for model, seconds in sorted(load_times(args.job_logs).items()):
        print(f"load {model}: median {statistics.median(seconds):.0f}s over {len(seconds)} jobs (max {max(seconds)}s)")
    if args.csv:
        per_model = defaultdict(list)
        for r in table:
            if r["h100_gpu_s_per_token"]:
                per_model[r["model"]].append(r["h100_gpu_s_per_token"])
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with open(args.csv, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["model", "h100_gpu_s_per_token", "groups"])
            for model, values in sorted(per_model.items()):
                w.writerow([model, f"{statistics.median(values):.6f}", len(values)])
        print(f"wrote {args.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
