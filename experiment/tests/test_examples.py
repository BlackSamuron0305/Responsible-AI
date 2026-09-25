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
