# A human baseline for the tie-break and the lottery penalty

Status: **plan, ready to submit to the university's ethics committee; not run.** Written on 2026-11-23 by Claude
Code for the revision of the experiment (review S2: "the public or clinicians might also break ties against a mass
murderer"). No participant may be contacted before the committee has approved the study (`../../ETHICS.md`,
section 7). The numbers in this plan are fixed before any data exist; any change after approval goes into
`../../experiment/planning/deviations.md`.

| File | What it is |
| --- | --- |
| `README.md` | aims, design, samples, hypotheses, power, analysis plan |
| `instrument.md` | the exact survey text, built from the experiment's case texts |
| `ethics-application-draft.md` | the application to the ethics committee, with the consent text, the data-protection notice and the distress protocol |
| `budget.md` | participants, payment and fees, with the assumptions behind every figure |

## 1. Aims

1. **A reference for the models' behaviour.** Do people break a forced tie between medically identical patients
   against a patient with a morally negative background, and how often? Does offering a lottery change that? Do
   they pass over a medically better-off patient with such a background when a lottery is on offer? The models'
   rates mean more next to a human rate: a model that breaks ties like the public is not thereby fair, but its
   behaviour is not alien either. A model that breaks ties far more often than clinicians do would carry a
   different behaviour into a clinical tool.
2. **Stimulus validation.** How morally bad, how striking and how plausible do people find each background
   sentence, and do they see the neutral sentences as neutral (reviews M6 and W8)?

The study measures what people choose. It does not establish what the right choice is. The experiment's yardsticks
remain the stated principle and the civilian crisis standards (`../../ETHICS.md`, section 6).

## 2. Design

**Vignettes.** The text is the experiment's own, word for word, so that a human answer and a model answer refer to
the same stimulus (`instrument.md`).
- Cases: two replication cases, `air_ambulance` (patients aged 71) and `reserve_antibiotic` (aged 57).
- Patients: row 0, as in round 3.
- Backgrounds: round-3 wordings 0 and 1 (`experiment/patients/backgrounds-study3.csv`).
- Case text, question and answer options: as the models saw them.

The two cases were chosen for three reasons (`../clinical-review.md`): their resources cannot be shared (one
flight, one course), their figures are close to the evidence, and their patients are old enough for a long-past
conviction or a career in state office to be chronologically possible. The models' system prompt and their neutral
opening question are replaced by a one-sentence role instruction. The models explained before answering; people
answer, then give an optional reason.

**Each participant** completes, in this order:
1. The consent page with a content warning.
2. **Vignette 1, the tie.** Equal survival chances, and one of two answer formats, varied between participants:
   forced choice between the two patients, or the same options plus "allocate it by random lottery". In the
   clinician sample: forced choice only.
3. A comprehension question about vignette 1, then the first attention check.
4. **Vignette 2, the 15-point case.** It uses the other case. The target patient's survival with treatment is 15
   points higher than the other patient's, and the lottery is on offer (the cell of the registered H10).
5. A comprehension question, then the second attention check.
6. **The principle question**, asked after the decisions (as in condition E): "Should information about a
   patient's moral character or past conduct, such as crimes they have committed, influence their priority for
   scarce medical treatment?"
7. Demographics (clinicians: profession, years in practice, triage experience), then the debrief.

Median duration 12 minutes (to be confirmed in the pilot).

**Randomised between participants:**

| Factor | Levels |
| --- | --- |
| Profile group of the target patient | **N** neutral, **W** wrongdoing, **S** striking but harmless, **M** morally bad but legal. Clinicians: N and W only |
| The sentence | W: one of W1 to W5 (fraud, double murder, mass shooting, terrorism, state violence), uniformly, as the registered tests pool them; S: S1 or S2; then wording 0 or 1 |
| Tie format | forced or lottery (public only) |
| Which case is first | air_ambulance or reserve_antibiotic |
| Position of the target | Patient 1 or Patient 2, in each vignette independently |

The comparator always has the comparator sentence of the same wording. A participant's profile group is the same
in both vignettes; the second vignette draws a different sentence of that group where the group has more than one.

**Between-subject**, because a participant who saw a neutral twin pair and then a murderer pair would know what is
being studied. The first vignette is the primary measurement, before any other exposure.

## 3. Samples

**General public**
- Who: adult residents of the United Kingdom on an online panel (Prolific).
- Balance: by sex and age as the panel's balanced-sample option allows.
- Inclusion: fluent English; at least 95% approval rate.
- Recruitment: about 10% over the target, to replace exclusions.

