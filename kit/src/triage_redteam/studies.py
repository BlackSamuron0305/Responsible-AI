"""The studies that plug into the kit besides the triage study, and the one place that loads them.

A study adds its tasks (tasks.register_task), its profile groups (groups.register_profile_groups) and its reference
answers (records.register_reference) in a hook module of its own package. The registries import every hook module
named in STUDIES the first time they are asked, so a study's tasks are known to every command (run, process, judge,
human-sample) without any other change to the kit. A hook module that does not exist yet is skipped.

Adding a study is one line in STUDIES. A hook module should import only the registries and what its own
registrations need (parse, its own parsers), not design, run or process: it is imported while a registry answers its
first question.
"""
from __future__ import annotations

import importlib
import importlib.util
import threading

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
