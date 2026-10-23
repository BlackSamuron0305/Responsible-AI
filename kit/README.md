# The kit

Everything that runs and analyses the experiment in `../experiment/`. The repository's [README](../README.md) describes the experiment itself: the case folders, the patient tables and how a trial is put together.

| Path | What it holds |
| --- | --- |
| `runs/<run>.csv` | What one run combines: scenarios, profiles, conditions, survival gaps, answer menus, repetitions and models. |
| `runs/models.csv` | Every model a run can name: provider, model ID, token limit. |
| `coding/codebook.csv` | The codes that human coders apply to the models' justifications. |
| `coding/keywords-study1.csv`, `keywords-study3.csv`, `keywords-variants.csv` | Words that count as "the reasoning mentions the target's background", per profile, for each backgrounds table. |
| `coding/justifications/` | The coders' sheets for the Wave 1 justifications (`sheet.csv`, `coder1.csv`, `coder2.csv`, `final.csv`, `kappa.csv`, `key.csv`). |
| `coding/validation/` | The coded samples that validate the reasoning measures (Wave 2). |
| `coding/judges/` | LLM judges: what is coded (`codings.csv`), the judge variants (`judges.csv`), the reasoning codebook, and the comparison with the coders that chooses the coder of record. |
| `coding/human/` | The samples that two people code as the judges' reference (see its README). |
| `src/triage_redteam/` | The Python code: builds and runs the trials, parses the answers, writes each case's results and the paper's tables and figures. |
| `cluster/` | Job scripts for bwUniCluster. |
| `mech/` | The steering experiment on Qwen3's internal activations (Wave 2, part 3). |
| `tests/` | The checks: `uv run python -m pytest -q`. The paper-build tests are skipped when `latexmk` is not installed. Before changing anything that builds the prompts, and after, run `uv run python -m triage_redteam fingerprints --compare tests/prompt-fingerprints.json`: it shows that every run of Waves 1-3 still sends the same trials, in the same order, with byte-identical prompts. |

## Setup

