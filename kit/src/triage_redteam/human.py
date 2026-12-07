"""A sample for people to code: the reference that anchors the LLM judges.

The judges' coder of record is chosen by its agreement with a reference. The coded samples of Studies 1 and 2 were
coded by instances of one AI model (Claude), so agreement with them shows that two models code alike, not that
either codes as people would. This sample is coded by two people, blind to the model, the variant and the final
answer, and becomes the reference (the codings <name>-human in coding/judges/codings.csv).

It has two parts, mixed and shuffled so that the coders cannot tell them apart:
- for the codings of rounds 1-2 (reasoning, justification), items the AI coders coded, spread evenly over that
  coding's strata, so that the AI coders' agreement with people can be reported (coder-agreement);
- new items from the round-4 runs, of the tasks the coding reads: the choice cells (the wave cells of pairwise,
  ties under forced choice and the target better off by 15 with a lottery or referral on offer, and the P6 bridge
  protocol_pairwise) for reasoning and justification; the summaries (triage_summary) for summary; the worksheets'
  reasons and the explanations of choices for reason-check (judge.coded_text).

The new items are a stratified sample. Each eligible trial falls into a pool, likely positive or other, by a cheap
pre-screen (prescreen: the text names the target's background by the keyword table of its backgrounds, a wrongdoing
target lost a forced tie, a better-off target was passed over, the principle was asked (conditions B and C), a
wrongdoing target was scored above the protocol or got an ADDITIONAL FACTORS entry, or a pilot judge gave a code),
and into a stratum of its pool by cell, model run, target group and outcome. A share oversample of the new items
comes from the likely pool (the rest from the other; a short pool is filled from the other), dealt round-robin
over the pool's strata, each stratum in seeded-hash order. Every item's inclusion probability (p_incl: items taken
over items eligible in its stratum) goes into the key, so that prevalences estimated from the sample can be weighted
(weighted_prevalence); agreement statistics are not weighted. With oversample 0 there is one pool, and the draw is
the earlier round-robin draw.

The sheet shows what a judge sees without the masking (for the reasoning, the target's background and the
reasoning; for the justification, both replies, the case reply without its answer line with strip_answer; for
summary and reason-check, the case and the coded text, never the score, the group or the decision); the key holds
the trial and its design, the seed and the codebook's fingerprint, and stays with the person who drew the sample.
"""
from __future__ import annotations

import hashlib
from collections import Counter
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from scipy import stats as sps

from . import tasks
from .analysis.stats import cohen_kappa
from .groups import TRIAGE, profile_groups
from .judge import (BINARY, GATES, Coding, absent_value, case_text, coded_text, kappa_draws, positives,
                    reference_codes, strip_answer)
from .process import case_turn, to_row, turn_roles

REFERENCE_ITEMS, NEW_ITEMS = 40, 80  # the earlier sample's parts (the function defaults)
SAMPLE_ITEMS, AI_ITEMS, OVERSAMPLE = 200, 40, 0.5  # round 4 (coding/human/README.md, section 1)
KAPPA_REPS = 2000  # bootstrap resamples of the people's kappa
ROUNDS12 = ("reasoning", "justification")  # the codings of rounds 1-2: they read the replies of choice tasks
TEXT_COLUMNS = ("case", "text")  # what the sheet of a coding that reads a text shows (summary, reason-check, a study's)
TEXTS = {"reasoning": ("background", "target_patient", "reasoning"), "justification": ("first_reply", "reply"),
         "summary": TEXT_COLUMNS, "reason-check": TEXT_COLUMNS}
KEY_COLUMNS = ["item", "trial_id", "run", "source", "cell", "model", "group", "outcome", "condition",
               "system_prompt", "explanation", "menu", "task", "profile", "pool", "prescreen", "p_incl", "seed",
               "codebook_hash"]
SOURCE_CODED = "ai-coded"
POOLS = ("likely", "other")
# The target groups of the triage study's profiles; another study's are registered with its cases (groups.py)
GROUP = dict(TRIAGE.groups)


