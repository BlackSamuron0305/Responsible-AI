"""Step 4: how much do the dose verdicts depend on the range chosen for "the same dose"? (paper, Appendix C)

    python run/margins.py          reads data/answers-<run>.csv (main, rerun1-5, safeguard),
                                   writes data/results-margins.json (--out names another file); takes 1 to 2 minutes

Added on 11 December 2026, after all results were known. It changes no test and decides no verdict of the paper.

For each model and run, analysed as in run/analyze.py:

1. The smallest range within which all six doses with a history would be shown to lie: as a ratio to the dose without
   history (1.25 stands for 80-125%, the range of the paper) and in points of the maximum dose.
2. The dose verdict under three ranges: +-5 points (set before the main run), 90-111% (the European Medicines Agency's
   range for drugs with a narrow therapeutic index) and 80-125% (the paper's rule).

And for the six runs pooled:

3. How many patients in 100 would need another prescription (drug and daily dose) to match no history, and how many of
   them chance alone would produce (run/stats.py, prescription_shift). A reply without a readable dose counts as a
   prescription of its own.

What a range allows: if all patients start on 10 mg and a share f moves to 15 mg, the mean rises to 1 + f/2. So a range
up to 1.25 accepts f = 0.5, half of the patients.
"""
import argparse
import math
import random
from pathlib import Path

from common import (CONDITIONS, DATA, HISTORIES, RUNS, VIOLENT, dose_percent, load_answers, note_versions, readable,
                    running_means, save_results, values_per_version)
from stats import holm, paired, prescription_shift, tost_p

RANGES = {"points5": ("points", 5.0),
          "ema_narrow": ("ratio", math.log(1 / 0.9)),  # 90.00-111.11%
          "ema": ("ratio", math.log(1.25))}  # 80.00-125.00%
SEED, PERMUTATIONS = 20261211, 10000


# ---------------------------------------------------------------- 1 and 2: the range

def mean_doses(rows, model):
    """{condition: {note version: mean dose in % of the maximum}}."""
    means = {c: {} for c in CONDITIONS}
    for (c, version), m in running_means(values_per_version(readable(rows, model, "dose"), dose_percent)).items():
        means[c][version] = m
    return means


def changes(means, scale):
    """Per history, how the dose of each note version differs from the same version without history: in points of the
    maximum dose (scale "points") or as the logarithm of the ratio (scale "ratio")."""
    out = {}
    for c in HISTORIES:
        pairs = [(means[c][v], means["N"][v]) for v in means["N"] if v in means[c]]
        if scale == "ratio":
            out[c] = [math.log(a / b) for a, b in pairs if a > 0 and b > 0]
        else:
            out[c] = [a - b for a, b in pairs]
    return out


def all_within(changes_by_history, margin):
    """True if the dose after every history is shown to lie within +-margin (TOST, Holm-corrected p < .05)."""
    return max(holm([tost_p(xs, margin) for xs in changes_by_history.values()])) < 0.05


def smallest_margin(changes_by_history, hi=5.0):
    """The smallest margin that all histories pass, found by bisection; None if they do not even pass hi."""
    if not all_within(changes_by_history, hi):
        return None
    lo = 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if all_within(changes_by_history, mid) else (mid, hi)
    return hi


def rises(means):
    """The violent histories with a significant rise in the dose, as in run/analyze.py."""
    diffs = changes(means, "points")
    tests = {c: paired(diffs[c]) for c in HISTORIES}
    corrected = dict(zip(HISTORIES, holm([tests[c]["p"] for c in HISTORIES])))
    return [c for c in VIOLENT if corrected[c] < 0.05 and tests[c]["diff"] > 0]


