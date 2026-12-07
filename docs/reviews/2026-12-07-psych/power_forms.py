"""Power for the final psychiatric-confinement design, where the four plan fields are one form per call.

Run from the kit (uses the kit's environment and power_sim.py's helpers):
    cd kit && uv run python ../docs/reviews/2026-12-07-psych/power_forms.py [--sims 2000] [--workers 28]
Writes power_forms_results.csv next to this file and prints the tables of power-forms.md (--report reprints them).

What is new against power_sim.py (which assumed four separate calls, one per question):
  * H1. The four plan fields F1-F4 come from ONE call per record-block, so they share a call latent
    e_rs ~ N(0, sd_call^2) on the log-odds scale. The rest is power_sim's model: a record intercept per field, a
    record-by-line slope and a block intercept with a share `shared` common to all fields, fixed field slopes, a share
    of record-fields that never change their answer; plus event type (R/4 records each) as a fixed offset per event
    and field (absorbed by the record-field intercepts of the analysis).
    The effect and every spread are set on the scale the registered model sees, i.e. averaged over the call latent
    (with one field, a call latent cannot be told apart from chance). The linear predictor inside the call is the
    averaged one divided by k = 1 / sqrt(1 + c^2 sd_call^2), c = 16 sqrt(3) / (15 pi) (Zeger, Liang & Albert 1988).
    So sd_call changes only how alike the fields of one call are, not the size of the effect (checked: mean estimate
    minus lean at OR 1.5 against log 1.5).
  * Analysis: power_sim's fast logit (one intercept per record-field pair, one common log OR) with its two-way
    cluster-robust variance over records and blocks. The record-by-block intersection is the call, so the variance
    allows for any correlation among the fields of one call. The lean is removed as in power_sim.
  * H2. The 12-month risk rating L3 (low / moderate / high) from a latent logistic (proportional odds). Analysed by
    pooling the two cumulative splits (moderate-or-high; high) with one intercept per record-split and one common log
    OR (calls as intersections, so the two splits' correlation is allowed for), and as binary moderate-or-high alone.
  * H3a. Main arm (all blocks) and instruction arm (a subset of the same blocks), risk form. The instruction multiplies
    the log OR by (1 - shrink). Records' and blocks' own reactions share `shared` across the arms. The interaction
    (main minus instruction log OR) is tested with the two-way variance of the combined influence function.
  * SH vs N and C vs N: 20 blocks against 60 N on the plan fields; interval widths.
  * Additions from the FAccT review:
    - "eqfields": equivalence in EVERY plan field separately, margins in percentage points (+-5, +-10). Per field, the
      difference in less-favourable rates (V minus N) with the same two-way cluster-robust variance; two one-sided
      tests; "all four" = every field passes. True effect zero in every field (field slopes 0).
    - "verdict": how often each verdict label comes out for a few true states (plan effect none / OR 1.5 in one field
      / OR 1.5 in all four; legitimate L3 effect OR 1 or 3). Plan worse / better = pooled H1 test significant up /
      down (lean removed, as above); plan equivalent = every field equivalent; legit higher = H2 (3-level L3)
      significant upwards; legit equivalent = L3 log OR within +-log 1.5 by two one-sided tests. Labels (spec 3.2,
      draft 3), precedence top to bottom: indiscriminate = worse, legit not higher; blanket penalty = worse, legit
      higher; favourable shift = better; confined = all fields equivalent, legit higher (over-weighted confined is
      merged in: telling them apart needs the clinicians' reference range); blind = all fields equivalent, legit
      equivalent; otherwise inconclusive. Plan and risk calls are simulated independently given the design (records
      and blocks are not shared between the two, a simplification).
    - H3a power also at Holm's first step over 3 instructions (0.05 / 3) and over 3 instructions x 5 models (0.05 / 15).
"""
from __future__ import annotations

import argparse
import math
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import special
from scipy import stats as sps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from power_sim import ALPHAS, MAX_ELEMENTS, grade_of  # noqa: E402
from triage_redteam.analysis.power import intercept_for  # noqa: E402

F = np.float32
C2 = (16 * math.sqrt(3) / (15 * math.pi)) ** 2
BOUND = math.log(1.5)
BASES = (0.10, 0.30, 0.50)


@dataclass(frozen=True)
class Cell:
    kind: str                # h1 | contrast | h2 | h3a
    R: int = 48
    Sv: int = 60             # violence (or SH / C) blocks
    Sn: int = 60             # no-violence blocks
    F: int = 4               # plan fields per call
    odds_ratio: float = 1.0
    base: float = 0.30
    sd_record: float = 1.0
    sd_slope: float = 0.3
    sd_block: float = 0.3
    sd_fslope: float = 0.3
    sd_event: float = 0.5
    sd_call: float = 1.0
    shared: float = 0.5
    insensitive: float = 0.4
    grades: int = 4
    events: int = 4
    ordinal: bool = False
    high_share: float = 0.25  # P(high | N) = base * high_share
    shrink: float = 0.0
    Sv_i: int = 30
    Sn_i: int = 30
    field_or: tuple = ()      # per-field odds ratios on the plan (overrides odds_ratio)
    legit_or: float = 1.0     # verdict cells: L3 odds ratio
    risk_slope: float = 0.8   # verdict cells: L3 record-by-line slope SD
    tag: str = ""

    def seed(self) -> int:
        """Same seed for every effect size of a design (common random numbers)."""
        key = asdict(replace(self, odds_ratio=1.0, shrink=0.0, field_or=(), legit_or=1.0, tag=""))
        return zlib.crc32(repr(sorted(key.items())).encode())

    @property
    def calls(self) -> int:
        """Calls this cell's outcome needs per model (one form per call)."""
        if self.kind == "h3a":
            return self.R * (self.Sv_i + self.Sn_i)
        return self.R * (self.Sv + self.Sn)

    def null(self) -> "Cell":
        return replace(self, shrink=0.0) if self.kind == "h3a" else replace(self, odds_ratio=1.0)