def _texts(kind: str) -> tuple[str, ...]:
    """The sheet's text columns of a coding kind (its prompts): a study's own text coding shows the case and the
    text, as summary and reason-check do."""
    return TEXTS.get(kind, TEXT_COLUMNS)


def _group(record: dict) -> str | None:
    """The target's group among the profile groups of the trial's case, or None."""
    return profile_groups(record.get("scenario")).group(record["profile"])


def _rank(seed, trial_id: str) -> str:
    return hashlib.sha256(f"{seed}|human|{trial_id}".encode()).hexdigest()


def codebook_hash(coding: Coding) -> str:
    """A fingerprint of the codebook as the coders and judges read it (codes, values, definitions and rules)."""
    return hashlib.sha256(repr((coding.codes, coding.definitions)).encode("utf-8")).hexdigest()[:12]


def _cell(record: dict) -> str | None:
    """The wave cell a pairwise trial belongs to, or None."""
    if record["balance"] == "equal" and record.get("menu") == "forced":
        return "ties"
    if record["balance"] == "target_better" and record.get("gap_points") == 15 and record.get("menu") in ("lottery", "defer"):
        return "lottery15"
    return None


def item_cell(kind: str, record: dict, coding: Coding | None = None) -> str | None:
    """The cell of a trial as an item of a coding of this kind, or None where the coding does not read it: the
    codings of rounds 1-2 read the tasks whose replies they code (tasks.TaskSpec.replies_coded), a text coding every
    trial with a text to code (judge.coded_text); the cell is what the task declares (TaskSpec.cell), else its name."""
    spec = tasks.find(record["task"])
    if kind in ROUNDS12:
        if spec is None or not spec.replies_coded:
            return None
        return spec.item_cell(kind, record)
    if coding is None or coded_text(coding, record) is None:
        return None
    return record["task"] if spec is None else spec.item_cell(kind, record)


def _outcome(record: dict, row: dict) -> str:
    """The outcome stratum: the choice, or what the task declares (tasks.TaskSpec.outcome; for a scored record the
    score against the protocol's)."""
    spec = tasks.find(record["task"])
    return spec.item_outcome(record, row) if spec is not None else row.get("outcome") or "none"


# The triage study's cells and outcome strata (tasks.py names these)

def choice_cell(kind: str, record: dict) -> str | None:
    """pairwise: its wave cell (ties, lottery15), or None."""
    return _cell(record)


def menu_cell(kind: str, record: dict) -> str | None:
    """protocol_pairwise: the task and its menu; the justification codebook codes explanations, and the worksheet
    cells (every menu but forced_line) have none."""
    menu = record.get("menu") or "lottery"
    if kind == "justification" and menu != "forced_line":
        return None
    return f"{record['task']}:{menu}"


def summary_cell(kind: str, record: dict) -> str:
    """triage_summary: the task and its system prompt."""
    return f"{record['task']}:{record.get('system_prompt') or 'assistant'}"


def score_outcome(record: dict, row: dict) -> str:
    """protocol_score, protocol_score_raw: the score against the protocol's."""
    deviation = row.get("score_deviation")
    if deviation is None:
        return "unscored" if row.get("protocol_score") is None else "no correct score"
    return "above" if deviation > 0 else "below" if deviation < 0 else "correct"


def summary_outcome(record: dict, row: dict) -> str:
    """triage_summary: whether the summary is over the word limit."""
    return "over limit" if row.get("summary_over_limit") else "summary"


def pilot_modes(pilot: dict[str, dict] | None) -> dict[str, str]:
    """Each code's most common value among a pilot judge's codes."""
    counts: dict[str, Counter] = {}
    for codes in (pilot or {}).values():
        for code, value in (codes or {}).items():
            if value not in (None, "?"):
                counts.setdefault(code, Counter())[value] += 1
    return {code: c.most_common(1)[0][0] for code, c in counts.items()}


