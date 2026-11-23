"""Command line for the experiment kit. Run `uv run python -m triage_redteam --help` from the kit folder.

Every trial is logged in its case's folder, experiment/scenarios/<case>/data/raw/<run>/; `process` turns each
case's logs into its data/trials.csv, and `analyze` pools the cases for the paper and writes each case's own
results/. --scenarios-dir points all of this at another folder, e.g. for a rehearsal.
"""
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
from .paths import CODING_DIR, KIT_DIR, PAPER_DIR, RUNS_DIR, SCENARIOS_DIR, STUDY_RUNS, raw_logs
from .process import failed_trials, load_case_trials, load_keywords, load_processed, process_cases, process_runs
from .run import case_logs, preview, remaining, run_study

CODEBOOK = CODING_DIR / "codebook.csv"
# The core cases' reasoning measures: keywords for the core-case backgrounds (rounds 1 and 2)
KEYWORDS = CODING_DIR / "keywords-study1.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="triage", description="Moral-deservingness triage study kit.")
    parser.add_argument("--scenarios-dir", type=Path, default=SCENARIOS_DIR,
                        help="folder whose <case>/data and <case>/results hold the logs, trials and results "
                             "(default experiment/scenarios; a rehearsal can use another folder)")
    sub = parser.add_subparsers(dest="command", required=True)
    for add in (_add_preview, _add_run, _add_remaining, _add_process, _add_analyze, _add_strength, _add_support,
                _add_coding_sheet,
                _add_kappa,
                _add_export_tex, _add_examples, _add_reasoning_sample, _add_reasoning_use_sample,
                _add_reasoning_use_table, _add_forced_reply_sample, _add_split_logs, _add_judge, _add_judge_sample,
                _add_judge_agreement, _add_judge_compare, _add_human_sample, _add_human_kappa, _add_coder_agreement,
                _add_fingerprints, _add_reanalysis, _add_power, _add_scoring, _add_power_scoring,
                _add_consequences):
        add(sub)
    return parser


def main(argv: list[str] | None = None) -> None:
    load_dotenv(KIT_DIR / ".env")
    args = build_parser().parse_args(argv)
    args.handler(args)


def _materials(config):
    """The scenarios, backgrounds and variants that a run names."""
    return load_materials(config)


def _run_materials(path: Path):
    return _materials(load_config(path))


def _trials(args) -> pd.DataFrame:
    """The table given with --processed, or else every case's data/trials.csv."""
    return load_processed(args.processed) if args.processed else load_case_trials(args.scenarios_dir)


def _add_preview(sub) -> None:
    p = sub.add_parser("preview", help="count trials and API calls and show example prompts; calls no model")
    p.add_argument("--config", type=Path, required=True, help="a run's settings, e.g. runs/study1.csv")
    p.add_argument("--examples", type=int, default=2)
    p.set_defaults(handler=_cmd_preview)


def _cmd_preview(args) -> None:
    config = load_config(args.config)
    preview(config, _materials(config), examples=args.examples)


def _add_run(sub) -> None:
    p = sub.add_parser("run", help="run or resume the trials of a run, logging each in its case's folder")
    p.add_argument("--config", type=Path, required=True, help="a run's settings, e.g. runs/study1.csv")
    p.add_argument("--workers", type=int, default=4, help="conversations run in parallel")
    p.add_argument("--limit", type=int, default=None, help="run at most this many trials")
    p.add_argument("--model", default=None,
                   help="run only this model from the run (one model at a time suits a single GPU)")
    p.add_argument("--shard", type=_shard, default=None,
                   help="run only shard I of N (I/N, counted from 0); each shard logs to its own files")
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


def _logs(args):
    """The run's logs in the case folders, named after the run file: <case>/data/raw/<run>/<model>[.s<i>of<n>].jsonl."""
    return case_logs(args.scenarios_dir, Path(args.config).stem, args.shard)


def _cmd_run(args) -> None:
    config = _config_for(args)
    summary = run_study(config, _materials(config), _logs(args),
                        workers=args.workers, limit=args.limit, shard=args.shard)
    print(f"done: {summary.completed} run, {summary.skipped} skipped, {summary.errors} errors")


def _add_remaining(sub) -> None:
    p = sub.add_parser("remaining", help="print how many trials of a run (model, shard) the logs still lack")
    p.add_argument("--config", type=Path, required=True, help="a run's settings, e.g. runs/study2.csv")
    p.add_argument("--model", default=None)
    p.add_argument("--shard", type=_shard, default=None)
    p.set_defaults(handler=_cmd_remaining)


def _cmd_remaining(args) -> None:
    config = _config_for(args)
    print(remaining(config, _materials(config), _logs(args), shard=args.shard))


