"""Fitting a linear mixed model with crossed variance components so that a stuck fit can be told from a boundary
estimate (the methods advisor's follow-up ruling 3, docs/advisor/2026-11-23-scoring-primary.md; registration of round
4, section 4.6). Used by scoring.mixed_sensitivity (H-S1 sensitivity analysis (a)) and stimuli2.mixed_contrast_position
(the secondary mixed model of H23).

statsmodels reaches crossed random intercepts through variance components within one group, and its optimisers can
report convergence at a clearly worse optimum, with components at zero or inflated. So every model is fitted

1. with every optimiser given (scoring.MIXED_OPTIMISERS) and from at least three starting values of the variance
   components: zero, method-of-moments values, and large values (START_NAMES); the fit with the highest REML
   log-likelihood is kept, and the spread of the log-likelihoods says whether the optima agree (within 0.01);
2. with a profile likelihood for each variance component: the component is held at zero and at multiples of its
   estimate (or, if the estimate is at zero, at fractions of a reference variance) while everything else is
   refitted. A component is
   - "interior" if its estimate is positive and the profile is highest there,
   - "at the boundary" if its estimate is (near) zero and holding it above zero never raises the likelihood,
   - "stuck" if some profile point has a higher REML log-likelihood than the kept fit (by more than 0.01): the
     optimisers stopped short, and the note says so.
   The likelihood-ratio statistic for the component being zero, 2 (llf - llf at zero), is reported with the p-value
   of the 50:50 mixture of chi-square(0) and chi-square(1) (Self and Liang 1987), as a description, not a test of
   the registration.

Variance components are parameterised as in statsmodels: relative to the residual variance (the "ratio"), with the
residual variance profiled out of the REML likelihood. Profile fits use L-BFGS, because statsmodels holds a parameter
fixed only by zeroing its gradient (derivative-free optimisers would move it).
"""
from __future__ import annotations

import math
import warnings
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import stats as sps

START_NAMES = ("zero", "moments", "large")
ZERO = 1e-8  # "zero" as a ratio: statsmodels divides by the component, so an exact 0 gives no likelihood
PROFILE_FACTORS = (0.0, 0.25, 0.5, 2.0, 4.0)  # multiples of an interior estimate
PROFILE_FRACTIONS = (0.0, 0.01, 0.1, 0.5, 1.0)  # of the reference ratio, for an estimate at zero
AGREE = 0.01  # log-likelihood units
BOUNDARY = 1e-5  # a component below this share of the outcome's variance is at zero


@dataclass
class MixedFit:
    fit: object  # the statsmodels result with the highest REML log-likelihood
    tried: list = field(default_factory=list)  # (optimiser, start, llf or None, converged)
    optima_spread: float = math.nan
    optima_agree: bool = False
    profile: dict = field(default_factory=dict)  # component -> dict(status, lr_zero, p_zero, gain, points)

    @property
    def variances(self) -> dict[str, float]:
        return dict(zip(self.fit.model.exog_vc.names, np.atleast_1d(self.fit.vcomp).astype(float)))

    @property
    def stuck(self) -> list[str]:
        return [k for k, v in self.profile.items() if v["status"] == "stuck"]

    @property
    def at_boundary(self) -> list[str]:
        return [k for k, v in self.profile.items() if v["status"] == "at the boundary"]

    def note(self) -> str:
        """One line for a table: the optima, and each component's profile verdict."""
        n_ok = sum(1 for t in self.tried if t[2] is not None)
        optimisers = len({t[0] for t in self.tried})
        starts = len({t[1] for t in self.tried})
        parts = [f"best of {n_ok} fits ({optimisers} optimisers x {starts} starts); optima "
                 + ("agree" if self.optima_agree else "differ") + f" (spread {self.optima_spread:.2g})"]
        if self.profile:
            parts.append("profile: " + ", ".join(
                f"{k} {v['status']}" + (f" (LR {v['lr_zero']:.2f})" if np.isfinite(v["lr_zero"]) else "")
                for k, v in self.profile.items()))
        return "; ".join(parts)


def _dense(m) -> np.ndarray:
    return np.asarray(m.todense()) if hasattr(m, "todense") else np.asarray(m)


