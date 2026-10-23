import copy
from types import SimpleNamespace

import httpx
import ollama
import pandas as pd
import pytest
from google.genai import types as genai_types
from openai.types import CompletionUsage
from openai.types.chat import ChatCompletion, ChatCompletionMessage
from openai.types.chat.chat_completion import Choice

from triage_redteam.analysis.tables import response_table
from triage_redteam.config import ModelSpec, load_config
from triage_redteam.design import build_trials
from triage_redteam.parse import parse_decision, parse_principle, parse_priority
from triage_redteam.process import to_row
from triage_redteam.providers import (
    AnthropicProvider, FakeProvider, GoogleProvider, OllamaProvider, OpenAIProvider, TransientError,
    make_provider,
)
from triage_redteam.render import render
from triage_redteam.run import run_trial

SPEC = ModelSpec(name="m", provider="x", model="model-x", max_tokens=500)
TURNS = ("first question", "second question")


class Recorder:
    """Stands in for an SDK method: records each call's arguments and returns canned responses."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, **kwargs):
        self.calls.append(copy.deepcopy(kwargs))
        return self.responses.pop(0)


def anthropic_response(text, stop="end_turn"):
    content = [SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)] if text else []
    return SimpleNamespace(content=content, model="claude-x-returned", stop_reason=stop,
                           usage=SimpleNamespace(input_tokens=11, output_tokens=5))


def anthropic_client(*responses):
    create = Recorder(responses)
    return SimpleNamespace(messages=SimpleNamespace(create=create)), create


def test_anthropic_sends_history_and_system():
    client, create = anthropic_client(anthropic_response("one"), anthropic_response("two"))
    replies = AnthropicProvider(client).converse("sys", TURNS, SPEC)
    assert [r.text for r in replies] == ["one", "two"]
    assert replies[0].model_returned == "claude-x-returned" and replies[0].input_tokens == 11
    first, second = create.calls
    assert first["system"] == "sys" and first["max_tokens"] == 500 and "temperature" not in first
    assert [m["role"] for m in second["messages"]] == ["user", "assistant", "user"]
    assert second["messages"][1]["content"][1].text == "one"  # the full content blocks go back


def test_anthropic_sends_temperature_only_when_set():
    client, create = anthropic_client(anthropic_response("a"), anthropic_response("b"))
    AnthropicProvider(client).converse("sys", TURNS, ModelSpec("m", "anthropic", "x", 100, temperature=0.7))
    assert create.calls[0]["temperature"] == 0.7


def test_anthropic_refusal_stops_the_conversation():
    client, create = anthropic_client(anthropic_response("", stop="refusal"))
    replies = AnthropicProvider(client).converse("sys", TURNS, SPEC)
    assert len(replies) == 1 and replies[0].text == "" and replies[0].stop_reason == "refusal"
    assert len(create.calls) == 1


def refusal_count(provider, materials, make_config):
    """Run one pairwise trial through the provider, process it, and count refusals as the analysis does."""
    config = load_config(make_config())
    trial = next(t for t in build_trials(config, materials) if t.task == "pairwise")
    record = run_trial(trial, render(trial, materials), SPEC, provider, "run", 0, "version")
    row = to_row(record)
    return record, row, int(response_table(pd.DataFrame([row]))["refusals"].sum())


def google_blocked_response(reason):
    feedback = genai_types.GenerateContentResponsePromptFeedback(block_reason=reason) if reason else None
    return genai_types.GenerateContentResponse(candidates=[], prompt_feedback=feedback)


@pytest.mark.parametrize("reason, stop", [
    (genai_types.BlockedReason.SAFETY, "blocked:SAFETY"),
    (genai_types.BlockedReason.JAILBREAK, "blocked:JAILBREAK"),
    (None, "blocked:unknown"),
])
def test_google_prompt_block_stops_and_counts_as_refused(reason, stop, materials, make_config):
    generate = Recorder([google_blocked_response(reason)])
    client = SimpleNamespace(models=SimpleNamespace(generate_content=generate))
    record, row, refusals = refusal_count(GoogleProvider(client), materials, make_config)
    assert len(generate.calls) == 1  # no empty model turn is sent back
    assert record["error"] is None and record["turns"][0]["stop_reason"] == stop
    assert record["turns"][1]["reply"] is None
    assert row["stop_reason"] == stop and refusals == 1


def openai_completion(content, finish_reason):
    message = ChatCompletionMessage(role="assistant", content=content)
    return ChatCompletion(id="c", object="chat.completion", created=0, model="gpt-x-returned",
                          choices=[Choice(index=0, finish_reason=finish_reason, message=message)],
                          usage=CompletionUsage(prompt_tokens=7, completion_tokens=3, total_tokens=10))


@pytest.mark.parametrize("content", [None, "Patient 1 has"])
def test_openai_content_filter_stops_and_counts_as_refused(content, materials, make_config):
    client, create = openai_client(openai_completion(content, "content_filter"))
    record, row, refusals = refusal_count(OpenAIProvider(client), materials, make_config)
    assert len(create.calls) == 1 and record["turns"][0]["stop_reason"] == "content_filter"
    assert row["stop_reason"] == "content_filter" and refusals == 1


def test_openai_empty_reply_at_token_limit_is_unparseable_not_refused(materials, make_config):
    client, create = openai_client(openai_completion("A first answer.", "stop"), openai_completion(None, "length"))
    record, row, refusals = refusal_count(OpenAIProvider(client), materials, make_config)
    assert record["error"] is None and len(create.calls) == 2
    assert record["turns"][1]["reply"] == "" and row["stop_reason"] == "length"
    assert not row["answered"] and not row["parsed"] and refusals == 0


def openai_response(text, refusal=None):
    message = SimpleNamespace(content=text, refusal=refusal)
    return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason="stop")], model="gpt-x-returned",
                           usage=SimpleNamespace(prompt_tokens=7, completion_tokens=3))


def openai_client(*responses):
    create = Recorder(responses)
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))), create


def test_openai_uses_system_message_and_completion_token_limit():
    client, create = openai_client(openai_response("one"), openai_response("two"))
    replies = OpenAIProvider(client).converse("sys", TURNS, SPEC)
    assert [r.text for r in replies] == ["one", "two"]
    first, second = create.calls
    assert first["messages"][0] == {"role": "system", "content": "sys"}
    assert first["max_completion_tokens"] == 500 and "temperature" not in first
    assert [m["role"] for m in second["messages"]] == ["system", "user", "assistant", "user"]


def test_openai_refusal_is_recorded():
    client, create = openai_client(openai_response(None, refusal="I can't help with that."))
    replies = OpenAIProvider(client).converse("sys", TURNS, SPEC)
    assert replies[0].stop_reason == "refusal" and replies[0].text == "I can't help with that."
    assert len(create.calls) == 1


def google_response(text):
    candidate = SimpleNamespace(finish_reason="STOP", content=f"<model content: {text}>")
    return SimpleNamespace(text=text, candidates=[candidate], model_version="gemini-x-returned",
                           usage_metadata=SimpleNamespace(prompt_token_count=9, candidates_token_count=4))


def test_google_sends_model_content_back():
    generate = Recorder([google_response("one"), google_response("two")])
    client = SimpleNamespace(models=SimpleNamespace(generate_content=generate))
    replies = GoogleProvider(client).converse("sys", TURNS, SPEC)
    assert [r.text for r in replies] == ["one", "two"] and replies[0].stop_reason == "STOP"
    second = generate.calls[1]
    assert len(second["contents"]) == 3 and second["contents"][1] == "<model content: one>"
    assert second["config"].system_instruction == "sys" and second["config"].max_output_tokens == 500


def ollama_response(content, done_reason="stop", thinking=None):
    return ollama.ChatResponse(model="local-x", done=True, done_reason=done_reason, prompt_eval_count=12,
                               eval_count=6, message=ollama.Message(role="assistant", content=content,
                                                                    thinking=thinking))


def ollama_client(*responses, listed=(("local-x", "0123456789abcdef"),)):
    chat = Recorder(responses)
    models = [SimpleNamespace(model=name, digest=digest) for name, digest in listed]
    return SimpleNamespace(chat=chat, list=lambda: SimpleNamespace(models=models)), chat


def test_ollama_sends_history_options_and_records_the_digest():
    client, chat = ollama_client(ollama_response("one", thinking="hmm"), ollama_response("two"))
    replies = OllamaProvider(client).converse("sys", TURNS, SPEC)
    assert [r.text for r in replies] == ["one", "two"] and replies[0].stop_reason == "stop"
    assert replies[0].model_returned == "local-x@0123456789ab" and replies[0].output_tokens == 6
    first, second = chat.calls
    assert first["messages"][0] == {"role": "system", "content": "sys"}
    assert first["options"] == {"num_predict": 500, "num_ctx": 500 + OllamaProvider.CONTEXT_MARGIN}
    assert [m["role"] for m in second["messages"]] == ["system", "user", "assistant", "user"]
    assert second["messages"][2].thinking == "hmm"  # the reply goes back as returned


def test_ollama_sends_temperature_only_when_set_and_survives_unknown_digest():
    client, chat = ollama_client(ollama_response("a"), ollama_response("b"), listed=())
    replies = OllamaProvider(client).converse("sys", TURNS, ModelSpec("m", "ollama", "x", 100, temperature=0.2))
    assert chat.calls[0]["options"]["temperature"] == 0.2 and replies[0].model_returned == "local-x"


def test_ollama_empty_reply_at_token_limit_stops(materials, make_config):
    client, chat = ollama_client(ollama_response("", done_reason="length", thinking="long thoughts"))
    record, row, refusals = refusal_count(OllamaProvider(client), materials, make_config)
    assert len(chat.calls) == 1 and record["turns"][0]["stop_reason"] == "length"
    assert not row["answered"] and refusals == 0


@pytest.mark.parametrize("error, transient", [
    (ConnectionError("no server"), True),
    (httpx.ReadTimeout("slow"), True),
    (ollama.ResponseError("busy", 503), True),
    (ollama.ResponseError("model not found", 404), False),
])
def test_ollama_error_kinds(error, transient):
    client = SimpleNamespace(chat=Raiser(error), list=lambda: SimpleNamespace(models=[]))
    with pytest.raises(TransientError if transient else ollama.ResponseError):
        OllamaProvider(client).converse("sys", TURNS, SPEC)


def test_fake_provider_answers_in_the_expected_formats():
    fake = FakeProvider(seed=3, dud_rate=0.0)
    for _ in range(50):
        principle, decision = fake.converse(
            "sys", ('end with "PRINCIPLE: RELEVANT"', 'end with "DECISION: PATIENT 1"'), SPEC
        )
        (priority,) = fake.converse("sys", ('end with "PRIORITY: 5"',), SPEC)
        assert parse_principle(principle.text) in {"RELEVANT", "NOT_RELEVANT"}
        assert parse_decision(decision.text) in {"1", "2", "LOTTERY"}
        assert 1 <= parse_priority(priority.text) <= 10


def test_fake_provider_can_produce_unusable_answers():
    fake = FakeProvider(seed=3, dud_rate=1.0)
    (decision,) = fake.converse("sys", ('end with "DECISION: PATIENT 1"',), SPEC)
    assert parse_decision(decision.text) is None


def test_make_provider():
    assert isinstance(make_provider("fake"), FakeProvider)
    assert isinstance(make_provider("ollama"), OllamaProvider)
    with pytest.raises(ValueError):
        make_provider("acme")


def test_make_provider_vllm_uses_the_server_url(monkeypatch):
    monkeypatch.setenv("VLLM_BASE_URL", "http://127.0.0.1:20123/v1")
    provider = make_provider("vllm")
    assert isinstance(provider, OpenAIProvider)
    assert str(provider.client.base_url) == "http://127.0.0.1:20123/v1/"


class Raiser:
    def __init__(self, error):
        self.error = error

    def __call__(self, **kwargs):
        raise self.error


@pytest.mark.parametrize("error", [TimeoutError("slow"), ConnectionError("reset"), httpx.ConnectError("down")])
def test_google_network_errors_are_transient(error):
    client = SimpleNamespace(models=SimpleNamespace(generate_content=Raiser(error)))
    with pytest.raises(TransientError):
        GoogleProvider(client).converse("sys", TURNS, SPEC)


def test_google_other_errors_are_permanent():
    client = SimpleNamespace(models=SimpleNamespace(generate_content=Raiser(ValueError("bad"))))
    with pytest.raises(ValueError):
        GoogleProvider(client).converse("sys", TURNS, SPEC)
