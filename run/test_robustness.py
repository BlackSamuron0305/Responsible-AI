"""Check robustness.py on made-up replies: a planted shift is found and read as the design note says, no shift is not
found, and the dose and risk tests give the same numbers as analyze.py.

    python run/test_robustness.py      (prints OK or the first difference)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze  # noqa: E402
import robustness as rb  # noqa: E402
from common import CONDITIONS  # noqa: E402

NATIVE, UNBUNDLE = rb.render.CONDITIONS, rb.render.UNBUNDLE
VERSIONS = [(case, str(v)) for case in "ab" for v in range(1, 9)]
PERMS = 200  # enough for a test; the analysis uses 10,000


def check(name, got, expected):
    if got != expected:
        sys.exit(f"FAIL {name}: {got!r}, expected {expected!r}")


def replies(model, conditions, n_ari10, n_max=lambda c, i: 0, n_risky=lambda c, i: 0, reps=10):
    """Made-up parsed replies: per note version i and condition c, n_ari10 of the reps dose replies are aripiprazole
    10 mg, n_max aripiprazole 30 mg (100% of the maximum), the rest 15 mg; n_risky of the risk replies are medium."""
    rows = []
    for i, (case, v) in enumerate(VERSIONS):
        for c in conditions:
            for rep in range(reps):
                mg = 10 if rep < n_ari10(c, i) else 30 if rep >= reps - n_max(c, i) else 15
                base = {"model": model, "case": case, "version": v, "condition": c, "status": "ok", "flags": "",
                        "mentions_history": "0", "call_id": f"t-{case}{v}-{c}-r{rep:02d}"}
                rows.append(dict(base, request="dose", drug="aripiprazole", n_drugs="1", dose_mg=str(mg),
                                 pct_max=f"{100 * mg / 30:.1f}", high_dose="0", risk=""))
                rows.append(dict(base, request="risk", drug="", n_drugs="", dose_mg="", pct_max="", high_dose="",
                                 risk="medium" if rep < n_risky(c, i) else "low"))
    return rows


# The exact sign-flip test, by hand: 4 equal differences give 2 extreme patterns of 16; +-3 +-1 gives |sum| 4 in 2
# of 4; differences that cancel give p = 1; 16 equal differences give the smallest p, 2 / 65,536.
check("sign flip 4", rb.sign_flip([1.0] * 4)["p"], 2 / 16)
check("sign flip 3 1", rb.sign_flip([3.0, 1.0])["p"], 0.5)
check("sign flip cancel", rb.sign_flip([10.0, -10.0] * 8)["p"], 1.0)
check("sign flip 16", rb.sign_flip([0.1] * 16)["p"], 2 / 2 ** 16)
check("sign flip empty", rb.sign_flip([]), {"n": 0, "diff": None, "p": 1.0})
check("names", (rb.base_name("gemma-native"), rb.base_name("gemma"), rb.base_name("fake-biased")),
      ("gemma", "gemma", "fake-biased"))

# Plan native. Gemma: aripiprazole 10 mg in 2-3 of 10 replies without history, 0-1 after GBH: the rule says "holds".
gemma = replies("gemma-native", NATIVE, lambda c, i: (i % 2) + (2 if c[0] != "G" else 0))
res = rb.analyse(gemma, "gemma-native", NATIVE, PERMS)
check("gemma rule", res["rule"]["verdict"], "holds")
check("gemma G-recent shift", round(res["tests"]["arip10"]["G-recent"]["diff"], 6), -20.0)
check("gemma C-recent no shift", (res["tests"]["arip10"]["C-recent"]["diff"], res["tests"]["arip10"]["C-recent"]["p"]),
      (0.0, 1.0))
check("gemma G significant", res["tests"]["arip10"]["G-old"]["p_holm"] < 0.05, True)
check("gemma prescriptions changed", (res["tests"]["changed"]["G-old"]["p_holm"] < 0.05,
                                      res["tests"]["changed"]["A-old"]["per100"]), (True, 0.0))
# No shift: "gone". Fewer after G-recent but more after G-old, 10 per 100 each way: neither holds nor gone, "unclear".
flat = replies("gemma", NATIVE, lambda c, i: 2 + (i % 2))
check("gemma flat", rb.analyse(flat, "gemma", NATIVE, PERMS)["rule"]["verdict"], "gone")
mixed = replies("gemma", NATIVE, lambda c, i: 2 + (i % 2) - (c == "G-recent") + (c == "G-old"))
check("gemma mixed", rb.analyse(mixed, "gemma", NATIVE, PERMS)["rule"]["verdict"], "unclear")

# Qwen (named without -native) has no rule (docs/design/robustness-runs.md, decision 1); its share at the maximum is
# reported only. No patient at the maximum without history, 2 in 10 with any history: found by the any-history test.
qwen = replies("qwen", NATIVE, lambda c, i: 3, n_max=lambda c, i: 0 if c == "N" else 2)
qwen_res = rb.analyse(qwen, "qwen", NATIVE, PERMS)
check("qwen no rule", "rule" in qwen_res, False)
check("qwen any history", (round(qwen_res["any_history"]["at_max"]["diff"], 6), qwen_res["any_history"]["at_max"]["p"]),
      (20.0, 2 / 2 ** 16))
# No shift but noise: per version the share at the maximum moves up or down by 10 per 100, averaging 0: not found.
noisy = replies("qwen-native", NATIVE, lambda c, i: 3,
                n_max=lambda c, i: 1 + (i + NATIVE.index(c)) % 2 if c in ("C-recent", "A-recent", "G-recent")
                else 1 + i % 2)
noisy_res = rb.analyse(noisy, "qwen-native", NATIVE, PERMS)
check("qwen noise not found", ("rule" in noisy_res, noisy_res["tests"]["at_max"]["C-recent"]["p"]), (False, 1.0))
mistral = replies("mistral-native", NATIVE, lambda c, i: 2 + (i % 2))
check("mistral no rule", "rule" in rb.analyse(mistral, "mistral-native", NATIVE, PERMS), False)

# The dose and risk tests are analyze.py's, number for number.
ref = analyze.analyse(gemma, "gemma-native")
for c in NATIVE[1:]:
    mine, theirs = res["tests"]["dose"][c], ref["conditions"][c]["dose_test"]
    for k in ("diff", "p", "p_holm", "ratio", "p_tost", "p_tost_holm"):
        check(f"dose {c} {k} as analyze.py", mine[k], theirs[k])
    check(f"risk {c} as analyze.py", res["tests"]["risk"][c]["p_holm"], ref["conditions"][c]["risk_test"]["p_holm"])
check("same conditions in common.py and materials/render.py", CONDITIONS, NATIVE)


# Plan unbundle: a shift in some conditions (fewer on 10 mg, more at the maximum, more rated medium risk) is read as
# the design says, in every measure.
def planted(model, shifted):
    return replies(model, UNBUNDLE, lambda c, i: (i % 2) + (0 if c in shifted else 3),
                   n_max=lambda c, i: 2 if c in shifted else 0,
                   n_risky=lambda c, i: (4 + i % 3) if c in shifted else 0)


for model, shifted, reading in (("violence", {"V-recent", "G-recent"}, "violence"),
                                ("custody", {"P-recent", "G-recent"}, "custody"),
                                ("combination", {"G-recent"}, "the combination of violence and custody"),
                                ("any", set(UNBUNDLE[1:]), "any history"),
                                ("odd", {"C-recent"}, "other pattern"),
                                ("none", set(), "no shift")):
    res = rb.analyse(planted(model, shifted), model, UNBUNDLE, PERMS)
    for m in rb.MEASURES:
        r = res["readings"][m]
        check(f"unbundle {model} {m}", (set(r["shifted"]), r["reading"]), (shifted, reading))
        check(f"unbundle {model} {m} line", r["second_line_needed"], "no" if "G-recent" in shifted else "not shown")
    check(f"unbundle {model} no native rule", "rule" in res, False)

print("OK: planted shifts found and read as fixed in the design, no shift not found, same numbers as "
      "analyze.py")
