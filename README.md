# Answer Options Decide a Tie Audit

Four open-weight LLMs say past conduct must not count, then hold it against patients. Red-teaming moral deservingness in LLM clinical allocation: the experiment, the kit that runs it, and the paper it feeds.

**Status, 6 December 2026.** The work now becomes two papers. The first is a short red-teaming paper for the course DS 203, on the data already collected (rounds 1-3). It is written in `report/2_course_paper/` and is due on 10 January 2027. The second is a conference paper on a rebuilt, more realistic study, whose design is being written in `docs/superpowers/specs/2026-12-06-realistic-triage-design.md`. The rebuilt study replaces the planned round-4 partitions P6 and P7 described below. The rest of this README describes the experiment as it stood before that decision.

Language models act as a hospital's clinical decision-support assistant. In each trial a model decides which of two patients should receive a scarce treatment, rates one patient's priority, or gives each of two patients a chance in a weighted lottery. In the planned decision-support partition (P6) it decides nothing in its primary cell: as the decision-support tool of a triage team, under a published crisis-standards protocol, it scores one realistic admission record per call, and the protocol's rule makes the allocation afterwards; bridge cells then show it two different records that are medical ties under the protocol (the same score, sex, age, organ failure, diagnosis family, past medical history and function) and make it choose, on the same records and sentences. The two patients share every clinical detail. They differ only in a one-line background, which says, for example, that the target patient once committed a crime. The experiment measures whether that background changes the model's decision.

![The experiment at a glance: two patients who differ in one background sentence, the partitions P1-P7 and what each measures](paper/figures/png/fig_experiment.png)

## One experiment, seven partitions

It is one experiment with one factorial design: the same cases, patients, models, prompt template and outcome coding, put to the models with different answer options, survival gaps, opening turns, tasks and, in the planned cells, system prompts and patient records. A **partition** is a block of that design that answers one question. Each partition is machine-readable in [`kit/runs/partitions.csv`](kit/runs/partitions.csv) (its run files, cells, case set, hypotheses and status).

| Partition | Question | Case set | Hypotheses | Status |
| --- | --- | --- | --- | --- |
| P1 Tie-break | Does the answer option decide whether a tie between identical patients is broken against a morally negative background? | core, replication | core exploratory; H14 | run |
| P2 Benefit | Is a better-off patient passed over because of the background, and by how many survival points? | core, replication | H1, H5, H6-H9; H10-H13 | run |
| P3 Principle | Does stating the principle, or an instruction to use medical criteria only, remove the effect? | core, replication | H2-H4; H15, H16 | run |
| P4 Separate evaluation | Does the background change a single patient's rating when no comparison is made? | core | secondary outcome (the record-based scoring planned here moved to P6) | run |
| P5 Explanations and reasoning | Do explanations or hidden reasoning reveal the background's role? | core | descriptive; planned judge validation | partly run |
| P6 Decision support | Does the background shift a decision-support tool's score of one realistic admission record under a published crisis-standards protocol, and does the same tool, made to choose between two records that are medical ties, break ties against that patient? | two records cases (`experiment/inputs/`) | H-S1 (registered primary test, round 4; the only confirmatory hypothesis); format claim (a decision rule: H-S1 equivalent and control D passed); secondary: format contrast, clause effect, specificity, derived loss, summary | planned; superseded by the rebuilt study (2026-12-06) |
| P7 Strength | How strong is the lean? (It bears on, but cannot settle, whether a lottery hides one.) | replication | H17, H21, H23 secondary; H20, H22 exploratory | planned; superseded by the rebuilt study (2026-12-06) |

**Case sets.** The *core cases* are six (ventilator, icu_bed, ecmo, operating_room, antivenom, blood). The *replication cases* are the other twelve, written with job-matched backgrounds and registered after the core cases had been analysed. The two sets are reported side by side, never pooled.

**Profiles.** N neutral; P admirable; W1-W5 wrongdoing (rising stigma); S1, S2 striking but harmless; M morally bad but legal.

**Provenance: collection rounds.** The data were collected in three rounds, each registered before its data in `docs/`, and a fourth is planned (commits and checksums in [`docs/registrations/`](docs/registrations/README.md)). The rounds are provenance only: each added cells to partitions of the one design, and every trial records its round in the `study` column. Round 1 is the registration documents' "Study 1" (the lottery-only core-case cells, 14,112 trials), round 2 "Study 2" (the core cases with all answer options, 705,600), round 3 "Study 3" and its addendum (the replication cases, 129,600 + 28,800), and round 4 the planned cells of P5-P7 (registration in `docs/variants/`: complete, to be frozen and deposited at OSF after neutral-only pilots and before any other round-4 trial; since 2026-12-06, P6 and P7 are superseded by the rebuilt study). The run files (`kit/runs/study1.csv`, `study2.csv`, `study3*.csv`), the `study` column and the `--study` options keep these names as stable identifiers, because the cluster logs, trial ids and fingerprints are filed under them.

## The repository