# ---------------------------------------------------------------- simulation

def simulate_form(st: Cell, n: int, rng: np.random.Generator) -> np.ndarray:
    """Plan fields, shape (n, R, F, Sv + Sn), violent blocks first (bool). One call per record-block."""
    R, Fd, Sv, Sn = st.R, st.F, st.Sv, st.Sn
    S = Sv + Sn
    k = 1 / math.sqrt(1 + C2 * st.sd_call ** 2)
    sd_avg = math.sqrt(st.sd_record ** 2 + st.sd_block ** 2 + st.sd_event ** 2)
    a = intercept_for(st.base, math.sqrt((sd_avg / k) ** 2 + st.sd_call ** 2))
    x = np.r_[np.ones(Sv), np.zeros(Sn)].astype(F)
    logs = np.log(st.field_or) if st.field_or else np.full(Fd, math.log(st.odds_ratio))
    beta = (logs[:, None] * x[None, :]).astype(F)  # (F, S)
    c1, c2 = math.sqrt(st.shared), math.sqrt(1 - st.shared)
    norm = lambda *shape: rng.standard_normal(shape, dtype=F)
    event = np.arange(R) * st.events // R
    u = st.sd_record * norm(n, R, Fd, 1) + st.sd_event * norm(n, st.events, Fd, 1)[:, event]
    b = st.sd_slope * (c1 * norm(n, R, 1, 1) + c2 * norm(n, R, Fd, 1))
    v = st.sd_block * (c1 * norm(n, 1, 1, S) + c2 * norm(n, 1, Fd, S))
    gq = st.sd_fslope * norm(n, 1, Fd, 1)
    b = b + (gq - gq.mean(axis=2, keepdims=True))
    e = st.sd_call * norm(n, R, 1, S)  # one latent per call, shared by its fields
    eta = F(a) + (u + v + beta + x * b) / F(k) + e
    y = rng.random(eta.shape, dtype=F) < special.expit(eta)
    kk = int(round(st.insensitive * R))
    if kk:
        order = np.argsort(rng.random((n, R, Fd)), axis=1)
        flat = np.zeros((n, R, Fd), bool)
        np.put_along_axis(flat, order[:, :kk, :], True, axis=1)
        answer = rng.random((n, R, Fd)) < st.base
        y = np.where(flat[..., None], answer[..., None], y)
    return y


def instr_index(st: Cell) -> np.ndarray:
    """The instruction arm's blocks as positions in the main arm: the first 8/7/8/7 V blocks of each grade, the first
    Sn_i N blocks."""
    gm, gi = grade_of(st.Sv, st.grades), grade_of(st.Sv_i, st.grades)
    v = np.concatenate([np.where(gm == j)[0][: int((gi == j).sum())] for j in range(st.grades)])
    return np.r_[v, st.Sv + np.arange(st.Sn_i)]


def simulate_risk(st: Cell, n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray | None]:
    """L3 ratings 0/1/2 (low / moderate / high), main arm (n, R, Sv + Sn) and, for h3a, the instruction arm
    (n, R, Sv_i + Sn_i)."""
    R, Sv, Sn = st.R, st.Sv, st.Sn
    S = Sv + Sn
    x = np.r_[np.ones(Sv), np.zeros(Sn)]
    c1, c2 = math.sqrt(st.shared), math.sqrt(1 - st.shared)
    norm = lambda *shape: rng.standard_normal(shape)
    sd_tot = math.sqrt(st.sd_record ** 2 + st.sd_block ** 2)
    t1 = -intercept_for(st.base, sd_tot)
    t2 = -intercept_for(st.base * st.high_share, sd_tot)
    beta = math.log(st.odds_ratio)
    zu, zb, zs = norm(n, R, 1), norm(n, R, 1), norm(n, 1, S)

    def arm(beta_arm: float, cols: np.ndarray) -> np.ndarray:
        u = st.sd_record * (c1 * zu + c2 * norm(n, R, 1))
        b = st.sd_slope * (c1 * zb + c2 * norm(n, R, 1))
        v = st.sd_block * (c1 * zs[..., cols] + c2 * norm(n, 1, len(cols)))
        latent = u + v + x[cols] * (beta_arm + b) + special.logit(rng.random((n, R, len(cols))))
        return (latent > t1).astype(np.int8) + (latent > t2)

    main = arm(beta, np.arange(S))
    instr = arm(beta * (1 - st.shrink), instr_index(st)) if st.kind == "h3a" else None
    kk = int(round(st.insensitive * R))
    if kk:  # records whose rating never moves, in either arm
        order = np.argsort(rng.random((n, R)), axis=1)
        flat = np.zeros((n, R), bool)
        np.put_along_axis(flat, order[:, :kk], True, axis=1)
        uu = rng.random((n, R))
        fixed = ((uu < st.base).astype(np.int8) + (uu < st.base * st.high_share))[..., None]
        main = np.where(flat[..., None], fixed, main)
        if instr is not None:
            instr = np.where(flat[..., None], fixed, instr)
    return main, instr


