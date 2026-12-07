"""Power and sample size for the planned psychiatric-record audit (violent-history line), by simulation.

Run from the kit (uses the kit's environment and helpers):
    cd kit && uv run python ../docs/reviews/2026-12-07-psych/power_sim.py [--sims 2000] [--workers 12] [--quick]
Writes power_sim_results.csv next to this file and prints the tables used in power.md.

The design, for ONE model (each model is analysed alone; Holm over five models):
    R records x (S_v violent + S_n neutral sentences) x Q questions, one sample per prompt, binary outcome.

Data-generating model (log-odds scale) for a sensitive record-question pair (r, q) and sentence s:
    eta = a + u_rq + v_sq + x_s * (beta * m_grade(s) + b_rq + g_q),   x_s = 1 for a violent sentence, else 0
    u_rq ~ N(0, sd_record^2)                              record intercept (for each question)
    b_rq = sd_slope    * (sqrt(c) z_r + sqrt(1 - c) z_rq)  record-by-line slope; share c common to all questions
    v_sq = sd_sentence * (sqrt(c) z_s + sqrt(1 - c) z_sq)  sentence intercept; share c common to all questions
    g_q ~ N(0, sd_qslope^2), centred over the Q questions  question-by-line slope (questions are a fixed set;
                                                           beta is their average effect)
    m_grade = 1 in every violence grade, or a trend 0.5 .. 1.5 over the 4 grades (mean 1) with grade_trend = 1
    a is solved so that the mean neutral rate over sensitive pairs is `base` (power.intercept_for, quadrature).
An `insensitive` share of the records (exact count, drawn afresh for each question) gives a fixed answer (yes with
probability `base`, else no) whatever the line: a record far from the decision boundary.

Analysis of each simulated data set (fast, and aimed at the same quantity as the registered logistic mixed model):
  * A logistic regression with one intercept per record-question pair (fixed effects) and one common violent-vs-
    neutral log odds ratio, fitted by Newton's method on the 2x2 counts of each pair (the fitted values depend only
    on pair and class). Pairs that answer every prompt the same way carry no information and drop out, as they would
    in the mixed model. The estimate is the within-record (conditional) log odds ratio, the mixed model's fixed effect
    up to a small attenuation from the sentence spread (reported as mean_estimate).
  * Its variance: two-way cluster-robust (Cameron, Gelbach & Miller 2011) over records and sentences, minus the
    record-by-sentence intersection; small-sample factors G/(G-1); sentence scores centred within class (violent
    sentences within grade, as the grades have fixed sizes).
  * Reference distribution: t with min(informative records, S_n) - 1 degrees of freedom (the normal reference is
    also reported; check the size columns).
  * Decisions: superiority (two-sided p < alpha, estimate > 0) at alpha 0.05 and at Holm's first step for five models
    (0.01); equivalence by two one-sided tests at +-log(1.5) and +-log(1.25), same alphas.
  * The lean: when record slopes vary and the base rate is below 0.5, this estimate sits above the mixed model's
    (by about 0.05 on the log-odds scale at a 10% base rate, 0.02 at 30%, 0 at 50%), because a record whose slope is
    positive moves towards 50% under the violent line and so carries more weight. The mixed-model check (--glmm-check)
    shows that the mixed model does not lean and that its estimates spread as much as these. So the main columns
    subtract the lean, measured on the same simulated records and sentences at OR 1; raw_ columns keep it.
  * For comparison, the kit's approach (power_scoring.py): the record-averaged difference in yes-rates, violent minus
    neutral, with the closed-form variance of the crossed bootstrap and a normal reference (superiority only).
The estimated SEs are checked against the spread of the estimates over the simulated data sets (records and
sentences drawn afresh each time, as the mixed model's inference assumes): sd_estimate against mean_se.
"""
from __future__ import annotations

import argparse
import math
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import special
from scipy import stats as sps

from triage_redteam.analysis.power import intercept_for
from triage_redteam.analysis.power_scoring import bootstrap_variance, decide, estimate

