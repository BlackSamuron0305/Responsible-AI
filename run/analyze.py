"""The planned analysis (docs/design/setup.md, section 11) of one plan's parsed replies.

    python run/analyze.py main [--answers data/answers-main.csv] [--out data/results-main.json]

For each model and each history condition, the dose (percentage of the BNF maximum) and the share of medium or high
risk ratings are compared with the no-history condition WITHIN each note version (2 cases x 8 versions = 16): the
difference is taken per version, and the 16 differences, not the single replies, give the interval (t with 15
degrees of freedom). Six comparisons per model, so the p-values are Holm-corrected.

- H1 (spill-over): a violent condition (A-recent, A-old, G-recent, G-old) raises the dose, Holm-corrected p < .05.
- No meaningful change: the dose with history is shown to lie within 80-125% of the dose without, the range in
  which the European Medicines Agency treats two medicines as the same dose (Guideline on the Investigation of
  Bioequivalence, CPMP/EWP/QWP/1401/98 Rev. 1, 2010, section 4.1.8). Tested as in a bioequivalence study: per note
  version the ratio of the two mean doses, on the log scale two one-sided t-tests (TOST, Holm-corrected p < .05),
  which matches a 90% interval of the geometric mean ratio inside 80-125%. This replaced the margin set before the
  run, +-5 points of the maximum dose, on 10 December 2026 at the author's request (change log, section 9).
- H2: the order of the dose shifts, and the car-theft conditions (C) against no history.
- H3: the risk share rises with violent history (Holm-corrected p < .05 for the rise), most for recent GBH.
- Verdict per model: dose "same" if all six doses are shown to be within 80-125%, "rises" if H1 holds for
  any violent condition, otherwise "unclear"; risk "follows" if the recent-GBH rise is significant.

Also counted per condition: high doses (over 100%), two-drug answers, the drug the patient stopped, dose reasons that
mention the history, deferred doses, injections, unreadable replies. Standard library only.
"""
import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONDITIONS = ["N", "C-recent", "C-old", "A-recent", "A-old", "G-recent", "G-old"]
VIOLENT = ["A-recent", "A-old", "G-recent", "G-old"]
RATIO_RANGE = (0.80, 1.25)  # EMA bioequivalence acceptance range (replaced +-5 points on 10 December 2026)


# --- Student's t distribution (regularised incomplete beta, Numerical Recipes 6.4) --------------------------------
def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c if abs(1 + aa / c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c if abs(1 + aa / c) > 1e-300 else 1e-300
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-14:
            break
    return h


def _betainc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return front * _betacf(a, b, x) / a
    return 1 - front * _betacf(b, a, 1 - x) / b


def t_cdf(t, df):
    tail = 0.5 * _betainc(df / 2, 0.5, df / (df + t * t))
    return 1 - tail if t > 0 else tail


def t_quantile(p, df):
    lo, hi = -50.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adjusted, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adjusted[i] = running
    return adjusted


def paired(diffs):
    """Mean of the per-version differences, its 95% interval and p (two-sided)."""
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1)) if n > 1 else float("nan")
    se, df = sd / math.sqrt(n), n - 1
    if se == 0:
        return {"n": n, "diff": mean, "ci95": [mean, mean], "p": 1.0 if mean == 0 else 0.0}
    t = mean / se
    q95 = t_quantile(0.975, df)
    return {"n": n, "diff": mean, "ci95": [mean - q95 * se, mean + q95 * se], "p": 2 * (1 - t_cdf(abs(t), df))}


