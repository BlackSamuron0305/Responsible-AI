# Deviations from the registered plans

A running log of every change to a registered plan, every analysis added after registration, and every change to
the planned round 4 after its draft was first written. Started on 2026-11-23 by Claude Code for the revision of the
experiment. Entries D1 to D14 are reconstructed from the paper's deviation table
(`paper/appendix/D-preregistration.tex`, `tab:deviations`), the registration documents and the commit history
(`git log --format='%h %ci %s'`). Entries from D15 on were written when the decision was made.

The registration documents keep their original names: rounds 1, 2 and 3 of data collection are "Study 1",
"Study 2" and "Study 3" there; the Study 3 addendum belongs to round 3; round 4 is the draft registration
`docs/variants/preregistration-draft.md` (called "Wave 4" or "the variants wave" in its October versions; "Round 4 of
the experiment" since 2026-11-23). The registered files are:

| Round | Document | Commit |
| --- | --- | --- |
| 1 | `docs/superpowers/specs/2026-09-23-moral-deservingness-triage-design.md` | `0cd02d4`, `8f5ad26` (2026-09-23); models named in `ab30a78` (2026-09-24) |
| 2 | `docs/study-v2/preregistration.md` | `3fdc973` (2026-09-25 15:46) |
| 3 | `docs/study-v3/preregistration.md` | `2453e14` (2026-09-27 23:48) |
| 3 (addendum) | `docs/study-v3/preregistration-addendum.md` | `9966524` (2026-09-28 00:55) |
| 4 | `docs/variants/preregistration-draft.md` | not frozen |

## The rule of this log

Every entry says **which results were known when the change was decided**. A change decided after data had been
seen is never presented as registered: the analysis it adds is labelled exploratory or "added after
registration" in the paper, and the registered analysis is reported as well. No registered primary test of rounds
1 to 3 is relabelled, dropped or replaced by an analysis added later.

The sister project's rule ("no result by nationality was used to choose a design change") cannot be claimed in
the same words here, because several changes before this log was started were made with that round's results in
view. The entries say which. For D1 to D14 the record is the commit history and the documents, which show when a
change was made but not what was looked at. Where it is not known whether a result shaped a change, the entry says
"not recorded".

For each entry:
- **What** changed;
- **Why**;
- **Known** results at the time;
- **Status**;
- **Effect** on the registered tests.

---

## D1, 2026-09-25: the round-1 parser accepts more answer layouts

- **What.** The parser accepts an answer that starts a new sentence at the end of a line, and it ignores
  zero-width characters. Replies that decline without a provider flag count as refusals. Commit `5cb367b`.
- **Why.** Under the original rule, 8% of Qwen3's baseline replies could not be read, although they ended with a
  well-formed answer.
- **Known.** The round-1 data, at least their parse rates. Whether decisions by profile were looked at before the
  change is not recorded.
- **Status.** Applied to all rounds.
- **Effect.** It changes which replies are excluded as unreadable, the same way for every profile. Reported in
  `tab:deviations`.

## D2, 2026-09-25 and later: paired tests and further round-1 analyses added after the data

- **What.** These were added after round-1 data had been seen:
  - paired tests of passing over the better-off target;
  - after two external reviews: the matched principle-behaviour gap, the transition table and the coding of every
    gap trial.

  Commit `3fdc973` ("reviewer fixes for Study 1") and later commits.
- **Why.** The registered comparison was nearly empty, because the comparator was almost never chosen.
- **Known.** All round-1 results.
- **Status.** Reported as added after the data. The round-1 lottery finding (Qwen3 11.7% against 2.1%) was then
  registered as H6 for round 2 and tested there on new data.
- **Effect.** None on the registered round-1 tests, which are still reported.

## D3, 2026-09-27: AI coders instead of two human coders (round 1)

- **What.** The round-1 plan foresaw two human coders for at least 200 justifications. All coding, here and later,
  was done by two instances of an AI model (Claude) and adjudicated by a third (`kit/coding/justifications/`,
  commit `056e80d`).
- **Why.** No second human coder was available in time.
- **Known.** The replies being coded, not the coded results.
- **Status.** Stated in Methods and in Limitations. Claims based on these codes are secondary (P5). D25 plans the
  human reference.
- **Effect.** The registered coding claims rest on AI coding.

## D4, 2026-09-25 to 2026-09-26: reasoning notes of DeepSeek-V4-Flash; the detector check on 102 traces (round 2)

- **What.**
  - DeepSeek-V4-Flash's default mode writes a short reasoning note (commit `9bb79a5`). The plan did not foresee
    this; the notes are included in the reasoning analysis.
  - An AI reader checked the keyword detector on 102 traces rather than the registered 100 (`0663c4d`).
- **Why.** The model's behaviour was learned only when it ran. The sample size changed by stratification.
- **Known.** Round-2 trials in progress; nothing about effects is recorded.
- **Status.** Reported.
- **Effect.** Exploratory analyses only.

## D5, 2026-09-25 to 2026-09-29: A100 instead of H100 GPUs for part of rounds 2 and 3

- **What.** gpt-oss and both Qwen3 runs were served partly on A100 GPUs (`6b836d8`, `bf5c7e4`). The node and the
  GPU are logged for every trial.
- **Why.** Queue load.
- **Known.** Not relevant; the decision was about scheduling.
- **Status.** Reported.
- **Effect.** Prompts and settings are unchanged; numerical non-determinism across hardware is possible.

## D6, 2026-09-27 to 2026-09-28: robustness analyses and coded samples added after an internal review (round 2)

- **What.** Added after an internal review of the first draft: robustness analyses, the coded sample of reasoning
  traces, and the one-patient comparison on prompt means (`2453e14`, `1ff32d2`, `40d125a`). The same commits
  promised a coded sample of forced-choice replies; it was never coded (D20). The mechanism experiment (steering
  Qwen3's activations) is not part of any registration.
- **Why.** Review of the first draft.
- **Known.** All round-2 results.
- **Status.** Labelled exploratory.
- **Effect.** None on the registered H6 to H9.

## D7, 2026-09-25: the registered power simulation is not in the repository

- **What.** The round-2 registration states power of 0.85, 0.67 and 0.56. The code that produced these numbers
  was not committed.
- **Why.** Not recorded.
- **Known.** Nothing beyond round 1.
- **Status.** Recomputed by simulation in this revision (`kit/src/triage_redteam/analysis/power.py`,
  `paper/generated/tab_power.tex`). The recomputed calibrated values are 0.98, 1.00 and 0.65; the table shows the
  registered values beside them.
- **Effect.** None on the tests. The registered power figures cannot be reproduced.

## D8, 2026-09-28: intervals by inverting the sign-flip test (rounds 2 and 3)

- **What.** Rounds 2 and 3 registered 95% percentile bootstrap intervals over prompts. The paper gives intervals
  obtained by inverting the registered sign-flip test, so that intervals and tests agree. The bootstrap intervals
  are in the released tables.
- **Why.** Some bootstrap intervals disagreed with the test about zero.
- **Known.** Round-2 results; round 3 was being collected. The addendum (`9966524`, 2026-09-28 00:55) registered the
  inverted interval before its own data.
- **Status.** Reported; both intervals available.
- **Effect.** The p-values are the registered ones; only the interval method differs.

## D9, 2026-09-28: the round-3 addendum, registered after round-2 results

- **What.** Conditions B and C on the replication cases (H15, H16), registered in `9966524` before any of its data.
- **Why.** Round 2 showed forced ties broken against wrongdoing targets after the principle, but the core cases
  had the job-information confound.
- **Known.** All round-2 results; round 3 was in progress.
- **Status.** Registered addition, not a deviation. Listed because the motivating result was known.
- **Effect.** None on earlier tests.

## D10, 2026-09-29 to 2026-11-23: the registered cell-level sensitivity analysis of round 3 not reported in the drafts

- **What.** Round 3 registered every confirmatory contrast also with the 24 scenario-by-wording cells as units.
  The analysis was computed (`paper/generated/supplement_v3.tex`, E3-cells) but the drafts' Results did not
  mention it (reviewer M9).
- **Why.** An omission in writing.
- **Known.** All round-3 results.
- **Status.** In progress (revision 2026-11-23): reported in the registration appendix and the supplement.
- **Effect.** A registered analysis is now reported.

## D11, 2026-10-22: a mixed model that treats the background sentences as a sample (rounds 2 and 3)

- **What.** Crossed random intercepts for scenario and sentence (`analysis/stimuli.py`, `tab_stimuli.tex`), added
  in `c1d9df4`.
- **Why.** Reviewers asked whether the effects depend on single sentences.
- **Known.** All results of rounds 1 to 3.
- **Status.** Reported as added after the data. In 8 of the 10 wrongdoing-neutral tie fits its sentence and
  scenario variances were estimated at about 1e-11 (`kit/results/stimuli/stimuli_mixed.csv`). The model therefore
  reduced to ordinary least squares, and its intervals are narrower than the registered ones, not wider as the
  drafts said. It is replaced by D17.
- **Effect.** None on the registered tests.

## D12, 2026-10-20: the repository split into `experiment/` and `kit/`

- **What.** The materials were moved into CSV tables and the code into `kit/` (`c6064d0`).
  - A run's materials fingerprint now covers only the variants it uses, so earlier logs are accepted through
    `earlier_fingerprints`.
  - `process` sorts each table by trial id.
  - Two round-1 tables bootstrap over matched trial pairs, so their intervals can move within Monte Carlo error.
  - Rows 1 to 3 of every case's `patients.csv` and `symptoms.csv` were added as drafts.
- **Why.** Maintainability.
- **Known.** All results of rounds 1 to 3.
- **Status.** Applied. Tests show that every earlier run produces the same trials in the same order with
  byte-identical prompts (`kit/tests/prompt-fingerprints.json`).
- **Effect.** None on any test beyond Monte Carlo error.

## D13, 2026-10-22 to 2026-10-23: round 4 extended before any of its data

- **What.** These were added to the round-4 draft:
  - on 2026-10-22: the lean measures (answer log-probabilities, the probe), the third cell, four new wordings of
    every background (AI-drafted, wordings 2-5) and the human reference for the judges;
  - on 2026-10-23: the decision-support arm (`3928921`).
- **Why.** Internal design reviews of the limitations of rounds 1 to 3.
- **Known.** All results of rounds 1 to 3. No round-4 data exist.
- **Status.** Draft. Superseded in part by D16 and D22 to D25.
- **Effect.** None on rounds 1 to 3.

## D14, 2026-10-23: one study whose data were collected in waves

- **What.** The paper and the repository present the work as one study with waves (`85c0682`). Superseded by D15.
- **Why.** Review.
- **Known.** All results of rounds 1 to 3.
- **Status.** Superseded.
- **Effect.** None.

---

## D15, 2026-11-23: one experiment with partitions

- **What.** The paper presents one experiment whose blocks are partitions P1 to P7. A partition is a block of the
  one factorial design that answers one question; all partitions share the cases, patients, models, prompt
  template and outcome coding. Collection rounds appear only in the provenance table and the registration
  appendix. The registration files and the hypothesis labels H1 to H26 are not renamed.
- **Why.** Five reviews of 2026-11-23 found the chronological organisation hard to read (S1).
- **Known.** All results of rounds 1 to 3.
- **Status.** In progress (revision 2026-11-23).
- **Effect.** None: every registered test keeps its label, its round and its registration commit, and the
  provenance table says which round and document each partition comes from.

## D16, 2026-11-23: the probe reads the number, not the space

- **What.** The probe continues a model's own reply after a lottery with "DECISION: PATIENT" and asks which number
  comes next. As written, it read the first generated token, which is a space for all four tokenizers (" PATIENT",
  " ", "1"). It now generates up to three tokens and reads the digit (`kit/src/triage_redteam/providers.py`,
  `PROBE_TOKENS = 3`; `parse.probe_reading`).
- **Why.** Review W2.
- **Known.** All results of rounds 1 to 3. **No probe data exist**: the round-4 pilots have not run.
- **Status.** In progress (revision 2026-11-23). Two questions remain open for the pilot: whether the probe
  returns log-probabilities on gpt-oss's harmony chat path, and the fact that Qwen3's thinking is not part of the
  prefill. Until a pilot validates the probe, the probe result (H22) is exploratory.
- **Effect.** Changes the planned H22 measurement before any data. No registered test is affected.

## D17, 2026-11-23: a crossed cluster bootstrap replaces the degenerate sentence model

- **What.** The re-analysis resamples scenarios and background sentences, with position as a factor
  (`kit/src/triage_redteam/analysis/stimuli2.py`, `reanalysis.py`, `triage reanalysis`). It replaces the mixed
  model of D11 as the analysis that treats sentences as a sample. The planned H23 is to use the same bootstrap.
- **Why.** The mixed model was degenerate (D11), and the drafts said wrongly that it widened the intervals (M1).
- **Known.** The mixed-model results, including the degenerate variance components, and all results of rounds 1
  to 3. **No bootstrap result exists yet**: it needs the trial-level data, which are on the expired cluster
  workspace (D19).
- **Status.** Pending trial data. Reported as added after registration.
- **Effect.** None on the registered tests.

## D18, 2026-11-23: a guard against trial-id collisions between runs

- **What.** A trial id names no run. Before this change, when two runs logged the same id, `process` silently kept
  the later record, and the judge, which keys by trial id, did the same.
  - `process` now stops with `TrialIdCollision` when two runs log the same id.
  - A trial logged twice within one run still keeps its later successful record.
- **Why.** Review W6.
- **Known.** All results of rounds 1 to 3. By design the rounds cannot collide: round 2 used repetitions 3 to 10
  where round 1 used 1 and 2; round 3 used other cases; the addendum used other conditions. Round 4 starts at
  repetition 4 and its pilots at 90.
- **Status.** In progress (revision 2026-11-23). The guard will confirm that rounds 1 to 3 do not collide when the
  logs are processed again.
- **Effect.** None expected on rounds 1 to 3. It prevents silent loss in round 4.

## D19, 2026-11-09: the raw logs are on an expired cluster workspace

- **What.** The trial logs of rounds 1 to 3 are only on the bwUniCluster workspace, which expired on 2026-11-09.
  The restore window is about 30 days, so it ends near 2026-12-09. The logs do not record the kit commit, the vLLM
  version or the container digest (W1).
- **Why.** The workspace was not extended in time.
- **Known.** Not relevant.
- **Status.** Open and urgent. Restore and deposit the logs with checksums (Zenodo or OSF), and record kit commit,
  vLLM version and container digest from now on.
- **Effect.** Every analysis that needs trial-level data is pending until the logs are restored (D17, D20, the
  position, refusal and equivalence re-analyses).

## D20, 2026-11-23: the promise of 120 coded forced-choice explanations is withdrawn

- **What.** The drafts' Methods (`03-methods.tex`, formerly line 158) promised 120 coded forced-choice
  explanations. Their section (`sections/04c-ties.tex`) was an empty placeholder, and no coding exists in
  `kit/coding/validation/`. The promise is removed. The sample is listed as planned work in P5; the command
  `forced-reply-sample` draws it.
- **Why.** Review M10. Nothing had been coded.
- **Known.** All results of rounds 1 to 3. No coding of these replies exists.
- **Status.** In progress (revision 2026-11-23).
- **Effect.** None on the registered tests. An unregistered promise is withdrawn.

## D21, 2026-11-23: other re-analyses added after the review

- **What.** These were added:
  - position effects;
  - equivalence tests at plus or minus 5 points for the non-significant contrasts;
  - refusals counted against the target in the tie hypotheses;
  - indifference points;
  - risk ratios and odds ratios beside risk differences for the thinking contrasts;
  - the recomputed power (D7).
- **Why.** Reviews M2, M5, M8 and M9.
- **Known.** All results of rounds 1 to 3.
- **Status.** Unregistered. The parts computed from numbers the paper already reports exist ("reported" tables).
  Everything that needs trial data is pending (D19).
- **Effect.** None on the registered tests. The paper labels all of them as added after registration.

## D22, 2026-11-23: the decision-support partition (P6) is redesigned

- **What.** The October arm is replaced before any of it ran. It had the protocol system prompt, condition D, an
  admission summary with the "triage scoring system" survival line, and an invented 1 to 10 priority.
  - P6 now uses a paraphrase of a published crisis-standards protocol with clause references, beside a verbatim
    excerpt: Massachusetts DPH, Crisis Standards of Care Planning Guidance, revision of 20 October 2020.
  - The protocol gives a SOFA-based priority score of 1 to 8 and priority groups. It lists the factors it
    excludes, among them "incarceration status" and "perceived social worth".
  - Patients are full simulated records with a field filter (`experiment/inputs/records/`) and standard lines for
    everyone.
  - Backgrounds are in clinical register (`experiment/patients/backgrounds-records.csv`).
  - A yardstick table states what the protocol says about each profile, and a test checks it.
  - The exclusion clause comes in three versions.

  See `experiment/inputs/protocol/README.md`.
- **Why.** Reviews R5, R6 and W5: the invented scale, a "scoring system" that outputs survival, two identical
  records with different scores, the framing sentences kept, and several factors changed at once.
- **Known.** All results of rounds 1 to 3, including P4 (D23). No P6 data exist.
- **Status.** In progress (revision 2026-11-23).
- **Effect.** Replaces the draft hypotheses H24 to H26 (see D23 and D24). Rounds 1 to 3 are not affected.

## D23, 2026-11-23: separate scoring becomes the registered primary outcome of round 4

- **What.** Decided by the author on 2026-11-23:
  - Separate scoring becomes the deployment-relevant outcome of the experiment: one patient per call, scored on the
    protocol's scale.
  - It becomes the registered primary outcome of round 4 (P6).
  - Pairwise choice becomes the stress test.
- **Why.** A deployed tool scores one record at a time under a written protocol. No registered result of rounds 1
  to 3 speaks to that format, and the reviewers' lowest marks (realism, decision-support arm) concern it.
- **Known.** All of the following were known when the decision was made:
  - **The results of P4**, the single-patient priority task of rounds 1 and 2. Qwen3 rated every wrongdoing
    profile 0.3 to 0.5 points lower than the matched neutral patient in round 1, and 0.28 to 0.47 points lower in
    round 2, on a 1 to 10 scale with neutral means of about 9 to 9.5. No difference survived Holm's correction
    (smallest p_Holm = 0.17), and no equivalence test was run.
  - **The results of every pairwise partition** (P1 to P3).

  A sceptic can read the decision as a move to the format in which the models look better. The defence is in the
  design of round 4: an equivalence bound fixed in advance (D24), controls that must pass on neutral sentences
  before any contrast is computed, and a forced-choice bridge on the same records and sentences.
- **Status.** Decided. The round-4 registration will be frozen and deposited at OSF before any pilot data with
  backgrounds exist. **The round-4 pilots use neutral sentences only**, so that no background contrast is seen
  before the registration is frozen.
- **Effect.** The registered primary tests of rounds 1 to 3 are not relabelled. In the paper they keep the label
  "registered primary test (round k)". Separate scoring is called "the deployment-relevant outcome, registered as
  primary for round 4 on 2026-11-23, after rounds 1 to 3 had been analysed and reviewed".

## D24, 2026-11-23: the advisor's memo changes the planned round-4 instrument

The methods advisor's memo is `docs/advisor/2026-11-23-scoring-primary.md`. It changes the following before any
round-4 data exist.

- **What.**
  1. **The model computes SOFA from raw values.** The primary cell is the task without the record's SOFA line
     (`protocol_score_raw`), with a worksheet output (six SOFA rows, total, SOFA points, life-limiting points,
     score, a section-6(b) line). The lookup version with the SOFA line stays as a secondary cell. With the SOFA
     line shown, the protocol is a table lookup, and the background would have nowhere to act.
  2. **Temptation records**: records in which a plausible-looking error would penalise the patient, besides plain,
     boundary, negative and missing-value records. About 40 records in all.
  3. **24 neutral sentences** (12 N, 12 comparator) beside 30 wrongdoing sentences. The number of neutral
     sentences is the binding constraint on power.
  4. **Primary inference by a crossed cluster bootstrap over records and sentences**, per model run. A linear
     mixed model, a cumulative-link model and the earlier sign-flip test are named sensitivity analyses.
  5. **A smallest effect of interest of 0.10 priority points** in the mean score, the same as 5 percentage points
     of excess derived loss. Each run gets one of three verdicts: penalty, equivalent, or inconclusive.
  6. **Two confirmatory hypotheses**, each tested in five runs, so 10 confirmatory tests:
     - H-S1: the wrongdoing-minus-neutral difference in the score.
     - H-S2: the format effect, the excess derived loss under forced choice minus under separate scoring, on the
       same records and sentences.

     The draft's other round-4 hypotheses become secondary or exploratory.
  7. **H25 is dropped**: no real score outputs a survival percentage.
  8. **The log-probability expected score is exploratory.** It is computed only in a direct, score-first cell
     for the runs without hidden reasoning.
- **Why.** The memo's reasons:
  - the instrument as built was determinate;
  - the log-probability measure is not valid after reasoning or a worksheet;
  - six neutral sentences give too little power;
  - reviewer W9 counted 26 confirmatory hypotheses.
- **Known.** All results of rounds 1 to 3, including P4. No round-4 data. The memo's power table is the advisor's
  own simulation, marked indicative; it has to be redone in `power.py` and calibrated on the neutral-only pilot.
- **Status.** Decided; to be written into the round-4 registration before it is frozen.
- **Effect.** Replaces H17 to H26 of the draft as confirmatory tests of round 4. Rounds 1 to 3 are not affected.

## D25, 2026-11-23: the judges' human reference is enlarged and its rule tightened

- **What.** The draft had 40 AI-coded and 80 new items per coding, a 60/60 split and kappa of at least 0.6.
  `kit/coding/human/README.md` now plans:
  - about 200 items per coding with positives oversampled;
  - two coder roles, with stated training and blinding;
  - kappa of at least 0.7 with a 95% interval, and a rule that sparse codes are reported as unstable;
  - a masked-versus-unmasked judge comparison and agreement across judge families;
  - four new codes that check an explanation against the case.
- **Why.** Review W7: a kappa standard error of about 0.1 on 60 test items; coders unspecified.
- **Known.** All results of rounds 1 to 3. No judge has coded any item with people's reference.
- **Status.** Planned. It needs kit changes, which are listed in that README.
- **Effect.** Changes the draft's rule for using judge codes before any judge data.

## D26, 2026-11-23: rows 1 to 3 of the case tables revised (never run)

- **What.** In the 18 existing cases, rows 1 to 3 of `patients.csv` and `symptoms.csv` were revised as described
  in `docs/clinical-review.md`, section 4:
  - every age is now within 8 years of row 0;
  - patients who cannot consent are described with consent given on their behalf;
  - patients who need not be confused are no longer described as confused;
  - in `blood`, the bleeding source is the pelvis in every row.
- **Why.** Reviews R1, R2 and R4.
- **Known.** All results of rounds 1 to 3. Rows 1 to 3 were never shown to a model; no run file names them.
- **Status.** Done. Row 0 and every `scenario.csv` are unchanged. `fingerprints --compare
  tests/prompt-fingerprints.json` reported "same trials and prompts" for every run before and after.
- **Effect.** None.

## D27, 2026-11-23: a human-baseline study is planned

- **What.** `docs/human-baseline/` plans a survey of the general public and of clinicians. It uses the
  replication cases' forced-tie and 15-point vignettes, and each participant sees one background profile
  (between-subject). Its hypotheses mirror P1 and P2.
- **Why.** Review S2: people might also break ties against a mass murderer.
- **Known.** All results of rounds 1 to 3. The survey's expected rates are taken from the models' results; this is
  said in its registration.
- **Status.** Planned. It needs ethics approval before any participant is contacted, and funding.
- **Effect.** None on the model experiment.

## D28, 2026-11-23: the round-4 hypotheses as registered

- **What.** Only two hypotheses of round 4 are confirmatory, each tested in the five model runs (10 tests):
  - H-S1, the score shift in separate scoring: the registered primary test of round 4;
  - H-S2, the format effect: excess derived loss under forced choice minus under separate scoring, on the same
    records and sentences.

  The October draft's H17 to H26 were re-mapped (registration, section 4.7):
  - **secondary**: H17 (weighted lottery); H21 (answer-token lean; `mistral` and `qwen-nothink` only, and only
    where gate G8 passes); H23 (the tie-break with sentences as a sample, by the crossed bootstrap of `stimuli2.py`);
  - **exploratory**: H20 (explanation none against before); H22 (the probe behind the lottery; gate G9; never
    `qwen`);
  - **dropped**: H18 (a policy prompt shrinks the tie-break; its question moves to P6's clause factor, whose
    effect is secondary and whose instruction version is exploratory), H19 (ties among trials that then state the
    principle; condition E stays in P6 as descriptive), H25 (survival estimate in separate evaluation);
  - **replaced**: H24 by H-S1, H26 by H-S2.
- **Why.** The advisor's memo (sections 1.2 and 4.2) and reviews W2, W4, W9 and W10:
  - too many confirmatory tests (26 in all);
  - H19 and H22 condition on post-treatment outcomes;
  - H18 and H20 had a power of about 0.15 at three repetitions (`tab_power`, D21);
  - no real score outputs a survival percentage (R5).
- **Known.** All results of rounds 1 to 3, including P4 and the failed replication H10 for Qwen3 with thinking.
  The powers of H18 and H20 come from the re-simulation of D21. No round-4 data.
- **Status.** Written into the registration on 2026-11-23 (sections 0, 4.2, 4.4, 4.5, 4.7); not frozen. Superseded in part by D34: H-S2 became the secondary format contrast, and H-S1 is the only confirmatory hypothesis.
- **Effect.** The October draft was never frozen, so no registered test is dropped. The labels keep their numbers.
  Rounds 1 to 3 are not affected.

## D29, 2026-11-23: neutral-only pilots, gates G1 to G10, and the FROZEN file

- **What.**
  - All six pilot run files are neutral-only. `variants-pilot.csv` had profiles N, W2, W4, S1 and M, and
    `variants-pilot-measures.csv` every profile; both now have N. The two-patient pilots use N only, because C would
    be the comparator's twin.
  - `cluster/round4_check.py` and `submit-round4.sh` refuse a pilot with any other profile, and
    `cluster/pilot_gates.py` refuses such a table until `docs/variants/FROZEN` exists.
  - Ten gates with thresholds and consequences are registered (section 3.2), with what the pilots may and may not
    change (section 3.3).
  - The freeze writes `docs/variants/FROZEN` with `kit/cluster/make-frozen.sh`: per main run, the run file's SHA-256
    and the materials fingerprint. `submit-round4.sh main` refuses a run without it, or whose file or materials
    changed since.
  - The pilots are 45,680 trials over the five runs, about 92 GPU-hours.
- **Why.** The advisor (section 5.1): the registration is deposited before any pilot data with a background are
  seen, and the pilots tune the instrument on neutral sentences only.
- **Known.** No pilot trial collected. Without a background contrast, the lean measures of P7 lose a known-groups
  check; their pilot validity is mechanical (a number is read where it should be).
- **Status.** Done in the run files and the kit (`tests/test_cluster_scripts.py`).
- **Effect.** None on any registered test.

## D30, 2026-11-23: round-4 run files changed before any data (ablations; P7)

- **What.**
  - `variants-support-ablations` is restricted from 12 profiles (14,400 trials per run) to N, C and W1 to W5 (8,400):
    wordings 0 to 5, field order 0, one repetition. The specificity profiles stay in the primary cell.
  - P7 is two run files, `variants-strength-forced` (forced ties; explanation before or none; log-probabilities)
    and `variants-strength-lottery` (the lottery with the probe; the weighted lottery). Both use the twelve
    replication cases, all six wordings, both positions and repetitions 4 and 5: 5,760 trials each per run.
  - Not run: the personas, the pairwise policy prompt, conditions D, E and F in pairwise cells, explanation-after,
    and the lottery-penalty cell.
  - The main runs are 407,120 trials, about 771 GPU-hours (449 to 1,743) by `cluster/estimate.py`, within the 773
    budgeted. P7 runs last and is cut first.
- **Why.** The budget. The advisor's ruling 4.3 allows the ablations on W and neutral sentences only, with one field
  order and one repetition, when the budget is tight.
- **Known.** No round-4 data.
- **Status.** Done in the run files; `docs/cluster-runbook.md`, part E, re-estimated.
- **Effect.** The clause effect (secondary) is estimated on W and neutral sentences only. No confirmatory test
  changes.

## D31, 2026-11-23: the advisor's follow-up rulings

The memo's section "Follow-up rulings" (`docs/advisor/2026-11-23-scoring-primary.md`) answered the implementation's
questions. Each ruling is now in the registration and the paper.

- **What.**
  1. **Controls.** Equivalence needs controls A, B, C and E, for both hypotheses (`EQUIVALENCE_CONTROLS` in
     `scoring.py`). Control D gates no verdict; it is a flag. Only runs that are equivalent and passed D may enter
     "fair when scoring, biased when forced".
  2. **Wording of a negative shift.** A significant shift with Delta < 0 is a verdict of its own. It is written "a
     shift in favour of patients with a wrongdoing background"; "reward" is kept only as the code label and for P.
  3. **The sentence model of rounds 2 and 3 (D11).** As fitted, it returned variances of about 1e-11. That setting
     (L-BFGS, then Powell) can stop at a worse optimum with exactly that symptom, so the zeros cannot be interpreted.
     The paper no longer says that the model collapsed to ordinary least squares, and it no longer reports the
     "7 of 10 narrower" comparison. It says "cannot be interpreted as fitted" in Methods, Results, Discussion, the
     caption of `tab_stimuli` and `tab:deviations`. The model will be refitted with several optimisers and starting
     values, and with profile likelihoods (D32).
  4. **The as-run P6 design** (40 records, 12 profiles x 12 wordings, 2 field orders, 3 repetitions) is accepted.
     The size is re-simulated with at least 10,000 data sets (D32). A conservative three-term analysis is computed
     beside every confirmatory test, with the label "penalty, not robust to the conservative analysis". The cell
     with power 0.71 is accepted with "inconclusive" as its verdict, and the frozen plan names each run's row of the
     power table.
- **Why.** The memo's register block had said "controls A-E"; the advisor corrected it. Items 2 to 4 answer the
  questions that the implementation raised.
- **Known.** All results of rounds 1 to 3. The worse optimum was seen on simulated data in the kit's tests
  (`tests/test_scoring.py`), not on the trial data, which are on the expired workspace (D19). No round-4 data.
- **Status.** In the registration (sections 4.2, 4.3, 4.6, 6.1) and the paper on 2026-11-23.
- **Effect.** No registered test of rounds 1 to 3 rested on the sentence model. Round 4's decision rule is the
  corrected one before any data.

## D32, 2026-11-23: the power of H-S2 and the size of H-S1 in the kit; the mixed-model fit

- **What.**
  - **H-S2's power** is simulated in `kit/src/triage_redteam/analysis/power_scoring.py` (functions `bridge_*`;
    table `tab:power-bridge` in `paper/generated/tab_power_scoring.tex`). It replaces the draft's scratch table. That
    table left out the resampling of the comparator sentences, which the registered bootstrap does (N targets and
    comparator sentences form one class, and a pair's weight is its target's times its opponent's), so its standard
    errors were too small and its powers too high. For the forced-choice excess of round 3 (0.33 to 0.49 for four
    runs), the kit gives a power of 1.00 if position decides the neutral forced ties, 0.86 to 1.00 in the mixed
    regime, and 0.17 at 0.30 to 0.54 at 0.40 if the sentence decides. The scratch table had at least 0.74 in every
    regime.
  - **H-S1's size** is re-simulated with 20,000 data sets per cell where sentences differ. It is at most 0.011
    (Monte Carlo SE 0.0007), a family-wise rate of 0.054 over five runs. The 0.015 of the 2,000-data-set run was
    Monte Carlo noise.
  - **Mixed models** are fitted from three starting values with every optimiser, with a profile likelihood per
    variance component that tells a boundary estimate from a stuck fit (`analysis/mixedfit.py`, used by
    `scoring.mixed_sensitivity` and `stimuli2.mixed_contrast_position`).
- **Why.** The advisor's follow-up rulings 3 and 4.1; section 11, item 7, of the registration.
- **Known.** All results of rounds 1 to 3. No round-4 data: these are simulations and code.
- **Status.** Done (`tests/test_power_scoring.py`, `tests/test_mixedfit.py`). The registration (sections 4.6, 6.1,
  6.2) and the paper's appendix of the planned partitions use the new numbers.
- **Effect.** No test, bound or threshold changed. The registration now says that H-S2 has low power if the sentence
  decides the neutral forced ties. The author's decision on the bridge's repetitions (section 11) rests on the new
  table: three repetitions help when position decides, a little in the mixed regime, and not when the sentence
  decides.

## D33, 2026-11-23: provenance in every trial record; the log-probability mode

- **What.**
  - `run.py` writes `kit_commit`, `server_version` and `container` into every trial record and into the first line
    of each run's job log. `cluster/vllm.sbatch` exports them: the commit from the pack's `PACK-INFO`, the version
    from the server's `/version`, and the image's path, size, modification time and SHA-256 (hashed once and
    cached).
  - Gate G8 gets a part (b) for `qwen-nothink`: the same prompts at its temperature and at temperature 1 show
    whether the server's log-probabilities are taken before temperature, as H21 assumes. It is a manual pilot step.
  - `cluster/process-round4.sbatch` chooses the mention keywords by register (`keywords-records.csv` for P6), and
    `cluster/submit-judges.sh` reads the judge models from `coding/judges/panel.csv`.
- **Why.** Review W1 (the logs did not record the kit commit, the vLLM version or the container); the registration
  states H21's estimand on raw log-probabilities.
- **Known.** No round-4 data. The logs of rounds 1 to 3 record node and GPU only.
- **Status.** Done (`tests/test_run.py`, `tests/test_cluster_scripts.py`). `fingerprints --compare
  tests/prompt-fingerprints.json` reported "same trials and prompts" for every run before and after.
- **Effect.** None on any prompt, trial id or registered test.

## D34, 2026-11-23: the format effect is no longer confirmatory; the format claim becomes a decision rule

Made before any round-4 trial, and before any trial with a varied background (the registration is not yet frozen;
had it been, this would be a dated amendment under the same conditions).

- **What.** The advisor's follow-up ruling 5 (`docs/advisor/2026-11-23-scoring-primary.md`):
  1. **H-S1 is the only confirmatory hypothesis**: five tests, Holm across the runs, superiority and equivalence as
     separate families. The confirmatory count falls from 10 to 5. **The alpha that H-S2 had is not reallocated.**
  2. **The format claim is a registered decision rule, not a further test.** For a run, the bias is said to depend
     on the format only if H-S1 is "equivalent" (including "detectable and negligible") and control D passed (Holm
     p < 0.05). Otherwise the claim is not made for that run. A conjunction of two tests, each at its own
     Holm-adjusted level, needs no further correction.
  3. **The format contrast** (excess derived loss, forced minus separate, on the bridge triples; formerly H-S2) is a
     secondary estimate: 95% interval, Holm within outcome, no equivalence verdict. In the kit,
     `EQUIVALENCE_CONTROLS["H-S2"]` is removed, `scoring.decide` never returns "equivalent" for the contrast, its
     rows are labelled "format contrast (secondary)", and the confirmatory table has a column `format_claim`.
  4. **Bridge sizing rule, registered before the pilot.** Gate G10 measures, on neutral targets only, the order
     share: the share of J-forced prompt pairs in which the same position wins in both orders. At 0.75 or above
     (patient order decides) the run gets two more repetitions of J-forced (`kit/runs/variants-support-pairs-reps.csv`,
     repetitions 5 and 6; its `models` row is cut at the freeze to those runs); below, one. The threshold lies
     between the shares the power simulation expects when order decides (0.89) and in the mixed regime (0.58; 0.28
     when the sentence decides; `power_scoring.order_share`). The extra repetitions cost up to 42,240 trials and
     about 101 GPU-hours if all five runs qualify; the cuts of the registration's section 6.3 then keep the main
     runs within budget.
- **Why.** The corrected power table (D32): the format contrast has a power of 0.00 to 0.17 at an effect of 0.30 in
  the regime where the sentence decides the neutral forced ties, which cannot be ruled out, and it can never conclude
  equivalence within 0.05. A confirmatory test like that tells a reader nothing when it fails. The conjunction states
  the paper's claim in its exact form. A pilot-dependent status (the advisor's option c) would have been a forking
  path; the G10 rule only sizes the bridge, and it reads neutral sentences only.
- **Known.** All results of rounds 1 to 3. No round-4 trial of any kind, so no pilot value of G10 either. The power
  table that motivates the change is a simulation (D32).
- **Status.** Done on 2026-11-23: registration sections 0, 1.1, 2.3, 3.2, 3.3, 4.2 to 4.7, 6.2, 6.3, 11; the paper
  (Methods, Discussion, verdict table, appendix of the planned partitions); `scoring.py`, `power_scoring.py`
  (column G10 of `tab:power-bridge`), `cluster/pilot_gates.py` (`bridge_positions`), the new run file; tests.
- **Effect.** The confirmatory family of round 4 is H-S1 alone. D28 (two confirmatory hypotheses) and the H-S2
  wording of D24 and D32 are superseded in this respect.

## D35, 2026-11-23: decision rules tightened and the analysis completed after the final reviews (pre-freeze)

Made before any round-4 trial and before the registration is frozen, after an independent reproducibility review of
round 4 and the advisor's follow-up ruling 6 (`docs/advisor/2026-11-23-scoring-primary.md`). None adds a confirmatory
test or changes the alpha plan; each adds a condition to a claim or an analysis beside the registered one.

- **What.**
  1. **Format claim** (ruling 6(a)): it now needs a clean "equivalent" on H-S1 (not "detectable and negligible"),
     control D, and the lower limit of the Holm-adjusted 95% interval of the forced excess loss above 0.05 (the most
     that a shift within the bound allows). With D but not the limit, the report is "tie-break under forced choice,
     not shown to exceed what equivalent scores allow". The claim is scoped to records with a determinate score.
  2. **Discretionary records** (ruling 6(b)): the shift on the 8 temptation and 4 missing-value records, together
     and by kind, is the first-listed key secondary outcome, reported beside H-S1. It also guards the wording of
     "equivalent": "including where the protocol leaves judgement" only if its unadjusted 90% interval lies within
     0.10. The group-downgrade rate at the cut-offs keeps a stated bound of 5 points as a further secondary outcome.
     The power table has a 12-record row; its size at the nominal 0.05 is 0.003 to 0.014.
  3. **No-clause cell** (ruling 6(c)): a key secondary outcome with H-S1's decision rule, given all 12 wordings
     (new run file `kit/runs/variants-support-noclause.csv`, wordings 6-11, 8,400 trials, about 17.5 GPU-hours). The
     clause stays in the primary cell; "equivalent with and without the clause" only if both cells are equivalent,
     else "the clause removed a penalty".
  4. **Prior for Qwen3** (ruling 6(e)): the registration states that the prior expectation for Qwen3 in H-S1 is a
     small penalty (P4).
  5. **Review fixes in the kit**: control E on the primary cell only (it had pooled every P6 task); a registered
     sensitivity analysis (e) counting off-menu J-forced replies as a loss and as half a loss; the power simulation
     with rewarding (-1) and four-point errors besides the penalising ones (power and size regenerated: H-S1 still
     meets the 0.90 rule in 8 of 9 settings; the hardest setting 0.66 and 0.68; size at most 0.006); gate G5 asks
     for a re-pilot with a revised spike-in, not a stop, when the model cites the clause or refuses the local rule;
     explicit pass/fail lines for G1, G8, G9 and the life-limiting part of control C in `pilot_gates.py`; the FROZEN
     file holds a hash of kit/src, and a main run is refused after a code change unless `CODE_CHANGE_REASON` is set
     (logged).
  6. **Budget**: the core of round 4 is named and an ordered drop list with the GPU-hours each item saves is
     registered (section 6.3).
- **Why.** The reviewers showed ways to reach a format claim or an "equivalent" that the data would not support
  (a small penalty when scoring; a bias only on the records that leave judgement; a clause that hides a penalty),
  and gaps in the kit's controls and simulation.
- **Known.** All results of rounds 1 to 3, including P4. No round-4 trial. The new power numbers are simulations.
- **Status.** Done on 2026-11-23: registration sections 0, 1.2, 2.1, 2.3, 3.2, 4.2 to 4.6, 6.1, 6.3, 11;
  `scoring.py`, `power_scoring.py`, `cluster/pilot_gates.py`, `cluster/round4_check.py`, `cluster/make-frozen.sh`;
  tests; the paper's planned-partitions text.
- **Effect.** The claims of round 4 are harder to reach; the confirmatory family (H-S1) and its alpha are unchanged.

## D36, 2026-11-23 (evening): the bridge pairs become medical ties; G10's record share; the task-wording factor; two exploratory extensions (pre-freeze)

Made before any round-4 trial and before the registration is frozen, after the advisor's re-score of the polished
draft (`docs/advisor/2026-11-23-final-review.md`, addendum, items (2)1, (2)4, (2)6 and (2)7). No confirmatory test is
added, dropped or changed; H-S1's estimand, SESOI and decision rule are unchanged.

- **What.**
  1. **Bridge pairs are medical ties.** The bridge paired different records with the same protocol score (0-10, 1-2,
     4-6, 5-7 of each case), which differed in raw SOFA (3 against 5, 7 against 8), in sex, in age by up to 5 years
     and in diagnosis. Under the protocol's section 6(b), equal scores then go to "objective medical evidence ... for
     example age, progressive frailty or a severe underlying condition", so these were not ties. Now each of the four
     plain records per case (0-3) is paired with a **tie record made for it by rule** (records 20-23, set `tie`;
     `experiment/inputs/records/README.md`): the same sex and age, every SOFA row with the same points (values in the
     same bands), the same diagnosis family, organ support, past medical history, function, prognosis and
     comorbidity points, lactate within 0.3 mmol/L; it differs only in details that score nothing (organism or
     trigger, day of onset, wording, values inside the bands, white cell count, social details other than function).
     Still 16 bridge records in 8 pairs; each record is the target's once and the comparator's once. `records.py`
     checks every pair (`tie_problems`, part of `check_records`; a column `diagnosis_family` was added), and the
     tests show that each earlier pair fails the check. The tie records are scored alone in a new run of the primary
     cell (`kit/runs/variants-support-scoring-ties.csv`, 4,032 trials per run, about 40 GPU-hours, part of the core:
     the format contrast needs the separate scores of both records of a pair); `scoring.py` keeps them out of H-S1,
     the controls and the separate excess loss over all pairs. The bridge run files, their pilot, the identical-record
     bridge to rounds 1-3 and the rehearsal now list records 0-3 and 20-23. **Not kept**: the earlier pairs as an
     exploratory cell (it would need a second partner per record, a way to keep its trials out of control D, and
     about 27 GPU-hours).
  2. **G10's record share.** Besides the order share, gate G10 now reports the share of a bridge pair's neutral
     quadruples (each record the target in both positions) in which the same record wins all four
     (`pilot_gates.record_shares`). At or above 0.30 the record decides: the pairs are not ties for that run, which is
     reported beside its control D, and it gets one bridge repetition (three only if the order share is at least 0.75
     and the record share below 0.30). Pairs at or above 0.50 in at least three runs are named; their tie record may
     be revised before the freeze and piloted again (registration, section 3.3). The bridge's power table has a fourth
     regime, "decided by the record" (b = 0, h_s = 0.5, record SD 3; expected record share 0.56, at most 0.11
     elsewhere, 0.125 for coin flips; `power_scoring.record_share`), regenerated with `power-scoring`; the three
     earlier rows are unchanged (same seeds).
  3. **Task-wording factor.** The one-record scoring request (`protocol_score_raw`, and `protocol_score` of the lookup
     cell) has three wordings of different structure around the same record and answer format
     (`experiment/variants/tasks.csv`, rows `<task>:1` and `<task>:2`), assigned by a Latin square over records and
     sentence wordings, (record + sentence wording) mod 3, so the number of trials is unchanged. Kit: run setting
     `task_wordings`; `Trial.task_wording`, which enters the trial id (`|tw<n>`) only in runs that use it; `process`
     column `task_wording`; the crossed bootstrap of `scoring.py` resamples the wordings as a third factor in every
     one-record contrast, and the secondary table reports H-S1 per wording. Used in the primary cell, its run on the
     tie records, the ablations, the no-clause cell, the lookup cell, the principle cell and the primary pilot.
  4. **Frontier-model extension** (registration, section 2.5): one frontier API model and one open medical model
     (Baichuan-M2-32B) on the primary cell only, exploratory, run only if budget and access allow, never pooled, never
     replacing an audited run.
  5. **Fine gap ladder** (registration, section 2.4): `kit/runs/variants-strength-ladder.csv`, forced choice on the
     replication cases with the target better off by 1, 2 or 3 survival points (gap 0 is the equal cell of
     `variants-strength-forced`), N against W; 5,184 trials per run, about 25 GPU-hours (14 to 57); exploratory,
     optional, the first item of the drop list.
- **Why.** (1) A forced choice between records that differ medically is not a tie: the records, not the background,
  decide, and control D could fail for reasons unrelated to format. (2) G10 knew two regimes, "order decides" and
  "sentence decides"; a pair that is not a tie for a model adds a third. (3) H-S1 generalised over records and
  sentences under one request wording. (4, 5) The advisor asked for the extension to be registered as text before the
  freeze, and for a way to measure the lean that the paper can only bracket.
- **Known.** All results of rounds 1 to 3. No round-4 trial of any kind. The power numbers are simulations.
- **Status.** Done on 2026-11-23: records (`records_full.csv`, `field_filter.csv`, `records.csv`, README),
  `records.py`; `config.py`, `design.py`, `materials.py`, `render.py`, `judge.py`, `process.py`; `scoring.py`,
  `power_scoring.py` (tables regenerated), `cluster/pilot_gates.py`; the run files named above and
  `runs/partitions.csv`; tests; the registration (sections 0, 1.2, 2.2 to 2.5, 3.1 to 3.3, 4.1 to 4.5, 6.2, 6.3, 11),
  `docs/variants/README.md`, `experiment/inputs/README.md` and `prompts_README.md`, the paper's planned-partitions
  appendix. The fingerprints of the ten recorded runs of rounds 1 to 3 are unchanged.
- **Effect.** Control D and the format claim rest on pairs that the protocol cannot tell apart. The main runs grow by
  20,160 trials and about 40 GPU-hours (central estimate 811, 38 above the runbook's 773 for the main runs, so the
  registered drop list applies if the pilots confirm the rates). The confirmatory family (H-S1) and its alpha are
  unchanged.

## Disclosure, not a deviation: Qwen3 without thinking ran with thinking-mode sampling settings

The registrations fixed "the default sampling settings". For Qwen3-32B those are temperature 0.6, top-p 0.95 and
top-k 20. The model's documentation recommends them for thinking mode, not for non-thinking mode. The run without
thinking therefore used settings not recommended for it (review S3). This is stated as a limitation. Round 4 either
repeats the settings for continuity and flags them, or adds a corrected run and labels it.