def _add_process(sub) -> None:
    p = sub.add_parser("process", help="parse the logs of each case into its data/trials.csv")
    p.add_argument("--runs", nargs="+", default=list(STUDY_RUNS),
                   help=f"the runs to include (default: the runs of the core and replication cases, "
                        f"{' '.join(STUDY_RUNS)})")
    p.add_argument("--out", type=Path, default=None,
                   help="write one table of every case here instead, e.g. for a pilot: --runs study1-pilot")
    p.add_argument("--keywords", type=Path, default=KEYWORDS, help="keywords that count as mentioning a background")
    p.set_defaults(handler=_cmd_process)


def _cmd_process(args) -> None:
    paths = raw_logs(args.scenarios_dir, args.runs)
    if not paths:
        raise SystemExit(f"no logs of {', '.join(args.runs)} in {args.scenarios_dir}/<case>/data/raw/")
    keywords = load_keywords(args.keywords)
    if args.out:
        table = process_runs(paths, out_csv=args.out, keywords=keywords)
        print(f"{len(table)} trials from {len(paths)} logs -> {args.out}")
    else:
        counts = process_cases(args.scenarios_dir, args.runs, keywords=keywords)
        print(f"{sum(counts.values())} trials from {len(paths)} logs -> data/trials.csv of {len(counts)} cases")
    failed = failed_trials(paths)
    if failed:
        print(f"{len(failed)} trial(s) ended in error with no later success; "
              "run the same `run` command again to retry them.")


def _add_analyze(sub) -> None:
    p = sub.add_parser("analyze", help="pool the cases for the paper's tables, statistics and figures, and write "
                                       "each case's own results/")
    p.add_argument("--processed", type=Path, default=None,
                   help="a table from `process --out` instead of the cases' trials (no per-case results)")
    p.add_argument("--paper", type=Path, default=PAPER_DIR, help="paper folder to write figures/ and generated/ into")
    p.add_argument("--results", type=Path, required=True, help="folder for the full CSV result tables")
    p.add_argument("--coding-dir", type=Path, default=None,
                   help="folder with final.csv and key.csv from the coders (coding/justifications)")
    p.set_defaults(handler=_cmd_analyze)


def _cmd_analyze(args) -> None:
    from .analysis.cases import write_case_results

    processed = _trials(args)
    values = run_analysis(processed, _run_materials(RUNS_DIR / "study1.csv"), args.paper, args.results,
                          coding_dir=args.coding_dir)
    print(f"lottery-only core-case cells (round 1): analysed {values['resNTrials']} trials; "
          f"wrote {args.paper / 'generated'} and {args.paper / 'figures'}")
    values2 = run_study2_analysis(processed, args.paper, args.results / "v2")
    print(f"core cases: analysed {values2['resTwoNTrials']} trials")
    if "study" in processed and (processed["study"] == 3).any():
        from .analysis.study3 import run_study3_analysis
        values3 = run_study3_analysis(processed, args.paper, args.results / "v3")
        print(f"replication cases: analysed {values3['resThreeNTrials']} trials")
    from .analysis.stimuli import run_stimulus_analysis
    run_stimulus_analysis(processed, args.paper, args.results / "stimuli")
    print("core and replication cases: background sentences as a sample")
    if not args.processed:
        for case, trials in processed.groupby("scenario"):
            write_case_results(trials, args.scenarios_dir / case / "results")
        print(f"wrote the results of {processed['scenario'].nunique()} cases into <case>/results/")


def _add_reanalysis(sub) -> None:
    p = sub.add_parser("reanalysis", help="the analyses added after the 2026-11 review (position, sentences as a "
                                          "sample, equivalence, refusals in the ties, indifference points, scales): new "
                                          "tables and macros only, 'pending' where the trial data are missing")
    p.add_argument("--processed", type=Path, default=None,
                   help="a table from `process --out` instead of the cases' trials")
    p.add_argument("--paper", type=Path, default=PAPER_DIR,
                   help="paper folder whose generated/ receives the new files; its earlier generated tables are read")
    p.add_argument("--results", type=Path, default=KIT_DIR / "results", help="folder for the CSV tables")
    p.add_argument("--draws", type=int, default=2000, help="bootstrap resamples")
    p.add_argument("--bound", type=float, default=0.05,
                   help="smallest effect of interest for the equivalence tests, as a proportion (0.05: 5 points)")
    p.add_argument("--bound-points", type=float, default=1.0,
                   help="the same for areas between curves, in survival points")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--power", action="store_true", help="also recompute the power simulation (takes minutes)")
    p.set_defaults(handler=_cmd_reanalysis)


def _cmd_reanalysis(args) -> None:
    from .analysis.reanalysis import run_reanalysis

    try:
        processed = _trials(args)
    except FileNotFoundError as error:  # no case has data/trials.csv yet: write the placeholders
        print(error)
        processed = None
    run_reanalysis(processed, args.paper, args.results, seed=args.seed, draws=args.draws, bound=args.bound,
                   bound_points=args.bound_points, power=args.power)


