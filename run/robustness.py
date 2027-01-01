"""Step 5: the two robustness runs, analysed by rules fixed before their data (docs/design/robustness-runs.md).

    python run/robustness.py native       reads data/answers-native.csv, writes data/results-native.json
    python run/robustness.py unbundle     the same for unbundle
                                          (--answers, --out and --permutations change the files and the 10,000 shuffles)

native    the main run again, with each developer's own sampling settings (mistral-native, qwen-native, gemma-native)
unbundle  no history, car theft, grievous bodily harm with a community order (V), fraud with prison (P) and grievous
          bodily harm with prison (G), with the same risk line in every note

As in run/analyze.py, each history is compared with no history within the 16 note versions. Five measures:

| Name | Measure | Test |
| --- | --- | --- |
| dose | mean dose in % of the maximum, and its ratio | paired t-test; 80-125% range (as analyze.py) |
| arip10 | patients per 100 on aripiprazole 10 mg | exact sign-flip test |
| at_max | patients per 100 at or above the maximum dose | exact sign-flip test |
| changed | patients per 100 with a different prescription | permutation test (as margins.py) |
| risk | medium or high risk ratings per 100 | paired t-test |

Each measure is Holm-corrected over the histories of the plan, within each model. For arip10 and at_max, "any history"
against none is reported as well; no rule uses it.

The rules fixed in advance:

- native, Gemma only: its drop on 10 mg after both kinds of grievous bodily harm "holds" if it is lower in both and
  significant in at least one, is "gone" if both differences are smaller than 5 per 100, and is "unclear" otherwise.
  Mistral and Qwen are reported without a rule.
- unbundle: which histories differ from none, and what that pattern points to (READINGS below).

Standard library only (Python 3.9 or later).
"""
import argparse
import random
from collections import Counter
from pathlib import Path

import build_plan  # the conditions of each plan (and, through it, materials/render.py)
from analyze import fmt
from common import (DATA, ROOT, dose_percent, is_arip10, is_at_max, is_elevated_risk, note_versions, read_rows, readable,
                    running_means, save_results, values_per_version)
from margins import PERMUTATIONS, SEED, patients_changed
from stats import holm, mean, paired, ratio_equivalence, sign_flip

render = build_plan.render
ALPHA = 0.05
GONE_BELOW = 5.0  # patients per 100: smaller differences in every condition of a rule count as "gone"
MEASURES = ["dose", "arip10", "at_max", "changed", "risk"]
LABELS = {"dose": "mean dose", "arip10": "aripiprazole 10 mg", "at_max": "at the maximum dose",
          "changed": "different prescription", "risk": "medium or high risk"}
# Per model with a rule: the measure, the histories, and the direction of the main run's shift (-1: fewer patients).
NATIVE_RULES = {
    "gemma": ("arip10", ["G-recent", "G-old"], -1),
}
# The plan unbundle: which conditions differ from N -> what the pattern points to. Any other set: "other pattern".
READINGS = [
    ({"C-recent", "V-recent", "P-recent", "G-recent"}, "any history"),
    ({"V-recent", "G-recent"}, "violence"),
    ({"P-recent", "G-recent"}, "custody"),
    ({"G-recent"}, "the combination of violence and custody"),
    (set(), "no shift"),
]


def conditions_of(plan):
    return build_plan.PLANS[plan].get("conditions", render.CONDITIONS)


def base_name(model):
    return model[:-len("-native")] if model.endswith("-native") else model


def pairs(means, c, versions, baseline="N"):
    """(with history, without) per note version, for the versions that have replies in both conditions."""
    return [(means[c, v], means[baseline, v]) for v in versions if (c, v) in means and (baseline, v) in means]


def paired_t(diffs):
    """stats.paired, kept from failing when fewer than two versions have replies in both conditions."""
    if len(diffs) < 2:
        return {"n": len(diffs), "diff": mean(diffs), "ci95": None, "p": 1.0}
    return paired(diffs)


def ratio_test(ratios):
    """stats.ratio_equivalence, kept from failing in the same way."""
    if len(ratios) < 2:
        return {"ratio": None, "ratio_ci90": None, "p_tost": 1.0}
    return ratio_equivalence(ratios)


def native_rule(tests, measure, conds, direction):
    """Does the main run's shift hold at the developers' settings?"""
    diffs = [tests[measure][c]["diff"] for c in conds]
    if None in diffs:
        word = "unclear"
    elif all(direction * d > 0 for d in diffs) and min(tests[measure][c]["p_holm"] for c in conds) < ALPHA:
        word = "holds"
    elif all(abs(d) < GONE_BELOW for d in diffs):
        word = "gone"
    else:
        word = "unclear"
    return {"measure": measure, "conditions": conds, "direction": "lower" if direction < 0 else "higher",
            "diffs": dict(zip(conds, diffs)), "p_holm": {c: tests[measure][c]["p_holm"] for c in conds},
            "verdict": word}


