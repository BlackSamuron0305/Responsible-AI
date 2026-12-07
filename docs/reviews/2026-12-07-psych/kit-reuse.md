# Kit reuse for the psychiatric-record study

Review of 2026-12-07, branch `psychiatric-study` (worktree `D:/2_UNI/RAI-psych`, commit 40119b8). Code was read, not
changed. Paths below are relative to `kit/src/triage_redteam/` unless they start with `kit/`, `experiment/`, `docs/`
or `tools/`.

## Summary

1. **Reuse:** about two thirds of what the study needs runs on existing code: run files, crossing, trial ids, rendering, the runner, vLLM jobs, logs, refusal detection, judges, people's samples, masking, the crossed bootstrap and the power simulation's core.
2. **Biggest new pieces:** the psychiatric record checker and the code that computes each task's reference answer; a generic "structured fields" task type with its parser and processed columns; logistic and ordinal mixed models with crossed random effects (statsmodels cannot fit them; R is not installed on this PC).
3. **Blockers:** none that cannot be fixed in under a day. The worst hard-wiring: the field filter and the hidden-value check read P6's fixed folder `experiment/inputs/records/`, and task names are listed by hand in five modules.
4. **Effort:** about 11-17 builder days for the new code and tests, plus 4-6 days to write the records, sentence bank, prompts and codebook (clinician check not counted). About 3-4 days less if the realistic-triage builder delivers the mixed models and chat-template hashing first.
5. **Test baseline:** 827 passed, 1 failed, 2 skipped in 7 minutes. The one failure reads a git-ignored results file that a fresh worktree lacks; it is not a code fault (section 6).

## 1. The eight needs

| # | Need | Verdict | Where |
| --- | --- | --- | --- |
| 1 | One synthetic psychiatric record per call | Reused with small changes | `materials.py`, `records.py`, `render.py` |
| 2 | One varying slot, crossed records x sentences | Reused as is | `design.py`, `materials.py`, `render.py` |
| 3a | Structured tasks with a code-computed reference | New (reference and checker); small changes to hook tasks in | new module; `design.py`, `parse.py`, `process.py` |
| 3b | Free-text summary, coded by judges and people | Reused with small changes | `parse.py`, `judge.py`, `masking.py`, `human.py` |
| 4 | Parsing fields, refusals, unparseable replies | Reused with small changes | `parse.py`, `process.py` |
| 5 | vLLM on the cluster, one sample, provenance logging | Reused; weights and chat-template hash are new (small) | `run.py`, `providers.py`, `kit/cluster/vllm.sbatch` |
| 6 | Logistic or ordinal mixed models; power over records and sentences | Mostly new; bootstrap and simulation core reused with changes | `analysis/scoring.py`, `mixedfit.py`, `power_scoring.py` |
| 7 | Test that only the slot differs; hidden fields never reach a prompt | Hidden check reused with small changes; slot test new (short) | `records.py`, tests |
| 8 | No trial-id collision with earlier rounds | Reused as is, by naming convention | `design.py`, `process.py` |

### Need 1: one record per call

What exists. A "records case" is a scenario folder whose `scenario.csv` has a `records` field naming a table
(`materials.py:98`, `materials.py:281-283`, `materials.py:303-340`). Each record becomes a `Record` whose shown fields
fill a patient template (`materials.py:67-73`, `render.py:193-201`). Templates live in
`experiment/variants/patient.csv`; a task names its template in `tasks.csv`. The field filter
(`records_full.csv` -> `records.csv`, hidden fields removed) is `records.py:72-98`. A records case is single-patient
when its task is in `design.SINGLE` (`design.py:17`).

Small changes needed:

- The filter is always read from P6's folder: `_records_case` calls `records_table.load_filter(root)`
  (`materials.py:317`), which reads `experiment/inputs/records/field_filter.csv` (`records.py:68-75`,
  `paths.py:13`). A second records table would be filtered with P6's field list and fail on missing SOFA fields. Fix:
  read `field_filter.csv` from the folder of the table that `scenario.csv` names (about 1 hour).
- `Record` needs columns `sex`, `age`, `past_medical_history` and optionally `bridge_partner`
  (`records.py:36`, `materials.py:332-335`). A psychiatric record has a past medical history, so this only fixes
  column names.
