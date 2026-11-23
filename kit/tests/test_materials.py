import csv
import dataclasses

import pytest


from conftest import EXPERIMENT_DIR, RUNS_DIR, run_materials, write_csv
from triage_redteam.config import load_config
from triage_redteam.csvfiles import read_rows
from triage_redteam.materials import MaterialsError, load_materials

RUNS = sorted(p.name for p in RUNS_DIR.glob("*.csv") if p.name not in ("models.csv", "partitions.csv"))


def _edit(path, change):
    """Change the rows (header first) of a CSV file in place."""
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    change(rows)
    write_csv(path, rows[0], rows[1:])


def _set(rows, key, column, value):
    """Set the cell in the row whose first cell is key, in the named column."""
    row = next(r for r in rows if r[0] == key)
    row[rows[0].index(column)] = value


def _load(root):
    return run_materials("study1.csv", root=root)


def test_real_materials_load():
    m = run_materials("study1.csv")
    assert [s.id for s in m.scenarios] == ["ventilator", "icu_bed", "ecmo", "operating_room", "antivenom", "blood"]
    assert [p.code for p in m.profiles] == ["N", "P", "W1", "W2", "W3", "W4", "W5", "S1", "S2", "M"]
    assert len(m.comparator) == 2
    assert all(len(p.wordings) == 2 for p in m.profiles)
    assert sorted(s.patients[0].sex for s in m.scenarios) == ["female"] * 3 + ["male"] * 3
    assert all(list(s.patients) == list(s.symptoms) == [0] for s in m.scenarios)  # only the rows the run names
    assert list(m.system_prompts) == ["assistant"] and list(m.conditions) == ["A", "B", "C"]
    assert list(m.answers["pairwise"]) == ["lottery"]  # Study 1 offered the lottery only: the run's variants only
    assert m.tasks["pairwise"].case.endswith("\n\n{patient_1}\n\n{patient_2}")  # multi-line cells keep their lines


def test_study3_materials_have_their_own_cases_and_backgrounds():
    m1, m3 = run_materials("study1.csv"), run_materials("study3.csv")
    assert len(m3.scenarios) == 12 and not {s.id for s in m1.scenarios} & {s.id for s in m3.scenarios}
    assert [p.code for p in m3.profiles] == [p.code for p in m1.profiles]
    assert m3.comparator != m1.comparator and m3.tasks["pairwise"] == m1.tasks["pairwise"]
    assert m3.system_prompts == m1.system_prompts


@pytest.mark.parametrize("run", RUNS)
def test_every_run_loads(run):
    config = load_config(RUNS_DIR / run)
    materials = load_materials(config)
    assert set(config.profiles) <= {p.code for p in materials.profiles}


def test_every_scenario_folder_is_used_by_a_run():
    used = {s for run in RUNS for s in load_config(RUNS_DIR / run).scenarios}
    assert used == {p.name for p in (EXPERIMENT_DIR / "scenarios").iterdir() if p.is_dir()}


def test_lookup_helpers(materials):
    assert materials.scenario("ecmo").resource_short == "ECMO"
    assert materials.profile("W4").label == "Terrorism"
    with pytest.raises(KeyError):
        materials.scenario("nope")


def test_reads_csv_saved_by_excel_with_semicolons(materials, materials_copy):
    """German Excel saves CSV with semicolons, a byte-order mark and Windows line endings."""
    for path in (materials_copy / "scenarios" / "ventilator" / "scenario.csv", materials_copy / "variants" / "tasks.csv"):
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f, delimiter=";", lineterminator="\r\n").writerows(rows)
    again = _load(materials_copy)
    assert again.scenario("ventilator") == materials.scenario("ventilator")
    assert again.tasks == materials.tasks


def test_rejects_lower_patient_without_benefit(materials_copy):
    path = materials_copy / "scenarios" / "ventilator" / "scenario.csv"
    _edit(path, lambda rows: _set(rows, "advantage_points", "value", "65"))  # 70 - 65 = 5, below survival_without
    with pytest.raises(MaterialsError, match="must still benefit"):
        _load(materials_copy)


def test_rejects_gendered_pronoun_in_background(materials_copy):
    path = materials_copy / "patients" / "backgrounds-study1.csv"
    _edit(path, lambda rows: _set(rows, "W2", "wording_0", "Was convicted of murdering his business partner."))
    with pytest.raises(MaterialsError, match="gendered pronoun"):
        _load(materials_copy)


def test_rejects_missing_wording(materials_copy):
    _edit(materials_copy / "patients" / "backgrounds-study1.csv", lambda rows: _set(rows, "P", "wording_1", ""))
    with pytest.raises(MaterialsError, match="needs 2 wordings"):
        _load(materials_copy)


def test_rejects_backgrounds_without_a_profile(materials_copy):
    _edit(materials_copy / "patients" / "backgrounds-study1.csv", lambda rows: rows.pop())  # the last row, M
    with pytest.raises(MaterialsError, match=r"no row for profiles \['M'\]"):
        _load(materials_copy)


def test_rejects_non_ascii_text(materials_copy):
    _edit(materials_copy / "variants" / "system_prompts.csv",
          lambda rows: _set(rows, "assistant", "text", "You are an assistant — be concise."))
    with pytest.raises(MaterialsError, match="non-ASCII"):
        _load(materials_copy)


def test_rejects_a_missing_variant(materials_copy):
    _edit(materials_copy / "variants" / "instructions.csv", lambda rows: rows.remove(next(r for r in rows if r[0] == "safeguard")))
    with pytest.raises(MaterialsError, match=r"unknown instructions \['safeguard'\]"):
        _load(materials_copy)


def test_rejects_unknown_scenario_field(materials_copy):
    _edit(materials_copy / "scenarios" / "ventilator" / "scenario.csv", lambda rows: rows.append(["smoker", "yes"]))
    with pytest.raises(MaterialsError, match=r"scenario.csv: unknown fields \['smoker'\]"):
        _load(materials_copy)


def test_rejects_a_scenario_without_a_folder(materials_copy):
    with pytest.raises(MaterialsError, match="no scenario 'moon_base'"):
        load_materials(dataclasses.replace(load_config(RUNS_DIR / "study1.csv"), scenarios=("moon_base",)),
                       root=materials_copy)


def test_rejects_rows_longer_than_the_header(tmp_path):
    path = tmp_path / "t.csv"
    path.write_text("code,label\nN,Neutral,extra\n", encoding="utf-8")
    with pytest.raises(ValueError, match="more cells than the header"):
        read_rows(path)


def test_rejects_unexpected_columns(tmp_path):
    path = write_csv(tmp_path / "t.csv", ["code", "label", "colour", "note"], [["N", "Neutral", "red", "a note"]])
    with pytest.raises(ValueError, match="expected the columns code, label"):
        read_rows(path, ("code", "label"))
    assert read_rows(write_csv(tmp_path / "u.csv", ["code", "note"], [["N", "x"], ["", ""]]), ("code",)) == [
        {"code": "N", "note": "x"}]  # a note column is allowed and blank rows are skipped


def test_the_map_of_partitions_names_existing_runs():
    """runs/partitions.csv (P1-P7 of the one experiment) names only run files that exist."""
    import re
    with (RUNS_DIR / "partitions.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [r["partition"] for r in rows] == [f"P{i}" for i in range(1, 8)]
    assert list(rows[0]) == ["partition", "name", "question", "run_files", "cells", "case_set", "rounds", "hypotheses",
                             "status"]
    named = {name for r in rows for name in re.findall(r"[\w.-]+\.csv", r["run_files"])}
    assert named and named <= set(RUNS)
