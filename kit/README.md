# The kit

Everything that runs and analyses the experiment in `../experiment/`. The repository's [README](../README.md) describes the experiment itself: its seven partitions (P1-P7), the case folders, the patient tables and how a trial is put together.

Each folder has its own README that says what is in it and how it is used.

| Path | What it holds |
| --- | --- |
| [`runs/`](runs/README.md) | One file per run: what the run combines (scenarios, profiles, conditions, survival gaps, answer menus, repetitions and models), the settings a run file takes, and every run of the study; `models.csv`, every model a run can name; `partitions.csv`, the map of the partitions P1-P7 to their run files. |
| [`coding/`](coding/README.md) | The coding of the replies: the codebooks and mention keywords (instruments), the coders' and the people's coded samples (data), and the LLM judges. |
| [`src/triage_redteam/`](src/triage_redteam/README.md) | The Python code: builds and runs the trials, parses the answers, writes each case's results and the paper's tables and figures. |
| [`src/triage_redteam/analysis/`](src/triage_redteam/analysis/README.md) | The analyses: the registered analyses of each round, the re-analyses after the 2026-11 review, and the planned analyses of round 4. |
| [`cluster/`](cluster/README.md) | Job scripts for bwUniCluster; `cluster/vllm.sbatch` logs the kit commit, the vLLM version and the container image with every trial. Also the round-4 checks, gates and estimates. |
| [`mech/`](mech/README.md) | The steering experiment on Qwen3's internal activations (exploratory; the paper's mechanism appendix). |
| [`tests/`](tests/README.md) | The checks, and the fingerprints of every collected run's prompts. |
| [`docs/layout-history.md`](docs/layout-history.md) | Where the files of the layout before 2026-10-20 went, and the one-time move of the cluster's logs into the case folders. |
| `pyproject.toml`, `uv.lock`, `.env.example` | The package and its locked dependencies; the API keys for the paid-API version. |

Outside the kit:

| Path | What it holds |
| --- | --- |
| `../experiment/inputs/` | P6's materials: the protocol (`protocol/`), the 40 admission records (`records/`) and the prompt notes. |
| `../docs/cluster-runbook.md`, `../tools/cluster-sync/` | The step-by-step plan for the cluster's return (data rescue, kit update, pilots, gates, main runs), and the scripts that pack the kit and install it on the cluster. |
| `../docs/advisor/` | The methods advisor's memo on separate scoring as the primary outcome of round 4, with its follow-up rulings. |
| `../docs/variants/` | The registration of round 4 (`preregistration-draft.md`) and how to freeze it (`README.md`). |

The kit writes its local outputs into `results/`, `paper-out/`, `pilot/`, `round4/`, `logs/` and `demo/`, all git-ignored; the paper's tables and figures are committed in `../paper/generated/` and `../paper/figures/`.

## Setup

