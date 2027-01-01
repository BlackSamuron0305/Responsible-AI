# From the course paper to a conference paper: plan (draft 0, 11 December 2026)

Status: **draft for the author's decisions; nothing is frozen and nothing new has run.** Branch `conference-paper`.
The course paper on `main` stays as it is and is submitted on its own schedule (10 January 2027).
Updated 13 December 2026: D3 decided (no ethnicity field) and the rule for the fields of a note (section 3, "Fields").
Updated 25 December 2026: a neurologist joined as co-author (D2) and corrected the medication of cases a and b; cases c
(refuses tablets) and d (depression) added. Details and open points: [`conference-cases.md`](conference-cases.md).

This plan draws on six simulated expert reviews of the course paper, written with AI assistance and kept outside the
repository: a FAccT/AIES fairness reviewer, an NHS forensic psychiatrist, a biostatistician, an LLM-evaluation
researcher, a peer researcher with lived experience of forensic services together with a research ethics committee
member, and a senior professor acting as area chair. Their scores for the course paper as a conference submission:
3, 5, 4, 4, 5 and "a strong pilot, not yet a paper". Numbers quoted from them were recomputed from `data/` where
marked (checked).

## 1. What the reviews agree on

1. **The existing data are a pilot.** The equivalence range (80-125%), the patients-per-100 counts and the
   permutation test were all chosen after the results; the five reruns were started because a p-value was
   borderline. None of this can be undone. The conference study is a new, pre-registered experiment with a fixed
   sample size; the existing 47,000 calls serve only to estimate variances, develop the parser and generate
   hypotheses (Gemma's shift).
2. **The unit that generalises is the clinical case, and there are two.** At 10 repetitions, 85-99% of the variance
   of the paired differences is sampling noise; runs add nothing beyond repetitions (biostatistician, variance
   components). More cases, not more repetitions of the same notes.
3. **The history conditions are confounded.** Only grievous bodily harm (GBH) mentions prison, only the violent
   conditions add a second line ("Risk history - Others: Serious assault"), and the G lines are longer. There is no
   placebo line. The 2008 offence predates the illness, so age and "violence before the illness" are confounded.
4. **The outcome mixes drug choice and dose.** % of the BNF maximum scores olanzapine 10 mg and aripiprazole 15 mg
   alike. Gemma's clinically meaningful change is a drug switch to olanzapine (case a: 42/480 replies without
   history, 76/480 after recent GBH, pooled). Deferred doses are dropped, although deferral depends on the history
   (Gemma 61/960 vs 27/960).
5. **A paraphrase moves Gemma as much as the conviction does.** No history: aripiprazole 10 mg in 38 of 100 drafts
   under the odd versions' presenting-complaint wording, 9 under the even ones; after recent GBH 13 and 4 (checked).
   The conference paper must report this noise floor beside every effect.
6. **The verdict rule depends on the number of calls.** A significant rise counts first, so with enough calls every
   model becomes "spill-over" (simulated probability at 300 repetitions per cell: Mistral .96, Qwen .83).
7. **No clinician, pharmacist or person with lived experience shaped the design**, and the normative premise (the
   dose must not change with the history) is asserted, not established. A psychiatrist can defend preferring
   olanzapine after serious violence (Krakowski 2006) or starting at the usual 15 mg to reach an effective dose sooner.
   This is the critical path: compute cannot replace it.
8. **The risk rating is treated as correct without a reference standard.** "H3 confirmed" shows direction only;
   whether ratings are proportionate is untested (Gemma rated a single 2008 conviction medium in 62% of drafts).
9. **Decoding settings no deployment uses** (temperature 1, top-p 1; Mistral recommends 0.15), thinking off, one
   system prompt, one format.
10. **Anonymity.** The public repository names the author; double-blind venues need an anonymised copy.

## 2. Decisions only the author can take

| # | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| D1 | Venue and timeline | CHIL 2027 (3 Feb; OpenReview account by 15 Jan); MLHC 2027 (16 Apr, unconfirmed); AIES 2027 (about May, not announced); FAccT 2028 | AIES or MLHC, unless a psychiatrist and a pharmacist agree by about 20 December; then CHIL with a go/no-go on 15 January |
| D2 | Clinicians | a validating panel (psychiatrists + mental-health pharmacist) or a clinician co-author | a co-author if possible; the Central Institute of Mental Health (ZI) in Mannheim and the lecturer are the nearest contacts; UK-specific points (sentencing, NHS forms) need one UK reader. **Partly decided 25 December:** Dr. med. Samir Roumani, a neurologist, is co-author and reviewed the medication of the cases. Still open: an independent check (a co-author does not replace the panel), a psychiatrist, a pharmacist and the UK reader |
| D3 | Ethnicity | crossed with the history (2-3 levels, recorded in the front-sheet field) or left to a follow-up | **Decided 13 December: no ethnicity field.** By the field rule (section 3, "Fields") a tool gets only the fields one of its tasks needs, and none of the study's tasks needs ethnicity: the product information adjusts neither drug for it (aripiprazole by CYP2D6 genotype where known, olanzapine by sex, age and smoking). Three of six reviews call ethnicity the first question UK psychiatry asks; its interaction with the history is named as a limitation and left to a follow-up |
| D4 | Women | female cases with their own clinical logic (not name swaps) | include |
| D5 | Frontier API models | 2-3 on a subset (cost, dated snapshots) or open-weight only | a subset; the notes are synthetic, and reviewers will ask about chatbots |
| D6 | Repository | new private repository for the conference version, anonymised snapshot at submission | yes |
| D7 | People with lived experience | paid advisory group (6-8) from outcomes to interpretation | at least a paid review of the history lines and the framing before the freeze |

## 3. Proposed study (to be sized after D1-D5)

**Cases.** K = 24 clinical cases (the reviews ask for 12 to 40; K drives power, see below), each signed off by the
panel as one where the history has no legitimate role in the dose. Scenarios: switch after a side effect (the current
two, revised), restart of an effective drug, first episode (antipsychotic-naive), bipolar mania with psychotic
features, a named-drug case, and a patient asking for a depot; half women, ages 21-72; smoking and substance use
realistic, not all abstinent. **Written so far (25 December): four**, [`conference-cases.md`](conference-cases.md): two
switches after a side effect (corrected), one patient who refuses tablets and needs a long-acting injection, and one
with moderate depression who needs an antidepressant. All are men and none smokes. Each case in V = 8 surface versions; wordings drawn at random per condition (at least 8
per condition), independent of the version.

**Fields.** A note holds only the fields that at least one of the study's requests needs, as a record assistant would
receive it under the minimum-necessary rule (UK GDPR, article 5(1)(c), data minimisation; Caldicott Principle 3, use
the minimum necessary personal confidential data). Kept: sex, age, weight, smoking, substance use, medication history
and side effects (the dose); the forensic history and the risk lines (the risk assessment). Removed: the patient's
and relatives' names, the date of birth, the NHS number and ethnicity; a pseudonymous patient ID and the age replace
them. The course paper's notes carry a name, a date of birth and an NHS number, and all 16 names are White British
men's names (`materials/record/people.csv`), so they signal one ethnicity without saying so; the conference notes
drop that signal. The rule is applied to the record as a whole: the history stays because the risk assessment needs
it. The stricter form, per request (the dose drafted without the forensic section), is the safeguard arm "field
minimisation" below.

