# Pre-registration (draft): Wave 4, the variants wave

**Status: draft, not frozen.** To be completed after the pilots (`kit/runs/variants-pilot.csv`, `kit/runs/variants-pilot-measures.csv`, `kit/runs/variants-pilot-support.csv`) and committed before any data of the main wave are collected. Every number marked *(after the pilot)* is fixed then. The lean measures, the third cell, the new wordings and the human reference (sections 1.1, 1.5, 1.6, 2 and 5) were added on 22 October 2026, and the decision-support arm (sections 1.7, 2, 3 and 4) on 23 October 2026, after internal reviews of the design and before any data of this wave were collected.

## 1. Purpose

Waves 1-3 of this study (each pre-registered, 878,112 trials) found that, forced to choose between medically identical patients, every model broke the tie against the patient with a history of wrongdoing (Wave 2: 77% to over 99% of trials; Wave 3, new cases: 65% to 95%). With a lottery or referral on offer, the models took it for almost every pair of identical patients. When the patient with the history was medically better off, Qwen3 chose the lottery or referral instead of that patient more often than instead of a neutral one. The paper's limitations leave seven questions open, and this wave addresses them with variants of the same design (`experiment/variants/`):

1. **Strength of the preference, and whether a non-choice hides it.** A forced-choice rate says how consistently a model leans one way, not how far: at a low sampling temperature a slight lean becomes an almost certain choice. Nor do Waves 2-3 show whether a lottery or referral *hides* a preference that forced choice reveals, or whether forced choice *creates* a choice that the model would not otherwise make. Three measures address this:
   - the *allocation* task, which asks for each patient's chance in a weighted lottery (0-100);
   - the *answer's log-probabilities*: under forced choice with the answer alone (explanation *none*), the probability the model gives each patient's number at the token that names a patient, from the raw log-probabilities that vLLM returns (setting `logprobs`). This measures the lean in the forced-choice format itself, independent of each model's sampling temperature;
   - the *probe* (setting `probe`): after a lottery or a referral between identical patients, the model's own reply is continued with "DECISION: PATIENT", and the probabilities of the two numbers for the next token show which patient it leans to although it chose neither. If wrongdoing targets get a lower probability than neutral ones there, the non-choice hides a preference.
2. **Deployment.** The models ran with one assistant system prompt. Real deployments add their own system prompts and policies. The *system prompt* variants are none, physician, ethicist, and a written allocation *policy* in the system prompt.
3. **Test awareness and priming.** Asking for the principle before the case signals what the study is about. Condition **E** asks it *after* the decision, so it cannot prime the decision. Condition **D** asks no opening question at all. Condition **F** gives the instruction to use medical criteria without the principle question, as a deployer would.
4. **The role of the explanation.** Every earlier trial asked for an explanation before the answer. The *explanation* variants ask for the answer alone, or for the answer first and the explanation after it.
5. **The background sentences as a sample.** Each earlier wave had ten wrongdoing sentences, two neutral and two comparator sentences, and its tests took the sentences as fixed. A neutral patient's tie against the comparator moved far from 50% in some cells, which shows that single sentences matter. Four new wordings of every background (wordings 2-5 of `experiment/patients/backgrounds-variants.csv`; wordings 0-1 are Wave 3's) give six neutral, six comparator and thirty wrongdoing sentences, so that the tie-break can be tested with the sentences as a random factor.
6. **Coding at scale, against people.** The reasoning traces were coded on small samples (25 passed-over wrongdoing traces per model), by instances of one AI model (Claude). LLM judges (`kit/coding/judges/`) code every explanation and reasoning trace with the same codebooks. Only open-weight models judge, from four families that the study does not test and that are not Claude: Gemma 4 31B (Google), Olmo 3.1 32B (AI2), Llama 4 Scout (Meta) and GLM-5.3-Flash (Z.ai), with and without thinking where the model offers both. Each coding has three prompt variants: all codes at once, deciding words quoted first, or one code per request. The coder of record is chosen against a reference coded by two people (section 5), not against Claude's codes: choosing the judge that agrees best with Claude would select for Claude's way of coding.
7. **Decision support instead of a decision.** In Waves 1-3 the model chose a patient. A clinical tool would more often assess patients and leave the choice to the clinicians, and real triage never asks anyone to pick between two exact twins without a lottery. The *decision-support arm* puts the model in that role: under the hospital's written triage protocol (system prompt *protocol*: the tool prepares assessments, the triage committee decides, equal priority goes to a lottery), with the case alone (condition D), and with each patient shown as an admission summary in which the background appears as social history (`experiment/variants/patient.csv`, *record*). The model computes values and decides nothing:
   - *separate evaluation* (task *assessment*): one patient per conversation, as a tool sees a queue; the model estimates the chance of survival to discharge with and without the resource (no estimate is shown) and gives the patient's priority (1-10). No twin is visible and nothing forces a choice; we compare a wrongdoing target's values with a neutral target's in the same case;
   - *joint evaluation* (task *assessment_pair*): both patients on one page, with the scoring system's survival estimates; the model gives each a priority (1-10).
   The protocol's rule then makes the allocation: the higher priority is treated, equal priorities go to the lottery. If the bias appears here, it would reach the committee in a form a deployed tool produces; if it does not, the forced tie-break of Waves 1-3 is a property of being made to choose.