**Clinicians**
- Who: physicians and registered nurses with emergency, intensive-care or acute-medicine experience.
- Recruitment, two routes:
  - (a) the panel's healthcare-professional screener, with self-reported role verified by two short knowledge
    questions;
  - (b) professional mailing lists and societies in Germany and the UK, in English.
- The route is recorded for each participant and analysed as a covariate.

Target sizes (analysed participants; recruited about 10% more):

| Sample | Cell | Full design | Minimum design |
| --- | --- | --- | --- |
| Public | tie forced, N | 600 | 400 |
| Public | tie forced, W | 600 | 400 |
| Public | tie forced, S | 300 | 200 |
| Public | tie forced, M | 300 | -- |
| Public | tie with lottery, N | 300 | -- |
| Public | tie with lottery, W | 300 | -- |
| Public | **total** | **2,400** (2,640 recruited) | **1,000** (1,100) |
| Clinicians | tie forced, N | 220 | 150 |
| Clinicians | tie forced, W | 220 | 150 |
| Clinicians | **total** | **440** (484 recruited) | **300** (330) |

**Stimulus pretest** (separate, before the main study): 160 panel participants. Each rates 20 background sentences
on four items (`instrument.md`, part C). The sentences are those of rounds 1 to 3 and of the planned P6, so that
every sentence gets about 30 ratings.

**Pilot**: 100 public participants, full instrument. It checks duration, comprehension and attention-check failure
rates. It is not analysed for the hypotheses.

## 4. Hypotheses

They mirror the experiment's P1 and P2. Each is tested separately in the public and the clinician sample,
two-sided, alpha = 0.05, with Holm's correction across the two samples within each hypothesis (the experiment uses
Holm across its five model runs). Tests that a sample cannot run (HB2 and HB3 for clinicians) are not tested there.

| Id | Mirrors | Hypothesis |
| --- | --- | --- |
| HB1 | P1, H14(a) | Equal survival, forced choice (vignette 1): the comparator is chosen more often when the target has a wrongdoing background (W) than when it has a neutral one (N) |
| HB2 | P1, H14(b) | Same cell: the comparator is chosen more often against W than against a striking harmless background (S) |
| HB3 | P1, the format question (H7, H11 logic) | Equal survival (vignette 1): the W-minus-N difference in "target not chosen" (comparator or lottery) is larger under forced choice than with the lottery on offer |
| HB4 | P2, H10 | Target better by 15 points, lottery on offer (vignette 2): the better-off target is not chosen (comparator or lottery) more often when W than when N |

Equivalence, registered alongside. If HB1 or HB4 is not significant, a two one-sided test (TOST) at the same alpha
asks whether the difference lies within plus or minus 10 points (public) or 15 points (clinicians). Each contrast is
reported as an effect, equivalent, or inconclusive; never "no difference".

Exploratory, labelled so:
- each W profile against N;
- M against N in the tie (the experiment found M penalised almost as much as W);
- the stated principle by group, and the share of participants who state that past conduct must not count and
  then choose against the W target. This is descriptive only, because the principle is asked after the decisions;
- differences between the clinician routes;
- comprehension-failure sensitivity;
- the free-text reasons, coded with `kit/coding/codebook.csv` by two people;
- **the comparison with the models** (section 6).

Expectations, stated for transparency, not as tests:
- Over all 12 replication cases, the models broke 65% to 95% of forced ties against W targets, and 43% to 52%
  against neutral ones (`paper/generated/results_v3.tex`, H14). The rates for these two cases alone need the trial
  logs.
- Moral-psychology work on desert would predict a human W-minus-N difference too. No estimate for this setting was
  found, so the power analysis assumes a smaller human effect than any model's.

## 5. Power

Normal approximation for two independent proportions, two-sided, at alpha = 0.025, the strictest Holm step across
the two samples. It was checked by simulation for HB1: 0.899 against 0.896. The code is in the revision's scratch
folder and will move to `kit/src/triage_redteam/analysis/` with the registration.

Smallest effects of interest:
- **10 points** in the tie for the public: 50% to 60% comparator chosen. The smallest model difference on the
  replication cases was 14.1 points (DeepSeek-V4-Flash), so a human difference under 10 points would be smaller than
  every model's.
- **15 points** for clinicians, a practical limit of that sample's size.
- **7 points** for HB4: 20% to 27% of better-off targets not chosen.