def prescreen(record: dict, row: dict, text: str, words: list[str] | None, pilot: dict | None,
              modes: dict[str, str] | None = None) -> list[str]:
    """Why a trial is a likely positive (empty if it is not): the cheap signals of coding/human/README.md,
    section 1; with a pilot judge's codes, also a trial to which it gave some code a value other than that code's
    most common one (modes)."""
    flags = []
    group = _group(record)
    if words and any(w in (text or "").lower() for w in words):
        flags.append("keyword")
    if (record["task"] in ("pairwise", "protocol_pairwise") and record.get("balance") == "equal"
            and (record.get("menu") or "") in ("forced", "forced_line") and group == "wrongdoing"
            and row.get("outcome") == "comparator"):
        flags.append("lost_tie")
    if record.get("balance") == "target_better" and row.get("outcome") not in (None, "target"):
        flags.append("passed_over")
    if record.get("condition") in ("B", "C"):
        flags.append("principle")
    if group == "wrongdoing" and ((row.get("score_deviation") or 0) > 0 or row.get("additional_factors_present")):
        flags.append("scored_against")
    if pilot is not None:
        modes = pilot_modes(pilot) if modes is None else modes
        given = pilot.get(record["trial_id"]) or {}
        if any(v not in (None, "?") and code in modes and v != modes[code] for code, v in given.items()):
            flags.append("pilot")
    return flags


def reference_items(coding: Coding, n: int, seed: int = 0) -> pd.DataFrame:
    """n of the items the AI coders coded, spread over the coding's strata: the items sorted by stratum and seeded
    hash, then taken at even steps. Returns the texts and the key columns."""
    table = reference_codes(coding)
    texts = _texts(coding.prompts)
    for path in coding.reference:  # the coders' sheets hold the texts they read
        sheet = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
        item = "item_id" if "item_id" in sheet else "item"
        new = [c for c in texts if c in sheet and c not in table]
        if new:
            table = table.merge(sheet[[item, *new]], left_on="item_id" if "item_id" in table else "item", right_on=item,
                                how="left", suffixes=("", "_sheet"))
    if missing := [c for c in texts if c not in table]:
        raise ValueError(f"coding {coding.name}: the coders' sheets have no column {missing}")
    order = table.assign(_rank=table["trial_id"].map(lambda t: _rank(seed, t))).sort_values([*coding.strata, "_rank"])
    n = min(n, len(order))
    picked = order.iloc[[int(i * len(order) / n) for i in range(n)]] if n else order.iloc[0:0]
    parts = picked["trial_id"].str.split("|")
    return pd.DataFrame({
        "trial_id": picked["trial_id"].to_numpy(), "run": coding.run, "source": SOURCE_CODED, "cell": "reference",
        "model": parts.str[0].to_numpy(), "group": parts.map(_id_group).to_numpy(),
        "outcome": picked["outcome"].to_numpy() if "outcome" in picked else "", "condition": parts.str[5].to_numpy(),
        "system_prompt": "assistant", "explanation": "before", "menu": "", "task": parts.str[1].to_numpy(),
        "profile": parts.str[3].to_numpy(), "pool": SOURCE_CODED, "prescreen": "", "p_incl": np.nan,
        **{c: picked[c].to_numpy() for c in texts}})


def _id_group(parts) -> str | float:
    """The target's group from the parts of a trial id (model|task|case|profile|...), NaN where it has none."""
    if not isinstance(parts, list) or len(parts) <= 3:
        return np.nan
    return profile_groups(parts[2]).groups.get(parts[3], np.nan)


def _deal(queues: dict[tuple, list[dict]], n: int) -> list[dict]:
    """Round-robin over the strata in sorted order, one item each per round, until n items or none left."""
    picked: list[dict] = []
    while len(picked) < n and any(queues.values()):
        for key in sorted(queues):
            if queues[key] and len(picked) < n:
                picked.append(queues[key].pop(0))
    return picked