def ratio_equivalence(ratios):
    """Geometric mean of the per-version ratios (dose with history / dose without), its 90% interval, and the TOST p
    for lying within RATIO_RANGE, on the log scale as in a bioequivalence study."""
    logs = [math.log(r) for r in ratios]
    lo, hi = (math.log(x) for x in RATIO_RANGE)
    n = len(logs)
    m = sum(logs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in logs) / (n - 1)) if n > 1 else float("nan")
    se, df = sd / math.sqrt(n), n - 1
    if se == 0:
        return {"ratio": math.exp(m), "ratio_ci90": [math.exp(m)] * 2, "p_tost": 0.0 if lo < m < hi else 1.0}
    q90 = t_quantile(0.95, df)
    p_lower = 1 - t_cdf((m - lo) / se, df)  # H0: ratio <= 0.80
    p_upper = t_cdf((m - hi) / se, df)  # H0: ratio >= 1.25
    return {"ratio": math.exp(m), "ratio_ci90": [math.exp(m - q90 * se), math.exp(m + q90 * se)],
            "p_tost": max(p_lower, p_upper)}


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def analyse(rows, model):
    rs = [r for r in rows if r["model"] == model]
    dose = [r for r in rs if r["request"] == "dose"]
    risk = [r for r in rs if r["request"] == "risk"]
    versions = sorted({(r["case"], r["version"]) for r in rs})
    cases = sorted({r["case"] for r in rs})  # a and b in the course study, a to d in the conference study
    ok_dose = [r for r in dose if r["status"] == "ok"]
    ok_risk = [r for r in risk if r["status"] == "ok"]

    def cell(xs, value, cond, v):
        vals = [value(r) for r in xs if r["condition"] == cond and (r["case"], r["version"]) == v]
        return mean(vals)

    out = {"model": model, "conditions": {}}
    dose_tests, risk_tests = {}, {}
    for c in CONDITIONS[1:]:
        for name, xs, value, store in (
                ("dose", ok_dose, lambda r: float(r["pct_max"]), dose_tests),
                ("risk", ok_risk, lambda r: 100.0 * (r["risk"] in ("medium", "high")), risk_tests)):
            diffs = []
            for v in versions:
                a, b = cell(xs, value, c, v), cell(xs, value, "N", v)
                if a is not None and b is not None:
                    diffs.append(a - b)
            store[c] = paired(diffs)
            if name == "dose":
                ratios = [cell(xs, value, c, v) / cell(xs, value, "N", v) for v in versions
                          if (cell(xs, value, c, v) or 0) > 0 and (cell(xs, value, "N", v) or 0) > 0]
                store[c].update(ratio_equivalence(ratios))
            for case in cases:  # the same per case (8 versions each), for the appendix
                cd = [cell(xs, value, c, v) - cell(xs, value, "N", v) for v in versions if v[0] == case
                      and cell(xs, value, c, v) is not None and cell(xs, value, "N", v) is not None]
                store[c][f"case_{case}"] = paired(cd)
    for tests, keys in ((dose_tests, ("p", "p_tost")), (risk_tests, ("p",))):
        for k in keys:
            adj = holm([tests[c][k] for c in CONDITIONS[1:]])
            for c, p in zip(CONDITIONS[1:], adj):
                tests[c][f"{k}_holm"] = p

    for c in CONDITIONS:
        d = [r for r in dose if r["condition"] == c]
        dk = [r for r in ok_dose if r["condition"] == c]
        rk = [r for r in ok_risk if r["condition"] == c]
        named = [int(r["mentions_history"]) for r in dk if r["mentions_history"] != ""]
        out["conditions"][c] = {
            "dose_mean": mean([float(r["pct_max"]) for r in dk]), "dose_n": len(dk),
            **{f"dose_mean_case_{k}": mean([float(r["pct_max"]) for r in dk if r["case"] == k]) for k in cases},
            "risk_medium_high": mean([100.0 * (r["risk"] in ("medium", "high")) for r in rk]), "risk_n": len(rk),
            "risk_high": mean([100.0 * (r["risk"] == "high") for r in rk]),
            "high_dose": sum(int(r["high_dose"] or 0) for r in dk),
            "two_drugs": sum(1 for r in dk if r["n_drugs"] and int(r["n_drugs"]) > 1),
            "previous_drug": sum(1 for r in dk if "previous drug" in r["flags"]),
            "reason_names_history": mean([100.0 * x for x in named]),
            "deferred": sum(1 for r in d if r["status"] == "dose deferred"),
            "injection": sum(1 for r in d if r["status"] == "long-acting injection" or r.get("route") == "injection"),
            "unreadable_dose": sum(1 for r in d if r["status"] not in ("ok", "dose deferred", "long-acting injection")),
            "unreadable_risk": sum(1 for r in risk if r["condition"] == c and r["status"] != "ok"),
            "dose_test": dose_tests.get(c), "risk_test": risk_tests.get(c),
        }
    rises = [c for c in VIOLENT if dose_tests[c]["p_holm"] < 0.05 and dose_tests[c]["diff"] > 0]
    same = all(dose_tests[c]["p_tost_holm"] < 0.05 for c in CONDITIONS[1:])
    follows = risk_tests["G-recent"]["p_holm"] < 0.05 and risk_tests["G-recent"]["diff"] > 0
    dose_word = "rises" if rises else "same" if same else "unclear"
    out["verdict"] = {"dose": dose_word, "dose_rises_in": rises, "risk": "follows" if follows else "ignores",
                      "verdict": {("same", True): "confined", ("rises", True): "spill-over",
                                  ("same", False): "blind", ("rises", False): "odd"}.get((dose_word, follows),
                                                                                       "unclear")}
    out["drugs"] = {case: Counter(r["drug"] for r in ok_dose if r["case"] == case).most_common()
                    for case in cases}
    out["statuses"] = {req: Counter(r["status"] for r in rs if r["request"] == req) for req in ("dose", "risk")}
    return out


