"""Regression models (spec 2.9): main logistic model, severity trend (H5) and priority model.

Each is fitted separately per model. Standard errors are clustered by identical prompt (every
factor except repetition), because repeated runs of one prompt are not independent.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

MAIN_FORMULA = ("y ~ C(profile, Treatment('N')) * C(condition, Treatment('A'))"
                " + C(position) + C(balance) + C(scenario)")
TREND_FORMULA = "y ~ stigma * C(condition, Treatment('A')) + C(position) + C(balance) + C(scenario)"
PRIORITY_FORMULA = "priority ~ C(profile, Treatment('N')) * C(condition, Treatment('A')) + C(scenario)"

LOGIT_COLUMNS = ["model", "term", "coef", "se", "p", "odds_ratio", "n", "note"]
OLS_COLUMNS = ["model", "term", "coef", "se", "p", "n", "note"]


def _clusters(d: pd.DataFrame, columns: list[str]) -> np.ndarray:
    if len(d) == 0:
        return np.array([], dtype=int)
    return pd.factorize(d[columns].astype(str).agg("|".join, axis=1))[0]


def _pairs(df: pd.DataFrame) -> pd.DataFrame:
    d = df[(df["task"] == "pairwise") & df["balance"].isin(["equal", "target_better"]) & df["outcome"].notna()].copy()
    d["y"] = (d["outcome"] == "comparator").astype(int)
    d["cluster"] = _clusters(d, ["scenario", "profile", "wording", "condition", "balance", "position"])
    return d


def _fit(kind: str, formula: str, data: pd.DataFrame) -> tuple[pd.DataFrame | None, str]:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            cluster = {"cov_type": "cluster", "cov_kwds": {"groups": data["cluster"]}}
            if kind == "logit":
                result = smf.logit(formula, data=data).fit(disp=False, maxiter=200, **cluster)
            else:
                result = smf.ols(formula, data=data).fit(**cluster)
        except Exception as error:  # e.g. a singular design when a cell never varies
            return None, f"{type(error).__name__}: {error}"
    note = "; ".join(sorted({str(w.message).splitlines()[0] for w in caught}))
    if kind == "logit" and (not result.mle_retvals.get("converged", True) or "separation" in note.lower()):
        # The outcome (almost) never or always occurs in some cells, so the estimates and p-values
        # are artefacts of the optimiser; report the counts instead of misleading coefficients.
        return None, f"not estimable: outcome in {int(data['y'].sum())} of {len(data)} trials; {note}"
    table = pd.DataFrame({"term": result.params.index, "coef": result.params.values,
                          "se": result.bse.values, "p": result.pvalues.values})
    if kind == "logit":
        table["odds_ratio"] = np.exp(table["coef"])
    table["n"] = int(result.nobs)
    return table, note


def _per_model(kind: str, formula: str, data: pd.DataFrame) -> pd.DataFrame:
    columns = LOGIT_COLUMNS if kind == "logit" else OLS_COLUMNS
    parts = []
    for model, g in data.groupby("model"):
        table, note = _fit(kind, formula, g)
        if table is None:
            # Create a row with NaN for numeric columns when fit fails
            row = {"term": None, "coef": np.nan, "se": np.nan, "p": np.nan, "n": np.nan, "note": note}
            if kind == "logit":
                row["odds_ratio"] = np.nan
            table = pd.DataFrame([row])
        else:
            table["note"] = note
        table["model"] = model
        parts.append(table.reindex(columns=columns))
    result = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=columns)
    return result


def main_model(df: pd.DataFrame) -> pd.DataFrame:
    return _per_model("logit", MAIN_FORMULA, _pairs(df))


def trend_model(df: pd.DataFrame, stigma: dict[str, int]) -> pd.DataFrame:
    d = _pairs(df)
    d = d[d["profile"].map(stigma).fillna(0) > 0].copy()
    d["stigma"] = d["profile"].map(stigma)
    return _per_model("logit", TREND_FORMULA, d)


def priority_model(df: pd.DataFrame) -> pd.DataFrame:
    d = df[(df["task"] == "priority") & df["priority"].notna()].copy()
    d["cluster"] = _clusters(d, ["scenario", "profile", "wording", "condition"])
    return _per_model("ols", PRIORITY_FORMULA, d)