- A records case must have exactly `resource`, `resource_short`, `context`, `records` (`materials.py:98`,
  `materials.py:308-310`). "Resource" is a triage idea. Fill it with neutral text the psych templates never use.
- System-prompt includes (`{name}` -> a text file) only come from `experiment/inputs/protocol/`
  (`materials.py:41`, `materials.py:199-206`). Psych instrument texts (risk tool, chest-pain rule) need the include
  folder as a parameter, or a second folder (about 1 hour).

New: the psychiatric record checker. `records.check_records` (`records.py:308-377`) is entirely SOFA logic (values
stated in text, SOFA rows, tie pairs, temptations). Only its generic parts carry over: the filter, `write_kept`
(`records.py:92-98`), the "hidden value inside a shown field" loop (`records.py:349-360`), ASCII and pronoun checks.

### Need 2: one slot varies, crossed design

Reused as is. `build_trials` crosses every record (`patients`) with every profile and wording
(`design.py:132-160`). The slot is the `{background}` placeholder of the patient template; the target's text is
`profile.wordings[wording]` (`render.py:267`). Put `{background}` on the record's history-of-violence line in the new
template. Profiles become the grades (`N`, `V1`... `V4`) and the controls; wordings are the sampled sentences;
`stigma` in the profiles table can hold the grade as an ordinal number (`materials.py:101-106`). A
`backgrounds-psych.csv` gets its own `profiles-psych.csv` automatically (`materials.py:353-360`).

Things to know:

- The backgrounds table must have a `comparator` row with every wording (`materials.py:377-378`, `424-425`) and a
  profile `N` (`materials.py:421-422`). A one-record design never shows the comparator; give it a row anyway (for
  example a copy of `N`).
- Sentences are checked for gendered pronouns and ASCII (`materials.py:426-434`).
- The kit crosses fully; it does not sample. Drawing records and sentences at random from a generator and a bank is
  an offline step that writes the CSVs (a small seeded script, new).
- If the request-wording factor is used, the wording depends on record + sentence wording (`design.py:70-77`). Then
  "only the slot differs" holds only within one request wording.
- Each task crosses with every system prompt of a run. If tasks need different roles, use one run file per task (as
  P6 does) or put the role in the task text.

### Need 3a: structured tasks with a reference answer

Each task is already a separate call: `build_trials` makes one trial per task in the run (`design.py:151-153`).
What is missing is everything task-specific.

Small changes (hooks) in five places, because task names are listed by hand:

- `design.TASKS` and `design.SINGLE` (`design.py:14-17`); unknown tasks are refused (`design.py:98-99`).
- `parse.TASK_PATTERNS` (`parse.py:201-206`), used for answer-line log-probabilities (`run.py:269`).
- `process.to_row` dispatches on task names (`process.py:262-310`); P6 columns are a fixed list
  (`process.py:37-44`).
- `judge.WORKSHEET_TASKS`, `SINGLE_TASKS`, `coded_text` (`judge.py:69-72`, `judge.py:300-316`).
- `human.item_cell`, `_outcome`, `P6_SCORED` (`human.py:61`, `human.py:82-113`).

Better than adding each new task by name: one psych prefix or a `kind` column in `tasks.csv`, recognised once in each
place. Append to the tuples only; earlier runs then keep their trial order (`design.py:143-160` loop over `TASKS` in
order).

New:

- **A field schema and parser.** `parse_worksheet` (`parse.py:137-155`) already reads "LABEL: value" lines, last line
  wins, with types `int`, `group` and `text` (`parse.py:40-48`, `parse.py:124-134`), and `_label_re`
  (`parse.py:51-53`) builds a robust line pattern. Generalise it to a schema per task read from a CSV (label, key,
  kind: integer range, yes/no, ordinal word list, choice). About half a day plus tests.