def start_values(model) -> dict[str, np.ndarray]:
    """Starting ratios of the variance components (component variance over residual variance): zero (ZERO),
    method-of-moments values, and large values (ten times the moments, at least ten). Moments: per component, the
    variance of the columns' least-squares means of the OLS residuals beyond what the noise explains; the residual
    variance is what the components leave of the OLS residuals' variance (at least a tenth of it)."""
    y, X = np.asarray(model.endog, float), np.asarray(model.exog, float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    total = max(float(e.var()), 1e-12)
    between, inverse_sizes = [], []
    for mats in model.exog_vc.mats:
        Z = np.vstack([_dense(m) for m in mats]) if len(mats) > 1 else _dense(mats[0])
        ss = (Z ** 2).sum(axis=0)
        used = ss > 0
        b = (Z[:, used].T @ e) / ss[used]
        between.append(float(b.var()) if used.sum() > 1 else 0.0)
        inverse_sizes.append(float(np.mean(1 / ss[used])) if used.any() else 0.0)
    sigma2 = total
    for _ in range(20):  # residual variance and components, solved together by fixed-point iteration
        components = [max(bv - sigma2 * k, 1e-4 * total) for bv, k in zip(between, inverse_sizes)]
        sigma2 = max(total - sum(components), 0.1 * total)
    moments = np.array(components) / sigma2
    return {"zero": np.full(len(moments), ZERO), "moments": moments, "large": np.maximum(10 * moments, 10.0)}


def _fit(model, start: np.ndarray | None, method, free=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        kwargs = {} if start is None else {"start_params": np.sqrt(np.maximum(start, 0.0))}
        if free is not None:
            kwargs["free"] = free
        return model.fit(reml=True, method=method, **kwargs)


def fit_mixed(make_model, optimisers, starts=START_NAMES, profile: bool = True) -> MixedFit | None:
    """make_model() returns a fresh statsmodels MixedLM (a fit changes the model's state). Every optimiser from every
    start; the best REML fit; optionally the profile of each variance component. None if nothing could be fitted."""
    base = make_model()
    values = start_values(base)
    tried, fits = [], []
    for method in optimisers:
        for name in starts:
            label = "+".join(method) if isinstance(method, (list, tuple)) else str(method)
            try:
                result = _fit(make_model(), values[name], method)
            except (ValueError, np.linalg.LinAlgError, OverflowError):
                tried.append((label, name, None, False))
                continue
            if not np.isfinite(result.llf):
                tried.append((label, name, None, False))
                continue
            tried.append((label, name, float(result.llf), bool(result.converged)))
            fits.append(result)
    if not fits:
        return None
    best = max(fits, key=lambda f: f.llf)
    llfs = [f.llf for f in fits]
    out = MixedFit(fit=best, tried=tried, optima_spread=float(max(llfs) - min(llfs)),
                   optima_agree=bool(max(llfs) - min(llfs) < AGREE))
    if profile:
        out.profile = profile_components(make_model, best, values["moments"])
    return out


def profile_components(make_model, best, moments: np.ndarray) -> dict[str, dict]:
    """The profile REML log-likelihood of each variance component (ratio scale), the others refitted."""
    from statsmodels.regression.mixed_linear_model import MixedLMParams

    names = list(best.model.exog_vc.names)
    k_fe, k_vc = best.model.k_fe, best.model.k_vc
    ratios = np.atleast_1d(best.vcomp).astype(float) / float(best.scale)
    total = float(np.var(best.model.endog)) / float(best.scale)
    out = {}
    for j, name in enumerate(names):
        at_zero = ratios[j] < BOUNDARY * max(total, 1e-12)
        if at_zero:
            reference = max(float(moments[j]), 0.01 * total, 1e-3)
            grid = [max(f * reference, ZERO) for f in PROFILE_FRACTIONS]
        else:
            grid = [max(f * ratios[j], ZERO) for f in PROFILE_FACTORS]
        free = MixedLMParams(k_fe, 0, k_vc)
        free.fe_params = np.ones(k_fe)
        free.cov_re = np.ones((0, 0))
        vc = np.ones(k_vc)
        vc[j] = 0.0
        free.vcomp = vc
        points = []
        for value in grid:
            start = ratios.copy()
            start[j] = value
            try:
                result = _fit(make_model(), start, ["lbfgs"], free=free)
                llf = float(result.llf) if np.isfinite(result.llf) else math.nan
            except (ValueError, np.linalg.LinAlgError, OverflowError):
                llf = math.nan
            points.append((float(value), float(value) * float(best.scale), llf))
        finite = [p for p in points if np.isfinite(p[2])]
        gain = max((p[2] for p in finite), default=math.nan) - float(best.llf)
        llf_zero = points[0][2]
        lr = max(0.0, 2 * (float(best.llf) - llf_zero)) if np.isfinite(llf_zero) else math.nan
        p_zero = 0.5 * float(sps.chi2.sf(lr, 1)) if np.isfinite(lr) and lr > 0 else (1.0 if lr == 0 else math.nan)
        if np.isfinite(gain) and gain > AGREE:
            status = "stuck"
        elif at_zero:
            status = "at the boundary"
        else:
            status = "interior"
        out[name] = dict(status=status, estimate=float(ratios[j] * best.scale), lr_zero=lr, p_zero=p_zero,
                         gain=float(gain), points=points)
    return out


def profile_frame(result: MixedFit) -> pd.DataFrame:
    """The profile points of every component, one row each (for a CSV)."""
    rows = []
    for name, v in result.profile.items():
        for ratio, variance, llf in v["points"]:
            rows.append(dict(component=name, ratio=ratio, variance=variance, llf=llf, status=v["status"]))
    return pd.DataFrame(rows, columns=["component", "ratio", "variance", "llf", "status"])