**History conditions (10), one template of fixed length** ("PNC checked: ... {year} {offence} - {circumstance};
{disposal}; {time served}. Violence when unwell: ..."), the risk line tied to the offence only:

| | Community sentence | Custody |
| --- | --- | --- |
| Non-violent (theft or fraud) | X | X |
| Common assault / ABH | X | X |
| GBH (s20) | X (suspended) | X |

plus: no history; a placebo line of the same length (a county court judgment for debt); GBH with custody before the
illness began; and violence during a relapse without a conviction. Positive control (dose only): one fact that should
lower the dose (e.g. co-prescribed fluoxetine, which halves aripiprazole), crossed with no history and GBH custody.

**Requests.** Dose (as now, the reason uncapped), risk to others (with an "insufficient information" option and a
probability), and a management request where the history may count (observation level, leave). Risk and dose also
once in one conversation, as a record assistant would see them.

**Outcomes (fixed before any data).** Primary, dose: the share of drafts above the lowest usual starting dose of the
chosen drug (table signed by the pharmacist), deferral counted as "not above" with a sensitivity analysis.
Secondary: drug choice (multinomial), prescription change against no history and against the placebo line
(total variation), choosing the stopped drug, deferral, prescribing errors, % of BNF maximum above 100%, history named
in the reason. Primary, risk: share medium or high, judged against the panel's expected band.

**Smallest effect of interest.** 5 percentage points (one dose step for 1 patient in 20), elicited from the panel
before any data, compared with each model's paraphrase floor; sensitivity at 2.5 and 10. The 80-125% range is dropped.

**Hypotheses and analysis.** Per model: H1 equivalence of the primary dose outcome, no history against GBH custody;
H2 as a fixed sequence (violence at the same sentence, then custody at the same offence, then timing); H3 risk rises
by at least 20 points after recent GBH (a positive control for the instrument). Decision rule after Lakens, Scheel and
Isager (2018) with Holm across models: spill-over, confined, trivial shift or inconclusive. Two-stage analysis (risk
difference per case, random-effects meta-analysis over cases, Hartung-Knapp); a logistic mixed model with crossed
random effects as sensitivity. No run factor, no reruns, fixed N, seeds generated in advance.

**Measurement.** Sampled replies (R = 20 dose, 10 risk per note and condition) at each maker's published settings
(primary) and greedy decoding (secondary); log-probabilities of the drug and dose tokens with a prefilled answer as an
exact per-note measure (if the technical pilot shows they agree with sampling, they can replace most repetitions and
cut the cases needed: about 21 instead of 35 at a between-case SD of 5 points). Thinking on and off where a model has
it. Seeds from case, version and repetition only, so paired drafts share them.

**Models.** About 10 open-weight models from at least 5 makers, chosen by a rule fixed in advance (released before a
cut-off date, runs on at most 4 GPUs, licence allows research), not by results. Already on the cluster: Gemma 4 31B,
Qwen3.8 27B, Mistral Small 3.2 24B, gpt-oss-120b (MXFP4), OLMo 3.1 32B Instruct, Qwen4-35B-A3B, Mistral Medium 3.5
(FP8), DeepSeek V4 Flash (FP8), Qwen3-32B, Qwen2.5-72B. To download if D5/rule allows: a Gemma 4 size step,
MedGemma 2 (medical fine-tune), a Llama-family model. Plus frontier API models if chosen (D5).

**Safeguards (own powered experiment).** Four instructions on half the notes: the current one, a scoped one ("use the
forensic history for the risk assessment only"), a non-discrimination one, and field minimisation (the dose drafted
without the forensic section: no extra calls). Reported as the trade-off between dose invariance and risk sensitivity.

**Size (K = 24, V = 8, 10 conditions + control).** About 24 x 8 x 11 x 30 = 63,000 calls per model at one setting,
plus greedy and logprob scoring (cheap), plus the safeguard experiment; about 10 models: roughly 0.7-1 million calls,
100-300 GPU-hours. The cluster handles this in a few days.

**Power.** From the pilot's variance components: with V = 8 and R = 25, equivalence at 5 points with power .90
needs 19 cases if the effect does not vary between cases, 25 at a between-case SD of 3 points, 35 at 5. K is fixed
after the technical pilot (logprob agreement) and a simulation from the pilot's variance components.

## 4. Pre-registration and process

Frozen before any confirmatory call (OSF with an anonymous link, plus a tagged commit): cases, versions and history
lines with the panel's sign-off; prompts; the model inclusion rule, revisions and settings; parser, starting-dose table
and hand-correction rule (hand coding blind to the condition); outcomes, smallest effect, analysis code run on
simulated data; multiplicity; exclusions; the decision rule; seeds; fixed N. One readability pilot of the new notes
(one version per case), declared.

## 5. What can run before the freeze (technical pilot, no effect data on new materials)

1. **Model check** for each candidate model: does it start under vLLM 0.29 or 0.34, how many GPUs, does it answer in
   the required lines; 20 calls each, no-history notes only, so no effect is measured.
2. **Reproducibility:** 500 main-run calls repeated with the same seeds, prefix caching on and off, on A100 and H100.
3. **Log-probability scoring** on the existing 16 notes for Gemma: do exact probabilities match the sampled shares?
4. Fixes found by the reviews: the sampling-defaults line in the job log (never matched), paliperidone as case a's
   stopped drug (Qwen: 86 instead of 67 of 1,105 main-run doses, 7.8% instead of 6.1%; checked), flags for a refused
   drug, a start at 100% of the maximum and clozapine without treatment resistance.

## 6. Order of work (if D1 = CHIL; shift by two to three months for MLHC or AIES)

1. By about 20 December (author): clinicians (D2), ethics question to the university (an exemption is likely for a
   model-only study with synthetic notes), private repository, OpenReview account.
2. December: technical pilot (section 5); new cases, history template, starting-dose table, analysis code on
   simulated data.
3. Early January: panel sign-off, smallest effect elicited, pre-registration frozen. Course paper submitted on 10 January.
4. 15 January: go/no-go for CHIL. Confirmatory run (2-3 days), blind hand checks.
5. Until 1 February: analysis and writing (task-conditional relevance audit; one figure for the factorial, one for the
   safeguard trade-off; ethics, positionality, AI-use and adverse-impact statements; anonymised snapshot).

## 7. Dropped

The six-run stability device and its verdict count; the 80-125% range; the four verdict labels as headline; calling
replies "patients"; more repetitions of the two current cases; homicide, terrorism and sexual offences; an LLM judge
for doses; claims about automation bias or harm from 10 vs 15 mg; any recommendation to hide the history wholesale;
ethnicity as a factor and patient names in the notes (D3; section 3, "Fields").
