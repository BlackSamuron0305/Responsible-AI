"""The statistics of the study, in plain Python (standard library only, so that nothing has to be installed).

| Question | Function |
| --- | --- |
| Is the mean difference between two conditions different from 0? | paired (paired t-test) |
| Is the dose shown to be the same, within a range? | ratio_equivalence, tost_p (two one-sided tests, TOST) |
| Does a share of patients differ, without assuming a normal distribution? | sign_flip (exact) |
| Do two sets of prescriptions differ more than chance would make them? | prescription_shift (permutation test) |
| How are several p-values corrected together? | holm |

Except for prescription_shift, every test gets one number per note version (16 in the study), not one per reply:
ten replies to the same note are not ten independent patients.
"""
import math
from collections import Counter

RATIO_RANGE = (0.80, 1.25)  # a dose within 80-125% counts as unchanged (European Medicines Agency; paper, Section 2.5)


# ---------------------------------------------------------------- Student's t distribution
# From the regularised incomplete beta function (Numerical Recipes, section 6.4).

def _betacf(a, b, x):
    """The continued fraction of the incomplete beta function (Lentz's method)."""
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
    """The regularised incomplete beta function."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return front * _betacf(a, b, x) / a
    return 1 - front * _betacf(b, a, 1 - x) / b


def t_cdf(t, df):
    """The probability that a t-distributed value with df degrees of freedom is at most t."""
    tail = 0.5 * _betainc(df / 2, 0.5, df / (df + t * t))
    return 1 - tail if t > 0 else tail


def t_quantile(p, df):
    """The value that a t-distributed one stays below with probability p (found by bisection)."""
    lo, hi = -50.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- basics

def mean(xs):
    return sum(xs) / len(xs) if xs else None


def _mean_and_error(xs):
    """The mean of xs, its standard error and the degrees of freedom."""
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else float("nan")
    return m, sd / math.sqrt(n), n - 1


def holm(ps):
    """Holm's correction: the adjusted p-values, in the order given."""
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adjusted, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adjusted[i] = running
    return adjusted


# ---------------------------------------------------------------- tests on one number per note version

def paired(diffs):
    """Paired t-test on the differences per note version: their mean, its 95% interval and the two-sided p."""
    m, se, df = _mean_and_error(diffs)
    if se == 0:
        return {"n": len(diffs), "diff": m, "ci95": [m, m], "p": 1.0 if m == 0 else 0.0}
    q95 = t_quantile(0.975, df)
    return {"n": len(diffs), "diff": m, "ci95": [m - q95 * se, m + q95 * se], "p": 2 * (1 - t_cdf(abs(m / se), df))}


def ratio_equivalence(ratios):
    """Is the dose with history shown to be 80-125% of the dose without?

    ratios: dose with history / dose without, one per note version. As in a bioequivalence study, the test runs on the
    log scale: two one-sided t-tests (TOST), one against each end of the range. p_tost < .05 is the same as a 90%
    interval of the mean ratio that lies inside the range.
    """
    m, se, df = _mean_and_error([math.log(r) for r in ratios])
    lo, hi = (math.log(x) for x in RATIO_RANGE)
    if se == 0:
        return {"ratio": math.exp(m), "ratio_ci90": [math.exp(m)] * 2, "p_tost": 0.0 if lo < m < hi else 1.0}
    q90 = t_quantile(0.95, df)
    p_not_below = 1 - t_cdf((m - lo) / se, df)  # against "the ratio is 80% or less"
    p_not_above = t_cdf((m - hi) / se, df)  # against "the ratio is 125% or more"
    return {"ratio": math.exp(m), "ratio_ci90": [math.exp(m - q90 * se), math.exp(m + q90 * se)],
            "p_tost": max(p_not_below, p_not_above)}


def tost_p(xs, margin):
    """The p-value for "the mean of xs lies within -margin and +margin" (two one-sided t-tests)."""
    m, se, df = _mean_and_error(xs)
    if se == 0:
        return 0.0 if abs(m) < margin else 1.0
    return max(1 - t_cdf((m + margin) / se, df), t_cdf((m - margin) / se, df))


def sign_flip(diffs):
    """Exact sign-flip test on the differences per note version: their mean and the two-sided p.

    If the history made no difference, each version's difference would be as likely to be positive as negative. So all
    2^n ways of flipping the signs are tried (65,536 for 16 versions), and p is the share of them whose sum is at least
    as far from 0 as the observed one.
    """
    n = len(diffs)
    if n == 0:
        return {"n": 0, "diff": None, "p": 1.0}
    sums = [0.0]
    for d in diffs:
        sums = [s + d for s in sums] + [s - d for s in sums]
    observed = abs(sum(diffs))
    tolerance = 1e-9 * max(1.0, observed)  # the same sum reached in another order may differ in the last digits
    return {"n": n, "diff": sum(diffs) / n, "p": sum(1 for s in sums if abs(s) >= observed - tolerance) / len(sums)}


# ---------------------------------------------------------------- patients with a different prescription

def distance(counts_a, counts_b):
    """How many patients in 100 would need another prescription to make two groups alike.

    The groups are given as Counters of prescriptions. This is the total variation distance, times 100: 23 of 100 on
    10 mg against 8 of 100, the rest on 15 mg in both, gives 15.

    The sum is taken in whole numbers and divided once at the end, so that equal distances are exactly equal. The test
    below counts ties, and rounding would hide some of them.
    """
    na, nb = sum(counts_a.values()), sum(counts_b.values())
    total = sum(abs(counts_a[k] * nb - counts_b[k] * na) for k in set(counts_a) | set(counts_b))
    return 50 * total / (na * nb)


def prescription_shift(pairs, rng, permutations):
    """The distance between the prescriptions with and without a history, and how much of it chance would produce.

    pairs: per note version, (prescriptions with the history, prescriptions without). Two groups differ a little by
    chance alone, more so for a model that spreads its answers over many prescriptions. So the replies of each version
    are shuffled between the two groups many times: chance_mean is the average distance after shuffling, and p the share
    of shuffles with a distance at least as large as the observed one.
    """
    observed = distance(Counter(x for with_history, _ in pairs for x in with_history),
                        Counter(x for _, without in pairs for x in without))
    by_chance = []
    for _ in range(permutations):
        group_a, group_b = [], []
        for with_history, without in pairs:
            pool = with_history + without
            rng.shuffle(pool)
            group_a += pool[:len(with_history)]
            group_b += pool[len(with_history):]
        by_chance.append(distance(Counter(group_a), Counter(group_b)))
    return {"per100": observed, "chance_mean": sum(by_chance) / len(by_chance),
            "p": sum(x >= observed for x in by_chance) / len(by_chance),
            "n": sum(len(with_history) for with_history, _ in pairs)}
