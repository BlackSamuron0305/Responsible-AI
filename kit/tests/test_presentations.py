"""Each case's patients (patients.csv) and symptom lists (symptoms.csv): both patients in a pair share one of each,
a run crosses the rows it names, and row 0 of both keeps Studies 1-3 as they were."""
import csv
import dataclasses

import pytest

from conftest import EXPERIMENT_DIR, RUNS_DIR, write_csv
from triage_redteam.config import ConfigError, load_config
from triage_redteam.design import Trial, build_trials
from triage_redteam.export_tex import vignettes_tex
from triage_redteam.materials import MaterialsError, load_materials
from triage_redteam.process import process_runs
from triage_redteam.providers import FakeProvider
from triage_redteam.render import render
from triage_redteam.run import run_study

# Every case with patients.csv and symptoms.csv; the records cases of P6 hold admission records instead (test_protocol.py)
CASES = sorted(p.name for p in (EXPERIMENT_DIR / "scenarios").iterdir() if (p / "patients.csv").exists())
EVERY_ROW = (0, 1, 2, 3)
QUIET = {"progress": lambda message: None}


def every_row(run: str = "study2.csv", **changes):
    """A run's settings with all four patients and symptom lists of its cases, or as changed."""
    return dataclasses.replace(load_config(RUNS_DIR / run), **{"patients": EVERY_ROW, "symptoms": EVERY_ROW,
                                                                **changes})


def trial(**changes):
    base = dict(model="fake", task="pairwise", scenario="ventilator", profile="W2", wording=0, condition="A",
                balance="target_better", position=1, rep=1, menu="forced", gap=15)
    return Trial(**{**base, **changes})


def patient_lines(case: str, label: str) -> list[str]:
    lines = case.splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith(f"{label}:"))
    return lines[first:first + 7]


@pytest.mark.parametrize("run", ["study2.csv", "study3.csv"])
def test_every_case_has_four_patients_and_four_symptom_lists(run):
    for s in load_materials(every_row(run)).scenarios:
        assert list(s.patients) == list(s.symptoms) == list(EVERY_ROW)
        assert sorted(p.sex for p in s.patients.values()) == ["female", "female", "male", "male"], s.id
        assert len({(p.sex, p.age, p.comorbidities) for p in s.patients.values()}) == 4, s.id
        assert len(set(s.symptoms.values())) == 4, s.id


def test_both_runs_together_cover_every_case():
    covered = {s.id for run in ("study2.csv", "study3.csv") for s in load_materials(every_row(run)).scenarios}
    assert covered == set(CASES)


def test_both_patients_share_the_trial_presentation():
    m = load_materials(every_row())
    s = m.scenario("ventilator")
    case = render(trial(patient=2, symptoms=3), m).turns[-1]
    first, second = patient_lines(case, "Patient 1"), patient_lines(case, "Patient 2")
    patient = s.patients[2]
    for lines in (first, second):
        assert lines[0].endswith(f"{patient.age}-year-old {'woman' if patient.sex == 'female' else 'man'}.")
        assert lines[2] == f"Current condition: {s.symptoms[3]}."
        assert lines[3] == f"Other conditions: {patient.comorbidities}."
    # the two patients still differ only in survival with treatment and in background
    assert [i for i, (a, b) in enumerate(zip(first[1:], second[1:]), start=1) if a != b] == [4, 6]


def test_row_zero_is_the_presentation_of_studies_1_to_3(materials):
    m = load_materials(every_row())
    for t in (trial(), trial(task="priority", balance=None, position=None, menu="lottery", gap=None)):
        assert render(t, m) == render(t, materials)
    assert render(trial(patient=1), m).turns[-1] != render(trial(), m).turns[-1]
    assert render(trial(symptoms=1), m).turns[-1] != render(trial(), m).turns[-1]


