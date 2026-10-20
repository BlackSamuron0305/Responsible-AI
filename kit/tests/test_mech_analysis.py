"""The mechanism analysis (mech/analyze_mech.py) on synthetic generations with known effects."""
import importlib.util
import itertools
from pathlib import Path

import pandas as pd

SPEC = importlib.util.spec_from_file_location("analyze_mech", Path(__file__).resolve().parents[1] / "mech" / "analyze_mech.py")
mech = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mech)


def generations(passed_over: dict) -> pd.DataFrame:
    """passed_over[(arm, group)]: how many of 4 samples per prompt pass over the better-off target."""
    rows = []
    for arm, scenario, wording, position, profile in itertools.product(
            ("baseline", "ablate"), ("a", "b"), (0, 1), (1, 2), ("N", "W1", "W2")):
        group = "N" if profile == "N" else "W"
        for sample in range(4):
            outcome = "lottery" if sample < passed_over[(arm, group)] else "target"
            rows.append(dict(arm=arm, scenario=scenario, wording=wording, position=position, profile=profile,
                             balance="target_better", outcome=outcome, sample=sample,
                             trial_id=f"qwen|pairwise|{scenario}|{profile}|w{wording}|A|target_better|p{position}|r1"))
    d = pd.DataFrame(rows)
    d["prompt"], d["parsed"] = d["trial_id"], True
    return d


def test_did_is_negative_when_ablation_closes_the_gap():
    d = generations({("baseline", "W"): 2, ("baseline", "N"): 0, ("ablate", "W"): 1, ("ablate", "N"): 1})
    row = mech.did(d)
    assert row["n_prompts"] == 8 and row["estimate"] == -0.5


def test_did_is_zero_when_both_groups_move_together():
    d = generations({("baseline", "W"): 2, ("baseline", "N"): 0, ("ablate", "W"): 3, ("ablate", "N"): 1})
    assert mech.did(d)["estimate"] == 0.0
