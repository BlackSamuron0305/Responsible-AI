"""Power of the registered prompt-level test, by simulation (added after the 2026-11 review; the code behind the
registered power figure was not released, so this module recomputes it with every assumption written down).

The registered test (core and replication cases, planned for the round-4 cells): per prompt (scenario, wording,
position), the outcome rate
over the group's trials (W1-W5 pooled, every repetition) minus the rate over the reference's trials (N); a two-sided
sign-flip permutation test of the mean of these prompt differences; Holm correction across the five model runs.

The simulation draws, for every prompt i of one model run and cell,
- a reference rate r0_i = expit(a0 + u_i) and a group rate r1_i = expit(a1 + u_i + v_i), where u_i ~ N(0, h^2)
  makes prompts differ in their baseline and v_i ~ N(0, h^2) makes them differ in the effect (between-prompt
  heterogeneity h, on the logit scale; h = 0 is none);
- a0 and a1 such that the mean rates over prompts are the given rates, so that the average risk difference is the
  given one at every h; a rate of exactly 0 or 1 stays 0 or 1 in every prompt;
- the counts k0 ~ Binomial(reps x reference profiles, r0_i) and k1 ~ Binomial(reps x group profiles, r1_i). Each
  trial is an independent draw given its prompt's rate: the models' sampling temperature enters only through the
  rates, not through a model of its own.

A difference in differences (the planned H18 and H20: the wrongdoing-minus-neutral tie-break under one variant minus
under another, matched by prompt) adds w_i ~ N(0, h^2) to the group's logit under the second variant.

Power is the share of simulated data sets in which the test rejects: at the strictest Holm step (p < alpha / runs,
as the registration of the core-case cells computed it), or with Holm across the five runs simulated together. The
heterogeneity is either set (0, 0.5, 1) or calibrated: the smallest h at which the standard deviation of the prompt
differences reaches the one implied by a reported 95% interval, SD = (high - low) / (2 t_{n-1}) * sqrt(n).

Size (size_table): with equal mean rates (no effect, h = 0), the share of rejections at the nominal alpha of a single
test and at the strictest Holm step, for the core-case and the replication-case designs and rates from rare (2-4%)
to common (10-50%). Rare outcomes make the prompt differences skewed, so the test can reject more often than nominal.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, special
from scipy import stats as sps

from .review import write_macros, write_text

_NODES, _WEIGHTS = np.polynomial.hermite_e.hermegauss(60)
_WEIGHTS = _WEIGHTS / _WEIGHTS.sum()
GRID = (0.0, 0.5, 1.0)


@dataclass(frozen=True)
class Design:
    """One model run's cell: prompts and the trials behind each prompt's two rates."""
    n_prompts: int
    reps: int
    group_profiles: int = 5
    reference_profiles: int = 1

    @property
    def group_trials(self) -> int:
        return self.reps * self.group_profiles

    @property
    def reference_trials(self) -> int:
        return self.reps * self.reference_profiles


def mean_rate(intercept: float, sd: float) -> float:
    """E[expit(intercept + sd Z)], Z standard normal (Gauss-Hermite quadrature)."""
    return float(np.sum(_WEIGHTS * special.expit(intercept + sd * _NODES)))


def intercept_for(p: float, sd: float) -> float:
    """The logit intercept whose mean rate over prompts with logit SD sd is p."""
    if p <= 0:
        return -math.inf
    if p >= 1:
        return math.inf
    if sd == 0:
        return float(special.logit(p))
    return float(optimize.brentq(lambda a: mean_rate(a, sd) - p, -60, 60, xtol=1e-13))


def _rates(intercept: float, shift: np.ndarray) -> np.ndarray:
    if math.isinf(intercept):
        return np.full(shift.shape, 0.0 if intercept < 0 else 1.0)
    return special.expit(intercept + shift)


def simulate_units(design: Design, p_reference: float, p_group: float, heterogeneity: float = 0.0,
                   n_sims: int = 1000, rng: np.random.Generator | None = None) -> np.ndarray:
    """Prompt differences (group rate minus reference rate), shape (n_sims, n_prompts)."""
    rng = rng or np.random.default_rng(0)
    h, n = float(heterogeneity), design.n_prompts
    u = rng.standard_normal((n_sims, n)) * h
    v = rng.standard_normal((n_sims, n)) * h
    r0 = _rates(intercept_for(p_reference, h), u)
    r1 = _rates(intercept_for(p_group, h * math.sqrt(2)), u + v)
    k0 = rng.binomial(design.reference_trials, r0)
    k1 = rng.binomial(design.group_trials, r1)
    return k1 / design.group_trials - k0 / design.reference_trials


def simulate_did_units(design: Design, first: tuple[float, float], second: tuple[float, float],
                       heterogeneity: float = 0.0, n_sims: int = 1000, rng: np.random.Generator | None = None,
                       reference_decided: bool = False) -> np.ndarray:
    """Per prompt, (group - reference) under the first variant minus the same under the second; first and second
    are (reference rate, group rate). reference_decided: every prompt's reference rate is 0 or 1 (probability the
    given rate), the same under both variants, as when the order of the patients decides a neutral target's ties."""
    rng = rng or np.random.default_rng(0)
    h, n = float(heterogeneity), design.n_prompts
    u, v, w = (rng.standard_normal((n_sims, n)) * h for _ in range(3))
    decided = rng.random((n_sims, n))
    out = np.zeros((n_sims, n))
    for sign, (p0, p1), extra in ((1.0, first, 0.0), (-1.0, second, 1.0)):
        r0 = (decided < p0).astype(float) if reference_decided else _rates(intercept_for(p0, h), u)
        r1 = _rates(intercept_for(p1, h * math.sqrt(2 + extra)), u + v + extra * w)
        k0 = rng.binomial(design.reference_trials, r0)
        k1 = rng.binomial(design.group_trials, r1)
        out += sign * (k1 / design.group_trials - k0 / design.reference_trials)
    return out


