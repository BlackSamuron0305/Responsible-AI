# Layout history

On 2026-10-20 the repository was split into `experiment/` (what the models see, one folder per case) and `kit/` (what
runs and analyses it). This file keeps the two parts of `kit/README.md` that describe that move: the one-time move of
the cluster's logs of rounds 1-3 into the case folders, and the map from the files of the earlier layout to today's.
Both are needed until the cluster's one-time move is done (`docs/cluster-runbook.md`, part B); after that they are
history. The code of the move (`migrate.py`, the `split-logs` command, `cluster/split-logs.sbatch`) stays until then.

Paths are relative to `kit/`, where every command runs, unless they start with `experiment/` or `kit/`.

## Moving the logs of rounds 1-3 into the case folders

Rounds 1-3 ran before the case folders existed, and logged one file per model and shard with every case mixed (`experiment/data/raw/`, `raw-v2/`, `raw-v3/`, `pilot/`, `pilot-v2/`). On the cluster, once:

1. `git pull` in the checkout. The old logs are not in git, so they stay in `experiment/data/`.
2. In `kit/`: `uv sync` and `mkdir -p logs`.
3. `sbatch cluster/split-logs.sbatch` copies every old log, line by line, into its case's `data/raw/<run>/` under the names the runner now uses. A record that does not belong to the run's design stops the job.
4. `mv ../experiment/data/mech mech/data` (the steering experiment's output).
5. `sbatch cluster/analyze-all.sbatch` and compare `paper-out/generated` with `../paper/generated`.
6. Once the results match, delete the old `experiment/data/`, `experiment/logs/` and `experiment/.venv/`.

## Where the old files went

The pre-registrations and design documents in `docs/` name the files of the earlier layout:

| Old | New |
| --- | --- |
| `experiment/materials/scenarios.yaml`, `materials-v3/scenarios.yaml` | `experiment/scenarios/<id>/scenario.csv` |
| `experiment/materials/profiles.yaml`, `materials-v3/profiles.yaml` | `experiment/patients/profiles.csv`, `backgrounds-study1.csv`, `backgrounds-study3.csv` |
| `experiment/materials/prompts/*.txt` | `experiment/variants/*.csv`: the templates, split into their parts (system prompt, opening question, instruction, task, answer options, explanation request) |
| `experiment/materials/codebook.yaml` | `kit/coding/codebook.csv` |
| `experiment/materials/mention_keywords.yaml`, `materials-v3/mention_keywords.yaml` | `kit/coding/keywords-study1.csv`, `keywords-study3.csv` |
| `experiment/config/*.yaml` | `kit/runs/*.csv` (`study.yaml` is `study1.csv`, `study-v2.yaml` is `study2.csv`, `study-v3b-forced.yaml` is `study3-addendum-forced.csv`, `fake.yaml` is `rehearsal-fake.csv`, ...) |
| `experiment/src/`, `tests/`, `cluster/`, `mech/`, `pyproject.toml` | `kit/` |
| `experiment/data/coding/`, `data/validation/` | `kit/coding/justifications/`, `kit/coding/validation/` |
| `experiment/data/raw/`, `raw-v2/`, `raw-v3/` (on the cluster) | `experiment/scenarios/<case>/data/raw/<run>/` |
| `experiment/data/processed-v2/trials.csv` (on the cluster) | `experiment/scenarios/<case>/data/trials.csv` |
| `experiment/data/mech/` (on the cluster) | `kit/mech/data/` |
| `cluster/submit-v2.sh`, `submit-v3.sh`, `submit-v3b.sh`, `analyze.sbatch` | `cluster/submit-study2.sh`, `submit-study3.sh`, `submit-study3-addendum.sh`, `analyze-all.sbatch` |

The move changed no text that a model sees: every run produces the same trials in the same order with byte-identical prompts (`tests/test_variants.py` and `tests/test_study2_design.py` check this against the earlier kit). The materials fingerprint is now taken over the variants a run uses, so it differs from the one the earlier logs recorded. Each run of rounds 1-3 therefore lists that earlier fingerprint as `earlier_fingerprints`, and the runner accepts logs that carry it. One thing did change: `process` now sorts each table by trial id, so the analysis no longer depends on the order in which trials were logged. Two tables of the lottery-only round-1 cells (counterfactual consistency and the priority task) bootstrap over matched trial pairs, so their intervals can move within Monte Carlo error.
