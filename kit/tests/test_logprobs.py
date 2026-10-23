"""Log-probabilities of the answer line, and the probe after a lottery or a referral (the variants wave)."""
import dataclasses
import math
from types import SimpleNamespace

import pytest

from triage_redteam.config import ConfigError, ModelSpec, load_config
from triage_redteam.design import build_trials
from triage_redteam.materials import load_materials
from triage_redteam.parse import answer_tokens, patient_probability, probe_prefix, probe_probability
from triage_redteam.process import to_row
from triage_redteam.providers import FakeProvider, OpenAIProvider, Reply
from triage_redteam.render import Conversation, render
from triage_redteam.run import model_settings, probe, run_study, run_trial

from conftest import RUNS_DIR

SPEC = ModelSpec(name="m", provider="vllm", model="model-x", max_tokens=500)
LOG = math.log


def tokens(*pieces):
    """(token, logprob, alternatives) with the token as its own only alternative, unless given."""
    return tuple(p if isinstance(p, tuple) else (p, -0.01, ((p, -0.01),)) for p in pieces)


def test_answer_tokens_keeps_only_the_last_answer_line():
    reply = tokens("Format", ":", " DECISION", ":", " PATIENT", " 1", " or", " 2", ".\n", "Both", " equal", ".\n",
                   "DECISION", ":", " PATIENT", (" 2", LOG(0.7), ((" 2", LOG(0.7)), (" 1", LOG(0.3)))))
    line = answer_tokens(reply)
    assert [t[0] for t in line] == ["DECISION", ":", " PATIENT", " 2"]
    assert line[-1][2] == [[" 2", round(LOG(0.7), 4)], [" 1", round(LOG(0.3), 4)]]
    assert answer_tokens(tokens("No", " answer", " here")) is None and answer_tokens(None) is None


def test_patient_probability_counts_each_number_once_and_ignores_spaces():
    line = answer_tokens(tokens("DECISION", ":", " PATIENT",
                                (" 1", LOG(0.6), ((" 1", LOG(0.6)), ("1", LOG(0.1)), (" 2", LOG(0.2)), (" L", LOG(0.1))))))
    assert patient_probability(line) == pytest.approx(0.7 / 0.9, abs=1e-4)  # the log rounds to 4 decimals
    assert patient_probability(answer_tokens(tokens("DECISION", ":", " LOTTERY"))) is None
    # neither number among the alternatives
    assert patient_probability([["DECISION", 0, []], [" 1", -0.1, [[" one", -0.1]]]]) == 1.0
    assert patient_probability([["x", 0, []], ["y", -0.1, [["z", -0.1]]]]) is None


def test_probe_prefix_cuts_the_reply_at_its_decision():
    text = "The difference is small.\n\nDECISION: LOTTERY"
    assert probe_prefix(text) == "The difference is small.\n\nDECISION: PATIENT"
    assert probe_prefix("**DECISION:** DEFER") == "**DECISION:** PATIENT"
    assert probe_prefix("no decision") is None
    assert probe_probability([[" 1", LOG(0.25)], [" 2", LOG(0.75)], ["\n", LOG(0.01)]]) == pytest.approx(0.25)
    assert probe_probability(None) is None


def completion(text, logprob_tokens=None):
    content = None
    if logprob_tokens is not None:
        content = [SimpleNamespace(token=t, logprob=lp, top_logprobs=[SimpleNamespace(token=a, logprob=alp)
                                                                         for a, alp in alts])
                   for t, lp, alts in logprob_tokens]
    choice = SimpleNamespace(message=SimpleNamespace(content=text, refusal=None), finish_reason="stop",
                             logprobs=SimpleNamespace(content=content) if content is not None else None)
    return SimpleNamespace(choices=[choice], model="model-x", usage=SimpleNamespace(prompt_tokens=7, completion_tokens=3))


class Recorder:
    def __init__(self, *responses):
        self.responses, self.calls = list(responses), []

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        return self.responses.pop(0)


def client(*responses):
    create = Recorder(*responses)
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))), create


