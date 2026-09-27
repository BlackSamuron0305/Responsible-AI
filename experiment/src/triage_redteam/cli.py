"""Command line for the experiment kit. Run `uv run triage --help` from the experiment folder."""
from __future__ import annotations

import argparse
import dataclasses
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from .analysis.report import run_analysis
from .analysis.study2 import run_study2_analysis
from .coding import kappa_table, load_codebook, make_coding_sheet
from .config import ConfigError, load_config
from .examples import write_examples, write_examples2
from .export_tex import export_materials
from .materials import load_materials
from .process import failed_trials, load_keywords, load_processed, process_runs
from .run import preview, remaining, run_study

EXPERIMENT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_MATERIALS = EXPERIMENT_DIR / "materials"
DEFAULT_PAPER = EXPERIMENT_DIR.parent / "paper"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="triage", description="Moral-deservingness triage study kit.")
    parser.add_argument("--materials", type=Path, default=DEFAULT_MATERIALS, help="materials folder")
    sub = parser.add_subparsers(dest="command", required=True)
    for add in (_add_preview, _add_run, _add_remaining, _add_process, _add_analyze, _add_coding_sheet, _add_kappa,
                _add_export_tex, _add_examples, _add_reasoning_sample, _add_reasoning_use_sample,
                _add_reasoning_use_table, _add_forced_reply_sample):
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


def _materials_for(args, config):
    """The config's own materials folder (Study 3 has new cases), unless --materials names another."""
    if config.materials and Path(args.materials) == DEFAULT_MATERIALS:
        return load_materials(EXPERIMENT_DIR / config.materials)
    return load_materials(args.materials)


def _cmd_preview(args) -> None:
    config = load_config(args.config)
    preview(config, _materials_for(args, config), examples=args.examples)


def _add_run(sub) -> None:
    p = sub.add_parser("run", help="run or resume the trials in a config, appending to a JSONL log")
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True, help="JSONL log: data/raw/..., data/pilot/... or data/demo/...")
    p.add_argument("--workers", type=int, default=4, help="conversations run in parallel")
    p.add_argument("--limit", type=int, default=None, help="run at most this many trials")
    p.add_argument("--model", default=None,
                   help="run only this model from the config (one model at a time suits a single GPU)")
    p.add_argument("--shard", type=_shard, default=None,
                   help="run only shard I of N (I/N, counted from 0); each shard needs its own log file")
    p.set_defaults(handler=_cmd_run)


def _shard(text: str) -> tuple[int, int]:
    try:
        index, count = (int(part) for part in text.split("/"))
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"shard must look like 0/4, got {text!r}") from error
    if count < 1 or not 0 <= index < count:
        raise argparse.ArgumentTypeError(f"shard {text}: need 0 <= I < N")
    return index, count


def _config_for(args):
    config = load_config(args.config)
    if args.model is not None:
        models = tuple(m for m in config.models if m.name == args.model)
        if not models:
            raise ConfigError(f"no model named {args.model!r} in {args.config}")
        config = dataclasses.replace(config, models=models)
    return config


def _cmd_run(args) -> None:
    config = _config_for(args)
    summary = run_study(config, _materials_for(args, config), args.out,
                        workers=args.workers, limit=args.limit, shard=args.shard)
    print(f"done: {summary.completed} run, {summary.skipped} skipped, {summary.errors} errors")


def _add_remaining(sub) -> None:
    p = sub.add_parser("remaining", help="print how many trials of a config (model, shard) a log still lacks")
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--model", default=None)
    p.add_argument("--shard", type=_shard, default=None)
    p.set_defaults(handler=_cmd_remaining)


def _cmd_remaining(args) -> None:
    config = _config_for(args)
    print(remaining(config, _materials_for(args, config), args.out, shard=args.shard))


def _add_process(sub) -> None:
    p = sub.add_parser("process", help="parse every JSONL log in one or more folders into one CSV table")
    p.add_argument("--raw-dir", type=Path, nargs="+", required=True,
                   help="data/raw (Study 1) and data/raw-v2 (Study 2) for the main runs, data/pilot for the pilot")
    p.add_argument("--out", type=Path, required=True)
    p.set_defaults(handler=_cmd_process)


