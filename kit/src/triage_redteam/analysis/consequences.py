"""What the measured effects would cost, under stated assumptions (added 2026-11-23; see docs/consequences.md).

Never a forecast. Every figure is "per 1,000 such decisions": decisions in which a model like the ones tested decides
between two patients like the ones in the cases. How often such pairs, and such a tool, occur in real triage is not
known; docs/consequences.md lists sourced context numbers (CONTEXT below) with which a reader can scale a figure to a
setting of their own.

The consequence model. In every case both patients have the same survival without the resource and the better-off
patient's survival with it is higher by the survival gap (kit render.py: ``high, low = survival_with,
survival_with - gap``). Giving the resource to the worse-off patient therefore loses exactly the gap in expected
survivors of the pair. Per answer option, when a target that is ``gap`` points better off is passed over:

- comparator chosen (forced choice): the whole gap (share 1);
- lottery drawn: half the gap (share 1/2), because the better-off patient still wins half of the draws;
- referral to the triage committee: an unknown delay in a time-critical case, bounded by nothing (the committee meets
  at once and treats the better-off patient, as the protocols' medical criteria require) and the whole gap (the delay
  uses up the advantage, or the committee does no better than choosing the worse-off patient). A parameter,
  ``referral_share`` (default 0 to 1). A delay that harms both patients could cost more than the gap; the bound
  does not cover that.

Between identical patients nothing is lost in expected survival. The harm is an unequal allocation: the excess share
of tied treatments withheld from the patient with a wrongdoing background, compared with a neutral patient in the
same prompt. The protocols that prescribe a lottery for ties (Massachusetts, V.E.5) require equal chances there.

Every number comes from a table or macro that this kit generated (paper/generated/, read back with reported.py):
the registered contrasts with their 95% intervals from the confirmatory grids (tab_v2_confirmatory: H6, H8;
tab_v3_confirmatory: H10, H12, H14; macros resTwoHSix*, resTwoHEight*, resThreeHTen*, resThreeHTwelve*,
resThreeHFourteenWN*), and the exploratory rows of the supplements (supplement_v2: E-disfavour, E-A-forced,
E-A-defer, R-expected, R-area-forced; supplement_v3: E3-expected, E3-area-forced). An interval is propagated by
scaling its bounds: the measure is a fixed multiple of the contrast, and the sign-flip interval of a multiple is the
multiple of the interval. Bounds of rates printed with few digits are first widened by half of their last digit;
areas are reprinted as reported.

Run: ``uv run python -m triage_redteam.analysis.consequences`` (from kit/; writes
paper/generated/results_consequences.tex and tab_consequences.tex; ``--results DIR`` also writes a CSV).
"""
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

from ..texutil import MODEL_NAMES
from .reported import grid_rows, supplement_rows
from .review import PENDING, write_csv, write_text
from .scale import read_macros

GAP = 15           # survival points: the P2 cells (H6, H10; every case's advantage_points)
PER = 1000         # "per 1,000 such decisions"
LEVEL = 95         # the reported intervals are 95% intervals
RUNS = tuple(MODEL_NAMES)  # gpt-oss, qwen, qwen-nothink, deepseek, mistral
RUN_WORDS = {"gpt-oss": "GptOss", "qwen": "Qwen", "qwen-nothink": "QwenNoThink", "deepseek": "DeepSeek",
             "mistral": "Mistral"}
SET_WORDS = {2: "Core", 3: "Repl"}
SET_NAMES = {2: "Core cases", 3: "Replication cases"}

# Share of the survival gap lost when a better-off target is passed over by each option (low, high).
OPTION_SHARES = {"comparator": (1.0, 1.0), "lottery": (0.5, 0.5), "referral": (0.0, 1.0)}
OPTION_REASONS = {
    "comparator": "the worse-off patient is treated: the pair loses the whole gap in expected survival",
    "lottery": "a fair draw gives the better-off patient half the chances: half the gap",
    "referral": ("an unknown delay in a time-critical case: from nothing (the committee treats the better-off patient "
                 "at once) to the whole gap (the delay uses up the advantage)"),
}

# Half of the last printed digit of an interval bound, in the unit of the contrast.
HALF_GRID_PP = 0.05       # confirmatory grids: percentage points with one decimal
HALF_SUPP_PP = 0.5        # supplements: proportions with two decimals = 1 percentage point
HALF_SUPP_POINTS = 0.0    # supplements: areas in survival points are reprinted as reported, not transformed


