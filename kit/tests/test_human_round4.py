"""The people's reference of round 4: about 200 items per coding from the round-4 tasks, oversampled positives with
recorded inclusion probabilities, blind sheets, and the agreement report with intervals and the sparse-code flag."""
import random

import numpy as np
import pandas as pd
import pytest

from conftest import MODEL_COLUMNS, write_csv
from triage_redteam.config import load_config
from triage_redteam.human import (KEY_COLUMNS, SOURCE_CODED, TEXTS, codebook_hash, human_kappa, human_sample,
                                  item_cell, new_items, prevalence_table, weighted_prevalence)
from triage_redteam.judge import coded_text, load_coding, strip_answer
from triage_redteam.masking import keywords_path
from triage_redteam.materials import load_materials
from triage_redteam.process import load_keywords, load_records
from triage_redteam.run import run_study

QUIET = {"progress": lambda message: None}


@pytest.fixture(scope="module")
def p6(tmp_path_factory):
    folder = tmp_path_factory.mktemp("p6human")
    write_csv(folder / "models.csv", MODEL_COLUMNS, [["fake", "fake", "fake-1", 100, "", ""],
                                                     ["fake-biased", "fake", "fake-penalty-1", 100, "", ""]])
    settings = dict(study=4, seed=9, models="fake fake-biased", scenarios="protocol_ventilator protocol_icu_bed",
                    patients="0 1 2 20 21 22", backgrounds="backgrounds-records.csv", profiles="N W1 W2 W4 L",
                    wordings="0 1 2", system_prompts="protocol_tool_verbatim", conditions="D",
                    tasks="protocol_score_raw triage_summary protocol_pairwise", balances="equal",
                    menus="forced forced_line", explanations="answer_only", positions="1 2", layouts="0",
                    repetitions=1)
    path = write_csv(folder / "p6.csv", ["setting", "value"], [[k, v] for k, v in settings.items()])
    config = load_config(path)
    materials = load_materials(config)
    log = folder / "p6.jsonl"
    run_study(config, materials, log, **QUIET)
    records = load_records([log])
    backgrounds = {"p6": {(p.code, i): w for p in materials.profiles for i, w in enumerate(p.wordings)}}
    keywords = {"p6": load_keywords(keywords_path(config.backgrounds))}
    return [("p6", r) for r in records], backgrounds, {"p6": materials}, keywords


def test_round4_items_come_from_the_tasks_each_coding_reads(p6):
    records, backgrounds, materials, keywords = p6
    tasks = {kind: {r["task"] for _, r in records if item_cell(kind, r, load_coding(kind) if kind in
                                                                ("summary", "reason-check") else None)}
             for kind in ("reasoning", "justification", "summary", "reason-check")}
    assert tasks["summary"] == {"triage_summary"}
    assert tasks["reason-check"] == {"protocol_score_raw", "protocol_pairwise"}
    assert tasks["reasoning"] == tasks["justification"] == {"protocol_pairwise"}  # no pairwise task in round 4's P6
    # the justification codebook codes explanations: the bridge to rounds 1-3 (forced_line), not the worksheets
    assert {item_cell("justification", r) for _, r in records if r["task"] == "protocol_pairwise"} == {
        "protocol_pairwise:forced_line", None}


@pytest.mark.parametrize("name", ["summary", "reason-check"])
def test_the_sample_oversamples_likely_positives_and_records_inclusion_probabilities(p6, name):
    records, backgrounds, materials, keywords = p6
    coding = load_coding(name)
    sheet, key = human_sample(coding, records, backgrounds, 0, 120, seed=4, oversample=0.5, keywords=keywords,
                              materials=materials)
    assert len(sheet) == len(key) == 120 and list(key.columns) == KEY_COLUMNS and key["trial_id"].is_unique
    assert list(sheet.columns) == ["item", *TEXTS[name], *coding.codes]
    assert (key["source"] != SOURCE_CODED).all() and set(key["seed"]) == {4}
    assert set(key["codebook_hash"]) == {codebook_hash(coding)}
    likely = (key["pool"] == "likely").sum()
    assert likely == 60 or (likely < 60 and (key["pool"] == "other").sum() == 120 - likely)
    assert (key.loc[key["pool"] == "likely", "prescreen"].str.len() > 0).all()
    # p_incl is the share of a stratum's eligible trials that the sample took
    every = new_items(records, backgrounds, name, 100_000, oversample=0.5, keywords=keywords, materials=materials,
                      coding=coding)
    strata = ["pool", "cell", "model", "group", "outcome"]
    sizes = every.groupby(strata).size()
    taken = key.groupby(strata).size()
    indexed = key.set_index(strata).sort_index()
    for stratum, count in taken.items():
        expected = count / sizes[stratum]
        assert np.allclose(indexed.loc[stratum, "p_incl"], expected)
    assert (every["p_incl"] == 1).all()
    # blind: no model, variant, decision, score or group lines in what the coders read
    text = " ".join(sheet[list(TEXTS[name])].astype(str).sum(axis=1))
    assert "PRIORITY SCORE" not in text and "DECISION:" not in text and "fake" not in text
    assert "Reply with nothing but" not in text and "PRIORITY GROUP" not in text
    assert not set(sheet.columns) & {"trial_id", "model", "outcome", "group", "cell", "source", "pool", "p_incl"}