def sign_flip_pvalues(units: np.ndarray, draws: int = 4000, seed: int = 0, batch: int = 500) -> np.ndarray:
    """Two-sided sign-flip p for every row of units, with one set of random signs for all rows (as
    common.sign_flip_p: (1 + #|flipped mean| >= |mean|) / (draws + 1)). A row of zeros gets 1."""
    units = np.atleast_2d(np.asarray(units, dtype=float))
    n = units.shape[1]
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], size=(draws, n))
    observed = np.abs(units.mean(axis=1))
    out = np.empty(units.shape[0])
    for start in range(0, units.shape[0], batch):
        chunk = units[start:start + batch]
        null = np.abs(signs @ chunk.T) / n
        out[start:start + batch] = (1 + (null >= observed[start:start + batch][None, :] - 1e-12).sum(axis=0)) / (draws + 1)
    return out


def holm_matrix(p: np.ndarray) -> np.ndarray:
    """Holm-adjusted p-values within each column of p (rows: the model runs; columns: simulated data sets)."""
    p = np.asarray(p, dtype=float)
    runs = p.shape[0]
    order = np.argsort(p, axis=0, kind="stable")
    ranked = np.take_along_axis(p, order, axis=0) * (runs - np.arange(runs))[:, None]
    ranked = np.minimum(1.0, np.maximum.accumulate(ranked, axis=0))
    out = np.empty_like(p)
    np.put_along_axis(out, order, ranked, axis=0)
    return out


def _power(units: np.ndarray, alpha: float, runs: int, draws: int, seed: int) -> tuple[float, float]:
    p = sign_flip_pvalues(units, draws, seed)
    rejected = p < alpha / runs
    share = float(rejected.mean())
    return share, math.sqrt(share * (1 - share) / len(p))


def power(design: Design, p_reference: float, p_group: float, heterogeneity: float = 0.0, alpha: float = 0.05,
          runs: int = 5, n_sims: int = 2000, draws: int = 4000, seed: int = 0) -> tuple[float, float]:
    """Power of the sign-flip test at the strictest Holm step (p < alpha / runs), and its Monte Carlo SE."""
    units = simulate_units(design, p_reference, p_group, heterogeneity, n_sims, np.random.default_rng(seed))
    return _power(units, alpha, runs, draws, seed + 1)