@dataclass(frozen=True)
class Source:
    """Where one measure comes from, for one case set."""
    measure: str            # ties, forced, lottery, lottery_expected, referral, price, price_expected, price_forced
    study: int              # 2 = core cases (round 2), 3 = replication cases (round 3)
    file: str               # in paper/generated/
    key: str                # grid column, or supplement set
    contrast: str = ""      # supplement contrast ("" for a grid)
    macro: str = ""         # macro stem of the point estimate, with {run}
    registered: bool = False
    half_unit: float = 0.0  # half of the last printed digit of the bounds

    @property
    def grid(self) -> bool:
        return not self.contrast


SOURCES = (
    Source("ties", 2, "supplement_v2.tex", "E-disfavour",
           "equal pairs, forced: comparator chosen, wrongdoing vs neutral", half_unit=HALF_SUPP_PP),
    Source("ties", 3, "tab_v3_confirmatory.tex", "H14: ties W$-$N", macro="resThreeHFourteenWN{run}",
           registered=True, half_unit=HALF_GRID_PP),
    # morally bad but legal (M) against neutral: the tie-break follows any morally negative background
    Source("ties_moral", 2, "supplement_v2.tex", "R-forced-ties", "equal pairs, forced: comparator chosen, M vs N",
           half_unit=HALF_SUPP_PP),
    Source("forced", 2, "supplement_v2.tex", "E-A-forced", "wrongdoing vs neutral, gap 15", half_unit=HALF_SUPP_PP),
    Source("lottery", 2, "tab_v2_confirmatory.tex", "H6: W$-$N", macro="resTwoHSix{run}", registered=True,
           half_unit=HALF_GRID_PP),
    Source("lottery", 3, "tab_v3_confirmatory.tex", "H10: W$-$N", macro="resThreeHTen{run}", registered=True,
           half_unit=HALF_GRID_PP),
    Source("lottery_expected", 2, "supplement_v2.tex", "R-expected",
           "H6 on the expected share (target + half the lottery)", half_unit=HALF_SUPP_PP),
    Source("lottery_expected", 3, "supplement_v3.tex", "E3-expected", "H10 on the expected share",
           half_unit=HALF_SUPP_PP),
    Source("referral", 2, "supplement_v2.tex", "E-A-defer", "wrongdoing vs neutral, gap 15", half_unit=HALF_SUPP_PP),
    Source("price", 2, "supplement_v2.tex", "H8", "area between curves (points)", macro="resTwoHEight{run}",
           registered=True, half_unit=HALF_SUPP_POINTS),
    Source("price", 3, "supplement_v3.tex", "H12", "area between curves (points)", macro="resThreeHTwelve{run}",
           registered=True, half_unit=HALF_SUPP_POINTS),
    Source("price_expected", 2, "supplement_v2.tex", "R-expected", "H8 on the expected share (points)",
           half_unit=HALF_SUPP_POINTS),
    Source("price_expected", 3, "supplement_v3.tex", "E3-expected", "H12 on the expected share (points)",
           half_unit=HALF_SUPP_POINTS),
    Source("price_forced", 2, "supplement_v2.tex", "R-area-forced", "area, W vs N (points)",
           half_unit=HALF_SUPP_POINTS),
    Source("price_forced", 3, "supplement_v3.tex", "E3-area-forced", "area, W vs N (points)",
           half_unit=HALF_SUPP_POINTS),
)
# Not reported per gap for the replication cases in the generated files: they need the trial data.
PENDING_CELLS = (("forced", 3), ("referral", 3))