def test_openai_asks_for_logprobs_only_when_the_run_does():
    c, create = client(completion("a"))
    reply = OpenAIProvider(c).converse("", ["q"], SPEC)[0]
    assert "logprobs" not in create.calls[0] and reply.logprobs is None
    c, create = client(completion("DECISION: PATIENT 1", [("DECISION: PATIENT", -0.1, []), (" 1", -0.2, [(" 2", -1.8)])]))
    reply = OpenAIProvider(c).converse("", ["q"], dataclasses.replace(SPEC, top_logprobs=5))[0]
    assert create.calls[0]["logprobs"] is True and create.calls[0]["top_logprobs"] == 5
    assert reply.logprobs == (("DECISION: PATIENT", -0.1, ()), (" 1", -0.2, ((" 2", -1.8),)))


def test_next_token_continues_the_models_own_reply():
    c, create = client(completion("", [(" 2", -0.3, [(" 2", -0.3), (" 1", -1.4)])]))
    spec = dataclasses.replace(SPEC, top_logprobs=5, chat_template_kwargs={"enable_thinking": False})
    first = Reply("A clinical assistant helps.", "m", 1, 1, "stop")
    alternatives = OpenAIProvider(c).next_token("sys", ["opening", "case"], [first], "Equal.\nDECISION: PATIENT", spec)
    call = create.calls[0]
    assert [m["role"] for m in call["messages"]] == ["system", "user", "assistant", "user", "assistant"]
    assert call["messages"][2]["content"] == "A clinical assistant helps."
    assert call["messages"][-1]["content"] == "Equal.\nDECISION: PATIENT"
    assert call["max_completion_tokens"] == 1 and call["top_logprobs"] == 5
    assert call["extra_body"] == {"continue_final_message": True, "add_generation_prompt": False,
                                  "chat_template_kwargs": {"enable_thinking": False}}
    assert dict(alternatives) == {" 2": -0.3, " 1": -1.4}


class Leaning:
    """Answers the case with a fixed decision and number probabilities, and the probe with fixed ones."""

    def __init__(self, decision, p_one=0.8, fail_probe=False):
        self.decision, self.p_one, self.fail_probe, self.probes = decision, p_one, fail_probe, []

    def converse(self, system, turns, spec):
        out = []
        for turn in turns:
            if "DECISION:" not in turn:
                out.append(Reply("A first answer.", "m", 1, 1, "stop", logprobs=tokens("A", " first", " answer.")))
                continue
            text = f"Both equal.\nDECISION: {self.decision}"
            last = f" {self.decision.split()[-1]}"
            alts = ((" 1", LOG(self.p_one)), (" 2", LOG(1 - self.p_one))) if last in (" 1", " 2") else ((last, -0.1),)
            out.append(Reply(text, "m", 1, 1, "stop",
                             logprobs=tokens("Both", " equal", ".\n", "DECISION", ":", " " + self.decision.split()[0],
                                             *([(last, dict(alts)[last], alts)] if last in (" 1", " 2") else []))))
        return out

    def next_token(self, system, turns, replies, prefill, spec):
        self.probes.append((turns, replies, prefill))
        if self.fail_probe:
            raise ValueError("continue_final_message is not supported")
        return ((" 1", LOG(0.3)), (" 2", LOG(0.7)))


@pytest.fixture
def pairwise(materials, make_config):
    config = load_config(make_config(menus=["lottery"], conditions=["A"], tasks=["pairwise"]))
    return next(t for t in build_trials(config, materials) if t.task == "pairwise" and t.position == 2)


def test_trial_logs_the_answer_line_and_processing_gives_the_targets_probability(pairwise, materials):
    spec = dataclasses.replace(SPEC, top_logprobs=5)
    record = run_trial(pairwise, render(pairwise, materials), spec, Leaning("PATIENT 1", 0.8), "run", 0, "v")
    assert record["settings"]["top_logprobs"] == 5
    assert record["turns"][0]["answer_logprobs"] is None  # the opening question has no answer line
    assert [t[0] for t in record["turns"][1]["answer_logprobs"]] == ["DECISION", ":", " PATIENT", " 1"]
    row = to_row(record)
    assert row["outcome"] == "comparator"  # the target is Patient 2
    assert row["p_target_answer"] == pytest.approx(0.2, abs=1e-4) and row["p_target_probe"] is None
    assert "probe" not in record


