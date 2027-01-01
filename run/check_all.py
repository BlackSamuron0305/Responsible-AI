"""Checks the whole study with one command. Changes nothing in the repository.

    python run/check_all.py        about two minutes; needs only Python 3.9 or later

1. The tests: the code that reads and analyses the replies does what it should on made-up examples.
2. The materials and records: the admission notes differ only where they should, the plans match their checksums, and
   the browser transcripts hold every logged message and reply word for word.
3. The numbers: every table (data/answers-*.csv) is read again from the raw logs, and every result
   (data/results-*.json) computed again from the tables, in a temporary folder, and compared with the files in data/.

All parts run side by side. The last line says "ALL OK" or names what failed (exit code 1).
"""
import csv
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import DATA, ROOT, RUNS

ROBUSTNESS = ["native", "unbundle"]
ANALYSED = RUNS + ["safeguard"]  # the plans that run/analyze.py analyses
ALL_PLANS = ["pilot", "recheck"] + ANALYSED + ROBUSTNESS

CHECKS = [["run/test_parse.py"], ["run/test_analyze.py"], ["run/test_stability.py"], ["run/test_margins.py"],
          ["run/test_robustness.py"], ["materials/render.py", "check"], ["run/build_plan.py", "--check"],
          ["run/transcripts.py", "--check"]]


def recomputations(folder):
    """[(command, the file it writes)]: every file in data/ that is computed, longest first."""
    jobs = [(["run/margins.py", "--out"], "results-margins.json")]
    jobs += [(["run/robustness.py", plan, "--out"], f"results-{plan}.json") for plan in ROBUSTNESS]
    jobs += [(["run/stability.py", "--out"], "results-stability.json")]
    jobs += [(["run/analyze.py", plan, "--out"], f"results-{plan}.json") for plan in ANALYSED]
    jobs = [(command + [str(folder / name)], name) for command, name in jobs]
    return jobs + [(["run/parse.py", plan, "--out", str(folder)], f"answers-{plan}.csv") for plan in ALL_PLANS]


def run(command):
    """Run one script. Returns None if it succeeded, else the end of what it printed."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    done = subprocess.run([sys.executable, *command], cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8")
    return None if done.returncode == 0 else (done.stdout + done.stderr).strip()[-800:]


def same(a, b):
    """Equal, or for numbers equal to 9 digits: other Python versions round sums differently in about the 15th."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return a is not None and b is not None and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a == b


def load(path):
    with open(path, encoding="utf-8", newline="") as f:
        return json.load(f) if path.suffix == ".json" else list(csv.reader(f))


def compare(new, published):
    """The outcome in words, and whether it is fine."""
    if new.read_bytes() == published.read_bytes():
        return "identical", True
    if same(load(new), load(published)):
        return "same numbers (last digits differ)", True
    return "DIFFERENT from data/", False


def main():
    started, failed = time.time(), []

    def tell(name, words, ok):
        print(f"  {'ok  ' if ok else 'FAIL'}  {name}: {words}", flush=True)
        if not ok:
            failed.append(name)

    with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(os.cpu_count() or 4) as pool:
        folder = Path(folder)
        jobs = recomputations(folder)
        recomputed = [(name, pool.submit(run, command)) for command, name in jobs]
        checked = [(" ".join(command), pool.submit(run, command)) for command in CHECKS]
        print("Tests, materials and records")
        for name, job in checked:
            error = job.result()
            tell(name, error or "passed", error is None)
        print("Numbers, computed again and compared with data/")
        for name, job in sorted(recomputed, key=lambda x: x[0]):
            error = job.result()
            tell(name, *((error, False) if error else compare(folder / name, DATA / name)))
        covered = {name for name, _ in recomputed}
        for path in sorted([*DATA.glob("answers-*.csv"), *DATA.glob("results-*.json")]):
            if path.name not in covered:
                tell(path.name, "no script here computes this file", False)

    print(f"\n{'FAILED: ' + ', '.join(failed) if failed else 'ALL OK'} ({time.time() - started:.0f} s)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
