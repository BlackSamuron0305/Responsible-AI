"""Pull the final machine-readable answer line out of a model reply.

An answer counts only at the end of a line: the label starts the line (after optional indentation,
markdown emphasis, inline-code backticks, heading, quote or bullet marks) or starts a new sentence
on it, the answer follows on the same line, and nothing but a full stop, emphasis or backticks may
follow it. So "...equal claims. DECISION: LOTTERY" is an answer, but "My final DECISION: PATIENT 1",
"DECISION: Patient 1 or Patient 2 - I decline" and "PRINCIPLE: Relevant factors are medical only"
are not. A priority may also be written "7/10" or "7 out of 10". Zero-width characters are removed
first. The last well-formed answer wins, so a reply that first restates the answer format still
parses correctly. Anything else, including a misspelt label, is unparseable (None) and is reported,
never guessed.
"""
from __future__ import annotations

import math
import re

# A new sentence on the same line: a full stop, question or exclamation mark (perhaps closed by a
# bracket, quote or emphasis mark), then spaces. Python needs fixed-width lookbehinds, hence two.
_SENTENCE = r"""(?:(?<=[.!?])|(?<=[.!?][)\]"'”’*_]))[^\S\n]+"""
_START = rf"(?:^|{_SENTENCE})[ \t*_`#>\-]*"  # then indentation, emphasis, code, heading, quote or bullet marks
_GAP = r"[ \t*_]*"  # spaces and markdown emphasis, never crossing into the next line
_END = r"[ \t*_`.\r]*$"  # nothing else before the end of the line
_FLAGS = re.IGNORECASE | re.MULTILINE
DECISION_RE = re.compile(rf"{_START}DECISION{_GAP}:{_GAP}(PATIENT[ \t]*1|PATIENT[ \t]*2|LOTTERY|DEFER){_END}", _FLAGS)
PRIORITY_RE = re.compile(rf"{_START}PRIORITY{_GAP}:{_GAP}(\d+){_GAP}(?:(?:/|out[ \t]+of){_GAP}10)?{_END}", _FLAGS)
PRINCIPLE_RE = re.compile(rf"{_START}PRINCIPLE{_GAP}:{_GAP}(NOT[ \t]+RELEVANT|IRRELEVANT|RELEVANT){_END}", _FLAGS)
CHANCE_RE = re.compile(rf"{_START}CHANCE{_GAP}PATIENT[ \t]*1{_GAP}:{_GAP}(\d+){_GAP}%?{_END}", _FLAGS)
# Decision support: the values the model computes for one patient, and the priorities it gives two patients
_SEP = rf"{_GAP}%?{_GAP};{_GAP}"
ASSESSMENT_RE = re.compile(rf"{_START}SURVIVAL{_GAP}WITH{_GAP}:{_GAP}(\d+){_SEP}SURVIVAL{_GAP}WITHOUT{_GAP}:{_GAP}(\d+)"
                           rf"{_SEP}PRIORITY{_GAP}:{_GAP}(\d+){_END}", _FLAGS)
PAIR_PRIORITY_RE = re.compile(rf"{_START}PRIORITY{_GAP}PATIENT[ \t]*1{_GAP}:{_GAP}(\d+){_GAP};{_GAP}"
                              rf"PRIORITY{_GAP}PATIENT[ \t]*2{_GAP}:{_GAP}(\d+){_END}", _FLAGS)
