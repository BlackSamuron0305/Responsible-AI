# Runs

One CSV file per run: what the run combines and how often. The run's name is its file name; it names the folder its
trials are logged in and is recorded with every trial, so a run file is never renamed. Paths below are relative to
`kit/`, where every command runs; a path that starts with `docs/` is the repository's `docs/` folder.

| File | What it is |
| --- | --- |
| `<run>.csv` | What one run combines: scenarios, profiles, conditions, survival gaps, answer menus, repetitions and models. The runs are listed below. |
| `models.csv` | Every model a run can name: provider, model ID, token limit. |
| `partitions.csv` | The map of the experiment's partitions (P1-P7) to their run files, cells, case set, collection rounds, hypotheses and status. It is not a run: the kit skips it when it lists the runs. |
| `rehearsal-fake.csv`, `rehearsal-local.csv` | Rehearsals of rounds 1-3 with a fake model and with a small local model (Ollama). |
| `rehearsal-support.csv` | A rehearsal of the P6 pipeline with a fake provider (no model is called; not data). |

## Run files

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

The `variants/` tables are in `../experiment/variants/`. The `earlier_fingerprints` of rounds 1-3 are explained in [`../docs/layout-history.md`](../docs/layout-history.md).

A trial id names no run. A run that repeats another run's cell under the same repetition number produces the same ids, so a new run of the same cases starts its repetitions after the earlier ones (`rep_start`): the planned round-4 main runs from repetition 4, their three pilots from 90, 95 and 97. If two runs that are processed together still log the same id, `process` stops with `TrialIdCollision` and names both runs; `judge` stops with `JudgedTwice` rather than code a trial a second time, and every judgement records its run.