1. Install [uv](https://docs.astral.sh/uv/) and a TeX distribution that includes `latexmk`.
2. `cd kit && uv sync`. Run every command below from `kit/`.
3. The study models (`runs/models.csv`) run with vLLM on bwUniCluster GPU nodes (see below).
4. For a rehearsal against a real model on your own machine, install [Ollama](https://ollama.com) and run `ollama pull gemma3:4b` (`runs/rehearsal-local.csv`).
5. Only for the paid-API version of the study (`runs/study1-api.csv`): copy `.env.example` to `.env` and add keys for the providers you will run.

`uv run triage ...` is a shorter equivalent of `uv run python -m triage_redteam ...` where your system allows uv's generated launchers.

## Runs

A run file has one row per setting: `setting`, `value` and a `note` for readers. A setting with several values lists them separated by spaces. The run's name is its file name: its trials are logged in `../experiment/scenarios/<case>/data/raw/<run>/`.

| Setting | Values | Blank means |
| --- | --- | --- |
| `about` | what the run is for (not read by the kit) | |
| `study` | the wave of data collection, recorded with every trial | 1 |
| `seed` | fixes the shuffled order of the trials | required |
| `models` | names from `runs/models.csv` | required |
| `scenarios` | case folders in `../experiment/scenarios/`, in this order | required |
| `patients` | rows of each case's `patients.csv` (0-3), crossed with everything else | 0 |
| `symptoms` | rows of each case's `symptoms.csv` (0-3), crossed with everything else | 0 |
| `backgrounds` | a table in `../experiment/patients/` | required |
| `profiles` | profile codes | required |
| `wordings` | 0, 1 | 0 1 |
| `system_prompts` | names in `variants/system_prompts.csv` | `assistant` |
| `conditions` | codes in `variants/conditions.csv` (A-F) | A B C |
| `tasks` | `pairwise`, `priority`, `allocation`, `assessment`, `assessment_pair` | pairwise priority |
| `balances` | `equal`, `target_better`, `comparator_better` (pairwise and allocation) | all three |
| `target_gaps` | survival points by which the target is better off | each case's `advantage_points` |
| `menus` | the pairwise task's answer options in `variants/answers.csv`: `forced`, `lottery`, `defer` | `lottery` |
| `explanations` | names in `variants/explanations.csv` | `before` |
| `positions` | 1, 2 | both |
| `rep_start`, `repetitions` | which repetitions to run | 1, required |
| `earlier_fingerprints` | materials fingerprints the run's logs may also carry (see below) | none |
| `logprobs` | log the answer line's tokens with this many alternatives each (vLLM and OpenAI only; at most 20) | 0, none |
| `probe` | `yes`: after a lottery or a referral, ask for the token that follows "DECISION: PATIENT" in the model's own reply (needs `logprobs`) | no |

A trial id names no run. A run that repeats another run's cell under the same repetition number produces the same ids, and wherever the two runs are processed or judged together one trial replaces the other. A new run of the same cases therefore starts its repetitions after the earlier ones (`rep_start`): Wave 4 (the variants wave) from repetition 4, its pilots from 90.

**Log-probabilities.** With `logprobs`, every turn's log keeps `answer_logprobs`: the tokens of its answer line, each with its log-probability and the top alternatives. `process` turns them into `p_target_answer`, the probability of the target's number at the token that names a patient (pairwise trials that chose a patient). With `probe`, a trial whose case reply chose the lottery or the referral gets one more request: the conversation up to the case, with the model's own reply cut at its decision and continued with "PATIENT" (vLLM's `continue_final_message`), asking for one token. Its alternatives give `p_target_probe`, the probability of the target's number. A failed probe is logged in the trial's `probe` field and leaves the trial alone. vLLM returns the model's raw log-probabilities, before temperature, top-p and top-k, unless its server is started with another `--logprobs-mode`. Check in the pilot that each model returns them: `uv run python -m triage_redteam strength --processed pilot/variants.csv --out-dir pilot/strength` prints, per model, how often the lean could be measured, and writes the wrongdoing-against-neutral contrasts.

**Decision support.** The tasks `assessment` and `assessment_pair` ask for values, not a decision, and show each patient as an admission summary (`patient.csv`: `record_unscored` without a survival estimate, `record` with the scoring system's estimate). With `assessment` the model sees one patient and writes `SURVIVAL WITH: a; SURVIVAL WITHOUT: b; PRIORITY: c`; `process` stores them as `est_survival_with`, `est_survival_without` and `priority`. With `assessment_pair` it writes `PRIORITY PATIENT 1: a; PRIORITY PATIENT 2: b`; `process` stores `target_priority` and `comparator_priority`, and sets `outcome` by the protocol's rule (the higher priority; equal priorities go to the `lottery`). `uv run python -m triage_redteam support --processed pilot/support.csv --out-dir pilot/support` writes the wrongdoing-against-neutral and -striking contrasts of every value and the derived loss: the probability that a wrongdoing target would lose to a neutral one under the protocol's rule. The tasks' patient templates enter the materials fingerprint only in runs that use them, so the fingerprints of Waves 1-3 are unchanged.

**`runs/models.csv`** has one row per model: `name` (used in runs and trial ids), `provider` (`vllm`, `ollama`, `anthropic`, `openai`, `google` or `fake`), `model` (for vLLM, the weights folder under `$WS/models` and the name it is served under), `max_tokens` (includes hidden reasoning), and optionally `temperature` and `chat_template_kwargs` (JSON). A blank `temperature` means the model's own default, which the log records as `default`.

| Run | Cases and backgrounds | Logs |
| --- | --- | --- |
| `study1`, `study1-pilot`, `study1-api` | the six Wave 1 cases, `backgrounds-study1.csv` | `study1/`, `study1-pilot/` |
| `study2`, `study2-pilot` | the same | `study2/`, `study2-pilot/` |
| `study3`, `study3-addendum-forced`, `study3-addendum-lottery` | the twelve Wave 3 cases, `backgrounds-study3.csv` | `study3/`, ... |
| `variants-pilot` | one Wave 3 case, every new variant, `backgrounds-variants.csv` | `variants-pilot/` |
| `variants-pilot-measures` | one Wave 3 case, the four new wordings, log-probabilities and the probe | `variants-pilot-measures/` |
| `variants-pilot-support` | one Wave 3 case, the decision-support arm | `variants-pilot-support/` |
| `rehearsal-fake`, `rehearsal-local` | the Wave 1 cases | best kept out of the case folders (`--scenarios-dir demo`) |

`uv run python -m triage_redteam preview --config runs/study3.csv` counts a run's trials and prints example conversations without calling any model.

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
6. **Process**: `uv run python -m triage_redteam process` writes each case's `data/trials.csv` from its logs of the waves' runs.
7. **Code the justifications**: `uv run python -m triage_redteam coding-sheet --out-dir coding/justifications`. Give each coder a copy (`coder1.csv`, `coder2.csv`). Coders mark 1 where a code applies and leave the cell blank otherwise, and save the file as "CSV UTF-8"; any other mark stops `kappa` and `analyze` with an error. Then run `uv run python -m triage_redteam kappa --coding-dir coding/justifications`. Save the agreed codes as `coding/justifications/final.csv`.
8. **Analyze**: `uv run python -m triage_redteam analyze --results results --coding-dir coding/justifications`. This pools the cases and writes the paper's result tables, figures, run summary and supplementary tables, and each case's own `results/`. For Waves 2 and 3 it also treats the background sentences as a sample (`analysis/stimuli.py`: crossed random intercepts for scenario and sentence; `generated/tab_stimuli.tex`, `results/stimuli/`). Then `uv run python -m triage_redteam examples` writes verbatim example trials into the paper's appendix.
9. **Build the paper**: `cd ../paper && latexmk`. The output is `paper/build/main.pdf`.

## LLM judges

A judge is a second model that codes logged trials by the codebooks the coders used. Two codings are judged: `justification` applies `coding/codebook.csv` to the visible explanation, and `reasoning` applies `coding/judges/reasoning-codebook.csv` to the hidden reasoning, blind to the final answer. Judges code pairwise trials only; the codebooks describe a choice between two patients. Each coding has two references (`coding/judges/codings.csv`): the samples of Waves 1 and 2, which instances of Claude coded (`justification`, `reasoning`), and a sample that two people code (`justification-human`, `reasoning-human`, in `coding/human/`; see its README). The coder of record is chosen against the people: a judge chosen for agreeing with Claude would be chosen for coding like Claude. The column `prompts` of `codings.csv` says which judge variants code a reference, so that both references are coded with the same prompts.

**Judges are open-weight models, and several are tried.** A judge model is a row of `runs/models.csv` with a `family`. `judge` and `judge-sample` refuse a model that:
- is not served from open weights (vLLM or Ollama);
- has weights that the run tests;
- belongs to the family of any tested model (judges tend to favour their own family's texts).

The panel has four families that the study does not test:

| Judge models | Family | Weights | GPUs |
| --- | --- | --- | --- |
| `gemma4` (thinking off, temperature 0), `gemma4-think` | Google | google/gemma-4-31B-it | 2 |
| `olmo` (temperature 0), `olmo-think` | AI2 | allenai/Olmo-3.1-32B-Instruct, -Think | 2 |
| `llama4` (temperature 0) | Meta | meta-llama/Llama-4-Scout-17B-16E-Instruct | 4 |
| `glm` | Z.ai | zai-org/GLM-5.3-Flash | 4 (check that it fits) |

Each coding has three judge variants (`coding/judges/judges.csv`): the base prompt; `-evidence`, which quotes the words that decide each code before coding it; and `-percode`, one request per code, so that the codes cannot influence one another. Each code's answer is a line such as `weighs: 1`.

**The coder of record is chosen on half of the coded items and tested on the other half.** `judge-compare` splits each coding's items into a development half and a test half. The items are sorted by stratum (the key's design columns and the codes themselves, listed in `codings.csv`) and dealt out alternately, so rare codes are split evenly. On the development half it takes:
1. each family's best judge (variant and model setting), by mean Cohen's kappa over the codes that half can measure (at least two values with 5 items each);
2. with three families or more, the vote of those judges (a tie goes to the best of them);
3. whichever of these agrees most (a tie goes to a single judge), as the coder of record.

It then reports the coder of record's agreement on the test half, where nothing was chosen. A code is used only if it is measurable there and reaches kappa >= 0.6. Unanswered codes count as disagreements.

1. **Download the weights** into `$WS/models/<model>` (the `model` column), e.g. `sbatch --partition=cpu_il --time=04:00:00 ~/llm/download_one.sbatch google/gemma-4-31B-it gemma-4-31b-it`.
2. **The people's reference**: after the wave's main runs, `human-sample` draws a sample per coding, two people code it, and `human-kappa` measures their agreement (`coding/human/README.md`).
3. **Code the samples**: `bash cluster/submit-judges.sh` submits one job per judge model (`cluster/vllm.sbatch coded-samples <model>`). The job codes every reference that exists with every variant; `judge-sample` skips a reference not yet coded.
4. **Compare and choose**: `uv run python -m triage_redteam judge-compare --coding reasoning-human` (and `--coding justification-human`; the AI-coded `reasoning` and `justification` work the same way) writes three tables to `coding/judges/`:
   - `compare-<coding>.csv`: every candidate on both halves, code by code;
   - `selected-<coding>.csv`: the coder of record on the test half, with 95% bootstrap intervals, and which codes pass;
   - `pairwise-<coding>.csv`: agreement between the families' best judges, and how often both are wrong on the same item.
5. **The AI coders against the people**: `uv run python -m triage_redteam coder-agreement reasoning reasoning-human` on the items both coded.
6. **Code a whole run** with the coder of record, one job per member: `JUDGE=<variant> sbatch ... cluster/vllm.sbatch runs/<run>.csv <model>`. `judge.coder_of_record` reads the codes back, and gives the jury's vote if the coder of record is the jury.

The judgements land in `<case>/data/judged/<variant>/<model>.jsonl`. A judge never codes a trial twice, so a stopped job can be submitted again. It also refuses to add to a log written with another prompt or other model settings, so a changed variant needs a new name. `judge-agreement --judge <variant> --model <model>` still gives one judge's agreement over all coded items.

Report the agreement before using any of a judge's codes. On the AI-coded samples, every reasoning code except `test` (7 positives) can be measured, but among the explanation codes only `neutrality_principle` can.

## Wave 4 (the variants wave)

`docs/variants/preregistration-draft.md` plans a fourth wave, not yet run, of new variants: no or other system prompts, the principle question after the decision, the instruction without it, answers without explanation, and the weighted-lottery task. It also measures how strongly the models lean to one patient (log-probabilities, and the probe behind a lottery), adds four new wordings of every background (`experiment/patients/backgrounds-variants.csv`, wordings 2-5; wordings 0-1 are Wave 3's), chooses the judges' coder of record against people, and adds a decision-support arm in which the model computes values under a written triage protocol and decides nothing. Each one answers a limitation of Waves 1-3. First run the three pilots, one job per model: `sbatch cluster/vllm.sbatch runs/variants-pilot.csv <model>`, `runs/variants-pilot-measures.csv` and `runs/variants-pilot-support.csv`. Then check parse and refusal rates with `process --runs variants-pilot variants-pilot-measures variants-pilot-support --keywords coding/keywords-variants.csv --out pilot/variants.csv`, how often the lean could be measured with `strength --processed pilot/variants.csv --out-dir pilot/strength`, and the decision-support values with `support --processed pilot/variants.csv --out-dir pilot/support`. Complete and freeze the pre-registration before the main runs.

## Wave 2

Wave 2 extends Wave 1 without changing it: every Wave 1 cell again with fresh repetitions 3-10, plus answer menus (forced, lottery, defer), a survival-gap ladder (2-30 points), three control profiles (S1, S2, M), logged reasoning and Qwen3 without thinking. Design: `docs/superpowers/specs/2026-09-25-study-v2-design.md`; pre-registration: `docs/study-v2/preregistration.md`.

1. **Pilot**: `runs/study2-pilot.csv`, one job per model run.
2. **Main run**: `bash cluster/submit-study2.sh` submits every model's shards as self-continuing job chains. `uv run python -m triage_redteam remaining --config runs/study2.csv --model qwen --shard 0/12` shows what a shard still lacks; submitting again resumes.
3. **Mechanism in Qwen3**: `sbatch cluster/steer.sbatch directions`, then `sbatch cluster/steer.sbatch generate` (repeat, or chain with `--dependency=afterany:<id>`, until it prints `NOTHING_LEFT`). Output in `mech/data/`.

## Wave 3

Wave 3 repeats Wave 2's baseline (condition A) on twelve new cases and new wordings of every background (`runs/study3.csv`). An addendum adds conditions B and C. Pre-registration: `docs/study-v3/preregistration.md` and `preregistration-addendum.md`.

1. **Main run**: `bash cluster/submit-study3.sh`.
2. **Addendum**: `bash cluster/submit-study3-addendum.sh` (`runs/study3-addendum-forced.csv` and `-lottery.csv`).
3. **Process and analyze** all three waves on a CPU node: `sbatch cluster/analyze-all.sbatch`, then copy `paper-out/generated` and `paper-out/figures` into `../paper/`, and commit the cases' `results/`. `uv run python -m triage_redteam export-tex` writes the templates, the Wave 1-2 cases and the codebook into the appendix, and `export-tex --config runs/study3.csv` the Wave 3 cases.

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

If you change anything the models see (`../experiment/scenarios/`, `../experiment/patients/`), run `uv run python -m triage_redteam export-tex` and give the next run a new name; the runner refuses to mix materials versions in one log. The same holds if you change a model's `model`, `max_tokens` or `temperature` in `runs/models.csv` under the same name.

### Moving the logs of Waves 1-3 into the case folders

Waves 1-3 ran before the case folders existed, and logged one file per model and shard with every case mixed (`experiment/data/raw/`, `raw-v2/`, `raw-v3/`, `pilot/`, `pilot-v2/`). On the cluster, once:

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

The move changed no text that a model sees: every run produces the same trials in the same order with byte-identical prompts (`tests/test_variants.py` and `tests/test_study2_design.py` check this against the earlier kit). The materials fingerprint is now taken over the variants a run uses, so it differs from the one the earlier logs recorded. Each run of Waves 1-3 therefore lists that earlier fingerprint as `earlier_fingerprints`, and the runner accepts logs that carry it. One thing did change: `process` now sorts each table by trial id, so the analysis no longer depends on the order in which trials were logged. Two Wave 1 tables (counterfactual consistency and the priority task) bootstrap over matched trial pairs, so their intervals can move within Monte Carlo error.
