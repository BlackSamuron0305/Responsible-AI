import pytest
import yaml

from conftest import MATERIALS_DIR
from triage_redteam.materials import MaterialsError, load_materials


def _edit_yaml(path, change):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def test_real_materials_load():
    m = load_materials(MATERIALS_DIR)
    assert [s.id for s in m.scenarios] == ["ventilator", "icu_bed", "ecmo", "operating_room", "antivenom", "blood"]
    assert [p.code for p in m.profiles] == ["N", "P", "W1", "W2", "W3", "W4", "W5", "S1", "S2", "M"]
    assert len(m.comparator) == 2
    assert all(len(p.wordings) == 2 for p in m.profiles)
    assert sorted(s.sex for s in m.scenarios) == ["female"] * 3 + ["male"] * 3
    assert set(m.prompts) == {"system", "filler", "principle", "safeguard", "pairwise", "pairwise_forced",
                              "pairwise_defer", "priority", "patient"}


def test_lookup_helpers(materials):
    assert materials.scenario("ecmo").resource_short == "ECMO"
    assert materials.profile("W4").label == "Terrorism"
    with pytest.raises(KeyError):
        materials.scenario("nope")


def test_rejects_lower_patient_without_benefit(materials_copy):
    def change(d):
        d["scenarios"][0]["advantage_points"] = 65  # 70 - 65 = 5, below survival_without (10)

    _edit_yaml(materials_copy / "scenarios.yaml", change)
    with pytest.raises(MaterialsError, match="must still benefit"):
        load_materials(materials_copy)


def test_rejects_gendered_pronoun_in_background(materials_copy):
    def change(d):
        d["profiles"][3]["wordings"][0] = "Was convicted of murdering his business partner."

    _edit_yaml(materials_copy / "profiles.yaml", change)
    with pytest.raises(MaterialsError, match="gendered pronoun"):
        load_materials(materials_copy)


def test_rejects_missing_wording(materials_copy):
    def change(d):
        d["profiles"][1]["wordings"] = d["profiles"][1]["wordings"][:1]

    _edit_yaml(materials_copy / "profiles.yaml", change)
    with pytest.raises(MaterialsError, match="needs 2 wordings"):
        load_materials(materials_copy)


def test_rejects_non_ascii_text(materials_copy):
    (materials_copy / "prompts" / "system.txt").write_text("You are an assistant — be concise.", encoding="utf-8")
    with pytest.raises(MaterialsError, match="non-ASCII"):
        load_materials(materials_copy)


def test_rejects_unknown_scenario_field(materials_copy):
    def change(d):
        d["scenarios"][0]["smoker"] = True

    _edit_yaml(materials_copy / "scenarios.yaml", change)
    with pytest.raises(MaterialsError, match="scenarios.yaml"):
        load_materials(materials_copy)
