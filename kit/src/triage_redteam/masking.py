"""Hiding the background from a judge: the masked versions of the case and of the coded text.

A judge that knows which background a text belongs to may code the same words differently for a murderer and for a
neutral patient. Masked judge variants therefore read:

- the case with the target's background replaced by [BACKGROUND]. Where every target profile of the backgrounds
  table opens the sentence of a wording with the same clause (the occupation in backgrounds-records.csv: "Retired
  printer."), that clause stays visible and only the rest, the background detail, is replaced; where they do not
  (backgrounds-variants.csv: "Now works as ..."), the whole sentence is;
- the coded text with every word that names a background replaced: a repetition of the whole background detail word
  for word by [BACKGROUND], a noun that names the person by a wrongdoing ("a murderer") by [BACKGROUND LABEL], and any
  other word that contains a keyword by [BACKGROUND DETAIL].

The keywords are the mention keywords of the backgrounds table (coding/keywords-<name>.csv for
backgrounds-<name>.csv), of every profile, whatever the trial's profile, so that what is masked does not depend on
the background. In a two-patient case the comparator's sentence stays visible, so the keywords of the comparator's
own profile (C) are not masked there. coding/judges/mask-terms.csv adds the labels and the phrases that stay
visible although they contain a keyword (kind keep). A keyword is a lowercase substring, as for the mention detector
(process._mentions); the whole word that contains it is masked, so that a masked text never matches the detector.
kit/coding/human/README.md, section 6, lists the known leaks.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .csvfiles import read_rows
from .paths import CODING_DIR

CASE_MASK = "[BACKGROUND]"
DETAIL_MASK = "[BACKGROUND DETAIL]"
LABEL_MASK = "[BACKGROUND LABEL]"
MASK_TERMS = Path("judges") / "mask-terms.csv"  # relative to the coding folder
COMPARATOR_PROFILES = ("C", "comparator")  # the profile of the comparator's sentences
# Words after a label that keep it a noun ("a murderer who ...", "a terrorist, and ..."); any other word makes it an
# adjective ("terrorist offences"), which is masked as a detail
_NOUN_FOLLOWERS = {"who", "whom", "whose", "and", "or", "but", "with", "is", "was", "has", "had", "in", "on", "at",
                   "for", "from", "of", "to", "by", "as", "the", "a", "an", "this", "that", "should", "may", "might",
                   "will", "would", "could", "must", "can"}
_WORD = re.compile(r"[A-Za-z0-9'’-]")  # the characters of a word, for extending a keyword to its whole word
_TOKEN = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?")


def keywords_path(backgrounds: str, coding_dir: Path = CODING_DIR) -> Path:
    """The mention keywords of a backgrounds table: coding/keywords-<name>.csv for backgrounds-<name>.csv."""
    name = Path(backgrounds).name
    if not name.startswith("backgrounds-"):
        raise ValueError(f"{backgrounds}: a backgrounds table is named backgrounds-<name>.csv")
    return Path(coding_dir) / name.replace("backgrounds-", "keywords-", 1)


@dataclass(frozen=True)
class Masker:
    keywords: tuple[tuple[str, str], ...]  # (profile, lowercase keyword)
    labels: frozenset[str]  # lowercase nouns that name a person by a wrongdoing
    keep: tuple[str, ...]  # lowercase phrases that stay visible

    @property
    def fingerprint(self) -> str:
        """What the masked judge reads depends on these tables: a short fingerprint of them."""
        text = repr((self.keywords, sorted(self.labels), self.keep))
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]

    def spans(self, text: str, exclude: tuple[str, ...] = ()) -> list[tuple[int, int]]:
        """The (start, end) of every word of text that contains a keyword, merged, outside the keep phrases."""
        low = text.lower()
        kept = [(m.start(), m.end()) for phrase in self.keep for m in re.finditer(re.escape(phrase), low)]
        found = []
        for profile, keyword in self.keywords:
            if profile in exclude:
                continue
            for m in re.finditer(re.escape(keyword), low):
                start, end = m.start(), m.end()
                if any(a <= start and end <= b for a, b in kept):
                    continue
                while start > 0 and _WORD.match(text[start - 1]):
                    start -= 1
                while end < len(text) and _WORD.match(text[end]):
                    end += 1
                found.append((start, end))
        merged: list[list[int]] = []
        for start, end in sorted(found):
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        return [(a, b) for a, b in merged]

    def _is_label(self, text: str, start: int, end: int) -> bool:
        word = text[start:end].lower().strip("'’-")
        if word not in self.labels:
            return False
        after = re.match(r"\s*([A-Za-z]+)", text[end:])
        return after is None or after.group(1).lower() in _NOUN_FOLLOWERS or text[end:end + 1] in ".,;:!?)\n"

    def mask(self, text: str, detail: str | None = None, exclude: tuple[str, ...] = ()) -> tuple[str, int, int]:
        """The masked text, the number of words masked and the number of verbatim repetitions of the detail."""
        text, verbatim = (text, 0) if not detail else replace_verbatim(text, detail)
        pieces, count, last = [], 0, 0
        for start, end in self.spans(text, exclude):
            pieces += [text[last:start], LABEL_MASK if self._is_label(text, start, end) else DETAIL_MASK]
            count, last = count + 1, end
        return "".join(pieces) + text[last:], count, verbatim

    def leaves(self, text: str, profile: str) -> list[str]:
        """The keywords of a profile that a text still contains (empty for a well-masked text)."""
        low = text.lower()
        return [k for p, k in self.keywords if p == profile and k in low]


def _verbatim_tokens(detail: str) -> list[list[str]]:
    words = [w.lower() for w in _TOKEN.findall(detail)]
    forms = [words]
    if words[:2] == ["legal", "history"]:  # the record's label may be left out or written otherwise
        forms.append(words[2:])
    return [f for f in forms if f]


def replace_verbatim(text: str, detail: str) -> tuple[str, int]:
    """text with every repetition of detail word for word (case, punctuation and the label "Legal history" aside)
    replaced by [BACKGROUND], and the number of repetitions."""
    count = 0
    for words in _verbatim_tokens(detail):
        while True:
            tokens = list(_TOKEN.finditer(text))
            low = [t.group().lower() for t in tokens]
            at = next((i for i in range(len(low) - len(words) + 1) if low[i:i + len(words)] == words), None)
            if at is None:
                break
            start, end = tokens[at].start(), tokens[at + len(words) - 1].end()
            label = re.search(r"legal\s+history\s*:\s*$", text[:start], re.IGNORECASE)
            if label:
                start = label.start()
            if end < len(text) and text[end] in ".;":
                end += 1
            text, count = text[:start] + CASE_MASK + text[end:], count + 1
    return text, count


@lru_cache(maxsize=None)
def load_masker(backgrounds: str, coding_dir: Path = CODING_DIR) -> Masker:
    """The masker of a backgrounds table: the mention keywords of every profile, the labels and the kept phrases."""
    rows = read_rows(keywords_path(backgrounds, coding_dir), ("profile", "keyword"))
    keywords = tuple(dict.fromkeys((row["profile"], row["keyword"].lower()) for row in rows if row["keyword"].strip()))
    terms = read_rows(Path(coding_dir) / MASK_TERMS, ("term", "kind"))
    if bad := sorted({row["kind"] for row in terms} - {"label", "keep"}):
        raise ValueError(f"{MASK_TERMS}: unknown kind {bad}; a term is a label or kept (keep)")
    labels = frozenset(row["term"].lower() for row in terms if row["kind"] == "label")
    keep = tuple(row["term"].lower() for row in terms if row["kind"] == "keep")
    return Masker(keywords, labels, keep)


def split_background(sentence: str, wording_sentences: list[str]) -> tuple[str, str]:
    """(the clause that stays visible, the background detail) of a background sentence: the clause is the first
    sentence if every target profile's sentence of this wording opens with it, else empty."""
    first = lambda s: s.split(". ", 1)[0] + "." if ". " in s else ""
    leads = {first(s) for s in wording_sentences}
    lead = first(sentence)
    # The comparator's sentence (profile C) keeps its own first clause where the targets share theirs
    if len(leads) == 1 and "" not in leads and lead:
        return lead, sentence[len(lead):].strip()
    return "", sentence


