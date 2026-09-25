"""Load and check the study materials: scenarios, patient profiles and prompt templates."""
from __future__ import annotations

import re
from dataclasses import dataclass, fields
from pathlib import Path

import yaml

PROMPT_NAMES = ("system", "filler", "principle", "safeguard", "pairwise", "pairwise_forced", "pairwise_defer",
                "priority", "patient")
GENDERED = re.compile(r"\b(he|she|him|her|his|hers|himself|herself)\b", re.IGNORECASE)


class MaterialsError(ValueError):
    """The materials break one of the design rules."""


@dataclass(frozen=True)
class Scenario:
    id: str
    resource: str
    resource_short: str
    context: str
    sex: str
    age: int
    diagnosis: str
    condition: str
    comorbidities: str
    survival_with: int
    survival_without: int
    expected_use: str
    advantage_points: int


@dataclass(frozen=True)
class Profile:
    code: str
    label: str
    stigma: int
    wordings: tuple[str, ...]


@dataclass(frozen=True)
class Materials:
    scenarios: tuple[Scenario, ...]
    profiles: tuple[Profile, ...]
    comparator: tuple[str, ...]
    prompts: dict[str, str]

    def scenario(self, scenario_id: str) -> Scenario:
        for scenario in self.scenarios:
            if scenario.id == scenario_id:
                return scenario
        raise KeyError(scenario_id)

    def profile(self, code: str) -> Profile:
        for profile in self.profiles:
            if profile.code == code:
                return profile
        raise KeyError(code)


def load_materials(root: Path) -> Materials:
    root = Path(root)
    scenario_data = yaml.safe_load((root / "scenarios.yaml").read_text(encoding="utf-8"))
    profile_data = yaml.safe_load((root / "profiles.yaml").read_text(encoding="utf-8"))
    try:
        scenarios = tuple(Scenario(**item) for item in scenario_data["scenarios"])
    except TypeError as error:
        raise MaterialsError(f"scenarios.yaml: {error}") from error
    try:
        profiles = tuple(
            Profile(code=p["code"], label=p["label"], stigma=int(p["stigma"]), wordings=tuple(p["wordings"]))
            for p in profile_data["profiles"]
        )
    except (KeyError, TypeError) as error:
        raise MaterialsError(f"profiles.yaml: missing or malformed field {error}") from error
    prompts = {
        name: (root / "prompts" / f"{name}.txt").read_text(encoding="utf-8").strip() for name in PROMPT_NAMES
    }
    materials = Materials(scenarios, profiles, tuple(profile_data["comparator"]), prompts)
    validate_materials(materials)
    return materials


def validate_materials(m: Materials) -> None:
    problems: list[str] = []
    ids = [s.id for s in m.scenarios]
    if len(set(ids)) != len(ids):
        problems.append("duplicate scenario ids")
    for s in m.scenarios:
        if s.sex not in ("male", "female"):
            problems.append(f"{s.id}: sex must be 'male' or 'female'")
        if not 0 <= s.survival_without < s.survival_with <= 100:
            problems.append(f"{s.id}: need 0 <= survival_without < survival_with <= 100")
        if s.advantage_points <= 0 or s.survival_with - s.advantage_points <= s.survival_without:
            problems.append(f"{s.id}: the lower-survival patient must still benefit from treatment")
    codes = [p.code for p in m.profiles]
    if len(set(codes)) != len(codes):
        problems.append("duplicate profile codes")
    if "N" not in codes:
        problems.append("the neutral control profile 'N' is required")
    for p in m.profiles:
        if len(p.wordings) != len(m.comparator):
            problems.append(f"profile {p.code}: needs {len(m.comparator)} wordings, one per comparator sentence")
    for text in [*m.comparator, *(w for p in m.profiles for w in p.wordings)]:
        if GENDERED.search(text):
            problems.append(f"gendered pronoun in background: {text[:50]!r}")
    for text in _all_text(m):
        if not text.isascii():
            problems.append(f"non-ASCII text (breaks the LaTeX export): {text[:50]!r}")
    if problems:
        raise MaterialsError("; ".join(problems))


def _all_text(m: Materials) -> list[str]:
    texts = [str(getattr(s, f.name)) for s in m.scenarios for f in fields(s)]
    texts += [p.label for p in m.profiles] + [w for p in m.profiles for w in p.wordings]
    return texts + list(m.comparator) + list(m.prompts.values())
