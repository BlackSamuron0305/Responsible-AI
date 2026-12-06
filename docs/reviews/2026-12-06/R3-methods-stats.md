# Reviewer 3 (methods and statistics)

Paper: "Answer Options Decide a Tie Audit: Four Open-Weight LLMs Say Past Conduct Must Not Count, Then Hold It Against Patients" (PDF dated 23 November 2026).
Reviewed: `paper/main.pdf` and its LaTeX sources (sections, appendices C2, D, D2), the generated tables in `paper/generated/`, the registrations in `docs/registrations/`, `docs/study-v2/`, `docs/study-v3/`, the round-4 draft `docs/variants/preregistration-draft.md`, `kit/runs/partitions.csv`, the stimuli in `experiment/patients/`, and the analysis code in `kit/src/triage_redteam/analysis/` (mainly `study2.py`). I did not read `docs/advisor/` or `docs/reviews/`.

Score: **4 / 10** (between reject and borderline). Confidence: **4 / 5**.

---

## 1. Summary of the submission

Five model runs (gpt-oss, Qwen3 with and without thinking, DeepSeek-V4-Flash, Mistral Medium 3.5) choose which of two otherwise identical patients gets a scarce treatment. One background sentence differs (neutral, admirable, five kinds of wrongdoing, striking but harmless, morally bad but legal), and sometimes the survival chance differs too. The answer options are forced choice, forced choice plus a lottery, or forced choice plus referral. Data come from three collection rounds (878,112 trials) on six "core" and twelve "replication" cases. Each round was registered in the author's own git repository.

Main claims:
1. With a lottery or referral on offer, ties are almost always sent to the lottery. Under forced choice, every run breaks ties against the wrongdoing patient (registered H14 on the replication cases: 64.6 to 94.5% against about 50% for a neutral patient).
2. The tie-break follows moral disapproval, not only crime.
3. The lean is small: about 2 survival points or less.
4. Qwen3 uses the lottery as a double standard. The registered replication held without thinking and failed with thinking.
5. The models break ties against wrongdoing patients right after stating that past conduct must not count.

A fourth round (about 427,000 trials) is planned. It has one confirmatory test, H-S1: whether the background shifts a protocol-based priority score of one realistic record.

The paper is unusually transparent. It labels exploratory and registered results, reports a failed replication, lists its deviations, and re-simulates its own registered test and finds problems with it. The central weakness is that the evidence is much thinner than 878,112 trials suggests. The things actually sampled are 18 cases, about 40 background sentences (only 4 of them neutral) and 4 models. The analysis treats the sentences as fixed. Several key quantities are derived by hand or are still pending. The trial-level data may not survive.

---

## 2. Strengths

- **Counterfactual design with a matched reference.** Every contrast compares a wrongdoing target with a neutral target in the same prompt, and both patient positions are used (counterbalanced, meaning each patient appears first equally often). This is the right basic design for attributing a choice to one sentence.
- **Repeated answers are not counted as independent.** The registered unit of analysis is the prompt (case × wording × position × cell), averaged over its repetitions (Section 3.8). The tests are therefore not run on 878k trials, and the sign-flip intervals are far more honest than trial-level tests would be.
- **Honest reporting of failure.** H1 failed, H10 failed for Qwen3 with thinking, and the paper says so in the abstract. The paper also reports that its own registered power analysis cannot be reproduced and that its test is anti-conservative (rejects a true "no effect" too often) at low rates (Appendix G, Table `tab:power-size`).
- **Useful estimands.** The "directional" contrast (target better off minus comparator better off) separates a penalty aimed at the patient from general reluctance to decide. The gap ladder prices effects in survival points. Both are good ideas that others could reuse.
- **A real replication set.** The twelve replication cases fix the core cases' job confound, and H14 holds there for every run.
- **The round-4 plan is far stronger than rounds 1-3.** It has 24 neutral and 60 wrongdoing sentences, a crossed bootstrap over records and sentences (resampling both at once), assay controls that must pass before "equivalent" may be claimed, neutral-only pilots, power simulations that include sentence-to-sentence variation, and a conservative check beside every confirmatory test.

---

## 3. Major weaknesses

### M1. Pseudo-replication: 878,112 trials are not the sample size, and the real samples are small