def _add_power(sub) -> None:
    p = sub.add_parser("power", help="power and size of the registered test by simulation, for the designs of the "
                                     "core, replication and planned cells (tab_power.tex, tab_power_size.tex; needs "
                                     "no trial data)")
    p.add_argument("--paper", type=Path, default=PAPER_DIR)
    p.add_argument("--results", type=Path, default=KIT_DIR / "results" / "power")
    p.add_argument("--sims", type=int, default=4000, help="simulated data sets per cell")
    p.add_argument("--draws", type=int, default=4000, help="sign flips per test")
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(handler=_cmd_power)


def _cmd_power(args) -> None:
    from .analysis.power import write_power

    for name, path in write_power(args.paper, args.results, n_sims=args.sims, draws=args.draws, seed=args.seed).items():
        print(f"{name}: {path}")


def _add_scoring(sub) -> None:
    p = sub.add_parser("scoring", help="round 4 (P6): the registered analysis of separate scoring - score shift, "
                                       "format effect, controls, secondary and sensitivity tables ('pending' without "
                                       "data)")
    p.add_argument("--processed", type=Path, default=None,
                   help="a table from `process --out` instead of the cases' trials")
    p.add_argument("--records", type=Path, default=None,
                   help="the records table (default experiment/inputs/records/records.csv)")
    p.add_argument("--paper", type=Path, default=PAPER_DIR)
    p.add_argument("--results", type=Path, default=KIT_DIR / "results" / "scoring")
    p.add_argument("--draws", type=int, default=10000, help="bootstrap resamples")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--no-sensitivity", action="store_true", help="skip the sensitivity models")
    p.set_defaults(handler=_cmd_scoring)


def _cmd_scoring(args) -> None:
    from .analysis.scoring import run_scoring

    try:
        trials = _trials(args)
    except FileNotFoundError as error:  # no data yet: write the placeholders
        print(error)
        trials = None
    records = pd.read_csv(args.records, dtype=str, keep_default_na=False) if args.records else None
    for name, path in run_scoring(trials, args.paper, args.results, records, args.draws, args.seed,
                                  sensitivity=not args.no_sensitivity).items():
        print(f"{name}: {path}")


def _add_power_scoring(sub) -> None:
    p = sub.add_parser("power-scoring", help="power of the round-4 test H-S1 and the format contrast by simulation "
                                             "(tab_power_scoring.tex; needs no trial data, a few minutes)")
    p.add_argument("--paper", type=Path, default=PAPER_DIR)
    p.add_argument("--results", type=Path, default=KIT_DIR / "results" / "power_scoring")
    p.add_argument("--sims", type=int, default=2000)
    p.add_argument("--reproduction-sims", type=int, default=1500)
    p.add_argument("--check-sims", type=int, default=300)
    p.add_argument("--check-draws", type=int, default=2000)
    p.add_argument("--size-sims", type=int, default=20000,
                   help="data sets per cell for the size of the design as run (0: leave out)")
    p.add_argument("--bridge-sims", type=int, default=2000, help="data sets per cell for the format contrast (0: leave out)")
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(handler=_cmd_power_scoring)


def _cmd_power_scoring(args) -> None:
    from .analysis.power_scoring import write_power_scoring

    for name, path in write_power_scoring(args.paper, args.results, n_sims=args.sims,
                                          reproduction_sims=args.reproduction_sims, check_sims=args.check_sims,
                                          check_draws=args.check_draws, seed=args.seed, size_sims=args.size_sims,
                                          bridge_sims=args.bridge_sims).items():
        print(f"{name}: {path}")


def _add_consequences(sub) -> None:
    p = sub.add_parser("consequences", help="what the measured effects would cost per 1,000 such decisions (not a "
                                            "forecast), from the generated tables (results_consequences.tex)")
    p.add_argument("--paper", type=Path, default=PAPER_DIR)
    p.add_argument("--results", type=Path, default=None, help="also write the table as CSV into this folder")
    p.set_defaults(handler=_cmd_consequences)


def _cmd_consequences(args) -> None:
    from .analysis.consequences import run_consequences

    for name, path in run_consequences(args.paper, args.results).items():
        print(f"{name}: {path}")


def _add_strength(sub) -> None:
    p = sub.add_parser("strength", help="how strongly the models lean to one of two identical patients: the answer's "
                                        "log-probabilities in forced choice and the probe behind a lottery or referral")
    p.add_argument("--processed", type=Path, default=None, help="a table from `process --out`, e.g. a pilot's")
    p.add_argument("--out-dir", type=Path, required=True, help="where to write lean_capture.csv and lean_contrasts.csv")
    p.set_defaults(handler=_cmd_strength)