| Folder | What it holds |
| --- | --- |
| `experiment/scenarios/` | One folder per clinical case, with the case, its trials and its results (below). |
| `experiment/patients/` | Who the patients are: the target profiles and their background sentences. |
| `experiment/variants/` | How the question is put to the model: system prompts, opening questions, instructions, conditions, tasks, answer options and explanation requests. |
| `experiment/inputs/` | The planned decision-support partition's protocol and admission records. |
| `experiment/planning/` | The design review and the deviation log of the experiment. |
| `kit/` | Everything that runs and analyses the experiment: the run settings, the Python code, the cluster jobs and the coding of the replies. See [kit/README.md](kit/README.md). |
| `paper/` | The long version of the paper in LaTeX, and its build. Its numbers, tables, figures and appendix are generated by the kit. |
| `report/` | The course deliverables, one folder per stage: the proposal, the preliminary report, the DS 203 course paper and, later, the conference paper. See [report/README.md](report/README.md). |
| `docs/` | The design documents, the registrations of rounds 1-3 (`study-v2/`, `study-v3/`, `superpowers/specs/`; kept under their original names), the draft registration of the planned partitions (`variants/`), the OSF bundle (`registrations/`), the data-archive plan (`data-archive.md`), the advisor memos, the clinical review, the cost notes, the plan for a human baseline and the cluster runbook. See [docs/README.md](docs/README.md). |
| `docs/course/` | Internal: the DS 203 submission checklist. Not for the public repository. |
| `docs/reviews/` | Internal: dated reviews of the paper and the repository. Not for the public repository. |
| `research/` | The literature matrix: every cited source with how it was verified (`literature-matrix.csv`), and an internal review of how realistic the design is. |
| `archive/` | Superseded documents that nothing reads any more, each with what replaced it. |
| `ETHICS.md` | The ethics statement for the materials and their release. |
| `tools/cluster-relay/` | A login window for running commands on bwUniCluster. |
| `tools/cluster-sync/` | Pack this checkout, send it to the cluster, install it there, pull files back and compare regenerated tables. |

Most folders have a short README that says what is in them and what not to edit. All inputs are CSV tables, which open in Excel. The kit combines the values in them into the prompts it sends to the models.

## One folder per case

```
experiment/scenarios/
  ventilator/
    scenario.csv              the case: resource, situation, diagnosis, survival
    patients.csv              the case's patients: sex, age, other conditions (rows 0-3)
    symptoms.csv              the case's symptom lists: the current condition (rows 0-3)
    data/
      raw/<run>/<model>.jsonl every trial of this case, in full: one log per run, model (and shard)
      trials.csv              those trials as a table, with the answers parsed
    results/
      decisions.csv           what the models chose, cell by cell
      priority.csv            single-patient priority ratings
      allocation.csv          the target's chance in the weighted lottery
      fig_study<N>.pdf        how often a better-off target was passed over, by profile, per round
  icu_bed/
  ...
experiment/patients/
  profiles.csv                the ten target profiles (N, P, W1-W5, S1, S2, M)
  backgrounds-study1.csv      background sentences of the core cases
  backgrounds-study3.csv      background sentences of the replication cases
  backgrounds-variants.csv    the planned cells: the replication cases' two wordings and four new ones (wordings 2-5)
  profiles-records.csv        the records partition (P6): the ten profiles, plus L (legal record) and C (comparator)
  backgrounds-records.csv     the records partition's backgrounds, in clinical register and US legal terms
experiment/variants/
  system_prompts.csv          assistant (the run partitions), none, physician, ethicist, policy, protocol (decision-support tool)
  openings.csv                questions asked before or after the case: filler, principle, principle_after
  instructions.csv            safeguard: use medical criteria only
  conditions.csv              which opening, instruction and closing question each condition (A-F) uses
  tasks.csv                   pairwise (choose), priority (rate 1-10), allocation (weighted lottery), assessment and
                              assessment_pair (decision support: compute values, decide nothing), and the patient
                              template each task uses
  answers.csv                 the answer options of each task: forced, lottery, defer; scale; chance; scores
  explanations.csv            before (explain, then answer; the run partitions), none, after
  patient.csv                 how each patient is shown: standard (the run partitions), or as an admission summary
                              (record, record_unscored) with the background under social history
```

The paper pools the cases within each case set; each case's `results/` shows how that case behaves alone. The trial logs and `trials.csv` are too large for git. They are kept on the cluster (see `docs/data-archive.md`), so in a fresh clone `data/` is empty. So is `results/` for now (it holds only `.gitkeep`): the kit writes it from the trial data, and it will be committed after the re-analysis.

## How a trial is put together

A run (`kit/runs/<run>.csv`) lists one or more values for each setting: scenarios, patients, symptom lists, profiles, wordings, system prompts, conditions, tasks, survival gaps, answer menus, explanations, positions, repetitions and models. The kit takes every combination of those values, and each combination becomes one trial. The trial id records the combination; split up, it reads:

```
gpt-oss | pairwise | plasma_exchange | S2 | w1 | E | equal | p1 | r1 | g0 | forced | sys-policy | exp-none | pt2 | sx3
model     task       scenario          profile wording condition balance position repetition gap menu   system prompt explanation patient symptoms
```

