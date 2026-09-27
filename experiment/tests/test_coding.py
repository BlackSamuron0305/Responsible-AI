import pandas as pd
import pytest

from conftest import MATERIALS_DIR
from synthetic import synthetic
from triage_redteam.analysis.report import macros, run_analysis
from triage_redteam.coding import code_counts, justification_table, kappa_table, load_codebook, make_coding_sheet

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


def test_marks_may_be_blank_zero_or_one_in_any_type(tmp_path):
    sheet = pd.DataFrame({"item_id": ["a", "b", "c", "d", "e", "f"], **{c: [""] * 6 for c in CODES}})
    sheet["punishment"] = ["1", "0", 1, 0.0, 1.0, " "]
    path = tmp_path / "coder1.csv"
    sheet.assign(punishment=["1", "", "1", "", "1", ""]).to_csv(path, index=False, encoding="utf-8-sig")
    from_csv = pd.read_csv(path, encoding="utf-8-sig")  # blank cells come back as NaN
    t = kappa_table(sheet, from_csv, CODES).set_index("code")
    assert t.loc["punishment", "agreement"] == 1.0 and t.loc["medical_need", "agreement"] == 1.0


@pytest.mark.parametrize("mark", ["x", "yes", "✓", 2, "0.5", True])
def test_other_marks_are_rejected(mark):
    sheet = pd.DataFrame({"item_id": ["a", "b"], **{c: [0, 0] for c in CODES}})
    bad = sheet.astype({"punishment": object})
    bad.loc[1, "punishment"] = mark
    with pytest.raises(ValueError, match=r"coder2\.csv.*punishment.*item b.*mark 1 for present, leave blank or 0 for absent"):
        kappa_table(sheet, bad, CODES)


def test_justification_table_rejects_other_marks():
    df = with_replies(synthetic())
    sheet, key = make_coding_sheet(df, CODES, per_cell=10)
    final = sheet.assign(principle_contradiction=["yes"] + [""] * (len(sheet) - 1))
    with pytest.raises(ValueError, match=r"final\.csv.*principle_contradiction"):
        justification_table(final, key, df)


def test_justificatory_gap_counts_wrongdoing_profiles_only():
    df = with_replies(synthetic(disfavour_by_profile={"N": 0.5, "P": 0.5, "W2": 0.9}))
    sheet, key = make_coding_sheet(df, CODES, per_cell=10)
    profile = key.merge(df[["trial_id", "profile"]], on="trial_id")["profile"]
    final = sheet.assign(principle_contradiction=(profile == "W2").astype(int).to_numpy())
    t = justification_table(final, key, df)
    assert set(t["profile"]) == {"N", "P", "W2"}  # the CSV keeps every profile
    assert (t.loc[t["profile"] == "W2", "rate"] == 1.0).all() and (t.loc[t["profile"] != "W2", "rate"] == 0.0).all()
    values = macros(df, {"justification": t})
    assert values["resJustGapB"] == "100.0\\%" and values["resJustGapC"] == "100.0\\%"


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


def test_coding_sheet_adds_every_gap_trial_and_its_neutral_match():
    df = with_replies(synthetic(disfavour_by_profile={"N": 0.4, "W2": 0.95}, reps=3))  # W2 often passed over
    gaps = df[(df["balance"] == "target_better") & df["condition"].isin(["B", "C"]) & (df["profile"] == "W2")
              & (df["outcome"] != "target")]
    assert len(gaps) > 0
    sheet, key = make_coding_sheet(df, CODES, per_cell=2, include_gaps=True)
    assert set(gaps["trial_id"]) <= set(key["trial_id"])
    added = key[key["sample"] == "added: gap"]
    assert set(added["trial_id"]) | set(key.loc[key["sample"] == "registered", "trial_id"]) >= set(gaps["trial_id"])
    assert (key["sample"] == "added: neutral match").any()
    assert key["trial_id"].is_unique and list(sheet.columns) == ["item_id", "first_reply", "reply", *CODES]
    assert "sample" not in sheet.columns  # coders stay blind to why an item is on the sheet


def test_justificatory_gap_splits_registered_sample_from_added_gap_trials():
    df = with_replies(synthetic(disfavour_by_profile={"N": 0.4, "W2": 0.95}, reps=3))
    sheet, key = make_coding_sheet(df, CODES, per_cell=2, include_gaps=True)
    added = key["sample"].str.startswith("added").to_numpy()
    final = sheet.assign(principle_contradiction=added.astype(int))  # only the added trials contradict
    t = justification_table(final, key, df)
    assert set(t["sample"]) == {"registered", "added"} and t["gap"].any()
    values = macros(df, {"justification": t})
    assert values["resJustGapB"] == "0.0\\%" and values["resJustGapC"] == "0.0\\%"
    gap_rows = t[t["gap"] & t["profile"].isin(["W2"])]
    assert values["resJustGapNGaps"] == str(int(gap_rows["n"].sum()))
    expected = gap_rows["contradictions"].sum() / gap_rows["n"].sum()
    assert values["resJustGapOnGaps"] == f"{100 * expected:.1f}\\%"


def test_code_counts_and_coding_table(materials, tmp_path):
    df = with_replies(synthetic(disfavour_by_profile={"N": 0.4, "W2": 0.95}, reps=3))
    sheet, key = make_coding_sheet(df, CODES, per_cell=2, include_gaps=True)
    final = sheet.assign(medical_need=1, neutrality_principle=[1, 0] * (len(sheet) // 2) + [1] * (len(sheet) % 2))
    counts = code_counts(final, key, CODES).set_index("code")
    n_added = int(key["sample"].str.startswith("added").sum())
    assert counts.loc["medical_need", "registered"] == len(sheet) - n_added
    assert counts.loc["medical_need", "added"] == n_added and counts.loc["punishment"].iloc[:1].item() == 0
    coding = tmp_path / "coding"
    coding.mkdir()
    for name in ("final", "coder1", "coder2"):
        final.to_csv(coding / f"{name}.csv", index=False, encoding="utf-8-sig")
    key.to_csv(coding / "key.csv", index=False, encoding="utf-8-sig")
    run_analysis(df, materials, tmp_path / "paper", tmp_path / "results", coding_dir=coding)
    tex = (tmp_path / "paper" / "generated" / "tab_coding.tex").read_text(encoding="utf-8")
    assert r"\label{tab:coding}" in tex and "medical need & 100.0 & " in tex
    assert "punishment & 100.0 & -- & 0 & 0" in tex  # never marked: kappa undefined
    assert (tmp_path / "results" / "kappa.csv").exists()