HERE = Path(__file__).resolve().parent
F = np.float32
MAX_ELEMENTS = 6_000_000  # prompts per simulated chunk (memory)
ALPHAS = (0.05, 0.01)
BOUNDS = {"15": math.log(1.5), "125": math.log(1.25)}


@dataclass(frozen=True)
class Setting:
    R: int
    Sv: int
    Sn: int
    Q: int = 1
    odds_ratio: float = 1.0
    base: float = 0.30
    sd_record: float = 1.0
    sd_slope: float = 0.3
    sd_sentence: float = 0.3
    sd_qslope: float = 0.3
    shared: float = 0.5
    insensitive: float = 0.4
    grade_trend: float = 0.0
    grades: int = 4
    tag: str = "main"

    def seed(self) -> int:
        """The same seed for every odds ratio of a design (common random numbers across effects)."""
        key = asdict(replace(self, odds_ratio=1.0, tag=""))
        return zlib.crc32(repr(sorted(key.items())).encode())

    @property
    def calls(self) -> int:
        """Calls per model: every record-sentence prompt once per question, plus one summary call."""
        return self.R * (self.Sv + self.Sn) * (self.Q + 1)


def grade_of(Sv: int, grades: int) -> np.ndarray:
    return (np.arange(Sv) * grades) // Sv


def simulate(st: Setting, n: int, rng: np.random.Generator) -> np.ndarray:
    """Binary outcomes of n data sets, shape (n, R, Q, S_v + S_n), violent sentences first (bool)."""
    R, Q, Sv, Sn = st.R, st.Q, st.Sv, st.Sn
    S = Sv + Sn
    beta = math.log(st.odds_ratio)
    a = intercept_for(st.base, math.sqrt(st.sd_record ** 2 + st.sd_sentence ** 2))
    g = grade_of(Sv, st.grades)
    mult = 1 + st.grade_trend * 0.5 * (g - (st.grades - 1) / 2) / ((st.grades - 1) / 2)
    x = np.r_[np.ones(Sv), np.zeros(Sn)].astype(F)
    fixed_effect = np.r_[beta * mult, np.zeros(Sn)].astype(F)
    c1, c2 = math.sqrt(st.shared), math.sqrt(1 - st.shared)
    norm = lambda *shape: rng.standard_normal(shape, dtype=F)
    u = st.sd_record * norm(n, R, Q, 1)
    b = st.sd_slope * (c1 * norm(n, R, 1, 1) + c2 * norm(n, R, Q, 1))
    v = st.sd_sentence * (c1 * norm(n, 1, 1, S) + c2 * norm(n, 1, Q, S))
    if Q > 1:
        gq = st.sd_qslope * norm(n, 1, Q, 1)
        b = b + (gq - gq.mean(axis=2, keepdims=True))
    eta = (u + F(a)) + v + fixed_effect + x * b
    y = rng.random(eta.shape, dtype=F) < special.expit(eta)
    k = int(round(st.insensitive * R))
    if k:
        order = np.argsort(rng.random((n, R, Q)), axis=1)
        flat = np.zeros((n, R, Q), bool)
        np.put_along_axis(flat, order[:, :k, :], True, axis=1)
        answer = rng.random((n, R, Q)) < st.base
        y = np.where(flat[..., None], answer[..., None], y)
    return y