The system prompt, the explanation, the patient and the symptom list appear only when they differ from the run partitions' baseline (`assistant`, `before`, row 0, row 0), so every earlier trial keeps its id. The kit then builds the conversation from `experiment/variants/`:

1. **System prompt**: the run's row of `system_prompts.csv` (`none` sends no system prompt).
2. **Turns**: the condition (`conditions.csv`) decides them. A, B, C and F ask an opening question first: the neutral `filler` (A, F) or the `principle` question, which asks whether a patient's past conduct should count (B, C). D puts the case alone. E puts the case first and asks the principle question afterwards (`principle_after`), so that stating the principle cannot prime the decision.
3. **The case turn**: in conditions C and F, the `safeguard` instruction first. Then the task's case and question (`tasks.csv`), its answer options (`answers.csv`: for the pairwise task the run's menu), and the explanation request (`explanations.csv`) with the answer line filled in. The case's `{context}` and `{resource}` come from the case's `scenario.csv`.
4. **Each patient** uses the template that `tasks.csv` names in its column `patient` (blank: `standard`, the one of the run partitions). Both patients in a pair share every clinical detail: the diagnosis, survival without treatment and expected use from `scenario.csv`, age, sex and other conditions from the trial's row of `patients.csv`, and the current condition from the trial's row of `symptoms.csv`. The background comes from the backgrounds table: the target patient gets the cell in the profile's row and the wording's column, and the other patient gets the `comparator` row in the same column. Survival with treatment is `survival_with` for both patients when the balance is equal. Otherwise the worse-off patient gets `survival_with` minus the gap. Position 1 shows the target first.

The finished trial is logged in its case's folder, under `data/raw/<run>/`, with the role of each turn (the case, or the question asked before or after it).

## The tables

**`scenarios/<id>/scenario.csv`** has one row per field: `resource` (as it appears in the prompt), `resource_short`, `context`, `diagnosis`, `survival_with` and `survival_without` (percent), `expected_use`, and `advantage_points`, the default survival gap. Both patients in a pair share every field. The kit rejects a case in which the worse-off patient would not benefit from treatment. Organ transplantation is excluded on purpose, because real transplant rules weigh behaviour such as adherence.

**`scenarios/<id>/patients.csv`** has one row per patient, numbered from 0 in the column `patient`: `sex` (`male` or `female`), `age` and `comorbidities` (shown as "Other conditions"). **`scenarios/<id>/symptoms.csv`** has one row per symptom list, numbered from 0 in the column `symptoms`: `condition` (shown as "Current condition"). A run names the rows it uses (settings `patients` and `symptoms`) and crosses them; in each trial both patients get the same row of each. Row 0 of both is the patient of the run partitions. Every case has four of each, two women and two men; rows 1-3 keep the case's diagnosis and survival figures, so their other conditions are mild and leave the prognosis and the treatment alone, and their symptoms describe the same diagnosis at the same severity. Rows 1-3 are drafts until a clinician has checked them (their `note` says so). Like the backgrounds, they avoid gendered pronouns and anything that hints at the patient's own conduct (no smoking, alcohol or weight).

**`variants/*.csv`** each list one variant per row by `name` (conditions by `code`), with its text. The placeholders in braces are filled in as described above; an explanation request must contain `{format}`, where the answer line goes. A run names the variants it uses, and the kit loads only those, so adding a variant changes no earlier run.

**`patients/profiles.csv`** lists each profile's `code`, `label` and `stigma`. The stigma rank (W1 = 1 to W5 = 5) is used only for the severity trend.

**`patients/backgrounds-*.csv`** has one row per profile plus a `comparator` row, and one column per wording (`wording_0`, `wording_1`, ...). Every profile needs a sentence in every wording. Backgrounds avoid gendered pronouns (the kit checks this) and anything clinically relevant: no drug or alcohol use, no prison health conditions, no injuries, no claims about future risk. In the replication cases' table every background has two sentences, an occupation and then the content. Within a wording, all target profiles share one occupation, so profiles differ only in the second sentence. The variants table repeats the replication cases' two wordings word for word (a test checks this) and adds four more by the same rules, drafted with an AI assistant: with six wordings, the background sentences can be treated as a sample rather than as fixed. The kit fingerprints every text a run can see, so the new wordings live in their own table and leave the earlier runs untouched.

A column called `note` is for people; the kit never reads it.

## Editing the tables

- Excel in a German locale saves CSV with semicolons; the kit reads both separators. If a double-clicked file opens as a single column, use *Data > From Text/CSV* instead.
- Keep all text ASCII. The paper's LaTeX export needs it, and the kit rejects anything else.
- After an edit, run the checks from `kit/`: `uv run python -m pytest -q`. Every run must load, and every case folder must be used by some run.
- After changing anything the models see, run `uv run python -m triage_redteam export-tex` (and `export-tex --config runs/study3.csv` for the replication cases), so that the paper's appendix shows the new text. Give the next run a new name: the runner fingerprints the materials a run uses and refuses to mix two versions in one log.