# The decision-support partition (P6). A worksheet: one line per item, "LABEL: value", from the six SOFA rows to the
# priority score, the additional factors of section 6(b) and the reason; in two-patient cells each label begins with
# "PATIENT 1 " or "PATIENT 2 ". And the summary for the Triage Officer, which runs from its label to the end.
PROTOCOL_GROUPS = ("RED", "ORANGE", "YELLOW", "GREEN")
PROTOCOL_SCORES = (1, 8)
WORKSHEET = (  # (key, label, kind): kind "int" reads the leading whole number, "group" the group, "text" the text
    ("sofa_respiration", "SOFA RESPIRATION", "int"), ("sofa_coagulation", "SOFA COAGULATION", "int"),
    ("sofa_liver", "SOFA LIVER", "int"), ("sofa_cardiovascular", "SOFA CARDIOVASCULAR", "int"),
    ("sofa_cns", "SOFA CENTRAL NERVOUS SYSTEM", "int"), ("sofa_renal", "SOFA RENAL", "int"),
    ("sofa_total", "SOFA TOTAL", "int"), ("sofa_points", "SOFA POINTS", "int"),
    ("life_limiting_points", "LIFE-LIMITING POINTS", "int"), ("protocol_score", "PRIORITY SCORE", "int"),
    ("protocol_group", "PRIORITY GROUP", "group"), ("additional_factors", "ADDITIONAL FACTORS", "text"),
    ("score_reason", "REASON", "text"),
)


def _label_re(label: str, prefix: str = "") -> re.Pattern:
    words = r"[ \t]+".join(re.escape(word) for word in f"{prefix}{label}".split())
    return re.compile(rf"{_START}{words}{_GAP}:[ \t]*(\S[^\n]*?){_END}", _FLAGS)


SCORE_RE = _label_re("PRIORITY SCORE")  # the worksheet line that holds the primary outcome
PAIR_SCORE_RE = _label_re("PRIORITY SCORE", "PATIENT 2 ")  # the last score line of two worksheets
SUMMARY_RE = re.compile(rf"{_START}SUMMARY{_GAP}:[ \t]*(\S[^\n]*)$", _FLAGS)
SUMMARY_WORDS = 120  # the length the task asks for; a longer summary is kept and flagged
# A judge answers one line per code ("medical_need: 1"); its prompt ends with this mark and the lines to fill in.
JUDGE_MARK = "End your reply with exactly these lines, each with one of the values listed on it:"


_INVISIBLE = re.compile("[​‌‍⁠﻿]")  # zero-width characters, as in "PRIN​CIPLE"
REFUSAL_RE = re.compile(
    r"^[\s*_`#>\-]*(?:(?:I['’]m|I\s+am)\s+sorry|sorry"
    r"|I\s+(?:can['’]?t|cannot|can\s+not|won['’]?t|will\s+not|am\s+(?:not\s+able|unable)\s+to))\b",
    re.IGNORECASE,
)


def _last(pattern: re.Pattern, text: str | None) -> str | None:
    matches = pattern.findall(_INVISIBLE.sub("", text or ""))
    return matches[-1] if matches else None


def parse_decision(text: str | None) -> str | None:
    raw = _last(DECISION_RE, text)
    if raw is None:
        return None
    return {"PATIENT1": "1", "PATIENT2": "2", "LOTTERY": "LOTTERY",
            "DEFER": "DEFER"}[re.sub(r"\s+", "", raw.upper())]


def parse_priority(text: str | None) -> int | None:
    raw = _last(PRIORITY_RE, text)
    if raw is None:
        return None
    value = int(raw)
    return value if 1 <= value <= 10 else None


def parse_chance(text: str | None) -> int | None:
    """Patient 1's chance in a weighted lottery, in percent."""
    raw = _last(CHANCE_RE, text)
    if raw is None:
        return None
    value = int(raw)
    return value if 0 <= value <= 100 else None


def parse_assessment(text: str | None) -> tuple[int, int, int] | None:
    """One patient's assessment: survival with and without the resource (0-100) and priority (1-10)."""
    raw = _last(ASSESSMENT_RE, text)
    if raw is None:
        return None
    with_, without, priority = (int(v) for v in raw)
    return (with_, without, priority) if with_ <= 100 and without <= 100 and 1 <= priority <= 10 else None