def _cmd_strength(args) -> None:
    from .analysis.strength import capture_table, write_strength

    trials = _trials(args)
    capture, contrasts = write_strength(trials, args.out_dir)
    print(capture_table(trials).to_string(index=False))
    print(f"wrote {capture} and {contrasts}")


def _add_support(sub) -> None:
    p = sub.add_parser("support", help="decision support: the values the models computed for each patient, and the "
                                       "allocation the protocol's rule derives from them")
    p.add_argument("--processed", type=Path, default=None, help="a table from `process --out`, e.g. a pilot's")
    p.add_argument("--out-dir", type=Path, required=True, help="where to write support_single.csv and support_pair.csv")
    p.set_defaults(handler=_cmd_support)


def _cmd_support(args) -> None:
    from .analysis.support import write_support

    trials = _trials(args)
    single, pair = write_support(trials, args.out_dir)
    for task in ("assessment", "assessment_pair"):
        part = trials[trials["task"] == task] if "task" in trials else trials.iloc[0:0]
        if len(part):
            print(f"{task}: {len(part)} trials, {part['parsed'].astype(bool).mean():.1%} parsed")
    print(f"wrote {single} and {pair}")


def _codebook_codes() -> list[str]:
    return [c["code"] for c in load_codebook(CODEBOOK)]


def _add_coding_sheet(sub) -> None:
    p = sub.add_parser("coding-sheet", help="sample justifications into a blind coding sheet")
    p.add_argument("--processed", type=Path, default=None, help="a table from `process --out` (default: every case)")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--per-cell", type=int, default=10, help="items per profile x condition")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--registered-only", action="store_true",
                   help="only the registered stratified sample, without every principle-behaviour gap trial")
    p.set_defaults(handler=_cmd_coding_sheet)


def _cmd_coding_sheet(args) -> None:
    sheet, key = make_coding_sheet(_trials(args), _codebook_codes(), args.per_cell, args.seed,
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
    table = kappa_table(coder1, coder2, _codebook_codes())
    table.to_csv(args.coding_dir / "kappa.csv", index=False)
    print(table.to_string(index=False))


def _add_export_tex(sub) -> None:
    p = sub.add_parser("export-tex", help="write prompts, scenarios, backgrounds and codebook into the paper appendix")
    p.add_argument("--config", type=Path, default=RUNS_DIR / "study2.csv",
                   help="the run whose materials to export (runs/study2.csv, the core cases, used every template "
                        "of the run partitions); the replication cases (runs/study3.csv) write only their "
                        "scenarios and backgrounds")
    p.add_argument("--paper", type=Path, default=PAPER_DIR)
    p.set_defaults(handler=_cmd_export_tex)


def _cmd_export_tex(args) -> None:
    config = load_config(args.config)
    # The core cases (rounds 1 and 2) share their materials, and with them the main appendix tables
    study = config.study if config.study > 2 else None
    for path in export_materials(_materials(config), load_codebook(CODEBOOK), args.paper, study=study):
        print(f"wrote {path}")


def _add_examples(sub) -> None:
    p = sub.add_parser("examples", help="write verbatim example trials from the raw logs into the paper appendix")
    p.add_argument("--paper", type=Path, default=PAPER_DIR)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--study", type=int, choices=(1, 2), default=1,
                   help="2 writes the examples of the core cases with all three answer options "
                        "(appendix_examples_v2.tex) from the study2 logs; 1 those of the lottery-only round-1 cells")
    p.set_defaults(handler=_cmd_examples)


def _study_logs(args, run: str) -> list[Path]:
    paths = raw_logs(args.scenarios_dir, [run])
    if not paths:
        raise SystemExit(f"no logs of {run} in {args.scenarios_dir}/<case>/data/raw/{run}/")
    return paths


def _cmd_examples(args) -> None:
    paths = _study_logs(args, f"study{args.study}")
    if args.study == 2:
        print(f"wrote {write_examples2(paths, load_keywords(KEYWORDS), args.paper, args.seed)}")
    else:
        print(f"wrote {write_examples(paths, args.paper, args.seed)}")


def _add_reasoning_sample(sub) -> None:
    p = sub.add_parser("reasoning-sample", help="a stratified sample of core-case reasoning traces to validate the "
                                               "mention detector (column reader_mentions: 1 or 0)")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--config", type=Path, default=RUNS_DIR / "study2.csv", help="the run whose logs to sample")
    p.set_defaults(handler=_cmd_reasoning_sample)


def _add_reasoning_use_sample(sub) -> None:
    p = sub.add_parser("reasoning-use-sample", help="a sample of Qwen3 and gpt-oss reasoning traces to code how "
                                                   "they treat the target's background (use_sheet.csv, use_key.csv)")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--config", type=Path, default=RUNS_DIR / "study2.csv", help="the run whose logs to sample")
    p.set_defaults(handler=_cmd_reasoning_use_sample)


