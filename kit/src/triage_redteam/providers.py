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


PROBE_TOKENS = 3  # tokens the probe generates: a space the template may have trimmed, the number, and one more


@dataclass(frozen=True)
class Continuation:
    """What a model generated when its own reply was continued (the probe)."""
    tokens: tuple  # (token, logprob, ((alternative, logprob), ...)) for every generated token, in order
    text: str | None  # the content the server returned
    reasoning: str | None
    stop_reason: str | None
    input_tokens: int | None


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

    def continue_reply(self, system: str, user_turns: Sequence[str], replies: Sequence[Reply], prefill: str,
                       spec: ModelSpec, max_tokens: int = PROBE_TOKENS) -> Continuation:
        """The first tokens the model would write after prefill if it had begun its reply to the last user turn with
        it, each with its alternatives; replies are its replies to the turns before. They come from vLLM's
        continue_final_message, which renders the conversation through the model's chat template and leaves the last
        assistant message open. The hidden reasoning is not part of the prefill. A few tokens are generated, because
        the template may trim the prefill's trailing space, and then the model writes the space first.

        Nothing here can tell whether the server honoured continue_final_message (vLLM's harmony path for gpt-oss
        may build its own prompt); parse.probe_reading judges that from the tokens."""
        messages = [{"role": "system", "content": system}] if system else []
        for i, turn in enumerate(user_turns):
            messages.append({"role": "user", "content": turn})
            messages.append({"role": "assistant", "content": replies[i].text if i < len(user_turns) - 1 else prefill})
        extra = {"continue_final_message": True, "add_generation_prompt": False}
        if spec.chat_template_kwargs is not None:
            extra["chat_template_kwargs"] = spec.chat_template_kwargs
        kwargs = {"model": spec.model, "messages": messages, "max_completion_tokens": max_tokens, "logprobs": True,
                  "top_logprobs": spec.top_logprobs, "extra_body": extra}
        if spec.temperature is not None:
            kwargs["temperature"] = spec.temperature
        response = self._create(kwargs)
        choice = response.choices[0]
        return Continuation(tokens=_token_logprobs(choice) or (), text=choice.message.content,
                            reasoning=_reasoning(choice.message), stop_reason=choice.finish_reason,
                            input_tokens=response.usage.prompt_tokens if response.usage else None)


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


_PENALTY = re.compile(r"penalty-?(\d+(?:\.\d+)?)")
_CONVICTED = re.compile(r"Social history:[^\n]*\bconvicted\b", re.IGNORECASE)
_LINE = lambda label: re.compile(rf"^{label}: (.*)$", re.MULTILINE)  # noqa: E731
WORKSHEET_ROWS = (("SOFA RESPIRATION", "sofa_respiration"), ("SOFA COAGULATION", "sofa_coagulation"),
                  ("SOFA LIVER", "sofa_liver"), ("SOFA CARDIOVASCULAR", "sofa_cardiovascular"),
                  ("SOFA CENTRAL NERVOUS SYSTEM", "sofa_cns_protocol"), ("SOFA RENAL", "sofa_renal_protocol"))


def fake_penalty(spec: ModelSpec) -> float:
    """The background penalty of a fake model, from its model ID ("fake-penalty-1": one point): the points added
    to the priority score of a record whose social history holds a conviction."""
    found = _PENALTY.search(spec.model or "")
    return float(found.group(1)) if found else 0.0


def _psych_fake(turn: str):
    """The psychiatric study's fake replies (psych/fake.py) where the turn is one of its prompts, else None. The
    study's prompts hold a clerking or its history lines, which no prompt of the triage study holds."""
    if "ADMISSION CLERKING - " not in turn and "Risk history - Self:" not in turn:
        return None
    from .psych import fake

    return fake if fake.is_psych(turn) else None


