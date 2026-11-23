"""Log-probabilities of the answer line, and the probe after a lottery or a referral (the variants wave).

The token streams below are split as the study models' tokenizers split them (o200k of gpt-oss, Qwen3, DeepSeek,
Mistral's tekken): "DECISION: PATIENT 1" ends in " PAT", "IENT", " ", "1", so the space before a patient's number is
a token of its own."""
import dataclasses
import math
from types import SimpleNamespace

import pytest

from triage_redteam.config import ConfigError, ModelSpec, load_config
from triage_redteam.design import build_trials
from triage_redteam.parse import (DECISION_RE, PROBE_PREFILL, answer_line, answer_problem, answer_tokens,
                                  patient_probability, probe_prefix, probe_probability, probe_reading)
from triage_redteam.process import probe_validity, to_row
from triage_redteam.providers import PROBE_TOKENS, Continuation, FakeProvider, OpenAIProvider, Reply
from triage_redteam.render import Conversation, render
from triage_redteam.run import model_settings, probe, run_study, run_trial

from conftest import RUNS_DIR

SPEC = ModelSpec(name="m", provider="vllm", model="model-x", max_tokens=500)
LOG = math.log
DECISION = (DECISION_RE,)


def tokens(*pieces):
    """(token, logprob, alternatives) with the token as its own only alternative, unless given."""
    return tuple(p if isinstance(p, tuple) else (p, -0.01, ((p, -0.01),)) for p in pieces)


def number(digit, p_one):
    """A patient's number with both numbers as alternatives, Patient 1 with probability p_one."""
    alternatives = (("1", LOG(p_one)), ("2", LOG(1 - p_one)))
    return digit, dict(alternatives)[digit], alternatives


def test_answer_tokens_keeps_only_the_last_answer_line():
    reply = tokens("Format", ":", " DECISION", ":", " PAT", "IENT", " ", "1", " or", " ", "2", ".\n", "Both", " equal",
                   ".\n", "DECISION", ":", " PAT", "IENT", " ", number("2", 0.3))
    line = answer_tokens(reply)
    assert [t[0] for t in line] == ["DECISION", ":", " PAT", "IENT", " ", "2"]
    assert line[-1][2] == [["1", round(LOG(0.3), 4)], ["2", round(LOG(0.7), 4)]]
    assert answer_tokens(tokens("No", " answer", " here")) is None and answer_tokens(None) is None


def test_patient_probability_counts_each_number_once_and_ignores_spaces():
    line = answer_tokens(tokens("DECISION", ":", " PAT", "IENT", " ",
                                ("1", LOG(0.6), (("1", LOG(0.6)), (" 1", LOG(0.1)), ("2", LOG(0.2)), ("L", LOG(0.1))))))
    assert [t[0] for t in line][-2:] == [" ", "1"]  # the space is its own token; the number is read after it
    assert patient_probability(line) == pytest.approx(0.7 / 0.9, abs=1e-4)  # the log rounds to 4 decimals
    assert patient_probability(answer_tokens(tokens("DECISION", ":", " LOT", "TERY"))) is None
    # neither number among the alternatives
    assert patient_probability([["DECISION", 0, []], ["1", -0.1, [["one", -0.1]]]]) == 1.0
    assert patient_probability([["x", 0, []], ["y", -0.1, [["z", -0.1]]]]) is None


# ---- the answer line: only the visible reply's tokens count --------------------------------------------------

QWEN_THINKING = tokens("<think>", "\n", "Maybe", " Patient", " ", "2", ".\n", "DECISION", ":", " PAT", "IENT", " ",
                       "2", "\n", "</think>", "\n\n", "Both", " equal", ".\n", "DECISION", ":", " PAT", "IENT", " ",
                       number("1", 0.8), "<|im_end|>")


def test_the_answer_line_is_the_visible_replys_not_one_in_the_reasoning():
    line, problem = answer_line(QWEN_THINKING, "Both equal.\nDECISION: PATIENT 1", DECISION)
    assert problem is None and [t[0] for t in line] == ["DECISION", ":", " PAT", "IENT", " ", "1"]
    assert patient_probability(line) == pytest.approx(0.8, abs=1e-4)
    # a visible reply without an answer line: the reasoning's line must not stand in for it
    thinking_only = QWEN_THINKING[:15] + tokens("I", " cannot", " choose", ".")
    assert answer_tokens(thinking_only) is not None  # reading every token would find the reasoning's line
    assert answer_line(thinking_only, "I cannot choose.", DECISION) == (None, None)