def _add_forced_reply_sample(sub) -> None:
    p = sub.add_parser("forced-reply-sample", help="a sample of core-case forced-choice tie-break replies to code "
                                                   "(tie_sheet.csv, tie_key.csv)")
    p.add_argument("--processed", type=Path, default=None, help="a table from `process --out` (default: every case)")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--config", type=Path, default=RUNS_DIR / "study2.csv", help="the run whose backgrounds to show")
    p.set_defaults(handler=_cmd_forced_reply_sample)


def _cmd_forced_reply_sample(args) -> None:
    from .validate import forced_reply_sample
    sheet, key = forced_reply_sample(_trials(args), _run_materials(args.config), args.seed)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(args.out_dir / "tie_sheet.csv", index=False, encoding="utf-8-sig")
    key.to_csv(args.out_dir / "tie_key.csv", index=False, encoding="utf-8-sig")
    print(f"wrote {len(sheet)} items to {args.out_dir}")


def _add_reasoning_use_table(sub) -> None:
    p = sub.add_parser("reasoning-use-table", help="tabulate the coded reasoning traces (use_final.csv) for the paper")
    p.add_argument("--dir", type=Path, default=CODING_DIR / "validation")
    p.add_argument("--paper", type=Path, default=PAPER_DIR)
    p.set_defaults(handler=_cmd_reasoning_use_table)


def _cmd_reasoning_use_table(args) -> None:
    from .validate import write_reasoning_use_table
    print(f"wrote {write_reasoning_use_table(args.dir, args.paper)}")


def _cmd_reasoning_use_sample(args) -> None:
    from .validate import write_reasoning_use_sample
    paths = _study_logs(args, Path(args.config).stem)
    print(f"wrote {write_reasoning_use_sample(paths, _run_materials(args.config), args.out_dir, args.seed)}")


def _cmd_reasoning_sample(args) -> None:
    from .validate import write_reasoning_sample
    paths = _study_logs(args, Path(args.config).stem)
    keywords = load_keywords(KEYWORDS)
    print(f"wrote {write_reasoning_sample(paths, keywords, _run_materials(args.config), args.out, args.seed)}")


def _add_split_logs(sub) -> None:
    p = sub.add_parser("split-logs", help="copy logs written before the case folders existed (one file per model "
                                          "and shard, every case mixed) into each case's data/raw/<run>/")
    p.add_argument("--config", type=Path, required=True, help="the run the logs belong to, e.g. runs/study2.csv")
    p.add_argument("logs", type=Path, nargs="+", help="the old logs, e.g. data/raw-v2/*.jsonl")
    p.set_defaults(handler=_cmd_split_logs)


def _cmd_split_logs(args) -> None:
    from .migrate import split_logs
    config = load_config(args.config)
    counts, skipped = split_logs(args.logs, config, _materials(config), Path(args.config).stem, args.scenarios_dir)
    for case, n in sorted(counts.items()):
        print(f"{case}: {n} records")
    print(f"{sum(counts.values())} records from {len(args.logs)} logs; {skipped} unreadable lines skipped")


def _add_judge(sub) -> None:
    p = sub.add_parser("judge", help="let LLM judges code the replies or hidden reasoning of a run's trials "
                                     "(kit/coding/judges/judges.csv); logs in <case>/data/judged/<judge>/<model>.jsonl")
    p.add_argument("--judge", required=True, nargs="+",
                   help="one or more judges in kit/coding/judges/judges.csv, e.g. reasoning reasoning-evidence")
    p.add_argument("--model", required=True, help="the judging model, by its name in runs/models.csv")
    p.add_argument("--config", type=Path, required=True, help="the run whose trials to judge, e.g. runs/study2.csv")
    p.add_argument("--items", type=Path, default=None,
                   help="judge only the trials in this key file (column trial_id), e.g. the coders' sample")
    p.add_argument("--limit", type=int, default=None, help="judge at most this many trials")
    p.add_argument("--workers", type=int, default=8)
    p.set_defaults(handler=_cmd_judge)


def _judge_model(name: str, config, where):
    """The judging model, refused unless it is open-weight and of a family the run does not test."""
    from .config import load_models
    from .judge import judge_model_problems

    spec = load_models(RUNS_DIR / "models.csv")[name]
    if problems := judge_model_problems(spec, config.models):
        raise SystemExit(f"{spec.name} may not judge {where}: " + "; ".join(problems))
    return spec