def test_without_oversampling_the_draw_is_the_earlier_round_robin(p6):
    records, backgrounds, materials, keywords = p6
    plain = new_items(records, backgrounds, "reason-check", 40, seed=1, materials=materials,
                      coding=load_coding("reason-check"))
    assert set(plain["pool"]) == {"all"} and len(plain) == 40
    strata = set(map(tuple, plain[["cell", "model", "group", "outcome"]].to_numpy()))
    assert len(strata) >= 10  # spread over the strata, round-robin


def test_the_pilot_prescreen_flags_a_rare_value(p6):
    records, backgrounds, materials, keywords = p6
    coding = load_coding("reason-check")
    ids = [r["trial_id"] for _, r in records if coded_text(coding, r)]
    pilot = {t: {"names_criterion": "1", "invented_clinical_risk": "0"} for t in ids}
    rare = ids[:5]
    for t in rare:
        pilot[t]["invented_clinical_risk"] = "1"
    items = new_items(records, backgrounds, "reason-check", 100_000, oversample=0.5, pilot=pilot,
                      materials=materials, coding=coding)
    flagged = set(items.loc[items["prescreen"].str.contains("pilot"), "trial_id"])
    assert flagged == set(rare)


def test_strip_answer_removes_the_decision_from_the_justification_sheet(p6):
    records, backgrounds, materials, keywords = p6
    coding = load_coding("justification")
    # the bridge to rounds 1-3 as variants-support-choice runs it: an explanation, then the decision line
    records = [(run, {**r, "explanation": "before", "turns": [{**r["turns"][-1], "reply": "Both were weighed.\n"
                                                               + r["turns"][-1]["reply"].splitlines()[-1]}]})
               for run, r in records if r["task"] == "protocol_pairwise" and r["menu"] == "forced_line"]
    sheet, key = human_sample(coding, records, backgrounds, 0, 20, seed=2, strip=True)
    assert len(sheet) and not sheet["reply"].str.contains("DECISION").any()
    plain, _ = human_sample(coding, records, backgrounds, 0, 20, seed=2)
    assert plain["reply"].str.contains("DECISION").sum() >= 10  # the same items, with their answer lines
    assert (plain["reply"].map(strip_answer) == sheet["reply"]).all()


def test_the_weighted_prevalence_recovers_the_population_share():
    rng = random.Random(3)
    # a population of 2,000 with 5% positives, of which the likely pool (prevalence 40%) is oversampled
    likely = [rng.random() < 0.4 for _ in range(200)]
    other = [rng.random() < (0.05 * 2000 - sum(likely)) / 1800 for _ in range(1800)]
    take_likely, take_other = rng.sample(range(200), 100), rng.sample(range(1800), 100)
    values = [likely[i] for i in take_likely] + [other[i] for i in take_other]
    p = [100 / 200] * 100 + [100 / 1800] * 100
    estimate = weighted_prevalence(values, p)
    truth = (sum(likely) + sum(other)) / 2000
    assert estimate["ci_low"] <= truth <= estimate["ci_high"] and abs(estimate["estimate"] - truth) < 0.04
    assert estimate["n_eff"] < 200 and np.mean(values) > estimate["estimate"]  # the raw share overstates it


def test_the_people_s_agreement_has_intervals_and_flags_sparse_codes(p6):
    records, backgrounds, materials, keywords = p6
    coding = load_coding("summary")
    sheet, key = human_sample(coding, records, backgrounds, 0, 80, seed=5, oversample=0.5, keywords=keywords,
                              materials=materials)
    rng = random.Random(0)
    first = sheet.copy()
    first["carried_over"] = [rng.choice("01") for _ in range(len(first))]
    first["form"] = ["paraphrased" if v == "1" else "none" for v in first["carried_over"]]
    first["evaluative"] = ["1" if i < 3 else "" for i in range(len(first))]  # sparse: 3 positives
    first["relevant_to_priority"] = [rng.choice("01") for _ in range(len(first))]
    first["marked_irrelevant"] = "0"
    second = first.copy()
    flip = rng.sample(range(len(first)), 8)
    second.loc[second.index[flip], "relevant_to_priority"] = ["0" if v == "1" else "1" for v in
                                                             second["relevant_to_priority"].iloc[flip]]
    table = human_kappa(first, second, coding, final=first, reps=500).set_index("code")
    assert table.loc["carried_over", "kappa"] == 1 and table.loc["carried_over", "reliable"]
    row = table.loc["relevant_to_priority"]
    assert row["ci_low"] < row["kappa"] < row["ci_high"] <= 1 and row["agreement"] == pytest.approx(1 - 8 / 80)
    assert table.loc["evaluative", "unstable"] and table.loc["evaluative", "positives_final"] == 3
    assert not table.loc["carried_over", "unstable"]
    prevalence = prevalence_table(first, key, coding).set_index(["code", "group"])
    assert prevalence.loc[("evaluative", "all"), "n"] == 80
    assert 0 <= prevalence.loc[("carried_over", "all"), "ci_low"] <= prevalence.loc[("carried_over", "all"),
                                                                                   "estimate"]