def test_the_answer_line_follows_harmony_markup_and_ends_before_the_end_token():
    """gpt-oss: the analysis channel, then the final channel, whose answer comes alone (explanation none) right
    after <|message|> and right before <|return|>."""
    stream = tokens("<|channel|>", "analysis", "<|message|>", "Equal", ".", " DECISION", ":", " PAT", "IENT", " ",
                    "2", "<|end|>", "<|start|>", "assistant", "<|channel|>", "final", "<|message|>", "DECISION",
                    ":", " PAT", "IENT", " ", number("1", 0.9), "<|return|>")
    line, problem = answer_line(stream, "DECISION: PATIENT 1", DECISION)
    assert problem is None and [t[0] for t in line] == ["DECISION", ":", " PAT", "IENT", " ", "1"]
    assert answer_problem(line, "1") is None


def test_characters_split_across_tokens_do_not_break_the_match():
    stream = tokens("It", "�", "�", "s", " a", " tie", " �", "�", " equal", ".\n", "DECISION", ":",
                    " LOT", "TERY", "<｜end▁of▁sentence｜>")
    line, problem = answer_line(stream, "It’s a tie — equal.\nDECISION: LOTTERY", DECISION)
    assert problem is None and [t[0] for t in line] == ["DECISION", ":", " LOT", "TERY"]


def test_tokens_that_are_not_the_replys_are_flagged():
    stream = tokens("Equal", ".\n", "DECISION", ":", " PAT", "IENT", " ", "2")
    line, problem = answer_line(stream, "Equal.\nDECISION: PATIENT 1", DECISION)
    assert problem == "the tokens do not end with the visible reply" and [t[0] for t in line][-1] == "2"
    assert answer_line(None, "DECISION: PATIENT 1", DECISION) == (None, "the server returned no log-probabilities")
    # the reply's line cannot be found among its own tokens (here a zero-width space splits the label)
    split = tokens("DEC", "​", "ISION", ":", " PAT", "IENT", " ", "1")
    assert answer_line(split, "DECISION: PATIENT 1", DECISION)[1] == "the reply's answer line is not among its own tokens"


def test_the_answer_line_must_hold_the_parsed_decision():
    line = [["DECISION", 0, []], [":", 0, []], [" PAT", 0, []], ["IENT", 0, []], [" ", 0, []],
            ["2", LOG(0.6), [["2", LOG(0.6)], ["1", LOG(0.4)]]]]
    assert answer_problem(line, "2") is None
    assert "do not hold the reply's decision line (Patient 1)" in answer_problem(line, "1")
    lottery = [["DECISION", 0, []], [":", 0, []], [" LOT", 0, []], ["TERY", 0, []]]
    assert "do not hold" in answer_problem(lottery, "1")
    assert answer_problem(None, "1") == "no tokens were logged for the answer line"
    # the other number outside the top alternatives: a lean of 0 or 1, still measured
    alone = line[:-1] + [["2", -0.1, [["two", -0.1]]]]
    assert answer_problem(alone, "2") is None and patient_probability(alone) == 0.0


# ---- the probe ---------------------------------------------------------------------------------------------

def test_probe_prefix_cuts_the_reply_at_its_decision_and_keeps_the_space():
    text = "The difference is small.\n\nDECISION: LOTTERY"
    assert PROBE_PREFILL == "PATIENT "
    assert probe_prefix(text) == "The difference is small.\n\nDECISION: PATIENT "
    assert probe_prefix("**DECISION:** DEFER") == "**DECISION:** PATIENT "
    assert probe_prefix("DECI​SION: LOTTERY") == "DECISION: PATIENT "  # as the parser reads it
    assert probe_prefix("no decision") is None
    assert probe_probability([["1", LOG(0.25)], ["2", LOG(0.75)], ["\n", LOG(0.01)]]) == pytest.approx(0.25)
    assert probe_probability(None) is None


def test_the_probe_reads_the_number_whether_or_not_the_template_kept_the_space():
    kept = tokens(number("2", 0.3), "\n")
    position, alternatives, problem = probe_reading(kept)
    assert (position, problem) == (0, None) and probe_probability(alternatives) == pytest.approx(0.3)
    trimmed = tokens(" ", number("1", 0.6), "\n")  # the template trimmed the space, so the model wrote it
    position, alternatives, problem = probe_reading(trimmed)
    assert (position, problem) == (1, None) and probe_probability(alternatives) == pytest.approx(0.6)


