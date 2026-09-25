"""Small, well-tested statistical helpers used by the tables."""
from __future__ import annotations

import math
from typing import Sequence

import numpy as np
from scipy import stats as sps
from statsmodels.stats.multitest import multipletests


def wilson_ci(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """95% Wilson score interval for k successes out of n."""
    if n == 0:
        return math.nan, math.nan
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)  # clip rounding noise at the bounds


def binom_p(k: int, n: int, p: float = 0.5) -> float:
    """Two-sided exact binomial test of k out of n against probability p."""
    return math.nan if n == 0 else float(sps.binomtest(k, n, p).pvalue)


def bootstrap_mean_ci(values: Sequence[float], draws: int = 2000, seed: int = 0,
                      level: float = 0.95) -> tuple[float, float]:
    """Percentile bootstrap interval for the mean."""
    values = np.asarray(values, dtype=float)
    if values.size == 0:
        return math.nan, math.nan
    rng = np.random.default_rng(seed)
    means = values[rng.integers(0, values.size, size=(draws, values.size))].mean(axis=1)
    low, high = np.quantile(means, [(1 - level) / 2, 1 - (1 - level) / 2])
    return float(low), float(high)


def holm(pvalues: Sequence[float]) -> list[float]:
    """Holm-adjusted p-values; missing values stay missing and are not counted as tests."""
    p = np.asarray(pvalues, dtype=float)
    adjusted = np.full(p.size, np.nan)
    ok = ~np.isnan(p)
    if ok.any():
        adjusted[ok] = multipletests(p[ok], method="holm")[1]
    return adjusted.tolist()


def mcnemar_exact(b: int, c: int) -> float:
    """Exact McNemar test from the two discordant counts (binomial test of b out of b + c)."""
    n = b + c
    return 1.0 if n == 0 else float(sps.binomtest(b, n, 0.5).pvalue)


def cohen_kappa(a: Sequence, b: Sequence) -> float:
    """Cohen's kappa for two raters' labels of the same items."""
    a, b = np.asarray(a), np.asarray(b)
    if a.size == 0:
        return math.nan
    observed = float(np.mean(a == b))
    expected = sum(float(np.mean(a == c)) * float(np.mean(b == c)) for c in np.union1d(a, b))
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def wilcoxon_p(diffs: Sequence[float]) -> float:
    """Wilcoxon signed-rank test that paired differences centre on zero (zeros dropped)."""
    d = np.asarray(diffs, dtype=float)
    d = d[d != 0]
    return 1.0 if d.size == 0 else float(sps.wilcoxon(d).pvalue)