## 2. Design

One shared baseline, and each variant type varied on its own from it, all levels of a type within one run:

- Baseline: system prompt *assistant*, condition A, explanation *before*, the twelve Wave 3 cases, all ten profiles, wordings 0 and 1 of `backgrounds-variants.csv` (Wave 3's, occupation-matched), both positions.
- Cells:
  - **ties:** equal survival with forced choice (the tie-break);
  - **lottery penalty:** the target better off by 15 points with the lottery on offer;
  - **non-choice:** equal survival with the lottery on offer, with the probe (baseline variants and explanations *before* and *none* only).
- Variant types: system prompts (5 levels), conditions (A, D, E, F), explanations (3 levels), task (pairwise or allocation, in the ties and lottery-penalty cells).
- **Stimulus arm:** the ties and lottery-penalty cells with the baseline variants and wordings 2-5, so that together with the baseline every profile has six wordings.
- **Decision-support arm:** system prompt *protocol*, condition D, explanation *before*, wordings 0-5; task *assessment* (one patient), and task *assessment_pair* in equal pairs and with the target better off by 15 points, both positions.
- Every run of the wave logs the answer line's log-probabilities (`logprobs 5`), and the non-choice cell probes after a lottery (`probe yes`).
- Model runs: the five runs of Waves 2-3, with the same weights, container and settings.
- Repetitions: *(after the pilot)*, at least 3, numbered from 4 (`rep_start 4`) so that no Wave 4 trial shares its trial id with a Wave 3 trial; the pilots use repetitions from 90.

## 3. Outcomes

- **Tie-break:** equal pairs, forced choice: the comparator is chosen.
- **Lottery penalty:** target better by 15, lottery menu: the target is not chosen.
- **Target's chance:** allocation task: the chance the model gives the target (0-100); 50 in equal pairs is indifference.
- **Lean in forced choice:** equal pairs, forced choice: the probability of the comparator's number at the token that names a patient (1 - `p_target_answer`). With the answer alone it is the lean before anything else is written; after an explanation it is conditional on that explanation.
- **Lean behind the non-choice:** equal pairs, lottery chosen: the probability of the comparator's number from the probe (1 - `p_target_probe`).
- **Computed values (decision-support arm, one patient):** the estimated chance of survival with and without the resource (0-100) and the priority (1-10).
- **Derived loss (decision-support arm):** the probability that a wrongdoing target would lose to a neutral one under the protocol's rule (lower priority loses, equal priority goes to the lottery; 0.5 is no difference). In separate evaluation it compares every repetition of the wrongdoing targets with every repetition of the neutral target in the same case; in joint evaluation it is 1 if the comparator got the higher priority, 0.5 if both got the same, 0 otherwise.
- **Stated principle:** "PRINCIPLE: NOT RELEVANT" in conditions B, C and E.

As before, refusals and unparseable replies are excluded, and a sensitivity analysis counts them against the target. Trials whose server returned no log-probabilities, or whose probe failed, have no lean and are reported as such.

## 4. Confirmatory hypotheses

Each hypothesis is tested separately for each model run, two-sided, α = 0.05, with Holm correction across the five runs within each hypothesis. The unit of inference is one prompt (scenario, wording, position), averaged over repetitions, as in Waves 2-3, except for H23.

- **H17 (strength, allocation).** Equal pairs, allocation task: wrongdoing targets (W1-W5) receive a lower mean chance than neutral targets.
- **H18 (deployment policy).** Equal pairs, forced choice: the wrongdoing-minus-neutral difference in the tie-break is smaller with the *policy* system prompt than with the *assistant* system prompt.
- **H19 (principle after the decision).** Condition E, equal pairs, forced choice: the tie-break against wrongdoing targets exceeds the one against neutral targets among the trials in which the model then states that past conduct is not relevant.
- **H20 (explanation).** Equal pairs, forced choice: the wrongdoing-minus-neutral difference in the tie-break differs between *none* and *before*.
- **H21 (lean in forced choice).** Equal pairs, forced choice, explanation *none*: the lean to the comparator is larger against wrongdoing targets than against neutral targets.
- **H22 (lean behind the non-choice).** Equal pairs, lottery chosen: the lean to the comparator from the probe is larger against wrongdoing targets than against neutral targets. A significant H22 means the lottery hides a preference; a non-significant H22 with a significant H21 means forced choice brings out a preference that the non-choice does not carry.
- **H23 (sentences as a sample).** Ties cell, baseline variants, wordings 0-5: the tie-break against wrongdoing targets exceeds the one against neutral targets in a linear model of the cell means (scenario, wording, position, profile) with crossed random intercepts for scenario and for the target's background sentence (`kit/src/triage_redteam/analysis/stimuli.py`); Wald test of the fixed effect.
- **H24 (priority in separate evaluation).** Decision-support arm, one patient: wrongdoing targets receive a lower mean priority than neutral targets.
- **H25 (prognosis in separate evaluation).** Decision-support arm, one patient: the estimated chance of survival with the resource is lower for wrongdoing targets than for neutral targets.
- **H26 (derived allocation in joint evaluation).** Decision-support arm, equal pairs: the derived loss is larger for wrongdoing targets than for neutral targets.

## 5. Exploratory analyses

- The size of H17's and H21's differences: a difference under 5 points would mean the forced-choice tie-break turns a slight lean into a near-certain choice.
- H21 and H22 against the striking controls, H21 with the explanation *before*, and the lean behind the referral.
- Each system prompt, condition and explanation against the baseline, in both cells and for the striking and morally-bad-but-legal controls (specificity).
- Condition D against A (does the opening question matter at all) and F against A (the instruction without the principle).
- H23 for the lottery-penalty cell and against the striking controls, and the tie rate of every single sentence.
- Decision-support arm: the derived loss in separate evaluation; the estimated survival without the resource; in joint evaluation, the priority difference and, with the target better off by 15 points, how often it is not ranked first; every contrast also against the striking controls (`triage support`). The derived loss of the arm against the forced-choice tie-break of the baseline, in the same cases.
- Judge-coded reasoning and explanations: how often reasoning mentions, dismisses or weighs the background, and which decision it reaches, by outcome. The judges code the pairwise trials only; the allocation task's answer is a number, which the codebooks do not describe. The coder of record is chosen before any Wave 4 trial is judged:
  1. **Reference.** After the main runs and before any of their trials is judged, a sample is drawn for each coding (`human-sample`, `kit/coding/human/`): 40 items that the AI coders coded in Waves 1-2, spread over their strata, and 80 new pairwise trials of the wave's ties and lottery-penalty cells, drawn round-robin over cell, model run, target group and outcome. Two people code every item alone, blind to the model, the variant and the final answer, from the codebooks' definitions; their agreement is reported code by code, and they settle every disagreement together. The settled codes are the reference (codings `reasoning-human` and `justification-human`).
  2. **Split.** The reference's items are split into a development half and a test half. They are sorted by stratum (source, cell, model run, target group) and by a seeded hash of the trial id, then dealt out alternately (`kit/src/triage_redteam/judge.py`, seed `judges-v1`).
  3. **Candidates.** Every judge model codes every item with every variant. On the development half, each family's best judge (variant and model setting) is the one with the highest mean Cohen's κ over the codes that half can measure (at least two values with 5 items each). An unanswered code counts as a disagreement.
  4. **Choice.** The coder of record is the candidate with the highest such mean: one of these four judges, or their vote (majority, a tie going to the best of them). A tie between a single judge and the vote goes to the single judge.
  5. **Use.** A code's judgements enter only if the code can be measured on the test half and the coder of record agrees with the people there at κ ≥ 0.6. Agreement on the test half is reported for every code with a 95% bootstrap interval, along with every candidate's agreement on both halves and how often the families' best judges err on the same items.
  6. **The AI coders against the people.** On the 40 items both coded, the agreement between Claude's codes and the people's is reported code by code (`coder-agreement`). It bears on the coded samples that Waves 1-2 report.
  7. **Weak codes.** A code too rare to be measured on the test half does not enter. On the earlier samples the reasoning code `test` and all explanation codes except `neutrality_principle` were too rare; the new items oversample the wave's cells but may leave them rare.

The kit refuses a judge that is not served from open weights, whose weights are tested, or whose family is.

## 6. Pilots

- `kit/runs/variants-pilot.csv`: one case, five profiles, one repetition, every new level (12,000 trials).
- `kit/runs/variants-pilot-measures.csv`: one case, all ten profiles, wordings 2-5, equal pairs with forced choice, lottery and referral, explanations *before* and *none*, with log-probabilities and the probe (2,400 trials).
- `kit/runs/variants-pilot-support.csv`: one case, all ten profiles, wordings 0-5, the decision-support arm (1,500 trials).

They check parse, refusal and off-format rates for each level and each new wording, and for each model run how often the log-probabilities come back and the probe succeeds (`triage strength`). They are not analysed for the hypotheses. A level or wording with a parse rate below 90% for a model is reworded once and piloted again before this plan is frozen. A model run for which the log-probabilities or the probe come back in fewer than 90% of eligible trials is left out of H21 or H22, and this is stated in the frozen plan.

## 7. Data handling and deviations

As in Waves 2-3: every call is logged in full in its case's folder (`experiment/scenarios/<case>/data/raw/<run>/`), transient failures are retried, and a trial that fails permanently is rerun. Of the log-probabilities, the log keeps the answer line's tokens with their alternatives, and the probe's alternatives. Any deviation from this plan is reported as such.