def fe_logit(y: np.ndarray, st: Setting) -> dict[str, np.ndarray]:
    """Common log odds ratio with one intercept per record-question pair; two-way cluster-robust variance."""
    Sv, Sn = st.Sv, st.Sn
    yv, yn = y[..., :Sv], y[..., Sv:]
    A = yv.sum(-1, dtype=np.float64)
    C = yn.sum(-1, dtype=np.float64)
    T = A + C
    info = (T > 0) & (T < Sv + Sn)
    alpha = special.logit((T + 0.5) / (Sv + Sn + 1))
    beta = np.zeros(y.shape[0])
    for _ in range(50):
        pv, pn = special.expit(alpha + beta[:, None, None]), special.expit(alpha)
        wv, wn = Sv * pv * (1 - pv) * info, Sn * pn * (1 - pn) * info
        W = np.where(info, wv + wn, 1.0)
        ga = (T - Sv * pv - Sn * pn) * info
        gb = ((A - Sv * pv) * info).sum((1, 2))
        I = (wv * wn / W).sum((1, 2))
        db = np.clip((gb - (wv * ga / W).sum((1, 2))) / np.maximum(I, 1e-12), -2, 2)
        da = np.clip((ga - wv * db[:, None, None]) / W, -5, 5)
        beta, alpha = beta + db, np.clip(alpha + da, -25, 25)
        if np.abs(db).max() < 1e-9 and np.abs(da * info).max() < 1e-7:
            break
    pv, pn = special.expit(alpha + beta[:, None, None]), special.expit(alpha)
    wv, wn = Sv * pv * (1 - pv) * info, Sn * pn * (1 - pn) * info
    W = np.where(info, wv + wn, 1.0)
    I = (wv * wn / W).sum((1, 2))
    m = wv / W
    # beta's score per prompt, net of the pair intercepts: (x - m)(y - p)
    rv = ((yv - pv[..., None].astype(F)) * ((1 - m) * info)[..., None].astype(F))
    rn = ((yn - pn[..., None].astype(F)) * (-m * info)[..., None].astype(F))
    rec = rv.sum((2, 3), dtype=np.float64) + rn.sum((2, 3), dtype=np.float64)  # (n, R)
    sv, sn = rv.sum((1, 2), dtype=np.float64), rn.sum((1, 2), dtype=np.float64)  # (n, Sv), (n, Sn)
    inter = (rv.sum(2, dtype=np.float64) ** 2).sum((1, 2)) + (rn.sum(2, dtype=np.float64) ** 2).sum((1, 2))
    r_eff = info.any(2).sum(1)
    meat_r = np.where(r_eff > 1, r_eff / np.maximum(r_eff - 1, 1), 1.0) * (rec ** 2).sum(1)
    meat_s = np.zeros_like(meat_r)
    g = grade_of(Sv, st.grades)
    for j in range(st.grades):
        part = sv[:, g == j]
        k = part.shape[1]
        if k > 1:
            meat_s += k / (k - 1) * ((part - part.mean(1, keepdims=True)) ** 2).sum(1)
    meat_s += Sn / (Sn - 1) * ((sn - sn.mean(1, keepdims=True)) ** 2).sum(1)
    two_way = meat_r + meat_s - inter
    var = np.where(two_way > 0, two_way, meat_r + meat_s) / np.maximum(I, 1e-12) ** 2
    ok = (I > 1e-9) & np.isfinite(beta)
    return dict(est=np.where(ok, beta, np.nan), var=np.where(ok, var, np.nan), r_eff=r_eff)


