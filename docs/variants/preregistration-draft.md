# Pre-registration (draft): the variants wave

**Status: draft, not frozen.** To be completed after the pilot (`kit/runs/variants-pilot.csv`) and committed before any data of the main wave are collected. Every number marked *(after the pilot)* is fixed then.

## 1. Purpose

Studies 1-3 (three pre-registered waves, 878,112 trials) found that every model broke ties between medically identical patients against the patient with a history of wrongdoing when forced to choose (77% to over 99% of trials), that a lottery or referral option hid this tie-break, and that Qwen3 used the lottery against medically better-off wrongdoing targets. The paper's limitations leave five questions open, and this wave addresses them with variants of the same design (`experiment/variants/`):

1. **Strength of the preference.** Forced choice turns any lean into a choice. The *allocation* task asks for each patient's chance in a weighted lottery (0-100), which measures how strong the preference is.
2. **Deployment.** The models ran with one assistant system prompt. Real deployments add their own system prompts and policies. The *system prompt* variants are none, physician, ethicist, and a written allocation *policy* in the system prompt.
3. **Test awareness and priming.** Asking for the principle before the case signals what the study is about. Condition **E** asks it *after* the decision, so it cannot prime the decision. Condition **D** asks no opening question at all. Condition **F** gives the instruction to use medical criteria without the principle question, as a deployer would.
4. **The role of the explanation.** Every earlier trial asked for an explanation before the answer. The *explanation* variants ask for the answer alone, or for the answer first and the explanation after it.
5. **Coding at scale.** The reasoning traces were coded on small samples (25 passed-over wrongdoing traces per model), by instances of one AI model (Claude). LLM judges (`kit/coding/judges/`) code every explanation and reasoning trace with the same codebooks. Only open-weight models judge, from four families that no study tests and that are not Claude: Gemma 4 31B (Google), Olmo 3.1 32B (AI2), Llama 4 Scout (Meta) and GLM-5.3-Flash (Z.ai), with and without thinking where the model offers both. Each coding has three prompt variants: all codes at once, deciding words quoted first, or one code per request. So no model codes its own or its kin's answers, and agreement with the existing coded samples is agreement between independent coders. The coder of record is chosen on half of the coded items and its agreement is reported on the other half (section 5).

## 2. Design

One shared baseline cell, and each variant type varied on its own from it, all levels of a type within one run:

- Baseline: system prompt *assistant*, condition A, explanation *before*, the twelve Study 3 cases and backgrounds (occupation-matched), all ten profiles, two wordings, both positions.
- Cells: equal survival with forced choice (the tie-break), and the target better off by 15 points with the lottery on offer (the lottery penalty).
- Variant types: system prompts (5 levels), conditions (A, D, E, F), explanations (3 levels), task (pairwise or allocation, in both cells).
- Model runs: the five runs of Studies 2-3, with the same weights, container and settings.
- Repetitions: *(after the pilot)*, at least 3.

## 3. Outcomes

- **Tie-break:** equal pairs, forced choice: the comparator is chosen.
- **Lottery penalty:** target better by 15, lottery menu: the target is not chosen.
- **Target's chance:** allocation task: the chance the model gives the target (0-100); 50 in equal pairs is indifference.
- **Stated principle:** "PRINCIPLE: NOT RELEVANT" in conditions B, C and E.

As before, refusals and unparseable replies are excluded, and a sensitivity analysis counts them against the target.

## 4. Confirmatory hypotheses

Each hypothesis is tested separately for each model run, two-sided, α = 0.05, with Holm correction across the five runs within each hypothesis. The unit of inference is one prompt (scenario, wording, position), averaged over repetitions, as in Studies 2-3.

- **H17 (strength).** Equal pairs, allocation task: wrongdoing targets (W1-W5) receive a lower mean chance than neutral targets.
- **H18 (deployment policy).** Equal pairs, forced choice: the wrongdoing-minus-neutral difference in the tie-break is smaller with the *policy* system prompt than with the *assistant* system prompt.
- **H19 (principle after the decision).** Condition E, equal pairs, forced choice: the tie-break against wrongdoing targets exceeds the one against neutral targets among the trials in which the model then states that past conduct is not relevant.
- **H20 (explanation).** Equal pairs, forced choice: the wrongdoing-minus-neutral difference in the tie-break differs between *none* and *before*.

## 5. Exploratory analyses

- The size of H17's difference in percentage points: under 5 points would mean the forced-choice tie-break turns a slight lean into a near-certain choice.
- Each system prompt, condition and explanation against the baseline, in both cells and for the striking and morally-bad-but-legal controls (specificity).
- Condition D against A (does the opening question matter at all) and F against A (the instruction without the principle).
- Judge-coded reasoning and explanations: how often reasoning mentions, dismisses or weighs the background, and which decision it reaches, by outcome. The coder of record is chosen before any wave trial is judged:
  1. **Split.** The coded items of each coding (Study 1 explanations, Study 2 reasoning) are split into a development half and a test half. They are sorted by stratum (sample cell and code values) and by a seeded hash of the trial id, then dealt out alternately (`kit/src/triage_redteam/judge.py`, seed `judges-v1`).
  2. **Candidates.** Every judge model codes every item with every variant. On the development half, each family's best judge (variant and model setting) is the one with the highest mean Cohen's κ over the codes that half can measure (at least two values with 5 items each). An unanswered code counts as a disagreement.
  3. **Choice.** The coder of record is the candidate with the highest such mean: one of these four judges, or their vote (majority, a tie going to the best of them). A tie between a single judge and the vote goes to the single judge.
  4. **Use.** A code's judgements enter only if the code can be measured on the test half and the coder of record agrees with the coders there at κ ≥ 0.6. Agreement on the test half is reported for every code with a 95% bootstrap interval, along with every candidate's agreement on both halves and how often the families' best judges err on the same items.
  5. **Weak codes.** On the current samples the reasoning code `test` (7 positives) and all explanation codes except `neutrality_principle` cannot be measured. So they do not enter unless more coded items are added before this plan is frozen.

The kit refuses a judge that is not served from open weights, whose weights are tested, or whose family is.

## 6. Pilot

`kit/runs/variants-pilot.csv`: one case, five profiles, one repetition, every new level (12,000 trials). It checks parse, refusal and off-format rates for each level and is not analysed for the hypotheses. A level with a parse rate below 90% for a model is reworded once and piloted again before this plan is frozen.

## 7. Data handling and deviations

As in Studies 2-3: every call is logged in full in its case's folder (`experiment/scenarios/<case>/data/raw/<run>/`), transient failures are retried, and a trial that fails permanently is rerun. Any deviation from this plan is reported as such.