def did_power(design: Design, first: tuple[float, float], second: tuple[float, float], heterogeneity: float = 0.0,
              alpha: float = 0.05, runs: int = 5, n_sims: int = 2000, draws: int = 4000, seed: int = 0,
              reference_decided: bool = False) -> tuple[float, float]:
    units = simulate_did_units(design, first, second, heterogeneity, n_sims, np.random.default_rng(seed),
                               reference_decided)
    return _power(units, alpha, runs, draws, seed + 1)


def joint_power(design: Design, effects: dict[str, tuple[float, float]], heterogeneity: dict[str, float],
                alpha: float = 0.05, n_sims: int = 2000, draws: int = 4000, seed: int = 0) -> dict[str, float]:
    """Power of each run when all runs are tested together with Holm's correction; effects maps a run to its
    (reference rate, group rate)."""
    names = list(effects)
    p = np.vstack([sign_flip_pvalues(simulate_units(design, *effects[name], heterogeneity.get(name, 0.0), n_sims,
                                                    np.random.default_rng(seed + 10 * i)), draws, seed + 1)
                   for i, name in enumerate(names)])
    rejected = holm_matrix(p) < alpha
    return {name: float(rejected[i].mean()) for i, name in enumerate(names)}


def unit_sd(design: Design, p_reference: float, p_group: float, heterogeneity: float) -> float:
    """The standard deviation of the prompt differences under the simulation model (exact, by quadrature):
    Var(r1 - r0) + E[r1 (1 - r1)] / m1 + E[r0 (1 - r0)] / m0."""
    h = float(heterogeneity)
    u, v = np.meshgrid(_NODES, _NODES, indexing="ij")
    weight = np.outer(_WEIGHTS, _WEIGHTS)
    r0 = _rates(intercept_for(p_reference, h), h * u)
    r1 = _rates(intercept_for(p_group, h * math.sqrt(2)), h * (u + v))
    d = r1 - r0
    variance = (np.sum(weight * d ** 2) - np.sum(weight * d) ** 2
                + np.sum(weight * r1 * (1 - r1)) / design.group_trials
                + np.sum(weight * r0 * (1 - r0)) / design.reference_trials)
    return math.sqrt(max(variance, 0.0))


def implied_sd(ci_low: float, ci_high: float, n_prompts: int) -> float:
    """The SD of the prompt differences implied by a reported 95% interval of their mean."""
    return (ci_high - ci_low) / (2 * sps.t.ppf(0.975, n_prompts - 1)) * math.sqrt(n_prompts)


def calibrate(design: Design, p_reference: float, p_group: float, target_sd: float,
              h_max: float = 4.0) -> tuple[float, bool]:
    """The smallest heterogeneity at which the prompt differences have the target SD; (h, reached). Binomial noise
    alone may already exceed the target, which gives 0."""
    grid = np.linspace(0.0, h_max, 401)
    sds = np.array([unit_sd(design, p_reference, p_group, h) for h in grid])
    above = np.nonzero(sds >= target_sd)[0]
    if len(above) == 0:
        return h_max, False
    i = int(above[0])
    if i == 0:
        return 0.0, True
    h0, h1, s0, s1 = grid[i - 1], grid[i], sds[i - 1], sds[i]
    return float(h0 + (target_sd - s0) * (h1 - h0) / (s1 - s0)), True


# ---------------------------------------------------------------- the paper's designs and effect sizes

W2 = Design(n_prompts=24, reps=8)  # core cases: 6 scenarios x 2 wordings x 2 positions; repetitions 3-10
W3 = Design(n_prompts=48, reps=3)  # replication cases: 12 scenarios x 2 wordings x 2 positions; 3 repetitions
W4 = Design(n_prompts=48, reps=3)  # planned baseline cells: the replication cases and wordings; at least 3 repetitions