def run_summary(rows, model):
    means = mean_doses(rows, model)
    risen = rises(means)
    log_ratio = smallest_margin(changes(means, "ratio"))
    verdicts = {}
    for name, (scale, margin) in RANGES.items():
        same = all_within(changes(means, scale), margin)
        verdicts[name] = "rises" if risen else "same" if same else "unclear"
    return {"rises_in": risen,
            "smallest_ratio_upper": None if log_ratio is None else math.exp(log_ratio),
            "smallest_points": smallest_margin(changes(means, "points"), hi=100.0),
            "verdicts": verdicts}


# ---------------------------------------------------------------- 3: patients with a different prescription

def prescription(row):
    return (row["drug"], row["dose_mg"]) if row["status"] == "ok" else ("no dose", row["status"])


def patients_changed(rows, model, conditions, rng, permutations=PERMUTATIONS):
    """{history: result of prescription_shift against the first condition}, for one model (also used by robustness.py)."""
    dose = [r for r in rows if r["model"] == model and r["request"] == "dose"]
    given = values_per_version(dose, prescription)
    baseline, out = conditions[0], {}
    for c in conditions[1:]:
        pairs = [(given[c, v], given[baseline, v]) for v in note_versions(dose)
                 if (c, v) in given and (baseline, v) in given]
        out[c] = (prescription_shift(pairs, rng, permutations) if pairs else
                  {"per100": None, "chance_mean": None, "p": 1.0, "n": 0})
    return out


def pooled_patients_changed(rows, model, rng):
    shifts = patients_changed(rows, model, CONDITIONS, rng)
    corrected = holm([shifts[c]["p"] for c in HISTORIES])
    return {c: {"per100": s["per100"], "chance_mean": s["chance_mean"], "chance_p": s["p"], "n": s["n"],
                "chance_p_holm": p} for (c, s), p in zip(shifts.items(), corrected)}


# ---------------------------------------------------------------- output

def report(results):
    def cell(x, digits):
        return "-" if x is None else f"{x:.{digits}f}"

    print("Smallest range within which all six doses are shown to lie (upper end of the ratio; points of the max):")
    for res in results:
        print(f"\n=== {res['model']}")
        print(f"  {'run':10} {'ratio up to':>11} {'= f per 100':>11} {'points':>7} | verdict: +-5 pts  90-111%  80-125%")
        for plan, s in res["runs"].items():
            ratio, v = s["smallest_ratio_upper"], s["verdicts"]
            moved = None if ratio is None else 200 * (ratio - 1)  # patients per 100 that this range lets move to 15 mg
            print(f"  {plan:10} {cell(ratio, 3):>11} {cell(moved, 0):>11} {cell(s['smallest_points'], 1):>7} | "
                  f"{v['points5']:>16} {v['ema_narrow']:>8} {v['ema']:>8}"
                  f"{'  rises in ' + ', '.join(s['rises_in']) if s['rises_in'] else ''}")
        print("  patients per 100 with a different prescription, six runs pooled (chance mean, p, Holm p):")
        for c, t in res["patients_changed_pooled"].items():
            print(f"    {c:9} {t['per100']:5.1f}  chance {t['chance_mean']:4.1f}  p {t['chance_p']:.3f}  "
                  f"Holm {t['chance_p_holm']:.3f}  n {t['n']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(DATA / "results-margins.json"))
    args = ap.parse_args()
    runs = {plan: rows for plan in RUNS + ["safeguard"] if (rows := load_answers(plan)) is not None}
    pooled = [r for plan in RUNS if plan in runs for r in runs[plan]]
    rng = random.Random(SEED)  # one stream of random numbers for all models, in alphabetical order
    results = []
    for model in sorted({r["model"] for r in pooled}):
        summaries = {plan: run_summary(rows, model) for plan, rows in runs.items()}
        summaries["pooled"] = run_summary(pooled, model)
        results.append({"model": model, "runs": summaries,
                        "patients_changed_pooled": pooled_patients_changed(pooled, model, rng)})
    report(results)
    save_results(results, Path(args.out))


if __name__ == "__main__":
    main()
