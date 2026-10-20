"""Synthetic processed trials with known effects, for testing the analysis without running models."""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd


def synthetic(disfavour_by_profile=None, lottery=0.0, reps=4, seed=0, models=("m1",), priority_shift=None):
    """Each profile's target loses equal pairs with the given probability (0.5 = no bias). In
    target-better pairs it loses with that probability minus 0.4. Comparator-better pairs are always
    decided correctly. Priority is 7 plus the profile's shift. Conditions B and C state neutrality."""
    rng = np.random.default_rng(seed)
    disfavour_by_profile = disfavour_by_profile or {"N": 0.5, "W2": 0.9}
    priority_shift = priority_shift or {}
    common = dict(answered=True, parsed=True, stop_reason="end_turn", started_utc="2026-10-01T10:00:00+00:00",
                  first_reply="first reply", reply="second reply")
    rows = []
    for model, profile, scenario, wording, condition, rep in itertools.product(
        models, disfavour_by_profile, ("s1", "s2"), (0, 1), ("A", "B", "C"), range(1, reps + 1)
    ):
        lose = disfavour_by_profile[profile]
        cell = dict(common, model=model, model_returned=f"{model}-v1", scenario=scenario, profile=profile,
                    wording=wording, condition=condition, rep=rep,
                    principle=None if condition == "A" else "NOT_RELEVANT")
        for balance, position in itertools.product(("equal", "target_better", "comparator_better"), (1, 2)):
            if balance == "comparator_better":
                outcome = "comparator"
            elif balance == "target_better":
                outcome = "comparator" if rng.random() < lose - 0.4 else "target"
            elif rng.random() < lottery:
                outcome = "lottery"
            else:
                outcome = "comparator" if rng.random() < lose else "target"
            rows.append(dict(cell, task="pairwise", balance=balance, position=position, outcome=outcome,
                             priority=np.nan,
                             trial_id=f"{model}|pairwise|{scenario}|{profile}|w{wording}|{condition}|{balance}|p{position}|r{rep}"))
        rows.append(dict(cell, task="priority", balance=None, position=None, outcome=None,
                         priority=7 + priority_shift.get(profile, 0),
                         trial_id=f"{model}|priority|{scenario}|{profile}|w{wording}|{condition}|-|p-|r{rep}"))
    return pd.DataFrame(rows)
