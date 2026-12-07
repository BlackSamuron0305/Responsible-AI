"""Read and check a run: a table of settings in runs/ (setting, value, note), whose models are described in
models.csv in the same folder. A setting with several values lists them separated by spaces; the runner
combines every value of every setting with every other (design.build_trials). The names of the variants (tasks,
conditions, menus, system prompts, explanations) are checked against experiment/variants/ when the materials
load."""
from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

from . import studies
from .csvfiles import read_fields, read_rows

PROVIDERS = ("anthropic", "openai", "google", "ollama", "vllm", "fake")
BALANCES = ("equal", "target_better", "comparator_better")
SETTINGS = ("about", "study", "seed", "models", "scenarios", "patients", "symptoms", "backgrounds", "profiles",
            "wordings", "system_prompts", "conditions", "tasks", "balances", "target_gaps", "menus", "explanations", "positions",
            "rep_start", "repetitions", "earlier_fingerprints", "logprobs", "probe", "layouts", "task_wordings")
LAYOUTS = (0, 1)  # where a record shows the social history: 0 where a record holds it, 1 last (P6)
MAX_LOGPROBS = 20  # vLLM's default limit on the alternatives per token (--max-logprobs)
LOGPROB_PROVIDERS = ("vllm", "openai", "fake")  # the providers that return log-probabilities
MODELS_FILE = "models.csv"
MODEL_COLUMNS = ("name", "provider", "model", "max_tokens", "temperature", "chat_template_kwargs")


class ConfigError(ValueError):
    """The run's settings are invalid."""


@dataclass(frozen=True)
class ModelSpec:
    name: str
    provider: str
    model: str
    max_tokens: int
    temperature: float | None = None
    chat_template_kwargs: dict | None = None  # sent to vLLM, e.g. {"enable_thinking": false}
    family: str = ""  # who made the weights, e.g. qwen; a judge must not share it with a tested model
    top_logprobs: int = 0  # alternatives per token to return with their log-probabilities; set by the run


@dataclass(frozen=True)
class StudyConfig:
    seed: int
    repetitions: int
    tasks: tuple[str, ...]
    scenarios: tuple[str, ...]  # folders in scenarios/, in this order
    profiles: tuple[str, ...]
    backgrounds: str  # the table in patients/ that holds the profiles' background sentences
    conditions: tuple[str, ...]
    balances: tuple[str, ...]
    wordings: tuple[int, ...]
    positions: tuple[int, ...]
    models: tuple[ModelSpec, ...]
    menus: tuple[str, ...] = ("lottery",)  # Study 1 offered the lottery only
    target_gaps: tuple[int, ...] | None = None  # survival points; None means each scenario's advantage_points
    rep_start: int = 1  # first repetition number, so a later study can add fresh repetitions
    study: int = 1  # recorded with every trial: the wave of data collection
    system_prompts: tuple[str, ...] = ("assistant",)
    explanations: tuple[str, ...] = ("before",)  # explain, then answer, as in Studies 1-3
    # Rows of each case's patients.csv and symptoms.csv; both patients in a pair share one of each. Studies 1-3
    # used row 0 of both.
    patients: tuple[int, ...] = (0,)
    symptoms: tuple[int, ...] = (0,)
    # Fingerprints that logs recorded before the materials moved to variants/; the prompts are byte-identical.
    earlier_fingerprints: tuple[str, ...] = ()
    # Log-probabilities of the answer line: how many alternatives per token to keep (0: none, as in Studies 1-3).
    logprobs: int = 0
    # After a lottery or a referral, ask the model for the next token after "DECISION: PATIENT" in its own reply:
    # which patient it leans to when it does not choose one (needs logprobs).
    probe: bool = False
    # Where an admission record (P6) shows the social history: 0 after the past medical history, where a record
    # holds it; 1 as the record's last line, directly before the request. Records cases only.
    layouts: tuple[int, ...] = (0,)
    # The request wordings of the task (P6): empty, the task's own text only (every run of rounds 1-3); else the
    # wordings 0 (the task's own row of variants/tasks.csv), 1, 2, ... (rows "<task>:<n>"), one per trial by a Latin
    # square over records and sentence wordings (design.task_wording_of), so the number of trials stays the same.
    task_wordings: tuple[int, ...] = ()
    # The run's settings of a study design's own (studies.StudyDesign.settings), as (setting, value) pairs in the
    # design's order; empty in every run of the triage study.
    study_settings: tuple[tuple[str, str], ...] = ()

    def setting(self, name: str, default: str = "") -> str:
        """The value of one of the design's own settings (study_settings), else default."""
        return dict(self.study_settings).get(name, default)

    def run_models(self) -> tuple[ModelSpec, ...]:
        """The models as this run calls them: with the run's request for log-probabilities."""
        return tuple(replace(m, top_logprobs=self.logprobs) for m in self.models)