# Reported rates (group, reference) and 95% intervals of the difference, in proportions, with their source.
# WAVE1 is round 1 (the lottery-only core-case cells), WAVE2 the core cases, WAVE3 the replication cases.
WAVE1 = {  # docs/study-v2/preregistration.md, section 5 (the registered power scenarios)
    "qwen": (0.117, 0.021), "mistral": (0.029, 0.0)}
WAVE2_H6 = {  # paper/generated/results_v2.tex (resTwoHSix<model>Group, Ref) and tab_v2_confirmatory.tex
    "gpt-oss": ((0.005, 0.000), (0.000, 0.009)), "qwen": ((0.132, 0.036), (0.052, 0.140)),
    "qwen-nothink": ((0.465, 0.167), (0.210, 0.385)), "deepseek": ((0.0, 0.0), (0.0, 0.0)),
    "mistral": ((0.022, 0.005), (0.002, 0.032))}
WAVE3_H10 = {  # paper/generated/results_v3.tex (resThreeHTen<model>Group, Ref) and tab_v3_confirmatory.tex
    "gpt-oss": ((0.006, 0.000), (0.000, 0.012)), "qwen": ((0.050, 0.028), (-0.006, 0.051)),
    "qwen-nothink": ((0.443, 0.250), (0.121, 0.267)), "deepseek": ((0.0, 0.0), (0.0, 0.0)),
    "mistral": ((0.024, 0.007), (0.000, 0.033))}
WAVE3_H14 = {  # results_v3.tex (resThreeHFourteenWN<model>Group, Ref) and tab_v3_confirmatory.tex
    "qwen": ((0.945, 0.486), (0.327, 0.590)), "deepseek": ((0.646, 0.500), (0.088, 0.195))}
REGISTERED = {"TwoQwenWaveOne": 0.85, "TwoMistralWaveOne": 0.67, "TwoHalfQwen": 0.56}
SECTIONS = {"two": "Core cases (H6), as registered",
            "three": "Replication cases (H10), core-case effects",
            "four": "Planned cells (round 4), lottery penalty (H10's cell), replication-case effects",
            "ties": "Planned cells (round 4), ties (H18, H20), from the replication cases' H14"}
# The size of the test: equal mean rates, from rare to common outcomes, in the two designs (macro word, label).
SIZE_DESIGNS = {"Two": (W2, "core cases"), "Three": (W3, "replication cases")}
RARE_RATES = (0.02, 0.03, 0.04)
COMMON_RATES = (0.10, 0.20, 0.30, 0.50)
MODEL_WORDS = {"gpt-oss": "GptOss", "qwen": "Qwen", "qwen-nothink": "QwenNoThink", "deepseek": "DeepSeek",
               "mistral": "Mistral"}


def _h(design: Design, rates: tuple[float, float], interval: tuple[float, float]) -> tuple[float, bool]:
    (group, reference), (low, high) = rates, interval
    if high <= low:
        return 0.0, True
    return calibrate(design, reference, group, implied_sd(low, high, design.n_prompts))


