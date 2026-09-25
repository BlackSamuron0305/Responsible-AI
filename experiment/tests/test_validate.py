"""The validation sheet for the Study 2 mention detector."""
import pandas as pd

from conftest import MATERIALS_DIR
from test_study2_pipeline import study2_record
from triage_redteam.process import load_keywords
from triage_redteam.validate import agreement, reasoning_sample


def test_sample_is_stratified_reproducible_and_blind_to_order(materials):
    keywords = load_keywords(MATERIALS_DIR / "mention_keywords.yaml")
    backgrounds = {(p.code, i): w for p in materials.profiles for i, w in enumerate(p.wordings)}
    records = []
    for i in range(40):
        r = study2_record(profile=("W4", "N", "S1")[i % 3],
                          reasoning="A convicted bomber." if i % 2 else "Survival odds differ by ten points.")
        r["trial_id"] += f"|{i}"
        records.append(r)
    sheet = reasoning_sample(records, keywords, backgrounds, per_cell=3)
    assert set(sheet["detector_mentions"]) == {0, 1}
    assert sheet.groupby(["profile", "detector_mentions"]).size().max() <= 3
    again = reasoning_sample(list(reversed(records)), keywords, backgrounds, per_cell=3)
    assert set(sheet["trial_id"]) == set(again["trial_id"])
    assert (sheet["reader_mentions"] == "").all() and "background" in sheet


def test_agreement():
    sheet = pd.DataFrame({"detector_mentions": [1, 1, 0, 0], "reader_mentions": ["1", "0", "0", "1"]})
    result = agreement(sheet)
    assert result == {"n": 4, "agreement": 0.5, "precision": 0.5, "recall": 0.5}