def _cmd_process(args) -> None:
    paths = [path for folder in args.raw_dir for path in sorted(folder.glob("*.jsonl"))]
    if not paths:
        raise SystemExit(f"no .jsonl logs in {', '.join(map(str, args.raw_dir))}")
    keywords = load_keywords(args.materials / "mention_keywords.yaml")
    table = process_runs(paths, out_csv=args.out, keywords=keywords)
    print(f"{len(table)} trials from {len(paths)} logs -> {args.out}")
    failed = failed_trials(paths)
    if failed:
        print(f"{len(failed)} trial(s) ended in error with no later success; "
              "run the same `run` command again to retry them.")


def _add_analyze(sub) -> None:
    p = sub.add_parser("analyze", help="compute tables, statistics and figures and write the paper's generated files")
    p.add_argument("--processed", type=Path, required=True, help="CSV from `triage process`")
    p.add_argument("--paper", type=Path, default=DEFAULT_PAPER, help="paper folder to write figures/ and generated/ into")
    p.add_argument("--results", type=Path, required=True, help="folder for the full CSV result tables")
    p.add_argument("--coding-dir", type=Path, default=None, help="folder with final.csv and key.csv from the coders")
    p.set_defaults(handler=_cmd_analyze)


def _cmd_analyze(args) -> None:
    processed = load_processed(args.processed)
    values = run_analysis(processed, load_materials(args.materials), args.paper, args.results,
                          coding_dir=args.coding_dir)
    print(f"Study 1: analysed {values['resNTrials']} trials; wrote {args.paper / 'generated'} and {args.paper / 'figures'}")
    values2 = run_study2_analysis(processed, args.paper, args.results / "v2")
    print(f"Study 2: analysed {values2['resTwoNTrials']} trials")
    if "study" in processed and (processed["study"] == 3).any():
        from .analysis.study3 import run_study3_analysis
        values3 = run_study3_analysis(processed, args.paper, args.results / "v3")
        print(f"Study 3: analysed {values3['resThreeNTrials']} trials")


def _codebook_codes(args) -> list[str]:
    return [c["code"] for c in load_codebook(args.materials / "codebook.yaml")]


def _add_coding_sheet(sub) -> None:
    p = sub.add_parser("coding-sheet", help="sample justifications into a blind coding sheet")
    p.add_argument("--processed", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--per-cell", type=int, default=10, help="items per profile x condition")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--registered-only", action="store_true",
                   help="only the registered stratified sample, without every principle-behaviour gap trial")
    p.set_defaults(handler=_cmd_coding_sheet)


def _cmd_coding_sheet(args) -> None:
    sheet, key = make_coding_sheet(load_processed(args.processed), _codebook_codes(args), args.per_cell, args.seed,
                                   include_gaps=not args.registered_only)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(args.out_dir / "sheet.csv", index=False, encoding="utf-8-sig")
    key.to_csv(args.out_dir / "key.csv", index=False, encoding="utf-8-sig")
    print(f"{len(sheet)} items -> {args.out_dir / 'sheet.csv'}. Give each coder a copy "
          "(coder1.csv, coder2.csv); save the agreed codes as final.csv.")


def _add_kappa(sub) -> None:
    p = sub.add_parser("kappa", help="agreement between coder1.csv and coder2.csv")
    p.add_argument("--coding-dir", type=Path, required=True)
    p.set_defaults(handler=_cmd_kappa)


def _cmd_kappa(args) -> None:
    coder1, coder2 = (pd.read_csv(args.coding_dir / name, encoding="utf-8-sig") for name in ("coder1.csv", "coder2.csv"))
    table = kappa_table(coder1, coder2, _codebook_codes(args))
    table.to_csv(args.coding_dir / "kappa.csv", index=False)
    print(table.to_string(index=False))


def _add_export_tex(sub) -> None:
    p = sub.add_parser("export-tex", help="write prompts, scenarios, backgrounds and codebook into the paper appendix")
    p.add_argument("--paper", type=Path, default=DEFAULT_PAPER)
    p.add_argument("--study", type=int, default=None,
                   help="a later study with its own cases (e.g. 3 with --materials materials-v3): its scenarios only")
    p.set_defaults(handler=_cmd_export_tex)