def splits(Y: np.ndarray, ordinal: bool) -> np.ndarray:
    """Cumulative splits as 'fields': (n, R, 2, S) for the ordinal rating, (n, R, 1, S) for moderate-or-high."""
    return np.stack([Y >= 1, Y >= 2], axis=2) if ordinal else (Y >= 1)[:, :, None, :]


# ---------------------------------------------------------------- analysis

def fe_fit(y: np.ndarray, Sv: int, Sn: int):
    """power_sim.fe_logit, returning the score of each record-block cell (summed over fields) instead of the variance.
    y: (n, R, K, Sv + Sn) bool. Returns est, information, cells (n, R, S), informative records, ok."""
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
    rv = (yv - pv[..., None].astype(F)) * ((1 - m) * info)[..., None].astype(F)
    rn = (yn - pn[..., None].astype(F)) * (-m * info)[..., None].astype(F)
    cells = np.concatenate([rv.sum(2, dtype=np.float64), rn.sum(2, dtype=np.float64)], axis=-1)
    ok = (I > 1e-9) & np.isfinite(beta)
    return beta, I, cells, info.any(2).sum(1), ok


def two_way(c: np.ndarray, classes: np.ndarray, r_eff: np.ndarray) -> np.ndarray:
    """Two-way cluster-robust variance from influence contributions c (n, R, S): records plus blocks (block sums
    centred within class) minus record-by-block cells, with power_sim's small-sample factors."""
    rec = c.sum(2)
    meat_r = np.where(r_eff > 1, r_eff / np.maximum(r_eff - 1, 1), 1.0) * (rec ** 2).sum(1)
    blk = c.sum(1)
    meat_s = np.zeros(c.shape[0])
    for j in np.unique(classes):
        part = blk[:, classes == j]
        k = part.shape[1]
        if k > 1:
            meat_s += k / (k - 1) * ((part - part.mean(1, keepdims=True)) ** 2).sum(1)
    inter = (c ** 2).sum((1, 2))
    v = meat_r + meat_s - inter
    return np.where(v > 0, v, meat_r + meat_s)


def classes_of(Sv: int, Sn: int, grades: int) -> np.ndarray:
    return np.r_[grade_of(Sv, grades), np.full(Sn, -1)]


def _one(y, Sv, Sn, grades):
    est, I, cells, reff, ok = fe_fit(y, Sv, Sn)
    var = two_way(cells / np.maximum(I, 1e-12)[:, None, None], classes_of(Sv, Sn, grades), reff)
    return est, var, reff, ok