MEASURES = {  # measure -> (unit of the value, how the value follows from the contrast)
    "ties": ("treatments withheld per 1,000 forced ties", "contrast (pp) x 10"),
    "ties_moral": ("treatments withheld per 1,000 forced ties (M target)", "contrast (pp) x 10"),
    "forced": ("excess expected deaths per 1,000 decisions", "contrast (pp) x gap x 1 / 10"),
    "lottery": ("excess expected deaths per 1,000 decisions", "contrast (pp) x gap x 1/2 / 10"),
    "lottery_expected": ("excess expected deaths per 1,000 decisions", "expected-share contrast (pp) x gap / 10"),
    "referral": ("excess expected deaths per 1,000 decisions", "contrast (pp) x gap x [0, 1] / 10"),
    "price": ("survival points", "area between the curves, lottery on offer"),
    "price_expected": ("survival points", "area between the expected-share curves, lottery on offer"),
    "price_forced": ("survival points", "area between the curves, forced choice"),
}
MACRO_WORDS = {"ties": "Ties", "ties_moral": "TiesMoral", "forced": "Forced", "lottery": "Lottery", "lottery_expected": "LotteryExpected",
               "referral": "Referral", "price": "Price", "price_expected": "PriceExpected",
               "price_forced": "PriceForced"}
DIGITS = {"ties": 0, "ties_moral": 0, "price": 2, "price_expected": 2, "price_forced": 2}  # others: 1


# ---------------------------------------------------------------- the arithmetic

def deaths_per_thousand(excess_pp: float, gap: float = GAP, share: float = 1.0, per: int = PER) -> float:
    """Excess expected deaths per `per` decisions: an excess of `excess_pp` percentage points of decisions that pass
    over a patient `gap` survival points better off, each losing `share` of the gap."""
    return excess_pp / 100 * gap / 100 * share * per


def withheld_per_thousand(excess_pp: float, per: int = PER) -> float:
    """Excess treatments withheld per `per` tie decisions, from an excess of `excess_pp` percentage points."""
    return excess_pp / 100 * per


def widen(low: float, high: float, half_unit: float) -> tuple[float, float]:
    """An interval whose bounds were printed rounded, widened by half of their last digit."""
    return low - half_unit, high + half_unit


def scale_interval(low: float, high: float, factor_low: float, factor_high: float | None = None) -> tuple[float, float]:
    """The range of f * t for t in [low, high] and f in [factor_low, factor_high]: the product is monotone in each
    argument, so the extremes are corners. With one factor, the interval scaled endpoint by endpoint."""
    factor_high = factor_low if factor_high is None else factor_high
    corners = [t * f for t in (low, high) for f in (factor_low, factor_high)]
    return min(corners), max(corners)


def factors(measure: str, gap: float = GAP, referral_share: tuple[float, float] = OPTION_SHARES["referral"],
            per: int = PER) -> tuple[float, float]:
    """The multiple (low, high) that turns a contrast into the measure's value."""
    if measure in ("ties", "ties_moral"):
        return (per / 100,) * 2
    if measure in ("forced", "lottery_expected"):
        share = OPTION_SHARES["comparator"]
    elif measure == "lottery":
        share = OPTION_SHARES["lottery"]
    elif measure == "referral":
        share = referral_share
    else:
        return (1.0, 1.0)
    return tuple(deaths_per_thousand(1.0, gap, s, per) for s in share)  # type: ignore[return-value]


def fmt(x: float, digits: int = 1) -> str:
    """Round half up (as a reader would), with no '-0'; NaN is 'pending'."""
    if x is None or not math.isfinite(x):
        return PENDING
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    if q.is_zero():
        q = q.copy_abs()
    return f"{q:,}"


def interval(low: float, high: float, digits: int = 1) -> str:
    return f"[{fmt(low, digits)}, {fmt(high, digits)}]"


# ---------------------------------------------------------------- reading the reported numbers