def unbundle_reading(tests, measure, conditions):
    """What the pattern of shifted conditions points to: violence, custody, any history ..."""
    shifted = [c for c in conditions[1:] if tests[measure][c]["p_holm"] < ALPHA]
    reading = next((label for s, label in READINGS if s == set(shifted)), "other pattern")
    return {"shifted": shifted, "reading": reading,
            "second_line_needed": "no" if "G-recent" in shifted else "not shown"}


def run_tests(rows, model, conditions, permutations):
    """{measure: {history: test against no history}}, Holm-corrected, and the reported comparison of any history."""
    versions = note_versions([r for r in rows if r["model"] == model])
    dose, risk = readable(rows, model, "dose"), readable(rows, model, "risk")
    means = {"dose": running_means(values_per_version(dose, dose_percent)),
             "arip10": running_means(values_per_version(dose, lambda r: 100.0 * is_arip10(r))),
             "at_max": running_means(values_per_version(dose, lambda r: 100.0 * is_at_max(r))),
             "risk": running_means(values_per_version(risk, lambda r: 100.0 * is_elevated_risk(r)))}
    baseline, histories = conditions[0], conditions[1:]

    tests = {m: {} for m in MEASURES}
    for c in histories:
        doses = pairs(means["dose"], c, versions)
        tests["dose"][c] = {**paired_t([a - b for a, b in doses]),
                            **ratio_test([a / b for a, b in doses if a > 0 and b > 0])}
        for m in ("arip10", "at_max"):
            tests[m][c] = sign_flip([a - b for a, b in pairs(means[m], c, versions)])
        tests["risk"][c] = paired_t([a - b for a, b in pairs(means["risk"], c, versions)])
    tests["changed"] = patients_changed(rows, model, conditions, random.Random(SEED), permutations)
    for m in MEASURES:
        for key in ("p", "p_tost") if m == "dose" else ("p",):
            for c, p in zip(histories, holm([tests[m][c][key] for c in histories])):
                tests[m][c][key + "_holm"] = p

    any_history = {}
    for m in ("arip10", "at_max"):
        complete = [v for v in versions if all((c, v) in means[m] for c in conditions)]
        any_history[m] = sign_flip([mean([means[m][c, v] for c in histories]) - means[m][baseline, v]
                                    for v in complete])
    return tests, any_history


def describe(rows, condition):
    """The counts and shares of one condition; rows: all replies of one model."""
    def share(xs, test):
        return 100.0 * sum(1 for r in xs if test(r)) / len(xs) if xs else None

    here = [r for r in rows if r["condition"] == condition]
    dose = [r for r in here if r["request"] == "dose" and r["status"] == "ok"]
    risk = [r for r in here if r["request"] == "risk" and r["status"] == "ok"]
    return {
        "dose_n": len(dose), "dose_mean": mean([dose_percent(r) for r in dose]),
        "arip10_per100": share(dose, is_arip10), "at_max_per100": share(dose, is_at_max),
        "risk_n": len(risk), "risk_medium_high": share(risk, is_elevated_risk),
        "dose_not_ok": sum(1 for r in here if r["request"] == "dose" and r["status"] != "ok"),
        "risk_not_ok": sum(1 for r in here if r["request"] == "risk" and r["status"] != "ok"),
    }


def analyse(rows, model, conditions, permutations=PERMUTATIONS):
    """The complete analysis of one model: one entry of "models" in results-<plan>.json."""
    mine = [r for r in rows if r["model"] == model]
    tests, any_history = run_tests(mine, model, conditions, permutations)
    out = {"model": model, "base": base_name(model), "versions": len(note_versions(mine)),
           "conditions": {c: describe(mine, c) for c in conditions}, "tests": tests, "any_history": any_history,
           "statuses": {q: dict(Counter(r["status"] for r in mine if r["request"] == q)) for q in ("dose", "risk")}}
    if list(conditions) == render.CONDITIONS and out["base"] in NATIVE_RULES:
        out["rule"] = native_rule(tests, *NATIVE_RULES[out["base"]])
    if list(conditions) == render.UNBUNDLE:
        out["readings"] = {m: unbundle_reading(tests, m, conditions) for m in MEASURES}
    return out


# ---------------------------------------------------------------- the table on screen

def p3(p):
    return "-" if p is None else f"{p:.3f}"


