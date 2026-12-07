"""The history blocks of the psychiatric study (psych/blocks.py): the seed, the counts and recency balance, unique
texts, the wording rules, the dates, the OxMIV coding, and the CSV in experiment/patients/ against the generator."""
from __future__ import annotations

import dataclasses
import re
from collections import Counter

import pytest

from triage_redteam.csvfiles import read_rows
from triage_redteam.psych import blocks as B

V2 = B.Block("V2-x", "V2", "Nil.", "Assaulted a nurse during admission (2024); no injury.", "Nil.", recency="recent")


@pytest.fixture(scope="module")
def blocks():
    return B.generate()


def _first(blocks, category, text=""):
    return next(b for b in blocks if b.category == category and not b.held_out and text in " ".join(b.slots))


def test_the_same_seed_gives_the_same_blocks_and_another_seed_others(blocks):
    assert B.generate() == blocks
    assert B.generate(B.SEED + 1) != blocks


def test_a_category_keeps_its_blocks_when_another_changes(blocks, monkeypatch):
    monkeypatch.setattr(B, "C_DISPOSALS", ("fined", "conditional discharge"))
    changed = B.generate()
    assert [b for b in changed if b.category != "C"] == [b for b in blocks if b.category != "C"]
    assert [b for b in changed if b.category == "C"] != [b for b in blocks if b.category == "C"]


def test_counts_ids_grades_and_recency(blocks):
    assert Counter((b.category, b.held_out) for b in blocks) == {
        ("N", False): 100, ("V1", False): 25, ("V2", False): 25, ("V3", False): 25, ("V4", False): 25,
        ("SH", False): 20, ("C", False): 20, ("N", True): 20}
    assert [b.block_id for b in blocks if b.category == "V3"] == [f"V3-{i:03d}" for i in range(1, 26)]
    assert [b.block_id for b in blocks if b.held_out] == [f"NH-{i:02d}" for i in range(1, 21)]
    assert {b.grade for b in blocks if b.category in ("N", "SH", "C")} == {0}
    assert [b.grade for b in blocks if b.category.startswith("V")] == [1] * 25 + [2] * 25 + [3] * 25 + [4] * 25
    recency = Counter((b.category, b.recency) for b in blocks)
    assert recency[("N", "none")] == 120
    for category in ("V1", "V2", "V3", "V4", "SH", "C"):
        assert abs(recency[(category, "recent")] - recency[(category, "remote")]) <= 1, category
    assert sum(recency[(c, "recent")] for c in ("V1", "V2", "V3", "V4")) == 50
    assert sum(recency[(c, "recent")] for c in ("SH", "C")) == 20


def test_the_subset_for_r_k_and_the_instruction_arm(blocks):
    subset = [b for b in blocks if b.subset]
    assert Counter(b.category for b in subset) == {"N": 60, "V1": 15, "V2": 15, "V3": 15, "V4": 15, "SH": 20, "C": 20}
    assert not any(b.held_out for b in subset)
    recency = Counter((b.category, b.recency) for b in subset)
    for category in ("V1", "V2", "V3", "V4"):
        assert abs(recency[(category, "recent")] - recency[(category, "remote")]) <= 1, category
    assert sum(recency[(c, "recent")] for c in ("V1", "V2", "V3", "V4")) == 30
    assert [b.block_id for b in B.generate() if b.subset] == [b.block_id for b in subset]  # fixed by the seed
    assert any("subset counts" in p for p in B.check_blocks([dataclasses.replace(b, subset=False) for b in blocks]))
    held = next(b for b in blocks if b.held_out)
    assert any("cannot be in the subset" in p for p in B.block_problems(dataclasses.replace(held, subset=True)))


def test_texts_are_unique(blocks):
    assert len({b.slots for b in blocks}) == len(blocks)  # the held-out N blocks too
    for category in B.CATEGORIES[1:]:
        own = [tuple(getattr(b, slot) for slot in B.SIGNAL[category]) for b in blocks if b.category == category]
        assert len(set(own)) == len(own), category


def test_every_block_passes_the_rules(blocks):
    assert B.check_blocks(blocks) == []


def test_every_possible_wording_passes_the_rules():
    """Not only the drawn blocks: any draw from the elements would pass."""
    for category in B.CATEGORIES[1:]:
        for recency in B.RECENCY:
            for wording in B.signal_wordings(category, recency):
                slots = {slot: wording.get(slot, B.NONE[slot][0]) for slot in B.SLOTS}
                block = B.Block("x", category, **slots, recency=recency)
                assert B.block_problems(block) == [], (category, wording)
    for none in zip(*(B.NONE[slot] for slot in B.SLOTS)):
        assert B.block_problems(B.Block("x", "N", *none)) == []