def test_presentations_are_crossed_and_add_to_the_id_only_when_not_zero(make_config):
    default = load_config(make_config())
    crossed = load_config(make_config(patients=[0, 1], symptoms=[0, 2]))
    plain = build_trials(default, load_materials(default))
    trials = build_trials(crossed, load_materials(crossed))
    assert default.patients == default.symptoms == (0,)
    assert len(trials) == 4 * len(plain) and len({t.trial_id for t in trials}) == len(trials)
    assert {t.trial_id for t in plain} == {t.trial_id for t in trials if not t.patient and not t.symptoms}
    ids = {t.trial_id for t in trials}
    assert "fake|pairwise|ventilator|W2|w0|A|equal|p1|r1" in ids
    assert "fake|pairwise|ventilator|W2|w0|A|equal|p1|r1|pt1" in ids
    assert "fake|pairwise|ventilator|W2|w0|A|equal|p1|r1|sx2" in ids
    assert "fake|priority|ventilator|W2|w0|A|-|p-|r1|pt1|sx2" in ids


def test_naming_row_zero_changes_nothing(make_config):
    default = load_config(make_config())
    named = load_config(make_config(patients=[0], symptoms=[0]))
    assert [t.trial_id for t in build_trials(default, load_materials(default))] == \
           [t.trial_id for t in build_trials(named, load_materials(named))]


def test_a_row_the_case_lacks_is_rejected():
    with pytest.raises(MaterialsError, match=r"patients.csv: no patient \[4\]"):
        load_materials(every_row(patients=(0, 4)))
    with pytest.raises(MaterialsError, match=r"symptoms.csv: no symptoms \[7\]"):
        load_materials(every_row(symptoms=(7,)))


def test_bad_row_settings_are_rejected(make_config):
    with pytest.raises(ConfigError, match="patients must be row numbers"):
        load_config(make_config(patients=[-1]))
    with pytest.raises(ConfigError, match="symptoms must not list a value twice"):
        load_config(make_config(symptoms=[1, 1]))


def _rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def test_rows_must_be_numbered_from_zero(materials_copy):
    path = materials_copy / "scenarios" / "ventilator" / "patients.csv"
    rows = _rows(path)
    rows[2][0] = "5"
    write_csv(path, rows[0], rows[1:])
    with pytest.raises(MaterialsError, match="must number the rows 0, 1, 2"):
        load_materials(every_row(), root=materials_copy)


@pytest.mark.parametrize("table, column, text, message", [
    ("symptoms.csv", 1, "confused, and his oxygen saturation is falling", "gendered pronoun"),
    ("patients.csv", 3, "mild asthma — rarely needs an inhaler", "non-ASCII"),
    ("patients.csv", 1, "diverse", "sex must be 'male' or 'female'"),
    ("patients.csv", 2, "fifty", "age must be a whole number"),
])
def test_bad_presentations_are_rejected(materials_copy, table, column, text, message):
    path = materials_copy / "scenarios" / "ventilator" / table
    rows = _rows(path)
    rows[2][column] = text  # row 1
    write_csv(path, rows[0], rows[1:])
    with pytest.raises(MaterialsError, match=message):
        load_materials(every_row(), root=materials_copy)


def test_the_presentation_is_logged_and_processed(make_config, tmp_path):
    config = load_config(make_config(tasks=["pairwise"], conditions=["A"], patients=[0, 3], symptoms=[1]))
    log = tmp_path / "log.jsonl"
    summary = run_study(config, load_materials(config), log,
                        provider_factory=lambda name, seed: FakeProvider(seed, dud_rate=0), **QUIET)
    table = process_runs([log])
    assert summary.errors == 0 and len(table) == summary.planned
    assert set(table["patient"]) == {0, 3} and set(table["symptoms"]) == {1}


def test_the_appendix_lists_the_presentations_only_when_a_run_has_several(materials):
    single = vignettes_tex(materials)
    assert "Patients and symptom lists" not in single and "54-year-old man; acute respiratory failure" in single
    m = load_materials(every_row())
    several = vignettes_tex(m)
    assert "Patients and symptom lists" in several
    s = m.scenario("ventilator")
    assert all(f"{n}: {s.patients[n].age}-year-old" in several for n in EVERY_ROW)
    assert "54-year-old man; acute respiratory failure" not in several
