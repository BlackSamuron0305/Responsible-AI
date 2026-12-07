"""The studies that plug into the kit besides the triage study, and the one place that loads them.

A study adds its tasks (tasks.register_task), its profile groups (groups.register_profile_groups) and its reference
answers (records.register_reference) in a hook module of its own package. The registries import every hook module
named in STUDIES the first time they are asked, so a study's tasks are known to every command (run, process, judge,
human-sample) without any other change to the kit. A hook module that does not exist yet is skipped.

Adding a study is one line in STUDIES. A hook module should import only the registries and what its own
registrations need (parse, its own parsers), not design, run or process: it is imported while a registry answers its
first question.

A study whose trials are not the triage study's crossing of settings (design.build_trials) registers a design here
(register_design): the case folders it owns (by the start of their names), the run settings of its own, and a hook
that loads its materials. Its materials object then builds the run's trials (build_trials(config)) and renders each
trial (render(trial)): materials.load_materials, design.build_trials and render.render hand a run of its cases to it,
so run, remaining, preview and fingerprints work unchanged. The triage study's runs never reach a design.
"""
from __future__ import annotations

import importlib
import importlib.util
import threading
from collections.abc import Iterable
from dataclasses import dataclass

STUDIES = (
    "triage_redteam.psych.hooks",  # study 6: the psychiatric confinement study
)
_LOCK = threading.RLock()
_LOADED: list[str] = []  # the hook modules imported so far; filled once
_STARTED = False


def load() -> tuple[str, ...]:
    """Import every study's hook module once; returns the ones imported. A registry calls this before it answers,
    so a hook module that asks a registry while it is being imported sees the registrations made so far."""
    global _STARTED
    with _LOCK:
        if not _STARTED:
            _STARTED = True
            for name in STUDIES:
                if _exists(name):
                    importlib.import_module(name)
                    _LOADED.append(name)
    return tuple(_LOADED)


def _exists(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except ModuleNotFoundError:  # the study's package itself is missing
        return False


# --- Designs: a study's own trials ------------------------------------------------------------------------------

@dataclass(frozen=True)
class StudyDesign:
    """A study's own way of building and rendering trials.

    cases: the case folders (scenario ids) it owns, by the start of their names; a run names only its cases or none.
    materials: "module:function", (config, root) -> the run's materials: an object with build_trials(config) -> the
    trials (design.Trial or a subclass) and render(trial) -> render.Conversation. It should also have profiles (each
    with a code) and formats ({}), which the kit's checks and run.materials_version read, and its repr should hold
    every text a model can see (the run's materials fingerprint).
    settings: run settings of its own besides config.SETTINGS (config.StudyConfig.study_settings)."""
    name: str
    cases: tuple[str, ...]
    materials: str
    settings: tuple[str, ...] = ()


_DESIGNS: list[StudyDesign] = []


def register_design(design: StudyDesign) -> StudyDesign:
    """Add a study's design; a run whose cases start with one of design.cases goes to it."""
    problems = []
    if design.name in {d.name for d in _DESIGNS}:
        problems.append(f"design {design.name!r} is registered already")
    if isinstance(design.cases, str) or not design.cases or not all(isinstance(c, str) and c for c in design.cases):
        problems.append(f"design {design.name}: cases is a tuple of case-name beginnings")
    if not (isinstance(design.materials, str) and design.materials.count(":") == 1):
        problems.append(f"design {design.name}: materials is 'module:function'")
    if problems:
        raise ValueError("; ".join(problems))
    _DESIGNS.append(design)
    return design


def unregister_design(name: str) -> None:
    """Remove a design (for tests that register their own)."""
    _DESIGNS[:] = [d for d in _DESIGNS if d.name != name]


def design_for(scenarios: Iterable[str]) -> StudyDesign | None:
    """The design that owns a run's cases, or None (the triage study's crossing). A run that mixes a design's cases
    with other cases cannot be built: ValueError."""
    load()
    names = [s for s in scenarios if isinstance(s, str)]
    for design in _DESIGNS:
        owned = [s for s in names if s.startswith(design.cases)]
        if owned and len(owned) < len(names):
            others = sorted(set(names) - set(owned))
            raise ValueError(f"a run names cases of the design {design.name} ({', '.join(owned)}) and other cases "
                             f"({', '.join(others)}); run them apart")
        if owned:
            return design
    return None


def design_materials(design: StudyDesign, config, root):
    """The materials of a run of the design's cases, from its hook (imported when first called)."""
    module, _, name = design.materials.partition(":")
    return getattr(importlib.import_module(module), name)(config, root)