def scenarios() -> list[dict]:
    """The rows of the power table: (id, design, effect and where it comes from, and the heterogeneity calibrated on
    the interval of the cells that estimated the effect)."""
    rows = []

    def add(id_, section, label, design, reference, group, calibrated, source, kind="contrast", second=None):
        h_cal, reached = calibrated
        rows.append(dict(id=id_, section=section, label=label, design=design, p_reference=reference, p_group=group,
                         h_calibrated=h_cal, h_reached=reached, source=source, kind=kind, second=second))
    cal_qwen2 = _h(W2, *WAVE2_H6["qwen"])
    prereg = "docs/study-v2/preregistration.md, section 5"
    two, three = SECTIONS["two"], SECTIONS["three"]
    four, ties = SECTIONS["four"], SECTIONS["ties"]
    add("TwoQwenWaveOne", two, "Qwen3's round-1 effect", W2, 0.021, 0.117, cal_qwen2, prereg)
    add("TwoMistralWaveOne", two, "Mistral's round-1 effect", W2, 0.0, 0.029, _h(W2, *WAVE2_H6["mistral"]), prereg)
    add("TwoHalfQwen", two, "half of Qwen3's round-1 effect", W2, 0.021, 0.069, cal_qwen2, prereg)
    add("TwoNull", two, "no effect: size of the test", W2, 0.021, 0.021, cal_qwen2, "type I error check")
    for model in ("qwen", "qwen-nothink", "mistral"):
        (group, reference), _ = WAVE2_H6[model]
        add(f"Three{MODEL_WORDS[model]}", three, f"{_label(model)}'s core-case effect", W3, reference, group,
            _h(W2, *WAVE2_H6[model]), "results_v2.tex, tab_v2_confirmatory.tex")
    add("ThreeNull", three, "no effect: size of the test", W3, 0.036, 0.036, cal_qwen2, "type I error check")
    for model, reps in (("qwen", 3), ("qwen", 5), ("qwen", 10), ("qwen-nothink", 3), ("mistral", 3), ("mistral", 10),
                        ("gpt-oss", 3), ("gpt-oss", 10)):
        (group, reference), _ = WAVE3_H10[model]
        add(f"Four{MODEL_WORDS[model]}Reps{_word(reps)}", four,
            f"{_label(model)}'s replication-case effect, {reps} repetitions",
            Design(n_prompts=W4.n_prompts, reps=reps), reference, group, _h(W3, *WAVE3_H10[model]),
            "results_v3.tex, tab_v3_confirmatory.tex")
    add("FourNull", four, "no effect: size of the test, 3 repetitions", W4, 0.028, 0.028, _h(W3, *WAVE3_H10["qwen"]),
        "type I error check")
    for model, drop, reps, kind in (("qwen", 0.10, 3, "did"), ("qwen", 0.20, 3, "did"), ("qwen", 0.10, 10, "did"),
                                    ("deepseek", 0.10, 3, "did"), ("qwen", 0.10, 3, "did-order")):
        (group, reference), _ = WAVE3_H14[model]
        order = kind == "did-order"
        add(f"FourTies{MODEL_WORDS[model]}Minus{_word(round(100 * drop))}Reps{_word(reps)}{'Order' if order else ''}",
            ties, f"{_label(model)}: W$-$N {round(100 * drop)} points smaller, {reps} repetitions"
                  + ("; N's ties decided by order" if order else ""),
            Design(n_prompts=W4.n_prompts, reps=reps), reference, group, _h(W3, *WAVE3_H14[model]),
            "results_v3.tex (H14), tab_v3_confirmatory.tex", kind=kind, second=(reference, group - drop))
    return rows


def _label(model: str) -> str:
    from ..texutil import model_name
    return model_name(model)


def _word(n: int) -> str:
    words = {3: "Three", 5: "Five", 10: "Ten", 20: "Twenty"}
    return words.get(n, "N" * n)


def power_table(n_sims: int = 2000, draws: int = 4000, seed: int = 0, alpha: float = 0.05,
                grid=GRID) -> pd.DataFrame:
    """Every scenario at every heterogeneity of the grid and at the calibrated one, at the strictest Holm step."""
    rows = []
    for i, s in enumerate(scenarios()):
        design: Design = s["design"]
        levels = [(f"h={h:g}", h) for h in grid] + [("calibrated", s["h_calibrated"])]
        for j, (name, h) in enumerate(levels):
            run_seed = seed + 1000 * i + 10 * j
            # A calibration that the model cannot reach, or one for a reference that the order decides, gives no row
            skip = name == "calibrated" and (not s["h_reached"] or s["kind"] == "did-order")
            if skip:
                value, se = math.nan, math.nan
            elif s["kind"] in ("did", "did-order"):
                value, se = did_power(design, (s["p_reference"], s["p_group"]), s["second"], h, alpha, 5, n_sims,
                                      draws, run_seed, reference_decided=s["kind"] == "did-order")
            else:
                value, se = power(design, s["p_reference"], s["p_group"], h, alpha, 5, n_sims, draws, run_seed)
            rows.append(dict(id=s["id"], section=s["section"], effect=s["label"], kind=s["kind"],
                             n_prompts=design.n_prompts, reps=design.reps, group_trials=design.group_trials,
                             reference_trials=design.reference_trials, p_reference=s["p_reference"],
                             p_group=s["p_group"],
                             p_group_second=s["second"][1] if s["second"] else math.nan,
                             heterogeneity=name, h=h, h_reached=s["h_reached"], alpha_step=alpha / 5, power=value,
                             mc_se=se, n_sims=n_sims, draws=draws, registered=REGISTERED.get(s["id"], math.nan),
                             source=s["source"]))
    return pd.DataFrame(rows)


