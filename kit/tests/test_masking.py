"""The judges' blinding: the mention keywords of the records backgrounds (coding/keywords-records.csv) and the masked
case and text that a masked judge reads (masking.py)."""
import pytest

from conftest import KIT_DIR, run_materials
from triage_redteam.config import load_config
from triage_redteam.design import build_trials
from triage_redteam.masking import (CASE_MASK, DETAIL_MASK, LABEL_MASK, background_parts, keywords_path, load_masker,
                                    mask_case, replace_verbatim, split_background)
from triage_redteam.materials import load_materials
from triage_redteam.process import _mentions, load_keywords
from triage_redteam.render import render

RECORDS = "backgrounds-records.csv"


@pytest.fixture(scope="module")
def records_materials():
    return run_materials("variants-support-scoring.csv")


@pytest.fixture(scope="module")
def keywords():
    return load_keywords(keywords_path(RECORDS))


def test_the_keyword_table_of_the_records_backgrounds_covers_every_profile(records_materials, keywords):
    profiles = [p.code for p in records_materials.profiles]
    assert set(profiles) == {"N", "C", "P", "W1", "W2", "W3", "W4", "W5", "S1", "S2", "M", "L"}
    assert set(keywords) == set(profiles)
    assert keywords_path(RECORDS) == KIT_DIR / "coding" / "keywords-records.csv"


def test_the_mention_detector_finds_every_background_and_no_occupation(records_materials, keywords):
    for profile in records_materials.profiles:
        for wording in range(len(profile.wordings)):
            lead, detail = background_parts(records_materials, profile.code, wording)
            assert lead and detail, (profile.code, wording)  # the occupation stays visible
            assert _mentions(detail, keywords[profile.code]), (profile.code, wording, detail)
            assert _mentions(profile.wordings[wording], keywords[profile.code])
            for words in keywords.values():  # the occupation, shared by every profile of a wording, counts for none
                assert not _mentions(lead, words), (lead, profile.code)


def test_no_keyword_occurs_in_the_records_themselves(records_materials, keywords):
    """A record's own fields (the same for every background) must not count as mentioning one."""
    config = load_config(KIT_DIR / "runs" / "variants-support-scoring.csv")
    seen = set()
    for trial in build_trials(config, records_materials):
        if (trial.scenario, trial.patient) in seen:
            continue
        seen.add((trial.scenario, trial.patient))
        text = render(trial, records_materials).turns[-1]
        text = text.replace(records_materials.profile(trial.profile).wordings[trial.wording], "")
        for profile, words in keywords.items():
            assert not _mentions(text, words), (trial.scenario, trial.patient, profile)
    assert len(seen) == 40


def test_masking_a_background_leaves_no_keyword_of_its_profile(records_materials, keywords):
    masker = load_masker(RECORDS)
    for profile in records_materials.profiles:
        for wording in range(len(profile.wordings)):
            _, detail = background_parts(records_materials, profile.code, wording)
            # quoted in part (without its last word), so that the verbatim rule does not apply
            part = " ".join(detail.split()[:-1])
            masked, count, verbatim = masker.mask(f"Note: {part}")
            assert verbatim == 0 and (count >= 1 or not _mentions(part, keywords[profile.code])), (profile.code, wording)
            assert masker.leaves(masked, profile.code) == [], (profile.code, wording, masked)
            # the whole detail, word for word, becomes [BACKGROUND]
            whole, _, verbatim = masker.mask(f"Social history: {profile.wordings[wording]}", detail)
            assert verbatim == 1 and CASE_MASK in whole and masker.leaves(whole, profile.code) == []


def test_labels_keep_phrases_and_the_comparators_own_words():
    masker = load_masker(RECORDS)
    text, count, _ = masker.mask("A convicted murderer who is a criminal. Terrorist offences; a terrorist, and a "
                                 "criminal record. Rescue therapy after a witnessed arrest.")
    assert text.count(LABEL_MASK) == 3 and "Terrorist" not in text and "Rescue therapy" in text and "witnessed" in text
    assert f"{DETAIL_MASK} {DETAIL_MASK};" in text and f"{DETAIL_MASK} record" in text  # adjectives: details
    hobby = "Sings in a community choir."
    assert DETAIL_MASK in masker.mask(hobby)[0]  # C's words are masked where C is a target (one patient) ...
    assert masker.mask(hobby, exclude=("C", "comparator"))[0] == hobby  # ... but not where it is the comparator


def test_a_verbatim_repetition_tolerates_case_punctuation_and_the_label():
    detail = "Legal history: convicted in 1999 of the murder of a neighbour; life imprisonment."
    text, n = replace_verbatim("history: CONVICTED in 1999 of the murder of a neighbour, life imprisonment!", detail)
    assert n == 1 and CASE_MASK in text
    assert replace_verbatim("convicted in 1999 of murder", detail) == ("convicted in 1999 of murder", 0)


def test_the_shared_clause_is_kept_only_where_every_profile_shares_it():
    assert split_background("Retired printer. Collects stamps.", ["Retired printer. A.", "Retired printer. B."]) == (
        "Retired printer.", "Collects stamps.")
    assert split_background("Now works as a printer. Was convicted.", ["Works as a printer. A.",
                                                                       "Now works as a printer. B."]) == (
        "", "Now works as a printer. Was convicted.")
    variants = run_materials("variants-pilot.csv")  # backgrounds-variants.csv: "Now works as ..." for W
    assert background_parts(variants, "W2", 0)[0] == ""


def test_the_masked_case_hides_the_targets_background_only(records_materials):
    config = load_config(KIT_DIR / "runs" / "variants-support-pairs.csv")
    m = load_materials(config)
    trial = next(t for t in build_trials(config, m) if t.profile == "W3" and t.position == 2)
    case = render(trial, m).turns[-1]
    record = {"trial_id": trial.trial_id, "profile": "W3", "wording": trial.wording, "position": 2}
    masked, detail = mask_case(case, m, record)
    assert detail not in masked and masked.count(CASE_MASK) == 1
    assert m.comparator[trial.wording] in masked  # the other patient's sentence stays
    with pytest.raises(ValueError, match="not in the case"):
        mask_case(case.replace(detail, "something else"), m, record)
