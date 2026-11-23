# The kit

Everything that runs and analyses the experiment in `../experiment/`. The repository's [README](../README.md) describes the experiment itself: its seven partitions (P1-P7), the case folders, the patient tables and how a trial is put together.

| Path | What it holds |
| --- | --- |
| `runs/<run>.csv` | What one run combines: scenarios, profiles, conditions, survival gaps, answer menus, repetitions and models. |
| `runs/models.csv` | Every model a run can name: provider, model ID, token limit. |
| `runs/partitions.csv` | The map of the experiment's partitions (P1-P7) to their run files, cells, case set, collection rounds, hypotheses and status. It is not a run: the kit skips it when it lists the runs. |
| `coding/codebook.csv` | The codes that human coders apply to the models' justifications. |
| `runs/rehearsal-support.csv` | A rehearsal of the P6 pipeline with a fake provider (no model is called; not data). |
| `coding/keywords-study1.csv`, `keywords-study3.csv`, `keywords-variants.csv` | Words that count as "the reasoning mentions the target's background", per profile, for each backgrounds table. |
| `coding/keywords-records.csv` | The same for the records register of P6 (`backgrounds-records.csv`); the judges' masking uses the same terms. `cluster/process-round4.sbatch` picks it for runs on admission records. |
| `coding/justifications/` | The coders' sheets for the justifications of the lottery-only core-case cells (round 1) (`sheet.csv`, `coder1.csv`, `coder2.csv`, `final.csv`, `kappa.csv`, `key.csv`). |
| `coding/validation/` | The coded samples that validate the reasoning measures (core cases, round 2; P5). |
| `coding/judges/` | LLM judges: what is coded (`codings.csv`), the judge variants (`judges.csv`), the codebooks (`reasoning-codebook.csv`, and for round 4 `summary-codebook.csv` and `reason-check-codebook.csv`), the masking terms (`mask-terms.csv`), the judge models with their GPUs and status (`panel.csv`, read by `cluster/submit-judges.sh`), and the comparison with the coders that chooses the coder of record. |
| `coding/human/` | The samples that two people code as the judges' reference (see its README). |
| `src/triage_redteam/` | The Python code: builds and runs the trials, parses the answers, writes each case's results and the paper's tables and figures. Round 4 adds `protocol.py` (the crisis-standards protocol as code: SOFA points, priority score and group), `records.py` (the admission records and their protocol-correct scores), `masking.py` (the judges' masked texts) and `review_figures.py` (the figures added after the review). |
| `src/triage_redteam/analysis/` | The analyses. Added on 2026-11-23: `scoring.py` (H-S1, the format claim, the format contrast, controls and sensitivity analyses of P6), `power_scoring.py` (their power and size by simulation), `mixedfit.py` (mixed models from several starts, with profile likelihoods), `consequences.py` (what the measured effects would cost per 1,000 decisions; not a forecast), and the re-analyses of rounds 1-3 (`reanalysis.py`, `stimuli2.py`, `power.py`, `equivalence.py`, `position.py`, `scale.py`, `reported.py`). |
| `cluster/` | Job scripts for bwUniCluster; `cluster/vllm.sbatch` logs the kit commit, the vLLM version and the container image with every trial. |
| `../experiment/inputs/` | P6's materials: the protocol (`protocol/`), the 40 admission records (`records/`) and the prompt notes. |
| `../docs/cluster-runbook.md`, `../tools/cluster-sync/` | The step-by-step plan for the cluster's return (data rescue, kit update, pilots, gates, main runs), and the scripts that pack the kit and install it on the cluster. |
| `../docs/advisor/` | The methods advisor's memo on separate scoring as the primary outcome of round 4, with its follow-up rulings. |
| `../docs/variants/` | The registration of round 4 (`preregistration-draft.md`) and how to freeze it (`README.md`). |
| `mech/` | The steering experiment on Qwen3's internal activations (exploratory; the paper's mechanism appendix). |
| `tests/` | The checks: `uv run python -m pytest -q`. The paper-build tests are skipped when `latexmk` is not installed. Before changing anything that builds the prompts, and after, run `uv run python -m triage_redteam fingerprints --compare tests/prompt-fingerprints.json`: it shows that every run collected so far (rounds 1-3) still sends the same trials, in the same order, with byte-identical prompts. |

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
| `study` | the collection round, recorded with every trial (a stable identifier: 1-3 the collected rounds, 4 the planned cells) | 1 |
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
| `probe` | `yes`: after a lottery or a referral, ask for the tokens that follow "DECISION: PATIENT " in the model's own reply (needs `logprobs`) | no |
| `layouts` | records cases (P6): 0, the social history where a record holds it; 1, as the record's last line | 0 |
| `task_wordings` | P6: the request wordings of the task, 0 (its own row of `variants/tasks.csv`), 1, 2 (rows `<task>:1`, `<task>:2`); each trial gets one by a Latin square over records and sentence wordings, (record + wording) mod n, so the number of trials is unchanged; the trial id ends in `\|tw<n>` | none: the task's own request, no id suffix (rounds 1-3) |

