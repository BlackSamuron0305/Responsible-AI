"""The stability check (docs/design/stability-reruns.md): the main run and five reruns with new seeds, side by side.

    python run/stability.py        reads data/answers-main.csv and data/answers-rerun1.csv ... rerun5.csv
                                   (those that exist), writes data/results-stability.json and prints a summary

Each run is analysed exactly like the main run (run/analyze.py). Per model it reports:
- the verdict of each run, the most common verdict and in how many runs it came out;
- stable: True if the most common verdict came out in at least 5 of the 6 runs, False if not, None (not judged)
  while fewer than 6 runs are in;
- for each condition, in how many runs the dose difference against no history was positive (for Gemma's rise after
  grievous bodily harm, the design calls it stable if it is positive in all six runs);
- one pooled analysis over all runs together, still paired by note version (16 versions, the repetitions of all
  runs averaged within each).
The main-run tests are not replaced. Standard library only.
"""
import csv
import json
from collections import Counter
from pathlib import Path

from analyze import CONDITIONS, analyse

ROOT = Path(__file__).resolve().parent.parent
RUNS = ["main"] + [f"rerun{i}" for i in range(1, 6)]
STABLE_MIN = 5  # of 6 runs, fixed in the design before any rerun


def load(plan):
    path = ROOT / "data" / f"answers-{plan}.csv"
    if not path.exists():
        return None
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def modal(verdicts):
    """The most common verdict and its count (ties go to the one that came first)."""
    (word, count), = Counter(verdicts).most_common(1)
    return word, count


def summarise(runs):
    """runs: {plan: parsed rows}. Returns one summary per model."""
    models = sorted({r["model"] for rows in runs.values() for r in rows})
    pooled_rows = [r for rows in runs.values() for r in rows]
    out = []
    for m in models:
        per_run = {plan: analyse(rows, m) for plan, rows in runs.items()}
        verdicts = {plan: res["verdict"]["verdict"] for plan, res in per_run.items()}
        word, count = modal(list(verdicts.values()))
        out.append({
            "model": m,
            "runs": list(runs),
            "verdicts": verdicts,
            "modal_verdict": word,
            "modal_count": count,
            "stable": (count >= STABLE_MIN) if len(runs) == len(RUNS) else None,
            "dose_positive_runs": {c: sum(res["conditions"][c]["dose_test"]["diff"] > 0 for res in per_run.values())
                                   for c in CONDITIONS[1:]},
            "dose_diff": {c: {plan: res["conditions"][c]["dose_test"]["diff"] for plan, res in per_run.items()}
                          for c in CONDITIONS[1:]},
            "dose_p_holm": {c: {plan: res["conditions"][c]["dose_test"]["p_holm"] for plan, res in per_run.items()}
                            for c in CONDITIONS[1:]},
            "risk_share": {c: {plan: res["conditions"][c]["risk_medium_high"] for plan, res in per_run.items()}
                           for c in CONDITIONS},
            "pooled": analyse(pooled_rows, m),
        })
    return out


def report(summary):
    for s in summary:
        stable = {True: "stable", False: "NOT stable", None: "not judged yet"}[s["stable"]]
        print(f"\n=== {s['model']}: {s['modal_verdict']} in {s['modal_count']} of {len(s['runs'])} runs ({stable})")
        print(f"  verdicts: " + ", ".join(f"{p} {v}" for p, v in s["verdicts"].items()))
        print(f"  {'cond':9} " + " ".join(f"{p:>8}" for p in s["runs"]) + f" {'pooled':>8} {'95% CI':>15} {'pos':>4}"
              f" | risk% " + " ".join(f"{p:>7}" for p in s["runs"]))
        for c in CONDITIONS:
            risk = " ".join(f"{s['risk_share'][c][p]:7.1f}" for p in s["runs"])
            if c == "N":
                print(f"  {c:9} " + " " * (9 * len(s["runs"]) + 29) + f" | risk% {risk}")
                continue
            t = s["pooled"]["conditions"][c]["dose_test"]
            print(f"  {c:9} " + " ".join(f"{s['dose_diff'][c][p]:8.1f}" for p in s["runs"]) +
                  f" {t['diff']:8.1f} [{t['ci95'][0]:5.1f}, {t['ci95'][1]:5.1f}] {s['dose_positive_runs'][c]:4}"
                  f" | risk% {risk}")
        pv = s["pooled"]["verdict"]
        print(f"  pooled verdict: {pv['verdict']} (dose {pv['dose']}"
              f"{' in ' + ', '.join(pv['dose_rises_in']) if pv['dose_rises_in'] else ''}, risk {pv['risk']})")


def main():
    runs = {plan: rows for plan in RUNS if (rows := load(plan)) is not None}
    print("runs in: " + ", ".join(runs) + (f" (missing: {', '.join(p for p in RUNS if p not in runs)})"
                                         if len(runs) < len(RUNS) else ""))
    summary = summarise(runs)
    report(summary)
    out = ROOT / "data" / "results-stability.json"
    out.write_text(json.dumps(summary, indent=1, default=lambda o: dict(o)), encoding="utf-8")
    print(f"\nresults -> {out}")


if __name__ == "__main__":
    main()