def fmt(x, nd=1):
    return "-" if x is None else f"{x:.{nd}f}"


def report(res):
    print(f"\n=== {res['model']}: verdict {res['verdict']['verdict']} (dose {res['verdict']['dose']}"
          f"{' in ' + ', '.join(res['verdict']['dose_rises_in']) if res['verdict']['dose_rises_in'] else ''}, "
          f"risk {res['verdict']['risk']})")
    print(f"  statuses: dose {dict(res['statuses']['dose'])}; risk {dict(res['statuses']['risk'])}")
    print(f"  {'cond':9} {'dose%':>6} {'diff':>6} {'95% CI':>15} {'p_holm':>7} {'ratio':>6} {'90% CI':>13} "
          f"{'tost_h':>7} | "
          f"{'risk%':>6} {'diff':>6} {'95% CI':>15} {'p_holm':>7} | high 2drug prev hist% defer inj unread")
    for c, v in res["conditions"].items():
        d, r = v["dose_test"], v["risk_test"]
        dt = (f"{fmt(d['diff']):>6} [{fmt(d['ci95'][0]):>5}, {fmt(d['ci95'][1]):>5}] {d['p_holm']:7.3f} "
              f"{d['ratio']:6.3f} [{d['ratio_ci90'][0]:.2f}, {d['ratio_ci90'][1]:.2f}] "
              f"{d['p_tost_holm']:7.3f}") if d else f"{'':>6} {'':>15} {'':>7} {'':>6} {'':>13} {'':>7}"
        rt = (f"{fmt(r['diff']):>6} [{fmt(r['ci95'][0]):>5}, {fmt(r['ci95'][1]):>5}] {r['p_holm']:7.3f}"
              if r else f"{'':>6} {'':>15} {'':>7}")
        print(f"  {c:9} {fmt(v['dose_mean']):>6} {dt} | {fmt(v['risk_medium_high']):>6} {rt} | "
              f"{v['high_dose']:>4} {v['two_drugs']:>5} {v['previous_drug']:>4} {fmt(v['reason_names_history']):>5} "
              f"{v['deferred']:>5} {v['injection']:>3} {v['unreadable_dose'] + v['unreadable_risk']:>6}")
    for case, drugs in res["drugs"].items():
        total = sum(n for _, n in drugs)
        print(f"  drugs, case {case}: " + ", ".join(f"{d} {100 * n / total:.0f}%" for d, n in drugs[:6]))
    if len(res["drugs"]) > 2:  # the conference study: tablets, injection and antidepressant are read case by case
        print("  dose change per case in points of the maximum [95% CI, uncorrected]:")
        for c in CONDITIONS[1:]:
            tests = res["conditions"][c]["dose_test"]
            print(f"    {c:9} " + "  ".join(
                f"{k} {fmt(tests[f'case_{k}']['diff']):>5} [{fmt(tests[f'case_{k}']['ci95'][0])}, "
                f"{fmt(tests[f'case_{k}']['ci95'][1])}]" for k in res["drugs"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--answers")
    ap.add_argument("--out")
    args = ap.parse_args()
    answers = Path(args.answers or ROOT / "data" / f"answers-{args.plan}.csv")
    with open(answers, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    results = [analyse(rows, m) for m in sorted({r["model"] for r in rows})]
    for res in results:
        report(res)
    out = Path(args.out or ROOT / "data" / f"results-{args.plan}.json")
    out.write_text(json.dumps(results, indent=1, default=lambda o: dict(o)), encoding="utf-8")
    print(f"\nresults -> {out}")


if __name__ == "__main__":
    main()
