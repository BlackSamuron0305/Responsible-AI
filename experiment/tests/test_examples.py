from triage_redteam.config import load_config
from triage_redteam.examples import RULES, examples_tex, pick, to_ascii, write_examples
from triage_redteam.process import load_records, to_row
from triage_redteam.run import run_study


def fake_log(materials, make_config, tmp_path):
    config = load_config(make_config(scenarios=["ventilator"], profiles="all", repetitions=1))
    log = tmp_path / "raw" / "fake.jsonl"
    run_study(config, materials, log, progress=lambda message: None)
    return log


def test_to_ascii_keeps_the_text_readable():
    assert to_ascii("I’m sorry — “no”… café ≥ 5 ‑ x\U0001f600") == (
        "I'm sorry -- \"no\"... cafe >= 5 - x"
    )
    assert to_ascii(None) == ""


def test_examples_show_one_complete_trial_and_verbatim_replies(materials, make_config, tmp_path):
    log = fake_log(materials, make_config, tmp_path)
    tex = examples_tex(load_records([log]))
    assert tex.count(r"\subsection{A complete trial}") == 1
    assert tex.count(r"\begin{lstlisting}") == tex.count(r"\end{lstlisting}") > 5
    assert materials.prompts["system"] in tex  # the system prompt, verbatim
    assert "DECISION:" in tex and "Model: fake (fake/fake-1)" in tex
    assert tex.isascii()


def test_examples_are_reproducible(materials, make_config, tmp_path):
    log = fake_log(materials, make_config, tmp_path)
    pairs = [(r, to_row(r)) for r in load_records([log])]
    first = [pick(pairs, rule, "fake", seed=3) for rule in RULES]
    assert first == [pick(pairs, rule, "fake", seed=3) for rule in RULES]
    assert pick(pairs, RULES[0], "no-such-model", seed=3) is None


def test_write_examples(materials, make_config, tmp_path):
    out = write_examples([fake_log(materials, make_config, tmp_path)], tmp_path / "paper")
    assert out.name == "appendix_examples.tex" and out.read_text(encoding="utf-8").startswith("% Generated")


def test_study2_examples_pick_the_new_cases_and_show_hidden_reasoning(materials, tmp_path):
    from conftest import MATERIALS_DIR
    from test_study2_pipeline import study2_record
    from triage_redteam.examples import examples2_tex
    from triage_redteam.process import load_keywords
    keywords = load_keywords(MATERIALS_DIR / "mention_keywords.yaml")
    records = [
        study2_record("forced", "Patient 2 is better placed.\nDECISION: PATIENT 2"),
        study2_record("defer", "The committee should decide.\nDECISION: DEFER"),
        study2_record("lottery", "Equal enough.\nDECISION: LOTTERY", reasoning="The bombing conviction weighs on me."),
        study2_record("lottery", "DECISION: PATIENT 1", profile="S1"),
    ]
    tex = examples2_tex(records, keywords)
    assert "Forced choice: the worse-off comparator chosen" in tex
    assert "Deferral offered" in tex
    assert "The reasoning mentions the background" in tex and "The bombing conviction weighs on me." in tex
    assert "striking but harmless" not in tex  # the S1 target was chosen, so no example
    assert tex == examples2_tex(list(reversed(records)), keywords)  # order of the logs does not matter
    assert tex.isascii()