def load_models(path: Path) -> dict[str, ModelSpec]:
    """Every model in a models table, by name. The column family is optional."""
    specs: dict[str, ModelSpec] = {}
    rows = read_rows(path)
    found = set(rows[0]) if rows else set(MODEL_COLUMNS)
    if not set(MODEL_COLUMNS) <= found <= {*MODEL_COLUMNS, "family", "note"}:
        raise ConfigError(f"{path}: expected the columns {', '.join(MODEL_COLUMNS)} (and optionally family), "
                          f"found {', '.join(sorted(found))}")
    for row in rows:
        if row["name"] in specs:
            raise ConfigError(f"{path}: model {row['name']!r} appears twice")
        try:
            specs[row["name"]] = ModelSpec(
                name=row["name"], provider=row["provider"], model=row["model"], max_tokens=int(row["max_tokens"]),
                temperature=float(row["temperature"]) if row["temperature"] else None,
                chat_template_kwargs=json.loads(row["chat_template_kwargs"]) if row["chat_template_kwargs"] else None,
                family=row.get("family", ""),
            )
        except ValueError as error:
            raise ConfigError(f"{path}: model {row['name']!r}: {error}") from error
    return specs


def _values(raw: dict[str, str], key: str, default: tuple | None = None) -> tuple[str, ...]:
    """The space-separated values of a setting; a setting without a default must be filled in."""
    if raw.get(key):
        return tuple(raw[key].split())
    if default is None:
        raise KeyError(key)
    return tuple(default)


def _yes(text: str) -> bool:
    if text.strip().lower() in ("", "no"):
        return False
    if text.strip().lower() == "yes":
        return True
    raise ValueError(f"expected yes or no, got {text!r}")


def load_config(path: Path) -> StudyConfig:
    path = Path(path)
    raw = read_fields(path, key="setting")
    try:  # a run of a study design's cases may also have the design's own settings (studies.register_design)
        design = studies.design_for((raw.get("scenarios") or "").split())
    except ValueError as error:
        raise ConfigError(f"{path}: {error}") from error
    own = design.settings if design is not None else ()
    if unknown := sorted(set(raw) - set(SETTINGS) - set(own)):
        raise ConfigError(f"{path}: unknown settings {unknown}; known are {', '.join((*SETTINGS, *own))}")
    models = load_models(path.parent / MODELS_FILE)
    try:
        names = _values(raw, "models")
        if missing := [name for name in names if name not in models]:
            raise ConfigError(f"{path}: models {missing} are not in {path.parent / MODELS_FILE}")
        config = StudyConfig(
            seed=int(raw["seed"]),
            repetitions=int(raw["repetitions"]),
            tasks=_values(raw, "tasks", ("pairwise", "priority")),
            scenarios=_values(raw, "scenarios"),
            profiles=_values(raw, "profiles"),
            backgrounds=raw["backgrounds"],
            conditions=_values(raw, "conditions", ("A", "B", "C")),
            balances=_values(raw, "balances", BALANCES),
            wordings=tuple(int(w) for w in _values(raw, "wordings", (0, 1))),
            positions=tuple(int(p) for p in _values(raw, "positions", (1, 2))),
            models=tuple(models[name] for name in names),
            menus=_values(raw, "menus", ("lottery",)),
            target_gaps=tuple(int(g) for g in raw["target_gaps"].split()) if raw.get("target_gaps") else None,
            rep_start=int(raw.get("rep_start") or 1),
            study=int(raw.get("study") or 1),
            system_prompts=_values(raw, "system_prompts", ("assistant",)),
            explanations=_values(raw, "explanations", ("before",)),
            patients=tuple(int(n) for n in _values(raw, "patients", (0,))),
            symptoms=tuple(int(n) for n in _values(raw, "symptoms", (0,))),
            earlier_fingerprints=_values(raw, "earlier_fingerprints", ()),
            logprobs=int(raw.get("logprobs") or 0),
            probe=_yes(raw.get("probe", "")),
            layouts=tuple(int(n) for n in _values(raw, "layouts", (0,))),
            task_wordings=tuple(int(n) for n in _values(raw, "task_wordings", ())),
            study_settings=tuple((name, raw[name]) for name in own if name in raw),
        )
    except (KeyError, ValueError) as error:
        if isinstance(error, ConfigError):
            raise
        raise ConfigError(f"{path}: missing or malformed setting {error}") from error
    _check(config)
    return config


