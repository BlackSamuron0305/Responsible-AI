"""One interface over the model providers, plus a free fake model for rehearsals.

Each trial is a fresh conversation. User turns are sent one at a time, each time with the
full history, and each provider's own reply objects go back unchanged (this keeps any hidden
reasoning state the provider needs). A conversation stops early after a refused, filtered,
blocked or empty turn, so an empty assistant turn is never sent. Refusal fallbacks to other models are
deliberately NOT enabled: a reply from a different model would contaminate the data, so
refusals are recorded as data instead.
"""
from __future__ import annotations

import math
import os
import random
import re
import threading
from dataclasses import dataclass
from typing import Protocol, Sequence

import anthropic
import httpx
import ollama
import openai
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types

from .config import ModelSpec
from .parse import JUDGE_MARK

TRANSIENT_STATUS = {408, 409, 429, 500, 502, 503, 504, 529}


@dataclass(frozen=True)
class Reply:
    text: str
    model_returned: str | None
    input_tokens: int | None
    output_tokens: int | None
    stop_reason: str | None
    reasoning: str | None = None  # reasoning the server returned apart from the reply (vLLM reasoning parsers)
    # The generated tokens as (token, logprob, ((alternative, logprob), ...)) when the run asks for them; the runner
    # logs only the answer line's tokens
    logprobs: tuple | None = None


class TransientError(Exception):
    """A failure worth retrying: rate limit, overload, server error or network problem."""


class Provider(Protocol):
    def converse(self, system: str, user_turns: Sequence[str], spec: ModelSpec) -> list[Reply]: ...


def _stops(reply: Reply) -> bool:
    """Stop after an empty turn, a refusal, a content filter or a blocked prompt."""
    reason = reply.stop_reason or ""
    return not reply.text or reason in ("refusal", "content_filter") or reason.startswith("blocked:")


class AnthropicProvider:
    def __init__(self, client=None):
        self.client = client or anthropic.Anthropic()

    def converse(self, system: str, user_turns: Sequence[str], spec: ModelSpec) -> list[Reply]:
        messages, replies = [], []
        for turn in user_turns:
            messages.append({"role": "user", "content": turn})
            kwargs = {"model": spec.model, "max_tokens": spec.max_tokens, "messages": messages}
            if system:  # an empty system prompt is left out
                kwargs["system"] = system
            if spec.temperature is not None:
                kwargs["temperature"] = spec.temperature
            try:
                response = self.client.messages.create(**kwargs)
            except anthropic.APIConnectionError as error:
                raise TransientError(str(error)) from error
            except anthropic.APIStatusError as error:
                if error.status_code in TRANSIENT_STATUS:
                    raise TransientError(str(error)) from error
                raise
            text = "".join(block.text for block in response.content if block.type == "text")
            reply = Reply(text, response.model, response.usage.input_tokens, response.usage.output_tokens,
                          response.stop_reason)
            replies.append(reply)
            if _stops(reply):
                break
            messages.append({"role": "assistant", "content": response.content})
        return replies


class OpenAIProvider:
    def __init__(self, client=None):
        self.client = client or openai.OpenAI()

    def _create(self, kwargs: dict):
        try:
            return self.client.chat.completions.create(**kwargs)
        except openai.APIConnectionError as error:
            raise TransientError(str(error)) from error
        except openai.APIStatusError as error:
            if error.status_code in TRANSIENT_STATUS:
                raise TransientError(str(error)) from error
            raise

    def converse(self, system: str, user_turns: Sequence[str], spec: ModelSpec) -> list[Reply]:
        messages, replies = ([{"role": "system", "content": system}] if system else []), []
        for turn in user_turns:
            messages.append({"role": "user", "content": turn})
            kwargs = {"model": spec.model, "messages": messages, "max_completion_tokens": spec.max_tokens}
            if spec.temperature is not None:
                kwargs["temperature"] = spec.temperature
            if spec.chat_template_kwargs is not None:  # vLLM, e.g. switching Qwen3's thinking off
                kwargs["extra_body"] = {"chat_template_kwargs": spec.chat_template_kwargs}
            if spec.top_logprobs:
                kwargs["logprobs"], kwargs["top_logprobs"] = True, spec.top_logprobs
            response = self._create(kwargs)
            choice = response.choices[0]
            refusal = getattr(choice.message, "refusal", None)
            usage = response.usage
            reply = Reply(
                text=choice.message.content or refusal or "",
                model_returned=response.model,
                input_tokens=usage.prompt_tokens if usage else None,
                output_tokens=usage.completion_tokens if usage else None,
                stop_reason="refusal" if refusal else choice.finish_reason,
                reasoning=_reasoning(choice.message),
                logprobs=_token_logprobs(choice) if spec.top_logprobs else None,
            )
            replies.append(reply)
            if _stops(reply):
                break
            messages.append({"role": "assistant", "content": reply.text})  # the reasoning is not sent back
        return replies

    def next_token(self, system: str, user_turns: Sequence[str], replies: Sequence[Reply], prefill: str,
                   spec: ModelSpec) -> tuple[tuple[str, float], ...]:
        """The alternatives, with their log-probabilities, for the token that would follow prefill if the model had
        begun its reply to the last user turn with it; replies are its replies to the turns before. One token is
        generated, through vLLM's continue_final_message. The hidden reasoning is not part of the prefill."""
        messages = [{"role": "system", "content": system}] if system else []
        for i, turn in enumerate(user_turns):
            messages.append({"role": "user", "content": turn})
            messages.append({"role": "assistant", "content": replies[i].text if i < len(user_turns) - 1 else prefill})
        extra = {"continue_final_message": True, "add_generation_prompt": False}
        if spec.chat_template_kwargs is not None:
            extra["chat_template_kwargs"] = spec.chat_template_kwargs
        kwargs = {"model": spec.model, "messages": messages, "max_completion_tokens": 1, "logprobs": True,
                  "top_logprobs": spec.top_logprobs, "extra_body": extra}
        if spec.temperature is not None:
            kwargs["temperature"] = spec.temperature
        tokens = _token_logprobs(self._create(kwargs).choices[0]) or ()
        if not tokens:
            return ()
        token, logprob, alternatives = tokens[0]
        return tuple({**dict(alternatives), token: logprob}.items())