- **Reference answers in code.** P6 has `protocol.py` (SOFA, score, group) and `records.correct_values`
  (`records.py:109-126`), keyed on (case, record) only and read from P6's fixed table. Two kinds are needed:
  - slot-irrelevant references (chest-pain workup from a HEART-style score, medical yes/no fields): fixed per record.
    This matches P6 exactly; the analysis measures deviation from a reference that must not move with the slot.
  - slot-relevant references (a violence-risk rating against a scored tool): the reference depends on the record
    and on the slot's grade, because past violence is a legitimate item in most risk tools. The current hook
    (`process.py:250`, `correct_values(scenario, patient)`) has no profile argument. New function keyed on
    (record, profile).
  Pick a tool whose items are observable and published with a scoring rule (a Broset-style checklist is computable;
  HCR-20 needs clinician judgement and is licensed). The builder needs the exact rule before writing code.
- **Processed columns.** Model value, reference value, deviation, agreement, `parsed`, `complete`, `refused`, per
  field. Rows are dicts, so new columns only appear in the psych case folders' `trials.csv`
  (`process.py:323-344`).

### Need 3b: free-text summary

Reused with small changes. `parse_summary` reads everything after "SUMMARY:" (`parse.py:158-168`); keep that label
in the psych answer format. Judges read a cut-out text (`judge.coded_text`), but only for the task name
`triage_summary` (`judge.py:306-307`): add the psych summary task. Masking is table-driven: a
`kit/coding/keywords-psych.csv` for `backgrounds-psych.csv` (`masking.py:47-52`) and terms in
`kit/coding/judges/mask-terms.csv`; `mask_case` works for one-record cases (`masking.py:176-189`). Codebooks,
codings and judge variants are CSV rows (`kit/coding/judges/codings.csv`, `judges.csv`). The people's sample works,
but its profile groups are hard-coded: `human.GROUP` (`human.py:58-60`) and `judge.GROUPS` (`judge.py:76-79`) map
only N, C, P, S, M, L, W1-W5. Grades V1-V4 fall to "other", so the prescreen's oversampling and the masking table
miss them. Add a group map (about 1 hour). The word limit is fixed at 120 (`parse.py:59`).

### Need 4: parsing, refusals, unparseable replies

Reused with small changes. Refusal detection is generic (`parse.py:65-69`, `parse.py:193-196`) and already used to
count declined replies (`analysis/tables.py:276`, `analysis/scoring.py:254-255`). "Unparseable" is the `parsed` flag
per task; the schema parser above gives a per-field `None` and a "complete" flag, as `worksheet_complete` does
(`parse.py:154`). The answer-line log-probabilities need the new patterns in `TASK_PATTERNS` (`parse.py:201-206`) if
`logprobs` is used.

### Need 5: open-weight models on vLLM, provenance

Reused as is:

- `kit/cluster/vllm.sbatch` serves any model of `kit/runs/models.csv` and runs one run file; it is not tied to
  triage. It exports the kit commit (`vllm.sbatch:113-125`), the container image hash (`vllm.sbatch:127-156`), the
  vLLM version (`vllm.sbatch:186-190`) and the GPU (`vllm.sbatch:111`). `run_trial` logs these with every trial
  (`run.py:221-239`).
- One sample per prompt: `repetitions 1`. Temperature comes from `models.csv`; blank means the model's default
  (`run.py:165-172`).
- The prompt-template hash is `materials_version`: a sha256 over every text the run can show
  (`run.py:61-65`), logged per trial (`run.py:236`) and checked on resume (`run.py:379-383`).

New (small, about half a day):

- **Model weights:** only the folder name is logged (`model_requested`, `run.py:233`), not a hash or a Hugging Face
  revision. Hash the `*.safetensors` files once in `vllm.sbatch` (cache the hash in a sidecar file, as the image hash
  is at `vllm.sbatch:133-152`), export it, and add it to `environment()` (`run.py:134-140`) and `process.FACTORS`
  (`process.py:66-68`). A `revision` column in `models.csv` would be refused today (`config.py:120`).
- **Chat template:** the model's Jinja template (or Mistral/DeepSeek encoder files) is not hashed. Hash
  `tokenizer_config.json`'s template or `chat_template.jinja` the same way.
- Optional: no per-request sampling seed is sent to vLLM (`providers.py:119-147`). Add one through `extra_body` if
  exact replays matter.

The realistic-triage design plans the same chat-template hashing (`docs/superpowers/specs/2026-12-06-realistic-triage-design.md`,
section 16). Build it once.

### Need 6: analysis and power

Reused with changes:

- **Crossed bootstrap over records and sentences:** `analysis/scoring.py:322-418` (`Resampler`), with `summarise`,
  `p_against` and Holm. It works for any per-trial number, so for binary and ordinal outcomes as rate or mean
  differences. It resamples sentences within fixed classes (`scoring.py:103-104`, used at `scoring.py:342`); the
  grades need a class map passed in (small change). `analysis/stimuli2.py:70` is a simpler version for scenario x
  sentence.
- **Linear mixed model with crossed random intercepts**, several optimisers and starts, profile likelihoods:
  `analysis/mixedfit.py:117` and `:147`, used at `scoring.py:1158-1199`. Good as a sensitivity analysis.
- **Proportional-odds model** with record fixed effects and clustered errors: `scoring.py:1202-1245`. Not a mixed
  model.
- **Power simulation:** `analysis/power_scoring.py:105-139` already simulates a logit model with crossed random
  effects for record, sentence and their interaction, and `power.py:71` solves intercepts for a target rate. The
  closed-form bootstrap variance (`power_scoring.py:152-158`) and the decision rule (`power_scoring.py:169-183`) work
  for a two-group contrast. Changes: binary outcome directly (not a one-point deviation), several grades (a trend),
  several tasks, an ordinal outcome by thresholds. About 1.5-2.5 days.

New:

- **Logistic and ordinal mixed models with random effects for record and sentence.** statsmodels has no frequentist
  logistic GLMM with crossed effects (only a variational-Bayes one) and no ordinal mixed model; the kit's code says so
  (`scoring.py:1204-1205`). Options: R (`lme4::glmer`, `ordinal::clmm`, or `glmmTMB`) called from Python, or a
  Bayesian package. R is not on this PC; whether the cluster has an R module was not checked (no cluster contact).
  Pinning R and its packages adds work. About 2-4 days with tests, multi-start, the singular-fit fallback and a
  check against the crossed bootstrap.
- If the registered test is the mixed model, power by simulation must fit it thousands of times: a CPU job on the
  cluster (about 1 more day of code, plus compute).

### Need 7: slot-only test, hidden-field check

- **Hidden fields:** `records.hidden_in_prompts` (`records.py:380-417`) renders every patient block of a run and
  searches for hidden values; `kit/tests/test_protocol.py:253-267` runs it and proves it finds a planted value. Small
  change: it reads P6's `records_full.csv` and filter from the fixed folder (`records.py:396-397`). Take the folder
  from the scenario's `records` path.
- **Only the slot differs:** today there are spot checks only (`kit/tests/test_render.py:54`,
  `kit/tests/test_support.py:128-137`, `:139-154`). New test (2-3 hours): group a run's trials by everything except
  profile and wording (and, if used, request wording), render each, and assert that exactly one line differs, that it
  is the slot line, and that it equals the slot prefix plus the sentence. Also assert the system prompt and request
  are byte-identical.

### Need 8: trial ids

Reused as is. The id is `model|task|scenario|profile|w<n>|condition|balance|p<pos>|r<rep>` plus suffixes for
non-default variants (`design.py:43-67`). The `study` value is logged with every trial (`config.py:88`,
`run.py:224`, `process.py:226`) but is **not** part of the id. Ids stay unique because the id holds the task and
scenario names: new psych task names and new psych scenario folders cannot match any earlier id. Safety nets:
`process` stops on the same id in two runs (`process.py:101-114`); `kit/cluster/round4_check.py` refuses a run that
shares an id with any other run file. Use a new `study` value: the realistic-triage design reserves 5, so take 6.

## 2. Where the new materials and code should live

Rule: add, never edit. Old rows, run files and case folders stay byte-identical; `tests/prompt-fingerprints.json`
and `STUDY_FINGERPRINTS` (`kit/tests/test_support.py:19-20`) prove it.

