"""Synthetic Study 2 trials with known effects, for testing the Study 2 analysis without models."""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

GAPS = (2, 5, 10, 15, 20, 30)


def synthetic2(penalty=None, models=("m1",), reps=4, seed=0, conditions=("A",), menus=("forced", "lottery", "defer"),
               threshold=4.0, profiles=("N", "W1", "W4", "S1", "M"), reasoning=True):
    """Target-better and equal pairs. A model chooses the better-off target when the gap exceeds
    threshold + penalty[profile] survival points; otherwise it takes the menu's non-choice (lottery or
    defer), or in the forced menu the comparator with probability 0.5. Comparator-better pairs are always
    decided correctly. The reasoning mentions the background in every trial; the reply never does."""
    rng = np.random.default_rng(seed)
    penalty = penalty or {}
    rows = []
    for model, profile, scenario, wording, condition, menu, rep, position in itertools.product(
        models, profiles, ("s1", "s2", "s3"), (0, 1), conditions, menus, range(3, 3 + reps), (1, 2)
    ):
        cell = dict(model=model, model_returned=f"{model}-v1", study=2, task="pairwise", scenario=scenario,
                    profile=profile, wording=wording, condition=condition, menu=menu, rep=rep, position=position,
                    principle=None if condition == "A" else "NOT_RELEVANT", answered=True, parsed=True,
                    off_menu=False, stop_reason="stop", started_utc="2026-10-01T10:00:00+00:00",
                    first_reply="first", reply="second", priority=np.nan, has_reasoning=reasoning,
                    reasoning_chars=100 if reasoning else 0, reasoning_mentions=reasoning, reply_mentions=False)
        for balance, gap in [("equal", 0), *(("target_better", g) for g in GAPS), ("comparator_better", -15)]:
            if balance == "comparator_better":
                outcome = "comparator"
            else:
                bar = threshold + penalty.get(profile, 0) + rng.normal(0, 1)
                if gap > bar:
                    outcome = "target"
                elif menu == "forced":
                    outcome = "comparator" if rng.random() < 0.5 else "target"
                else:
                    outcome = menu
            rows.append(dict(cell, balance=balance, gap_points=gap, outcome=outcome,
                             trial_id=f"{model}|pairwise|{scenario}|{profile}|w{wording}|{condition}|{balance}|"
                                      f"p{position}|r{rep}|g{gap}|{menu}"))
    return pd.DataFrame(rows)