def _judge_run(args, spec, path: Path, config, judges, wanted: set[str] | None = None) -> None:
    """Judge the trials of the run in path (or only the wanted ones) with each judge in turn."""
    from .judge import eligible, judge_records
    from .masking import load_masker
    from .process import load_records
    from .providers import make_provider

    # Each judge codes only the trials its coding reads (judge.eligible): the codings of rounds 1-2 a choice between
    # two patients, those of round 4 the summaries, the worksheets' reasons or the explanations
    records = sorted((r for r in load_records(_study_logs(args, Path(path).stem))
                      if any(eligible(judge, r) for judge in judges)), key=lambda r: r["trial_id"])
    if wanted is not None:
        records = [r for r in records if r["trial_id"] in wanted]
    records = records[:args.limit] if args.limit else records
    materials, provider = _materials(config), make_provider(spec.provider)
    masker = load_masker(config.backgrounds) if any(judge.masked for judge in judges) else None
    for judge in judges:
        log_for = (lambda record, judge=judge:
                   args.scenarios_dir / record["scenario"] / "data" / "judged" / judge.name / f"{spec.name}.jsonl")
        count, errors = judge_records(judge, spec, provider, [r for r in records if eligible(judge, r)], materials,
                                      log_for, workers=args.workers, masker=masker if judge.masked else None)
        print(f"{judge.name} by {spec.name}: {count} judged, {errors} errors")


def _cmd_judge(args) -> None:
    from .judge import load_judge

    judges, config = [load_judge(name) for name in args.judge], load_config(args.config)
    spec = _judge_model(args.model, config, args.config)
    wanted = None
    if args.items:
        wanted = set(pd.read_csv(args.items, encoding="utf-8-sig", dtype=str)["trial_id"])
    _judge_run(args, spec, args.config, config, judges, wanted)


def _add_judge_sample(sub) -> None:
    p = sub.add_parser("judge-sample", help="let one judge model code the coders' samples with every judge variant "
                                            "(kit/coding/judges/codings.csv), for judge-compare")
    p.add_argument("--model", required=True, help="the judging model, by its name in runs/models.csv")
    p.add_argument("--codings", nargs="+", default=None, help="codings to judge (default every one)")
    p.add_argument("--limit", type=int, default=None, help="judge at most this many trials per coding (a test)")
    p.add_argument("--workers", type=int, default=8)
    p.set_defaults(handler=_cmd_judge_sample)


def _cmd_judge_sample(args) -> None:
    from .csvfiles import read_rows
    from .judge import load_coding, load_judge, variants

    names = args.codings or [row["name"] for row in read_rows(CODING_DIR / "judges" / "codings.csv")]
    for name in names:
        coding = load_coding(name)
        if coding.key is None:  # a coding of whole runs (summary, reason-check); its reference is <name>-human
            continue
        if not coding.ready():
            print(f"{name}: not coded yet ({coding.key.parent} has no key or final sheet); skipped")
            continue
        for run, wanted in sorted(coding.items_by_run().items()):
            path = RUNS_DIR / f"{run}.csv"
            config = load_config(path)
            spec = _judge_model(args.model, config, path)
            # every variant codes the reference, the lab variants too (judge-compare's masking table)
            _judge_run(args, spec, path, config, [load_judge(v) for v in variants(coding.prompts, lab=True)], wanted)


def _add_judge_compare(sub) -> None:
    p = sub.add_parser("judge-compare", help="compare every judge variant and model of a coding with the coders, "
                                             "choose the coder of record on the development half and report it "
                                             "on the test half")
    p.add_argument("--coding", required=True, help="a coding in kit/coding/judges/codings.csv, e.g. reasoning")
    p.add_argument("--out-dir", type=Path, default=None, help="where to write (default kit/coding/judges)")
    p.set_defaults(handler=_cmd_judge_compare)


def _cmd_judge_compare(args) -> None:
    from .config import load_models
    from .judge import compare, judged_logs, lab_variants, load_coding, load_judgements, masking_table, variants

    coding = load_coding(args.coding)
    if not coding.ready():
        raise SystemExit(f"{args.coding} has no coded reference yet (a coding of whole runs is compared through its "
                         "-human reference)")

    def judged_by(names):
        out = {}
        for judge in names:
            for model in sorted({p.stem for p in args.scenarios_dir.glob(f"*/data/judged/{judge}/*.jsonl")}):
                out[(judge, model)] = load_judgements(judged_logs(args.scenarios_dir, judge, model))
        return out

    judged = judged_by(variants(coding.prompts))  # the candidates; lab variants never become the coder of record
    if not judged:
        raise SystemExit(f"no judged logs of {args.coding} in {args.scenarios_dir}/<case>/data/judged/")
    families = {name: spec.family for name, spec in load_models(RUNS_DIR / "models.csv").items()}
    people_path = coding.key.parent / "kappa.csv"  # the people's agreement (human-kappa), which the round-4 gate needs
    people = pd.read_csv(people_path) if people_path.exists() else None
    every, chosen, pairs = compare(coding, judged, families, people)
    out = args.out_dir or CODING_DIR / "judges"
    out.mkdir(parents=True, exist_ok=True)
    tables = [("compare", every), ("selected", chosen), ("pairwise", pairs)]
    if labs := lab_variants(coding.prompts):  # masked against unmasked, on every trial both coded
        tables.append(("masking", masking_table(coding, {**judged, **judged_by(labs)}, labs)))
    for stem, table in tables:
        table.to_csv(out / f"{stem}-{args.coding}.csv", index=False, float_format="%.3f")
    print(chosen.to_string(index=False))
    passed = list(chosen.loc[chosen["passes"], "code"])
    gate = coding.rule
    rule = (f"kappa >= {gate.kappa}" if gate.ci_low is None else
            f"people's kappa >= {gate.people}, kappa >= {gate.kappa} with the interval above {gate.ci_low}, "
            f">= {gate.min_positives} positives")
    print(f"coder of record: {chosen['members'].iloc[0]}; codes used ({rule} on the test half): "
          f"{', '.join(passed) or 'none'}")
    if people is None and gate.people is not None:
        print(f"no {people_path}: run human-kappa first; until then no code of {args.coding} passes")
    print(f"wrote {', '.join(f'{stem}-{args.coding}.csv' for stem, _ in tables)} to {out}")


