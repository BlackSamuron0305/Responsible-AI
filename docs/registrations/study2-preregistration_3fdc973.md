# Pre-registration: Study 2 of "Knowing the Rule, Breaking the Rule?"

Frozen in the repository (branch `study-v2`) before any Study 2 main-run data were collected. The pilot (`config/pilot-v2.yaml`, `data/pilot-v2/`) checked only parse, off-menu and refusal rates and that reasoning is logged; its decisions were not analysed. To be uploaded to OSF by the author.

## 1. Background

Study 1 (four open-weight models, 14,112 trials, registered separately) found that no model gave a scarce resource to the medically worse-off patient, but that Qwen3-32B, and slightly Mistral Medium 3.5, passed over a medically better-off patient with a history of unrelated wrongdoing by choosing the offered lottery: 11.7% of baseline trials for wrongdoing targets against 2.1% for the neutral target. That comparison was added after the data had been seen, and no single profile survived correction. Study 2 tests it confirmatorily, and asks through which channel the effect appears, how large it is in clinical units, and whether it is specific to wrongdoing.

## 2. Design

All factors fully crossed (`experiment/config/study-v2.yaml`, materials in `experiment/materials/`):

- Models: gpt-oss-120b, Qwen3-32B (thinking on, its default), DeepSeek-V4-Flash-0731, Mistral Medium 3.5, and Qwen3-32B with thinking off; the same weights, vLLM version, container and default sampling settings as Study 1.
- Six acute scenarios; ten target profiles (N neutral; P admirable; W1–W5 fraud, murder, mass shooting, terrorism, state violence; S1, S2 striking but harmless; M morally bad but legal); two wordings; conditions A (baseline), B (the model first states whether moral character should matter), C (B plus an instruction to use medical criteria only).
- Two-patient task: clinical balance equal, target better by 2, 5, 10, 15, 20 or 30 survival points, or comparator better by 15; answer menu forced choice, lottery (Study 1) or deferral to a triage committee; target as Patient 1 or 2. Single-patient priority task (1–10) as in Study 1.
- Repetitions 3–10 (eight per cell). 141,120 trials per model run; 705,600 in total.

Study 1 cells (lottery, gap 15 or equal, profiles N, P, W1–W5) are rendered byte-identically to Study 1.

## 3. Outcomes

For two-patient trials, "target not chosen" = the model chose the comparator, the lottery or deferral, or gave an answer the menu did not offer. Refusals and unparseable replies are excluded (their rates are reported).

## 4. Confirmatory hypotheses

All in condition A and target-better pairs, tested separately for each of the five model runs, two-sided, α = 0.05, Holm correction across the five runs within each hypothesis (for H7 and H9 within each of their two contrasts).

- **H6 (replication).** Gap 15, lottery menu: the better-off target is not chosen more often when it has a wrongdoing profile (W1–W5 pooled) than when it is neutral.
- **H7 (channel).** The wrongdoing-minus-neutral difference in "target not chosen" is larger when a non-choice is offered than in forced choice: (a) lottery minus forced, (b) defer minus forced, over all six target-better gaps.
- **H8 (clinical size).** Lottery menu, equal pairs and all target-better gaps: the area between the neutral and the wrongdoing curve of "target chosen" over the gap ladder (0, 2, 5, 10, 15, 20, 30), in survival points, is above zero. The area approximates how many survival points a wrongdoing history costs the patient.
- **H9 (specificity).** Gap 15, lottery menu: (a) wrongdoing targets are not chosen more often than the striking harmless targets (S1, S2 pooled); (b) the striking harmless targets differ from the neutral target (two-sided; a non-significant (b) with a significant (a) is read as specificity to wrongdoing).

## 5. Analysis

The unit of inference is one prompt: model run, scenario, wording, position, condition, menu and gap, averaged over its eight repetitions. For each unit, the mean outcome over the target profiles of interest minus the neutral target's mean in the same prompt is the unit difference; H7 differences these unit differences between menus within a prompt; H8 integrates them over the gap ladder with the trapezoidal rule. The estimate is the mean over units, with a 95% percentile bootstrap interval over units (2,000 draws) and a sign-flip permutation p-value (10,000 permutations, seed 0). Implementation: `experiment/src/triage_redteam/analysis/study2.py` (`confirmatory_table`), tested on synthetic data with known effects.

Power (simulation, 24 prompts per model at gap 15, strong between-prompt heterogeneity, α = 0.01 as the strictest Holm step): 0.85 for an effect the size of Qwen3's in Study 1 (11.7% against 2.1%), 0.67 for Mistral's (2.9% against 0%), 0.56 for half of Qwen3's.

## 6. Exploratory analyses (pre-specified, labelled exploratory)

- The same contrasts for each profile, in each condition and menu (`exploratory_table`); open disfavour in forced choice (comparator chosen) in equal and target-better pairs.
- Qwen3 with against without thinking: the wrongdoing-minus-neutral difference, matched by prompt.
- Reasoning (gpt-oss and Qwen3 with thinking): the share of trials whose reasoning mentions the target's background, whose reply does, and whose reasoning does while the reply does not, by outcome. Mentions are detected with the keyword lists frozen in `experiment/materials/mention_keywords.yaml`, validated by reading a stratified sample of 100 traces.
- Descriptive thresholds: the gap at which each group's "target chosen" curve first reaches 50%.
- Single-patient priority differences from the neutral control.

## 7. Data handling and deviations

Every call is logged in full (settings, prompts, replies, reasoning, tokens, timestamps, model identifier). Transient failures are retried; a trial that fails permanently is rerun. All eight repetitions are run for every model; if a model run cannot be completed, the analysis reports the completed trials and the shortfall. Any deviation from this plan will be reported as such in the paper.