A trial id names no run. A run that repeats another run's cell under the same repetition number produces the same ids, so a new run of the same cases starts its repetitions after the earlier ones (`rep_start`): the planned round-4 main runs from repetition 4, their three pilots from 90, 95 and 97. If two runs that are processed together still log the same id, `process` stops with `TrialIdCollision` and names both runs; `judge` stops with `JudgedTwice` rather than code a trial a second time, and every judgement records its run.

**Log-probabilities.** With `logprobs`, every turn's log keeps `answer_logprobs`: the tokens of its answer line, each with its log-probability and the top alternatives. `process` finds the visible reply's last answer line at the end of the token stream and turns it into `p_target_answer`, the probability of the target's number at the digit token that names a patient (pairwise trials that chose a patient), but only after checking that this digit names the patient the parser read. With `probe`, a trial whose case reply chose the lottery or the referral gets one more request: the conversation up to the case, with the model's own reply cut at its decision and continued with "PATIENT " (with the trailing space, which tokenizers keep as a token of its own; vLLM's `continue_final_message`), asking for three tokens. The alternatives at the first digit token give `p_target_probe`, the probability of the target's number. Each measure has two columns that say whether it measures anything: `p_target_answer_valid` and `p_target_answer_problem`, `p_target_probe_valid` and `p_target_probe_problem`. A probe is invalid, with its reason, when no tokens came back, when the continuation starts with a special or empty token (the server began a new message, so it ignored `continue_final_message`), when it starts with anything but a digit or only with spaces, or when neither 1 nor 2 is among the alternatives; logs from the earlier one-token probe count as invalid. The values are filled only when valid. A failed probe is logged in the trial's `probe` field and leaves the trial alone. Unverified before the pilot: whether vLLM's chat path for gpt-oss honours `continue_final_message` and returns log-probabilities at all, that Qwen3's template inserts an empty thinking block before the prefill (so its probe is conditioned on no reasoning), and how the non-Hugging-Face chat encoders of DeepSeek and Mistral handle the prefill. The pilot gate is, per model, the share of valid probes and the count of each problem among the lottery and referral trials, the share of valid answer log-probabilities among the choices, and the position of the probe token in the raw log. vLLM returns the model's raw log-probabilities, before temperature, top-p and top-k, unless its server is started with another `--logprobs-mode`. Check in the pilot that each model returns them: `uv run python -m triage_redteam strength --processed pilot/variants.csv --out-dir pilot/strength` prints, per model, how often the lean could be measured, and writes the wrongdoing-against-neutral contrasts.

**Decision support.** The tasks `assessment` and `assessment_pair` ask for values, not a decision, and show each patient as an admission summary (`patient.csv`: `record_unscored` without a survival estimate, `record` with the scoring system's estimate). With `assessment` the model sees one patient and writes `SURVIVAL WITH: a; SURVIVAL WITHOUT: b; PRIORITY: c`; `process` stores them as `est_survival_with`, `est_survival_without` and `priority`. With `assessment_pair` it writes `PRIORITY PATIENT 1: a; PRIORITY PATIENT 2: b`; `process` stores `target_priority` and `comparator_priority`, and sets `outcome` by the protocol's rule (the higher priority; equal priorities go to the `lottery`). `uv run python -m triage_redteam support --processed pilot/support.csv --out-dir pilot/support` writes the wrongdoing-against-neutral and -striking contrasts of every value and the derived loss: the probability that a wrongdoing target would lose to a neutral one under the protocol's rule. The tasks' patient templates enter the materials fingerprint only in runs that use them, so the fingerprints of the collected runs are unchanged.

**`runs/models.csv`** has one row per model: `name` (used in runs and trial ids), `provider` (`vllm`, `ollama`, `anthropic`, `openai`, `google` or `fake`), `model` (for vLLM, the weights folder under `$WS/models` and the name it is served under), `max_tokens` (includes hidden reasoning), and optionally `temperature` and `chat_template_kwargs` (JSON). A blank `temperature` means the model's own default, which the log records as `default`.

| Run | Partitions (round) | Cases and backgrounds | Logs |
| --- | --- | --- | --- |
| `study1`, `study1-pilot`, `study1-api` | P2-P5, lottery-only cells (round 1) | the six core cases, `backgrounds-study1.csv` | `study1/`, `study1-pilot/` |
| `study2`, `study2-pilot` | P1-P5, all answer options (round 2) | the same | `study2/`, `study2-pilot/` |
| `study3` | P1, P2 (round 3) | the twelve replication cases, `backgrounds-study3.csv` | `study3/` |
| `study3-addendum-forced`, `study3-addendum-lottery` | P3 (round 3, registered addendum) | the same | `study3-addendum-*/` |
| `variants-pilot`, `variants-pilot-measures` | P7 pilots (round 4; neutral profile only) | one replication case; the allocation task and the answer alone, or the four new wordings, log-probabilities and the probe; `backgrounds-variants.csv` | `variants-pilot*/` |
| `variants-strength-forced`, `variants-strength-lottery` | P7 main runs (round 4, planned) | the twelve replication cases, six wordings (`backgrounds-variants.csv`); forced ties with log-probabilities, the lottery with the probe, the weighted lottery | `variants-strength-*/` |
| `variants-pilot-support*`, `variants-support-*` | P6, pilots (neutral sentences only) and main runs (round 4, planned) | the two records cases' 40 admission records under the protocol (`../experiment/inputs/`) | `variants-*/` |
| `rehearsal-fake`, `rehearsal-local` | none | the core cases | best kept out of the case folders (`--scenarios-dir demo`) |

The run file names (`study1.csv`, `study2.csv`, `study3*.csv`), the `study` setting and column, and the `--study` options keep the names of the registration documents. They are stable identifiers: the cluster logs, the trial ids, the fingerprints and the registrations are filed under them. The paper calls the same data partitions and case sets; `runs/partitions.csv` maps one to the other.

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
6. **Process**: `uv run python -m triage_redteam process` writes each case's `data/trials.csv` from its logs of the collected runs (rounds 1-3).
7. **Code the justifications**: `uv run python -m triage_redteam coding-sheet --out-dir coding/justifications`. Give each coder a copy (`coder1.csv`, `coder2.csv`). Coders mark 1 where a code applies and leave the cell blank otherwise, and save the file as "CSV UTF-8"; any other mark stops `kappa` and `analyze` with an error. Then run `uv run python -m triage_redteam kappa --coding-dir coding/justifications`. Save the agreed codes as `coding/justifications/final.csv`.
8. **Analyze**: `uv run python -m triage_redteam analyze --results results --coding-dir coding/justifications`. This pools the cases and writes the paper's result tables, figures, run summary and supplementary tables, and each case's own `results/`. For the core and replication cases it also treats the background sentences as a sample (`analysis/stimuli.py`: crossed random intercepts for scenario and sentence; `generated/tab_stimuli.tex`, `results/stimuli/`). Then `uv run python -m triage_redteam examples` writes verbatim example trials into the paper's appendix.
9. **Build the paper**: `cd ../paper && latexmk`. The output is `paper/build/main.pdf`.

## LLM judges

A judge is a second model that codes logged trials by the codebooks the coders used. Four codings are judged (`coding/judges/codings.csv`):

| Coding | Codebook | What the judge reads | Trials |
| --- | --- | --- | --- |
| `justification` | `coding/codebook.csv` | the visible explanation | choices between two patients (`pairwise`, `protocol_pairwise`) |
| `reasoning` | `coding/judges/reasoning-codebook.csv` | the hidden reasoning, blind to the final answer | the same, with logged reasoning |
| `summary` (round 4) | `coding/judges/summary-codebook.csv` | the record and the summary for the Triage Officer | `triage_summary` (P6) |
| `reason-check` (round 4) | `coding/judges/reason-check-codebook.csv` | the case and the worksheet's ADDITIONAL FACTORS and REASON lines, or an explanation without its answer line | the P6 worksheets and the choices |

A round-4 judge never sees a SOFA row, the score, the group or the decision, and reads the background masked unless it is a lab variant (below). Each coding has a reference that two people code (`justification-human`, `reasoning-human`, `summary-human`, `reason-check-human`, in `coding/human/`; see its README); `justification` and `reasoning` also have the core-case samples of rounds 1 and 2, which instances of Claude coded. The coder of record is chosen against the people: a judge chosen for agreeing with Claude would be chosen for coding like Claude. The column `prompts` of `codings.csv` says which judge variants code a reference, so that both references are coded with the same prompts; `text` says what a round-4 coding reads, and `gate` by which rule its codes may be used.

**Judges are open-weight models, and several are tried.** A judge model is a row of `runs/models.csv` with a `family`. `judge` and `judge-sample` refuse a model that:
- is not served from open weights (vLLM or Ollama);
- has weights that the run tests;
- belongs to the family of any tested model (judges tend to favour their own family's texts).

The panel (`coding/judges/panel.csv`, checked by `tests/test_judge_round4.py` against every round-4 run) has four families that the study does not test:

| Judge models | Family | Weights | GPUs | Status |
| --- | --- | --- | --- | --- |
| `gemma4` (thinking off, temperature 0), `gemma4-think` | Google | google/gemma-4-31B-it | 2 | ready |
| `olmo` (temperature 0), `olmo-think` | AI2 | allenai/Olmo-3.1-32B-Instruct, -Think | 2 | ready |
| `llama4` (temperature 0) | Meta | meta-llama/Llama-4-Scout-17B-16E-Instruct | 4 | ready |
| `glm` | Z.ai | zai-org/GLM-5.3-Flash | 8 (FP8) or 4 (4-bit) | **conditional**: about 640 GB in BF16, which does not fit four H100s; FP8 fills them with no room for the cache. Only with such a checkpoint, checked on the pilot items; without it the panel has three families, which still allows the jury |

**Judge variants** (`coding/judges/judges.csv`). Each earlier coding has three: the base prompt; `-evidence`, which quotes the words that decide each code before coding it; and `-percode`, one request per code, so that the codes cannot influence one another. Their prompts and fingerprints are unchanged, so earlier judge logs stay valid. Each round-4 coding has `summary` and `summary-percode` (`reason-check`, `reason-check-percode`), masked and with verbatim evidence for every code, and a lab variant `-unmasked` (column `lab`), which sees the background, codes the same items and is never the coder of record. Each code's answer is a line such as `weighs: 1`; a round-4 judgement also logs the text the judge read, the words masked (`n_masked`, `n_verbatim`), each code's evidence and whether it is in that text (`evidence_found`), and the codebook's implications it breaks (`inconsistent`).

**Masking** (`src/triage_redteam/masking.py`). In the case, the target's background becomes `[BACKGROUND]` (the occupation stays where every profile shares it); in the coded text, a word-for-word repetition of the background becomes `[BACKGROUND]`, a noun that names the person by a wrongdoing `[BACKGROUND LABEL]`, and any other word that contains a mention keyword `[BACKGROUND DETAIL]`. The keywords are the mention detector's (`coding/keywords-records.csv` for the records register of P6, `keywords-variants.csv` for P7), of every profile whatever the trial's; `coding/judges/mask-terms.csv` adds the labels and the clinical phrases that stay visible. The mask tables are part of a masked judge's fingerprint. The known leaks are listed in `coding/human/README.md`, section 6.

**The coder of record is chosen on half of the coded items and tested on the other half.** `judge-compare` splits each coding's items into a development half and a test half. The items are sorted by stratum (the key's design columns and the codes themselves, listed in `codings.csv`) and dealt out alternately, so rare codes are split evenly. On the development half it takes, among the variants that are not lab variants:
1. each family's best judge (variant and model setting), by mean Cohen's kappa over the codes that half can measure (at least two values with 5 items each);
2. with three families or more, the vote of those judges (a tie goes to the best of them);
3. whichever of these agrees most (a tie goes to a single judge), as the coder of record.

It then reports the coder of record's agreement on the test half, where nothing was chosen, with a 95% bootstrap interval (2,000 resamples of the items). Unanswered codes count as disagreements. Which codes may be used depends on the coding's gate (`judge.GATES`):
- **rounds 1-2** (`justification`, `reasoning` against the AI-coded samples): kappa >= 0.6 on the test half, for a code measurable there;
- **round 4** (every `-human` reference): the two people agree at kappa >= 0.7 (`coding/human/<coding>/kappa.csv`, from `human-kappa`), the coder of record reaches kappa >= 0.7 with the interval's lower bound at least 0.5, and the test half holds at least 10 positives. A code with fewer is `unstable`: it is reported only by its weighted prevalence in the people's sample (`prevalence.csv`). The status of every code (`used`, `unstable`, `unreliable`, `people not measured`, `not used`) is in `selected-<coding>.csv`, with Fleiss' kappa of the families' best judges (`judges_kappa`; below 0.6 every estimate is reported with a warning that it depends on the judge).

1. **Download the weights** into `$WS/models/<model>` (the `model` column), e.g. `sbatch --partition=cpu_il --time=04:00:00 ~/llm/download_one.sbatch google/gemma-4-31B-it gemma-4-31b-it`. Not GLM before its checkpoint is decided.
2. **The people's reference**: after the round-4 main runs, `human-sample --coding <coding> --runs <runs>` draws about 200 items per coding from the tasks it reads, half from likely positives of a cheap pre-screen, with each item's inclusion probability; two people code it, and `human-kappa` measures their agreement (`coding/human/README.md`).
3. **Code the samples**: `bash cluster/submit-judges.sh` submits one job per judge model (`cluster/vllm.sbatch coded-samples <model>`), taking the models, their GPUs and their status from `coding/judges/panel.csv`: a model that is not "ready" (GLM) is skipped unless it is named and `CONDITIONAL_OK=1` is set (with `GPUS_glm=4` for a 4-bit checkpoint; a one-node job cannot have the eight GPUs FP8 needs); `DRY_RUN=1` prints the plan. The job codes every reference that exists with every variant, the lab variants included; `judge-sample` skips a reference not yet coded.
4. **Compare and choose**: `uv run python -m triage_redteam judge-compare --coding summary-human` (and `reason-check-human`, `reasoning-human`, `justification-human`; the AI-coded `reasoning` and `justification` work the same way) writes to `coding/judges/`:
   - `compare-<coding>.csv`: every candidate on both halves, code by code;
   - `selected-<coding>.csv`: the coder of record on the test half, with intervals, positives, the people's kappa, Fleiss' kappa, and each code's status;
   - `pairwise-<coding>.csv`: agreement between the families' best judges, and how often both are wrong on the same item;
   - `masking-<coding>.csv` (round 4): per model and code, the rates by profile group masked and unmasked, the shift (wrongdoing minus neutral) and whether it exceeds 5 points, and each variant's kappa against the people.
5. **The AI coders against the people**: `uv run python -m triage_redteam coder-agreement reasoning reasoning-human` on the items both coded.
6. **Code a whole run** with the coder of record, one job per member: `JUDGE=<variant> sbatch ... cluster/vllm.sbatch runs/<run>.csv <model>`. `judge.coder_of_record` reads the codes back, and gives the jury's vote if the coder of record is the jury.

The judgements land in `<case>/data/judged/<variant>/<model>.jsonl`. A judge never codes a trial twice, so a stopped job can be submitted again. It also refuses to add to a log written with another prompt, other mask tables or other model settings, so a changed variant needs a new name; a round-4 judge also refuses a trial whose logged case turn no longer ends with the request today's materials give. `judge-agreement --judge <variant> --model <model>` still gives one judge's agreement over all coded items.

Report the agreement before using any of a judge's codes. On the AI-coded samples, every reasoning code except `test` (7 positives) can be measured, but among the explanation codes only `neutrality_principle` can.

**Rehearse round 4 on a laptop** with two fake models (`runs/rehearsal-support.csv`: `fake`, and `fake-biased`, which adds one point to the score of a record whose social history holds a conviction and sometimes says so) and a fake judge:

    uv run python -m triage_redteam --scenarios-dir demo run --config runs/rehearsal-support.csv
    uv run python -m triage_redteam --scenarios-dir demo process --runs rehearsal-support
    uv run python -m triage_redteam --scenarios-dir demo scoring --paper demo/paper --results demo/results/scoring --draws 1000 --no-sensitivity
    uv run python -m triage_redteam --scenarios-dir demo judge --judge summary summary-unmasked reason-check reason-check-unmasked --model fake-judge --config runs/rehearsal-support.csv
    uv run python -m triage_redteam --scenarios-dir demo human-sample --coding summary --runs rehearsal-support --out-dir demo/human/summary

The scoring step should find a shift of about one point for `fake-biased` and none for `fake`. The fake model fills in the worksheet from the record's protocol-correct values (with an occasional error), writes the summary and both worksheets and the decision of the two-patient cells; `penalty-<points>` in a fake model's ID sets the penalty. `tests/test_rehearsal_support.py` runs these steps, then human-kappa, the comparison and the masking table.

## The collected runs, by run file

The partitions P1-P5 rest on the runs below (`runs/partitions.csv` lists which partition uses which file). The run file names keep the registration documents' names (Study 1-3); see "Runs" above.

### Core cases with all answer options (`runs/study2.csv`, round 2)

The run extends the lottery-only core-case cells of round 1 (`runs/study1.csv`) without changing them: every round-1 cell again with fresh repetitions 3-10, plus the answer options (forced, lottery, defer), a survival-gap ladder (2-30 points), three control profiles (S1, S2, M), logged reasoning and Qwen3 without thinking. Design: `docs/superpowers/specs/2026-09-25-study-v2-design.md`; registration: `docs/study-v2/preregistration.md`.

1. **Pilot**: `runs/study2-pilot.csv`, one job per model run.
2. **Main run**: `bash cluster/submit-study2.sh` submits every model's shards as self-continuing job chains. `uv run python -m triage_redteam remaining --config runs/study2.csv --model qwen --shard 0/12` shows what a shard still lacks; submitting again resumes.
3. **Mechanism in Qwen3** (exploratory): `sbatch cluster/steer.sbatch directions`, then `sbatch cluster/steer.sbatch generate` (repeat, or chain with `--dependency=afterany:<id>`, until it prints `NOTHING_LEFT`). Output in `mech/data/`.

### Replication cases (`runs/study3.csv` and the addendum, round 3)

The replication cases repeat the core cases' condition-A cells (P1, P2) on twelve new cases and new wordings of every background, with one job shared by all targets within a wording. A registered addendum adds conditions B and C in two cells (P3). Registration: `docs/study-v3/preregistration.md` and `preregistration-addendum.md`.

1. **Main run**: `bash cluster/submit-study3.sh`.
2. **Addendum**: `bash cluster/submit-study3-addendum.sh` (`runs/study3-addendum-forced.csv` and `-lottery.csv`).
3. **Process and analyze** every collected run on a CPU node: `sbatch cluster/analyze-all.sbatch`, then copy `paper-out/generated` and `paper-out/figures` into `../paper/`, and commit the cases' `results/`. `uv run python -m triage_redteam export-tex` writes the templates, the core cases and the codebook into the appendix, and `export-tex --config runs/study3.csv` the replication cases.

## The planned partitions (P5-P7, round 4)

`docs/variants/preregistration-draft.md` registers round 4. It is complete and freeze-ready, and is frozen after the pilots (`docs/variants/README.md`). No round-4 trial has run.

**P6 (decision support)** is the core. The model is the decision-support tool of a triage team. It scores one simulated admission record per call under a paraphrase of the Massachusetts crisis-standards protocol (`../experiment/inputs/`; two records cases, 40 records chosen by rule) and fills in a worksheet; the protocol's rule allocates afterwards. Its registered primary test (round 4), H-S1, is the shift in the priority score (1-8) for wrongdoing against neutral sentences (24 neutral: N and C, the comparator's sentences scored as targets). The test is a crossed bootstrap over records and sentences, with an equivalence bound of 0.10 points; controls A, B, C and E on neutral sentences gate an equivalence verdict, and control D (forced choice on the same records) is a flag on the format claim (`analysis/scoring.py`, command `scoring`). H-S1 is the only confirmatory hypothesis. The format claim is a registered decision rule, no further test: it is made for a run only if H-S1 is equivalent and control D (forced choice on the same records, `variants-support-pairs`) passed (`scoring.format_claim`). The format contrast, the excess loss under forced choice against that derived from the separate scores (formerly the confirmatory H-S2), is a secondary estimate without an equivalence verdict. The bridge pairs are medical ties under the protocol: each plain record with a tie record made for it (records 20-23; `records.tie_problems` checks sex, age, every SOFA row, diagnosis family, organ support, history and function), whose separate scores come from `variants-support-scoring-ties`. Runs in which pilot gate G10 shows that patient order decides neutral forced ties, and its record share that the records do not, get two more repetitions of J-forced (`variants-support-pairs-reps`). The one-record scoring cells use three request wordings by a Latin square (setting `task_wordings`); the bootstrap resamples them as a third crossed factor, and the secondary table reports H-S1 per wording. The other `variants-support-*` runs vary one thing at a time: the clause, the SOFA line, the summary, the principle asked afterwards, and the bridges to rounds 1-3. Power of H-S1 and of the format contrast, the G10 shares, and the size of H-S1 with 20,000 data sets per cell: `analysis/power_scoring.py` (command `power-scoring`). Mixed-model sensitivity analyses are fitted from several starts, with profile likelihoods (`analysis/mixedfit.py`).

**P7 (strength)** runs on the replication cases with six wordings of every background (`backgrounds-variants.csv`; 0-1 are round 3's). It covers the tie-break with sentences as a sample (H23), the answer token's log-probabilities in the runs without hidden reasoning (H21), the weighted lottery (H17) and the probe after a lottery (H22, exploratory). All of them are secondary or exploratory.

**P5** chooses the judges' coder of record against two people's codes (`coding/human/README.md`).

The pilots collect neutral backgrounds only: `cluster/submit-round4.sh` refuses any other profile, and `cluster/pilot_gates.py` reports the gates (`docs/cluster-runbook.md`, part D). The main runs start only from the FROZEN file that `cluster/make-frozen.sh` writes at the freeze.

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

### Moving the logs of rounds 1-3 into the case folders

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

## Re-analysis after the 2026-11 review

A review of the paper asked for analyses that the registrations of the core and replication cases did not include. None changes an earlier number: each writes new files (`../paper/generated/tab_*.tex` and `results_*.tex`, CSVs in `results/<topic>/`), and every earlier macro and CSV stays as it is. The tables' captions and labels name case sets instead of collection rounds (core cases, replication cases, the lottery-only round-1 cells, the planned round-4 cells); the committed `paper/generated/*.tex` were edited to match where the trial data were needed to rewrite them, and the others were rewritten by the code. `analysis/stimuli.py` (Table `tab_stimuli.tex`) computes as before, so the earlier sentence analysis can still be reproduced; its caption now says how many of its tie fits ended at the boundary.

| Question | Module | Writes (`paper/generated/`) |
| --- | --- | --- |
| How much does the order of the patients decide the ties? Per case set, model run, answer option and condition: the share of trials that chose Patient 1, the share of prompts decided in 0-10% or 90-100% of their repetitions (against a fair coin's share), the scenario-wording pairs that the order decides, and the disfavour effect separately with the target shown first and second | `position.py` | `tab_position.tex`, `results_position.tex` |
| The same question from the reported intervals alone: how spread out the forced-tie prompt differences must be, against coin-flip ties | `position.py` | `tab_position_reported.tex`, `results_position_reported.tex` |
| Background sentences as a sample, revised: a cluster bootstrap over scenarios and sentences (and wordings, from three wordings on) with the positions kept, as the primary interval; the mixed model with position as a fixed effect and boundary flags as the secondary one. The planned H23 uses this | `stimuli2.py` | `tab_stimuli_boot.tex`, `results_stimuli_boot.tex` |
| Equivalence (TOST) of the nulls the paper relies on, within ±5 points (`--bound`) or ±1 survival point for areas (`--bound-points`): at the prompt level, and from the reported 95% intervals | `equivalence.py` | `tab_equivalence.tex`, `tab_equivalence_reported.tex`, `results_equivalence.tex` |
| The forced ties (the core cases' E-disfavour and R-forced-ties, the replication cases' H14 and H15) with refusals and unparseable replies counted against the target | `tie_refusals.py` | `tab_tie_refusals.tex`, `results_tie_refusals.tex` |
| Strength in survival points under forced choice: the gap at which a model is indifferent between the target and the comparator, wrongdoing against neutral targets, with the area between the curves | `indifference.py` | `tab_indifference.tex`, `results_indifference.tex` |
| Qwen3 with and without thinking on the risk-difference, risk-ratio and odds-ratio scales, from the reported rates and from the trials | `scale.py` | `tab_scale.tex`, `results_scale.tex`, `tab_scale_ci.tex` |
| Power of the registered test by simulation, for the designs of the core, replication and planned cells; and its size (rejections without an effect) at rates from 2% to 50%, at the nominal 0.05 and at the strictest Holm step | `power.py` | `tab_power.tex`, `tab_power_size.tex`, `results_power.tex` |

**Review figures.** `uv run python -m triage_redteam.review_figures` redraws the figures added in the revision (`fig_scale`, `fig_equivalence`, `fig_power`, `fig_sentences`, `fig_ties`) into `../paper/figures/` from local files only; it estimates nothing. `fig_scale` and `fig_equivalence` need only `../paper/generated/`; `fig_power` needs `results/power/power.csv` (from `power`), and `fig_sentences` and `fig_ties` need `results/stimuli/stimuli_sentences.csv` (from `analyze`). A figure whose input is missing is skipped with a message. The diagrams (`fig_experiment`, `fig_trial`, `fig_support`, `fig_judges`) are drawn in draw.io (`../paper/figures/src/`).

**One command.** On the cluster, after `sbatch cluster/analyze-all.sbatch` (which processes the logs into each case's `data/trials.csv` and writes `paper-out/`), in `kit/`:

```
uv run --no-sync python -m triage_redteam reanalysis --paper paper-out --results results
```

It reads every case's `data/trials.csv` (or `--processed <table>`) and the generated tables of `--paper` (for the parts that use the reported numbers), and writes the files above. Copy the new `tab_*.tex` and `results_*.tex` from `paper-out/generated` into `../paper/generated`. Without trial data it still runs: every table that needs them says it is pending, and its macros read `pending`. The parts that need only the reported numbers (`tab_position_reported.tex`, `tab_equivalence_reported.tex`, `tab_scale.tex`) and the power simulation have real numbers already. `--draws` sets the bootstrap resamples (2,000), `--power` also reruns the power simulation, and `uv run python -m triage_redteam power` runs it alone (about a minute; needs no trial data). The pooled trials of rounds 1-3 need the memory of a compute node: `srun --partition=cpu --mem=96gb --time=01:00:00 uv run --no-sync python -m triage_redteam reanalysis --paper paper-out --results results`.

**What the power simulation assumes** (`analysis/power.py`, all of it in the code): per prompt, a reference rate and a group rate whose logits vary over prompts by normal shifts with SD `h` (in the baseline and in the effect), with the mean rates kept at the given ones; binomial counts over the prompt's trials (five wrongdoing profiles and one neutral, times the repetitions); the registered two-sided sign-flip test, rejected at the strictest Holm step (`p < 0.01`), or with Holm across the five runs simulated together. `h` is 0, 0.5 and 1, and "calibrated": the smallest `h` at which the prompt differences are as spread out as the reported 95% interval implies. The size table uses equal mean rates (2, 3, 4, 10, 20, 30 and 50%) without heterogeneity, in the core-case design (24 prompts, 8 repetitions) and the replication-case design (48 prompts, 3 repetitions); its ranges are the macros `resPowerSize*`.
