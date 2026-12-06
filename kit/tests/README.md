# Tests

The checks of the kit. Run them from `kit/`:

    uv run python -m pytest -q

The whole suite takes 8-10 minutes; it builds the paper in a temporary copy, and those tests are skipped when
`latexmk` is not installed. Before changing anything that builds the prompts, and after, also run
`uv run python -m triage_redteam fingerprints --compare tests/prompt-fingerprints.json`: it shows that every run
collected so far (rounds 1-3) still sends the same trials, in the same order, with byte-identical prompts.

Most tests use synthetic trials with known effects and the real materials of `../experiment/`; none calls a real
model. A few read local outputs that only exist after `analyze` has run on the trial data (`results/stimuli/`): they
skip, or fail with a missing file, until then (`test_stimuli2.py::test_the_first_versions_fits_were_mostly_at_the_boundary`
needs `results/stimuli/stimuli_mixed.csv`).

## Shared files

| File | What it is |
| --- | --- |
| `conftest.py` | Fixtures and paths shared by the tests (the paths come from `triage_redteam.paths`). |
| `synthetic.py` | Synthetic processed trials of round 1 with known effects. |
| `synthetic2.py` | Synthetic round-2 trials with known effects. |
| `prompt-fingerprints.json` | The fingerprints of every collected run's trials and prompts, for `fingerprints --compare`. |

## The tests, by part of the kit

| Part | Files |
| --- | --- |
| Run files and materials | `test_config_design.py` (run files, design counts, counterbalancing), `test_materials.py` (every run and case folder loads), `test_presentations.py` (each case's patients and symptoms), `test_variants.py` (the parts of `experiment/variants/` rebuild rounds 1-3 exactly), `test_new_wordings.py` (the four new wordings of every background) |
| Prompts and runs | `test_render.py`, `test_providers.py`, `test_run.py` (logging, resuming, retries, the kit commit), `test_logprobs.py` (answer log-probabilities and the probe), `test_cli.py`, `test_smoke.py` |
| Parsing and processing | `test_parse.py`, `test_process.py`, `test_study2_pipeline.py` (deferral answers, logged reasoning, shards), `test_study2_design.py` (round 2 extends round 1 without changing it), `test_migrate.py` (the one-time move of the old logs) |
| Analyses of rounds 1-3 | `test_stats.py`, `test_tables.py`, `test_models.py`, `test_report.py`, `test_study1_fixes.py`, `test_study2_analysis.py`, `test_robustness.py`, `test_study3_analysis.py`, `test_stimuli.py` |
| Re-analysis after the 2026-11 review | `test_reanalysis.py`, `test_position.py`, `test_stimuli2.py`, `test_equivalence.py`, `test_power.py`, `test_review_figures.py`, `test_consequences.py` |
| Round 4 (P5-P7) | `test_protocol.py` (the protocol as code, the records), `test_support.py`, `test_scoring.py`, `test_power_scoring.py`, `test_mixedfit.py`, `test_strength.py`, `test_rehearsal_support.py` (the whole round-4 chain with fake models) |
| Coding and judges | `test_coding.py`, `test_validate.py`, `test_human.py`, `test_human_round4.py`, `test_judge.py`, `test_judge_panel.py`, `test_judge_round4.py`, `test_masking.py` |
| Appendix and paper | `test_examples.py`, `test_export_tex.py`, `test_paper.py` (builds the paper; skipped without `latexmk`) |
| Cluster and mechanism | `test_cluster_scripts.py` (line endings, shell syntax, the round-4 checks, the pilot gates, the estimator, and the sync scripts in `../tools/`), `test_mech_analysis.py` |

Some file names still use the rounds' registration names (`test_study1_fixes.py`, `test_study2_*.py`,
`test_study3_analysis.py`, `synthetic2.py`); they test the same code the paper calls partitions and case sets.
