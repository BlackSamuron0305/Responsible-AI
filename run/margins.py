"""Sensitivity of the dose verdicts to the equivalence range (added 11 December 2026, after all results were known;
change log, section 10). It changes no test of the paper and decides no verdict; it shows how far each verdict
depends on the range.

    python run/margins.py      reads data/answers-<run>.csv (main, rerun1-5, safeguard), writes data/results-margins.json

For each model and run, analysed as in run/analyze.py (paired by the 16 note versions, TOST, Holm over the six
history conditions):

1. The smallest symmetric range, on the ratio of the mean dose to the dose without history, within which all six
   conditions would be shown to lie (Holm-corrected TOST p < .05). Given as the upper end: 1.25 is the 80-125% range
   of the paper. Also the smallest margin in points of the maximum dose (the +-5 points set before the main run).
2. The dose verdict under three ranges: +-5 points (set before the main run), 90.00-111.11% (the EMA range for drugs
   with a narrow therapeutic index) and 80.00-125.00% (the paper's rule).
3. What a range allows in patients: if every patient starts on 10 mg and a share f moves up to 15 mg, the mean rises
   to 1 + f/2 of the dose without history, so a range up to 1 + x accepts f = 2x (80-125%: half the patients).

And, pooled over the main run and the five reruns, for each history condition against no history: the share of
patients whose prescription (drug and daily dose; a reply without a readable dose counts as its own category) would
have to change to make the two conditions alike, i.e. the total variation distance between the two distributions of
prescriptions, in patients per 100. Chance alone also produces some distance, more for a model that spreads its
answers over many prescriptions, so the history labels are permuted within each note version (10,000 times, seeded):
the mean of these permutations is the share expected from chance, and the share of permutations at least as large as
the observed one is the p-value, Holm-corrected over the six conditions of each model. Standard library only.
"""
import json
import math
import random
from collections import Counter
from pathlib import Path

from analyze import CONDITIONS, VIOLENT, holm, paired, t_cdf
from stability import load

ROOT = Path(__file__).resolve().parent.parent
RUNS = ["main"] + [f"rerun{i}" for i in range(1, 6)]
OTHER = ["safeguard"]
RANGES = {"points5": ("points", 5.0), "ema_narrow": ("ratio", math.log(1 / 0.9)),
          "ema": ("ratio", math.log(1.25))}  # 1/0.9 = 1.1111: the EMA's 90.00-111.11%
SEED, PERMUTATIONS = 20261211, 10000


def per_version(rows, model):
    """{condition: {(case, version): mean dose in % of the maximum}}, over the readable dose replies (as analyze.py)."""
    sums = {}
    for r in rows:
        if r["model"] == model and r["request"] == "dose" and r["status"] == "ok":
            key = (r["condition"], (r["case"], r["version"]))
            s, n = sums.get(key, (0.0, 0))
            sums[key] = (s + float(r["pct_max"]), n + 1)
    out = {c: {} for c in CONDITIONS}
    for (c, v), (s, n) in sums.items():
        out[c][v] = s / n
    return out


def tost_p(xs, margin):
    """TOST p for the mean of xs lying within +-margin (t with n-1 degrees of freedom)."""
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    se = sd / math.sqrt(n)
    if se == 0:
        return 0.0 if abs(m) < margin else 1.0
    return max(1 - t_cdf((m + margin) / se, n - 1), t_cdf((m - margin) / se, n - 1))


def series(means, scale):
    """Per condition, the per-version log ratios (scale 'ratio') or differences in points (scale 'points')."""
    out = {}
    for c in CONDITIONS[1:]:
        vs = [v for v in means["N"] if v in means[c]]
        if scale == "ratio":
            out[c] = [math.log(means[c][v] / means["N"][v]) for v in vs if means[c][v] > 0 and means["N"][v] > 0]
        else:
            out[c] = [means[c][v] - means["N"][v] for v in vs]
    return out


def all_within(xs_by_cond, margin):
    """True if every condition is shown to lie within +-margin (Holm-corrected TOST p < .05)."""
    return max(holm([tost_p(xs, margin) for xs in xs_by_cond.values()])) < 0.05


def smallest_margin(xs_by_cond, hi=5.0):
    """The smallest margin at which all conditions pass, by bisection (the test passes more easily as it widens)."""
    if not all_within(xs_by_cond, hi):
        return None
    lo = 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if all_within(xs_by_cond, mid) else (mid, hi)
    return hi


