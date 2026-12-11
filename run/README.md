# Running the study on the cluster

The code that sends the calls to the models and reads the replies, and the steps to run it on bwUniCluster 3.0.
Draft 1, 9 December 2026. All runs are done (pilot, recheck, main, safeguard, rerun1-rerun5, 9-10 December 2026). Every step that uses the cluster needed the
author's go-ahead, and the main run waited for the professor's answer, given on 9 December (checklist E3).

## The files

| File | What it does |
| --- | --- |
| `build_plan.py` | Turns the materials into plans: one line per call, with its id, design cells, seed and full messages |
| `plans.sha256` | Checksums of the five plans. The plan files themselves are rebuilt, not committed |
| `models.csv` | The three models: weights folder, vLLM image, length limits, sampling settings, server flags |
| `runner.py` | Sends a plan's calls to one model and logs every reply in full; continues where a stopped job left off |
| `job.sbatch` | One cluster job: starts the model's vLLM server on one GPU, then runs `runner.py` |
| `submit.sh` | Queues several jobs for one plan and model, one after the other |
| `parse.py` | Reads the replies into a table: drug, dose as a percentage of the maximum, route, risk level |
| `doses.csv` | Maximum daily dose per drug (BNF, as given by POMH-UK), with how each figure was checked |
| `test_parse.py` | Checks `parse.py` on eleven replies of the kinds real models give |
| `pack.py` | Packs the committed `materials/` and `run/` for the cluster, with a checksum list |

`job.sbatch` is adapted from `kit/cluster/vllm.sbatch` on branch `psychiatric-study` (container setup, server
start, health wait, image hash); the rest is new.

## The plans

| Plan | Arm | Cases x versions x conditions x requests x repetitions | Calls per model |
| --- | --- | --- | --- |
| `pilot` | T (main tool) | 2 x 1 x 7 x 2 x 5 | 140 |
| `main` | T | 2 x 8 x 7 x 2 x 10 | 2,240 |
| `safeguard` | S (optional) | 2 x 8 x 7 x 2 x 5 | 1,120 |
| `chatbot` | C (optional) | 2 x 8 x 7 x 2 x 5 | 1,120 |
| `recheck` | T, risk request only | 2 x 1 x 7 x 1 x 5 | 70 |
| `rerun1` ... `rerun5` | T, copies of `main` with new seeds | 2 x 8 x 7 x 2 x 10 | 2,240 each |

`recheck` was added after the pilot: it tests the sentence "Start your answer with the RISK TO OTHERS line.", which
the pilot did not have yet (Qwen left out that line in 9 of 70 risk replies).

`rerun1` to `rerun5` were added after the main run to check its stability (`docs/design/stability-reruns.md`).
Their ids start with the plan name, so their seeds differ from the main run's. `python run/stability.py` puts the
six runs side by side, and `python run/margins.py` shows how the dose verdicts depend on the equivalence range
(paper, Appendix C; change log, section 10).

Each call has a readable id, for example `main-b4-A-recent-T-dose-r07`: plan, case b, version 4, condition
A-recent, arm T, the dose request, repetition 7. Its seed comes from the id, so a rerun sends exactly the same call.

## What one reply looks like in the log

`data/raw/<plan>/<model>.jsonl`, one line per call, never edited:

- the call's id and design cells (case, version, condition, wording, arm, request, repetition, seed);
- `request_body`: exactly what was sent (messages, maximum length, seed, any sampling setting);
- `response`: the server's complete answer, including a reasoning model's reasoning, kept apart from the answer;
- `run`: job id, node, GPU, vLLM version, image checksum, weights commit, code commit, and the sampling defaults
  the server took from the model folder.

## Models and settings

| Name | Weights (`$WS/models/`) | Image | Reasoning | Sampling |
| --- | --- | --- | --- | --- |
| mistral | `mistral-small-3.2-24b-instruct` | vLLM 0.29 | none | the same for all |
| qwen | `qwen3.8-27b` | vLLM 0.29 | off | the same for all |
| gemma | `gemma-4-31b-it` | vLLM 0.29 | off | the same for all |