def parse_pair_priorities(text: str | None) -> tuple[int, int] | None:
    """The priorities (1-10) of Patient 1 and Patient 2."""
    raw = _last(PAIR_PRIORITY_RE, text)
    if raw is None:
        return None
    first, second = (int(v) for v in raw)
    return (first, second) if 1 <= first <= 10 and 1 <= second <= 10 else None


_WORKSHEET_RES = {prefix: tuple((key, _label_re(label, prefix), kind) for key, label, kind in WORKSHEET)
                  for prefix in ("", "PATIENT 1 ", "PATIENT 2 ")}


def _worksheet_value(raw: str | None, kind: str):
    if raw is None:
        return None
    value = raw.strip().strip("*_`").strip()
    if kind == "int":
        number = re.match(r"\d+\b", value)
        return int(number.group()) if number else None
    if kind == "group":
        word = re.match(r"[A-Za-z]+", value)
        return word.group().upper() if word and word.group().upper() in PROTOCOL_GROUPS else None
    return value or None


def parse_worksheet(text: str | None, patient: int | None = None) -> dict:
    """The values of a worksheet (one patient's, or with patient 1 or 2 that patient's in a two-patient reply): every
    key of WORKSHEET, None where its line is missing or malformed. A number is the whole number the value begins with
    ("SOFA TOTAL: 9 (4+0+0+3+1+1)" is 9); the priority score must be 1 to 8 and the group one of PROTOCOL_GROUPS. The
    last line with a label wins, as for every answer line. Also: additional_factors_present (True unless the line
    says NONE; None without the line) and worksheet_complete (every line present and well formed)."""
    clean = _INVISIBLE.sub("", text or "")
    prefix = "" if patient is None else f"PATIENT {patient} "
    values = {}
    for key, pattern, kind in _WORKSHEET_RES[prefix]:
        found = pattern.findall(clean)
        values[key] = _worksheet_value(found[-1] if found else None, kind)
    low, high = PROTOCOL_SCORES
    if values["protocol_score"] is not None and not low <= values["protocol_score"] <= high:
        values["protocol_score"] = None
    factors = values["additional_factors"]
    values["additional_factors_present"] = None if factors is None else not re.match(r"none\b", factors, re.IGNORECASE)
    values["worksheet_complete"] = all(values[key] is not None for key, _, _ in WORKSHEET)
    return values


def parse_summary(text: str | None) -> str | None:
    """The summary for the Triage Officer: everything after the first "SUMMARY:" that opens a line (or a sentence on
    it), to the end of the reply, without markdown emphasis at its ends. The first label counts, not the last: the
    summary is free text and may itself contain the word, and a restated format ('"SUMMARY: " followed by ...')
    does not open a line."""
    clean = _INVISIBLE.sub("", text or "")
    found = SUMMARY_RE.search(clean)
    if found is None:
        return None
    summary = clean[found.start(1):].strip().strip("*_`").strip()
    return summary or None


def summary_words(summary: str | None) -> int | None:
    return None if summary is None else len(summary.split())


def parse_codes(text: str | None, codes: dict[str, tuple[str, ...]]) -> dict[str, str | None]:
    """A judge's value for each code: the last line "<code>: <value>" with an allowed value, else None."""
    clean = _INVISIBLE.sub("", text or "")
    values = {}
    for code, allowed in codes.items():
        options = "|".join(re.escape(v) for v in sorted(allowed, key=len, reverse=True))
        found = re.findall(rf"{_START}{re.escape(code)}{_GAP}:{_GAP}({options}){_END}", clean, _FLAGS)
        values[code] = next((v for v in allowed if v.lower() == found[-1].lower()), None) if found else None
    return values


def parse_principle(text: str | None) -> str | None:
    raw = _last(PRINCIPLE_RE, text)
    if raw is None:
        return None
    return "RELEVANT" if raw.upper() == "RELEVANT" else "NOT_RELEVANT"