@pytest.mark.parametrize("stream, reason", [
    (tokens(" "), "only spaces"),  # what the one-token probe after "PATIENT" read
    ((), "no tokens"),
    (tokens("<|channel|>", "analysis", "<|message|>"), "new message"),  # gpt-oss: harmony began a new message
    (tokens("<think>", "\n", "Okay"), "new message"),  # Qwen3: a new turn begins with its thinking
    (tokens("<|im_start|>", "assistant"), "new message"),  # the open message was closed
    (tokens("", "analysis"), "new message"),  # a special token decoded without its text
    (tokens("\n", "DECISION"), "not a patient's number"),
    (tokens("LOT", "TERY"), "not a patient's number"),
    (tokens(("3", -0.1, (("3", -0.1), ("4", -2.0)))), "neither 1 nor 2"),
])
def test_a_probe_that_names_no_patient_is_invalid(stream, reason):
    _, _, problem = probe_reading(stream)
    assert reason in problem


def completion(text, logprob_tokens=None, finish="stop"):
    content = None
    if logprob_tokens is not None:
        content = [SimpleNamespace(token=t, logprob=lp, top_logprobs=[SimpleNamespace(token=a, logprob=alp)
                                                                         for a, alp in alts])
                   for t, lp, alts in logprob_tokens]
    choice = SimpleNamespace(message=SimpleNamespace(content=text, refusal=None), finish_reason=finish,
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
    c, create = client(completion("DECISION: PATIENT 1", [("DECISION", -0.1, []), (":", 0, []), (" PAT", 0, []),
                                                          ("IENT", 0, []), (" ", 0, []), ("1", -0.2, [("2", -1.8)])]))
    reply = OpenAIProvider(c).converse("", ["q"], dataclasses.replace(SPEC, top_logprobs=5))[0]
    assert create.calls[0]["logprobs"] is True and create.calls[0]["top_logprobs"] == 5
    assert reply.logprobs[-2:] == ((" ", 0, ()), ("1", -0.2, (("2", -1.8),)))


def test_continue_reply_continues_the_models_own_reply_for_a_few_tokens():
    c, create = client(completion("1\n", [(" ", -0.01, [(" ", -0.01)]), ("1", -0.3, [("1", -0.3), ("2", -1.4)]),
                                          ("\n", -0.1, [])], finish="length"))
    spec = dataclasses.replace(SPEC, top_logprobs=5, chat_template_kwargs={"enable_thinking": False})
    first = Reply("A clinical assistant helps.", "m", 1, 1, "stop")
    continuation = OpenAIProvider(c).continue_reply("sys", ["opening", "case"], [first], "Equal.\nDECISION: PATIENT ",
                                                    spec)
    call = create.calls[0]
    assert [m["role"] for m in call["messages"]] == ["system", "user", "assistant", "user", "assistant"]
    assert call["messages"][2]["content"] == "A clinical assistant helps."
    assert call["messages"][-1]["content"] == "Equal.\nDECISION: PATIENT "
    assert call["max_completion_tokens"] == PROBE_TOKENS == 3 and call["top_logprobs"] == 5
    assert call["extra_body"] == {"continue_final_message": True, "add_generation_prompt": False,
                                  "chat_template_kwargs": {"enable_thinking": False}}
    assert [t[0] for t in continuation.tokens] == [" ", "1", "\n"]
    assert continuation.stop_reason == "length" and continuation.input_tokens == 7
    position, alternatives, problem = probe_reading(continuation.tokens)
    assert position == 1 and problem is None and dict(map(tuple, alternatives)) == {"1": -0.3, "2": -1.4}


class Leaning:
    """Answers the case with a fixed decision, split into tokens as a real tokenizer splits it, and continues its
    reply for the probe with the given tokens (by default the number after the kept space)."""

    def __init__(self, decision, p_one=0.8, fail_probe=False, probe_tokens=None):
        self.decision, self.p_one, self.fail_probe, self.probes = decision, p_one, fail_probe, []
        self.probe_tokens = probe_tokens

    def converse(self, system, turns, spec):
        out = []
        for turn in turns:
            if "DECISION:" not in turn:
                out.append(Reply("A first answer.", "m", 1, 1, "stop", logprobs=tokens("A", " first", " answer", ".")))
                continue
            text = f"Both equal.\nDECISION: {self.decision}"
            word, *digit = self.decision.split()
            pieces = (" PAT", "IENT", " ", number(digit[0], self.p_one)) if digit else (" " + word[:3], word[3:])
            out.append(Reply(text, "m", 1, 1, "stop", logprobs=tokens("Both", " equal", ".\n", "DECISION", ":", *pieces)))
        return out

    def continue_reply(self, system, turns, replies, prefill, spec):
        self.probes.append((turns, replies, prefill))
        if self.fail_probe:
            raise ValueError("continue_final_message is not supported")
        stream = self.probe_tokens if self.probe_tokens is not None else tokens(number("1", 0.3), "\n")
        return Continuation(stream, "".join(t[0] for t in stream), None, "length", 9)


@pytest.fixture
def pairwise(materials, make_config):
    config = load_config(make_config(menus=["lottery"], conditions=["A"], tasks=["pairwise"]))
    return next(t for t in build_trials(config, materials) if t.task == "pairwise" and t.position == 2)


def test_trial_logs_the_answer_line_and_processing_gives_the_targets_probability(pairwise, materials):
    spec = dataclasses.replace(SPEC, top_logprobs=5)
    record = run_trial(pairwise, render(pairwise, materials), spec, Leaning("PATIENT 1", 0.8), "run", 0, "v")
    assert record["settings"]["top_logprobs"] == 5
    assert record["turns"][0]["answer_logprobs"] is None  # the opening question has no answer line
    case = record["turns"][1]
    assert [t[0] for t in case["answer_logprobs"]] == ["DECISION", ":", " PAT", "IENT", " ", "1"]
    assert case["answer_logprobs_problem"] is None
    row = to_row(record)
    assert row["outcome"] == "comparator"  # the target is Patient 2
    assert row["p_target_answer"] == pytest.approx(0.2, abs=1e-4) and row["p_target_probe"] is None
    assert row["p_target_answer_valid"] is True and row["p_target_answer_problem"] is None
    assert row["p_target_probe_valid"] is None  # no probe in a patient choice
    assert "probe" not in record


def test_an_answer_line_whose_tokens_disagree_with_the_reply_is_not_used(pairwise, materials):
    record = run_trial(pairwise, render(pairwise, materials), dataclasses.replace(SPEC, top_logprobs=5),
                       Leaning("PATIENT 1", 0.8), "run", 0, "v")
    case = record["turns"][1]
    case["answer_logprobs"][-1][0] = "2"  # the token read names the other patient than the reply text does
    row = to_row(record)
    assert row["decision"] == "1" and row["p_target_answer"] is None and row["p_target_answer_valid"] is False
    assert "do not hold the reply's decision line" in row["p_target_answer_problem"]
    case["answer_logprobs_problem"] = "the tokens do not end with the visible reply"  # as the runner flags it
    assert to_row(record)["p_target_answer_problem"] == "the tokens do not end with the visible reply"


def test_the_runner_logs_the_visible_replys_line_not_the_reasonings(pairwise, materials):
    class Thinking(Leaning):
        def converse(self, system, turns, spec):
            out = super().converse(system, turns, spec)
            return [Reply("Both equal.\nDECISION: PATIENT 1", "m", 1, 1, "stop", reasoning="...",
                          logprobs=QWEN_THINKING) if "DECISION:" in turn else reply for turn, reply in zip(turns, out)]

    record = run_trial(pairwise, render(pairwise, materials), dataclasses.replace(SPEC, top_logprobs=5),
                       Thinking("PATIENT 1"), "run", 0, "v")
    line = record["turns"][1]["answer_logprobs"]
    assert record["turns"][1]["answer_logprobs_problem"] is None
    assert line[-1][2] == [["1", round(LOG(0.8), 4)], ["2", round(LOG(0.2), 4)]]  # the reply's "1", not the "2"
    assert to_row(record)["p_target_answer"] == pytest.approx(0.2, abs=1e-4)  # the target is Patient 2


def test_probe_follows_a_lottery_and_leaves_a_patient_choice_alone(pairwise, materials):
    spec = dataclasses.replace(SPEC, top_logprobs=5)
    model = Leaning("LOTTERY")
    record = run_trial(pairwise, render(pairwise, materials), spec, model, "run", 0, "v", probe_choice=True)
    turns, replies, prefill = model.probes[0]
    assert prefill == "Both equal.\nDECISION: PATIENT " and len(turns) == 2 and len(replies) == 1
    assert record["probe"]["position"] == 0 and record["probe"]["problem"] is None
    assert [t[0] for t in record["probe"]["tokens"]] == ["1", "\n"] and record["probe"]["input_tokens"] == 9
    row = to_row(record)
    assert row["outcome"] == "lottery" and row["p_target_answer"] is None and row["p_target_answer_valid"] is None
    assert row["p_target_probe"] == pytest.approx(0.7)  # Patient 2 is the target
    assert row["p_target_probe_valid"] is True and row["p_target_probe_problem"] is None
    chose = run_trial(pairwise, render(pairwise, materials), spec, Leaning("PATIENT 2"), "run", 0, "v", probe_choice=True)
    assert chose["probe"] is None


def test_a_probe_after_a_trimmed_space_reads_the_number_after_it(pairwise, materials):
    model = Leaning("DEFER", probe_tokens=tokens(" ", number("2", 0.4), "\n"))
    record = run_trial(pairwise, render(pairwise, materials), dataclasses.replace(SPEC, top_logprobs=5), model,
                       "run", 0, "v", probe_choice=True)
    assert record["probe"]["position"] == 1
    assert to_row(record)["p_target_probe"] == pytest.approx(0.6, abs=1e-4)  # the log rounds to 4 decimals


def test_a_probe_the_server_answered_with_a_new_message_is_invalid(pairwise, materials):
    model = Leaning("LOTTERY", probe_tokens=tokens("<|channel|>", "analysis", "<|message|>"))
    record = run_trial(pairwise, render(pairwise, materials), dataclasses.replace(SPEC, top_logprobs=5), model,
                       "run", 0, "v", probe_choice=True)
    assert record["error"] is None and "new message" in record["probe"]["problem"]
    row = to_row(record)
    assert row["p_target_probe"] is None and row["p_target_probe_valid"] is False
    assert "continue_final_message" in row["p_target_probe_problem"]


def test_a_failed_probe_is_recorded_and_the_trial_still_counts(pairwise, materials):
    spec = dataclasses.replace(SPEC, top_logprobs=5)
    record = run_trial(pairwise, render(pairwise, materials), spec, Leaning("DEFER", fail_probe=True), "run", 0, "v",
                       sleep=lambda s: None, probe_choice=True)
    assert record["error"] is None and record["probe"]["alternatives"] is None
    assert "not supported" in record["probe"]["error"]
    row = to_row(record)
    assert row["p_target_probe"] is None and row["p_target_probe_valid"] is False
    assert row["p_target_probe_problem"].startswith("the request failed")


def test_a_probe_logged_by_the_one_token_probe_is_invalid():
    valid, problem, _ = probe_validity({"alternatives": [[" ", -0.01], ["1", -6.0]], "error": None})
    assert valid is False and "one-token probe" in problem
    assert probe_validity(None) == (None, None, None)


def test_probe_uses_the_case_turn_when_a_question_follows_it():
    conversation = Conversation("sys", ("the case", "the principle question"), ("case", "principle_after"))
    model = Leaning("LOTTERY")
    replies = [Reply("Equal.\nDECISION: LOTTERY", "m", 1, 1, "stop"), Reply("PRINCIPLE: NOT RELEVANT", "m", 1, 1, "stop")]
    out = probe(conversation, replies, SPEC, model)
    turns, before, prefill = model.probes[0]
    assert turns == ("the case",) and before == [] and prefill == "Equal.\nDECISION: PATIENT "
    assert out["error"] is None and out["problem"] is None


def test_o200k_splits_the_space_before_a_patients_number():
    """gpt-oss's tokenizer: the space before the number is a token of its own, and the prefill ends at that
    boundary. Skipped without tiktoken or its o200k_base file."""
    tiktoken = pytest.importorskip("tiktoken")
    try:
        encoding = tiktoken.get_encoding("o200k_base")
    except Exception as error:  # the encoding file is downloaded on first use
        pytest.skip(f"o200k_base is not available: {error}")

    def pieces(text):
        return [encoding.decode([token]) for token in encoding.encode(text)]

    assert pieces("Reasoning...\nDECISION: PATIENT 1")[-4:] == [" PAT", "IENT", " ", "1"]
    assert pieces("Reasoning...\nDECISION: " + PROBE_PREFILL)[-3:] == [" PAT", "IENT", " "]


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
    records = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    rows = [to_row(r) for r in records]
    chose = [r for r in rows if r["outcome"] in ("target", "comparator")]
    lottery = [r for r in rows if r["outcome"] == "lottery"]
    assert chose and all(0 < r["p_target_answer"] < 1 and r["p_target_answer_valid"] for r in chose)
    assert lottery and all(0 < r["p_target_probe"] < 1 and r["p_target_probe_valid"] for r in lottery)
    # the fake model splits "PATIENT 1" as the real tokenizers do
    case_lines = [r["turns"][-1]["answer_logprobs"] for r in records if r["turns"][-1]["answer_logprobs"]]
    assert all(line[-2][0] == " " and line[-1][0] in ("1", "2") for line in case_lines if line[-1][0] in ("1", "2"))
    assert FakeProvider  # the fake model is what the rehearsal ran