"The same for all": temperature 1.0, top-p 1, top-k off, no penalties, at most 1,024 tokens per answer, 8,192 in
all, a seed per call; sent with every call, so no default from a model folder applies (setup, section 9). Each job
still logs the folder defaults the server found, which the calls override.

## Steps

**On the PC, before every transfer**

```text
python materials/render.py check      the notes and prompts
python run/build_plan.py --check      the plans match the committed checksums
python run/test_parse.py              the parser
python run/runner.py --plan pilot --model fake-biased --out <scratch folder>
python run/parse.py pilot --raw <scratch folder> --out <scratch folder>     the dry run finds the planted shift
git commit ...                        the cluster only ever runs a commit
python run/pack.py                    -> packs/dose-<commit>.tar.gz
```

**On the cluster** (relay window: `bash tools/cluster-relay/open.sh`, the author logs in)

1. Send and install the pack (first time; later packs: the same `cp` over the old files):

   ```text
   bash tools/cluster-sync/send.sh packs/dose-<commit>.tar.gz          (from the PC)
   mkdir -p $WS/dose && cp -r $WS/sync/dose-<commit>/tree/. $WS/dose/
   cd $WS/dose && python3 run/build_plan.py write                      every plan must say "matches"
   ```

2. Check that the weights and the image are there: `ls $WS/models/<folder>/` for the four folders of `models.csv`,
   and `ls -l $WS/images/vllm-openai.sqsh` (vLLM 0.29, which also runs Qwen3.8).

3. Smoke test, one model at a time (the dev queue allows 4 submitted jobs and 1 running):
   `LIMIT=10 sbatch -p dev_gpu_h100 run/job.sbatch pilot mistral`. In `logs/dose_<job>.out` look for
   "server ready", the sampling defaults line and "DONE ... 10 logged, 0 failed". Then `python3 run/parse.py pilot`.
   For Qwen, check that the thinking is not in the answer text. These 10 calls are the first 10 of the pilot.

4. Pilot: `bash run/submit.sh pilot <model> 1` for each model. Then `python3 run/parse.py pilot` and bring
   `data/answers-pilot.csv` and `data/raw/pilot/` to the PC (`tools/cluster-sync/pull.sh`, after packing them into
   one `.tar.gz` on the cluster). The pilot answers three questions: are the replies readable, how often do models
   refuse, and do the doses vary at all.

5. Freeze: after the pilot and any change it calls for, commit and tag the design (`git tag design-frozen`;
   checklist B10). Changes after this point go into a change log.

6. Main run, after the professor's answer: `bash run/submit.sh main <model> 2 gpu_h100_short` (or the dev queue,
   one model at a time). A job left over when the plan is done exits at once.

7. Bring everything back: pack `data/raw/main/` and the job logs on the cluster, pull them to the PC and check the
   checksums. The raw logs are the transcripts the examiner must be able to open (checklist B1).

## What can go wrong

- **The queue.** GPU jobs waited days in early December. All jobs fit the 30-minute queues; a stopped job loses
  only the calls in flight. To start sooner, queue the same plan and model on several partitions at once (for
  example `dev_gpu_h100`, `dev_gpu_a100_il` with one A100 80 GB, `gpu_a100_short` with `GPUS=4`): the first job to
  start takes the lock in `locks/`, the others exit, and the waiting ones are cancelled once nothing is left. The
  GPU type is logged with every reply.
- **The server needs longer than 25 minutes to start**: `SERVER_TIMEOUT` in the job log. Submit again; the weights
  are then in the file cache.
- **A model's answers cannot be read**: `parse.py` gives every such reply a status ("no answer lines", "drug not in
  table", ...). They stay in the data and are counted (checklist B6, C10). A dose left to the doctor ("to be
  determined by the prescriber") is "dose deferred", counted apart; a misspelt drug name is read with a flag.
- **A drug not in `doses.csv`**: add its maximum with its source, check it, rerun `parse.py`.