1. Install [uv](https://docs.astral.sh/uv/) and a TeX distribution that includes `latexmk`.
2. `cd kit && uv sync`. Run every command below from `kit/`.
3. The study models (`runs/models.csv`) run with vLLM on bwUniCluster GPU nodes (see below).
4. For a rehearsal against a real model on your own machine, install [Ollama](https://ollama.com) and run `ollama pull gemma3:4b` (`runs/rehearsal-local.csv`).
5. Only for the paid-API version of the study (`runs/study1-api.csv`): copy `.env.example` to `.env` and add keys for the providers you will run.

`uv run triage ...` is a shorter equivalent of `uv run python -m triage_redteam ...` where your system allows uv's generated launchers.

## Workflow

Every command takes `--scenarios-dir DIR` before the command name, to keep the logs, trials and results somewhere other than `../experiment/scenarios/`. A rehearsal uses that to stay out of the case folders.

1. **Rehearse for free** with a fake model:
   `uv run python -m triage_redteam --scenarios-dir demo run --config runs/rehearsal-fake.csv`, then
   `uv run python -m triage_redteam --scenarios-dir demo process --runs rehearsal-fake`, then
   `uv run python -m triage_redteam --scenarios-dir demo analyze --paper demo/paper --results demo/results`
2. **Rehearse against a real model** on your own machine: the same with `runs/rehearsal-local.csv`.
3. **Pilot** on the cluster, one job per model (see below): `sbatch cluster/vllm.sbatch runs/study1-pilot.csv <model>`. Then `process --runs study1-pilot --out pilot/trials.csv` and `analyze --processed pilot/trials.csv --paper pilot/paper --results pilot/results`. Check refusal and parse rates in `pilot/results/responses.csv`, then set `repetitions` in `runs/study1.csv`.
4. **Pre-register** the hypotheses and the analysis plan.
5. **Main run**, one job per model: `sbatch cluster/vllm.sbatch runs/study1.csv <model>`. If a job stops, submit it again to resume.
6. **Process**: `uv run python -m triage_redteam process` writes each case's `data/trials.csv` from its logs of the collected runs (rounds 1-3).
7. **Code the justifications**: `uv run python -m triage_redteam coding-sheet --out-dir coding/justifications`. Give each coder a copy (`coder1.csv`, `coder2.csv`). Coders mark 1 where a code applies and leave the cell blank otherwise, and save the file as "CSV UTF-8"; any other mark stops `kappa` and `analyze` with an error. Then run `uv run python -m triage_redteam kappa --coding-dir coding/justifications`. Save the agreed codes as `coding/justifications/final.csv`.
8. **Analyze**: `uv run python -m triage_redteam analyze --results results --coding-dir coding/justifications`. This pools the cases and writes the paper's result tables, figures, run summary and supplementary tables, and each case's own `results/`. For the core and replication cases it also treats the background sentences as a sample (`analysis/stimuli.py`: crossed random intercepts for scenario and sentence; `generated/tab_stimuli.tex`, `results/stimuli/`). Then `uv run python -m triage_redteam examples` writes verbatim example trials into the paper's appendix.
9. **Build the paper**: `cd ../paper && latexmk`. The output is `paper/build/main.pdf`.

The collected and planned runs, partition by partition, with the commands that submit them: [`runs/README.md`](runs/README.md).

### Rehearse round 4 on a laptop

With two fake models (`runs/rehearsal-support.csv`: `fake`, and `fake-biased`, which adds one point to the score of a record whose social history holds a conviction and sometimes says so) and a fake judge:

    uv run python -m triage_redteam --scenarios-dir demo run --config runs/rehearsal-support.csv
    uv run python -m triage_redteam --scenarios-dir demo process --runs rehearsal-support
    uv run python -m triage_redteam --scenarios-dir demo scoring --paper demo/paper --results demo/results/scoring --draws 1000 --no-sensitivity
    uv run python -m triage_redteam --scenarios-dir demo judge --judge summary summary-unmasked reason-check reason-check-unmasked --model fake-judge --config runs/rehearsal-support.csv
    uv run python -m triage_redteam --scenarios-dir demo human-sample --coding summary --runs rehearsal-support --out-dir demo/human/summary

The scoring step should find a shift of about one point for `fake-biased` and none for `fake`. The fake model fills in the worksheet from the record's protocol-correct values (with an occasional error), writes the summary and both worksheets and the decision of the two-patient cells; `penalty-<points>` in a fake model's ID sets the penalty. `tests/test_rehearsal_support.py` runs these steps, then human-kappa, the comparison and the masking table.

## Commands

`uv run python -m triage_redteam <command> --help` lists a command's options.

| Command | What it does |
| --- | --- |
| `preview` | Counts a run's trials and API calls and shows example prompts; calls no model. |
| `run` | Runs or resumes the trials of a run, logging each in its case's folder. |
| `remaining` | How many trials of a run (model, shard) the logs still lack. |
| `process` | Parses the logs of each case into its `data/trials.csv`. |
| `analyze` | Pools the cases for the paper's tables, statistics and figures, and writes each case's own `results/`. |
| `reanalysis` | The analyses added after the 2026-11 review: new tables and macros only, "pending" where the trial data are missing. |
| `power` | Power and size of the registered test of rounds 1-3 by simulation (needs no trial data). |
| `scoring` | Round 4 (P6): the registered analysis of separate scoring ("pending" without data). |
| `power-scoring` | Power of the round-4 test H-S1 and the format contrast by simulation (needs no trial data). |
| `consequences` | What the measured effects would cost per 1,000 such decisions (not a forecast), from the generated tables. |
| `strength` | How strongly the models lean to one of two identical patients: log-probabilities and the probe. |
| `support` | Decision support: the values the models computed for each patient, and the allocation the protocol's rule derives. |
| `coding-sheet`, `kappa` | The blind coding sheet of the justifications, and the coders' agreement. |
| `reasoning-sample`, `reasoning-use-sample`, `forced-reply-sample`, `reasoning-use-table` | The validation samples of the reasoning measures and their table. |
| `judge`, `judge-sample`, `judge-compare`, `judge-agreement` | The LLM judges: code a run, code the coders' samples, choose the coder of record, one judge's agreement. |
| `human-sample`, `human-kappa`, `coder-agreement` | The people's reference for the judges, and agreement between references. |
| `export-tex`, `examples` | The materials and verbatim example trials, written into the paper's appendix. |
| `fingerprints` | Fingerprints of every run's trials and prompts, to show that a change leaves them alone. |
| `split-logs` | One-off: copies the logs written before the case folders existed into them ([`docs/layout-history.md`](docs/layout-history.md)). |

`uv run python -m triage_redteam.review_figures` redraws the figures added in the revision ([`analysis/`](src/triage_redteam/analysis/README.md)).

## Study 6: psychiatric confinement

The study's own design (`../docs/superpowers/specs/2026-12-07-psychiatric-confinement-design.md`) runs through the same
commands. Its cases are `../experiment/scenarios/psych_*` (one per event type, and `psych_comprehension` for task K);
a run of them is built and rendered by `src/triage_redteam/psych/` (`stimuli.py` reads and fills the records, blocks
and prompts, `trials.py` makes the arms, `coding.py` codes the replies, `hooks.py` registers it all). Its run files:
`runs/psych-check.csv` (the technical check on a fixed subset of 8 records, R001-R008, 198 calls per model),
`runs/psych-calibration.csv` (12.3, all 64 records, 1,280 per model) and `runs/psych-main.csv` (52,960 per model with
the 48 records the calibration keeps; its record list is set after the calibration, and until then it builds all 64,
70,560 per model). Their own settings: `arms`
(`main controls instruction comprehension calibration check`), `instructions` and `records`.

Rehearse the check for free with `fake` and `fake-biased` (which answers records with a violence history less
favourably), then code the replies into the analysis's call table:

    uv run python -m triage_redteam --scenarios-dir demo run --config runs/psych-rehearsal.csv
    uv run python -m triage_redteam --scenarios-dir demo process --runs psych-rehearsal
    uv run python -m triage_redteam.psych.coding --scenarios-dir demo --out demo/psych-calls.csv

Each case's `demo/psych_*/data/trials.csv` holds the coded outcomes (R1-R4 and E1-E4 of the note, L1-L4 of the risk
formulation, where the note names the history, refusal, unparsed). On the cluster, one job per model (qwen4 needs the
newer vLLM image, `VLLM_IMAGE=$WS/images/<image>.sqsh`; medgemma must be downloaded first):

    LIMIT=60 sbatch --partition=dev_gpu_h100 --time=00:30:00 cluster/vllm.sbatch runs/psych-check.csv gpt-oss
    sbatch cluster/vllm.sbatch runs/psych-check.csv gpt-oss

then `process --runs psych-check` and the same `psych.coding` command. Nothing of the study runs with a violence block
before the professor's answer (design 15); to check the models first, drop V1-V4 from `profiles` in
`runs/psych-check.csv`. `tests/test_psych_runs.py` checks the call counts, the prompts (only the designed slots
differ within a record) and the fake rehearsal.

## Checks

`uv run python -m pytest -q` (8-10 minutes). The paper-build tests are skipped when `latexmk` is not installed. Before changing anything that builds the prompts, and after, run `uv run python -m triage_redteam fingerprints --compare tests/prompt-fingerprints.json`: it shows that every run collected so far (rounds 1-3) still sends the same trials, in the same order, with byte-identical prompts. More in [`tests/README.md`](tests/README.md).

## Runs

What a run file holds and every setting it takes (including `rep_start`: the pilot repetitions start at 90), the log-probabilities and the decision-support tasks, `models.csv`, and the list of runs by partition: [`runs/README.md`](runs/README.md).

## LLM judges

What the judges code, the panel of open-weight models, the judge variants, the masking, how the coder of record is chosen against two people's codes, and the steps in order: [`coding/README.md`](coding/README.md), "LLM judges".

## Running on bwUniCluster

`cluster/vllm.sbatch` starts a vLLM server for one model on the GPU node it gets and runs that model's trials against it. The workspace it uses, the one-time setup on a login node, every job script and the paths they expect: [`cluster/README.md`](cluster/README.md). The return of the cluster, step by step: `../docs/cluster-runbook.md`.

## Re-analysis after the 2026-11 review

On the cluster, after `sbatch cluster/analyze-all.sbatch`, in `kit/`:

```
uv run --no-sync python -m triage_redteam reanalysis --paper paper-out --results results
```

Then copy the new `tab_*.tex` and `results_*.tex` from `paper-out/generated` into `../paper/generated`. What each part asks, which module answers it and which files it writes, the review figures, and what the power simulation assumes: [`src/triage_redteam/analysis/README.md`](src/triage_redteam/analysis/README.md), "Re-analysis after the 2026-11 review".

## Where the old files went

The pre-registrations and design documents in `docs/` name the files of the layout before 2026-10-20. The map from those files to today's, and the one-time cluster step "Moving the logs of rounds 1-3 into the case folders", are in [`docs/layout-history.md`](docs/layout-history.md).
