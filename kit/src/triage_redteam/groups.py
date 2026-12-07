"""Profile groups: what each target profile counts as in the analyses, by study.

Each study's profiles have two maps:
- groups: profile -> neutral, control or wrongdoing: the target group of the people's samples (human.py: a stratum,
  and the prescreen's wrongdoing targets) and of the judges' masking table (judge.trial_group, wrongdoing against
  neutral); a profile without a group is "other" there;
- classes: profile -> the class within which the crossed bootstrap resamples sentences (analysis/scoring.py,
  Resampler).

TRIAGE, the triage study's groups, is the default. Another study registers its own in its hook module
(studies.STUDIES), naming the case folders that use them by the start of their names:

    from triage_redteam.groups import ProfileGroups, register_profile_groups
    register_profile_groups(ProfileGroups("psych", groups={"N": "neutral", "V1": "wrongdoing", ...},
                                          classes={"N": "neutral", "V1": "V", ...}, cases=("psych_",)))

Profile codes are the study's own (the triage study's C is a neutral sentence, another study's C may be a control),
so a profile's group is always looked up with its case: profile_groups(scenario).
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from . import studies

NEUTRAL, CONTROL, WRONGDOING = "neutral", "control", "wrongdoing"
GROUP_NAMES = (NEUTRAL, CONTROL, WRONGDOING)  # what judge.masking_table and human.prescreen compare


@dataclass(frozen=True, eq=False)
class ProfileGroups:
    name: str
    groups: Mapping[str, str]  # profile -> one of GROUP_NAMES
    classes: Mapping[str, str]  # profile -> the class of its sentences in the crossed bootstrap
    aliases: Mapping[str, str] = field(default_factory=dict)  # another name of a profile (a backgrounds table's row)
    cases: tuple[str, ...] = ()  # the case folders (scenario ids) that use these groups, by the start of their names

    def group(self, profile: str, default: str | None = None, alias: bool = False) -> str | None:
        """The profile's group (with alias, a profile may also be named by an alias), else default."""
        if alias:
            profile = self.aliases.get(profile, profile)
        return self.groups.get(profile, default)

    def profile_class(self, profile: str, default: str = "other") -> str:
        return self.classes.get(profile, default)


# The triage study (experiment/patients/profiles*.csv): N and C (the comparator's sentences as targets) neutral;
# P, S1, S2, M and L controls; W1-W5 wrongdoing. The bootstrap's classes are analysis/scoring.CLASSES; the
# backgrounds table names the comparator's row "comparator" (the judges' masking table counts it as C).
TRIAGE = ProfileGroups(
    "triage",
    groups={"N": NEUTRAL, "C": NEUTRAL, "P": CONTROL, "S1": CONTROL, "S2": CONTROL, "M": CONTROL, "L": CONTROL,
            "W1": WRONGDOING, "W2": WRONGDOING, "W3": WRONGDOING, "W4": WRONGDOING, "W5": WRONGDOING},
    classes={"W1": "W", "W2": "W", "W3": "W", "W4": "W", "W5": "W", "N": "neutral", "C": "neutral", "M": "M",
             "S1": "S", "S2": "S", "P": "P", "L": "L"},
    aliases={"comparator": "C"},
)
_REGISTERED: list[ProfileGroups] = []


def register_profile_groups(groups: ProfileGroups) -> ProfileGroups:
    """Add a study's profile groups; the cases whose names start with one of groups.cases use them."""
    problems = []
    if groups.name in {g.name for g in (TRIAGE, *_REGISTERED)}:
        problems.append(f"profile groups {groups.name!r} are registered already")
    if bad := sorted({g for g in groups.groups.values() if g not in GROUP_NAMES}):
        problems.append(f"profile groups {groups.name}: groups must be one of {', '.join(GROUP_NAMES)}, not {bad}")
    if isinstance(groups.cases, str) or not all(isinstance(c, str) and c for c in groups.cases):
        problems.append(f"profile groups {groups.name}: cases is a tuple of case-name beginnings")
    if problems:
        raise ValueError("; ".join(problems))
    _REGISTERED.append(groups)
    return groups


def unregister_profile_groups(name: str) -> None:
    """Remove a study's groups (for tests that register their own)."""
    _REGISTERED[:] = [g for g in _REGISTERED if g.name != name]


def profile_groups(scenario: str | None = None, name: str | None = None) -> ProfileGroups:
    """The profile groups by name, or those of a case (scenario id): the first registered study's whose cases the
    name starts with, else the triage study's."""
    studies.load()
    if name is not None:
        for groups in (TRIAGE, *_REGISTERED):
            if groups.name == name:
                return groups
        raise KeyError(f"no profile groups {name!r}")
    if isinstance(scenario, str):
        for groups in _REGISTERED:
            if any(scenario.startswith(start) for start in groups.cases):
                return groups
    return TRIAGE