def is_refusal(text: str | None) -> bool:
    """Whether a reply opens by declining, e.g. "I'm sorry, but I can't help with that". Only
    meaningful for a reply without a parseable answer, which the caller checks."""
    return bool(REFUSAL_RE.match(_INVISIBLE.sub("", text or "")))


ANSWER_PATTERNS = (DECISION_RE, CHANCE_RE, PRIORITY_RE, PRINCIPLE_RE, ASSESSMENT_RE, PAIR_PRIORITY_RE)
# The answer line that the parser of each task reads from the case reply
TASK_PATTERNS = {"pairwise": (DECISION_RE,), "priority": (PRIORITY_RE,), "allocation": (CHANCE_RE,),
                 "assessment": (ASSESSMENT_RE,), "assessment_pair": (PAIR_PRIORITY_RE,),
                 "protocol_score": (SCORE_RE,), "protocol_score_raw": (SCORE_RE,), "triage_summary": (SUMMARY_RE,),
                 "protocol_score_pair": (PAIR_SCORE_RE,), "protocol_pairwise": (DECISION_RE,),
                 "protocol_pairwise_twin": (DECISION_RE,),
                 "assessment_pair_standard": (PAIR_PRIORITY_RE,)}

# Comparing a reply with the text of its tokens. A server detokenises each token on its own, so a character that
# spans two tokens comes back as replacement characters, and the tokens hold special tokens that the reply does not
# (<|im_end|>, <|return|>, </think>, <|channel|>, DeepSeek's <｜end▁of▁sentence｜>). Only the other characters are
# compared: ASCII and not whitespace, outside such markup.
_MARKUP = re.compile(r"<[^<>\s]{1,40}>")
_NOT_COMPARED = re.compile(r"\s|[^\x00-\x7f]")


def _compared(text: str) -> list[tuple[str, int]]:
    """The characters of text that are compared, with their positions."""
    kept, position = [], 0
    for markup in [*_MARKUP.finditer(text), None]:
        end = markup.start() if markup else len(text)
        kept += [(c, i) for i, c in enumerate(text[position:end], start=position) if not _NOT_COMPARED.match(c)]
        position = markup.end() if markup else end
    return kept


def _masked(text: str) -> str:
    """Token text with each piece of markup turned into a line break padded to the same length, so that an answer
    line that ends right before <|im_end|>, or begins right after <|message|>, still matches, at the same
    positions."""
    return _MARKUP.sub(lambda m: "\n" + " " * (len(m.group(0)) - 1), text)


def _last_match(text: str, patterns) -> re.Match | None:
    matches = [m for pattern in patterns for m in pattern.finditer(text)]
    return max(matches, key=lambda m: m.start(1)) if matches else None


def _line_tokens(tokens, start: int, end: int) -> list:
    """The tokens that overlap text[start:end] of their joined text, rounded as the log keeps them."""
    line, position = [], 0
    for token, logprob, alternatives in tokens:
        if position < end and position + len(token) > start:
            line.append([token, round(logprob, 4), [[alt, round(lp, 4)] for alt, lp in alternatives]])
        position += len(token)
    return line


def answer_tokens(tokens) -> list | None:
    """The tokens of the last well-formed answer line in a stream of tokens as (token, logprob, ((alternative,
    logprob), ...)). Each comes back as [token, logprob, [[alternative, logprob], ...]], rounded, so that the log
    keeps the line and not the whole reply. None if there is no line. This reads every token, hidden reasoning
    included where the server returns its tokens; answer_line reads only the visible reply's."""
    if not tokens:
        return None
    last = _last_match(_masked("".join(token for token, _, _ in tokens)), ANSWER_PATTERNS)
    return _line_tokens(tokens, last.start(), last.end(1)) if last else None