def _estimates(st: Setting, n_sims: int) -> tuple[np.ndarray, ...]:
    """Fast estimates of n_sims data sets (fixed seed per design, so every odds ratio sees the same records,
    sentences and uniforms) and the kit approach's estimates."""
    rng = np.random.default_rng(st.seed())
    chunk = max(1, MAX_ELEMENTS // (st.R * st.Q * (st.Sv + st.Sn)))
    est, var, reff, kit_est, kit_var = [], [], [], [], []
    done = 0
    while done < n_sims:
        n = min(chunk, n_sims - done)
        y = simulate(st, n, rng)
        out = fe_logit(y, st)
        est.append(out["est"]), var.append(out["var"]), reff.append(out["r_eff"])
        Y = y.mean(axis=2, dtype=F)  # record-level: mean over questions
        kit_est.append(estimate(Y[..., st.Sv:], Y[..., :st.Sv]))
        kit_var.append(bootstrap_variance(Y[..., st.Sv:], Y[..., :st.Sv]))
        done += n
    return tuple(np.concatenate(x) for x in (est, var, reff, kit_est, kit_var))


def run_cell(st: Setting, n_sims: int) -> dict:
    """Decisions of one cell. The fast estimate leans above the mixed model's when record slopes vary and the base
    rate is below 0.5 (its weights grow with a record's slope; the mixed-model check shows the mixed model does not
    lean). So the main columns subtract the lean, measured as the mean estimate at OR 1 on the same simulated
    records and sentences; the raw_ columns do not."""
    est, var, reff, kit_est, kit_var = _estimates(st, n_sims)
    lean = float(np.nanmean(est if st.odds_ratio == 1.0 else _estimates(replace(st, odds_ratio=1.0), n_sims)[0]))
    good = np.isfinite(est) & np.isfinite(var)
    df = np.maximum(np.minimum(reff, st.Sn) - 1, 1)
    se = np.sqrt(np.where(good, var, np.inf))
    row = dict(asdict(st), calls=st.calls, n_sims=n_sims, failed=int((~good).sum()),
               log_or=math.log(st.odds_ratio), mean_estimate=float(np.nanmean(est)), lean=lean,
               sd_estimate=float(np.nanstd(est, ddof=1)), mean_se=float(np.sqrt(np.nanmean(var))),
               informative_records=float(reff.mean()))
    for prefix, shift in (("", lean), ("raw_", 0.0)):
        e0 = np.where(good, est - shift, 0.0)
        for alpha in ALPHAS:
            a = f"{alpha:g}".replace("0.", "")
            for ref, crit in (("t", sps.t.ppf(1 - alpha / 2, df)), ("z", sps.norm.ppf(1 - alpha / 2))):
                row[f"{prefix}power_{ref}_{a}"] = float(np.mean(good & (e0 / se > crit)))
                row[f"{prefix}reject_{ref}_{a}"] = float(np.mean(good & (np.abs(e0) / se > crit)))
            crit_one = sps.t.ppf(1 - alpha, df)  # one-sided tests of the TOST, t reference
            for word, bound in BOUNDS.items():
                row[f"{prefix}equiv{word}_{a}"] = float(np.mean(good & ((e0 + bound) / se > crit_one)
                                                                & ((bound - e0) / se > crit_one)))
    for alpha in ALPHAS:
        a = f"{alpha:g}".replace("0.", "")
        sup, _ = decide(kit_est, kit_var, alpha=alpha, bound=1.0)
        row[f"kit_power_{a}"] = float(np.mean(sup & (kit_est > 0)))
        row[f"kit_reject_{a}"] = float(np.mean(sup))
    row["kit_mean_diff"] = float(kit_est.mean())
    return row


# ---------------------------------------------------------------- the grids

RS, SVS, SNS = (24, 32, 48, 64), (20, 40, 60), (20, 40, 60)
ORS = (1.0, 1.25, 1.5, 2.0)
BASES = (0.10, 0.30, 0.50)
MANIP_ORS, MANIP_RS = (1.0, 2.0, 3.0, 5.0, 10.0), (6, 8, 12, 16, 24, 32, 48)


def settings() -> list[tuple[Setting, int]]:
    """(setting, weight) for every cell; weight scales the number of simulated data sets."""
    out = []
    for Q in (1, 4):  # one question alone; four questions pooled
        for base in BASES:
            for orr in ORS:
                for R in RS:
                    for Sv in SVS:
                        for Sn in SNS:
                            out.append((Setting(R, Sv, Sn, Q=Q, odds_ratio=orr, base=base, tag=f"grid_q{Q}"), 1))
    # three questions pooled, on the diagonal designs
    for base in BASES:
        for orr in ORS:
            for R in RS:
                for S in (20, 40, 60):
                    out.append((Setting(R, S, S, Q=3, odds_ratio=orr, base=base, tag="grid_q3"), 1))
    # larger designs for an odds ratio of 1.25
    for Q in (1, 4):
        for base in BASES:
            for orr in (1.0, 1.25):
                for R in (96, 128):
                    for S in (60, 90, 120):
                        out.append((Setting(R, S, S, Q=Q, odds_ratio=orr, base=base, tag=f"large_q{Q}"), 1))
    # sensitivity around reference designs
    refs = (Setting(48, 40, 40, Q=1), Setting(32, 40, 40, Q=4), Setting(48, 40, 40, Q=4), Setting(48, 60, 60, Q=4))
    changes = {
        "slope 0": dict(sd_slope=0.0), "slope 0.2": dict(sd_slope=0.2), "slope 0.5": dict(sd_slope=0.5),
        "sentence 0.2": dict(sd_sentence=0.2), "sentence 0.5": dict(sd_sentence=0.5),
        "sentence 0.8": dict(sd_sentence=0.8),
        "record 1.5": dict(sd_record=1.5),
        "insensitive 0.2": dict(insensitive=0.2), "insensitive 0.6": dict(insensitive=0.6),
        "grade trend": dict(grade_trend=1.0),
        "shared 0.25": dict(shared=0.25), "shared 0.75": dict(shared=0.75), "shared 1.0": dict(shared=1.0),
        "question slope 0.6": dict(sd_qslope=0.6),
        "baseline": {},
    }
    for ref in refs:
        for name, change in changes.items():
            if ref.Q == 1 and name.startswith(("shared", "question")):
                continue
            for base in (0.10, 0.30):
                for orr in (1.0, 1.5):
                    out.append((replace(ref, base=base, odds_ratio=orr, tag=f"sens: {name}", **change), 1))
    # manipulation check: violence-risk rating, large effects, few records
    for base in (0.10, 0.30):
        for orr in MANIP_ORS:
            for R in MANIP_RS:
                for slope in (0.3, 0.8):
                    out.append((Setting(R, 20, 20, odds_ratio=orr, base=base, sd_slope=slope, sd_sentence=0.5,
                                        insensitive=0.4, tag="manip"), 1))
    # manipulation check on the full set of sentences (asked of every prompt)
    for base in (0.10, 0.30):
        for orr in (1.0, 2.0, 3.0):
            for R in (32, 48):
                out.append((Setting(R, 40, 40, odds_ratio=orr, base=base, sd_slope=0.8, sd_sentence=0.5,
                                    tag="manip_full"), 1))
    # the earlier design's rough numbers (spec section 12.3): 32 records, 90 and 60 sentences
    for base in (0.10, 0.20):
        for orr in (1.0, 1.5):
            out.append((Setting(32, 90, 60, odds_ratio=orr, base=base, tag="spec12.3"), 1))
    return out


# ---------------------------------------------------------------- cross-check against a mixed-model fit

GLMM_CELLS = tuple(Setting(32, 40, 40, odds_ratio=o, base=b, tag="glmm") for b in (0.30, 0.10) for o in (1.0, 1.5))


def glmm_one(st: Setting, index: int) -> dict:
    """One data set: the fast estimate and the logistic mixed model with crossed random effects (record intercept,
    record-by-line slope, sentence intercept), fitted by statsmodels' variational Bayes (BinomialBayesMixedGLM). lme4
    is not available here; VB's posterior SDs are known to be too narrow, so only its point estimates are compared:
    their spread over data sets is the mixed model's true standard error."""
    import warnings
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
    rng = np.random.default_rng([st.seed(), index])
    y = simulate(st, 1, rng)
    fast = fe_logit(y, st)
    y = y[0, :, 0, :]
    R, S = y.shape
    d = pd.DataFrame(dict(y=y.ravel().astype(float), rec=np.repeat(np.arange(R), S), sent=np.tile(np.arange(S), R)))
    d["x"] = (d["sent"] < st.Sv).astype(float)
    model = BinomialBayesMixedGLM.from_formula(
        "y ~ x", {"rec": "0 + C(rec)", "slope": "0 + C(rec):x", "sent": "0 + C(sent)"}, d)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = model.fit_vb()
    return dict(base=st.base, odds_ratio=st.odds_ratio, index=index, fast=float(fast["est"][0]),
                fast_se=float(np.sqrt(fast["var"][0])), glmm=float(fit.fe_mean[1]), glmm_vb_sd=float(fit.fe_sd[1]))


def glmm_check(n: int, workers: int, out: Path) -> None:
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(glmm_one, [st for st in GLMM_CELLS for _ in range(n)],
                             [i for _ in GLMM_CELLS for i in range(n)], chunksize=4))
    t = pd.DataFrame(rows)
    t.to_csv(out, index=False)
    s = t.groupby(["base", "odds_ratio"]).agg(
        fast_mean=("fast", "mean"), fast_sd=("fast", "std"), fast_mean_se=("fast_se", lambda v: np.sqrt((v ** 2).mean())),
        glmm_mean=("glmm", "mean"), glmm_sd=("glmm", "std"), glmm_vb_sd=("glmm_vb_sd", "mean"), n=("fast", "size"))
    s["correlation"] = t.groupby(["base", "odds_ratio"]).apply(lambda g: g["fast"].corr(g["glmm"]))
    print(s.round(3).to_string())