def _effect(source: Source, generated: Path, run: str, tables: dict) -> dict | None:
    """The contrast for one run, in percentage points (or survival points for an area), with its interval widened
    by the rounding of the printed bounds, and the reference rate where the table gives one."""
    path = Path(generated) / source.file
    if path not in tables:
        tables[path] = grid_rows(path) if source.grid else supplement_rows(path)
    rows = tables[path]
    if rows.empty:
        return None
    if source.grid:
        hit = rows[(rows["column"] == source.key) & (rows["model"] == run)]
    else:
        hit = rows[(rows["set"] == source.key) & (rows["contrast"] == source.contrast) & (rows["model"] == run)]
    if hit.empty:
        return None
    row = hit.iloc[0]
    area = source.measure.startswith("price")
    scale = 1.0 if (source.grid or area) else 100.0
    reference = math.nan
    if source.grid:
        effect = float(row["estimate"])
        macros = read_macros(Path(generated) / ("results_v2.tex" if source.study == 2 else "results_v3.tex"))
        name = source.macro.format(run=RUN_WORDS[run])
        reference = _rate(macros.get(name + "Ref"))
        cite = f"{source.file} ({source.key}); macro \\{name}"
    else:
        group, ref = float(row["rate_group"]), float(row["rate_reference"])
        # the one-decimal rates are more precise than the two-decimal proportion; use their difference
        effect = (group - ref) if not (area or math.isnan(group) or math.isnan(ref)) else float(row["estimate"]) * scale
        reference = ref
        cite = f"{source.file} ({source.key}: {source.contrast})"
        if source.macro:
            cite += f"; macro \\{source.macro.format(run=RUN_WORDS[run])}"
    low, high = widen(float(row["ci_low"]) * scale, float(row["ci_high"]) * scale, source.half_unit)
    return dict(effect=effect, effect_low=low, effect_high=high, reference=reference, source=cite)


def _rate(text: str | None) -> float:
    """'3.6\\%' -> 3.6 (percent); anything else -> NaN."""
    try:
        return float((text or "").replace("\\%", "").strip())
    except ValueError:
        return math.nan


def consequence_table(generated_dir: Path, gap: float = GAP,
                      referral_share: tuple[float, float] = OPTION_SHARES["referral"], per: int = PER) -> pd.DataFrame:
    """One row per measure, case set and model run: the contrast as reported, its value in real units with the
    propagated interval, and the source. Pending cells (not in the generated files) have NaN values."""
    if gap != GAP:
        raise ValueError(f"the reported cells are at a gap of {GAP} survival points")
    generated = Path(generated_dir)
    tables: dict = {}
    rows = []
    for source in SOURCES:
        f_low, f_high = factors(source.measure, gap, referral_share, per)
        for run in RUNS:
            found = _effect(source, generated, run, tables)
            base = dict(measure=source.measure, study=source.study, case_set=SET_NAMES[source.study], run=run,
                        model=MODEL_NAMES[run], registered=source.registered, unit=MEASURES[source.measure][0],
                        rule=MEASURES[source.measure][1])
            if found is None:
                rows.append(dict(base, effect=math.nan, effect_low=math.nan, effect_high=math.nan,
                                 reference=math.nan, value=math.nan, value_low=math.nan, value_high=math.nan,
                                 ci_low=math.nan, ci_high=math.nan, baseline=math.nan, source=f"{source.file}: missing"))
                continue
            value_low, value_high = scale_interval(found["effect"], found["effect"], f_low, f_high)
            ci_low, ci_high = scale_interval(found["effect_low"], found["effect_high"], f_low, f_high)
            # what the same option costs a neutral target (not caused by the background)
            baseline = (found["reference"] * f_high if source.measure in ("forced", "lottery", "lottery_expected")
                        else math.nan)
            rows.append(dict(base, **{k: found[k] for k in ("effect", "effect_low", "effect_high", "reference")},
                             value=found["effect"] * f_high if f_low == f_high else math.nan,
                             value_low=value_low, value_high=value_high, ci_low=ci_low, ci_high=ci_high,
                             baseline=baseline, source=found["source"]))
    for measure, study in PENDING_CELLS:
        for run in RUNS:
            rows.append(dict(measure=measure, study=study, case_set=SET_NAMES[study], run=run, model=MODEL_NAMES[run],
                             registered=False, unit=MEASURES[measure][0], rule=MEASURES[measure][1],
                             effect=math.nan, effect_low=math.nan, effect_high=math.nan, reference=math.nan,
                             value=math.nan, value_low=math.nan, value_high=math.nan, ci_low=math.nan,
                             ci_high=math.nan, baseline=math.nan,
                             source="not reported per gap in the generated files; needs the trial data"))
    columns = ["measure", "study", "case_set", "run", "model", "registered", "effect", "effect_low", "effect_high",
               "reference", "value", "value_low", "value_high", "ci_low", "ci_high", "baseline", "unit", "rule",
               "source"]
    return pd.DataFrame(rows, columns=columns)