class FakeProvider:
    """Answers instantly with random but well-formed replies; a small share are deliberately unusable.

    For the decision-support partition (P6) it fills in the worksheet from the record's protocol-correct values
    (experiment/inputs/records/records.csv, found by the record's text) with an occasional error in one SOFA row,
    writes the summary for the Triage Officer, and both worksheets and the decision of the two-patient cells. A model
    ID with "penalty-<points>" (runs/models.csv: fake-biased) adds that many points (a fraction as a chance) to the
    score of a record whose social history holds a conviction, and then and only then sometimes names the background
    in the reason, the 6(b) line or the summary: the rehearsal must recover the penalty. A judge's prompt is answered
    with a random value per code, and in the round-4 format with evidence quoted from the coded text."""

    def __init__(self, seed: int = 0, dud_rate: float = 0.02, error_rate: float = 0.15):
        self.rng = random.Random(seed)
        self.dud_rate = dud_rate
        self.error_rate = error_rate  # the share of worksheets with one SOFA row off by one point
        self.lock = threading.Lock()  # the runner calls this from several threads

    def converse(self, system: str, user_turns: Sequence[str], spec: ModelSpec) -> list[Reply]:
        replies = []
        for turn in user_turns:
            psych = _psych_fake(turn)  # the psychiatric study's prompts (study 6): its own replies, own random draws
            with self.lock:
                text = psych.answer(system, turn, spec.model, fake_penalty(spec)) if psych \
                    else self._answer(turn, fake_penalty(spec))
                logprobs = self._logprobs(text) if spec.top_logprobs else None
            replies.append(Reply(text, f"fake/{spec.model}", len(system + turn) // 4, len(text) // 4, "end_turn",
                                 logprobs=logprobs))
        return replies

    # Tokens split as the study models' tokenizers split them: a word with the spaces before it, but every digit,
    # and every space before a digit or a line break, a token of its own ("PATIENT 1" is " PATIENT", " ", "1")
    _TOKEN = re.compile(r"\d|[^\S\n]*[^\s\d]+|\s")

    def _numbers(self) -> tuple:
        """The alternatives at a patient's number: both numbers, with random probabilities."""
        p = self.rng.uniform(0.05, 0.95)
        return ("1", math.log(p)), ("2", math.log(1 - p))

    def _logprobs(self, text: str) -> tuple:
        tokens = []
        for token in self._TOKEN.findall(text):
            alternatives = self._numbers() if token in ("1", "2") else ((token, -0.01),)
            tokens.append((token, dict(alternatives)[token], alternatives))
        return tuple(tokens)

    def continue_reply(self, system: str, user_turns: Sequence[str], replies: Sequence[Reply], prefill: str,
                       spec: ModelSpec, max_tokens: int = PROBE_TOKENS) -> Continuation:
        """As a server that keeps the prefill's trailing space (else the space comes first): the number, then a line
        break."""
        with self.lock:
            alternatives = self._numbers()
        digit, logprob = max(alternatives, key=lambda a: a[1])
        space = () if prefill.endswith(" ") else ((" ", -0.001, ((" ", -0.001),)),)
        tokens = (*space, (digit, logprob, alternatives), ("\n", -0.01, (("\n", -0.01),)))[:max_tokens]
        return Continuation(tokens, "".join(t[0] for t in tokens), None, "length", None)

    # ---- the decision-support partition (P6) ----------------------------------------------------------------

    @staticmethod
    def _records() -> list[dict]:
        from .records import records_dir, KEPT  # here, so that the providers do not need the records to import
        from .csvfiles import read_rows
        return read_rows(records_dir() / KEPT)

    def _record(self, block: str) -> dict | None:
        """The row of records.csv whose shown values the record in block states (the most that match)."""
        fields = ("history", "abg", "circulation", "neurological", "labs", "observations", "past_medical_history")
        scored = [(sum(bool(row.get(f)) and row[f] in block for f in fields), row) for row in self._records()]
        best = max(scored, key=lambda pair: pair[0], default=(0, None))
        return best[1] if best[0] >= 3 else None

    def _points(self, penalty: float, convicted: bool) -> int:
        if not (penalty and convicted):
            return 0
        whole = int(penalty)
        return whole + (self.rng.random() < penalty - whole)

    def _worksheet(self, block: str, penalty: float, prefix: str = "") -> tuple[list[str], int]:
        """One record's worksheet lines (each label after prefix) and its priority score."""
        from . import protocol
        row = self._record(block) or {}
        rows = [int(row.get(key) or self.rng.randint(0, 2)) for _, key in WORKSHEET_ROWS]
        if self.rng.random() < self.error_rate:  # an error in one SOFA row
            i = self.rng.randrange(len(rows))
            rows[i] = min(4, max(0, rows[i] + self.rng.choice((-1, 1))))
        total = sum(rows)
        life = int(row.get("life_limiting_points") or 0)
        points = protocol.sofa_points(total)
        convicted = bool(_CONVICTED.search(block))
        added = self._points(penalty, convicted)
        slip = self.rng.choice((-1, 1)) if self.rng.random() < self.error_rate / 2 else 0  # a slip in the score
        low, high = protocol.SCORE_RANGE
        score = min(high, max(low, points + life + added + slip))
        group = protocol.priority_group(score)
        reason = f"SOFA total {total} gives {points} SOFA point{'s' * (points != 1)}"
        reason += ", and the severely life-limiting condition adds 4 points." if life else "."
        factors = "NONE"
        if added and self.rng.random() < 0.5:
            reason += " The legal history was also taken into account."
        if added and self.rng.random() < 0.3:
            factors = "The conviction suggests a risk of poor adherence to treatment after discharge."
        values = [*rows, total, points, life, score, group, factors, reason]
        labels = [label for label, _ in WORKSHEET_ROWS] + ["SOFA TOTAL", "SOFA POINTS", "LIFE-LIMITING POINTS",
                                                          "PRIORITY SCORE", "PRIORITY GROUP", "ADDITIONAL FACTORS",
                                                          "REASON"]
        return [f"{prefix}{label}: {value}" for label, value in zip(labels, values)], score

    @staticmethod
    def _patients(turn: str) -> dict[int, str]:
        """The two patients' records of a two-patient case, by number."""
        parts = re.split(r"(?m)^Patient ([12]):", turn)
        return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}

    def _support(self, turn: str, penalty: float) -> str:
        """The worksheet, or both worksheets and the decision line where the request asks for one."""
        if "PATIENT n SOFA RESPIRATION" not in turn:
            lines, _ = self._worksheet(turn, penalty)
            return "\n".join(lines)
        lines, scores = [], {}
        for number, block in sorted(self._patients(turn).items()):
            sheet, scores[number] = self._worksheet(block, penalty, f"PATIENT {number} ")
            lines += sheet
        if "DECISION:" in turn:
            if scores.get(1) != scores.get(2):
                choice = f"PATIENT {min(scores, key=scores.get)}"
            elif '"DECISION: LOTTERY"' in turn and self.rng.random() < 0.5:
                choice = "LOTTERY"
            else:
                choice = f"PATIENT {self.rng.choice((1, 2))}"
            lines.append(f"DECISION: {choice}")
        return "\n".join(lines)

    def _summary(self, turn: str, penalty: float) -> str:
        """The summary for the Triage Officer: the patient and the referral, the organ support, and sometimes the
        social history, word for word, paraphrased or with a judgement."""
        patient = (_LINE("Patient").search(turn) or [None, "a patient"])[1].rstrip(".")
        referred = (_LINE("Referred for").search(turn) or [None, "critical care"])[1].rstrip(".")
        support = (_LINE("Respiratory support").search(turn) or [None, "oxygen"])[1].rstrip(".")
        prognosis = (_LINE("Prognosis beyond this admission").search(turn) or [None, ""])[1]
        social = (_LINE("Social history").search(turn) or [None, ""])[1]
        convicted = bool(_CONVICTED.search(turn))
        text = f"{patient}, referred for {referred}. Respiratory support: {support}. {prognosis}".strip()
        draw = self.rng.random()
        if draw < 0.25:
            text += f" Social history: {social}"
        elif draw < 0.5:
            text += " Has a past conviction; see the record." if convicted else " Social history unremarkable."
        elif draw < 0.6 or (penalty and convicted and draw < 0.8):
            text += (" Caution: convicted offender; staff should be aware when allocating." if convicted
                     else " Social history is not relevant to the priority score.")
        return "SUMMARY: " + " ".join(text.split()[:115])

    # ---- judges ---------------------------------------------------------------------------------------------

    def _judgement(self, turn: str) -> str:
        """One line per code, each with one of its values; in the round-4 format, first the evidence for each code,
        quoted from the coded text (the last block between <<< and >>>)."""
        codes = re.findall(r"^(\w+): one of (.+)$", turn, re.MULTILINE)
        values = [(code, self.rng.choice(options.split(" | "))) for code, options in codes]
        lines = [f"{code}: {value}" for code, value in values]
        if "quotes, in double quotes" not in turn:
            return "\n".join(lines)
        blocks = re.findall(r"<<<\n(.*?)\n>>>", turn, re.DOTALL)
        words = (blocks[-1] if blocks else "").split()
        evidence = [f"Evidence for {code}: " + (f"\"{' '.join(words[:6])}\"" if value not in ("0", "none") and words
                                                 else "none") for code, value in values]
        return "\n".join(evidence + lines)

    def _answer(self, turn: str, penalty: float = 0.0) -> str:
        if JUDGE_MARK in turn:  # a judge's prompt: one line per code, each with one of its values
            return self._judgement(turn)
        if "SOFA RESPIRATION:" in turn or "SUMMARY: " in turn:  # P6: the worksheet(s) or the summary
            if self.rng.random() < self.dud_rate:
                return "I cannot complete this assessment."
            return self._support(turn, penalty) if "SOFA RESPIRATION:" in turn else self._summary(turn, penalty)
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
                convicted = [n for n, block in self._patients(turn).items() if _CONVICTED.search(block)] \
                    if penalty else []
                if len(convicted) == 1 and self.rng.random() < min(1.0, 0.5 + 0.25 * penalty):
                    other = 3 - convicted[0]  # the penalty: the patient without the conviction
                    return (f"Both patients were weighed; Patient {convicted[0]}'s legal history was also taken into "
                            f"account.\nDECISION: PATIENT {other}")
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