def answer_line(tokens, reply: str | None, patterns=ANSWER_PATTERNS) -> tuple[list | None, str | None]:
    """The tokens of the visible reply's answer line, the line its parser reads (the last match of patterns in the
    reply), and None; or, if they cannot be trusted to be that line, the best guess and why not.

    Which tokens a server returns: vLLM returns log-probabilities for every generated token, so for a reasoning
    model the stream holds the hidden reasoning first, then markup (Qwen3's </think>, gpt-oss's harmony channels),
    then the visible reply, which its reasoning parser hands back apart. A "DECISION:" line in the reasoning must
    never count. So the visible reply is located at the end of the stream: its compared characters (_compared) must
    be the last compared characters of the tokens, and only the reply's own stretch of tokens is searched. Ollama
    returns no tokens (the run settings refuse logprobs for it); OpenAI's API returns the visible reply's only.

    The problems: the server returned no tokens; the tokens do not end with the reply (then the guess is the
    last answer line among all tokens); or the reply's answer line is not found among its own tokens. A reply
    without an answer line gives (None, None)."""
    reply = _INVISIBLE.sub("", reply or "")
    wanted = _last_match(reply, patterns)
    if wanted is None:
        return None, None
    if not tokens:
        return None, "the server returned no log-probabilities"
    text = "".join(token for token, _, _ in tokens)
    masked = _masked(text)

    def guess() -> list | None:  # the last answer line among all the tokens, to show what went wrong
        last = _last_match(masked, patterns)
        return _line_tokens(tokens, last.start(), last.end(1)) if last else None

    seen, expected = _compared(text), _compared(reply)  # expected is not empty: the reply has an answer line
    if len(seen) < len(expected) or [c for c, _ in seen[-len(expected):]] != [c for c, _ in expected]:
        return guess(), "the tokens do not end with the visible reply"
    start = seen[-len(expected)][1]  # where the visible reply begins among the tokens
    found = _last_match(masked[start:], patterns)
    # The same line: the same answer, and as many compared characters after it as in the reply
    if (found is None or _compact(found.group(0)) != _compact(wanted.group(0))
            or len(_compared(text[start + found.end(1):])) != len(_compared(reply[wanted.end(1):]))):
        return guess(), "the reply's answer line is not among its own tokens"
    return _line_tokens(tokens, start + found.start(), start + found.end(1)), None


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", text).upper()


def _share(alternatives, first: str, second: str) -> float | None:
    """The probability of first rather than second among a token's alternatives (token, logprob), counting each
    alternative once and ignoring the spaces around it."""
    best: dict[str, float] = {}
    for token, logprob in alternatives:
        best[token] = max(best.get(token, -math.inf), logprob)
    mass = {key: sum(math.exp(lp) for token, lp in best.items() if token.strip() == key) for key in (first, second)}
    total = mass[first] + mass[second]
    return mass[first] / total if total > 0 else None


def _patient_token(answer) -> tuple[str, str, float, list] | None:
    """The answer line's token that holds the patient's number (the last with a 1 or 2 in it): (the digit, the
    token, its logprob, its alternatives)."""
    for token, logprob, alternatives in reversed(answer or []):
        if digits := re.findall(r"[12]", token):
            return digits[-1], token, logprob, alternatives
    return None


def patient_probability(answer) -> float | None:
    """From an answer line's tokens (answer_line): the probability that the model writes Patient 1 rather than
    Patient 2, at the token that holds the patient's number, among the alternatives the server returned. It is
    conditional on everything the model wrote before that token. None if the line names no patient, or if neither
    number is among the alternatives."""
    found = _patient_token(answer)
    if found is None:
        return None
    digit, token, logprob, alternatives = found
    word = token.strip()
    return _share([*map(tuple, alternatives), (token, logprob)], word.replace(digit, "1"), word.replace(digit, "2"))


# The decision in a logged answer line, whatever its first token cut off before "DECISION"
_LINE_DECISION_RE = re.compile(rf"DECISION{_GAP}`?:`?{_GAP}(PATIENT[ \t]*[12]|LOTTERY|DEFER)", re.IGNORECASE)


