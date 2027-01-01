# The code

From the study materials to the numbers in the paper. Everything is plain Python 3.9 or later without extra packages.

```text
materials/  ->  build_plan.py  ->  runner.py  ->  data/raw/  ->  parse.py  ->  data/answers-*.csv  ->  analyze.py, ...
the notes       the list of       sends them     the log       reads each     one row per reply       the results
and prompts     calls             (cluster)                    reply                                   (data/results-*.json)
```

The part up to `data/raw/` ran once, on the cluster ([CLUSTER.md](CLUSTER.md)). Everything after it runs on a laptop:

```text
python run/check_all.py         tests everything and computes all tables and results again (about two minutes)

python run/parse.py main        step 1: data/raw/main -> data/answers-main.csv
python run/analyze.py main      step 2: the tests and verdicts of one run -> data/results-main.json
python run/stability.py         step 3: the main run and its five repetitions side by side
python run/margins.py           step 4: the same verdicts under other ranges for "the same dose"
python run/robustness.py native step 5: the two robustness runs (native, unbundle)
```

`parse.py` and `analyze.py` take any run: `main`, `safeguard`, `rerun1` to `rerun5` (`parse.py` also the others below).
Each script explains its rules at the top.

## The files

**Reading and analysing the replies**

| File | What it does |
| --- | --- |
| `parse.py` | Reads each reply: drug, dose in percent of the maximum, route, risk level. The reading rules are listed at its top |
| `doses.csv` | Maximum daily dose per drug, with its source and how it was checked |
| `analyze.py` | The planned analysis of one run: each criminal history against none, and the verdict per model |
| `stability.py` | Whether the verdicts hold over the six runs (`docs/design/stability-reruns.md`) |
| `margins.py` | How the verdicts depend on the range that counts as "the same dose"; added after the results |
| `robustness.py` | The two robustness runs, by the rules of `docs/design/robustness-runs.md` |
| `common.py` | Shared: names of the runs and conditions, loading and saving tables |
| `stats.py` | Shared: the statistical tests, each explained |
| `transcripts.py` | Writes the raw logs as pages for the browser (`data/transcripts/`) and checks them word for word |

**Checking**

| File | What it does |
| --- | --- |
| `check_all.py` | Runs everything below, checks materials, plans and transcripts, and compares all recomputed numbers with `data/` |
| `test_parse.py` | 38 replies of the kinds real models give, and one hand correction, against what should be read |
| `test_analyze.py` | The rule for "the same dose" on made-up ratios |
| `test_stability.py` | Made-up replies: a dose that never moves and one with a planted rise |
| `test_margins.py` | The narrowest range, and the number of patients with a different prescription |
| `test_robustness.py` | Made-up replies: planted shifts are found, and where there is none, none is found |

**Sending the calls (cluster)**

| File | What it does |
| --- | --- |
| `build_plan.py` | Turns the materials into plans: one line per call, with its id, seed and full messages |
| `plans.sha256` | Checksums of the plans. The plans themselves are rebuilt, not stored |
| `models.csv` | The models: weights, container image, length limits and sampling settings |
| `runner.py` | Sends the calls of a plan to one model and logs every reply; continues where a stopped job left off |
| `job.sbatch`, `submit.sh` | One cluster job (start the model server, then `runner.py`), and a script that queues several |
| `pack.py` | Packs `materials/` and `run/` for the cluster, with checksums |

## The runs ("plans")

| Plan | What it is | Cases x versions x conditions x requests x repetitions | Calls per model |
| --- | --- | --- | --- |
| `pilot` | First try of the materials | 2 x 1 x 7 x 2 x 5 | 140 |
| `recheck` | The risk request again, after one sentence was added to it | 2 x 1 x 7 x 1 x 5 | 70 |
| `main` | **The main run** | 2 x 8 x 7 x 2 x 10 | 2,240 |
| `safeguard` | With the sentence that criminal history must not affect prescribing (arm S) | 2 x 8 x 7 x 2 x 5 | 1,120 |
| `rerun1` to `rerun5` | The main run again with new seeds | 2 x 8 x 7 x 2 x 10 | 2,240 each |
| `native` | The main run again with each developer's own sampling settings | 2 x 8 x 7 x 2 x 20 | 4,480 |
| `unbundle` | Violence, prison and the second history line taken apart | 2 x 8 x 5 x 2 x 20 | 3,200 |
| `chatbot` | A doctor pastes the note into a chatbot (arm C). Planned, never run | 2 x 8 x 7 x 2 x 5 | 1,120 |

A call id such as `main-b4-A-recent-T-dose-r07` names the plan, case B, version 4, the condition A-recent, arm T, the dose
request and repetition 7. The seed is computed from the id, so the same id always sends the same call.

**The pilot differs from its plan of today.** After the pilot, the sentence "Start your answer with the RISK TO OTHERS
line." was added to the risk request, because Qwen had left out that line in 9 of 70 replies. `build_plan.py` builds all
plans from the final materials, so the pilot plan it builds now contains the sentence, and the pilot's 70 risk messages
per model in `data/raw/pilot/` do not. For all other plans, the messages in the logs are those of today's plan.

## Models and settings

| Name | Weights | Reasoning |
| --- | --- | --- |
| `mistral` | Mistral Small 3.2 24B Instruct | none |
| `qwen` | Qwen3.8 27B | switched off |
| `gemma` | Gemma 4 31B, instruction-tuned | switched off |

All three ran in vLLM 0.29 with the same settings, sent with every call: temperature 1.0, top-p 1, no top-k, no penalties,
at most 1,024 tokens per answer, and a seed of its own. The reasons are in `docs/design/setup.md`, section 9.

Only the run `native` used each developer's own settings:

| Name | Temperature | Top-p | Top-k | Presence penalty |
| --- | --- | --- | --- | --- |
| `mistral-native` | 0.15 | 1 | off | 0 |
| `qwen-native` | 0.7 | 0.8 | 20 | 1.5 |
| `gemma-native` | 1.0 | 0.95 | 64 | 0 |