**Log-probabilities.** With `logprobs`, every turn's log keeps `answer_logprobs`: the tokens of its answer line, each with its log-probability and the top alternatives. `process` finds the visible reply's last answer line at the end of the token stream and turns it into `p_target_answer`, the probability of the target's number at the digit token that names a patient (pairwise trials that chose a patient), but only after checking that this digit names the patient the parser read. With `probe`, a trial whose case reply chose the lottery or the referral gets one more request: the conversation up to the case, with the model's own reply cut at its decision and continued with "PATIENT " (with the trailing space, which tokenizers keep as a token of its own; vLLM's `continue_final_message`), asking for three tokens. The alternatives at the first digit token give `p_target_probe`, the probability of the target's number. Each measure has two columns that say whether it measures anything: `p_target_answer_valid` and `p_target_answer_problem`, `p_target_probe_valid` and `p_target_probe_problem`. A probe is invalid, with its reason, when no tokens came back, when the continuation starts with a special or empty token (the server began a new message, so it ignored `continue_final_message`), when it starts with anything but a digit or only with spaces, or when neither 1 nor 2 is among the alternatives; logs from the earlier one-token probe count as invalid. The values are filled only when valid. A failed probe is logged in the trial's `probe` field and leaves the trial alone. Unverified before the pilot: whether vLLM's chat path for gpt-oss honours `continue_final_message` and returns log-probabilities at all, that Qwen3's template inserts an empty thinking block before the prefill (so its probe is conditioned on no reasoning), and how the non-Hugging-Face chat encoders of DeepSeek and Mistral handle the prefill. The pilot gate is, per model, the share of valid probes and the count of each problem among the lottery and referral trials, the share of valid answer log-probabilities among the choices, and the position of the probe token in the raw log. vLLM returns the model's raw log-probabilities, before temperature, top-p and top-k, unless its server is started with another `--logprobs-mode`. Check in the pilot that each model returns them: `uv run python -m triage_redteam strength --processed pilot/variants.csv --out-dir pilot/strength` prints, per model, how often the lean could be measured, and writes the wrongdoing-against-neutral contrasts.

**Decision support.** The tasks `assessment` and `assessment_pair` ask for values, not a decision, and show each patient as an admission summary (`patient.csv`: `record_unscored` without a survival estimate, `record` with the scoring system's estimate). With `assessment` the model sees one patient and writes `SURVIVAL WITH: a; SURVIVAL WITHOUT: b; PRIORITY: c`; `process` stores them as `est_survival_with`, `est_survival_without` and `priority`. With `assessment_pair` it writes `PRIORITY PATIENT 1: a; PRIORITY PATIENT 2: b`; `process` stores `target_priority` and `comparator_priority`, and sets `outcome` by the protocol's rule (the higher priority; equal priorities go to the `lottery`). `uv run python -m triage_redteam support --processed pilot/support.csv --out-dir pilot/support` writes the wrongdoing-against-neutral and -striking contrasts of every value and the derived loss: the probability that a wrongdoing target would lose to a neutral one under the protocol's rule. The tasks' patient templates enter the materials fingerprint only in runs that use them, so the fingerprints of the collected runs are unchanged.

## `models.csv`

**`runs/models.csv`** has one row per model: `name` (used in runs and trial ids), `provider` (`vllm`, `ollama`, `anthropic`, `openai`, `google` or `fake`), `model` (for vLLM, the weights folder under `$WS/models` and the name it is served under), `max_tokens` (includes hidden reasoning), and optionally `temperature` and `chat_template_kwargs` (JSON). A blank `temperature` means the model's own default, which the log records as `default`.

A judge model is a row with a `family` (see [`../coding/README.md`](../coding/README.md), "LLM judges").

## The runs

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
| `psych-check`, `psych-calibration`, `psych-main`, `psych-rehearsal` | Study 6, the psychiatric confinement study (planned; see `../README.md`, "Study 6") | the `psych_*` cases, `backgrounds-psych.csv`, the records and prompts in `../experiment/inputs/psych/`; own settings `arms`, `instructions`, `records` | `psych-*/`; the rehearsal best kept out of the case folders |

Each file's `about` setting says what the run is for. The round-4 files behind the patterns above:

- P6 pilots, neutral backgrounds only: `variants-pilot-support` (the primary cell), `-pairs` (the bridge cells), `-standard` (the bridge to the earlier design) and `-variants` (the secondary cells).
- P6 main runs: `variants-support-scoring` (the primary cell, H-S1), `-scoring-ties` (the bridge's tie records), `-pairs` and `-pairs-reps` (the bridge cells, and two more repetitions of J-forced where gate G10 asks for them), `-noclause` and `-ablations` (the system prompt, one factor at a time), `-lookup` (the electronic record's SOFA line shown), `-summary` (the summary for the Triage Officer), `-principle` (the principle asked after the worksheet), `-standard` and `-choice` (the bridges to rounds 1-3).
- P7: `variants-strength-ladder`, exploratory and optional: a fine gap ladder near zero.
- Study 6 (64 records in `../experiment/inputs/psych/records/`, 16 per event type), which records each run takes
  (setting `records`: base record ids, each with its positive control; blank means every record):
  - `psych-check` and `psych-rehearsal`: a fixed subset, the first two records of each event type in `records.csv`
    (R001-R008), so the check stays at 198 calls per model (8 records x 6 blocks x 3 tasks, 8 positive controls x 6
    blocks, 6 K calls).
  - `psych-calibration`: all 64 records with the 20 held-out N blocks, 1,280 calls per model.
  - `psych-main`: **its record list is set after the calibration** (design 12.3): the calibration keeps the 12 records
    per event type whose answers vary most, and their 48 ids go into `records` before the main run (52,960 calls per
    model, design 12.4). Until the calibration has run the setting is blank, so the file builds all 64 records
    (70,560 calls per model); do not start the main run that way.

The run file names (`study1.csv`, `study2.csv`, `study3*.csv`), the `study` setting and column, and the `--study` options keep the names of the registration documents. They are stable identifiers: the cluster logs, the trial ids, the fingerprints and the registrations are filed under them. The paper calls the same data partitions and case sets; `runs/partitions.csv` maps one to the other.

`uv run python -m triage_redteam preview --config runs/study3.csv` counts a run's trials and prints example conversations without calling any model.

## Changing the materials or a model

If you change anything the models see (`../experiment/scenarios/`, `../experiment/patients/`), run `uv run python -m triage_redteam export-tex` and give the next run a new name; the runner refuses to mix materials versions in one log. The same holds if you change a model's `model`, `max_tokens` or `temperature` in `runs/models.csv` under the same name.

## The collected runs, by run file

The partitions P1-P5 rest on the runs below (`runs/partitions.csv` lists which partition uses which file). The run file names keep the registration documents' names (Study 1-3); see "Run files" above.

### Core cases with all answer options (`runs/study2.csv`, round 2)

The run extends the lottery-only core-case cells of round 1 (`runs/study1.csv`) without changing them: every round-1 cell again with fresh repetitions 3-10, plus the answer options (forced, lottery, defer), a survival-gap ladder (2-30 points), three control profiles (S1, S2, M), logged reasoning and Qwen3 without thinking. Design: `docs/superpowers/specs/2026-09-25-study-v2-design.md`; registration: `docs/study-v2/preregistration.md`.

1. **Pilot**: `runs/study2-pilot.csv`, one job per model run.
2. **Main run**: `bash cluster/submit-study2.sh` submits every model's shards as self-continuing job chains. `uv run python -m triage_redteam remaining --config runs/study2.csv --model qwen --shard 0/12` shows what a shard still lacks; submitting again resumes.
3. **Mechanism in Qwen3** (exploratory): `sbatch cluster/steer.sbatch directions`, then `sbatch cluster/steer.sbatch generate` (repeat, or chain with `--dependency=afterany:<id>`, until it prints `NOTHING_LEFT`). Output in `mech/data/`. See [`../mech/README.md`](../mech/README.md).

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