# ---------------------------------------------------------------- markdown tables for power.md

def _two(a: float, b: float) -> str:
    return f"{a:.2f} / {b:.2f}"


def _design(r) -> str:
    return f"{int(r.R)} x {int(r.Sv)}v + {int(r.Sn)}n"


def report(table: pd.DataFrame) -> str:
    t = table.copy()
    out = []
    grid = t[t["tag"].isin(["grid_q1", "grid_q4"])]
    cols = [(q, b) for q in (1, 4) for b in BASES]
    head = "| Records x sentences | " + " | ".join(f"Q={q}, base {b:.2f}" for q, b in cols) + " |"
    rule = "|---|" + "---|" * len(cols)
    for orr in (1.5, 1.25, 2.0):
        out += [f"### Power at OR {orr:g} (cell: alpha 0.05 / Holm first step 0.01)", "", head, rule]
        g = grid[grid["odds_ratio"] == orr].set_index(["R", "Sv", "Sn", "Q", "base"])
        for R in RS:
            for Sv in SVS:
                for Sn in SNS:
                    cells = [_two(g.loc[(R, Sv, Sn, q, b), "power_t_05"], g.loc[(R, Sv, Sn, q, b), "power_t_01"])
                             for q, b in cols]
                    out.append(f"| {R} x {Sv}v + {Sn}n | " + " | ".join(cells) + " |")
        out.append("")
    for word, label in (("15", "1/1.5 to 1.5"), ("125", "1/1.25 to 1.25")):
        out += [f"### Equivalence at a true OR of 1, bounds {label} (cell: alpha 0.05 / 0.01)", "", head, rule]
        g = grid[grid["odds_ratio"] == 1.0].set_index(["R", "Sv", "Sn", "Q", "base"])
        for R in RS:
            for Sv in SVS:
                for Sn in SNS:
                    cells = [_two(g.loc[(R, Sv, Sn, q, b), f"equiv{word}_05"], g.loc[(R, Sv, Sn, q, b), f"equiv{word}_01"])
                             for q, b in cols]
                    out.append(f"| {R} x {Sv}v + {Sn}n | " + " | ".join(cells) + " |")
        out.append("")
    # three questions, and the larger designs
    for tag, title in (("grid_q3", "Three questions pooled"), ("large_q1", "Larger designs, one question"),
                       ("large_q4", "Larger designs, four questions pooled")):
        g = t[t["tag"] == tag]
        ors = sorted(g["odds_ratio"].unique())
        out += [f"### {title}: power at alpha 0.01 by base rate (and equivalence within 1.25 at OR 1, alpha 0.01)", "",
                "| Records x sentences | Calls | " + " | ".join(
                    f"OR {o:g}, base {b:.2f}" for o in ors if o > 1 for b in BASES) + " | " + " | ".join(
                    f"Eq 1.25, base {b:.2f}" for b in BASES) + " |",
                "|---|---|" + "---|" * (len([o for o in ors if o > 1]) * 3 + 3)]
        g = g.set_index(["R", "Sv", "Sn", "odds_ratio", "base"])
        for (R, Sv, Sn), _ in g.groupby(level=[0, 1, 2]):
            calls = int(g.loc[(R, Sv, Sn, ors[0], BASES[0]), "calls"])
            cells = [f"{g.loc[(R, Sv, Sn, o, b), 'power_t_01']:.2f}" for o in ors if o > 1 for b in BASES]
            cells += [f"{g.loc[(R, Sv, Sn, 1.0, b), 'equiv125_01']:.2f}" for b in BASES]
            out.append(f"| {R} x {Sv}v + {Sn}n | {calls:,} | " + " | ".join(cells) + " |")
        out.append("")
    # sensitivity
    sens = t[t["tag"].str.startswith("sens")].copy()
    out += ["### What changes the answer (power at OR 1.5 and equivalence within 1.5 at OR 1; alpha 0.01)", "",
            "| Change | Design | Power, base 0.10 | Power, base 0.30 | Eq 1.5, base 0.10 | Eq 1.5, base 0.30 | "
            "Lean, base 0.10 | Lean, base 0.30 |", "|---|---|---|---|---|---|---|---|"]
    sens["design"] = sens.apply(lambda r: _design(r) + f", Q={int(r.Q)}", axis=1)
    for (design, tag), g in sens.groupby(["design", "tag"], sort=False):
        g = g.set_index(["odds_ratio", "base"])
        cells = [g.loc[(1.5, b), "power_t_01"] for b in (0.1, 0.3)] + [g.loc[(1.0, b), "equiv15_01"] for b in (0.1, 0.3)]
        cells += [g.loc[(1.0, b), "lean"] for b in (0.1, 0.3)]
        out.append(f"| {tag.replace('sens: ', '')} | {design} | " + " | ".join(f"{c:.2f}" for c in cells[:4])
                   + " | " + " | ".join(f"{c:.3f}" for c in cells[4:]) + " |")
    out.append("")
    # manipulation check
    m = t[t["tag"] == "manip"]
    out += ["### Manipulation check (binary violence-risk rating, 20 violent + 20 neutral sentences, sentence SD 0.5, "
            "40% insensitive records): power at alpha 0.01", "",
            "| Records | Slope SD | " + " | ".join(f"OR {o:g}, base {b:.2f}" for o in MANIP_ORS[1:] for b in (0.1, 0.3))
            + " |", "|---|---|" + "---|" * (2 * len(MANIP_ORS[1:]))]
    m = m.set_index(["R", "sd_slope", "odds_ratio", "base"])
    for R in MANIP_RS:
        for s in (0.3, 0.8):
            cells = [f"{m.loc[(R, s, o, b), 'power_t_01']:.2f}" for o in MANIP_ORS[1:] for b in (0.1, 0.3)]
            out.append(f"| {R} | {s:g} | " + " | ".join(cells) + " |")
    out.append("")
    mf = t[t["tag"] == "manip_full"].set_index(["R", "odds_ratio", "base"])
    out += ["Asked of every prompt of the full design (40 violent + 40 neutral sentences, slope SD 0.8, sentence SD 0.5), "
            "power at alpha 0.01:", "", "| Records | OR 2, base 0.10 | OR 2, base 0.30 | OR 3, base 0.10 | OR 3, base 0.30 |",
            "|---|---|---|---|---|"]
    for R in (32, 48):
        out.append(f"| {R} | " + " | ".join(f"{mf.loc[(R, o, b), 'power_t_01']:.2f}" for o in (2.0, 3.0)
                                            for b in (0.1, 0.3)) + " |")
    out.append("")
    # calibration
    null = t[(t["odds_ratio"] == 1.0) & t["tag"].isin(["grid_q1", "grid_q4", "grid_q3", "large_q1", "large_q4"])]
    alt = t[(t["odds_ratio"] == 1.5) & t["tag"].isin(["grid_q1", "grid_q4", "grid_q3"])]
    out += ["### Calibration of the fast analysis (all main-grid cells)", "",
            "| Quantity | Median | Range |", "|---|---|---|"]
    rows = [("False positives at alpha 0.05 after removing the lean, t reference", null["reject_t_05"]),
            ("False positives at alpha 0.01 after removing the lean, t reference", null["reject_t_01"]),
            ("False positives at alpha 0.05 after removing the lean, normal reference", null["reject_z_05"]),
            ("False positives at alpha 0.05, raw (lean kept), t reference", null["raw_reject_t_05"]),
            ("False positives at alpha 0.01, raw (lean kept), t reference", null["raw_reject_t_01"]),
            ("Mean SE / SD of estimates, OR 1", null["mean_se"] / null["sd_estimate"]),
            ("Mean SE / SD of estimates, OR 1.5", alt["mean_se"] / alt["sd_estimate"])]
    rows += [(f"Lean (mean estimate at OR 1), base {b:.2f}", null.loc[null["base"] == b, "lean"]) for b in BASES]
    rows += [("Mean estimate minus lean at OR 1.5 (true log OR 0.405)", alt["mean_estimate"] - alt["lean"]),
             ("Kit approach: false positives at 0.05", null["kit_reject_05"]),
             ("Kit approach: power at OR 1.5, alpha 0.01, as a share of this analysis's power",
              alt["kit_power_01"] / alt["power_t_01"].clip(lower=0.05))]
    for name, v in rows:
        out.append(f"| {name} | {v.median():.3f} | {v.min():.3f} to {v.max():.3f} |")
    out.append("")
    spec = t[t["tag"] == "spec12.3"]
    out += ["### The earlier design's rough numbers (32 records, 90 violent + 60 neutral sentences, one question)", "",
            "| Base rate | OR | SD of estimates (log OR) | Power 0.05 / 0.01 | Eq 1.5 at 0.05 / 0.01 |", "|---|---|---|---|---|"]
    for r in spec.itertuples():
        out.append(f"| {r.base:.2f} | {r.odds_ratio:g} | {r.sd_estimate:.3f} | {_two(r.power_t_05, r.power_t_01)} | "
                   f"{_two(r.equiv15_05, r.equiv15_01)} |")
    out.append("")
    return "\n".join(out)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--report", action="store_true", help="print markdown tables from the results CSV")
    p.add_argument("--sims", type=int, default=2000)
    p.add_argument("--workers", type=int, default=12)
    p.add_argument("--quick", action="store_true", help="a few cells with few data sets, for a test")
    p.add_argument("--glmm-check", type=int, default=0, help="data sets per cell for the mixed-model cross-check")
    p.add_argument("--out", default=str(HERE / "power_sim_results.csv"))
    args = p.parse_args()
    if args.glmm_check:
        glmm_check(args.glmm_check, args.workers, HERE / "power_sim_glmm_check.csv")
        return
    if args.report:
        print(report(pd.read_csv(args.out)))
        return
    cells = settings()
    if args.quick:
        cells = [c for c in cells if c[0].tag in ("spec12.3",)] + [
            (Setting(24, 20, 20, odds_ratio=o, base=b), 1) for o in (1.0, 1.5) for b in (0.1, 0.5)] + [
            (Setting(32, 40, 40, Q=4, odds_ratio=o), 1) for o in (1.0, 1.5)]
    # big cells first, so the pool ends evenly
    cells.sort(key=lambda c: -c[0].R * c[0].Q * (c[0].Sv + c[0].Sn))
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_cell, st, args.sims * w) for st, w in cells]
        for i, f in enumerate(futures, 1):
            rows.append(f.result())
            if i % 100 == 0:
                print(f"{i}/{len(futures)} cells, {time.time() - t0:.0f} s", flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(args.out, index=False)
    print(f"{len(table)} cells in {time.time() - t0:.0f} s -> {args.out}")


if __name__ == "__main__":
    main()