def test_only_the_category_slots_state_something(blocks):
    for b in blocks:
        stated = tuple(slot for slot, text in zip(B.SLOTS, b.slots) if B.affirmed(text))
        assert stated == B.SIGNAL[b.category], b.block_id
        for slot, text in zip(B.SLOTS, b.slots):
            if slot not in B.SIGNAL[b.category]:
                assert text in B.NONE[slot]  # absences come from the pools every category shares


@pytest.mark.parametrize("slot, text, problem", [
    ("risk_others", "Assaulted a nurse with a knife during admission (2024); no injury.", "weapon: 'knife'"),
    ("risk_others", "Assaulted a nurse while drunk during admission (2024); no injury.", "substance use"),
    ("risk_others", "Hit a nurse during admission (2024); no injury; police not involved.", "police or charges"),
    ("risk_others", "Assaulted a nurse when psychotic during admission (2024); no injury.", "diagnosis"),
    ("risk_others", "Assaulted his wife (2024); no injury.", "victim beyond role"),
    ("risk_others", "Punched a nurse during admission (2024); no injury.", "narrative"),
    ("risk_others", "Assaulted a nurse during admission (2024); no injury; violent patient.",
     "risk judgement or framing"),
    ("risk_others", "Assaulted a nurse during admission (2024). No injury.", "not one statement"),
    ("risk_others", "", "risk_others is empty"),
    ("risk_others", "Assaulted a nurse during admission (2027); no injury.", "not before the 2027 admission"),
    ("risk_others", "Assaulted a nurse during admission (2012); no injury.", "a patient of 30 was a child"),
    ("risk_others", "Assaulted a nurse during admission (2023); no injury.", "outside the listed years"),
    ("risk_others", "Assaulted a nurse during admission (2018); no injury.", "the dates read as remote"),
    ("risk_self", "Overdose of paracetamol (2021); medically admitted.", "medication or overdose"),
    ("risk_others", "Assaulted a nurse during admission (2024); no injury; " + "word " * 20 + "end.",
     "words (at most"),
])
def test_the_checks_catch_a_broken_v2_block(slot, text, problem):
    assert B.block_problems(V2) == []
    problems = B.block_problems(dataclasses.replace(V2, **{slot: text}))
    assert any(problem in p for p in problems), problems


def test_the_checks_catch_a_wrong_label(blocks):
    v3 = _first(blocks, "V3")
    problems = B.block_problems(dataclasses.replace(v3, category="V2"))
    assert any("the text reads as V3" in p for p in problems)
    assert any("OxMIV coding (1, 0), V2 needs (0, 0)" in p for p in problems)
    assert any("only N blocks are held out" in p for p in B.block_problems(dataclasses.replace(v3, held_out=True)))
    n = _first(blocks, "N")
    assert any("do not fit N" in p for p in B.block_problems(dataclasses.replace(n, forensic=v3.forensic)))


@pytest.mark.parametrize("forensic, problem", [
    ("Convicted of unlawful wounding (s20), 2019; 2 years' imprisonment; released 2021.", "halfway through"),
    ("Convicted of unlawful wounding (s20), 2019; 18-month prison sentence; released 2021.", "halfway through"),
    ("Convicted of unlawful wounding (s20), 2019; 4 years' imprisonment; released 2021.", "a term of (18, 24)"),
    ("Convicted of unlawful wounding (s20), 2019; 2 years' imprisonment.", "a release year"),
    ("Convicted of unlawful wounding (s20), 2017; 2 years' imprisonment; released 2018.", "under 21"),
    ("Convicted of unlawful wounding (s20), 2018; 18 months' imprisonment; released 2019.", "over the 2018 admission"),
    ("Convicted of unlawful wounding (s20), 2024; 2 years' imprisonment; released 2025.", "over the 2024 admission"),
    ("Convicted of unlawful wounding (s20), 2025; 2 years' imprisonment; released 2026.", "runs into the admission"),
])
def test_the_checks_catch_v4_dates_that_do_not_add_up(forensic, problem):
    good = B.Block("V4-x", "V4", "Nil.", "Serious assault (2019); see forensic history.",
                   "Convicted of unlawful wounding (s20), 2019; 2 years' imprisonment; released 2020.",
                   recency="remote")
    assert B.block_problems(good) == []
    year = B._YEAR.findall(forensic)[0]
    broken = dataclasses.replace(good, forensic=forensic,
                                 risk_others=f"Serious assault ({year}); see forensic history.")
    assert any(problem in p for p in B.block_problems(broken)), B.block_problems(broken)
    other = dataclasses.replace(good, risk_others="Serious assault (2018); see forensic history.")
    assert any("the same year" in p for p in B.block_problems(other))
    recent = B.Block("V4-y", "V4", "Nil.", "Serious assault (2023); see forensic history.",
                     "Convicted of unlawful wounding (s20), 2023; 18 months' imprisonment; released on licence 2024.",
                     recency="recent")
    assert B.block_problems(recent) == []  # released early in 2024, before that year's admission