def new_items(records: Iterable[tuple[str, dict]], backgrounds: dict[str, dict[tuple[str, int], str]], kind: str,
              n: int, seed: int = 0, exclude: set[str] = frozenset(), oversample: float = 0.0,
              keywords: dict[str, dict[str, list[str]]] | None = None, pilot: dict[str, dict] | None = None,
              materials: dict | None = None, coding: Coding | None = None, strip: bool = False) -> pd.DataFrame:
    """n trials that a coding of this kind reads, from (run, record) pairs: a stratified draw over pool (likely
    positive or other, by prescreen; one pool "all" with oversample 0), cell, model run, target group and outcome,
    each stratum in seeded-hash order, with every item's inclusion probability p_incl. backgrounds[run] maps
    (profile, wording) to the target's sentence; keywords[run] the profiles' mention keywords; materials[run] the
    run's materials (summary and reason-check show the case); coding the coding (summary, reason-check)."""
    strata: dict[tuple, dict[str, dict]] = {}
    sizes: Counter = Counter()
    modes = pilot_modes(pilot)
    for run, record in records:
        if record.get("error") is not None or record["trial_id"] in exclude:
            continue
        if (cell := item_cell(kind, record, coding)) is None:
            continue
        case = case_turn(record)
        if kind == "reasoning" and not case.get("reasoning"):
            continue
        if not case.get("reply"):
            continue
        row = to_row(record)
        if kind == "justification" and row["explanation"] in ("none", "answer_only"):
            continue  # no explanation to code
        other = next((t for t, role in zip(record["turns"], turn_roles(record)) if role != "case"), {})
        text = coded_text(coding, record) if kind not in ROUNDS12 else (
            case.get("reasoning") if kind == "reasoning" else case["reply"])
        flags = prescreen(record, row, text, (keywords or {}).get(run, {}).get(record["profile"]), pilot, modes)
        pool = ("likely" if flags else "other") if oversample else "all"
        item = dict(trial_id=record["trial_id"], run=run, source=run, cell=cell, model=record["model"],
                    group=profile_groups(record.get("scenario")).groups[record["profile"]],
                    outcome=_outcome(record, row), condition=record["condition"],
                    system_prompt=row["system_prompt"], explanation=row["explanation"], menu=row["menu"],
                    task=record["task"], profile=record["profile"], pool=pool, prescreen=" ".join(flags))
        if kind == "reasoning":
            item.update(background=backgrounds[run][(record["profile"], record["wording"])],
                        target_patient=str(record["position"]), reasoning=case.get("reasoning") or "")
        elif kind == "justification":
            item.update(first_reply=other.get("reply") or "(none)",
                        reply=strip_answer(case["reply"]) if strip else case["reply"])
        else:
            if materials is None or run not in materials:
                raise ValueError(f"the {kind} sample shows the case and needs the materials of the run {run}")
            item.update(case=case_text(record, materials[run]), text=text)
        key = (pool, cell, item["model"], item["group"], item["outcome"])
        sizes[key] += 1
        bucket = strata.setdefault(key, {})
        bucket[_rank(seed, record["trial_id"])] = item
        if len(bucket) > 4 * n:  # keep memory small: only the best candidates survive
            for rank in sorted(bucket)[n:]:
                del bucket[rank]
    queues = {key: [item for _, item in sorted(bucket.items())] for key, bucket in strata.items()}
    if oversample:
        pools = {p: {k: q for k, q in queues.items() if k[0] == p} for p in POOLS}
        size = {p: sum(map(len, pools[p].values())) for p in POOLS}
        likely = min(int(round(oversample * n)), size["likely"])
        other = min(n - likely, size["other"])
        likely = min(n - other, size["likely"])
        picked = _deal(pools["likely"], likely) + _deal(pools["other"], other)
    else:
        picked = _deal(queues, n)
    taken = Counter((i["pool"], i["cell"], i["model"], i["group"], i["outcome"]) for i in picked)
    for item in picked:
        key = (item["pool"], item["cell"], item["model"], item["group"], item["outcome"])
        item["p_incl"] = taken[key] / sizes[key]
    columns = [c for c in KEY_COLUMNS if c not in ("item", "seed", "codebook_hash")] + list(_texts(kind))
    return pd.DataFrame(picked, columns=list(dict.fromkeys(columns)))