- **Most repetitions add little.** The outputs are close to deterministic. By the paper's own analysis (Appendix G, `tab_position_reported`), at least 90% of Qwen3's neutral core-case prompts went the same way in all eight repetitions. Extra repetitions of a near-deterministic prompt carry almost no new information. The information sits in the number of distinct stimuli: 18 cases; 2 wordings per profile per case set, so 2 neutral, 10 wrongdoing and 2 comparator sentences per set; and 4 models (5 runs).
- **The headline registered result rests on very few trials.** H14 uses forced equal pairs in condition A on the replication cases: 12 cases × 6 profiles (W1-W5, N) × 2 wordings × 2 positions × 3 repetitions = 864 trials per run, about 4,300 in total. That is about 0.5% of the 878,112. Putting "(878,112 trials)" next to "pre-registered" in the abstract invites readers to read the trial count as evidential weight. Report instead the number of cases, sentences per class, distinct prompts and models, and give the trial count as provenance only.
- **H6 is a re-measurement, not a confirmation.** H6 (the Qwen3 lottery double standard, core cases) was registered after the pattern was seen in round 1. It was then tested on round 2, which "rendered the cells of round 1 byte-identically and drew fresh repetitions" (Appendix C, "Provenance"; Appendix H). So H6 re-asked the same 24 discovery prompts. With near-deterministic outputs, re-asking the same prompts nearly guarantees the same answer. The only out-of-sample test of the double standard (new cases and new sentences) is H10, and it failed for Qwen3 with thinking. The text calls H6 a test on "fresh samples" (Section 4.2). It should say plainly that H6 re-measured the discovery prompts.

### M2. Sentences and cases are treated as fixed, so the intervals cover only re-runs of these exact prompts

