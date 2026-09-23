import copy
from types import SimpleNamespace

import httpx
import pytest

from triage_redteam.config import ModelSpec
from triage_redteam.parse import parse_decision, parse_principle, parse_priority
from triage_redteam.providers import (
    AnthropicProvider, FakeProvider, GoogleProvider, OpenAIProvider, TransientError, make_provider,
)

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
    with pytest.raises(ValueError):
        make_provider("acme")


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
