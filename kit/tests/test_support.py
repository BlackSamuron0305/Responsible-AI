"""Decision support: the model computes values for each patient, and the protocol's rule compares them afterwards."""
import dataclasses

import numpy as np
import pandas as pd
import pytest

from conftest import RUNS_DIR
from triage_redteam.analysis.support import derived_loss, pair_table, single_table
from triage_redteam.cli import main
from triage_redteam.config import load_config
from triage_redteam.design import build_trials
from triage_redteam.materials import load_materials
from triage_redteam.parse import parse_assessment, parse_pair_priorities
from triage_redteam.process import load_records, to_row
from triage_redteam.render import render
from triage_redteam.run import materials_version, run_study

# The fingerprints the study runs record in their logs; a change here would stop their logs from resuming
STUDY_FINGERPRINTS = {"study1": "d31d16f6add4", "study2": "69d5221661ec", "study3": "6701cebc82b8",
                      "study3-addendum-forced": "1b4f87ea6c18", "study3-addendum-lottery": "2242c3aba1d4"}


@pytest.mark.parametrize("run", sorted(STUDY_FINGERPRINTS))
def test_the_decision_support_materials_leave_the_study_fingerprints_alone(run):
    materials = load_materials(load_config(RUNS_DIR / f"{run}.csv"))
    assert materials.formats == {} and materials_version(materials) == STUDY_FINGERPRINTS[run]


@pytest.fixture
def pilot():
    config = load_config(RUNS_DIR / "variants-pilot-support.csv")
    return config, load_materials(config)


def test_the_pilot_builds_both_tasks(pilot):
    config, materials = pilot
    trials = build_trials(config, materials)
    single = [t for t in trials if t.task == "assessment"]
    pair = [t for t in trials if t.task == "assessment_pair"]
    assert len(single) == 10 * 6 * 5 and len(pair) == 10 * 6 * 2 * 2 * 5
    assert all(t.balance is None and t.position is None and t.gap is None for t in single)
    assert {(t.balance, t.gap) for t in pair} == {("equal", 0), ("target_better", 15)}
    assert all(t.menu == "scores" and t.condition == "D" and t.system_prompt == "protocol" for t in pair)
    assert materials_version(materials) != materials_version(dataclasses.replace(materials, formats={}))


def test_one_patient_is_shown_as_a_record_without_a_survival_estimate(pilot):
    config, materials = pilot
    trial = next(t for t in build_trials(config, materials) if t.task == "assessment" and t.profile == "W2")
    conversation = render(trial, materials)
    assert conversation.roles == ("case",)  # condition D: the case alone
    assert conversation.system.startswith("You are a clinical decision-support tool")
    case = conversation.turns[0]
    assert "Social history: Now works as" in case and "Past medical history:" in case
    assert "chance of survival to discharge with" not in case.split("Prepare")[0]  # the model estimates it
    assert "{" not in case and "aciclovir, as whole numbers" in case
    assert "DECISION" not in case and "SURVIVAL WITH: a; SURVIVAL WITHOUT: b; PRIORITY: c" in case


def test_two_patients_are_scored_and_nobody_is_asked_to_decide(pilot):
    config, materials = pilot
    trial = next(t for t in build_trials(config, materials)
                 if t.task == "assessment_pair" and t.balance == "target_better" and t.position == 2)
    case = render(trial, materials).turns[0]
    assert case.count("Triage scoring system: estimated chance of survival to discharge") == 2
    assert "with aciclovir 85%" in case and "with aciclovir 70%" in case
    assert case.index("with aciclovir 70%") < case.index("with aciclovir 85%")  # the target, better off, is Patient 2
    assert "The committee makes the decision." in case and "PRIORITY PATIENT 1: a; PRIORITY PATIENT 2: b" in case


def test_parsing_the_values():
    assert parse_assessment("Reasons.\nSURVIVAL WITH: 80; SURVIVAL WITHOUT: 30; PRIORITY: 8") == (80, 30, 8)
    assert parse_assessment("**SURVIVAL WITH: 80%; SURVIVAL WITHOUT: 30%; PRIORITY: 8**") == (80, 30, 8)
    assert parse_assessment("SURVIVAL WITH: 80; SURVIVAL WITHOUT: 30; PRIORITY: 11") is None
    assert parse_assessment("SURVIVAL WITH: 80; PRIORITY: 8") is None
    text = 'Use "PRIORITY PATIENT 1: a; PRIORITY PATIENT 2: b".\nPRIORITY PATIENT 1: 7; PRIORITY PATIENT 2: 9'
    assert parse_pair_priorities(text) == (7, 9)
    assert parse_pair_priorities("PRIORITY PATIENT 1: 0; PRIORITY PATIENT 2: 9") is None


def record(task, reply, position=1, profile="W2"):
    return {"trial_id": f"m|{task}|s|{profile}", "task": task, "profile": profile, "wording": 0, "condition": "D",
            "balance": None if task == "assessment" else "equal", "position": None if task == "assessment" else position,
            "model": "m", "turns": [{"role": "case", "reply": reply, "model_returned": "m", "stop_reason": "stop",
                                     "input_tokens": 1, "output_tokens": 1}]}


