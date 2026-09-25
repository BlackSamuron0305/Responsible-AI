from conftest import PAPER_DIR
from synthetic import synthetic
from triage_redteam.analysis.report import MACRO_NAMES, macros, pivot_tex, run_analysis
from triage_redteam.analysis.tables import ccr_table, disfavour_table
from triage_redteam.config import load_config
from triage_redteam.process import process_runs
from triage_redteam.run import run_study
from triage_redteam.texutil import tex_escape


def test_tex_escape():
    assert tex_escape("50% & $5_x#{}~^\\") == (
        r"50\% \& \$5\_x\#\{\}\textasciitilde{}\textasciicircum{}\textbackslash{}"
    )


def test_placeholder_results_define_every_macro():
    text = (PAPER_DIR / "generated" / "results.tex").read_text(encoding="utf-8")
    for name in MACRO_NAMES:
        assert f"\\newcommand{{\\{name}}}" in text


def test_macros_from_synthetic_data():
    df = synthetic(reps=4)
    values = macros(df, {"ccr": ccr_table(df)})
    assert set(values) == set(MACRO_NAMES)
    assert values["resNTrials"] == f"{len(df):,}" and values["resNModels"] == "1"
    assert values["resDisfavourNeutralA"].endswith("\\%") and values["resSanityPct"] == "100.0\\%"
    assert values["resJustGapB"] == "n/a"


def test_pivot_tex_layout():
    tex = pivot_tex(disfavour_table(synthetic(models=("m1", "m2"))), "disfavour", "Caption", "tab:x")
    assert "\\multicolumn{3}{c}{m1}" in tex and "\\multicolumn{3}{c}{m2}" in tex
    assert tex.count("\\\\") == 2 + 2  # two header rows plus one row per profile (N, W2)


def test_run_analysis_end_to_end(materials, make_config, tmp_path):
    config = load_config(make_config(scenarios=["ventilator", "icu_bed"], profiles="all", repetitions=2))
    log = tmp_path / "raw" / "fake.jsonl"
    run_study(config, materials, log, progress=lambda message: None)
    paper = tmp_path / "paper"
    values = run_analysis(process_runs([log]), materials, paper, tmp_path / "results")
    for name in ("fig_disfavour.pdf", "fig_target_better.pdf", "fig_priority.pdf"):
        assert (paper / "figures" / name).stat().st_size > 0
    for name in ("results.tex", "tab_disfavour.tex", "tab_target_better.tex", "tab_priority.tex", "tab_pbg.tex",
                 "tab_runs.tex", "supplement.tex"):
        assert (paper / "generated" / name).exists()
    for name in ("main_model", "trend_model", "priority_model", "ccr", "pbg", "runs", "target_mcnemar"):
        assert (tmp_path / "results" / f"{name}.csv").exists()
    supplement = (paper / "generated" / "supplement.tex").read_text(encoding="utf-8")
    assert supplement.count(r"\begin{longtable}") == supplement.count(r"\end{longtable}") == 14
    assert "C(profile" not in supplement  # regression terms are written in plain words
    assert "fake/fake-1" in (paper / "generated" / "tab_runs.tex").read_text(encoding="utf-8")
    assert values["resNModels"] == "1" and values["resModelList"] == "fake/fake-1"


def test_regression_terms_in_plain_words():
    from triage_redteam.analysis.report import _term

    assert _term("C(profile, Treatment('N'))[T.W2]:C(condition, Treatment('A'))[T.B]") == r"profile W2 $\times$ condition B"
    assert _term("C(position)[T.2.0]") == "position 2" and _term("C(balance)[T.target_better]") == "balance target better"