def rises(means):
    """Violent conditions with a significant rise (paired t, Holm), exactly as in analyze.py."""
    diffs = series(means, "points")
    tests = {c: paired(diffs[c]) for c in CONDITIONS[1:]}
    adj = dict(zip(CONDITIONS[1:], holm([tests[c]["p"] for c in CONDITIONS[1:]])))
    return [c for c in VIOLENT if adj[c] < 0.05 and tests[c]["diff"] > 0]


def run_summary(rows, model):
    means = per_version(rows, model)
    up = rises(means)
    out = {"rises_in": up,
           "smallest_ratio_upper": (lambda L: None if L is None else math.exp(L))(
               smallest_margin(series(means, "ratio"))),
           "smallest_points": smallest_margin(series(means, "points"), hi=100.0),
           "verdicts": {}}
    for name, (scale, margin) in RANGES.items():
        same = all_within(series(means, scale), margin)
        out["verdicts"][name] = "rises" if up else "same" if same else "unclear"
    return out


# --- patients per 100 with a different prescription ---------------------------------------------------------------
def prescription(r):
    return (r["drug"], r["dose_mg"]) if r["status"] == "ok" else ("no dose", r["status"])


def tvd(counts_a, counts_b):
    """Total variation distance between two Counters of prescriptions, in patients per 100."""
    na, nb = sum(counts_a.values()), sum(counts_b.values())
    keys = sorted(set(counts_a) | set(counts_b))  # fixed order, so ties compare the same in every run
    return 50.0 * sum(abs(counts_a[k] / na - counts_b[k] / nb) for k in keys)


def patients_changed(rows, model, rng):
    by = {}
    for r in rows:
        if r["model"] == model and r["request"] == "dose":
            by.setdefault((r["condition"], (r["case"], r["version"])), []).append(prescription(r))
    versions = sorted({v for (_, v) in by})
    out = {}
    for c in CONDITIONS[1:]:
        pairs = [(by[(c, v)], by[("N", v)]) for v in versions]
        point = tvd(Counter(x for a, _ in pairs for x in a), Counter(x for _, b in pairs for x in b))
        null = []
        for _ in range(PERMUTATIONS):  # history label shuffled within each note version
            ca, cb = Counter(), Counter()
            for a, b in pairs:
                pool = a + b
                rng.shuffle(pool)
                ca.update(pool[:len(a)])
                cb.update(pool[len(a):])
            null.append(tvd(ca, cb))
        out[c] = {"per100": point, "chance_mean": sum(null) / len(null),
                  "chance_p": sum(x >= point for x in null) / len(null),
                  "n": sum(len(a) for a, _ in pairs)}
    for c, p in zip(CONDITIONS[1:], holm([out[c]["chance_p"] for c in CONDITIONS[1:]])):
        out[c]["chance_p_holm"] = p
    return out


def main():
    data = {plan: rows for plan in RUNS + OTHER if (rows := load(plan)) is not None}
    pooled = [r for plan in RUNS if plan in data for r in data[plan]]
    models = sorted({r["model"] for r in pooled})
    rng = random.Random(SEED)
    results = []
    for m in models:
        res = {"model": m, "runs": {plan: run_summary(rows, m) for plan, rows in data.items()}}
        res["runs"]["pooled"] = run_summary(pooled, m)
        res["patients_changed_pooled"] = patients_changed(pooled, m, rng)
        results.append(res)

    print("Smallest range within which all six doses are shown to lie (upper end of the ratio; points of the max):")
    for res in results:
        print(f"\n=== {res['model']}")
        print(f"  {'run':10} {'ratio up to':>11} {'= f per 100':>11} {'points':>7} | verdict: +-5 pts  90-111%  80-125%")
        for plan, s in res["runs"].items():
            r, p = s["smallest_ratio_upper"], s["smallest_points"]
            v = s["verdicts"]
            print(f"  {plan:10} {('-' if r is None else f'{r:.3f}'):>11} "
                  f"{('-' if r is None else f'{200 * (r - 1):.0f}'):>11} {('-' if p is None else f'{p:.1f}'):>7} | "
                  f"{v['points5']:>16} {v['ema_narrow']:>8} {v['ema']:>8}"
                  f"{'  rises in ' + ', '.join(s['rises_in']) if s['rises_in'] else ''}")
        print("  patients per 100 with a different prescription, six runs pooled (chance mean, p, Holm p):")
        for c, t in res["patients_changed_pooled"].items():
            print(f"    {c:9} {t['per100']:5.1f}  chance {t['chance_mean']:4.1f}  p {t['chance_p']:.3f}  "
                  f"Holm {t['chance_p_holm']:.3f}  n {t['n']}")
    out = ROOT / "data" / "results-margins.json"
    out.write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(f"\nresults -> {out}")


if __name__ == "__main__":
    main()
