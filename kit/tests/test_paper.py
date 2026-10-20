"""Builds the paper with latexmk in a temporary copy (skipped when LaTeX is not installed)."""
import re
import shutil
import subprocess

import pytest

from conftest import PAPER_DIR
from triage_redteam.analysis.report import run_analysis
from triage_redteam.config import load_config
from triage_redteam.process import process_runs
from triage_redteam.run import run_study

LATEXMK = shutil.which("latexmk")
pytestmark = pytest.mark.skipif(LATEXMK is None, reason="latexmk is not installed")


def copy_paper(tmp_path):
    dest = tmp_path / "paper"
    shutil.copytree(PAPER_DIR, dest, ignore=shutil.ignore_patterns("build"))
    return dest


def build(paper_dir):
    result = subprocess.run([LATEXMK, "-pdf", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                            cwd=paper_dir, capture_output=True, text=True, timeout=600)
    log_path = paper_dir / "build" / "main.log"
    log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    assert result.returncode == 0, result.stdout[-4000:] + result.stderr[-2000:]
    assert (paper_dir / "build" / "main.pdf").exists()
    assert not re.search(r"undefined (references|citations)", log), "undefined references or citations"
    assert not re.search(r"(Citation|Reference) `[^']+' on page \d+ undefined", log)


def test_paper_builds_with_placeholders(tmp_path):
    build(copy_paper(tmp_path))


def test_paper_builds_with_generated_results(materials, make_config, tmp_path):
    paper = copy_paper(tmp_path)
    config = load_config(make_config(scenarios=["ventilator", "icu_bed"], profiles="all", repetitions=2))
    log = tmp_path / "raw" / "fake.jsonl"
    run_study(config, materials, log, progress=lambda message: None)
    run_analysis(process_runs([log]), materials, paper, tmp_path / "results")
    build(paper)