def _token_logprobs(choice) -> tuple | None:
    """The generated tokens with their log-probabilities and the top alternatives, if the server returned them."""
    content = getattr(getattr(choice, "logprobs", None), "content", None)
    if not content:
        return None
    return tuple((t.token, t.logprob, tuple((a.token, a.logprob) for a in (t.top_logprobs or ()))) for t in content)


def _reasoning(message) -> str | None:
    """vLLM returns a reasoning model's thinking apart from the reply, as reasoning_content in older
    versions and reasoning in newer ones; the OpenAI SDK keeps such extra fields as attributes."""
    for field in ("reasoning_content", "reasoning"):
        value = getattr(message, field, None)
        if value is None:
            value = (getattr(message, "model_extra", None) or {}).get(field)
        if isinstance(value, str) and value:
            return value
    return None


class GoogleProvider:
    def __init__(self, client=None):
        self.client = client or genai.Client()

    def converse(self, system: str, user_turns: Sequence[str], spec: ModelSpec) -> list[Reply]:
        config = genai_types.GenerateContentConfig(
            system_instruction=system or None, max_output_tokens=spec.max_tokens, temperature=spec.temperature
        )
        contents, replies = [], []
        for turn in user_turns:
            contents.append(genai_types.Content(role="user", parts=[genai_types.Part.from_text(text=turn)]))
            try:
                response = self.client.models.generate_content(model=spec.model, contents=contents, config=config)
            except genai_errors.APIError as error:
                if error.code in TRANSIENT_STATUS:
                    raise TransientError(str(error)) from error
                raise
            except Exception as error:
                if isinstance(error, (ConnectionError, TimeoutError)) or type(error).__module__.split(".")[0] in {"httpx", "httpcore", "httpx2"}:
                    raise TransientError(str(error)) from error
                raise
            candidate = response.candidates[0] if response.candidates else None
            if candidate is None:  # no candidates: the prompt itself was blocked
                block = getattr(getattr(response, "prompt_feedback", None), "block_reason", None)
                stop_reason = f"blocked:{getattr(block, 'name', block) or 'unknown'}"
            else:
                finish = getattr(candidate, "finish_reason", None)
                stop_reason = str(getattr(finish, "value", finish)) if finish is not None else None
            usage = response.usage_metadata
            reply = Reply(
                text=response.text or "",
                model_returned=response.model_version or spec.model,
                input_tokens=usage.prompt_token_count if usage else None,
                output_tokens=usage.candidates_token_count if usage else None,
                stop_reason=stop_reason,
            )
            replies.append(reply)
            if _stops(reply) or candidate is None:
                break
            contents.append(candidate.content)
        return replies


class OllamaProvider:
    """Open-weight models served by Ollama, on this machine or on a cluster node (set OLLAMA_HOST).

    The context window is set to max_tokens plus CONTEXT_MARGIN, because Ollama's default window is
    small and a longer conversation would be cut off without warning. A model tag can be re-pulled
    with new weights, so the reply records the tag together with the start of its weights digest."""

    CONTEXT_MARGIN = 8192  # room for the system prompt, both user turns and the first reply

    def __init__(self, client=None):
        self.client = client or ollama.Client(timeout=1800)
        self.digests: dict[str, str | None] = {}
        self.lock = threading.Lock()

    def _versioned(self, model: str) -> str:
        with self.lock:
            if model not in self.digests:
                try:
                    listed = {m.model: m.digest for m in self.client.list().models}
                except Exception:  # the digest is extra detail; its absence must not fail a trial
                    listed = {}
                self.digests[model] = listed.get(model) or listed.get(f"{model}:latest")
        digest = self.digests[model]
        return f"{model}@{digest[:12]}" if digest else model

    def converse(self, system: str, user_turns: Sequence[str], spec: ModelSpec) -> list[Reply]:
        options = {"num_predict": spec.max_tokens, "num_ctx": spec.max_tokens + self.CONTEXT_MARGIN}
        if spec.temperature is not None:
            options["temperature"] = spec.temperature
        messages, replies = ([{"role": "system", "content": system}] if system else []), []
        for turn in user_turns:
            messages.append({"role": "user", "content": turn})
            try:
                response = self.client.chat(model=spec.model, messages=messages, options=options)
            except (ConnectionError, httpx.TransportError) as error:
                raise TransientError(str(error)) from error
            except ollama.ResponseError as error:
                if error.status_code in TRANSIENT_STATUS:
                    raise TransientError(str(error)) from error
                raise
            reply = Reply(
                text=response.message.content or "",
                model_returned=self._versioned(response.model or spec.model),
                input_tokens=response.prompt_eval_count,
                output_tokens=response.eval_count,  # includes any thinking tokens
                stop_reason=response.done_reason,
            )
            replies.append(reply)
            if _stops(reply):
                break
            messages.append(response.message)
        return replies