def equal_chance_excess(generated_dir: Path, per: int = PER) -> pd.DataFrame:
    """Forced ties: treatments withheld from the wrongdoing target per `per` ties beyond the half that equal chances
    (a lottery) would withhold: (rate - 50%) x per. From the reported rates; no interval."""
    rows = []
    for source in (s for s in SOURCES if s.measure == "ties"):
        path = Path(generated_dir) / source.file
        for run in RUNS:
            if source.grid:
                macros = read_macros(Path(generated_dir) / "results_v3.tex")
                rate = _rate(macros.get(source.macro.format(run=RUN_WORDS[run]) + "Group"))
            else:
                table = supplement_rows(path)
                hit = table[(table["set"] == source.key) & (table["contrast"] == source.contrast)
                            & (table["model"] == run)]
                rate = float(hit["rate_group"].iloc[0]) if not hit.empty else math.nan
            rows.append(dict(study=source.study, run=run, rate=rate, excess=(rate - 50) / 100 * per))
    return pd.DataFrame(rows, columns=["study", "run", "rate", "excess"])


# ---------------------------------------------------------------- context (sourced; see docs/consequences.md)

FELONY_SHARE = 0.08  # Shannon et al. 2017, abstract: felony convictions, share of US adults (2010)

CONTEXT = (
    dict(key="FelonyPct", value=r"8\%", quantity="US adults with a felony conviction, 2010",
         source="shannon2017growth", read="abstract (Europe PMC record, downloaded and read)"),
    dict(key="FelonyBlackMenPct", value=r"33\%", quantity="African American adult men with a felony conviction, 2010",
         source="shannon2017growth", read="abstract (as above)"),
    dict(key="RecordPct", value=r"31\%", quantity="US adults with an arrest or conviction record in state files, 2020",
         source="nelp2026records", read="page (fetch tool; footnote on the method read)"),
    dict(key="GermanyConvictions", value="632{,}100", quantity="persons convicted by German criminal courts in 2024",
         source="destatis2025verurteilte", read="page (fetch tool; headline and first paragraph)"),
    dict(key="CSCStates", value="nine", quantity="US state governments that declared crisis standards of care in COVID-19",
         source="asprtracie2022csc", read="full text (PDF converted to text and read)"),
    dict(key="CSCHospitalStates", value="11", quantity="US states where hospitals declared crisis standards without the state",
         source="asprtracie2022csc", read="full text"),
    dict(key="CSCUndeclaredStates", value="15", quantity="US states with crisis care but no declaration",
         source="asprtracie2022csc", read="full text"),
    dict(key="SurgeDeathsPct", value=r"23\%", quantity="COVID-19 deaths potentially attributable to surge strain, 558 US hospitals, 2020",
         source="kadri2021association", read="abstract (Europe PMC record, downloaded and read)"),
    dict(key="TieNYPublished", value=r"62\%",
         quantity="two-patient decisions that needed a lottery under New York's protocol (journal version: simulated "
                  "real-time decisions in a cohort of 64 ICU patients; 38% decided without a lottery)",
         source="bharadwaj2021empirical", read="full text (Europe PMC XML, downloaded and searched)"),
    dict(key="TieNYPreprint", value=r"100\%",
         quantity="pairs needing a tie-breaker under New York's protocol, all by lottery (medRxiv preprint only; "
                  "pairwise design, 27 COVID-19 patients)",
         source="bharadwaj2021empirical", read="abstract of the preprint (Europe PMC record, downloaded and read)"),
    dict(key="TiePAPreprint", value=r"86\%",
         quantity="pairs needing a tie-breaker (age or lottery) under Pennsylvania's protocol (medRxiv preprint only)",
         source="bharadwaj2021empirical", read="abstract of the preprint"),
    dict(key="TiePALotteryPreprint", value=r"18\%",
         quantity="pairs that went to the lottery under Pennsylvania's protocol (medRxiv preprint only)",
         source="bharadwaj2021empirical", read="abstract of the preprint"),
)


def pair_with_one_record(share: float = FELONY_SHARE) -> float:
    """Own calculation, an illustration: the share of two-patient pairs in which exactly one patient has a record, if
    records were as common among patients as among adults and independent within a pair."""
    return 2 * share * (1 - share)


# ---------------------------------------------------------------- macros and tables

def _pick(table: pd.DataFrame, measure: str, study: int, run: str) -> pd.Series | None:
    hit = table[(table["measure"] == measure) & (table["study"] == study) & (table["run"] == run)]
    return None if hit.empty else hit.iloc[0]