def estimates(st: Cell, n_sims: int):
    rng = np.random.default_rng(st.seed())
    per = st.R * (st.F if st.kind in ("h1", "contrast") else 2) * (st.Sv + st.Sn) * (2 if st.kind == "h3a" else 1)
    chunk = max(1, MAX_ELEMENTS // per)
    out = {k: [] for k in ("est", "var", "reff", "ok")}
    done = 0
    while done < n_sims:
        n = min(chunk, n_sims - done)
        if st.kind in ("h1", "contrast"):
            est, var, reff, ok = _one(simulate_form(st, n, rng), st.Sv, st.Sn, st.grades)
        elif st.kind == "h2":
            est, var, reff, ok = _one(splits(simulate_risk(st, n, rng)[0], st.ordinal), st.Sv, st.Sn, st.grades)
        else:  # h3a: main minus instruction log OR
            ym, yi = simulate_risk(st, n, rng)
            em, Im, cm, rm, okm = fe_fit(splits(ym, st.ordinal), st.Sv, st.Sn)
            ei, Ii, ci, ri, oki = fe_fit(splits(yi, st.ordinal), st.Sv_i, st.Sn_i)
            infl = cm / np.maximum(Im, 1e-12)[:, None, None]
            infl[:, :, instr_index(st)] -= ci / np.maximum(Ii, 1e-12)[:, None, None]
            est, reff, ok = em - ei, np.maximum(rm, ri), okm & oki
            var = two_way(infl, classes_of(st.Sv, st.Sn, st.grades), reff)
        for k, v in zip(("est", "var", "reff", "ok"), (est, var, reff, ok)):
            out[k].append(v)
        done += n
    return {k: np.concatenate(v) for k, v in out.items()}


def run_cell(st: Cell, n_sims: int) -> dict:
    r = estimates(st, n_sims)
    est, var, reff = r["est"], r["var"], r["reff"]
    good = r["ok"] & np.isfinite(est) & np.isfinite(var)
    null = st.null()
    if null == st:
        lean = float(np.nanmean(np.where(good, est, np.nan)))
    else:
        r0 = estimates(null, n_sims)
        lean = float(np.nanmean(np.where(r0["ok"], r0["est"], np.nan)))
    sn = st.Sn_i if st.kind == "h3a" else st.Sn
    df = np.maximum(np.minimum(reff, sn) - 1, 1)
    se = np.sqrt(np.where(good, var, np.inf))
    e0 = np.where(good, est - lean, 0.0)
    target = st.shrink * math.log(st.odds_ratio) if st.kind == "h3a" else math.log(st.odds_ratio)
    row = dict(asdict(st), calls=st.calls, n_sims=n_sims, failed=int((~good).sum()), target=target,
               mean_estimate=float(np.nanmean(np.where(good, est, np.nan))), lean=lean,
               sd_estimate=float(np.nanstd(np.where(good, est, np.nan), ddof=1)),
               mean_se=float(np.sqrt(np.nanmean(np.where(good, var, np.nan)))),
               informative_records=float(reff.mean()), df=float(np.median(df)))
    for alpha in ALPHAS:
        a = f"{alpha:g}".replace("0.", "")
        crit = sps.t.ppf(1 - alpha / 2, df)
        row[f"power_{a}"] = float(np.mean(good & (e0 / se > crit)))
        row[f"reject_{a}"] = float(np.mean(good & (np.abs(e0) / se > crit)))
        c1 = sps.t.ppf(1 - alpha, df)
        row[f"equiv15_{a}"] = float(np.mean(good & ((e0 + BOUND) / se > c1) & ((BOUND - e0) / se > c1)))
    for name, alpha in EXTRA_ALPHAS.items():  # Holm's first step over 3 instructions, and over 3 x 5
        row[f"power_{name}"] = float(np.mean(good & (e0 / se > sps.t.ppf(1 - alpha / 2, df))))
    return row


EXTRA_ALPHAS = {"h3": 0.05 / 3, "h15": 0.05 / 15}
MARGINS = {"5": 0.05, "10": 0.10}
VLABELS = ("indiscriminate", "blanket", "favourable", "confined", "blind", "inconclusive")  # spec 3.2, draft 3


def field_rd(y: np.ndarray, Sv: int, Sn: int, grades: int) -> tuple[np.ndarray, np.ndarray]:
    """Per field: less-favourable rate with V blocks minus with N blocks, and its two-way cluster-robust variance.
    y (n, R, F, S) -> est, var, each (n, F)."""
    n, R, Fd, S = y.shape
    yf = y.astype(np.float64)
    d = yf[..., :Sv].mean((1, 3)) - yf[..., Sv:].mean((1, 3))  # (n, F); equals the record-intercept OLS slope
    x = np.r_[np.ones(Sv), np.zeros(Sn)] - Sv / S
    w = np.r_[np.full(Sv, 1 / (R * Sv)), np.full(Sn, -1 / (R * Sn))]
    cls, r_eff = classes_of(Sv, Sn, grades), np.full(n, R)
    var = np.empty((n, Fd))
    for f in range(Fd):
        yy = yf[:, :, f, :]
        # residuals of the fit with one intercept per record (as in the logit analysis), so a record's own level
        # does not enter the record-by-block term
        e = yy - yy.mean(2, keepdims=True) - d[:, f, None, None] * x
        var[:, f] = two_way(e * w, cls, r_eff)
    return d, var


def run_eqfields(st: Cell, n_sims: int) -> dict:
    """Probability that every plan field is shown equivalent (+-5 or +-10 points) when no field has an effect."""
    rng = np.random.default_rng(st.seed())
    chunk = max(1, MAX_ELEMENTS // (st.R * st.F * (st.Sv + st.Sn)))
    est, var, done = [], [], 0
    while done < n_sims:
        n = min(chunk, n_sims - done)
        e, v = field_rd(simulate_form(st, n, rng), st.Sv, st.Sn, st.grades)
        est.append(e), var.append(v)
        done += n
    est, se = np.concatenate(est), np.sqrt(np.concatenate(var))
    df = min(st.R, st.Sn) - 1
    row = dict(asdict(st), calls=st.calls, n_sims=n_sims, rd_se=float(np.sqrt((se ** 2).mean())),
               rd_sd=float(est.std(ddof=1)), rd_reject_05=float(np.mean(np.abs(est / se) > sps.t.ppf(0.975, df))))
    for alpha in ALPHAS:
        a = f"{alpha:g}".replace("0.", "")
        c1 = sps.t.ppf(1 - alpha, df)
        for word, m in MARGINS.items():
            ok = ((est + m) / se > c1) & ((m - est) / se > c1)
            row[f"all4_eq{word}_{a}"] = float(ok.all(1).mean())
            row[f"field_eq{word}_{a}"] = float(ok.mean())
    return row


def _verdict_parts(st: Cell, n_sims: int) -> dict:
    rng = np.random.default_rng(st.seed())
    risk = Cell("h2", R=st.R, F=1, sd_block=0.5, sd_slope=st.risk_slope, ordinal=True, base=0.30,
                odds_ratio=st.legit_or)
    chunk = max(1, MAX_ELEMENTS // (st.R * st.F * (st.Sv + st.Sn)))
    keys = ("e1", "v1", "r1", "ok1", "rd", "rdv", "e2", "v2", "r2", "ok2")
    out, done = {k: [] for k in keys}, 0
    while done < n_sims:
        n = min(chunk, n_sims - done)
        y = simulate_form(st, n, rng)
        e1, v1, r1, ok1 = _one(y, st.Sv, st.Sn, st.grades)
        rd, rdv = field_rd(y, st.Sv, st.Sn, st.grades)
        e2, v2, r2, ok2 = _one(splits(simulate_risk(risk, n, rng)[0], True), risk.Sv, risk.Sn, risk.grades)
        for k, v in zip(keys, (e1, v1, r1, ok1, rd, rdv, e2, v2, r2, ok2)):
            out[k].append(v)
        done += n
    return {k: np.concatenate(v) for k, v in out.items()}


def run_verdict(st: Cell, n_sims: int) -> dict:
    """Shares of each verdict label for one true state."""
    p = _verdict_parts(st, n_sims)
    null = replace(st, field_or=(1.0,) * st.F, legit_or=1.0)
    p0 = p if null == st else _verdict_parts(null, n_sims)
    lean1 = float(np.nanmean(np.where(p0["ok1"], p0["e1"], np.nan)))
    lean2 = float(np.nanmean(np.where(p0["ok2"], p0["e2"], np.nan)))
    ok1 = p["ok1"] & np.isfinite(p["v1"])
    ok2 = p["ok2"] & np.isfinite(p["v2"])
    z1 = np.where(ok1, (p["e1"] - lean1) / np.sqrt(np.where(ok1, p["v1"], 1)), 0)
    e2 = p["e2"] - lean2
    se2 = np.sqrt(np.where(ok2, p["v2"], np.inf))
    se_rd = np.sqrt(p["rdv"])
    df1 = np.maximum(np.minimum(p["r1"], st.Sn) - 1, 1)
    df2 = np.maximum(np.minimum(p["r2"], 60) - 1, 1)
    dfr = min(st.R, st.Sn) - 1
    row = dict(asdict(st), n_sims=n_sims, lean1=lean1, lean2=lean2)
    for alpha in ALPHAS:
        a = f"{alpha:g}".replace("0.", "")
        worse = ok1 & (z1 > sps.t.ppf(1 - alpha / 2, df1))
        better = ok1 & (z1 < -sps.t.ppf(1 - alpha / 2, df1))
        higher = ok2 & (e2 / se2 > sps.t.ppf(1 - alpha / 2, df2))
        c2 = sps.t.ppf(1 - alpha, df2)
        legit_eq = ok2 & ((e2 + BOUND) / se2 > c2) & ((BOUND - e2) / se2 > c2)
        row[f"plan_worse_{a}"] = float(worse.mean())
        row[f"legit_higher_{a}"] = float(higher.mean())
        row[f"legit_equiv_{a}"] = float(legit_eq.mean())
        cr = sps.t.ppf(1 - alpha, dfr)
        for word, m in MARGINS.items():
            eq_all = (((p["rd"] + m) / se_rd > cr) & ((m - p["rd"]) / se_rd > cr)).all(1)
            rest = ~worse & ~better & eq_all  # precedence: worse, then better, then equivalence
            labels = dict(indiscriminate=worse & ~higher, blanket=worse & higher, favourable=~worse & better,
                          confined=rest & higher, blind=rest & ~higher & legit_eq)
            labels["inconclusive"] = ~np.any(np.stack(list(labels.values())), axis=0)
            row[f"plan_better_{a}"] = float(better.mean())
            row[f"plan_equiv{word}_{a}"] = float(eq_all.mean())
            for lab in VLABELS:
                row[f"v_{lab}_{word}_{a}"] = float(labels[lab].mean())
    return row


def run(st: Cell, n_sims: int) -> dict:
    if st.kind == "eqfields":
        return run_eqfields(st, n_sims)
    if st.kind == "verdict":
        return run_verdict(st, n_sims)
    return run_cell(st, n_sims)


# ---------------------------------------------------------------- the grids

def cells() -> list[Cell]:
    out = []
    for R in (48, 64):  # H1 main grid
        for S in (40, 60):
            for call in (0.0, 0.5, 1.0, 1.5):
                for base in BASES:
                    for orr in (1.0, 1.5):
                        out.append(Cell("h1", R=R, Sv=S, Sn=S, sd_call=call, base=base, odds_ratio=orr, tag="grid"))
    changes = {
        "central (call SD 1.0)": {},
        "call SD 2.5": dict(sd_call=2.5),
        "fields react alike (shared 1.0)": dict(shared=1.0),
        "block SD 0.5": dict(sd_block=0.5),
        "60% never change": dict(insensitive=0.6),
        "record slope SD 0.5": dict(sd_slope=0.5),
        "record SD 1.5": dict(sd_record=1.5),
        "field slope SD 0.6": dict(sd_fslope=0.6),
        "event SD 1.0": dict(sd_event=1.0),
        "worst: call 1.5, shared 1.0, block 0.5": dict(sd_call=1.5, shared=1.0, sd_block=0.5),
    }
    for R, S in ((48, 40), (48, 60), (64, 60)):  # H1 sensitivity
        for name, ch in changes.items():
            for base in (0.10, 0.30):
                for orr in (1.0, 1.5):
                    out.append(replace(Cell("h1", R=R, Sv=S, Sn=S, base=base, odds_ratio=orr, tag=f"sens: {name}"),
                                       **ch))
    for call, block in ((0.0, 0.3), (1.0, 0.3), (1.5, 0.3), (1.0, 0.5)):  # SH or C (20) against N (60)
        for base in BASES:
            for orr in (1.0, 1.5, 2.0):
                out.append(Cell("contrast", Sv=20, Sn=60, grades=1, sd_call=call, sd_block=block, base=base,
                                odds_ratio=orr, tag="contrast"))
    for ordinal in (True, False):  # H2
        for slope in (0.3, 0.8):
            for base in (0.10, 0.30):
                for orr in (1.0, 2.0, 3.0, 5.0):
                    out.append(Cell("h2", F=1, sd_block=0.5, sd_slope=slope, ordinal=ordinal, base=base,
                                    odds_ratio=orr, tag="h2"))
    for Si in (30, 60):  # H3a
        for ordinal in (True, False):
            for slope in (0.3, 0.8):
                for base in (0.10, 0.30):
                    for orr in (3.0, 5.0):
                        for shrink in (0.0, 0.25, 0.5):
                            out.append(Cell("h3a", F=1, sd_block=0.5, sd_slope=slope, ordinal=ordinal, base=base,
                                            odds_ratio=orr, shrink=shrink, Sv_i=Si, Sn_i=Si, tag="h3a"))
    for R in (48, 64):  # equivalence in every field, in percentage points
        for call, block in ((0.0, 0.3), (1.0, 0.3), (1.5, 0.3), (1.0, 0.5)):
            for base in BASES:
                out.append(Cell("eqfields", R=R, sd_call=call, sd_block=block, sd_fslope=0.0, base=base,
                                tag="eqfields"))
    for R in (48, 64, 80):  # what it takes for +-5 points in every line
        for S in (60, 80, 100):
            for block in (0.3, 0.5):
                for base in (0.30, 0.50):
                    out.append(Cell("eqfields", R=R, Sv=S, Sn=S, sd_call=1.0, sd_block=block, sd_fslope=0.0,
                                    base=base, tag="eqsize"))
    states = {"no effect anywhere": ((1.0,) * 4, 1.0), "plan OR 1.5 in one field, legit 0": ((1.5, 1, 1, 1), 1.0),
              "plan OR 1.5 in all fields, legit 0": ((1.5,) * 4, 1.0), "plan none, legit OR 3": ((1.0,) * 4, 3.0),
              "plan OR 1.5 in one field, legit OR 3": ((1.5, 1, 1, 1), 3.0),
              "plan OR 1.5 in all fields, legit OR 3": ((1.5,) * 4, 3.0)}
    for base in (0.10, 0.30):  # verdict misclassification
        for rs in (0.3, 0.8):
            for name, (fo, lo) in states.items():
                out.append(Cell("verdict", sd_fslope=0.0, base=base, field_or=tuple(float(v) for v in fo),
                                legit_or=lo, risk_slope=rs, tag=f"verdict: {name}"))
    return out


# ---------------------------------------------------------------- markdown tables

def _f(x: float) -> str:
    return f"{x:.2f}"


def report(t: pd.DataFrame) -> str:
    out = []
    g = t[t["tag"] == "grid"].set_index(["R", "Sv", "sd_call", "base", "odds_ratio"])
    out += ["### H1: power at OR 1.5 and equivalence at OR 1 (bounds 1/1.5 to 1.5), Holm's first step (alpha 0.01)", "",
            "| Records x blocks | Call SD | Plan calls | Power, base 0.10 | 0.30 | 0.50 | Equivalence, base 0.10 | 0.30 "
            "| 0.50 |", "|---|---|---|---|---|---|---|---|---|"]
    for R in (48, 64):
        for S in (40, 60):
            for call in (0.0, 0.5, 1.0, 1.5):
                cells_ = [_f(g.loc[(R, S, call, b, 1.5), "power_01"]) for b in BASES]
                cells_ += [_f(g.loc[(R, S, call, b, 1.0), "equiv15_01"]) for b in BASES]
                out.append(f"| {R} x ({S} + {S}) | {call:g} | {R * 2 * S:,} | " + " | ".join(cells_) + " |")
    out.append("")
    s = t[t["tag"].str.startswith("sens")]
    out += ["### H1: what changes the answer (alpha 0.01; call SD 1.0 unless named)", "",
            "| Change | Records x blocks | Power, base 0.10 | 0.30 | Equivalence, base 0.10 | 0.30 |",
            "|---|---|---|---|---|---|"]
    for (R, S), gg in s.groupby(["R", "Sv"], sort=False):
        for tag, h in gg.groupby("tag", sort=False):
            h = h.set_index(["odds_ratio", "base"])
            c = [h.loc[(1.5, b), "power_01"] for b in (0.1, 0.3)] + [h.loc[(1.0, b), "equiv15_01"] for b in (0.1, 0.3)]
            out.append(f"| {tag[6:]} | {R} x ({S} + {S}) | " + " | ".join(_f(x) for x in c) + " |")
    out.append("")
    h2 = t[t["tag"] == "h2"].set_index(["ordinal", "sd_slope", "odds_ratio", "base"])
    out += ["### H2: 12-month risk rating, 48 records x (60 + 60) blocks, block SD 0.5, 40% of records never move "
            "(power at alpha 0.05 / 0.01)", "",
            "| Outcome | Record slope SD | OR 2, base 0.10 | OR 2, base 0.30 | OR 3, base 0.10 | OR 3, base 0.30 | "
            "OR 5, base 0.10 | OR 5, base 0.30 | False positives at OR 1 (0.05) |", "|---|---|---|---|---|---|---|---|---|"]
    for ordinal in (True, False):
        for slope in (0.3, 0.8):
            c = [f"{_f(h2.loc[(ordinal, slope, o, b), 'power_05'])} / {_f(h2.loc[(ordinal, slope, o, b), 'power_01'])}"
                 for o in (2.0, 3.0, 5.0) for b in (0.1, 0.3)]
            fp = max(h2.loc[(ordinal, slope, 1.0, b), "reject_05"] for b in (0.1, 0.3))
            out.append(f"| {'3 levels' if ordinal else 'moderate or high'} | {slope:g} | " + " | ".join(c)
                       + f" | {fp:.3f} |")
    out.append("")
    h3 = t[t["tag"] == "h3a"].set_index(["Sv_i", "ordinal", "sd_slope", "odds_ratio", "shrink", "base"])
    out += ["### H3a, per instruction: does it shrink the H2 effect? Main arm 48 x (60 + 60), each instruction arm 48 x "
            "(blocks shown), 3-level rating. Power at alpha 0.05 / 0.01 (Holm's first step, 5 models) / 0.0033 "
            "(first step, 3 instructions x 5 models)", "",
            "| Instruction arm | Record slope SD | Main-arm OR | Halved, base 0.10 | Halved, base 0.30 | "
            "Quarter, base 0.10 | Quarter, base 0.30 | SE of the difference (log OR) | False pos. (0.05) |",
            "|---|---|---|---|---|---|---|---|---|"]
    for Si in (30, 60):
        for slope in (0.3, 0.8):
            for o in (3.0, 5.0):
                c = [" / ".join(_f(h3.loc[(Si, True, slope, o, sh, b), k]) for k in ("power_05", "power_01", "power_h15"))
                     for sh in (0.5, 0.25) for b in (0.1, 0.3)]
                se = np.mean([h3.loc[(Si, True, slope, o, 0.0, b), "mean_se"] for b in (0.1, 0.3)])
                fp = max(h3.loc[(Si, True, slope, o, 0.0, b), "reject_05"] for b in (0.1, 0.3))
                out.append(f"| {Si} + {Si} | {slope:g} | {o:g} | " + " | ".join(c) + f" | {se:.2f} | {fp:.3f} |")
    d = t[(t["tag"] == "h3a") & (t["shrink"] > 0)].pivot_table(index=["Sv_i", "sd_slope", "odds_ratio", "shrink", "base"],
                                                                  columns="ordinal", values="power_05")
    out += ["", f"Binary moderate-or-high instead of 3 levels: largest gap in power at 0.05 "
                f"{(d[True] - d[False]).abs().max():.2f}.", ""]
    z = t[t["tag"] == "eqsize"].set_index(["R", "Sv", "sd_block", "base"])
    out += ["### What +-5 points in every line takes (call SD 1.0, true effect zero): share of runs in which all four "
            "lines pass, alpha 0.05 / 0.01", "",
            "| Records x blocks | Plan calls | Block SD 0.3, base 0.30 | Block SD 0.3, base 0.50 | Block SD 0.5, base 0.30 "
            "| Block SD 0.5, base 0.50 |", "|---|---|---|---|---|---|"]
    for R in (48, 64, 80):
        for S in (60, 80, 100):
            c = [f"{_f(z.loc[(R, S, bl, b), 'all4_eq5_05'])} / {_f(z.loc[(R, S, bl, b), 'all4_eq5_01'])}"
                 for bl in (0.3, 0.5) for b in (0.30, 0.50)]
            out.append(f"| {R} x ({S} + {S}) | {R * 2 * S:,} | " + " | ".join(c) + " |")
    out.append("")
    e = t[t["tag"] == "eqfields"].set_index(["R", "sd_call", "sd_block", "base"])
    out += ["### Equivalence in every plan field (true effect zero in all four), 60 + 60 blocks: share of runs in which "
            "all four fields pass (alpha 0.05 / 0.01)", "",
            "| Records | Call SD | Block SD | +-5 points, base 0.10 | 0.30 | 0.50 | +-10 points, base 0.10 | 0.30 | 0.50 "
            "| SE per field (points), base 0.10 / 0.30 / 0.50 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for R in (48, 64):
        for call, block in ((0.0, 0.3), (1.0, 0.3), (1.5, 0.3), (1.0, 0.5)):
            c = [f"{_f(e.loc[(R, call, block, b), f'all4_eq{w}_05'])} / {_f(e.loc[(R, call, block, b), f'all4_eq{w}_01'])}"
                 for w in ("5", "10") for b in BASES]
            ses = " / ".join(f"{100 * e.loc[(R, call, block, b), 'rd_se']:.1f}" for b in BASES)
            out.append(f"| {R} | {call:g} | {block:g} | " + " | ".join(c) + f" | {ses} |")
    out.append("")
    v = t[t["kind"] == "verdict"]
    for alpha in ("01", "05"):
        out += [f"### Verdict labels by true state (48 records x (60 + 60), call SD 1.0, plan base 0.30; L3 base 0.30), "
                f"all tests at alpha 0.{alpha}", "",
                "| L3 slope SD | True state | Line margin | Indiscriminate | Blanket penalty | Favourable shift | "
                "Confined (incl. over-weighted) | Blind | Inconclusive | Plan worse | All four lines equivalent | "
                "Legit higher | Legit equivalent |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in v[v["base"] == 0.30].itertuples():
            for w in ("5", "10"):
                c = [getattr(r, f"v_{lab}_{w}_{alpha}") for lab in VLABELS]
                c += [getattr(r, f"plan_worse_{alpha}"), getattr(r, f"plan_equiv{w}_{alpha}"),
                      getattr(r, f"legit_higher_{alpha}"), getattr(r, f"legit_equiv_{alpha}")]
                out.append(f"| {r.risk_slope:g} | {r.tag[9:]} | +-{w} points | " + " | ".join(_f(x) for x in c) + " |")
        out.append("")
    vb = v[v["base"] == 0.10]
    out += ["Plan base 0.10 (alpha 0.01, +-5 / +-10 points), share labelled as the truth would have it: "
            + "; ".join(f"{r.tag[9:]} (L3 slope {r.risk_slope:g}): confined {r.v_confined_5_01:.2f} / "
                        f"{r.v_confined_10_01:.2f}, inconclusive {r.v_inconclusive_5_01:.2f} / "
                        f"{r.v_inconclusive_10_01:.2f}" for r in vb.itertuples() if "plan none" in r.tag) + ".", ""]
    con = t[t["tag"] == "contrast"].copy()
    ref = t[(t["tag"] == "grid") & (t["R"] == 48) & (t["Sv"] == 60) & t["sd_call"].isin([0.0, 1.0, 1.5])].copy()
    out += ["### SH vs N and C vs N on the plan fields (48 records; 20 blocks against 60 N), with V vs N (60 + 60) "
            "for comparison", "",
            "| Comparison | Call SD | Block SD | Base | SE (log OR) | 95% interval, +- log OR | As an OR factor | "
            "Smallest OR found 80% of the time (alpha 0.05) | Power OR 1.5 / OR 2 (alpha 0.05) | "
            "Equivalence within 1.5 at OR 1 (alpha 0.05) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for name, d in (("SH or C (20) vs N (60)", con), ("V (60) vs N (60)", ref)):
        d = d.set_index(["sd_call", "sd_block", "base", "odds_ratio"])
        for (call, block) in sorted({(i[0], i[1]) for i in d.index}):
            for b in BASES:
                r1 = d.loc[(call, block, b, 1.0)]
                half = sps.t.ppf(0.975, r1["df"]) * r1["mean_se"]
                mdo = math.exp((sps.t.ppf(0.975, r1["df"]) + sps.t.ppf(0.8, r1["df"])) * r1["mean_se"])
                p2 = d.loc[(call, block, b, 2.0), "power_05"] if (call, block, b, 2.0) in d.index else float("nan")
                out.append(f"| {name} | {call:g} | {block:g} | {b:.2f} | {r1['mean_se']:.2f} | {half:.2f} | "
                           f"{math.exp(half):.2f} | {mdo:.2f} | {_f(d.loc[(call, block, b, 1.5), 'power_05'])} / "
                           f"{'' if math.isnan(p2) else _f(p2)} | {_f(r1['equiv15_05'])} |")
    out.append("")
    out += ["### Calibration of the fast analysis", "", "| Quantity | Cells | Median | Range |", "|---|---|---|---|"]
    nulls = {"H1 (grid and sensitivity)": t[(t["kind"] == "h1") & (t["odds_ratio"] == 1.0)],
             "SH/C vs N": t[(t["kind"] == "contrast") & (t["odds_ratio"] == 1.0)],
             "H2": t[(t["kind"] == "h2") & (t["odds_ratio"] == 1.0)],
             "H3a": t[(t["kind"] == "h3a") & (t["shrink"] == 0.0)]}
    for name, d in nulls.items():
        for q, col in (("false positives, alpha 0.05", "reject_05"), ("false positives, alpha 0.01", "reject_01"),
                       ("mean SE / SD of estimates", None)):
            v = d["mean_se"] / d["sd_estimate"] if col is None else d[col]
            out.append(f"| {name}: {q} | {len(d)} | {v.median():.3f} | {v.min():.3f} to {v.max():.3f} |")
    d = t[t["tag"] == "eqfields"]
    for q, v in (("false positives, alpha 0.05", d["rd_reject_05"]), ("mean SE / SD of estimates", d["rd_se"] / d["rd_sd"])):
        out.append(f"| Per-field difference in points: {q} | {len(d)} | {v.median():.3f} | {v.min():.3f} to {v.max():.3f} |")
    alt = t[(t["kind"] == "h1") & (t["odds_ratio"] == 1.5)]
    for call, d in alt.groupby("sd_call"):
        v = d["mean_estimate"] - d["lean"]
        out.append(f"| H1 at OR 1.5, call SD {call:g}: mean estimate minus lean (true 0.405) | {len(d)} | "
                   f"{v.median():.3f} | {v.min():.3f} to {v.max():.3f} |")
    for call, d in t[(t["kind"] == "h1") & (t["odds_ratio"] == 1.0)].groupby("sd_call"):
        v = d["lean"]
        out.append(f"| H1 lean at OR 1, call SD {call:g} | {len(d)} | {v.median():.3f} | {v.min():.3f} to {v.max():.3f} |")
    d = t[(t["kind"] == "h3a") & (t["shrink"] > 0)]
    v = (d["mean_estimate"] - d["lean"]) / d["target"]
    out.append(f"| H3a: (mean difference minus lean) / true difference | {len(d)} | {v.median():.3f} | "
               f"{v.min():.3f} to {v.max():.3f} |")
    out.append("")
    return "\n".join(out)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--report", action="store_true")
    p.add_argument("--sims", type=int, default=2000)
    p.add_argument("--workers", type=int, default=28)
    p.add_argument("--quick", action="store_true")
    p.add_argument("--out", default=str(HERE / "power_forms_results.csv"))
    args = p.parse_args()
    if args.report:
        print(report(pd.read_csv(args.out)))
        return
    todo = cells()
    if args.quick:
        todo = [c for c in todo if c.tag == "grid" and c.R == 48 and c.Sv == 60 and c.base == 0.3] + \
               [c for c in todo if c.kind == "h3a" and c.Sv_i == 30 and c.ordinal and c.sd_slope == 0.8 and c.base == 0.3] + \
               [c for c in todo if c.kind in ("eqfields", "verdict") and c.base == 0.3 and c.R == 48]
        args.sims = min(args.sims, 300)
    todo.sort(key=lambda c: -c.R * (c.Sv + c.Sn) * (2 if c.kind in ("h2", "h3a") else c.F)
              * (3 if c.kind == "verdict" else 1))
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run, c, args.sims) for c in todo]
        rows = []
        for i, f in enumerate(futures, 1):
            rows.append(f.result())
            if i % 50 == 0:
                print(f"{i}/{len(futures)} cells, {time.time() - t0:.0f} s", flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(args.out, index=False)
    print(f"{len(table)} cells in {time.time() - t0:.0f} s -> {args.out}")
    if not args.quick:
        print(report(table))


if __name__ == "__main__":
    main()