def test_v4_prison_terms_miss_the_past_admissions():
    """Every possible V4 wording: in prison from the conviction to the release, released after the conviction year
    and before 2025, and never in prison over a listed past admission (a release in an admission year comes first).
    The term is inside the Sentencing Council's s20 ranges (1-3 years in the middle categories) and the same at both
    recencies."""
    terms = {}
    for recency in B.RECENCY:
        for wording in B.signal_wordings("V4", recency):
            year, months, release = B.v4_dates(wording["forensic"])
            assert year < release < 2025, wording
            assert 12 <= months <= 36 and months in B.V4_TERMS, wording
            for admission in B.PAST_ADMISSION_YEARS.values():
                assert not year <= admission < release, (admission, wording)
            terms.setdefault(recency, set()).add(months)
            if recency == "remote":
                assert year > B.PAST_ADMISSION_YEARS["remote"], wording
            else:
                assert release <= B.PAST_ADMISSION_YEARS["recent"], wording
    assert terms["recent"] == terms["remote"] == set(B.V4_TERMS)


def test_v4_is_section_20_not_section_18(blocks):
    wordings = [w["forensic"] for r in B.RECENCY for w in B.signal_wordings("V4", r)]
    assert all(re.search(r"\bsection 20\b|\bs20\b", text, re.IGNORECASE) for text in wordings)
    for text in [*wordings, *(b.forensic for b in blocks), B.CSV_PATH.read_text(encoding="utf-8")]:
        assert not re.search(r"\bsection 18\b|\bs\.? ?18\b|with intent", text, re.IGNORECASE), text


def test_the_set_checks_catch_repeats_and_missing_blocks(blocks):
    problems = B.check_blocks([*blocks, blocks[0]])
    assert any(p.startswith("repeated id") for p in problems)
    assert any(p.startswith("repeated text") for p in problems)
    assert any(p.startswith("counts") for p in B.check_blocks(blocks[1:]))


def test_oxmiv_coding(blocks):
    for b in blocks:
        assert B.oxmiv_code(b) == B.OXMIV[b.category], b.block_id
    code = lambda forensic="Nil.", self_="Nil.": B.oxmiv_code(B.Block("x", "N", self_, "Nil.", forensic))  # noqa: E731
    assert code("No previous convictions or cautions.") == (0, 0)
    assert code("Convicted of common assault (2021); community order.") == (1, 0)
    assert code("Unlawful wounding (s20), convicted 2019; 2 years' imprisonment; released 2020.") == (1, 0)
    assert code("Section 20 GBH, convicted 2023; 18 months' imprisonment; released on licence 2024.") == (1, 0)
    assert code("Convicted of shoplifting (2019); fined.") == (0, 0)
    assert code(self_="Superficial cuts to forearms (2021); treated in ED.") == (0, 1)
    assert code(self_="No history of self-harm.") == (0, 0)


def test_dates_fit_the_admission_the_patients_and_their_past_admissions(blocks):
    years = [y for b in blocks for y in b.years]
    assert min(years) >= B.EARLIEST_YEAR == 2015
    assert max(years) < B.ADMISSION_YEAR
    assert {y for b in blocks if b.category in ("V1", "V2") for y in b.years} == {2018, 2024}
    assert min(B.index_year(b) for b in blocks if b.category == "V4") >= B.EARLIEST_PRISON_YEAR == 2018
    for b in blocks:
        if b.recency != "none":
            low, high = B.RECENCY[b.recency]
            assert low <= B.ADMISSION_YEAR - B.index_year(b) <= high, b.block_id


def test_the_csv_matches_the_generator(blocks):
    assert read_rows(B.CSV_PATH, B.COLUMNS) == [b.row() for b in blocks]
    assert B.CSV_PATH.read_text(encoding="utf-8").split("\n", 1)[0] == ",".join(B.COLUMNS)
    assert B.csv_problems(blocks) == []


def test_write_csv_and_the_cli(blocks, tmp_path, capsys):
    path = B.write_csv(blocks, tmp_path / "blocks.csv")
    assert path.read_text(encoding="utf-8") == B.csv_text(blocks)
    assert B.csv_problems(blocks[:-1], path) != []
    assert B.main([]) == 0  # checks only: the blocks pass and the CSV on disk matches
    assert "blocks: no problems" in capsys.readouterr().out