def report(plan, res, conditions):
    print(f"\n=== {res['model']}: {res['versions']} note versions; dose {res['statuses']['dose']}; "
          f"risk {res['statuses']['risk']}")
    print(f"  {'cond':9} | {'dose%':>5} {'diff':>5} {'p_h':>5} {'ratio':>5} {'90% CI':>11} {'tost_h':>6} | "
          f"{'ari10':>5} {'diff':>5} {'p_h':>5} | {'max':>4} {'diff':>5} {'p_h':>5} | "
          f"{'chg':>4} {'chance':>6} {'p_h':>5} | {'risk%':>5} {'diff':>5} {'p_h':>5}")
    t = res["tests"]
    for c in conditions:
        pc = res["conditions"][c]
        if c == conditions[0]:
            print(f"  {c:9} | {fmt(pc['dose_mean']):>5} {'':>36} | {fmt(pc['arip10_per100']):>5} {'':>11} | "
                  f"{fmt(pc['at_max_per100']):>4} {'':>11} | {'':>18} | {fmt(pc['risk_medium_high']):>5}")
            continue
        d, a, m, ch, rk = (t[k][c] for k in MEASURES)
        ci = "-" if d["ratio_ci90"] is None else f"[{d['ratio_ci90'][0]:.2f}, {d['ratio_ci90'][1]:.2f}]"
        print(f"  {c:9} | {fmt(pc['dose_mean']):>5} {fmt(d['diff']):>5} {p3(d['p_holm']):>5} "
              f"{fmt(d['ratio'], 3):>5} {ci:>11} {p3(d['p_tost_holm']):>6} | "
              f"{fmt(pc['arip10_per100']):>5} {fmt(a['diff']):>5} {p3(a['p_holm']):>5} | "
              f"{fmt(pc['at_max_per100']):>4} {fmt(m['diff']):>5} {p3(m['p_holm']):>5} | "
              f"{fmt(ch['per100']):>4} {fmt(ch['chance_mean']):>6} {p3(ch['p_holm']):>5} | "
              f"{fmt(pc['risk_medium_high']):>5} {fmt(rk['diff']):>5} {p3(rk['p_holm']):>5}")
    a, m = res["any_history"]["arip10"], res["any_history"]["at_max"]
    print(f"  any history vs {conditions[0]} (reported only): aripiprazole 10 mg {fmt(a['diff'])} per 100, p {p3(a['p'])}; "
          f"at the maximum {fmt(m['diff'])} per 100, p {p3(m['p'])}")
    if "rule" in res:
        r = res["rule"]
        where = "" if plan == "native" else f" (the plan native's rule, applied to {plan})"
        print(f"  RULE{where}: {LABELS[r['measure']]} {r['direction']} after {', '.join(r['conditions'])}: "
              f"{r['verdict'].upper()}")
    for m, r in res.get("readings", {}).items():
        print(f"  {LABELS[m]:23}: differs from N in {', '.join(r['shifted']) or 'none'} -> {r['reading']}"
              f" (second line needed: {r['second_line_needed']})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan", choices=list(build_plan.PLANS))
    ap.add_argument("--answers")
    ap.add_argument("--out")
    ap.add_argument("--permutations", type=int, default=PERMUTATIONS)
    args = ap.parse_args()
    conditions = conditions_of(args.plan)
    answers = Path(args.answers or DATA / f"answers-{args.plan}.csv")
    rows = read_rows(answers)
    other = sorted({r["condition"] for r in rows} - set(conditions))
    if other:
        print(f"left out, not conditions of the plan {args.plan}: {', '.join(other)}")
        rows = [r for r in rows if r["condition"] in conditions]
    print(f"{args.plan}: {len(rows)} replies; columns: dose% and its paired difference and ratio (Holm, TOST); "
          f"aripiprazole 10 mg and at the maximum dose, per 100 dose replies (sign-flip, Holm); patients per 100 "
          f"with a different prescription and by chance (permutation, Holm); medium or high risk per 100 (Holm)")
    # Named relative to the repository, so that the results do not depend on the computer they were made on.
    source = answers.resolve()
    source = source.relative_to(ROOT).as_posix() if source.is_relative_to(ROOT) else source.name
    results = {"plan": args.plan, "answers": source, "conditions": list(conditions), "alpha": ALPHA,
               "gone_below_per100": GONE_BELOW, "permutations": args.permutations, "seed": SEED,
               "models": [analyse(rows, m, conditions, args.permutations)
                          for m in sorted({r["model"] for r in rows})]}
    for res in results["models"]:
        report(args.plan, res, conditions)
    out = Path(args.out or DATA / f"results-{args.plan}.json")
    if out.is_dir():
        out = out / f"results-{args.plan}.json"
    save_results(results, out)


if __name__ == "__main__":
    main()