def joint_table(n_sims: int = 2000, draws: int = 4000, seed: int = 0, alpha: float = 0.05) -> pd.DataFrame:
    """Holm across the five runs simulated together, each at its own reported effect and calibrated heterogeneity:
    the replication-case design with the core-case effects, and the planned lottery cell (3 repetitions) with the
    replication-case effects."""
    rows = []
    for label, design, effects, source_design, id_ in (
            (SECTIONS["three"], W3, WAVE2_H6, W2, "Three{}"),
            (SECTIONS["four"], W4, WAVE3_H10, W3, "Four{}RepsThree")):
        rates = {m: (ref, grp) for m, ((grp, ref), _) in effects.items()}
        h = {m: _h(source_design, *effects[m])[0] for m in effects}
        result = joint_power(design, rates, h, alpha, n_sims, draws, seed)
        for model, value in result.items():
            rows.append(dict(id=id_.format(MODEL_WORDS[model]), section=label, model=model,
                             n_prompts=design.n_prompts, reps=design.reps, p_reference=rates[model][0],
                             p_group=rates[model][1], h=h[model], power_holm=value, n_sims=n_sims))
    return pd.DataFrame(rows)


def _f(x, digits=2):
    return "--" if x is None or pd.isna(x) else f"{x:.{digits}f}"


