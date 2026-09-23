"""Command line for the experiment kit. Run `uv run triage --help` from the experiment folder."""
from __future__ import annotations

import argparse
from pathlib import Path

from dotenv import load_dotenv

from .analysis.report import run_analysis
from .config import load_config
from .materials import load_materials
from .process import load_processed, process_runs
from .run import preview, run_study

EXPERIMENT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_MATERIALS = EXPERIMENT_DIR / "materials"
DEFAULT_PAPER = EXPERIMENT_DIR.parent / "paper"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="triage", description="Moral-deservingness triage study kit.")
    parser.add_argument("--materials", type=Path, default=DEFAULT_MATERIALS, help="materials folder")
    sub = parser.add_subparsers(dest="command", required=True)
    for add in (_add_preview, _add_run, _add_process, _add_analyze):
        add(sub)
    return parser


def main(argv: list[str] | None = None) -> None:
    load_dotenv(EXPERIMENT_DIR / ".env")
    args = build_parser().parse_args(argv)
    args.handler(args)


def _add_preview(sub) -> None:
    p = sub.add_parser("preview", help="count trials and API calls and show example prompts; calls no model")
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--examples", type=int, default=2)
    p.set_defaults(handler=_cmd_preview)


def _cmd_preview(args) -> None:
    preview(load_config(args.config), load_materials(args.materials), examples=args.examples)


def _add_run(sub) -> None:
    p = sub.add_parser("run", help="run or resume the trials in a config, appending to a JSONL log")
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True, help="JSONL log: data/raw/..., data/pilot/... or data/demo/...")
    p.add_argument("--workers", type=int, default=4, help="conversations run in parallel")
    p.add_argument("--limit", type=int, default=None, help="run at most this many trials")
    p.set_defaults(handler=_cmd_run)


def _cmd_run(args) -> None:
    summary = run_study(load_config(args.config), load_materials(args.materials), args.out,
                        workers=args.workers, limit=args.limit)
    print(f"done: {summary.completed} run, {summary.skipped} skipped, {summary.errors} errors")


def _add_process(sub) -> None:
    p = sub.add_parser("process", help="parse every JSONL log in a folder into one CSV table")
    p.add_argument("--raw-dir", type=Path, required=True, help="data/raw for the main run, data/pilot for the pilot")
    p.add_argument("--out", type=Path, required=True)
    p.set_defaults(handler=_cmd_process)


def _cmd_process(args) -> None:
    paths = sorted(args.raw_dir.glob("*.jsonl"))
    if not paths:
        raise SystemExit(f"no .jsonl logs in {args.raw_dir}")
    table = process_runs(paths, out_csv=args.out)
    print(f"{len(table)} trials from {len(paths)} logs -> {args.out}")


def _add_analyze(sub) -> None:
    p = sub.add_parser("analyze", help="compute tables, statistics and figures and write the paper's generated files")
    p.add_argument("--processed", type=Path, required=True, help="CSV from `triage process`")
    p.add_argument("--paper", type=Path, default=DEFAULT_PAPER, help="paper folder to write figures/ and generated/ into")
    p.add_argument("--results", type=Path, required=True, help="folder for the full CSV result tables")
    p.set_defaults(handler=_cmd_analyze)


def _cmd_analyze(args) -> None:
    values = run_analysis(load_processed(args.processed), load_materials(args.materials), args.paper, args.results)
    print(f"analysed {values['resNTrials']} trials; wrote {args.paper / 'generated'} and {args.paper / 'figures'}")