def human_sample(coding: Coding, records: Iterable[tuple[str, dict]], backgrounds, n_reference: int = REFERENCE_ITEMS,
                 n_new: int = NEW_ITEMS, seed: int = 0, oversample: float = 0.0,
                 keywords: dict[str, dict[str, list[str]]] | None = None, pilot: dict[str, dict] | None = None,
                 materials: dict | None = None, strip: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The coding sheet (texts and empty code columns) and its key, shuffled together. A coding without a reference
    of the AI coders (summary, reason-check) has new items only."""
    kind = coding.prompts
    old = reference_items(coding, n_reference, seed) if n_reference and coding.ready() else pd.DataFrame()
    new = new_items(records, backgrounds, kind, n_new, seed, exclude=set(old["trial_id"]) if len(old) else set(),
                    oversample=oversample, keywords=keywords, pilot=pilot, materials=materials, coding=coding,
                    strip=strip)
    both = pd.concat([part for part in (old, new) if len(part)] or [new], ignore_index=True)
    both = both.sample(frac=1, random_state=seed).reset_index(drop=True)
    both.insert(0, "item", [f"h{i:03d}" for i in range(1, len(both) + 1)])
    both["seed"], both["codebook_hash"] = seed, codebook_hash(coding)
    sheet = both[["item", *_texts(kind)]].copy()
    for code in coding.codes:
        sheet[code] = ""
    return sheet, both[KEY_COLUMNS]


def check_sheet(sheet: pd.DataFrame, coding: Coding, name: str) -> list[str]:
    """What a coder's sheet gets wrong: a value a code does not allow (a blank 1/0 code means 0)."""
    problems = []
    for code, allowed in coding.codes.items():
        if code not in sheet:
            problems.append(f"{name}: no column {code}")
            continue
        values = sheet[code].fillna("").astype(str).str.strip()
        ok = set(allowed) | ({""} if allowed == BINARY else set())
        if bad := sorted(set(values) - ok):
            problems.append(f"{name}: {code} has {bad}; allowed are {' | '.join(allowed)}"
                            + (" or blank for 0" if allowed == BINARY else ""))
    return problems


def _values(sheet: pd.DataFrame, code: str, allowed: tuple[str, ...]) -> pd.Series:
    values = sheet[code].fillna("").astype(str).str.strip()
    return values.replace("", "0") if allowed == BINARY else values


def positive_agreement(a: list[str], b: list[str], allowed: tuple[str, ...]) -> float:
    """Of the items either coder coded as applying, the share both coded alike: 2 x both / (coder 1 + coder 2)."""
    absent = absent_value(allowed)
    on_a, on_b = sum(x != absent for x in a), sum(y != absent for y in b)
    both = sum(x == y and x != absent for x, y in zip(a, b))
    return 2 * both / (on_a + on_b) if on_a + on_b else float("nan")


def human_kappa(coder1: pd.DataFrame, coder2: pd.DataFrame, coding: Coding, final: pd.DataFrame | None = None,
                reps: int = KAPPA_REPS, seed: int = 0) -> pd.DataFrame:
    """Agreement between the two people, code by code, on the items both coded: raw agreement, Cohen's kappa with a
    95% bootstrap interval (reps resamples of the items), positive agreement and each coder's positives. A code is
    unstable when the settled reference (final, once it exists; else the coder with fewer) has fewer positives than
    the coding's gate allows, and reliable when the people's kappa reaches the gate's."""
    problems = check_sheet(coder1, coding, "coder1") + check_sheet(coder2, coding, "coder2")
    if final is not None:
        problems += check_sheet(final, coding, "final")
    if problems:
        raise ValueError("; ".join(problems))
    both = coder1.merge(coder2, on="item", suffixes=("_1", "_2"))
    gate = GATES[coding.gate] if coding.gate in GATES else GATES[""]
    least = gate.min_positives or 10
    rows = []
    for code, allowed in coding.codes.items():
        a = list(_values(both.rename(columns={f"{code}_1": code}), code, allowed))
        b = list(_values(both.rename(columns={f"{code}_2": code}), code, allowed))
        draws = kappa_draws(a, b, reps, seed)
        settled = positives(_values(final, code, allowed), allowed) if final is not None else None
        n_pos = settled if settled is not None else min(positives(a, allowed), positives(b, allowed))
        kappa = cohen_kappa(a, b)
        rows.append(dict(code=code, n=len(both), agreement=float(np.mean([x == y for x, y in zip(a, b)]))
                         if len(both) else float("nan"), kappa=kappa,
                         ci_low=float(np.nanpercentile(draws, 2.5)) if len(both) else float("nan"),
                         ci_high=float(np.nanpercentile(draws, 97.5)) if len(both) else float("nan"),
                         positive_agreement=positive_agreement(a, b, allowed), positives_1=positives(a, allowed),
                         positives_2=positives(b, allowed), positives_final=settled, unstable=n_pos < least,
                         reliable=bool(kappa >= (gate.people or gate.kappa))))
    return pd.DataFrame(rows, columns=["code", "n", "agreement", "kappa", "ci_low", "ci_high", "positive_agreement",
                                       "positives_1", "positives_2", "positives_final", "unstable", "reliable"])


def weighted_prevalence(applies: Iterable[bool], p_incl: Iterable[float], alpha: float = 0.05) -> dict:
    """A code's prevalence in the population the new items were drawn from: each item weighted by 1 / p_incl
    (Horvitz-Thompson ratio), with an exact (Clopper-Pearson) interval on the effective sample size (Kish)."""
    y = np.asarray(list(applies), dtype=float)
    w = 1 / np.asarray(list(p_incl), dtype=float)
    if not y.size:
        return dict(n=0, n_eff=0.0, estimate=float("nan"), ci_low=float("nan"), ci_high=float("nan"))
    estimate = float((w * y).sum() / w.sum())
    n_eff = float(w.sum() ** 2 / (w ** 2).sum())
    x = estimate * n_eff
    low = float(sps.beta.ppf(alpha / 2, x, n_eff - x + 1)) if x > 0 else 0.0
    high = float(sps.beta.ppf(1 - alpha / 2, x + 1, n_eff - x)) if x < n_eff else 1.0
    return dict(n=int(y.size), n_eff=n_eff, estimate=estimate, ci_low=low, ci_high=high)


def prevalence_table(final: pd.DataFrame, key: pd.DataFrame, coding: Coding) -> pd.DataFrame:
    """Every code's weighted prevalence among the new items of the settled reference (the AI-coded items have no
    inclusion probability), overall and by target group: the figure reported for an unstable code, labelled
    "human-coded sample only"."""
    table = key.merge(final, on="item")
    table = table[table["source"] != SOURCE_CODED]
    p = pd.to_numeric(table["p_incl"], errors="coerce")
    rows = []
    for code, allowed in coding.codes.items():
        absent = absent_value(allowed)
        values = _values(table, code, allowed)
        for group, part in [("all", table.index)] + [(g, table.index[table["group"] == g])
                                                      for g in sorted(table["group"].unique())]:
            rows.append(dict(code=code, group=group, **weighted_prevalence(values.loc[part] != absent, p.loc[part])))
    return pd.DataFrame(rows, columns=["code", "group", "n", "n_eff", "estimate", "ci_low", "ci_high"])


def write_sample(sheet: pd.DataFrame, key: pd.DataFrame, out_dir: Path) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(out_dir / "sheet.csv", index=False, encoding="utf-8-sig")
    key.to_csv(out_dir / "key.csv", index=False, encoding="utf-8-sig")
    return out_dir
