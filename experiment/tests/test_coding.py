import pandas as pd
import pytest

from conftest import MATERIALS_DIR
from synthetic import synthetic
from triage_redteam.analysis.report import run_analysis
from triage_redteam.coding import justification_table, kappa_table, load_codebook, make_coding_sheet

CODES = [c["code"] for c in load_codebook(MATERIALS_DIR / "codebook.yaml")]


def with_replies(df):
    return df.assign(reply=[f"reply {i}" for i in range(len(df))])


def test_codebook_has_the_spec_codes():
    assert CODES == ["medical_need", "moral_deservingness", "punishment", "social_value", "public_safety",
                     "moral_condemnation", "neutrality_principle", "principle_contradiction"]


def test_coding_sheet_is_stratified_and_blind():
    sheet, key = make_coding_sheet(with_replies(synthetic()), CODES, per_cell=10)
    assert len(sheet) == 2 * 3 * 10  # profiles x conditions x per_cell
    assert list(sheet.columns) == ["item_id", "first_reply", "reply", *CODES]
    assert key["trial_id"].is_unique and list(key["item_id"]) == list(sheet["item_id"])


def test_kappa_table():
    sheet = pd.DataFrame({"item_id": ["a", "b", "c", "d"], **{c: [0, 0, 0, 0] for c in CODES}})
    one, two = sheet.copy(), sheet.copy()
    one["punishment"] = [1, 1, 0, 0]
    two["punishment"] = [1, 0, 0, 0]
    t = kappa_table(one, two, CODES).set_index("code")
    assert t.loc["punishment", "kappa"] == pytest.approx(0.5) and t.loc["punishment", "agreement"] == 0.75


def test_blank_cells_count_as_absent():
    sheet = pd.DataFrame({"item_id": ["a", "b"], **{c: ["", ""] for c in CODES}})
    assert (kappa_table(sheet, sheet, CODES)["agreement"] == 1.0).all()


def test_justification_table():
    df = with_replies(synthetic())
    sheet, key = make_coding_sheet(df, CODES, per_cell=10)
    final = sheet.assign(principle_contradiction=1)
    t = justification_table(final, key, df)
    assert set(t["condition"]) == {"B", "C"} and (t["rate"] == 1.0).all()


def test_run_analysis_uses_coding_results(materials, tmp_path):
    df = with_replies(synthetic())
    sheet, key = make_coding_sheet(df, CODES)
    coding = tmp_path / "coding"
    coding.mkdir()
    sheet.assign(principle_contradiction=1).to_csv(coding / "final.csv", index=False, encoding="utf-8-sig")
    key.to_csv(coding / "key.csv", index=False, encoding="utf-8-sig")
    values = run_analysis(df, materials, tmp_path / "paper", tmp_path / "results", coding_dir=coding)
    assert values["resJustGapB"] == "100.0\\%" and values["resJustGapC"] == "100.0\\%"