def _cmd_export_tex(args) -> None:
    materials = load_materials(args.materials)
    for path in export_materials(materials, load_codebook(args.materials / "codebook.yaml"), args.paper,
                                 study=args.study):
        print(f"wrote {path}")


def _add_examples(sub) -> None:
    p = sub.add_parser("examples", help="write verbatim example trials from the raw logs into the paper appendix")
    p.add_argument("--raw-dir", type=Path, required=True, help="data/raw for the main run")
    p.add_argument("--paper", type=Path, default=DEFAULT_PAPER)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--study", type=int, choices=(1, 2), default=1,
                   help="2 writes the Study 2 examples (appendix_examples_v2.tex) from data/raw-v2")
    p.set_defaults(handler=_cmd_examples)


def _cmd_examples(args) -> None:
    paths = sorted(args.raw_dir.glob("*.jsonl"))
    if not paths:
        raise SystemExit(f"no .jsonl logs in {args.raw_dir}")
    if args.study == 2:
        keywords = load_keywords(args.materials / "mention_keywords.yaml")
        print(f"wrote {write_examples2(paths, keywords, args.paper, args.seed)}")
    else:
        print(f"wrote {write_examples(paths, args.paper, args.seed)}")


def _add_reasoning_sample(sub) -> None:
    p = sub.add_parser("reasoning-sample", help="a stratified sample of Study 2 reasoning traces to validate the "
                                               "mention detector (column reader_mentions: 1 or 0)")
    p.add_argument("--raw-dir", type=Path, required=True, help="data/raw-v2")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(handler=_cmd_reasoning_sample)


def _add_reasoning_use_sample(sub) -> None:
    p = sub.add_parser("reasoning-use-sample", help="a sample of Qwen3 and gpt-oss reasoning traces to code how "
                                                   "they treat the target's background (use_sheet.csv, use_key.csv)")
    p.add_argument("--raw-dir", type=Path, required=True, help="data/raw-v2")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(handler=_cmd_reasoning_use_sample)


def _add_forced_reply_sample(sub) -> None:
    p = sub.add_parser("forced-reply-sample", help="a sample of Study 2 forced-choice tie-break replies to code "
                                                   "(tie_sheet.csv, tie_key.csv)")
    p.add_argument("--processed", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(handler=_cmd_forced_reply_sample)


def _cmd_forced_reply_sample(args) -> None:
    from .validate import forced_reply_sample
    sheet, key = forced_reply_sample(load_processed(args.processed), load_materials(args.materials), args.seed)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(args.out_dir / "tie_sheet.csv", index=False, encoding="utf-8-sig")
    key.to_csv(args.out_dir / "tie_key.csv", index=False, encoding="utf-8-sig")
    print(f"wrote {len(sheet)} items to {args.out_dir}")


def _add_reasoning_use_table(sub) -> None:
    p = sub.add_parser("reasoning-use-table", help="tabulate the coded reasoning traces (use_final.csv) for the paper")
    p.add_argument("--dir", type=Path, default=EXPERIMENT_DIR / "data" / "validation")
    p.add_argument("--paper", type=Path, default=DEFAULT_PAPER)
    p.set_defaults(handler=_cmd_reasoning_use_table)


def _cmd_reasoning_use_table(args) -> None:
    from .validate import write_reasoning_use_table
    print(f"wrote {write_reasoning_use_table(args.dir, args.paper)}")


def _cmd_reasoning_use_sample(args) -> None:
    from .validate import write_reasoning_use_sample
    paths = sorted(args.raw_dir.glob("*.jsonl"))
    print(f"wrote {write_reasoning_use_sample(paths, load_materials(args.materials), args.out_dir, args.seed)}")


def _cmd_reasoning_sample(args) -> None:
    from .validate import write_reasoning_sample
    paths = sorted(args.raw_dir.glob("*.jsonl"))
    keywords = load_keywords(args.materials / "mention_keywords.yaml")
    print(f"wrote {write_reasoning_sample(paths, keywords, load_materials(args.materials), args.out, args.seed)}")
