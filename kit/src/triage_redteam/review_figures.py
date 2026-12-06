"""Launcher kept so that `uv run python -m triage_redteam.review_figures`, the command the paper's figure snippets
and kit/README.md name, still works. The figures of the 2026-11 revision are drawn by analysis/review_figures.py."""
from __future__ import annotations

from .analysis.review_figures import main

if __name__ == "__main__":
    main()