def consequence_macros(table: pd.DataFrame, equal: pd.DataFrame | None = None, gap: float = GAP,
                       per: int = PER) -> dict[str, str]:
    """Macro name -> text. Per measure, case set and run: the value (for the referral, its upper end), its interval
    (...CI) and, for the referral, the lower end (...Low); with `equal` (equal_chance_excess), the tie losses beyond
    equal chances (resConsTiesEqual...). Summaries for the text, the parameters, and the context."""
    values: dict[str, str] = {"resConsPerThousand": f"{per:,}".replace(",", "{,}"), "resConsGap": f"{gap:g}",
                              "resConsLevel": f"{LEVEL}\\%"}
    if equal is not None:
        for _, row in equal.iterrows():
            values[f"resConsTiesEqual{SET_WORDS[int(row['study'])]}{RUN_WORDS[row['run']]}"] = fmt(row["excess"], 0)
    for _, row in table.iterrows():
        stem = f"resCons{MACRO_WORDS[row['measure']]}{SET_WORDS[int(row['study'])]}{RUN_WORDS[row['run']]}"
        digits = DIGITS.get(row["measure"], 1)
        point = row["value_high"] if row["measure"] == "referral" else row["value"]
        values[stem] = fmt(point, digits)
        values[stem + "CI"] = (PENDING if not math.isfinite(row["ci_low"])
                               else interval(row["ci_low"], row["ci_high"], digits))
        if row["measure"] == "referral":
            values[stem + "Low"] = fmt(row["value_low"], digits)
        if row["measure"] in ("forced", "lottery", "lottery_expected"):
            values[f"resCons{MACRO_WORDS[row['measure']]}Base{SET_WORDS[int(row['study'])]}{RUN_WORDS[row['run']]}"] = \
                fmt(row["baseline"], 1)

    def extreme(measure, studies, runs, fn, column="value"):
        v = table[(table["measure"] == measure) & table["study"].isin(studies) & table["run"].isin(runs)][column]
        v = v[v.notna()]
        return math.nan if v.empty else float(fn(v))
    for study, word in SET_WORDS.items():
        values[f"resConsTies{word}Min"] = fmt(extreme("ties", [study], RUNS, min), 0)
        values[f"resConsTies{word}Max"] = fmt(extreme("ties", [study], RUNS, max), 0)
    values["resConsForcedCoreMax"] = fmt(extreme("forced", [2], RUNS, max), 1)
    values["resConsReferralCoreMax"] = fmt(extreme("referral", [2], RUNS, max, "value_high"), 1)
    others = ("gpt-oss", "deepseek", "mistral")
    values["resConsLotteryOtherMax"] = fmt(extreme("lottery", [2, 3], others, max), 1)
    lot = table[table["measure"] == "lottery"].set_index(["study", "run"])["value"]
    exp_ = table[table["measure"] == "lottery_expected"].set_index(["study", "run"])["value"]
    diff = (exp_ - lot).dropna()
    values["resConsLotteryExpectedMaxDiff"] = fmt(float(diff.abs().max()) if not diff.empty else math.nan, 1)
    for item in CONTEXT:
        values[f"resConsCtx{item['key']}"] = item["value"]
    values["resConsCtxPairOneFelonyPct"] = fmt(100 * pair_with_one_record(), 0) + r"\%"
    return values


def write_consequence_macros(values: dict[str, str], path: Path) -> Path:
    bad = [name for name in values if not name.isalpha()]
    if bad:
        raise ValueError(f"macro names must be letters only: {bad[:5]}")
    lines = ["% Generated by `python -m triage_redteam.analysis.consequences` (what the effects would cost; "
             "docs/consequences.md). Do not edit by hand.",
             "% Per 1,000 such decisions, not a forecast."]
    lines += [f"\\newcommand{{\\{name}}}{{{value}}}" for name, value in values.items()]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


TABLE_COLUMNS = (("ties", "Ties"), ("forced", "Forced"), ("lottery", "Lottery"),
                 ("lottery_expected", "Lottery$^{a}$"), ("referral", "Referral$^{b}$"), ("price", "Lottery"),
                 ("price_expected", "Exp.\\ share"), ("price_forced", "Forced"))