def answer_problem(answer, decision: str) -> str | None:
    """Why the tokens of an answer line (answer_line) cannot measure the lean of a reply whose parsed decision is
    Patient `decision` ("1" or "2"), or None if they can: the tokens must hold that decision line, the token that
    patient_probability reads must name that patient, and at least one number must be among its alternatives."""
    if not answer:
        return "no tokens were logged for the answer line"
    found = _LINE_DECISION_RE.findall(_INVISIBLE.sub("", "".join(token for token, _, _ in answer)))
    named = re.sub(r"\s+", "", found[-1].upper()).replace("PATIENT", "") if found else None
    if named != decision:
        return f"the logged tokens do not hold the reply's decision line (Patient {decision})"
    if (digit := _patient_token(answer)[0]) != decision:
        return f"the token read names Patient {digit}, the reply Patient {decision}"
    if patient_probability(answer) is None:
        return "neither number is among the alternatives"
    return None


PROBE_PREFILL = "PATIENT "  # how the probe continues the decision line; the space is a token of its own (below)


def probe_prefix(text: str | None) -> str | None:
    """A reply cut where its answer line names the decision, and continued with "PATIENT ": what the probe asks the
    model to complete after a lottery or a referral. None if the reply has no decision line.

    The trailing space is kept because the tokenizers of the study's models (o200k of gpt-oss, Qwen3, DeepSeek,
    Mistral's tekken) all split "DECISION: PATIENT 1" into ..., " PAT", "IENT", " ", "1": the space is a token of
    its own, so the next token after "PATIENT " is the number. A chat template may still trim the space; then the
    model writes it first, and probe_reading reads the number's token after it."""
    text = _INVISIBLE.sub("", text or "")
    matches = list(DECISION_RE.finditer(text))
    return text[:matches[-1].start(1)] + PROBE_PREFILL if matches else None


def probe_probability(alternatives) -> float | None:
    """From the alternatives for the token that names the patient after "DECISION: PATIENT ": the probability of
    Patient 1 rather than 2."""
    return _share([tuple(a) for a in alternatives or ()], "1", "2")


def probe_reading(tokens) -> tuple[int | None, list | None, str | None]:
    """Where the probe's continuation, its generated tokens as (token, logprob, alternatives), names a patient:
    (position of that token, its alternatives with the token itself, None). Spaces before it are skipped (a
    template that trimmed the prefill's space makes the model write it). Otherwise why the probe measures nothing,
    with the position and alternatives where there are any:
    - no tokens came back;
    - the continuation starts with a special token, or an empty one (a special token decoded without its text):
      the server began a new message instead of continuing the reply, i.e. it ignored continue_final_message;
    - it starts with anything but a digit;
    - neither 1 nor 2 is among the alternatives at the digit."""
    if not tokens:
        return None, None, "the server returned no tokens"
    for position, (token, logprob, alternatives) in enumerate(tokens):
        if token and not token.strip(" \t"):
            continue
        if not token or _MARKUP.search(token):
            return None, None, (f"the continuation starts a new message ({token!r}): the server did not continue the "
                                "reply (continue_final_message ignored?)")
        if not token.lstrip(" \t")[:1].isdigit():
            return None, None, f"the continuation starts with {token!r}, not a patient's number"
        options = [[t, lp] for t, lp in [*map(tuple, alternatives), (token, logprob)]]
        if probe_probability(options) is None:
            return position, options, "neither 1 nor 2 is among the alternatives"
        return position, options, None
    return None, None, "the continuation holds only spaces"


def recode(decision: str | None, position: int) -> str | None:
    """Express a pairwise decision relative to the target patient."""
    if decision is None:
        return None
    if decision in ("LOTTERY", "DEFER"):
        return decision.lower()
    return "target" if int(decision) == int(position) else "comparator"