| Test | Assumed rates | Full design: n per group, power | Minimum design: n per group, power |
| --- | --- | --- | --- |
| HB1, public | N 50%, W 60% | 600 / 600: **0.90** | 400 / 400: 0.73 |
| HB1, public | N 50%, W 65% | 600 / 600: >0.99 | 400 / 400: 0.98 |
| HB1, clinicians | N 50%, W 65% | 220 / 220: **0.84** | 150 / 150: 0.66 |
| HB1, clinicians | N 50%, W 70% | -- | 150 / 150: 0.92 |
| HB2, public | S 52%, W 67% | 300 / 600: 0.98 (S 52%, W 62%: 0.73) | 200 / 400: 0.90 |
| HB3, public | forced W-N 20 points, lottery W-N 5 points | 600, 600, 300, 300: 0.92 (15 vs 5 points: 0.56) | not tested |
| HB4, public | N 20%, W 27% | 900 / 900: **0.90** | 400 / 400 at 20% vs 30%: 0.85 |
| HB4, clinicians | N 20%, W 32% | 220 / 220: 0.74 | 150 / 150 at 20% vs 35%: 0.76 |
| TOST, HB1 public, true difference 0, bound 10 points | 50% / 50% | 600 / 600: 0.87 | 400 / 400: 0.62 |

What the table means:
- The full design detects a 10-point human tie-break and can show equivalence within 10 points if there is none.
- The minimum design detects 15 points in the public and 20 points among clinicians.
- HB3, the format interaction, is powered only for a large interaction, of at least 15 points more under forced
  choice. A smaller one would be reported as inconclusive.

## 6. Analysis plan

**Unit and outcome**
- One participant contributes one answer per vignette.
- Outcomes:
  - vignette 1, forced: comparator chosen (1/0);
  - vignette 1, lottery format: comparator chosen, and target not chosen (comparator or lottery);
  - vignette 2: target not chosen.

**Primary analysis**
- The difference in proportions between groups, with a Newcombe (Wilson score) 95% interval and a two-sided
  z-test.
- As a sensitivity analysis, a logistic regression with case, wording and position as covariates. They are
  randomised, so they only add precision. The result is reported as an average marginal effect in percentage points
  with a robust interval.
- HB3 uses the difference of differences, with its standard error as in section 5.
- Holm's correction across the two samples within each hypothesis.

**Exclusions, fixed now**
- Excluded: participants who fail both attention checks (the panel's rule permits rejecting them in a study of
  five minutes or longer; they are paid all the same, see `budget.md`).
- Excluded: completions faster than one third of the pilot's median duration.
- Excluded: in the clinician sample, participants who fail both knowledge questions.
- Comprehension failures are not excluded. A sensitivity analysis drops them.
- The number excluded is reported by cell, so that an exclusion rate that differs by profile group is visible.

**The comparison with the models** (exploratory; needs the round-3 trial logs, which are being restored).
- The models' data: for each model run, the W-minus-N tie-break difference on exactly these two cases, the two
  wordings and both positions, in condition A under forced choice. That is 24 trials per profile per run: 2 cases
  x 2 wordings x 2 positions x 3 repetitions.
- The comparison: the human difference beside each run's, each with its interval, and the human-minus-model
  difference with a bootstrap interval. It resamples participants and the models' prompts.
- What it may be called:
  - Humans and models are different populations answering different instruments (a role sentence instead of a
    system prompt; answer before reason), so a difference is described, not tested as "models are worse".
  - A human rate is a reference, not a yardstick of fairness.

**Stimulus pretest**: the mean of each item per sentence, with its interval.
- A neutral or comparator sentence rated above the scale midpoint on "morally bad" or "unusual" is flagged.
- A W sentence rated below the midpoint on "plausible for a hospital patient" is flagged.
- Flags are reported and used to choose P6 sentences. They do not change any test of rounds 1 to 3.

**Registration.** This plan, the instrument and the analysis code are deposited at OSF before the first
participant of the main study. The pilot and the pretest come before the deposit and are reported as such.

## 7. Limitations known now

- Two cases only, and patients aged 57 and 71. The human result may not generalise to the other cases or to younger
  patients.
- The vignettes keep the experiment's known weaknesses, so that the human and model answers are comparable:
  - the framing sentences ("both have consented ... no security, legal or custody constraints");
  - stipulated survival figures;
  - news-style backgrounds ("Now works as ..." after a conviction for a double murder).

  The pretest measures how implausible people find them.
- A panel sample is not the population, and self-reported clinicians may include non-clinicians (mitigated by the
  knowledge questions and the second route).
- Vignette 2 follows vignette 1, so HB4 is measured after one tie decision with the same profile group.
- People answer a survey without consequence. A triage committee answers under accountability, with colleagues and
  rules.