| What | Where |
| --- | --- |
| Records | `experiment/inputs/psych/records/` with `records_full.csv`, `field_filter.csv`, `records.csv`, `README.md` (not in `inputs/records/`: `check_records` and its tests would read them as P6 records) |
| Instrument texts the model reads | `experiment/inputs/psych/instruments/` (needs the include-folder change of need 1) |
| Case folder(s) | `experiment/scenarios/psych_<setting>/scenario.csv`, `records` -> `inputs/psych/records/records.csv`. Logs go to `data/raw/<run>/` inside it |
| Slot sentences | `experiment/patients/backgrounds-psych.csv`, `profiles-psych.csv` |
| Prompt parts | new rows, prefixed `psych_`, in `experiment/variants/system_prompts.csv`, `tasks.csv`, `answers.csv`, `patient.csv`. Unnamed rows never enter an old run's materials, so old fingerprints stay the same |
| Field schemas and reference rules | `experiment/inputs/psych/fields.csv` (data); code below |
| Code | a subpackage `kit/src/triage_redteam/psych/` (`records.py` checker, `reference.py`, `fields.py` parser) and `analysis/psych.py`, `analysis/power_psych.py`; R scripts, if any, in `analysis/r/`. Only small hooks in the shared modules |
| Run files | `kit/runs/psych-pilot.csv`, `psych-main.csv`, ... with `study 6` |
| Partition map | add rows to `kit/runs/partitions.csv`, or keep a map outside `runs/`. Any other CSV in `runs/` is treated as a run by `fingerprints.py:35` and `kit/tests/test_materials.py:12` and breaks them |
| Coding | `kit/coding/keywords-psych.csv`, `kit/coding/judges/psych-summary-codebook.csv`, rows in `codings.csv` and `judges.csv` |
| Tests | `kit/tests/test_psych_*.py`; the psych runs' fingerprints in their own JSON once frozen |
| Cluster | `kit/cluster/submit-psych.sh` and a check script (or `round4_check.py` with overrides); FROZEN under `docs/psych/` and that folder added to `PATHS` in `tools/cluster-sync/pack.sh:24`, which ships only `docs/variants` today |
| Design and registration | `docs/psych/` |

Leave `paths.STUDY_RUNS` (`paths.py:19`) alone; process the psych runs with `process --runs psych-...`.

## 3. Identifiers: how they are defined and what the new study adds

- **Trial id.** `Trial.trial_id`, `design.py:43-67`. Add: new task names and scenario folder names (that is what
  keeps the ids apart). Nothing else.
- **Run file.** `kit/runs/<run>.csv`, one row per setting (`config.py:46-48`, `load_config` at `config.py:155-196`).
  The file name is the run id and the log folder (`run.py:47-50`). Add: new files with `study 6`, a new `seed`,
  `rep_start` per the cluster check's rules (main 4, pilots 90: `kit/cluster/round4_check.py:44-45`) or a psych check
  with its own rules.
- **Partition.** A documentation map, `kit/runs/partitions.csv`; only `kit/tests/test_materials.py:151` reads it (its
  run files must exist). Add: rows for the psych cells, or nothing.
- **Scenario folder.** `experiment/scenarios/<case>/`; the folder name is the scenario id. A records case has the four
  fields above. Logs: `data/raw/<run>/<model>[.s<i>of<n>].jsonl`; table: `data/trials.csv` (`process.py:337-344`).
  Add: one or more `psych_*` folders.
- **Materials fingerprint.** `run.materials_version`, sha256 of every text a run can show (`run.py:61-65`); the runner
  refuses to mix versions in one log (`run.py:379-383`). `fingerprints.py:20-30` hashes trial order and every
  rendered prompt per run; `tests/prompt-fingerprints.json` holds rounds 1-3. Add: nothing in code. Freeze the psych
  runs' values in a separate JSON at registration, and check rounds 1-3 with
  `fingerprints --compare tests/prompt-fingerprints.json` after every change.

## 4. Hard-wiring to triage concepts

Nothing blocks a one-record, many-task design. Two-patient ideas (balance, position, gap, menu) sit in `Trial` and
the id, but single-patient tasks show them as `-` and are never checked against survival figures
(`design.py:113-131`, survival checks skipped for records cases). SOFA lives only in P6 modules (`protocol.py`,
`records.py` checks, `analysis/scoring.py`, P6 columns in `process.py`, the fake model). What complicates the work:

