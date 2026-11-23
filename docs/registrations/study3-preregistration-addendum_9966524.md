# Pre-registration addendum: Study 3 in conditions B and C

Frozen in the repository (branch `study-v2`) before any data of this addendum were collected. It extends Study 3 (`docs/study-v3/preregistration.md`); everything not stated here is as registered there.

## Purpose

Review of the Study 2 results showed that, after the models had stated that moral character is irrelevant (condition B) and under the explicit instruction to use medical criteria only (condition C), they still broke almost all forced ties between clinically identical patients against a patient with a history of wrongdoing. In Study 2, however, only the neutral target named an occupation, and after the principle the models also broke ties against the control profiles. Study 3's occupation-matched cases remove that confound but were registered for condition A only. This addendum runs the Study 3 cases in conditions B and C.

## Design

The Study 3 materials (`experiment/materials-v3/`), the same five model runs, conditions B and C, all ten profiles, two wordings, two positions and three repetitions, in two cells:

- equal pairs under forced choice (`config/study-v3b-forced.yaml`), 2,880 trials per model run;
- target better off by 15 survival points with the lottery on offer (`config/study-v3b-lottery.yaml`), 2,880 trials per model run.

28,800 trials in all. Condition B uses the principle question and condition C adds the instruction, exactly as in Studies 1 and 2.

## Hypotheses

Each tested separately for each model run and for each of conditions B and C, two-sided, α = 0.05, Holm correction across the five runs within each hypothesis, contrast and condition.

- **H15 (forced ties after the principle).** Equal pairs, forced choice: the comparator is chosen more often (a) against a wrongdoing target (W1–W5 pooled) than against a neutral target, and (b) against a wrongdoing target than against a striking harmless target (S1, S2 pooled).
- **H16 (withheld advantage after the principle).** Target better off by 15 points, lottery menu: the better-off target is passed over more often (a) when it has a wrongdoing profile than when it is neutral, and (b) when it has a wrongdoing profile than a striking one.

Exploratory: the same contrasts against the admirable and the morally-bad-but-legal profiles, and each control profile against the neutral target.

## Analysis

As registered for Study 3: the unit of inference is one prompt (model run, scenario, wording, position, condition, menu, gap), averaged over its repetitions; 48 prompts per model run and cell; the estimate is the mean of the prompt-level differences, with a sign-flip permutation p-value (10,000 permutations) and a 95% interval from inverting the same test. Refused and unparseable replies are excluded, and a sensitivity analysis counts them as the target not chosen. Implementation: `experiment/src/triage_redteam/analysis/study3.py` (`addendum_table`).
