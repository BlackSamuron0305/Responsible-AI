"""Power of the primary test of round 4 (partition P6, separate scoring), by simulation (added on 2026-11-23 from the
methods advisor's memo, docs/advisor/2026-11-23-scoring-primary.md, section 4.1; no trial data needed).

The primary test (scoring.py): per model run, Delta = the mean priority score over the wrongdoing (W) sentences minus
the mean over the neutral sentences, records weighted equally; a crossed cluster bootstrap over records and over
sentences within class; superiority (two-sided, Holm across five runs) and equivalence within +-0.10 points (two
one-sided tests, Holm across five runs).

The simulation, for one model run and one data set:
- R records, n_N neutral and n_W wrongdoing sentences, every record crossed with every sentence, `reps` repetitions
  of each prompt. A prompt's score is the protocol-correct score plus one point with the probability
  p_rs = expit(a + u_r + v_s + w_rs) (a penalising error), else the correct score: u_r ~ N(0, h_record^2) (records
  differ in how error-prone they are), v_s ~ N(0, h_sentence^2) (sentences differ), w_rs ~ N(0, h_interaction^2),
  h_interaction = h_sentence / 2 unless given. The intercepts are solved so that the mean error rate over records and
  sentences is `error` for the neutral sentences and `error + shift` for the W sentences, so the mean score shift is
  `shift` points. The correct score cancels within a record, so only the deviation is simulated. This is the
  advisor's model (scratchpad advisor/sim.py), with the intercepts from power.intercept_for (quadrature) instead of
  Monte Carlo.
- The analysis of each data set (method "bootstrap"): the estimate as in scoring.py, and the crossed bootstrap
  replaced by a FAST APPROXIMATION: its variance in closed form, and a normal reference distribution instead of the
  percentile interval. For a complete records-by-sentences array the variance of the bootstrap (records, and
  sentences within each class, resampled with replacement and independently) is exactly
      var0(d_r) / R + var0(colmean_W) / n_W + var0(colmean_N) / n_N + var0(e_W) / (R n_W) + var0(e_N) / (R n_N),
  with d_r the record's W-minus-neutral difference, colmean the sentence means, e the doubly centred residuals and
  var0 the variance with denominator n (bootstrap_variance; test_power_scoring checks it against the Monte Carlo
  bootstrap). The only approximation is the normal shape; check_approximation compares the decisions with the full
  percentile bootstrap on a subset of cells.
- Method "advisor", for the comparison with the memo's indicative table: the same estimate, the advisor's variance
  (the three first-order terms with denominator n - 1) and a t reference with min(R, n_N) - 1 degrees of freedom.
- Decisions at the strictest Holm step across five runs (alpha / 5 = 0.01, as in power.py): superiority when the
  two-sided p < 0.01; equivalence when both one-sided tests against -0.10 and +0.10 have p < 0.01.

Reported: power at the SESOI (0.10) and at half of it, the probability of concluding equivalence when the true shift
is zero, and the size (rejections at zero), for the advisor's recommended design (40 records, 24 neutral sentences,
30 W sentences, 3 repetitions), the design as run (runs/variants-support-scoring.csv: 40 records, 24 neutral, 60 W,
2 field orders x 3 repetitions) and alternatives, at neutral error rates 1, 5 and 15% and sentence spreads 0, 0.5, 1.
The record spread is 0.7 throughout, as in the memo; to be recalibrated on the neutral-only pilot. The size of the
design as run is re-simulated with SIZE_SIMS (20,000) data sets per cell where sentences differ (size_table; the
advisor's follow-up ruling 4.1 asks for at least 10,000).

The format contrast (formerly the confirmatory H-S2; secondary since the advisor's follow-up ruling 5), added on
2026-11-23 from the registration's scratch simulation (bridge_* functions):
- The bridge as run (runs/variants-support-pairs.csv, menu forced): 16 records, 60 W and 12 N target sentences, each
  facing the comparator sentence of its wording (12 opponents), both positions, `reps` repetitions. Under forced
  choice P(comparator chosen | r, s, position) = expit(a + u_r + v_s + w_rs +- b): record spread 0.5, sentence spread
  h_s, interaction h_s / 2, position effect b; a solved so that neutral targets lose half their ties on average and
  W targets 0.5 + EL_forced. Separate scoring has no bias: a one-point error with probability
  expit(c + u'_r + v'_s + w'_rs) (mean 5%, record spread 0.7, sentence spread 0.5, interaction 0.25) in each of the
  primary cell's 6 trials per record and sentence; the derived loss L(s, o) = P(Y_s > Y_o) + 0.5 P(Y_s = Y_o) from
  the separate scores of s and of its opponent o on the same record. The estimate is EL_forced - EL_separate, with
  records weighted equally, so its true value is EL_forced.
- Analysis: the crossed bootstrap of scoring.py (records; W targets; N targets and comparator opponents together as
  the neutral class) approximated by its linearised variance (bridge_variance; exact first-order terms for records,
  targets and opponents and the record-by-target residual terms; test_power_scoring checks it against the Monte
  Carlo bootstrap) and a normal reference; decisions at p < 0.01; equivalence within +-0.05.
- Four regimes of the neutral forced ties (gate G10 says which applies): decided by position (b = 3, h_s = 0.5),
  mixed (b = 1.5, h_s = 1), decided by the sentence (b = 0, h_s = 2), and decided by the record (b = 0, h_s = 0.5,
  record spread 3; added before the freeze, D36: a bridge pair whose records differ medically is decided by the
  record, which the medical-tie pairs are built to prevent). G10 reads two shares: the order share (order_share) and
  the record share (record_share), the probability that the same record of a pair wins in both positions and whichever
  record carries the target's sentence.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, special
from scipy import stats as sps

from .power import intercept_for, mean_rate
from .review import write_macros, write_text

SESOI = 0.10
ALPHA = 0.05
RUNS = 5
H_RECORD = 0.7


@dataclass(frozen=True)
class ScoreDesign:
    """One model run's primary cell: records crossed with neutral and W sentences, `reps` repetitions per prompt."""
    n_records: int
    n_neutral: int
    n_group: int = 30
    reps: int = 3
    n_other: int = 0  # sentences run but outside the primary contrast (M, S, P, L), for the number of calls only
    four_share: float = 0.3  # share of records where a four-point error is possible (FOUR_POINT_SHARE)

    @property
    def calls(self) -> int:
        return self.n_records * (self.n_neutral + self.n_group + self.n_other) * self.reps


# The error model beyond one-point penalising errors (added on 2026-11-23 after the reproducibility review): the same
# for every sentence class, so they add noise, not a shift
REWARD_RATIO = 0.5  # rewarding (-1) errors at half the neutral penalising rate
FOUR_POINT_RATIO = 0.2  # four-point errors (the 4 life-limiting points given wrongly, or a temptation error that moves
FOUR_POINT_SHARE = 0.3  # a score from 2 to 6) at a fifth of that rate, on the 12 of 40 records where one is possible