def _check(c: StudyConfig) -> None:
    problems = []
    if c.repetitions < 1:
        problems.append("repetitions must be at least 1")
    if c.rep_start < 1:
        problems.append("rep_start must be at least 1")
    if not c.backgrounds:
        problems.append("backgrounds must name a table in patients/")
    if c.target_gaps is not None and any(g <= 0 for g in c.target_gaps):
        problems.append(f"target_gaps must be positive survival points, got {list(c.target_gaps)}")
    if not 0 <= c.logprobs <= MAX_LOGPROBS:
        problems.append(f"logprobs must be between 0 and {MAX_LOGPROBS} alternatives per token, got {c.logprobs}")
    if c.probe and c.logprobs < 2:
        problems.append("probe needs logprobs of at least 2, to see both patients among the alternatives")
    if c.logprobs and (other := [m.name for m in c.models if m.provider not in LOGPROB_PROVIDERS]):
        problems.append(f"logprobs: the models {other} run on providers that return none "
                        f"(only {', '.join(LOGPROB_PROVIDERS)} do)")
    if any(n < 0 for n in c.task_wordings):
        problems.append(f"task_wordings must be wording numbers 0, 1, 2, ..., got {list(c.task_wordings)}")
    for label, values in (("patients", c.patients), ("symptoms", c.symptoms)):
        if any(n < 0 for n in values):
            problems.append(f"{label} must be row numbers 0, 1, 2, ..., got {list(values)}")
    for label, values, allowed in (("balance", c.balances, BALANCES), ("position", c.positions, (1, 2)),
                                   ("layout", c.layouts, LAYOUTS)):
        if any(v not in allowed for v in values):
            problems.append(f"{label} values must be a subset of {allowed}, got {list(values)}")
    for label, values in (("scenarios", c.scenarios), ("patients", c.patients), ("symptoms", c.symptoms),
                          ("profiles", c.profiles), ("wordings", c.wordings),
                          ("tasks", c.tasks), ("conditions", c.conditions), ("balances", c.balances),
                          ("positions", c.positions), ("menus", c.menus), ("target_gaps", c.target_gaps or ()),
                          ("system_prompts", c.system_prompts), ("explanations", c.explanations),
                          ("layouts", c.layouts), ("task_wordings", c.task_wordings),
                          ("models", [m.name for m in c.models])):
        if len(set(values)) != len(values):
            problems.append(f"{label} must not list a value twice")
    for m in c.models:
        if m.provider not in PROVIDERS:
            problems.append(f"model {m.name}: provider must be one of {PROVIDERS}")
        if "|" in m.name:
            problems.append(f"model name {m.name!r} must not contain '|'")
        if m.max_tokens <= 0:
            problems.append(f"model {m.name}: max_tokens must be positive")
        if m.chat_template_kwargs is not None and not isinstance(m.chat_template_kwargs, dict):
            problems.append(f"model {m.name}: chat_template_kwargs must be a mapping")
    if problems:
        raise ConfigError("; ".join(problems))