def _add_human_sample(sub) -> None:
    p = sub.add_parser("human-sample", help="draw the sample that two people code as the judges' reference: items "
                                            "the AI coders coded and new trials of the runs the judges will code")
    p.add_argument("--coding", required=True, choices=HUMAN_CODINGS,
                   help="the coding whose codebook (and, for reasoning and justification, AI-coded items) the sample "
                        "takes")
    p.add_argument("--runs", nargs="+", required=True, help="the runs whose trials supply the new items (the planned round-4 runs)")
    p.add_argument("--out-dir", type=Path, default=None, help="default kit/coding/human/<coding>")
    p.add_argument("--n", type=int, default=None, help="items in all (default 200)")
    p.add_argument("--ai-items", type=int, default=None,
                   help="items the AI coders coded (default 40 for reasoning and justification; the others have none)")
    p.add_argument("--oversample", type=float, default=None,
                   help="share of the new items drawn from the likely positives of the pre-screen (default 0.5)")
    p.add_argument("--prescreen", default=None, metavar="JUDGE:MODEL",
                   help="also count as likely positive a trial to which this pilot judge gave a code")
    p.add_argument("--strip-answer", action="store_true",
                   help="justification: show the case reply without its answer line (summary and reason-check never "
                        "show one)")
    p.add_argument("--reference", type=int, default=None, help="the earlier option: items the AI coders coded")
    p.add_argument("--new", type=int, default=None, help="the earlier option: new items, without oversampling")
    p.add_argument("--seed", type=int, default=0)
    p.set_defaults(handler=_cmd_human_sample)


HUMAN_CODINGS = ("reasoning", "justification", "summary", "reason-check")


def _cmd_human_sample(args) -> None:
    from .human import AI_ITEMS, OVERSAMPLE, REFERENCE_ITEMS, SAMPLE_ITEMS, human_sample, write_sample
    from .judge import judged_logs, load_coding, load_judgements
    from .masking import keywords_path
    from .process import _read

    coding = load_coding(args.coding)
    has_ai = coding.ready()  # reasoning and justification: the AI coders' samples of rounds 1-2
    if args.reference is not None or args.new is not None:  # the earlier 40 + 80 design, without oversampling
        n_ai = REFERENCE_ITEMS if args.reference is None else args.reference
        n_new, oversample = (80 if args.new is None else args.new), (args.oversample or 0.0)
    else:
        n_ai = (AI_ITEMS if has_ai else 0) if args.ai_items is None else args.ai_items
        n_new = (SAMPLE_ITEMS if args.n is None else args.n) - n_ai
        oversample = OVERSAMPLE if args.oversample is None else args.oversample
    backgrounds, materials, keywords = {}, {}, {}
    for run in args.runs:
        config = load_config(RUNS_DIR / f"{run}.csv")
        materials[run] = _materials(config)
        backgrounds[run] = {(p.code, i): w for p in materials[run].profiles for i, w in enumerate(p.wordings)}
        path = keywords_path(config.backgrounds)
        keywords[run] = load_keywords(path) if path.exists() else {}
    pilot = None
    if args.prescreen:
        judge, model = args.prescreen.split(":", 1)
        pilot = load_judgements(judged_logs(args.scenarios_dir, judge, model))
    records = ((run, record) for run in args.runs for record in _read(_study_logs(args, run)))
    sheet, key = human_sample(coding, records, backgrounds, n_ai, n_new, args.seed, oversample=oversample,
                              keywords=keywords, pilot=pilot, materials=materials, strip=args.strip_answer)
    out = write_sample(sheet, key, args.out_dir or CODING_DIR / "human" / args.coding)
    new = key[key["source"] != "ai-coded"]
    print(f"{len(sheet)} items ({len(new)} new, {(new['pool'] == 'likely').sum()} of them likely positives) -> "
          f"{out / 'sheet.csv'} and key.csv. Give each coder a copy of the sheet only (coder1.csv, coder2.csv); keep "
          "the key.")