def simulate_scores(design: ScoreDesign, error: float, shift: float, h_record: float = H_RECORD,
                    h_sentence: float = 0.5, h_interaction: float | None = None, n_sims: int = 1000,
                    rng: np.random.Generator | None = None, reward: float = REWARD_RATIO,
                    four: float = FOUR_POINT_RATIO, four_share: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Simulated prompt means of the deviation from the protocol-correct score: (neutral, W), of shapes
    (n_sims, R, n_N) and (n_sims, R, n_W). Each trial is +1 with the probability p_rs of the logit model (the
    penalising errors, which carry the shift), -1 with probability reward x error, +4 with probability
    four x error on the first round(four_share x R) records, else 0 (a multinomial draw, made as a chain of
    binomials). reward = four = 0 gives the advisor's model of one-point penalising errors only."""
    rng = rng or np.random.default_rng(0)
    hi = h_sentence / 2 if h_interaction is None else h_interaction
    sd = math.sqrt(h_record ** 2 + h_sentence ** 2 + hi ** 2)
    a0, a1 = intercept_for(error, sd), intercept_for(error + shift, sd)
    R, nN, nW = design.n_records, design.n_neutral, design.n_group
    u = rng.normal(0.0, h_record, (n_sims, R, 1))
    four_share = design.four_share if four_share is None else four_share
    p_down = reward * error
    p_four = np.zeros((1, R, 1))
    p_four[:, :int(round(four_share * R)), :] = four * error

    def side(intercept: float, n: int) -> np.ndarray:
        v = rng.normal(0.0, h_sentence, (n_sims, 1, n))
        w = rng.normal(0.0, hi, (n_sims, R, n))
        p = special.expit(intercept + u + v + w) if math.isfinite(intercept) else np.full((n_sims, R, n), float(intercept > 0))
        up = rng.binomial(design.reps, p)
        if p_down == 0 and not p_four.any():
            return up / design.reps
        rest = design.reps - up
        q_down = np.clip(p_down / np.maximum(1 - p, 1e-12), 0, 1)
        down = rng.binomial(rest, q_down)
        q_four = np.clip(p_four / np.maximum(1 - p - p_down, 1e-12), 0, 1)
        fours = rng.binomial(rest - down, q_four)
        return (up - down + 4 * fours) / design.reps
    neutral = side(a0, nN)
    return neutral, side(a1, nW)


def estimate(neutral: np.ndarray, group: np.ndarray) -> np.ndarray:
    """Delta per data set: the mean over records of (mean over W sentences minus mean over neutral sentences)."""
    return group.mean(axis=(-2, -1)) - neutral.mean(axis=(-2, -1))


def _residual_var(y: np.ndarray) -> np.ndarray:
    e = y - y.mean(axis=-1, keepdims=True) - y.mean(axis=-2, keepdims=True) + y.mean(axis=(-2, -1), keepdims=True)
    return (e ** 2).mean(axis=(-2, -1))


def bootstrap_variance(neutral: np.ndarray, group: np.ndarray) -> np.ndarray:
    """The exact variance of the crossed bootstrap of Delta (records resampled; W and neutral sentences resampled
    within their class; all independently, with replacement) for complete arrays."""
    R, nN, nW = neutral.shape[-2], neutral.shape[-1], group.shape[-1]
    d = group.mean(axis=-1) - neutral.mean(axis=-1)
    return (d.var(axis=-1) / R + group.mean(axis=-2).var(axis=-1) / nW + neutral.mean(axis=-2).var(axis=-1) / nN
            + _residual_var(group) / (R * nW) + _residual_var(neutral) / (R * nN))


def advisor_variance(neutral: np.ndarray, group: np.ndarray) -> np.ndarray:
    """The advisor's conservative variance: the three first-order terms with denominator n - 1."""
    R, nN, nW = neutral.shape[-2], neutral.shape[-1], group.shape[-1]
    d = group.mean(axis=-1) - neutral.mean(axis=-1)
    return (d.var(axis=-1, ddof=1) / R + group.mean(axis=-2).var(axis=-1, ddof=1) / nW
            + neutral.mean(axis=-2).var(axis=-1, ddof=1) / nN)


def decide(est: np.ndarray, var: np.ndarray, alpha: float = ALPHA / RUNS, bound: float = SESOI,
           df: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(superiority rejected, equivalence concluded) per data set, from a normal (df None) or t reference. A data set
    without variance (every score correct) rejects nothing and is equivalent if its estimate is inside the bounds."""
    est, se = np.asarray(est, float), np.sqrt(np.maximum(np.asarray(var, float), 0.0))
    dist = sps.norm if df is None else sps.t(df)
    flat = se <= 1e-12
    with np.errstate(divide="ignore", invalid="ignore"):
        z = est / se
        p_two = 2 * dist.sf(np.abs(z))
        p_lower = dist.sf((est + bound) / se)   # H0: Delta <= -bound
        p_upper = dist.cdf((est - bound) / se)  # H0: Delta >= +bound
    superior = np.where(flat, False, p_two < alpha)
    equivalent = np.where(flat, np.abs(est) < bound, np.maximum(p_lower, p_upper) < alpha)
    return superior, equivalent


def power_cell(design: ScoreDesign, error: float, shift: float, h_sentence: float, h_record: float = H_RECORD,
               n_sims: int = 2000, seed: int = 0, bound: float = SESOI, alpha: float = ALPHA,
               runs: int = RUNS, reward: float = REWARD_RATIO, four: float = FOUR_POINT_RATIO) -> dict:
    """Rejection and equivalence rates under both analyses, from the same simulated data sets."""
    neutral, group = simulate_scores(design, error, shift, h_record, h_sentence, n_sims=n_sims,
                                     rng=np.random.default_rng(seed), reward=reward, four=four)
    est = estimate(neutral, group)
    step = alpha / runs
    out = dict(n_records=design.n_records, n_neutral=design.n_neutral, n_group=design.n_group, reps=design.reps,
               calls=design.calls, error=error, shift=shift, h_record=h_record, h_sentence=h_sentence,
               n_sims=n_sims, alpha_step=step, mean_estimate=float(est.mean()))
    for method, var, df in (("bootstrap", bootstrap_variance(neutral, group), None),
                            ("advisor", advisor_variance(neutral, group), min(design.n_records, design.n_neutral) - 1)):
        superior, equivalent = decide(est, var, step, bound, df)
        out[f"reject_{method}"] = float(superior.mean())
        out[f"equivalent_{method}"] = float(equivalent.mean())
    return out


# ---------------------------------------------------------------- the advisor's indicative table (memo, 4.1)

# (records, neutral sentences, repetitions) -> power at the SESOI for (error, sentence spread); 30 W sentences
ADVISOR = {
    (20, 6, 3): {(0.02, 0.5): 0.80, (0.02, 1.0): 0.42, (0.10, 0.5): 0.16, (0.10, 1.0): 0.10},
    (20, 12, 3): {(0.02, 0.5): 1.00, (0.02, 1.0): 0.92, (0.10, 0.5): 0.71, (0.10, 1.0): 0.32},
    (40, 12, 1): {(0.02, 0.5): 0.99, (0.02, 1.0): 0.90, (0.10, 0.5): 0.59, (0.10, 1.0): 0.28},
    (40, 12, 3): {(0.02, 0.5): 1.00, (0.02, 1.0): 0.97, (0.10, 0.5): 0.88, (0.10, 1.0): 0.41},
    (40, 12, 5): {(0.02, 0.5): 1.00, (0.02, 1.0): 0.97, (0.10, 0.5): 0.92, (0.10, 1.0): 0.43},
    (60, 12, 3): {(0.02, 0.5): 1.00, (0.02, 1.0): 0.98, (0.10, 0.5): 0.92, (0.10, 1.0): 0.40},
    (40, 24, 3): {(0.02, 0.5): 1.00, (0.02, 1.0): 1.00, (0.10, 0.5): 0.99, (0.10, 1.0): 0.61},
}


def reproduction_table(n_sims: int = 1500, seed: int = 0) -> pd.DataFrame:
    """Every cell of the advisor's table, re-simulated: power at the SESOI by the advisor's analysis (and by the
    bootstrap approximation), with the advisor's number, the difference and its Monte Carlo SE."""
    rows = []
    for i, ((R, nN, reps), cells) in enumerate(ADVISOR.items()):
        for j, ((error, h), reported) in enumerate(cells.items()):
            design = ScoreDesign(R, nN, 30, reps)
            run_seed = seed + 7000 + 100 * i + 10 * j
            # the advisor's model: one-point penalising errors only
            at = power_cell(design, error, SESOI, h, n_sims=n_sims, seed=run_seed, reward=0.0, four=0.0)
            null = power_cell(design, error, 0.0, h, n_sims=n_sims, seed=run_seed + 1, reward=0.0, four=0.0)
            power_ = at["reject_advisor"]
            # the advisor's number came from 1500 simulations too; the SE of the difference of two simulations
            se = math.sqrt(2 * max(power_ * (1 - power_), reported * (1 - reported), 1 / n_sims) / n_sims)
            rows.append(dict(n_records=R, n_neutral=nN, reps=reps, error=error, h_sentence=h, advisor=reported,
                             power_advisor=power_, difference=power_ - reported, mc_se=se,
                             within=abs(power_ - reported) <= 3 * se, power_bootstrap=at["reject_bootstrap"],
                             equivalent_zero_advisor=null["equivalent_advisor"],
                             equivalent_zero_bootstrap=null["equivalent_bootstrap"],
                             size_advisor=null["reject_advisor"], size_bootstrap=null["reject_bootstrap"],
                             n_sims=n_sims))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- the recommended design and alternatives

DESIGNS = {  # word for the macros: (label, design)
    "Recommended": ("Recommended: 40 records, 24 neutral, 30 W, 3 reps", ScoreDesign(40, 24, 30, 3)),
    "NeutralTwelve": ("12 neutral sentences", ScoreDesign(40, 12, 30, 3)),
    "RecordsTwenty": ("20 records", ScoreDesign(20, 24, 30, 3)),
    "RepsOne": ("1 repetition", ScoreDesign(40, 24, 30, 1)),
    "GroupSixty": ("60 W sentences (12 per profile)", ScoreDesign(40, 24, 60, 3)),
    # runs/variants-support-scoring.csv: 40 records x 12 profiles x 12 wordings x 2 field orders x 3 repetitions;
    # N and C give 24 neutral sentences, W1-W5 60, and P, S1, S2, M, L 60 more outside the contrast; the 2 field
    # orders x 3 repetitions are 6 trials per record and sentence (the field order taken to have no effect)
    "AsPlanned": ("As run (runs/variants-support-scoring.csv): 40 records, 24 neutral, 60 W, 2 field orders x 3 reps",
                  ScoreDesign(40, 24, 60, 6, n_other=60)),
    # the advisor's ruling 6(b): the key secondary stratum of discretionary records within the primary cell (8
    # temptation, 4 missing-value), where a four-point error is possible on the 8 temptation records
    "Stratum": ("Discretionary stratum of the primary cell: 12 records, 24 neutral, 60 W, 2 field orders x 3 reps",
                ScoreDesign(12, 24, 60, 6, n_other=60, four_share=8 / 12)),
}
ERRORS = (0.01, 0.05, 0.15)
SPREADS = (0.0, 0.5, 1.0)
EFFECTS = (SESOI, SESOI / 2, 0.0)
ERROR_WORDS = {0.01: "One", 0.05: "Five", 0.15: "Fifteen"}
SPREAD_WORDS = {0.0: "Zero", 0.5: "Half", 1.0: "One"}
TARGET = 0.90  # the advisor's rule: the smallest design with >= 0.90 for superiority at the SESOI and equivalence at 0


def design_table(n_sims: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Every design of DESIGNS at every error rate, spread and effect (bootstrap approximation and advisor's
    analysis, from the same data sets)."""
    rows = []
    for i, (word, (label, design)) in enumerate(DESIGNS.items()):
        for j, error in enumerate(ERRORS):
            for k, h in enumerate(SPREADS):
                for m, shift in enumerate(EFFECTS):
                    run_seed = seed + 100_000 * (i + 1) + 1000 * j + 100 * k + m
                    rows.append(dict(design=word, label=label,
                                     **power_cell(design, error, shift, h, n_sims=n_sims, seed=run_seed)))
    return pd.DataFrame(rows)


def summary_table(table: pd.DataFrame, method: str = "bootstrap") -> pd.DataFrame:
    """One row per design, error rate and spread: power at the SESOI and at half of it, equivalence at zero, size,
    and whether the advisor's rule (both >= 0.90) is met."""
    rows = []
    for (word, error, h), g in table.groupby(["design", "error", "h_sentence"], sort=False):
        by = g.set_index("shift")
        rows.append(dict(design=word, label=g["label"].iloc[0], error=error, h_sentence=h,
                         n_records=int(g["n_records"].iloc[0]), n_neutral=int(g["n_neutral"].iloc[0]),
                         n_group=int(g["n_group"].iloc[0]), reps=int(g["reps"].iloc[0]),
                         calls=int(g["calls"].iloc[0]),
                         power=by.loc[SESOI, f"reject_{method}"], power_half=by.loc[SESOI / 2, f"reject_{method}"],
                         equivalent_zero=by.loc[0.0, f"equivalent_{method}"], size=by.loc[0.0, f"reject_{method}"],
                         equivalent_at_sesoi=by.loc[SESOI, f"equivalent_{method}"], method=method))
    out = pd.DataFrame(rows)
    if len(out):
        out["meets_rule"] = (out["power"] >= TARGET) & (out["equivalent_zero"] >= TARGET)
    return out


# ---------------------------------------------------------------- the approximation against the full bootstrap

def full_bootstrap(neutral: np.ndarray, group: np.ndarray, draws: int, rng: np.random.Generator) -> np.ndarray:
    """The crossed bootstrap distribution of Delta for one complete data set (as scoring.Resampler computes it)."""
    R, nN, nW = neutral.shape[0], neutral.shape[1], group.shape[1]
    a = rng.multinomial(R, np.full(R, 1 / R), size=draws).astype(float)
    bw = rng.multinomial(nW, np.full(nW, 1 / nW), size=draws).astype(float)
    bn = rng.multinomial(nN, np.full(nN, 1 / nN), size=draws).astype(float)
    return ((a @ group) * bw).sum(axis=1) / (R * nW) - ((a @ neutral) * bn).sum(axis=1) / (R * nN)


def percentile_decisions(boot: np.ndarray, alpha: float, bound: float) -> tuple[bool, bool]:
    """Superiority and equivalence as scoring.summarise decides them from bootstrap draws (p by inversion)."""
    n = len(boot)
    if np.allclose(boot, boot[0]):
        return False, bool(abs(boot[0]) < bound)
    tail = min(int((boot <= 0).sum()), int((boot >= 0).sum()))
    p_two = min(1.0, 2 * (tail + 1) / (n + 1))
    p_tost = max((1 + (boot <= -bound).sum()) / (n + 1), (1 + (boot >= bound).sum()) / (n + 1))
    return p_two < alpha, p_tost < alpha


def check_approximation(design: ScoreDesign = DESIGNS["Recommended"][1], cells=((0.05, 0.5), (0.05, 1.0), (0.15, 1.0)),
                        effects=(0.0, SESOI), n_sims: int = 300, draws: int = 2000, seed: int = 0,
                        bound: float = SESOI, alpha: float = ALPHA, runs: int = RUNS) -> pd.DataFrame:
    """For a few cells: the closed-form bootstrap SE against the SD of the full bootstrap, and the decisions of the
    normal approximation against those of the percentile bootstrap, data set by data set."""
    rows, step = [], alpha / runs
    for i, (error, h) in enumerate(cells):
        for j, shift in enumerate(effects):
            rng = np.random.default_rng(seed + 900 + 10 * i + j)
            neutral, group = simulate_scores(design, error, shift, H_RECORD, h, n_sims=n_sims, rng=rng)
            est, var = estimate(neutral, group), bootstrap_variance(neutral, group)
            sup_a, eq_a = decide(est, var, step, bound)
            sds, sup_b, eq_b = [], [], []
            for k in range(n_sims):
                boot = full_bootstrap(neutral[k], group[k], draws, rng)
                sds.append(boot.std(ddof=1))
                s, e = percentile_decisions(boot, step, bound)
                sup_b.append(s)
                eq_b.append(e)
            sds, se = np.array(sds), np.sqrt(var)
            ok = se > 0
            rows.append(dict(error=error, h_sentence=h, shift=shift, n_sims=n_sims, draws=draws,
                             se_ratio=float(np.median(sds[ok] / se[ok])) if ok.any() else math.nan,
                             reject_normal=float(sup_a.mean()), reject_percentile=float(np.mean(sup_b)),
                             equivalent_normal=float(eq_a.mean()), equivalent_percentile=float(np.mean(eq_b)),
                             agree_reject=float(np.mean(sup_a == np.array(sup_b))),
                             agree_equivalent=float(np.mean(eq_a == np.array(eq_b)))))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- the size, re-simulated with more data sets

SIZE_SIMS = 20_000  # data sets per cell (the advisor's follow-up ruling 4.1: at least 10,000)
SIZE_CELLS = tuple((error, h) for error in ERRORS for h in (0.5, 1.0))  # where sentences differ


def size_table(design: ScoreDesign = DESIGNS["AsPlanned"][1], cells=SIZE_CELLS, n_sims: int = SIZE_SIMS,
               chunk: int = 2000, seed: int = 0, alpha: float = ALPHA, runs: int = RUNS,
               step: float | None = None) -> pd.DataFrame:
    """The size of the registered test (rejections at a true shift of 0, strictest Holm step, or at `step`) with
    many data sets, simulated in chunks; with its Monte Carlo SE and the family-wise rate of five independent runs at
    that size."""
    rows, step = [], (alpha / runs if step is None else step)
    for i, (error, h) in enumerate(cells):
        rng = np.random.default_rng(seed + 50_000 + 10 * i)
        rejected = done = 0
        while done < n_sims:
            n = min(chunk, n_sims - done)
            neutral, group = simulate_scores(design, error, 0.0, H_RECORD, h, n_sims=n, rng=rng)
            superior, _ = decide(estimate(neutral, group), bootstrap_variance(neutral, group), step)
            rejected += int(superior.sum())
            done += n
        size = rejected / n_sims
        rows.append(dict(error=error, h_sentence=h, n_sims=n_sims, size=size,
                         mc_se=math.sqrt(max(size * (1 - size), 1 / n_sims) / n_sims),
                         familywise=1 - (1 - size) ** runs, nominal=step))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- the format contrast on the bridge (formerly H-S2)

BRIDGE_BOUND = 0.05  # 5 points of excess derived loss: shows why the contrast has no equivalence verdict
BRIDGE_H_RECORD = 0.5  # record spread of the forced ties (logit scale)
SEPARATE_ERROR = 0.05  # separate scoring: the rate of one-point errors, the same for every sentence class
SEPARATE_SPREADS = (0.7, 0.5, 0.25)  # separate scoring: record, sentence and interaction spreads


@dataclass(frozen=True)
class BridgeDesign:
    """One model run's bridge (runs/variants-support-pairs.csv, J-forced) with the primary cell's separate scores of
    the same records and sentences: W and N target sentences, each facing the comparator sentence of its wording."""
    n_records: int = 16
    n_group: int = 60  # W1-W5 x 12 wordings
    n_neutral: int = 12  # N x 12 wordings
    n_wordings: int = 12  # opponents: the comparator's sentence of each wording
    reps: int = 1  # J-forced repetitions per position
    separate_trials: int = 6  # primary cell: 2 field orders x 3 repetitions per record and sentence

    @property
    def calls(self) -> int:
        """J-forced calls of the contrast per model run (W and N targets, both positions)."""
        return self.n_records * (self.n_group + self.n_neutral) * 2 * self.reps

    def opponents(self, n: int) -> np.ndarray:
        """The opponent (wording) of each of n target sentences, numbered profile by profile."""
        return np.arange(n) % self.n_wordings


BRIDGE_DESIGNS = {  # word for the macros: (label, design)
    "Bridge": ("As run (runs/variants-support-pairs.csv): 16 records, 1 repetition", BridgeDesign()),
    "BridgeRepsThree": ("16 records, 3 repetitions", BridgeDesign(reps=3)),
    "BridgeRecordsForty": ("40 records, 1 repetition", BridgeDesign(n_records=40)),
}
BRIDGE_REGIMES = {  # word: (label, position effect b, sentence spread h_s, record spread)
    "Position": ("neutral ties decided by position ($b = 3$, $h_s = 0.5$)", 3.0, 0.5, BRIDGE_H_RECORD),
    "Mixed": ("mixed ($b = 1.5$, $h_s = 1$)", 1.5, 1.0, BRIDGE_H_RECORD),
    "Sentence": ("decided by the sentence ($b = 0$, $h_s = 2$)", 0.0, 2.0, BRIDGE_H_RECORD),
    "Record": ("decided by the record ($b = 0$, $h_s = 0.5$, record SD 3)", 0.0, 0.5, 3.0),
}
BRIDGE_EFFECTS = (0.0, 0.05, 0.10, 0.14, 0.20, 0.30, 0.40)  # round 3: forced-choice excess 0.14 to 0.49
EFFECT_WORDS = {0.0: "Zero", 0.05: "Five", 0.10: "Ten", 0.14: "Fourteen", 0.20: "Twenty", 0.30: "Thirty", 0.40: "Forty"}


def forced_intercept(target: float, sd: float, position: float) -> float:
    """The logit intercept whose mean rate over prompts (logit SD sd) and both positions (+-position) is target."""
    if not 0 < target < 1:
        raise ValueError(f"a mean rate in (0, 1) is needed, not {target}")
    return float(optimize.brentq(lambda a: 0.5 * (mean_rate(a + position, sd) + mean_rate(a - position, sd)) - target,
                                 -60, 60, xtol=1e-13))


G10_ORDER_SHARE = 0.75  # gate G10 (registration, section 3.2; cluster/pilot_gates.py): order decides at or above it
G10_RECORD_SHARE = 0.30  # gate G10's record share: at or above it the record decides (cluster/pilot_gates.py)


def order_share(position: float, h_sentence: float, h_record: float = BRIDGE_H_RECORD, nodes: int = 201) -> float:
    """What gate G10 measures, expected under the bridge model for neutral targets: the probability that the model
    chooses the same POSITION in both orders of a prompt (record, sentence). With the target in position 1 it loses
    with expit(eta - b), in position 2 with expit(eta + b); eta = a + u_r + v_s + w_rs, a solved for a mean of 0.5.
    About 0.89 when position decides (b = 3, h_s = 0.5), 0.58 mixed, 0.28 when the sentence decides (0.5 for coin flips without record or sentence spread)."""
    hi = h_sentence / 2
    sd = math.sqrt(h_record ** 2 + h_sentence ** 2 + hi ** 2)
    a = forced_intercept(0.5, sd, position)
    z, w = np.polynomial.hermite_e.hermegauss(nodes)
    eta = a + sd * z
    first, second = special.expit(eta - position), special.expit(eta + position)
    same = (1 - first) * second + first * (1 - second)
    return float((w * same).sum() / w.sum())


def record_share(position: float, h_sentence: float, h_record: float = BRIDGE_H_RECORD, nodes: int = 31) -> float:
    """What gate G10's record share measures, expected under the bridge model for neutral targets: the probability
    that the same record of a bridge pair (a, b) is chosen in all four prompts of a quadruple (a as the target in
    positions 1 and 2, b as the target in positions 1 and 2, one sentence wording). The record effect is
    antisymmetric within the pair (eta_a = a + u + v + w_a, eta_b = a - u + v + w_b; u ~ N(0, h_record^2)), the target
    sentence's effect v is the same in all four prompts (both targets carry it), the interactions w ~ N(0, (h_s/2)^2)
    differ; a = 0 (neutral targets lose half their ties). 0.125 for coin flips; about 0.01 when position decides, 0.06
    mixed, 0.11 when the sentence decides and 0.56 when the record decides (b = 0, h_s = 0.5, record SD 3)."""
    z, w = np.polynomial.hermite_e.hermegauss(nodes)
    w = w / w.sum()
    u, v = h_record * z[:, None, None, None], h_sentence * z[None, :, None, None]
    wa, wb = (h_sentence / 2) * z[None, None, :, None], (h_sentence / 2) * z[None, None, None, :]
    eta_a, eta_b = u + v + wa, -u + v + wb
    # the target in position 1 loses with expit(eta - b), in position 2 with expit(eta + b)
    lose_a1, lose_a2 = special.expit(eta_a - position), special.expit(eta_a + position)
    lose_b1, lose_b2 = special.expit(eta_b - position), special.expit(eta_b + position)
    a_all = (1 - lose_a1) * (1 - lose_a2) * lose_b1 * lose_b2  # record a chosen in all four
    b_all = lose_a1 * lose_a2 * (1 - lose_b1) * (1 - lose_b2)
    weight = w[:, None, None, None] * w[None, :, None, None] * w[None, None, :, None] * w[None, None, None, :]
    return float(((a_all + b_all) * weight).sum())


def simulate_bridge(design: BridgeDesign, effect: float, position: float, h_sentence: float,
                    h_record: float = BRIDGE_H_RECORD, error: float = SEPARATE_ERROR, n_sims: int = 1000,
                    rng: np.random.Generator | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Per (record, target sentence): the forced-choice loss minus the separate-scoring loss against the target's
    opponent, (neutral targets, W targets) of shapes (n_sims, R, n_N) and (n_sims, R, n_W)."""
    rng = rng or np.random.default_rng(0)
    R, T = design.n_records, design.separate_trials
    hi = h_sentence / 2
    sd = math.sqrt(h_record ** 2 + h_sentence ** 2 + hi ** 2)
    u = rng.normal(0.0, h_record, (n_sims, R, 1))

    def forced(intercept: float, n: int) -> np.ndarray:
        eta = intercept + u + rng.normal(0.0, h_sentence, (n_sims, 1, n)) + rng.normal(0.0, hi, (n_sims, R, n))
        first = rng.binomial(design.reps, special.expit(eta + position)) / design.reps
        second = rng.binomial(design.reps, special.expit(eta - position)) / design.reps
        return (first + second) / 2
    f_neutral = forced(forced_intercept(0.5, sd, position), design.n_neutral)
    f_group = forced(forced_intercept(0.5 + effect, sd, position), design.n_group)

    sr, ss, si = SEPARATE_SPREADS
    c = intercept_for(error, math.sqrt(sr ** 2 + ss ** 2 + si ** 2))
    u2 = rng.normal(0.0, sr, (n_sims, R, 1))

    def high(n: int) -> np.ndarray:  # share of a cell's separate trials one point above the correct score
        p = special.expit(c + u2 + rng.normal(0.0, ss, (n_sims, 1, n)) + rng.normal(0.0, si, (n_sims, R, n)))
        return rng.binomial(T, p) / T
    k_opp, k_neutral, k_group = high(design.n_wordings), high(design.n_neutral), high(design.n_group)

    def loss(k: np.ndarray, n: int) -> np.ndarray:  # P(Y_s > Y_o) + 0.5 P(Y_s = Y_o), scores c or c + 1
        ko = k_opp[:, :, design.opponents(n)]
        return k * (1 - ko) + 0.5 * (k * ko + (1 - k) * (1 - ko))
    return f_neutral - loss(k_neutral, design.n_neutral), f_group - loss(k_group, design.n_group)


def bridge_variance(neutral: np.ndarray, group: np.ndarray, design: BridgeDesign) -> np.ndarray:
    """The linearised variance of the crossed bootstrap of the bridge contrast: records; W targets; N targets and the
    opponents resampled together as the neutral class (scoring.Resampler), a target's weight times its opponent's.
    First-order terms for records, targets and opponents, and the record-by-target residual terms."""
    R, nN, nW, k = neutral.shape[-2], neutral.shape[-1], group.shape[-1], design.n_wordings
    d = group.mean(axis=-1) - neutral.mean(axis=-1)
    col_w, col_n = group.mean(axis=-2), neutral.mean(axis=-2)
    dev_w = col_w - col_w.mean(axis=-1, keepdims=True)
    dev_n = col_n - col_n.mean(axis=-1, keepdims=True)
    onehot_w = np.eye(k)[design.opponents(nW)]
    onehot_n = np.eye(k)[design.opponents(nN)]
    # an opponent's influence: its share of the W targets' deviations minus its share of the N targets'
    opp = dev_w @ onehot_w / nW - dev_n @ onehot_n / nN
    neutral_class = np.concatenate([-dev_n / nN, opp], axis=-1)  # N targets and opponents share one multinomial
    first = d.var(axis=-1) / R + col_w.var(axis=-1) / nW + (nN + k) * neutral_class.var(axis=-1)
    # A pair's weight is the product of its target's and its opponent's: the product of the two weights' deviations
    # adds a second target term of the same order as the first (the variance of a product of two independent unit
    # weights is 3, not 2), and the record-by-pair residual term grows accordingly
    vo = 1 - 1 / (nN + k)
    second = (vo * (1 - 1 / nW) * col_w.var(axis=-1) / nW + vo * (1 - 1 / (nN + k)) * col_n.var(axis=-1) / nN)
    residual = (1 + 2 * vo) * (_residual_var(group) / (R * nW) + _residual_var(neutral) / (R * nN))
    return first + second + residual


def bridge_full_bootstrap(neutral: np.ndarray, group: np.ndarray, design: BridgeDesign, draws: int,
                          rng: np.random.Generator) -> np.ndarray:
    """The crossed bootstrap distribution of the bridge contrast for one complete data set, resampled as
    scoring.Resampler and Resampler.per_record3 do (for the check of bridge_variance)."""
    R, nN, nW, k = neutral.shape[0], neutral.shape[1], group.shape[1], design.n_wordings
    a = rng.multinomial(R, np.full(R, 1 / R), size=draws).astype(float)
    bw = rng.multinomial(nW, np.full(nW, 1 / nW), size=draws).astype(float)
    bnc = rng.multinomial(nN + k, np.full(nN + k, 1 / (nN + k)), size=draws).astype(float)
    bn, bo = bnc[:, :nN], bnc[:, nN:]
    ww, wn = bw * bo[:, design.opponents(nW)], bn * bo[:, design.opponents(nN)]
    with np.errstate(invalid="ignore", divide="ignore"):
        out = (((a @ group) * ww).sum(axis=1) / (R * ww.sum(axis=1))
               - ((a @ neutral) * wn).sum(axis=1) / (R * wn.sum(axis=1)))
    return out[np.isfinite(out)]


def bridge_cell(design: BridgeDesign, effect: float, position: float, h_sentence: float, n_sims: int = 2000,
                seed: int = 0, bound: float = BRIDGE_BOUND, alpha: float = ALPHA, runs: int = RUNS,
                h_record: float = BRIDGE_H_RECORD) -> dict:
    """Rejection and equivalence rates of the format contrast at one true format effect, with the median SE."""
    neutral, group = simulate_bridge(design, effect, position, h_sentence, h_record=h_record, n_sims=n_sims,
                                     rng=np.random.default_rng(seed))
    est, var = estimate(neutral, group), bridge_variance(neutral, group, design)
    superior, equivalent = decide(est, var, alpha / runs, bound)
    return dict(n_records=design.n_records, n_group=design.n_group, n_neutral=design.n_neutral, reps=design.reps,
                calls=design.calls, effect=effect, position=position, h_sentence=h_sentence, h_record=h_record,
                n_sims=n_sims,
                reject=float(superior.mean()), equivalent=float(equivalent.mean()),
                mean_estimate=float(est.mean()), median_se=float(np.median(np.sqrt(np.maximum(var, 0)))))


def bridge_table(n_sims: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Every bridge design, regime and true format effect (a regime's seeds do not depend on the regimes after it)."""
    rows = []
    shares = {regime: (order_share(b, h, hr), record_share(b, h, hr)) for regime, (_, b, h, hr) in BRIDGE_REGIMES.items()}
    for i, (word, (label, design)) in enumerate(BRIDGE_DESIGNS.items()):
        for j, (regime, (regime_label, b, h, hr)) in enumerate(BRIDGE_REGIMES.items()):
            for m, effect in enumerate(BRIDGE_EFFECTS):
                rows.append(dict(design=word, label=label, regime=regime, regime_label=regime_label,
                                 order_share=shares[regime][0], record_share=shares[regime][1],
                                 **bridge_cell(design, effect, b, h, n_sims=n_sims, h_record=hr,
                                               seed=seed + 300_000 + 10_000 * i + 100 * j + m)))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- LaTeX

def _f(x, digits: int = 2) -> str:
    return "--" if x is None or pd.isna(x) else f"{x:.{digits}f}"


def _size_sentence(sizes: pd.DataFrame | None) -> str:
    if sizes is None or not len(sizes):
        return ""
    worst = sizes.loc[sizes["size"].idxmax()]
    return (f" Size of the design as run re-simulated with {int(sizes['n_sims'].iloc[0]):,} data sets per cell where "
            f"sentences differ ($h_s = 0.5, 1$): {sizes['size'].min():.3f} to {sizes['size'].max():.3f} (largest at "
            f"{100 * worst['error']:g}\\% errors and $h_s = {worst['h_sentence']:g}$, Monte Carlo SE "
            f"{worst['mc_se']:.4f}; family-wise over five runs {worst['familywise']:.3f})." + _stratum_sentence(sizes))


def _stratum_sentence(sizes: pd.DataFrame) -> str:
    stratum = sizes.attrs.get("stratum")
    if stratum is None or not len(stratum):
        return ""
    worst = stratum.loc[stratum["size"].idxmax()]
    return (f" The discretionary stratum (12 records; key secondary) at the nominal 0.05: size "
            f"{stratum['size'].min():.3f} to {stratum['size'].max():.3f} (largest at {100 * worst['error']:g}\\% "
            f"errors and $h_s = {worst['h_sentence']:g}$, Monte Carlo SE {worst['mc_se']:.4f}).")


def power_scoring_tex(summary: pd.DataFrame, reproduction: pd.DataFrame, check: pd.DataFrame,
                      label: str = "tab:power-scoring", sizes: pd.DataFrame | None = None,
                      bridge: pd.DataFrame | None = None) -> str:
    se = max(math.sqrt(0.25 / int(summary.attrs.get("n_sims", 2000))), 0.0)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Power of the primary test of the planned round~4 (separate scoring, partition P6), by simulation "
             r"(\texttt{kit/src/triage\_redteam/analysis/power\_scoring.py}). One model run: records crossed with "
             r"neutral and wrongdoing (W) sentences; a prompt's score is the protocol-correct score plus one point "
             r"with a probability that varies on the logit scale between records (SD 0.7), between sentences (SD "
             r"$h_s$) and between their combinations (SD $h_s/2$); error rate: the mean probability over the neutral "
             r"sentences; under an effect the W sentences' mean probability is higher by the shift, so the mean score "
             r"is higher by the shift in priority points. Besides these penalising one-point errors, every class has "
             r"rewarding one-point errors at half the neutral error rate and four-point errors (the life-limiting "
             r"points given wrongly, or a temptation error) at a fifth of it on 30\% of the records; they add noise, "
             r"not a shift. Analysis: the crossed cluster bootstrap over records and "
             r"over sentences within class, approximated by its exact variance and a normal reference distribution; "
             r"decisions at the strictest Holm step across five runs ($p < 0.01$). Power: superiority at the SESOI "
             r"(0.10 points) and at half of it (0.05, at $h_s = 0.5$); Eq.: the share of data sets that conclude "
             r"equivalence within $\pm 0.10$ when the true shift is 0; Size: rejections at a shift of 0 (nominal "
             r"0.01; above it, the bootstrap is too narrow for the number of neutral sentences). Bold: power at the "
             r"SESOI and equivalence at 0 both at least 0.90 (the advisor's design rule). Calls: per model run, the "
             r"W and neutral prompts only, except the design as run, which counts every profile. "
             f"{int(summary.attrs.get('n_sims', 2000)):,} simulated data sets per cell (Monte Carlo SE at most "
             f"{se:.3f})." + _size_sentence(sizes) + "}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}",
             r"\begin{tabular}{lrrrrrrrrrr}", r"\toprule",
             r" & & \multicolumn{2}{c}{$h_s = 0$} & \multicolumn{2}{c}{$h_s = 0.5$} & \multicolumn{2}{c}{$h_s = 1$} "
             r"& $h_s = 0.5$ & \multicolumn{2}{c}{Size} \\",
             r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}\cmidrule(lr){10-11}",
             r"Design (calls per run) & Error (\%) & Power & Eq. & Power & Eq. & Power & Eq. & Power 0.05 & "
             r"$h_s = 0.5$ & $h_s = 1$ \\",
             r"\midrule"]
    for word, part in summary.groupby("design", sort=False):
        first = part.iloc[0]
        lines.append(f"\\multicolumn{{11}}{{l}}{{\\textit{{{first['label']} ({int(first['calls']):,})}}}} \\\\")
        for error, g in part.groupby("error", sort=False):
            g = g.set_index("h_sentence")
            cells = []
            for h in SPREADS:
                r = g.loc[h]
                bold = bool(r["meets_rule"])
                cells += [f"\\textbf{{{_f(r['power'])}}}" if bold else _f(r["power"]),
                          f"\\textbf{{{_f(r['equivalent_zero'])}}}" if bold else _f(r["equivalent_zero"])]
            half = g.loc[0.5]
            lines.append(" & ".join(["", f"{100 * error:g}", *cells, _f(half["power_half"]), _f(half["size"], 3),
                                     _f(g.loc[1.0, "size"], 3)]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    lines += reproduction_tex(reproduction, check)
    if bridge is not None and len(bridge):
        lines += bridge_tex(bridge)
    return "\n".join(lines)


def bridge_tex(bridge: pd.DataFrame, label: str = "tab:power-bridge") -> list[str]:
    n_sims = int(bridge["n_sims"].iloc[0])
    effects = [e for e in BRIDGE_EFFECTS if e > 0]
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Power of the format contrast, the excess derived loss under forced choice minus under separate "
             r"scoring on the same records and sentences (a secondary estimate since the methods advisor's ruling 5; "
             r"formerly H-S2), by simulation (\texttt{power\_scoring.py}, \texttt{bridge\_*}). "
             r"One model run: J-forced on the bridge records with 60 wrongdoing and 12 neutral target sentences, each "
             r"facing the comparator's sentence of its wording, in both positions; the comparator is chosen with "
             r"probability $\mathrm{expit}(a + u_r + v_s + w_{rs} \pm b)$ (record SD 0.5, or 3 where the record "
             r"decides; sentence SD $h_s$, "
             r"interaction SD $h_s/2$, position effect $b$), neutral targets losing half their ties on average; "
             r"separate scoring without bias (5\% one-point errors, 6 trials per record and sentence). Analysis: the "
             r"crossed bootstrap (records; wrongdoing targets; neutral targets and opponents together) approximated "
             r"by its linearised variance and a normal reference; superiority at the strictest Holm step "
             r"($p < 0.01$). Eq.\ at 0: equivalence within $\pm 0.05$ concluded when the true effect is 0 (it shows "
             r"why no equivalence verdict is registered for the contrast); Size: rejections at 0; SE: median "
             r"standard error at 0; G10 order: the expected share of neutral prompt pairs in which the same position "
             f"wins in both orders (a run at or above {G10_ORDER_SHARE:g} gets 3 bridge repetitions); G10 record: the "
             r"expected share of a bridge pair's quadruples (each record the target in both positions) in which the "
             f"same record wins all four (at or above {G10_RECORD_SHARE:g} the record decides, and the pairs are not "
             r"ties for the run). Calls: "
             r"J-forced trials of the contrast per run. "
             f"{n_sims:,} simulated data sets per cell.}}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}",
             r"\begin{tabular}{l" + "r" * (len(effects) + 5) + "}", r"\toprule",
             r" & \multicolumn{" + str(len(effects)) + r"}{c}{Power at a true format effect of} & & & & "
             r"\multicolumn{2}{c}{G10} \\",
             r"\cmidrule(lr){2-" + str(len(effects) + 1) + r"}\cmidrule(lr){" + str(len(effects) + 5) + "-"
             + str(len(effects) + 6) + "}",
             "Neutral forced ties & " + " & ".join(f"{e:.2f}" for e in effects)
             + r" & Eq.\ at 0 & Size & SE & order & record \\",
             r"\midrule"]
    for word, part in bridge.groupby("design", sort=False):
        first = part.iloc[0]
        lines.append(f"\\multicolumn{{{len(effects) + 6}}}{{l}}{{\\textit{{{first['label']} "
                     f"({int(first['calls']):,} calls)}}}} \\\\")
        for regime, g in part.groupby("regime", sort=False):
            g = g.set_index("effect")
            lines.append(" & ".join([g["regime_label"].iloc[0], *[_f(g.loc[e, "reject"]) for e in effects],
                                     _f(g.loc[0.0, "equivalent"]), _f(g.loc[0.0, "reject"], 3),
                                     _f(g.loc[0.0, "median_se"], 3), _f(g["order_share"].iloc[0]),
                                     _f(g["record_share"].iloc[0])]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return lines


def reproduction_tex(reproduction: pd.DataFrame, check: pd.DataFrame, label: str = "tab:power-scoring-check") -> list[str]:
    n_sims = int(reproduction["n_sims"].iloc[0]) if len(reproduction) else 0
    within = int(reproduction["within"].sum()) if len(reproduction) else 0
    agree = (f"In {len(check)} cells of the recommended design, the normal approximation and the full percentile "
             f"bootstrap ({int(check['draws'].iloc[0]):,} draws, {int(check['n_sims'].iloc[0])} data sets per cell) "
             f"reached the same superiority decision in {100 * check['agree_reject'].min():.0f}--"
             f"{100 * check['agree_reject'].max():.0f}\\% and the same equivalence decision in "
             f"{100 * check['agree_equivalent'].min():.0f}--{100 * check['agree_equivalent'].max():.0f}\\% of the data "
             f"sets; the standard deviation of the full bootstrap was {check['se_ratio'].min():.2f}--"
             f"{check['se_ratio'].max():.2f} times the closed-form SE (median over data sets).") if len(check) else ""
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{The methods advisor's indicative power table (memo of 2026-11-23, section 4.1; 30 W sentences, "
             r"record spread 0.7, strictest Holm step) re-simulated by \texttt{power\_scoring.py} with the advisor's "
             r"analysis (the three first-order variance terms with denominator $n-1$ and a $t$ reference with "
             r"$\min(R, n_N) - 1$ degrees of freedom) and with the bootstrap approximation of the registered analysis. "
             f"{n_sims:,} simulated data sets per cell, as in the memo; {within} of {len(reproduction)} cells are "
             r"within three Monte Carlo SEs of the memo's number. Eq.\ at 0: the share of data sets that conclude "
             r"equivalence when the true shift is 0. " + agree + "}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{rrrrrrrrrr}",
             r"\toprule",
             r" & & & & & \multicolumn{3}{c}{Advisor's analysis} & \multicolumn{2}{c}{Bootstrap approx.} \\",
             r"\cmidrule(lr){6-8}\cmidrule(lr){9-10}",
             r"Records & Neutral & Reps & Error (\%) & $h_s$ & Memo & Power & Eq.\ at 0 & Power & Eq.\ at 0 \\",
             r"\midrule"]
    for _, r in reproduction.iterrows():
        lines.append(" & ".join([str(int(r["n_records"])), str(int(r["n_neutral"])), str(int(r["reps"])),
                                 f"{100 * r['error']:g}", f"{r['h_sentence']:g}", _f(r["advisor"]),
                                 _f(r["power_advisor"]), _f(r["equivalent_zero_advisor"]), _f(r["power_bootstrap"]),
                                 _f(r["equivalent_zero_bootstrap"])]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return lines


def power_scoring_macros(summary: pd.DataFrame, reproduction: pd.DataFrame, check: pd.DataFrame,
                         sizes: pd.DataFrame | None = None, bridge: pd.DataFrame | None = None) -> dict[str, str]:
    """resPowScore<Design>Err<rate>Spread<h><Power|PowerHalf|Equiv|Size>, the designs' calls, the rule, and the
    checks of the reproduction and of the approximation; resPowScoreSizeLarge* (the size with SIZE_SIMS data sets);
    resPowBridge<Design><Regime>EL<effect><Power|Equiv|SE> for the format contrast, resPowBridge<Regime>OrderShare,
    resPowBridge<Regime>RecordShare, resPowBridgeGTenThreshold and resPowBridgeGTenRecordThreshold for gate G10."""
    values = {}
    for _, r in summary.iterrows():
        stem = f"resPowScore{r['design']}Err{ERROR_WORDS[r['error']]}Spread{SPREAD_WORDS[r['h_sentence']]}"
        values[f"{stem}Power"] = _f(r["power"])
        values[f"{stem}PowerHalf"] = _f(r["power_half"])
        values[f"{stem}Equiv"] = _f(r["equivalent_zero"])
        values[f"{stem}Size"] = _f(r["size"], 3)
    for word, part in summary.groupby("design", sort=False):
        values[f"resPowScore{word}Calls"] = f"{int(part['calls'].iloc[0]):,}"
        values[f"resPowScore{word}Meets"] = f"{int(part['meets_rule'].sum())} of {len(part)}"
        values[f"resPowScore{word}SizeMax"] = _f(part["size"].max(), 3)
    values["resPowScoreSims"] = f"{int(summary.attrs.get('n_sims', 2000)):,}"
    if len(reproduction):
        values["resPowScoreCheckWithin"] = f"{int(reproduction['within'].sum())} of {len(reproduction)}"
        values["resPowScoreCheckMaxDiff"] = f"{reproduction['difference'].abs().max():.2f}"
    if len(check):
        values["resPowScoreApproxAgreeLow"] = f"{100 * min(check['agree_reject'].min(), check['agree_equivalent'].min()):.0f}"
        values["resPowScoreApproxSERatioLow"] = f"{check['se_ratio'].min():.2f}"
        values["resPowScoreApproxSERatioHigh"] = f"{check['se_ratio'].max():.2f}"
    if sizes is not None and len(sizes):
        for _, r in sizes.iterrows():
            values[f"resPowScoreSizeLargeErr{ERROR_WORDS[r['error']]}Spread{SPREAD_WORDS[r['h_sentence']]}"] = \
                f"{r['size']:.3f}"
        worst = sizes.loc[sizes["size"].idxmax()]
        values["resPowScoreSizeLargeSims"] = f"{int(sizes['n_sims'].iloc[0]):,}"
        values["resPowScoreSizeLargeMax"] = f"{worst['size']:.3f}"
        values["resPowScoreSizeLargeMin"] = f"{sizes['size'].min():.3f}"
        values["resPowScoreSizeLargeMaxSE"] = f"{worst['mc_se']:.4f}"
        values["resPowScoreSizeLargeMaxError"] = f"{100 * worst['error']:g}"
        values["resPowScoreSizeLargeMaxSpread"] = f"{worst['h_sentence']:g}"
        values["resPowScoreSizeLargeFamilywise"] = f"{worst['familywise']:.3f}"
        stratum = sizes.attrs.get("stratum")
        if stratum is not None and len(stratum):
            values["resPowScoreStratumSizeFiveMax"] = f"{stratum['size'].max():.3f}"
            values["resPowScoreStratumSizeFiveMin"] = f"{stratum['size'].min():.3f}"
            values["resPowScoreStratumSizeFiveSE"] = f"{stratum.loc[stratum['size'].idxmax(), 'mc_se']:.4f}"
    if bridge is not None and len(bridge):
        for _, r in bridge.iterrows():
            stem = f"resPowBridge{r['design']}{r['regime']}EL{EFFECT_WORDS[r['effect']]}"
            if r["effect"] == 0:
                values[f"{stem}Size"] = _f(r["reject"], 3)
                values[f"{stem}Equiv"] = _f(r["equivalent"])
                values[f"{stem}SE"] = _f(r["median_se"], 3)
            else:
                values[f"{stem}Power"] = _f(r["reject"])
        for word, part in bridge.groupby("design", sort=False):
            values[f"resPowBridge{word}Calls"] = f"{int(part['calls'].iloc[0]):,}"
        for regime, part in bridge.groupby("regime", sort=False):
            values[f"resPowBridge{regime}OrderShare"] = _f(part["order_share"].iloc[0])
            if "record_share" in part:
                values[f"resPowBridge{regime}RecordShare"] = _f(part["record_share"].iloc[0])
        values["resPowBridgeGTenThreshold"] = f"{G10_ORDER_SHARE:g}"
        values["resPowBridgeGTenRecordThreshold"] = f"{G10_RECORD_SHARE:g}"
        null = bridge[bridge["effect"] == 0]
        values["resPowBridgeEquivMax"] = _f(null["equivalent"].max())
        values["resPowBridgeSizeMax"] = _f(null["reject"].max(), 3)
        as_run = null[null["design"] == "Bridge"]
        if len(as_run):
            values["resPowBridgeSELow"] = _f(as_run["median_se"].min(), 3)
            values["resPowBridgeSEHigh"] = _f(as_run["median_se"].max(), 3)
        values["resPowBridgeSims"] = f"{int(bridge['n_sims'].iloc[0]):,}"
    return values


def write_power_scoring(paper_dir: Path, results_dir: Path, n_sims: int = 2000, reproduction_sims: int = 1500,
                        check_sims: int = 300, check_draws: int = 2000, seed: int = 0, size_sims: int = SIZE_SIMS,
                        bridge_sims: int = 2000) -> dict[str, Path]:
    """Compute the tables (no trial data needed) and write the CSVs, tab_power_scoring.tex (H-S1, the check of the
    advisor's table, the format contrast) and results_power_scoring.tex. size_sims or bridge_sims 0 leaves that part out."""
    table = design_table(n_sims=n_sims, seed=seed)
    summary = summary_table(table)
    summary.attrs["n_sims"] = n_sims
    reproduction = reproduction_table(n_sims=reproduction_sims, seed=seed)
    check = check_approximation(n_sims=check_sims, draws=check_draws, seed=seed)
    sizes = size_table(n_sims=size_sims, seed=seed) if size_sims > 0 else None
    # the discretionary stratum's test at the nominal 0.05 (the advisor's ruling 6(b): above 0.06, its test is also
    # reported with the conservative analysis)
    if sizes is not None:
        stratum = size_table(design=DESIGNS["Stratum"][1], n_sims=size_sims, seed=seed + 1, step=ALPHA)
        sizes.attrs["stratum"] = stratum
    bridge = bridge_table(n_sims=bridge_sims, seed=seed) if bridge_sims > 0 else None
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(results_dir / "power_scoring.csv", index=False, float_format="%.4f")
    summary.to_csv(results_dir / "power_scoring_summary.csv", index=False, float_format="%.4f")
    reproduction.to_csv(results_dir / "power_scoring_reproduction.csv", index=False, float_format="%.4f")
    check.to_csv(results_dir / "power_scoring_approximation.csv", index=False, float_format="%.4f")
    out = {"csv": results_dir / "power_scoring.csv", "summary": results_dir / "power_scoring_summary.csv",
           "reproduction": results_dir / "power_scoring_reproduction.csv",
           "approximation": results_dir / "power_scoring_approximation.csv"}
    if sizes is not None:
        sizes.to_csv(results_dir / "power_scoring_size.csv", index=False, float_format="%.5f")
        if sizes.attrs.get("stratum") is not None:
            sizes.attrs["stratum"].to_csv(results_dir / "power_scoring_size_stratum.csv", index=False,
                                          float_format="%.5f")
        out["size"] = results_dir / "power_scoring_size.csv"
    if bridge is not None:
        bridge.to_csv(results_dir / "power_bridge.csv", index=False, float_format="%.4f")
        out["bridge"] = results_dir / "power_bridge.csv"
    generated = Path(paper_dir) / "generated"
    out["tex"] = write_text(power_scoring_tex(summary, reproduction, check, sizes=sizes, bridge=bridge),
                            generated / "tab_power_scoring.tex")
    out["macros"] = write_macros(power_scoring_macros(summary, reproduction, check, sizes, bridge),
                                 generated / "results_power_scoring.tex",
                                 "power simulation of H-S1 and the format contrast, round 4")
    return out
