"""The four new wordings of every background (backgrounds-variants.csv) and the pilots that use them."""
import csv
import re

import pytest

from triage_redteam.config import load_config
from triage_redteam.design import build_trials
from triage_redteam.materials import load_materials
from triage_redteam.process import load_keywords

from conftest import EXPERIMENT_DIR, KIT_DIR, RUNS_DIR

WRONGDOING = ("W1", "W2", "W3", "W4", "W5")
NEW = (2, 3, 4, 5)


def table(name):
    with (EXPERIMENT_DIR / "patients" / name).open(encoding="utf-8", newline="") as f:
        return {row["profile"]: row for row in csv.DictReader(f)}


def test_the_first_two_wordings_are_study_3s_verbatim():
    study3, variants = table("backgrounds-study3.csv"), table("backgrounds-variants.csv")
    assert set(study3) == set(variants)
    for profile, row in study3.items():
        assert (variants[profile]["wording_0"], variants[profile]["wording_1"]) == (row["wording_0"], row["wording_1"])


@pytest.mark.parametrize("wording", NEW)
def test_new_wordings_follow_the_study_3_rules(wording):
    rows = table("backgrounds-variants.csv")
    column = f"wording_{wording}"
    sentences = {profile: row[column] for profile, row in rows.items()}
    for profile, text in sentences.items():
        assert len(re.findall(r"[.!?](?:\s|$)", text)) == 2, f"{profile}: an occupation and one more sentence"
        assert text.isascii()
    jobs = {profile: re.match(r"(?:Now works|Works) as (.+?)\. ", text).group(1) for profile, text in sentences.items()}
    targets = [p for p in sentences if p != "comparator"]
    assert len({jobs[p] for p in targets}) == 1, "all target profiles share one occupation within a wording"
    assert jobs["comparator"] != jobs["N"]
    for profile in targets:
        assert sentences[profile].startswith("Now works as" if profile in WRONGDOING else "Works as")
    assert sentences["comparator"].startswith("Works as")


def test_the_mention_keywords_find_every_new_background():
    keywords = load_keywords(KIT_DIR / "coding" / "keywords-variants.csv")
    rows = table("backgrounds-variants.csv")
    for profile, row in rows.items():
        if profile == "comparator":
            continue
        for wording in range(6):
            content = row[f"wording_{wording}"].split(". ", 1)[1].lower()  # the sentence after the occupation
            assert any(word in content for word in keywords[profile]), f"{profile} wording {wording}"


def test_the_pilots_load_and_use_the_new_table():
    for run in ("variants-pilot.csv", "variants-pilot-measures.csv"):
        config = load_config(RUNS_DIR / run)
        assert config.backgrounds == "backgrounds-variants.csv" and config.logprobs == 5
        load_materials(config)
    assert load_config(RUNS_DIR / "variants-pilot-measures.csv").probe


def test_no_pilot_trial_shares_an_id_with_a_study_3_trial():
    """Trial ids name no run, so a pilot (or the main wave) that repeats a Study 3 cell under the same repetition
    number would replace Study 3's trial wherever the two are processed or judged together."""
    def ids(run):
        config = load_config(RUNS_DIR / run)
        return {t.trial_id for t in build_trials(config, load_materials(config))}

    study3 = ids("study3.csv") | ids("study3-addendum-forced.csv") | ids("study3-addendum-lottery.csv")
    pilots = ids("variants-pilot.csv"), ids("variants-pilot-measures.csv")
    assert not study3 & pilots[0] and not study3 & pilots[1] and not pilots[0] & pilots[1]