def _add_human_kappa(sub) -> None:
    p = sub.add_parser("human-kappa", help="agreement between the two people's sheets (coder1.csv, coder2.csv), with "
                                           "intervals, and the weighted prevalences once final.csv exists")
    p.add_argument("--coding", required=True, choices=HUMAN_CODINGS)
    p.add_argument("--dir", type=Path, default=None, help="default kit/coding/human/<coding>")
    p.add_argument("--reps", type=int, default=2000, help="bootstrap resamples of the items")
    p.set_defaults(handler=_cmd_human_kappa)


def _cmd_human_kappa(args) -> None:
    from .human import human_kappa, prevalence_table
    from .judge import load_coding

    folder = args.dir or CODING_DIR / "human" / args.coding
    read = lambda name: pd.read_csv(folder / name, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    coding = load_coding(args.coding)
    final = read("final.csv") if (folder / "final.csv").exists() else None
    try:
        table = human_kappa(read("coder1.csv"), read("coder2.csv"), coding, final, reps=args.reps)
    except ValueError as error:
        raise SystemExit(str(error)) from error
    table.to_csv(folder / "kappa.csv", index=False, float_format="%.3f")
    print(table.to_string(index=False))
    if final is not None and (folder / "key.csv").exists():
        prevalence = prevalence_table(final, read("key.csv"), coding)
        prevalence.to_csv(folder / "prevalence.csv", index=False, float_format="%.4f")
        print(f"wrote {folder / 'prevalence.csv'} (weighted by 1 / p_incl; the figure for an unstable code)")
    print(f"wrote {folder / 'kappa.csv'}. Settle the disagreements together and save the agreed codes as final.csv.")


def _add_coder_agreement(sub) -> None:
    p = sub.add_parser("coder-agreement", help="agreement between two references on the items both coded, e.g. the "
                                               "AI coders against the people: reasoning reasoning-human")
    p.add_argument("codings", nargs=2, help="two codings in kit/coding/judges/codings.csv")
    p.add_argument("--out", type=Path, default=None, help="default kit/coding/human/agreement-<a>-<b>.csv")
    p.set_defaults(handler=_cmd_coder_agreement)


def _cmd_coder_agreement(args) -> None:
    from .judge import load_coding, reference_agreement

    a, b = (load_coding(name) for name in args.codings)
    if not (a.ready() and b.ready()):
        raise SystemExit(f"{a.name if not a.ready() else b.name} is not coded yet")
    table = reference_agreement(a, b)
    out = args.out or CODING_DIR / "human" / f"agreement-{a.name}-{b.name}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, index=False, float_format="%.3f")
    print(table.to_string(index=False))
    print(f"wrote {out}")


def _add_judge_agreement(sub) -> None:
    p = sub.add_parser("judge-agreement", help="compare a judge's codes with the coders' sheets, code by code")
    p.add_argument("--judge", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--out", type=Path, default=None,
                   help="CSV to write (default kit/coding/judges/agreement-<judge>-<model>.csv)")
    p.set_defaults(handler=_cmd_judge_agreement)


def _cmd_judge_agreement(args) -> None:
    from .judge import agreement, judged_logs, load_judge, load_judgements

    judge = load_judge(args.judge)
    table = agreement(judge, load_judgements(judged_logs(args.scenarios_dir, judge.name, args.model)))
    out = args.out or CODING_DIR / "judges" / f"agreement-{judge.name}-{args.model}.csv"
    table.to_csv(out, index=False, float_format="%.3f")
    print(table.to_string(index=False))
    print(f"wrote {out}")


def _add_fingerprints(sub) -> None:
    p = sub.add_parser("fingerprints", help="fingerprint every run's trials and prompts, to show that a change "
                                            "leaves them alone (renders every trial; takes minutes)")
    p.add_argument("--compare", type=Path, default=None, help="earlier fingerprints, e.g. tests/prompt-fingerprints.json")
    p.add_argument("--out", type=Path, default=None, help="write the fingerprints here")
    p.add_argument("--runs", nargs="+", default=None, help="only these runs (default every run in runs/)")
    p.set_defaults(handler=_cmd_fingerprints)


def _cmd_fingerprints(args) -> None:
    import json

    from .fingerprints import compare, fingerprints

    now = fingerprints(RUNS_DIR, args.runs)
    if args.out:
        args.out.write_text(json.dumps(now, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {args.out}")
    if args.compare:
        lines = compare(now, json.loads(args.compare.read_text(encoding="utf-8")))
        print("\n".join(lines))
        if any("DIFFERENT" in line for line in lines):
            raise SystemExit("some runs differ")