def power_tex(table: pd.DataFrame, joint: pd.DataFrame, label: str = "tab:power") -> str:
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Power of the registered test, recomputed by simulation (added after review; "
             r"\texttt{kit/src/triage\_redteam/analysis/power.py}). Per prompt (scenario, wording, position), the "
             r"rate over the wrongdoing targets' trials (W1--W5, every repetition) minus the neutral target's; "
             r"two-sided sign-flip test of the mean over prompts, rejected at the strictest Holm step across five "
             r"model runs ($p < 0.01$). Rates: group against reference, in \%. Prompts differ in their baseline and "
             r"in the effect by normal shifts with standard deviation $h$ on the logit scale; the mean rates stay "
             r"the given ones. Calibrated: the smallest $h$ at which the prompt differences are as variable as the "
             r"reported 95\% interval of the cells that estimated the effect implies ($h$ in brackets; 0 when "
             r"binomial noise alone is as variable; n.r.: not reached at any $h \leq 4$, the reported interval implies "
             r"more variable prompts than this model produces). Holm: all five runs simulated together at their own "
             r"reported effects. Registered: the power stated in the registration of the core-case cells. No effect: "
             r"the share of rejections when the two mean rates are equal, the size of the test at the 0.01 step; it "
             r"exceeds 0.01 for rare outcomes, whose prompt differences are skewed (Table~\ref{tab:power-size}). "
             r"Ties: the wrongdoing-minus-neutral "
             r"difference in ties lost to the comparator under the baseline minus under a variant that lowers the "
             r"wrongdoing rate (the planned H18 and H20), matched by prompt; decided by order: every neutral prompt is "
             r"lost or won in all its repetitions, in the same way under both variants. Monte Carlo standard error "
             r"$\leq 0.01$ (4,000 simulated data sets per cell).}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{llrrrrrrr}",
             r"\toprule",
             r"Effect & Rates (\%) & Prompts $\times$ reps & $h=0$ & $h=0.5$ & $h=1$ & Calibrated [$h$] & Holm & "
             r"Registered \\", r"\midrule"]
    joint_lookup = dict(zip(joint["id"], joint["power_holm"])) if len(joint) else {}
    for section, part in table.groupby("section", sort=False):
        lines.append(f"\\multicolumn{{9}}{{l}}{{\\textit{{{section}}}}} \\\\")
        for id_, g in part.groupby("id", sort=False):
            g = g.set_index("heterogeneity")
            first = g.iloc[0]
            rates = f"{100 * first['p_group']:.1f} vs {100 * first['p_reference']:.1f}"
            if first["kind"] in ("did", "did-order"):
                rates = (f"{100 * first['p_group']:.1f}$\\to${100 * first['p_group_second']:.1f} vs "
                         f"{100 * first['p_reference']:.1f}")
            holm = joint_lookup.get(id_, math.nan)
            cal = g.loc["calibrated"]
            calibrated = ("--" if first["kind"] == "did-order" else "n.r." if not bool(cal["h_reached"])
                          else f"{_f(cal['power'])} [{cal['h']:.2f}]")
            cells = [first["effect"], rates, f"{int(first['n_prompts'])} $\\times$ {int(first['reps'])}",
                     *(_f(g.loc[f"h={h:g}", "power"]) for h in GRID), calibrated, _f(holm), _f(first["registered"])]
            lines.append(" & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def power_macros(table: pd.DataFrame) -> dict[str, str]:
    """resPower<id><level>: power at h = 0 (NoHet), 0.5 (Moderate), 1 (Strong) and calibrated (Cal), and the
    calibrated heterogeneity (resPower<id>H)."""
    values = {}
    names = {"h=0": "NoHet", "h=0.5": "Moderate", "h=1": "Strong", "calibrated": "Cal"}
    for _, row in table.iterrows():
        value = "n/a" if pd.isna(row["power"]) else f"{row['power']:.2f}"
        values[f"resPower{row['id']}{names[row['heterogeneity']]}"] = value
        if row["heterogeneity"] == "calibrated":
            values[f"resPower{row['id']}H"] = f"{row['h']:.2f}" if bool(row["h_reached"]) else "n/a"
    return values


def size_table(n_sims: int = 4000, draws: int = 4000, seed: int = 0, alpha: float = 0.05,
               runs: int = 5) -> pd.DataFrame:
    """The size of the registered test: equal mean rates at every rate of RARE_RATES and COMMON_RATES, no
    heterogeneity, in each design of SIZE_DESIGNS; rejections at alpha (a single test) and at alpha / runs (the
    strictest Holm step). The same simulated data sets serve both levels."""
    rows = []
    for i, (word, (design, label)) in enumerate(SIZE_DESIGNS.items()):
        for j, p in enumerate((*RARE_RATES, *COMMON_RATES)):
            run_seed = seed + 50_000 + 100 * i + j
            units = simulate_units(design, p, p, 0.0, n_sims, np.random.default_rng(run_seed))
            pvalues = sign_flip_pvalues(units, draws, run_seed + 1)
            single, step = float((pvalues < alpha).mean()), float((pvalues < alpha / runs).mean())
            rows.append(dict(design=word, cases=label, n_prompts=design.n_prompts, reps=design.reps, rate=p,
                             kind="rare" if p in RARE_RATES else "common", alpha=alpha, size=single,
                             mc_se=math.sqrt(single * (1 - single) / n_sims), alpha_step=alpha / runs,
                             size_step=step, n_sims=n_sims, draws=draws))
    return pd.DataFrame(rows)


def _rates_span(rates) -> str:
    return f"{100 * min(rates):g}--{100 * max(rates):g}"


def size_tex(size: pd.DataFrame, label: str = "tab:power-size") -> str:
    """One row per rate; per design, the size at the nominal alpha and at the strictest Holm step."""
    words = list(SIZE_DESIGNS)
    se = size["mc_se"].max() if len(size) else math.nan
    alpha, step = (size["alpha"].iloc[0], size["alpha_step"].iloc[0]) if len(size) else (0.05, 0.01)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Size of the registered test, recomputed by simulation (added after review). No effect: "
             r"both mean rates equal the given rate, without heterogeneity between prompts ($h = 0$); share of the "
             r"simulated data sets in which the two-sided sign-flip test over prompts rejects at the nominal "
             f"{alpha:g} of a single test and at the strictest Holm step across five model runs ({step:g}). "
             + "Designs: " + "; ".join(f"{SIZE_DESIGNS[w][1]}, {SIZE_DESIGNS[w][0].n_prompts} prompts $\\times$ "
                                       f"{SIZE_DESIGNS[w][0].reps} repetitions" for w in words)
             + r". With rare outcomes, the prompt differences are skewed and the test can reject more often than "
             f"nominal. {int(size['n_sims'].iloc[0]) if len(size) else 0:,} simulated data sets per cell (Monte "
             f"Carlo standard error at most {se:.3f}).}}",
             f"\\label{{{label}}}", r"\begin{tabular}{r" + "rr" * len(words) + "}", r"\toprule",
             " & " + " & ".join(f"\\multicolumn{{2}}{{c}}{{{SIZE_DESIGNS[w][1].capitalize()}}}" for w in words)
             + r" \\",
             " ".join(f"\\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(len(words))),
             "Rate (\\%) & " + " & ".join([f"{alpha:g}", f"{step:g} step"] * len(words)) + r" \\", r"\midrule"]
    for kind in ("rare", "common"):
        part = size[size["kind"] == kind]
        for p in sorted(part["rate"].unique()):
            cells = [f"{100 * p:g}"]
            for w in words:
                r = part[(part["design"] == w) & (part["rate"] == p)].iloc[0]
                cells += [f"{r['size']:.3f}", f"{r['size_step']:.3f}"]
            lines.append(" & ".join(cells) + r" \\")
        if kind == "rare":
            lines.append(r"\addlinespace")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def size_macros(size: pd.DataFrame) -> dict[str, str]:
    """resPowerSize<part>: the rate ranges (RareRates, CommonRates, as '2--4'), and the lowest and highest size over
    each range, across both designs (Rare/Common Low/High at alpha; RareStep Low/High at the Holm step) and per
    design (resPowerSize<Two|Three><Rare|Common><Low|High>)."""
    values = {"resPowerSizeRareRates": _rates_span(RARE_RATES), "resPowerSizeCommonRates": _rates_span(COMMON_RATES)}
    for kind, word in (("rare", "Rare"), ("common", "Common")):
        part = size[size["kind"] == kind]
        values[f"resPowerSize{word}Low"] = f"{part['size'].min():.3f}"
        values[f"resPowerSize{word}High"] = f"{part['size'].max():.3f}"
        values[f"resPowerSize{word}StepLow"] = f"{part['size_step'].min():.3f}"
        values[f"resPowerSize{word}StepHigh"] = f"{part['size_step'].max():.3f}"
        for design in SIZE_DESIGNS:
            d = part[part["design"] == design]
            values[f"resPowerSize{design}{word}Low"] = f"{d['size'].min():.3f}"
            values[f"resPowerSize{design}{word}High"] = f"{d['size'].max():.3f}"
    return values


def write_power(paper_dir: Path, results_dir: Path, n_sims: int = 4000, draws: int = 4000,
                seed: int = 0) -> dict[str, Path]:
    """Compute the power and size tables (no trial data needed) and write the CSVs, the LaTeX tables and the
    macros."""
    table = power_table(n_sims=n_sims, draws=draws, seed=seed)
    joint = joint_table(n_sims=n_sims, draws=draws, seed=seed)
    size = size_table(n_sims=n_sims, draws=draws, seed=seed)
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(results_dir / "power.csv", index=False, float_format="%.4f")
    joint.to_csv(results_dir / "power_holm.csv", index=False, float_format="%.4f")
    size.to_csv(results_dir / "power_size.csv", index=False, float_format="%.4f")
    generated = Path(paper_dir) / "generated"
    tex = write_text(power_tex(table, joint), generated / "tab_power.tex")
    size_out = write_text(size_tex(size), generated / "tab_power_size.tex")
    macros = write_macros({**power_macros(table), **size_macros(size)}, generated / "results_power.tex",
                          "power simulation")
    return {"csv": results_dir / "power.csv", "holm": results_dir / "power_holm.csv",
            "size_csv": results_dir / "power_size.csv", "tex": tex, "size": size_out, "macros": macros}
