# Cluster jobs (bwUniCluster)

Job scripts for bwUniCluster 3.0, and the round-4 checks, gates and estimates. Every script runs from the kit folder
(`kit/`), so paths below are relative to it: `sbatch cluster/vllm.sbatch ...`, `bash cluster/submit-round4.sh ...`,
`uv run --no-sync python cluster/round4_check.py ...`. How the kit gets to the cluster and back, step by step, is in
`../docs/cluster-runbook.md` and `../tools/cluster-sync/`.

| File | What it is |
| --- | --- |
| `vllm.sbatch` | Serves one model of a run with vLLM on a GPU node and runs that model's trials against it (`run --model`); with `coded-samples` or `JUDGE=...` it serves a judge instead. Logs the kit commit, the vLLM version and the container image with every trial. A stopped job resumes when submitted again. |
| `submit-study2.sh`, `submit-study3.sh`, `submit-study3-addendum.sh` | Submit the main runs of rounds 2 and 3 (`runs/study2.csv`, `study3.csv`, the addendum) as shards and self-continuing job chains, as they were run. |
| `submit-round4.sh` | Submits round 4: `check`, `status`, `smoke`, `pilot` (repetitions from 90, neutral profiles only), `main` (only runs listed in `../docs/variants/FROZEN`) and `judge`. `DRY_RUN=1` prints the plan. |
| `round4_check.py` | The checks `submit-round4.sh` runs before it submits anything; `freeze` prints the text of a FROZEN file. |
| `make-frozen.sh` | Prints the FROZEN file of the round-4 registration (only the author runs it, at the freeze); it records the hash of `kit/src` (`code_sha256`). |
| `process-round4.sbatch` | Processes round-4 logs into one table (`round4/NAME/trials.csv`) and writes the pilot gate report. |
| `pilot_gates.py` | The round-4 pilot gates the author reads before the freeze (`docs/cluster-runbook.md`, part D). |
| `submit-judges.sh` | Submits the judge panel's validation: one `vllm.sbatch coded-samples <model>` job per judge model in `../coding/judges/panel.csv`. |
| `estimate.py` | Estimates the GPU time of round-4 runs per run file and model, before anything is submitted (calls no model). |
| `throughput.py` | Measured serving rates from the logs of earlier runs, for `estimate.py --measured`. |
| `analyze-all.sbatch` | Processes every collected run (rounds 1-3) and writes the paper's tables, figures and each case's results into `paper-out/`, on a CPU node. |
| `steer.sbatch` | The steering experiment (`../mech/`) in the vLLM container: `directions`, then `generate`. |
| `archive-data.sbatch` | The data rescue (runbook, part A): checksums and compressed archives of every log and trial table, with a copy in `$HOME`. Deletes nothing. |
| `watchdog.sbatch` | Releases our jobs that Slurm held after a failed start, every 10 minutes, while nobody is logged in. |
| `exclude-nodes` | Nodes on which our jobs failed at launch; the submit scripts exclude them. |
| `split-logs.sbatch` | One-off: copies the logs written before the case folders existed into the case folders (`triage split-logs`; see [`../docs/layout-history.md`](../docs/layout-history.md)). |

## Running on bwUniCluster

`cluster/vllm.sbatch` starts a vLLM server for one model on the GPU node it gets, waits until the model is loaded, and runs that model's trials against it with `run --model`. The job needs no open login session.

It uses the `llm` workspace (`/pfs/work9/workspace/scratch/ma_lsandouk-llm`; set `WS` to use another), which holds:

- `images/vllm-openai.sqsh`: the vLLM container image, unpacked once into `enroot/pyxis_vllm`.
- `models/<model>`: one folder of weights per model, named as the model's `model` in `runs/models.csv` (`gpt-oss-120b`, `qwen3-32b`, `deepseek-v4-flash-0731`, `mistral-medium-3.5`).

One-time setup on a login node:

1. Clone this repository into the workspace, install [uv](https://docs.astral.sh/uv/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`), and run `uv sync` in `kit/`. Jobs use this environment with `uv run --no-sync`, so compute nodes need no internet.
2. Put the weights of each model under `models/`, for example with `sbatch --partition=cpu_il --time=04:00:00 ~/llm/download_one.sbatch deepseek-ai/DeepSeek-V4-Flash-0731 deepseek-v4-flash-0731`.
3. `mkdir logs` in `kit/`. Job output goes to `logs/triage_<job>.out`, and the server log to `logs/vllm_<job>.log`.

`sinfo_t_idle` shows free nodes per partition, `squeue -u $USER` your jobs. Workspaces expire; extend the `llm` workspace with `ws_extend llm 60` before it does.

Before a run, read "Changing the materials or a model" in [`../runs/README.md`](../runs/README.md): a changed text or model setting needs a new run name.

## LLM judges

`vllm.sbatch coded-samples <model>` and `JUDGE=<variant> sbatch ... vllm.sbatch runs/<run>.csv <model>` serve a judge model; `submit-judges.sh` submits the panel. What the judges code, how the panel and the coder of record are chosen, and the steps in order: [`../coding/README.md`](../coding/README.md), "LLM judges".

## Paths the scripts expect

The scripts are submitted from `kit/` and reach outside it:

- `../experiment/scenarios/<case>/data/raw/<run>/`: the trial logs (`vllm.sbatch`, `steer.sbatch`, `split-logs.sbatch`, `throughput.py`).
- `../docs/variants/FROZEN`: the round-4 freeze, hard-coded as the default in `submit-round4.sh`, `process-round4.sbatch` and `round4_check.py` (`FROZEN=...` sets another).
- `../experiment/inputs/records/records.csv` and `../experiment/patients/backgrounds-records.csv`: the defaults of `pilot_gates.py --records` and `--backgrounds`.
- `../PACK-INFO`: the commit that `tools/cluster-sync/pack.sh` packed, read by the runner where the cluster's copy is not a git checkout (`vllm.sbatch`).
- `$WS`: the workspace, with a personal default in `vllm.sbatch`, `steer.sbatch` and `archive-data.sbatch`.
- `logs/`, `round4/`, `results/`, `paper-out/`, `mech/data/`: job output and results in `kit/`, all git-ignored.