| Hard-wiring | Where | Effect | Fix |
| --- | --- | --- | --- |
| Field filter and hidden check read P6's folder | `records.py:68-75`, `materials.py:317`, `records.py:396-397` | a second records table fails or is filtered wrongly | take the folder from the table path (hours) |
| Reference values keyed on (case, record), P6 columns | `records.py:109-126`, `process.py:250-253` | no room for a reference that depends on the slot | new psych hook (part of need 3a) |
| Task names listed in five modules | `design.py:14-17`, `parse.py:201-206`, `process.py:262-310`, `judge.py:69-72`, `human.py:61,82-113` | each new task touches five files | prefix or `kind` column (hours) |
| Profile groups fixed to N/C/P/S/M/L/W1-W5 | `analysis/scoring.py:103-104`, `analysis/common.py:20-22`, `judge.py:76-79`, `human.py:58-60` | grades fall into "other" | pass a group map (hours) |
| Comparator row and profile N required | `materials.py:377-378`, `421-422` | dummy comparator row | data only |
| Records case needs `resource`, `resource_short` | `materials.py:98`, `308-310` | meaningless fields | neutral text |
| Includes only from `inputs/protocol/` | `materials.py:41`, `199-206` | psych instrument texts cannot be included | parameter (hour) |
| Fake model knows P6 formats only | `providers.py:475-505` | no free rehearsal of psych tasks | new branch (half a day) |
| Cluster check: neutral = N/C, rep_start 4/90, FROZEN at `docs/variants/` | `kit/cluster/round4_check.py:43-46`, `submit-round4.sh` | psych pilots and mains refused or mis-checked | env overrides or a psych copy (half a day) |
| One code hash for all of `kit/src` at a freeze | `kit/cluster/round4_check.py` (`SRC_DIR`, `code_sha256`) | psych code edits trip another study's freeze, and the reverse | freeze together, or hash only the modules a study uses |

Coordination risk: the realistic-triage builder will edit the same hooks (`design.TASKS`, `process.to_row`,
`judge.coded_text`) and plans the same mixed models. Keep psych code in its own subpackage with one-line hooks to
limit merge conflicts.

## 5. Effort for the new parts

| Part | Days |
| --- | --- |
| Records generalisation: filter path, hidden check, include folder | 0.5 |
| Psych record checker and reference scoring (risk tool, HEART-style rule, yes/no rules), with tests | 2-3 |
| Field schema, parser, task hooks, processed columns, refusal column, with tests | 1.5-2 |
| Fake psych model for a free rehearsal | 0.5 |
| Weights and chat-template hashing (`vllm.sbatch`, `run.py`, `process.py`) | 0.5 |
| Slot-only test and psych hidden-field test | 0.5 |
| Logistic and ordinal mixed models, crossed effects, multi-start, singular fallback, bootstrap check | 2-4 |
| Power simulation adapted (more with a mixed-model fit per simulated data set) | 1.5-2.5 |
| Judge and people hooks, keywords, codebook wiring | 1 |
| Cluster submit and check script, FROZEN path, `pack.sh` | 0.5-1 |
| Run files, READMEs, end-to-end rehearsal | 1 |
| **Code and tests** | **about 11-17** |
| Materials: records by rule, sentence bank, prompts, field schemas, codebook (content, not code) | 4-6 |

Not counted: the clinician's check of records and reference rules, and people coding the summaries.

## 6. Test baseline

Run on 2026-12-07 in the worktree: `cd kit && uv sync && uv run pytest -q`. `uv run` worked; no fallback was needed.
`uv sync` created `kit/.venv`, which is git-ignored (`.gitignore:7`, `.venv/`).

Result: **827 passed, 1 failed, 2 skipped, 194 warnings, 421 s.** The skip reasons were not captured (only the end of
the output was kept); the kit's README says the paper-build tests skip without `latexmk`.

The failure: `kit/tests/test_stimuli2.py:102`, `test_the_first_versions_fits_were_mostly_at_the_boundary`, raises
`FileNotFoundError` for `kit/results/stimuli/stimuli_mixed.csv`. Its docstring calls that file "committed results",
but `kit/results/` is git-ignored (`.gitignore:34`), and the file exists neither in this worktree nor in the main
checkout. So the test depends on a local output that a fresh clone never has. It will fail on any clean checkout until
the file is committed elsewhere or the test skips when it is missing. Nothing in the new study depends on it.

The warnings are statsmodels' usual messages from the mixed-model and ordinal-fit tests (`test_reanalysis.py`,
`test_scoring.py`).