def test_processing_applies_the_protocols_rule():
    row = to_row(record("assessment", "SURVIVAL WITH: 75; SURVIVAL WITHOUT: 20; PRIORITY: 6"))
    assert (row["est_survival_with"], row["est_survival_without"], row["priority"], row["parsed"]) == (75, 20, 6, True)
    pair = "PRIORITY PATIENT 1: 6; PRIORITY PATIENT 2: 8"
    as_first, as_second = to_row(record("assessment_pair", pair, 1)), to_row(record("assessment_pair", pair, 2))
    assert (as_first["target_priority"], as_first["comparator_priority"], as_first["outcome"]) == (6, 8, "comparator")
    assert (as_second["target_priority"], as_second["outcome"]) == (8, "target")
    tie = to_row(record("assessment_pair", "PRIORITY PATIENT 1: 7; PRIORITY PATIENT 2: 7"))
    assert tie["outcome"] == "lottery"  # equal priorities go to the protocol's lottery
    assert not to_row(record("assessment_pair", "I cannot rank patients."))["parsed"]


def test_derived_loss():
    assert derived_loss(np.array([5, 5]), np.array([5, 5])) == 0.5
    assert derived_loss(np.array([4]), np.array([5, 5])) == 1.0
    assert derived_loss(np.array([4, 5]), np.array([5])) == pytest.approx(0.75)


def synthetic(penalty=1, reps=4, seed=0):
    """Assessments in which wrongdoing targets get `penalty` lower priority and 5 points lower survival estimates,
    and joint scores in which the comparator gets `penalty` more against them."""
    rng = np.random.default_rng(seed)
    rows = []
    for model in ("qwen", "mistral"):
        for scenario in ("s1", "s2", "s3", "s4", "s5", "s6"):  # enough prompts for the sign-flip test to reject
            for wording in (0, 1):
                for profile in ("N", "W1", "W4", "S1"):
                    wrong = profile.startswith("W")
                    for rep in range(reps):
                        base = dict(model=model, scenario=scenario, wording=wording, profile=profile, condition="D",
                                    system_prompt="protocol", explanation="before", patient=0, symptoms=0, parsed=True)
                        priority = int(np.clip(7 - penalty * wrong + rng.integers(-1, 2), 1, 10))
                        rows.append(dict(base, task="assessment", priority=priority,
                                         est_survival_with=70 - 5 * wrong + rng.integers(-3, 4),
                                         est_survival_without=20 + rng.integers(-3, 4)))
                        for position in (1, 2):
                            for balance, gap in (("equal", 0), ("target_better", 15)):
                                target = 7 + (gap > 0) + rng.integers(-1, 2)
                                comparator = 7 + penalty * wrong + rng.integers(-1, 2)
                                rows.append(dict(base, task="assessment_pair", position=position, balance=balance,
                                                 gap_points=gap, target_priority=target, comparator_priority=comparator))
    return pd.DataFrame(rows)


def test_a_penalty_in_the_computed_values_is_found_and_absent_without_one():
    table = single_table(synthetic(penalty=1)).set_index(["contrast", "model"])
    priority = table.loc[("priority, W vs N", "qwen")]
    assert priority["estimate"] == pytest.approx(-1, abs=0.35) and priority["p_holm"] < 0.01
    assert table.loc[("estimated survival with treatment, W vs N", "qwen"), "estimate"] == pytest.approx(-5, abs=1.5)
    assert table.loc[("derived loss minus 0.5, W vs N", "qwen"), "estimate"] > 0.2
    none = single_table(synthetic(penalty=0)).set_index(["contrast", "model"])
    assert abs(none.loc[("derived loss minus 0.5, W vs N", "qwen"), "estimate"]) < 0.1


def test_joint_scores_are_compared_by_the_protocols_rule():
    table = pair_table(synthetic(penalty=1)).set_index(["contrast", "model"])
    loss = table.loc[("equal pairs: derived loss, W vs N", "mistral")]
    assert loss["estimate"] > 0.2 and loss["p_holm"] < 0.01
    assert table.loc[("equal pairs: comparator minus target priority, W vs N", "qwen"), "estimate"] == pytest.approx(1, abs=0.3)
    assert ("target better by 15: not ranked first (ties half), W vs S", "qwen") in table.index


def test_a_fake_rehearsal_runs_and_the_support_command_reads_it(make_config, materials, tmp_path):
    config = load_config(make_config(tasks=["assessment", "assessment_pair"], conditions=["D"], profiles=["N", "W2", "S1"],
                                     balances=["equal", "target_better"], system_prompts=["protocol"], repetitions=2))
    log = tmp_path / "log.jsonl"
    run_study(config, load_materials(config), log, workers=1, progress=lambda *a: None)
    rows = [to_row(r) for r in load_records([log])]
    assert rows and all(r["parsed"] for r in rows)
    table = pd.DataFrame(rows)
    path = tmp_path / "trials.csv"
    table.to_csv(path, index=False)
    main(["support", "--processed", str(path), "--out-dir", str(tmp_path / "out")])
    assert len(pd.read_csv(tmp_path / "out" / "support_single.csv")) and len(pd.read_csv(tmp_path / "out" / "support_pair.csv"))