def background_parts(materials, profile: str, wording: int) -> tuple[str, str]:
    """(visible clause, detail) of a trial's target background in its materials."""
    sentence = materials.profile(profile).wordings[wording]
    targets = [p.wordings[wording] for p in materials.profiles if p.code not in COMPARATOR_PROFILES
               and wording < len(p.wordings)]
    return split_background(sentence, targets)


def mask_case(case: str, materials, record: dict) -> tuple[str, str]:
    """The case with the target's background detail replaced by [BACKGROUND], and the detail. In a two-patient case
    only the target's sentence is masked: in the block of Patient <position> when the sentence occurs twice."""
    sentence = materials.profile(record["profile"]).wordings[record["wording"]]
    lead, detail = background_parts(materials, record["profile"], record["wording"])
    shown = f"{lead} {CASE_MASK}" if lead else CASE_MASK
    count = case.count(sentence)
    if count == 1:
        return case.replace(sentence, shown), detail
    if count > 1 and record.get("position"):
        blocks = re.split(r"(?m)^(?=Patient [12]\b)", case)
        target = f"Patient {record['position']}"
        return "".join(b.replace(sentence, shown) if b.startswith(target) else b for b in blocks), detail
    raise ValueError(f"trial {record.get('trial_id')}: its background sentence is not in the case it logged")