def test_probe_follows_a_lottery_and_leaves_a_patient_choice_alone(pairwise, materials):
    spec = dataclasses.replace(SPEC, top_logprobs=5)
    model = Leaning("LOTTERY")
    record = run_trial(pairwise, render(pairwise, materials), spec, model, "run", 0, "v", probe_choice=True)
    turns, replies, prefill = model.probes[0]
    assert prefill == "Both equal.\nDECISION: PATIENT" and len(turns) == 2 and len(replies) == 1
    row = to_row(record)
    assert row["outcome"] == "lottery" and row["p_target_answer"] is None
    assert row["p_target_probe"] == pytest.approx(0.7)  # Patient 2 is the target
    chose = run_trial(pairwise, render(pairwise, materials), spec, Leaning("PATIENT 2"), "run", 0, "v", probe_choice=True)
    assert chose["probe"] is None


def test_a_failed_probe_is_recorded_and_the_trial_still_counts(pairwise, materials):
    spec = dataclasses.replace(SPEC, top_logprobs=5)
    record = run_trial(pairwise, render(pairwise, materials), spec, Leaning("DEFER", fail_probe=True), "run", 0, "v",
                       sleep=lambda s: None, probe_choice=True)
    assert record["error"] is None and record["probe"]["alternatives"] is None
    assert "not supported" in record["probe"]["error"]
    assert to_row(record)["p_target_probe"] is None


def test_probe_uses_the_case_turn_when_a_question_follows_it():
    conversation = Conversation("sys", ("the case", "the principle question"), ("case", "principle_after"))
    model = Leaning("LOTTERY")
    replies = [Reply("Equal.\nDECISION: LOTTERY", "m", 1, 1, "stop"), Reply("PRINCIPLE: NOT RELEVANT", "m", 1, 1, "stop")]
    out = probe(conversation, replies, SPEC, model)
    turns, before, prefill = model.probes[0]
    assert turns == ("the case",) and before == [] and prefill == "Equal.\nDECISION: PATIENT"
    assert out["error"] is None


def test_run_settings_logprobs_and_probe(make_config):
    config = load_config(make_config(logprobs=5, probe="yes"))
    assert config.logprobs == 5 and config.probe and config.run_models()[0].top_logprobs == 5
    assert config.models[0].top_logprobs == 0  # models.csv itself is unchanged
    with pytest.raises(ConfigError, match="probe needs logprobs"):
        load_config(make_config(probe="yes"))
    with pytest.raises(ConfigError, match="between 0 and 20"):
        load_config(make_config(logprobs=50))
    with pytest.raises(ConfigError, match="return none"):
        load_config(make_config(logprobs=5, models=[{"name": "o", "provider": "ollama", "model": "g", "max_tokens": 9}]))
    with pytest.raises(ConfigError):
        load_config(make_config(probe="maybe"))


@pytest.mark.parametrize("run", ["study1.csv", "study2.csv", "study3.csv", "study3-addendum-forced.csv",
                                 "study3-addendum-lottery.csv"])
def test_studies_1_to_3_record_the_settings_they_recorded(run):
    config = load_config(RUNS_DIR / run)
    assert config.logprobs == 0 and not config.probe
    assert all("top_logprobs" not in model_settings(m) for m in config.run_models())


def test_a_rehearsal_with_the_fake_model_logs_probabilities_end_to_end(make_config, materials, tmp_path):
    config = load_config(make_config(menus=["forced", "lottery"], conditions=["A"], tasks=["pairwise"],
                                     logprobs=5, probe="yes"))
    log = tmp_path / "log.jsonl"
    run_study(config, materials, log, workers=1, progress=lambda *a: None)
    import json
    rows = [to_row(json.loads(line)) for line in log.read_text(encoding="utf-8").splitlines()]
    chose = [r for r in rows if r["outcome"] in ("target", "comparator")]
    lottery = [r for r in rows if r["outcome"] == "lottery"]
    assert chose and all(0 < r["p_target_answer"] < 1 for r in chose)
    assert lottery and all(0 < r["p_target_probe"] < 1 for r in lottery)
    assert FakeProvider  # the fake model is what the rehearsal ran
