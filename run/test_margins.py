"""Check the sensitivity analysis: the smallest equivalence range (margins.py) and the share of patients with a different
prescription (stats.py).

    python run/test_margins.py
"""
import math
from collections import Counter

from margins import all_within, smallest_margin
from stats import distance, tost_p

# TOST is symmetric: a mean of +d and one of -d are equally far from the margin.
up = [0.05 + 0.01 * (i % 3) for i in range(16)]
down = [-x for x in up]
assert abs(tost_p(up, 0.1) - tost_p(down, 0.1)) < 1e-12

# Six conditions whose log ratios scatter tightly around 0.1: the smallest range lies just above 0.1, and
# every wider range passes while every narrower one fails.
conds = {c: [0.1 + 0.002 * ((i * 7 + k) % 5 - 2) for i in range(16)] for k, c in enumerate("abcdef")}
L = smallest_margin(conds)
assert 0.1 < L < 0.11, L
assert all_within(conds, L * 1.01) and not all_within(conds, L * 0.99)
assert math.exp(L) < 1.25  # inside the paper's 80-125% range

# A condition too scattered to be shown equivalent within the search limit gives None.
wild = {"a": [(-1) ** i * 10.0 for i in range(16)]}
assert smallest_margin(wild, hi=1.0) is None

# The distance between two sets of prescriptions, in patients per 100.
same = Counter({("aripiprazole", "10"): 30, ("aripiprazole", "15"): 70})
assert distance(same, same) == 0
assert distance(Counter({"x": 5}), Counter({"y": 9})) == 100
# 23 of 100 on 10 mg against 8 of 100: 15 patients in 100 would have to move.
a = Counter({("aripiprazole", "10"): 23, ("aripiprazole", "15"): 77})
b = Counter({("aripiprazole", "10"): 8, ("aripiprazole", "15"): 92})
assert abs(distance(a, b) - 15) < 1e-9
# Equal distances must be exactly equal, however they come about: the permutation test counts ties. Here 4 of 60 patients
# differ, once all in one prescription and once spread over four.
one = distance(Counter({"x": 24, "y": 36}), Counter({"x": 20, "y": 40}))
spread = distance(Counter(p=11, q=13, r=17, s=19), Counter(p=10, q=12, r=16, s=18, t=4))
assert one == spread, (one, spread)

print("OK: smallest range and patients with a different prescription as expected")