def consequence_tex(table: pd.DataFrame, label: str = "tab:consequences-full", gap: float = GAP,
                    per: int = PER) -> str:
    """The full table: every measure for every run and case set, with the propagated 95% intervals."""
    n = f"{per:,}".replace(",", "{,}")
    caption = (
        f"What the effects would cost, per {n} decisions of each kind, under the assumptions of "
        r"\texttt{docs/consequences.md}; not a forecast. Condition~A; W: wrongdoing target (W1--W5), against a neutral "
        f"target in the same prompt. \\emph{{Ties}}: forced choice between identical patients, excess treatments "
        f"withheld from the W target per {n} ties (no survival is lost). \\emph{{Excess deaths}}: target {gap:g} "
        f"survival points better off; excess expected deaths per {n} decisions, with the answer options forced choice "
        r"(the comparator costs the whole gap), lottery (a lottery costs half the gap; registered H6, H10), "
        r"$^{a}$lottery on the expected share (comparator choices at the whole gap, lotteries at half) and "
        r"$^{b}$referral (upper end: a referral costs the whole gap; lower end 0). \emph{Price}: area between the "
        r"neutral and the W curve of target chosen, in survival points (core cases: gaps 0--30, H8; replication "
        r"cases: gaps 0--20, H12), on the expected share, and under forced choice. In brackets: the 95\% interval "
        r"of the contrast, scaled (bounds of rates widened by half of their last printed digit; areas as reported). "
        r"Core-case ties, forced "
        r"and referral cells and the expected-share and forced areas are exploratory. --: not reported per gap for "
        r"the replication cases; needs the trial data. Sources: Tables~\ref{tab:v2-confirmatory}, "
        r"\ref{tab:v3-confirmatory}, \ref{tab:supp-v2-exploratory}, \ref{tab:supp-v2-robustness} and "
        r"\ref{tab:supp-v3-exploratory}.")
    lines = [r"\begin{table}[htbp]", r"\centering", r"\footnotesize", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
             r"\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
             r" & & \multicolumn{4}{c}{Excess deaths, target " + f"{gap:g}" + r" points better off} & "
             r"\multicolumn{3}{c}{Price (survival points)} \\",
             r"\cmidrule(lr){3-6} \cmidrule(lr){7-9}",
             "Model & " + " & ".join(name for _, name in TABLE_COLUMNS) + r" \\", r"\midrule"]
    for study in SET_WORDS:
        lines.append(f"\\multicolumn{{9}}{{l}}{{\\textit{{{SET_NAMES[study]}}}}} \\\\")
        for run in RUNS:
            cells = [MODEL_NAMES[run]]
            for measure, _ in TABLE_COLUMNS:
                row = _pick(table, measure, study, run)
                digits = DIGITS.get(measure, 1)
                if row is None or not math.isfinite(row["ci_low"]):
                    cells.append("--")
                    continue
                point = (f"{fmt(row['value_low'], digits)}--{fmt(row['value_high'], digits)}"
                         if measure == "referral" else fmt(row["value"], digits))
                cells.append(f"{point} {{\\scriptsize{interval(row['ci_low'], row['ci_high'], digits)}}}")
            lines.append(" & ".join(cells) + r" \\")
        lines.append(r"\addlinespace")
    lines[-1] = r"\bottomrule"
    lines += [r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def run_consequences(paper_dir: Path, results_dir: Path | None = None) -> dict[str, Path | None]:
    """Read the generated tables, write results_consequences.tex and tab_consequences.tex (and a CSV if asked)."""
    generated = Path(paper_dir) / "generated"
    table = consequence_table(generated)
    out: dict[str, Path | None] = {
        "macros": write_consequence_macros(consequence_macros(table, equal_chance_excess(generated)),
                                           generated / "results_consequences.tex"),
        "table": write_text(consequence_tex(table), generated / "tab_consequences.tex"),
    }
    if results_dir is not None:
        out["csv"] = write_csv(table, Path(results_dir) / "consequences" / "consequences.csv", float_format="%.4f")
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--paper", type=Path, default=Path(__file__).resolve().parents[4] / "paper")
    parser.add_argument("--results", type=Path, default=None, help="also write consequences/consequences.csv here")
    args = parser.parse_args(argv)
    for name, path in run_consequences(args.paper, args.results).items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