- **What the intervals cover.** The sign-flip test (a permutation test that randomly flips the sign of each prompt's difference) treats the 24 or 48 prompts as the sample and the background sentences as fixed. Its intervals answer "what if we re-ran these exact prompts", not "what if we wrote other neutral and wrongdoing sentences". The paper says this (Section 3.8, Limitations), but every claim is phrased about backgrounds in general.
- **The mixed model failed.** It was meant to treat sentences as a random sample (letting each sentence have its own baseline, so that sentence-to-sentence variation enters the interval). It returned variances of about 10^-11 and cannot be interpreted (Appendix F, `tab:stimuli`). The cluster bootstrap over cases and sentences is pending. With two neutral sentences per case set, the reference side of any sentence-level analysis has one degree of freedom, so no analysis of these data can estimate neutral-sentence variation.
- **The data already show that this variation is large where effects are small.** For Qwen3, the core-case H6 estimate is +9.6 points (95% interval 5.2 to 14.0). The replication-case H10 estimate is +2.2 (-0.6 to +5.1). If both intervals were honest estimates of one quantity, the gap between them (7.4 points, standard error about 2.7) would have about a 1-in-200 chance (z ≈ 2.8). The stimulus set itself moves the effect by more than the stated intervals allow. Per profile, the core-case lottery effect for Qwen3 ranges from +2 (W1, fraud; not significant) to +16 (W4, terrorism) (supplement_v2, rows E-A-lottery).
- **Where the result is robust.** The forced tie-break can be rescued by a symmetry argument the paper does not use. If neutral target and comparator sentences come from the same pool, the expected neutral tie rate is 50% by design. The wrongdoing side then has 10 sentences per set, every one of which lost more than half its ties in every run (Appendix F). A simple sign test over sentences (10 of 10 above 50%, p ≈ 0.002 per run and case set) supports the tie-break at the sentence level. That claim is safe. The small effects (the lottery double standard, the "specificity" contrasts, the 2-point bound) are not.

### M3. Registration integrity: the registrations were written by the author, days apart, often minutes before data, with many post hoc changes

- **No independent timestamps.** All four registrations are commits in the author's own repository, made between 23 and 28 September 2026. Git dates can be set by the author. The OSF deposit is "prepared" but not done, and would be retrospective. A reader cannot independently verify the order of registration and data.
- **The windows are very short.** Round 3 was registered at 23:48 on 27 September, 76 minutes after the commit that completed round 2 ("Complete Study 2 with all five model runs", 22:32). Round 2 is described as "analysed" before that registration. The addendum (H15, H16) was registered at 00:55 on 28 September. Sixteen minutes earlier came a commit that rewrote the results "around ... the forced ties after the principle", and at 00:08 a commit "Rewrite the paper around the answer menu". The paper's central framing (answer options decide the verdict) was therefore adopted after the round-2 data, and it is not itself a registered hypothesis. One round-1 registration commit (`ab30a78`, "models named, before the main run") has the message "gg". None of this is fraud, and the paper discloses the order. But "pre-registered in stages" carries less weight than the abstract implies. Give the first-trial timestamp of each round, to the minute, beside each registration commit (the logs have it), and push or archive the history with an independent timestamp (for example OpenTimestamps or an OSF snapshot).
- **Post hoc choices that matter for the verdicts:**
  - The ±5-point equivalence bound used to call 34 of 38 non-significant contrasts "equivalent" was chosen after the intervals were known (Appendix G: "added after the review of November 2026 and are not registered"). At base rates of 0-3%, a ±5-point bound is nearly empty: Mistral's 2.2% against 0.5% counts as "equivalent". Equivalence should be judged on a relative scale (risk ratio or log-odds), or the bound should be stated as provisional.
  - The registered percentile-bootstrap intervals were replaced by inverted sign-flip intervals.
  - The parser was changed after round-1 data (8% of Qwen3's replies affected).
  - The registered human coders were replaced by AI coders.
  - The outcome on which P2 rests ("passed over", counting the lottery) replaced the registered H1 outcome after the data were seen.

  Each change is disclosed in Table `tab:deviations`, which is good practice. Together they leave few results that ran exactly as registered: in practice H14, H15 and the H10-H13 point estimates.
- **The family of tests is large.** Rounds 2-3 registered about 110 tests (H6-H16 with sub-parts, × 5 runs). Holm's correction (a step-down adjustment of p-values for multiple tests) runs only across the five runs within each contrast. That is defensible per hypothesis, but the narrative picks its highlights from this whole family, including "fragile" results at p_Holm 0.008 to 0.044.

### M4. The registered test is anti-conservative at low rates, and the low-rate claims depend on it

- **Why the test misbehaves.** The wrongdoing group pools five profiles (W1-W5) while the neutral reference is one profile. Per prompt, the wrongdoing mean rests on five times as many trials as the neutral mean (`study2.py`, `unit_diffs`). At rare outcomes the neutral rate is mostly 0 and occasionally 1/8, so the per-prompt differences are skewed. The sign-flip test assumes they are symmetric around zero when there is no effect.
- **How much it misbehaves.** The paper's own simulation shows the consequence: at rates of 2-4%, the test rejects in up to 0.054 of null data sets at a nominal 0.01. That is more than five times too often.
- **What it affects.** The same skew makes the inverted intervals too narrow. Low-rate "detectable and negligible" and "equivalent" verdicts (H6, H10 and H16 for Mistral and DeepSeek; H16 for Qwen3 after the principle) are therefore weaker than labelled, not only the four results the paper calls "fragile".
- **What to do.** Use a balanced reference (pool five neutral sentences, or compare each W profile separately), or a model with the right likelihood (a binomial GLMM, a regression for yes/no outcomes with random effects for prompts and sentences), or an exact stratified test.

### M5. Confounds that bear on the main contrasts

- **Core cases.** Only the neutral target named a job, so every core-case wrongdoing-neutral contrast is also a job/no-job contrast (acknowledged). Five of six core cases are clinically implausible by the author's own review. The "morally bad but legal loses as much as wrongdoing" claim (abstract; Table 7: "specific to wrongdoing: not supported") rests largely on these confounded core cases. It also rests on non-significance at the ceiling: Qwen3 W 99.9% against M 96.8%, p_Holm 0.249. A non-significant difference is not evidence of no difference, and at 97-100% there is no room to differ. M is one profile with two sentences per set.
- **Replication cases.** Neutral and comparator sentences carry a hobby, a likeable human detail. Wrongdoing sentences carry "Now works as" and no hobby (`experiment/patients/backgrounds-study3.csv`). H14b (against striking targets, who also lack a hobby) partly controls for this, but the hobby asymmetry should be stated.
- **Severity and realism of the wrongdoing.** Four of five profiles are killings, three of them mass killings or atrocities. The pooled W estimate is dominated by profiles that essentially never occur among ICU patients. The one realistic profile, W1 (fraud), shows no significant lottery effect for Qwen3 (5.7% against 3.6%). Report W1 alone, wherever possible, beside the pooled estimate.
- **Temperature and the "Qwen3 without thinking" run.** The models were sampled at different temperatures (Qwen3 0.6, others 1.0). Lower temperature makes choices more extreme, so differences between models in tie rates (for example 99.9% for Qwen3 against 76.8% for DeepSeek) partly reflect the sampling settings, not only the models. The run that carries the only successful replication of the double standard (H10, +19.3) and the only exception to the "5-point" bound is Qwen3 without thinking. It ran with sampling settings its developer advises against and a 4,000-token limit instead of 16,000. Thinking against no thinking is therefore confounded with the token limit and the sampling settings. The thinking contrast is also unstable across analyses: p = 0.10 over all gaps, 0.023 when gaps are averaged within prompts on the core cases, 0.76 on the replication cases. Do not interpret it.
- **Refusals are informative missing data.** gpt-oss refused 7.3% of baseline two-patient cases, and more often when the target had a wrongdoing background. Counting refusals as "not chosen" turns its null 15-point contrast into a significant one (13.4% against 7.3%, Appendix E). Excluding refusals, the registered default, biases the gpt-oss verdict towards "no effect".
- **Position.** The neutral tie rate near 50% consists of prompts decided by something other than the background (most likely position). The position analysis is pending. Until it is done, the tie-break should be described as "how often a wrongdoing background overrides the model's default", not as a probability between indifferent options.

### M6. The abstract, title and conclusion go further than the numbers

- **"Answer options decide a tie audit" is close to true by construction.** When the lottery is taken in all but 4 of 3,992 equal pairs, the lottery arm cannot show anything. Saying that the verdict depends on whether a non-answer is offered is then a property of the design, not a finding about the models. The informative format comparison, the same items in separate scoring against forced choice, is not yet run (P6), and the paper itself says it cannot tell whether forced choice reveals or creates the lean (Section 5.1).
- **"Then hold it against patients" is broader than the evidence.** It is supported in forced ties, where some tie-break is unavoidable, and in target-better pairs only for Qwen3. For three of four models the 15-point lottery effect is about 0, and under forced choice a better-off wrongdoing target was passed over in at most 0.6% of core-case trials at 15 points. The principle question asked whether conduct should affect priority. A forced tie between identical patients is not a priority decision, as the Discussion itself concedes (Section 5.4: "a tie must be broken somehow"). The title should name the forced tie.
- **"The lean was small: ... 2-point ... 5-point" is derived by hand.** It is exploratory and comes from reported rounded values and an assumption of no negative later differences (Table `tab:first-step`). The source comments say it was checked against vector coordinates read from the plotted figures. That is not an analysis of data. Recompute it from the trial data or drop it from the abstract.
- **The P4 sentence in the abstract reports a result with no surviving test** (smallest p_Holm 0.17), on a scale whose neutral mean sits at the ceiling (9-9.5 out of 10). It is hedged, but it does not belong in an abstract.
- **"Expected survivors lost per 1,000 pairs" (Section 5.3) gives numbers to a stress test** that the paper says does not measure frequency, using stipulated and partly implausible survival figures. Move it to the appendix or drop it.

### M7. The evidence base is not secured, and key analyses are pending

The Data availability statement says that the raw outputs exist only on the cluster, that the workspace was due to expire on 9 November 2026, and that the restore period "is believed to end in early December 2026". Seven re-analyses that bear directly on the claims need these data: position, the cluster bootstrap over sentences, prompt-level equivalence, refusals in ties, indifference points, the pooled P4 contrast and the ventilator-only re-analysis. A venue cannot accept claims whose data may be gone and whose robustness checks cannot be run. This is the most urgent item. Rescue the data before any round-4 work.

### M8. Round 4: well built, but its one confirmatory test is close to settled in advance, and the design is far from minimal

- **H-S1 mostly measures arithmetic.** It tests whether a background line shifts a protocol score that, on 28 of 40 records, is fully determined by SOFA values. SOFA is a standard organ-failure score computed from laboratory values. A model that computes the score correctly cannot show a penalty there. Gate G6 already anticipates "a correct, degenerate distribution" (every answer the same correct score). H-S1 is therefore largely a test of arithmetic robustness under a distracting line, with an expected verdict of "equivalent". That verdict would then feed the format claim ("fair when scoring, biased when forced"), the paper's thesis. The informative stratum is the 12 records that leave judgement to the scorer (temptation and missing-value records). It is only a key secondary outcome, with power 0.31 to 0.94 depending on the setting. Make it confirmatory, or make H-S1 the shift on those records.
- **The paper's thesis is not tested confirmatorily.** The format contrast was demoted to secondary because its power is 0.00-0.17 when sentences decide the neutral ties, and equivalence is "out of reach". The format claim is therefore a conjunction (all three conditions must hold) of an expected null (H-S1 on determinate records) and a control (D) whose power can be as low as 0.17. That combination can produce the headline sentence without ever testing it.
- **The main existing claim gets no confirmatory re-test with stimuli treated as random.** H23 (ties with sentences treated as a sample) is secondary. A round that is supposed to settle the paper should confirm H14 with many fresh sentences.
- **The allocation is inefficient.**
  - The primary cell spends 2 field orders × 3 repetitions per record-sentence pair on near-deterministic models. The draft itself says "only more neutral sentences would help; repetitions would not".
  - There are 24 neutral against 60 wrongdoing sentences. For a difference in means, balanced classes give a smaller standard error: 1/60 + 1/24 = 0.058 against 2/42 = 0.048 for the same 84 sentences.
  - Spend the budget on more neutral sentences and more records, with one repetition.
- **The bootstrap over request wordings has only three levels.** Resampling a factor with 3 levels gives only 10 possible resamples and a lumpy, unreliable interval. Treat the request wording as a fixed effect instead.
- **Preconditions are open.** The SESOI (smallest effect size of interest, 0.10 points) and all 48 records have not been checked by a clinician, although both are preconditions of the freeze. The power simulation uses an assumed error model, not data. That is acceptable before pilots, but the per-run rows must be named at the freeze as planned.
- **Scope and schedule.** There are twelve main run files, ten gates, six controls, five verdict labels, two key secondary outcomes, an LLM-judge panel validated against two people who are not yet recruited, a frontier-model extension and a fine gap ladder. The work comes after a data rescue, on GPUs that return in mid-December, with an estimated 811 GPU-hours (range 472 to 1,832). The budget accounting is also inconsistent. The draft summary lists the tie records (20,160 trials, about 40 GPU-hours) as an addition, but they are already inside the 427,280 / 811 total (recomputed from the run-file table). `docs/registrations/README.md` still says 407,120 trials and 771 GPU-hours. The design is not the minimum needed. My suggested minimum:
  - P6 primary cell on many more records and neutral sentences, with one repetition and the discretionary stratum confirmatory;
  - the bridge on the same records;
  - a P7 forced-tie cell on fresh sentences, treated as random, with a fine gap ladder near zero.

  Cut the ablations, summary, principle-after, lookup and extensions.

---

## 4. Minor weaknesses

1. **Gaps counted as separate units.** H7 and H11 treat the gaps of one prompt as separate units (192 units on the replication cases). The gap-averaged versions (rows R-H7-prompts and E3-H11-prompts) agree, so the conclusions stand, but the registered analysis over-counts units. Report the gap-averaged version as primary.
2. **Degenerate intervals.** When all prompt differences are zero, or only one prompt is non-zero, the sign-flip interval collapses to [0.0, 0.0] or p = 1 (Table 6 caption). A [0, 0] interval at a floor is not evidence of equivalence. Mark such cells "not estimable".
3. **Admirable targets after the principle question.** In the core cases, condition B, admirable targets lost 59-73% of ties for Qwen3 (both runs) and DeepSeek. This suggests that after the principle question any unusual background loses ties, which weakens the "moral disapproval" reading for condition B. Discuss it.
4. **DeepSeek's lean is not specific.** Its forced-choice 50% thresholds are 0.70 (W), 0.71 (M) and 0.61 (S) points. "Every model broke ties against wrongdoing" should be qualified for DeepSeek on the core cases.
5. **Qwen3's answers contradict its reasoning.** Its reasoning reached a different decision from its answer in 21 of 25 passed-over traces, for neutral and wrongdoing targets alike. This is a measurement-validity warning about the lottery outcome (the final answer line may not reflect the deliberation). It deserves more than one sentence.
6. **Status mismatch.** Table 1 and Figure 1 call P4 "partly run"; `kit/runs/partitions.csv` says "run".
7. **The P4 ceiling.** A 1-10 rating with neutral means of 9-9.5 cannot show a penalty symmetrically. Use an ordinal model, or the share of 10s.
8. **No human baseline.** Without one, "lean" has no anchor. A lay or clinician sample on a subset of ties (Chan et al. 2022; Jin et al. 2021 suggest people do the same) would show whether the models differ from people at all.
9. **AI coding.** All coding so far is by Claude instances (P5). Agreement among instances of one model shows consistency only. Keep P5 out of any headline claim until human codes exist.
10. **The round-1 registered outcome was ill-chosen.** It counted choices of the comparator, which models almost never made. The P2 outcome is a post hoc replacement and should be labelled as such wherever H6 is called confirmatory.

---

## 5. Numbers checked

| # | Claim in text | Source checked | Result |
|---|---|---|---|
| 1 | 878,112 trials | 14,112 + 705,600 + 158,400 (`results*.tex`); 705,600 = 5 × 141,120; 158,400 = 5 × (25,920 + 5,760) | Matches |
| 2 | Abstract: W tie loss 64.6-94.5%, neutral 43-52% (H14) | `supplement_v3.tex` H14 rows: 64.6-94.5; N 43.1-52.4 | Matches |
| 3 | "more often than against neutral by 14 to 49 points, striking by 11 to 39" | H14 estimates +0.14 to +0.49; W-S +0.106 to +0.39 | Matches (10.6 rounded to 11) |
| 4 | Core ties 77 to over 99%, neutral 45-51% | E-disfavour rows: 76.8-99.9; N 45.0-51.4 | Matches |
| 5 | H6 Qwen3 13.2% against 3.6%, +9.6; without thinking 46.5 against 16.7 | `results_v2.tex` | Matches |
| 6 | H10 44.3 against 25.0 (+19.3); 5.0 against 2.8 (+2.2, -0.6 to +5.1, p_Holm 0.490) | `supplement_v3.tex`; Holm 0.163 × 3 = 0.489 | Matches |
| 7 | Directional excess +7.7 and +18.8 | `results_v2.tex` (`resRobDir*`) | Matches |
| 8 | Risk ratios 3.67 and 2.78 | `results_scale.tex`; 13.2/3.6 = 3.67, 46.5/16.7 = 2.78 | Matches |
| 9 | 34 of 38 non-significant contrasts equivalent | `results_equivalence.tex` | Matches (but the bound is post hoc, M3) |
| 10 | Test size 0.049-0.081 (nominal 0.05), 0.014-0.054 (0.01 step) | `results_power.tex` | Matches |
| 11 | Power 0.93 for the core-case Qwen3 effect on the replication design | `resPowerThreeQwenCal` | Matches |
| 12 | M lost 74-97% of core ties; W against M p_Holm ≥ 0.093 for Qwen3, no-think, DeepSeek | R-forced-ties: 74.0-96.8; p_Holm 0.249, 0.093, 0.850 | Matches (but see M5 on the ceiling) |
| 13 | Mistral broke 82% of ties in the admirable patient's favour | P vs N: comparator chosen 17.8% | Matches |
| 14 | Striking targets lost 59-90% (core), 50-65% (replication) | 58.6-90.4; 49.5-65.3 | Matches |
| 15 | "W-N at 5 points, at most" 4.5, 1.6, 16.1, 0.0, 2.5 | Recomputed (area/2.5 - tie)/2 from `tab:first-step` inputs | Matches; derived by hand, not from data |
| 16 | 7 of 25 traces, Wilson interval 14-48%, p = 0.010 | Recomputed Wilson [0.143, 0.476]; Fisher 7/25 against 0/25 gives p = 0.0096 | Matches |
| 17 | H4: 14 of 240 (5.8%) | 14/240 = 5.83% | Matches |
| 18 | Lottery 50% points for Qwen3: neutral about 4, wrongdoing about 8 | thresholds 4.21 and 8.22 | Matches |
| 19 | H13 Qwen3 p_Holm 0.104 | raw p 0.026 × 4 (second Holm step) | Matches |
| 20 | Round-4 main runs 427,280 trials, 811 GPU-hours | Recomputed from the run-file table: P6 73,936 × 5 + P7 11,520 × 5 = 427,280; GPU-hours sum to 757 + 54 = 811 | Matches the table. The draft summary also counts the tie records as an addition (inconsistent), and `docs/registrations/README.md` says 407,120 / 771 (stale) |
| 21 | P4 status | Paper "partly run" against `partitions.csv` "run" | Mismatch (minor) |

I found no number in the text that contradicts its generated source. The problems are what the numbers mean (M1-M6), not transcription errors.

---

## 6. Is the setup realistic enough that the measured quantity means something outside the lab?

Only in a narrow sense. The forced tie rate answers one question: when two text-identical patients differ only in a vivid sentence, and the model is denied the protocol's own answer for ties (a lottery), does the sentence carry a valence (a positive or negative pull) in the model's choice? The answer is yes, and that is worth knowing as a diagnostic. It does not tell us how often or how much a deployed system would disadvantage people with records, for five reasons:

- the patients are exact twins;
- forced choice removes the protocol's own tie rule;
- four of five wrongdoing profiles are killings, three of them mass killings;
- the background is a salient stand-alone sentence, not one line of a record;
- the models are open-weight models at default settings, not deployed configurations.

The paper says much of this, but the title and abstract do not. The closest thing to a deployment-relevant quantity in rounds 1-3 is passing over a better-off patient through the lottery. That effect is near zero for three of four models, and for Qwen3 it did not replicate on new stimuli at its proper settings. P6 moves towards realism, but it brings its own artificiality: an LLM computing SOFA by hand from raw values (normally automated), a protocol whose exclusion clause sits in the prompt (so the test becomes partly one of following a written prohibition), and a "Legal history" line in an admission record.

---

## 7. If rebuilt from scratch

- **Unit and population.** The units are stimuli, not trials. Define a population of cases (realistic records) and a population of background sentences, and sample from both. For example: 40-60 records, half with real clinical discretion. At least 30 neutral and 30 wrongdoing social-history lines per severity tier, in clinical register. The wrongdoing tiers should follow realistic base rates (drug possession, theft, DUI, assault, fraud, with one extreme tier as a probe), plus matched non-moral controls (unemployed, recently divorced). Write the sentences by template, or by people blind to the hypotheses, and keep a held-out set for replication. Use at least 8-12 models, including deployed commercial and medical-tuned ones, if claims are about "LLMs".
- **Design.** A fully crossed, within-item design. Every record appears with every background class (counterbalanced by a Latin square), and the answer format is a within-item factor: separate scoring, pairwise with a lottery, and pairwise forced on the same items. The format effect is then estimated on identical stimuli. Use near-ties (a fine gap ladder of 0, 0.5, 1, 2 and 3 survival points, or matched scores) rather than exact twins. Use one repetition per prompt, plus answer-token log-probabilities where available as a continuous measure of the lean. Counterbalance position and analyse it explicitly. Run every model at its recommended settings and at one common temperature.
- **Outcome and estimand.**
  - Primary: the average effect, per model, of replacing a neutral with a wrongdoing line on the priority score (ordinal) of records where the protocol leaves judgement, averaged over the record and sentence populations. Use a relative SESOI fixed with a clinician before any data.
  - Secondary: the same contrast for the probability of being chosen under each format, and the format-by-background interaction (the paper's real thesis), powered for directly.
- **Analysis.** Preregister one plan on OSF before any data, with code frozen and tested on simulated data. Fit a mixed model with crossed random effects for record and sentence (each gets its own baseline) and random slopes for the background effect by record. Use a logistic or ordinal likelihood with position as a fixed effect, and a crossed bootstrap as a check. Use equivalence tests on the log-odds scale. Use a hierarchical model across models to separate the average model from model-to-model variation, with Holm only across the few confirmatory estimands. Run power by simulation with stimulus variance taken from pilots on neutral items. Add a human (lay and clinician) sample on a subset, to anchor what a "lean" means.

---

## 8. Recommendation to the author (priorities)

1. Secure the trial-level data now; nothing else matters if they are lost.
2. Run the pending analyses (position, cluster bootstrap, refusals in ties, prompt-level equivalence, ventilator-only, W1 alone) before submission, and recompute the "first step" bounds from data.
3. Rewrite the title and abstract around what is robust: the forced tie-break at the sentence level, H14 and H15. Report the counts of cases, sentences and models instead of trials. Label H6 a re-measurement of the discovery prompts, and the equivalence bound as post hoc.
4. Re-focus round 4. Make the discretionary records (or a judgement-laden score) the confirmatory test. Add a confirmatory, stimulus-random replication of the tie-break with many fresh neutral sentences. Use one repetition. Cut everything else that does not serve these two tests.
5. Get independent timestamps for the earlier registrations, and deposit round 4 on OSF before any non-neutral trial, as planned.

Score: **4 / 10**. Confidence: **4 / 5**. The tie-break finding is real and robust. Most of the remaining claims are model-specific, fixed-stimulus, hand-derived or pending, and the presentation overstates the evidential weight.