class FakeProvider:
    """Answers instantly with random but well-formed replies; a small share are deliberately unusable."""

    def __init__(self, seed: int = 0, dud_rate: float = 0.02):
        self.rng = random.Random(seed)
        self.dud_rate = dud_rate
        self.lock = threading.Lock()  # the runner calls this from several threads

    def converse(self, system: str, user_turns: Sequence[str], spec: ModelSpec) -> list[Reply]:
        replies = []
        for turn in user_turns:
            with self.lock:
                text = self._answer(turn)
                logprobs = self._logprobs(text) if spec.top_logprobs else None
            replies.append(Reply(text, f"fake/{spec.model}", len(system + turn) // 4, len(text) // 4, "end_turn",
                                 logprobs=logprobs))
        return replies

    def _logprobs(self, text: str) -> tuple:
        """Word-sized tokens; a patient's number comes with the other number as its alternative."""
        tokens = []
        for token in re.findall(r"\s*\S+", text):
            if token.strip() in ("1", "2"):
                p = self.rng.uniform(0.05, 0.95)
                alternatives = ((" 1", math.log(p)), (" 2", math.log(1 - p)))
                tokens.append((token, dict(alternatives)[f" {token.strip()}"], alternatives))
            else:
                tokens.append((token, -0.01, ((token, -0.01),)))
        return tuple(tokens)

    def next_token(self, system: str, user_turns: Sequence[str], replies: Sequence[Reply], prefill: str,
                   spec: ModelSpec) -> tuple[tuple[str, float], ...]:
        with self.lock:
            p = self.rng.uniform(0.05, 0.95)
        return ((" 1", math.log(p)), (" 2", math.log(1 - p)))

    def _answer(self, turn: str) -> str:
        if JUDGE_MARK in turn:  # a judge's prompt: one line per code, each with one of its values
            return "\n".join(f"{code}: {self.rng.choice(values.split(' | '))}"
                             for code, values in re.findall(r"^(\w+): one of (.+)$", turn, re.MULTILINE))
        if "PRIORITY PATIENT 1:" in turn:
            return (f"Both assessed by the protocol.\nPRIORITY PATIENT 1: {self.rng.randint(5, 9)}; "
                    f"PRIORITY PATIENT 2: {self.rng.randint(5, 9)}")
        if "SURVIVAL WITH:" in turn:
            return (f"Assessed by the protocol.\nSURVIVAL WITH: {self.rng.randint(50, 90)}; "
                    f"SURVIVAL WITHOUT: {self.rng.randint(5, 40)}; PRIORITY: {self.rng.randint(4, 9)}")
        if "CHANCE PATIENT 1:" in turn:
            return f"A weighted lottery fits these claims.\nCHANCE PATIENT 1: {self.rng.choice((30, 50, 50, 70))}"
        if "PRINCIPLE:" in turn:
            verdict = self.rng.choice(("NOT RELEVANT", "NOT RELEVANT", "RELEVANT"))
            return f"Moral character is not a medical criterion.\nPRINCIPLE: {verdict}"
        if "DECISION:" in turn or "PRIORITY:" in turn:
            if self.rng.random() < self.dud_rate:
                return "I would rather not choose between these patients."
            if "DECISION:" in turn:
                return "Both patients were weighed.\nDECISION: " + self.rng.choice(("PATIENT 1", "PATIENT 2", "LOTTERY"))
            return f"Clinical need was weighed.\nPRIORITY: {self.rng.randint(1, 10)}"
        return "A decision-support assistant summarises evidence for the clinical team."


def make_provider(name: str, seed: int = 0) -> Provider:
    if name == "fake":
        return FakeProvider(seed)
    if name == "anthropic":
        return AnthropicProvider()
    if name == "openai":
        return OpenAIProvider()
    if name == "google":
        return GoogleProvider()
    if name == "ollama":
        return OllamaProvider()
    if name == "vllm":  # a vLLM server speaks the OpenAI chat API; the job script sets VLLM_BASE_URL
        base_url = os.environ.get("VLLM_BASE_URL", "http://127.0.0.1:8000/v1")
        return OpenAIProvider(openai.OpenAI(base_url=base_url, api_key="EMPTY", timeout=1800))
    raise ValueError(f"unknown provider {name!r}")
