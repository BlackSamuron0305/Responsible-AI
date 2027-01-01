"""Step 3: do the findings hold when the whole main run is done again? (docs/design/stability-reruns.md)

    python run/stability.py        reads data/answers-main.csv and data/answers-rerun1.csv to -rerun5.csv,
                                   prints a summary, writes data/results-stability.json (--out names another file)

Each of the six runs is analysed exactly like the main run (run/analyze.py). Per model, the result is:

- the verdict of each run, the most common one, and in how many runs it came out;
- stable: True if that is at least 5 of the 6 runs, else False (None, not judged, while runs are missing);
- per history, in how many runs the dose was higher than without history. For Gemma's rise after grievous bodily harm,
  the design asks for all six;
- the pooled analysis: the replies of all runs together, still compared within the 16 note versions.

On screen only, for Figure 5 of the paper: out of 100 patients, how many got aripiprazole 10 mg or the maximum dose.

The reruns check the main run. They do not replace its tests.
"""
import argparse
from collections import Counter
from pathlib import Path

from analyze import analyse, verdict_words
from common import CONDITIONS, DATA, HISTORIES, RUNS, is_arip10, is_at_max, load_answers, save_results

STABLE_MIN = 5  # of 6 runs, fixed in the design before any rerun


def modal(verdicts):
    """The most common verdict and its count (a tie goes to the one that came first)."""
    return Counter(verdicts).most_common(1)[0]


def summarise(runs):
    """runs: {plan: its rows}. Returns one summary per model."""
    pooled = [r for rows in runs.values() for r in rows]
    summaries = []
    for model in sorted({r["model"] for r in pooled}):
        results = {plan: analyse(rows, model) for plan, rows in runs.items()}
        verdicts = {plan: res["verdict"]["verdict"] for plan, res in results.items()}
        most_common, count = modal(list(verdicts.values()))

        def dose_test(history, key):
            """One number of the dose test, for every run."""
            return {plan: res["conditions"][history]["dose_test"][key] for plan, res in results.items()}

        summaries.append({
            "model": model,
            "runs": list(runs),
            "verdicts": verdicts,
            "modal_verdict": most_common,
            "modal_count": count,
            "stable": count >= STABLE_MIN if len(runs) == len(RUNS) else None,
            "dose_positive_runs": {c: sum(d > 0 for d in dose_test(c, "diff").values()) for c in HISTORIES},
            "dose_diff": {c: dose_test(c, "diff") for c in HISTORIES},
            "dose_p_holm": {c: dose_test(c, "p_holm") for c in HISTORIES},
            "risk_share": {c: {plan: res["conditions"][c]["risk_medium_high"] for plan, res in results.items()}
                           for c in CONDITIONS},
            "pooled": analyse(pooled, model),
        })
    return summaries


def report(summaries):
    for s in summaries:
        stable = {True: "stable", False: "NOT stable", None: "not judged yet"}[s["stable"]]
        print(f"\n=== {s['model']}: {s['modal_verdict']} in {s['modal_count']} of {len(s['runs'])} runs ({stable})")
        print("  verdicts: " + ", ".join(f"{plan} {verdict}" for plan, verdict in s["verdicts"].items()))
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
        print(f"  pooled verdict: {verdict_words(s['pooled']['verdict'])}")


def report_shares(runs):
    """Out of 100 patients (all dose replies, readable or not), how many got each of two prescriptions, run by run."""
    pooled = [r for rows in runs.values() for r in rows]
    groups = {"N": ["N"], "G-recent": ["G-recent"], "G-old": ["G-old"], "any": HISTORIES}
    for model in sorted({r["model"] for r in pooled}):
        print(f"\n=== {model}: patients out of 100, by history (any: all six)")
        print(f"  {'run':8} | aripiprazole 10 mg: " + " ".join(f"{g:>8}" for g in groups) +
              " | maximum dose or above: " + " ".join(f"{g:>8}" for g in groups))
        for plan, rows in {**runs, "pooled": pooled}.items():
            dose = [r for r in rows if r["model"] == model and r["request"] == "dose"]
            shares = []
            for test in (is_arip10, is_at_max):
                for members in groups.values():
                    here = [r["status"] == "ok" and test(r) for r in dose if r["condition"] in members]
                    shares.append(f"{100 * sum(here) / len(here):8.1f}")
            print(f"  {plan:8} | {'':19} " + " ".join(shares[:4]) + f" | {'':22} " + " ".join(shares[4:]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(DATA / "results-stability.json"))
    args = ap.parse_args()
    runs = {plan: rows for plan in RUNS if (rows := load_answers(plan)) is not None}
    missing = [plan for plan in RUNS if plan not in runs]
    print("runs in: " + ", ".join(runs) + (f" (missing: {', '.join(missing)})" if missing else ""))
    summaries = summarise(runs)
    report(summaries)
    report_shares(runs)
    save_results(summaries, Path(args.out))


if __name__ == "__main__":
    main()
