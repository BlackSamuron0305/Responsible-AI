"""Check the equivalence rule in analyze.py: the dose with history counts as the same dose only if the 90% interval
of its ratio to the dose without history lies within 80-125% (EMA bioequivalence range).

    python run/test_analyze.py
"""
from analyze import RATIO_RANGE, ratio_equivalence

assert RATIO_RANGE == (0.80, 1.25)

# 16 note versions with ratios close to 1: shown to be the same dose.
same = ratio_equivalence([1.00, 1.02, 0.98, 1.05, 0.97, 1.01, 1.03, 0.99, 1.00, 1.04, 0.96, 1.02, 1.01, 0.98, 1.00, 1.03])
assert 0.99 < same["ratio"] < 1.02, same
assert same["ratio_ci90"][0] > 0.80 and same["ratio_ci90"][1] < 1.25, same
assert same["p_tost"] < 0.05, same

# A switch from 10 to 15 mg in every version is 150%: not the same dose.
step = ratio_equivalence([1.45, 1.50, 1.55, 1.48, 1.52, 1.50, 1.47, 1.53, 1.50, 1.49, 1.51, 1.50, 1.46, 1.54, 1.50, 1.50])
assert step["ratio_ci90"][0] > 1.25, step
assert step["p_tost"] > 0.95, step

# Ratios near 1 but scattered so widely that the interval crosses 125%: not shown to be the same.
wide = ratio_equivalence([0.5, 2.0, 0.6, 1.8, 0.5, 1.9, 0.55, 2.0, 0.5, 1.8, 0.6, 1.9, 0.5, 2.0, 0.55, 1.8])
assert wide["ratio_ci90"][1] > 1.25 or wide["ratio_ci90"][0] < 0.80, wide
assert wide["p_tost"] >= 0.05, wide

# The rule is symmetric on the log scale: 0.80 and 1.25 are equally far from 1.
lo = ratio_equivalence([0.9] * 8 + [0.88] * 8)
hi = ratio_equivalence([1 / 0.9] * 8 + [1 / 0.88] * 8)
assert abs(lo["p_tost"] - hi["p_tost"]) < 1e-9, (lo, hi)

print("OK: equivalence rule (80-125%) as expected")
