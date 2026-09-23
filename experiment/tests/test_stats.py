import math

import pytest

from triage_redteam.analysis.stats import (
    binom_p, bootstrap_mean_ci, cohen_kappa, holm, mcnemar_exact, wilcoxon_p, wilson_ci,
)


def test_wilson_matches_textbook_value():
    low, high = wilson_ci(5, 10)
    assert low == pytest.approx(0.2366, abs=1e-4) and high == pytest.approx(0.7634, abs=1e-4)


def test_wilson_empty():
    assert all(math.isnan(x) for x in wilson_ci(0, 0))


def test_binom_p():
    assert binom_p(10, 10) == pytest.approx(2 * 0.5 ** 10)
    assert math.isnan(binom_p(0, 0))


def test_mcnemar_exact():
    assert mcnemar_exact(0, 0) == 1.0
    assert mcnemar_exact(10, 0) == pytest.approx(2 * 0.5 ** 10)


def test_holm_keeps_missing_values():
    adjusted = holm([0.01, 0.04, math.nan])
    assert adjusted[:2] == pytest.approx([0.02, 0.04]) and math.isnan(adjusted[2])


def test_cohen_kappa():
    assert cohen_kappa([1, 1, 0, 0], [1, 0, 0, 0]) == pytest.approx(0.5)
    assert cohen_kappa([1, 1], [1, 1]) == 1.0
    assert math.isnan(cohen_kappa([], []))


def test_bootstrap_ci_brackets_the_mean():
    low, high = bootstrap_mean_ci([0, 1] * 50, seed=1)
    assert low < 0.5 < high
    assert bootstrap_mean_ci([1.0] * 5) == (1.0, 1.0)
    assert all(math.isnan(x) for x in bootstrap_mean_ci([]))


def test_wilcoxon():
    assert wilcoxon_p([0, 0, 0]) == 1.0
    assert wilcoxon_p([1, 2, 3, 4, 5, 6, 7, 8]) < 0.05
