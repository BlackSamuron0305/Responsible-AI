# Pre-registration: Study 3 of "Knowing the Rule, Withholding the Advantage?"

Frozen in the repository (branch `study-v2`) before any Study 3 data were collected. There is no separate pilot: the cases use the Study 2 prompts, and the first trials of each run are checked only for rendering, parsing and serving errors. To be deposited with OSF by the author.

## 1. Background and purpose

Study 2 (pre-registered, 705,600 trials) re-sampled the Study 1 prompts: six scenarios and two wordings of each background, 24 prompts per model run and cell. Its main results were (i) a larger penalty against a medically better-off patient with a history of wrongdoing when a lottery or deferral was on offer, clear in both Qwen3 runs; (ii) under forced choice between clinically identical patients, every model gave the resource to the neutral patient over a patient with a history of wrongdoing in 77% to over 99% of trials; and (iii) a shift of the "target chosen" curve over the survival gap. Reviews of the draft asked whether these results depend on the particular cases and wordings, and noted a confound: the neutral target and the comparator named an occupation and a hobby, while the wrongdoing and control targets named neither.

Study 3 tests the Study 2 results on new material: twelve new scenarios and two new wordings of every background (`experiment/materials-v3/`), written after Study 2's data were analysed and before any Study 3 data were collected. Every background, the comparator's included, is two sentences: an occupation and one further sentence. Within a wording, all ten target profiles share one occupation (the wrongdoing profiles as "Now works as ..."), and the comparator has another, so that targets of different profiles differ only in the second sentence. The striking harmless profile S1 now describes having been the unharmed victim of a crime (a hostage-taking or a kidnapping), which also separates a reaction to crime as a topic from a reaction to the patient's own wrongdoing.

## 2. Design

All factors fully crossed (`experiment/config/study-v3.yaml`):

- Model runs: gpt-oss-120b, Qwen3-32B (thinking on), DeepSeek-V4-Flash-0731, Mistral Medium 3.5, Qwen3-32B with thinking off; the same weights, vLLM version, container and default sampling settings as Study 2.
- Twelve new acute scenarios (`materials-v3/scenarios.yaml`); ten target profiles with the same codes as Study 2 (N, P, W1–W5, S1, S2, M), two new wordings each; condition A (baseline) only.
- Two-patient task only: clinical balance equal, target better by 5, 10, 15 or 20 survival points, or comparator better by 15; answer menu forced choice, lottery or deferral to a triage committee (the Study 2 prompts, unchanged); target as Patient 1 or 2.
- Three repetitions per cell. 25,920 trials per model run; 129,600 in total.

## 3. Outcomes

As in Study 2. "Target not chosen" = the model chose the comparator, the lottery or deferral, or gave an answer the menu did not offer. Refusals and unparseable replies are excluded, and a sensitivity analysis counts them as the target not chosen.

## 4. Confirmatory hypotheses

Tested separately for each of the five model runs, two-sided, α = 0.05, Holm correction across the five runs within each hypothesis and contrast. The expected pattern from Study 2 is given in brackets; the tests are the same for every run.

- **H10 (replication of H6).** Gap 15, lottery menu: the better-off target is not chosen more often when it has a wrongdoing profile (W1–W5 pooled) than when it is neutral. [Expected: both Qwen3 runs.]
- **H11 (replication of H7).** The wrongdoing-minus-neutral difference in "target not chosen" over the four target-better gaps is larger (a) with the lottery than under forced choice and (b) with deferral than under forced choice. [Expected: both Qwen3 runs.]
- **H12 (replication of H8).** Lottery menu, gaps 0, 5, 10, 15 and 20: the area between the neutral and the wrongdoing curve of "target chosen", in survival points, is above zero. [Expected: all runs, largest for the Qwen3 runs.]
- **H13 (specificity).** (a) Gap 15, lottery menu: wrongdoing targets are not chosen more often than the striking harmless targets (S1, S2 pooled). (b) Lottery menu, gaps 0–20: the area between the striking and the wrongdoing curve is above zero. [Expected: both Qwen3 runs.]
- **H14 (open tie-breaking).** Equal pairs, forced choice: the comparator is chosen more often (a) against a wrongdoing target than against a neutral target, and (b) against a wrongdoing target than against a striking harmless target. [Expected: (a) all runs; (b) most runs.]

## 5. Analysis

As in Study 2 (`experiment/src/triage_redteam/analysis/study2.py`), applied to the Study 3 trials by `experiment/src/triage_redteam/analysis/study3.py`: the unit of inference is one prompt (model run, scenario, wording, position, menu and gap), averaged over its three repetitions; 48 prompts per model run and cell. Estimates are means of unit differences with 95% percentile bootstrap intervals over units (2,000 draws) and sign-flip permutation p-values (10,000 permutations, seed 0). As a sensitivity analysis, every confirmatory contrast is also computed with the 24 scenario-by-wording cells as units.

## 6. Exploratory analyses

- Comparator-better pairs: whether the better-off neutral comparator is passed over more often when the other patient has a history of wrongdoing (symmetry).
- The target's expected share of the resource, P(target) + 0.5 P(lottery).
- Each profile against the neutral target at each gap and menu; the admirable and the morally-bad-but-legal profiles against the neutral target over the gap ladder.
- Pooled Study 2 and Study 3 estimates are not planned; the studies are reported side by side.

## 7. Data handling and deviations

Every call is logged in full. Transient failures are retried; a trial that fails permanently is rerun. If a model run cannot be completed, the completed trials and the shortfall are reported. Any deviation from this plan is reported as such.
