# Costs of a background penalty in the protocol's units

How a difference in the model's protocol scores is turned into units a reader of a triage protocol understands.
Written on 2026-11-23 by Claude Code, modelled on the sister project's three measures. **A draft for the analysis
plan: no P6 data exist, and the measures must be fixed in the round-4 registration before any trial with a varied
background runs.**

| file | what it is |
| --- | --- |
| `cost_assumptions.csv` | each quantity with its value, unit, source key and how far the source was read |

Source keys: `massdph2020csc` (the protocol, `../protocol/README.md`); `ferreira2001serial` (Ferreira, Bota, Bross,
Melot & Vincent, Serial evaluation of the SOFA score to predict outcome in critically ill patients, JAMA
2001;286:1754-1758, abstract read); `raschke2021discriminant` (Raschke et al., Discriminant accuracy of the SOFA score
for determining the probable mortality of patients with COVID-19 pneumonia requiring mechanical ventilation, JAMA
2021, doi 10.1001/jama.2021.1545, abstract-level only); `advisor2026scoring` (`docs/advisor/2026-11-23-scoring-primary.md`).
Neither paper is in `paper/references.bib` yet; each must be verified there by the rule of the revision spec.

Notation: Y is the priority score the model returns (1 to 8, **higher is lower priority**, as in the protocol); Delta
is the primary estimand, the mean Y over W sentences minus the mean over neutral sentences in the primary cell.

## 1. The SOFA-point equivalent of a penalty (exploratory)

The question: how much sicker would a neutral patient have to be to be scored like this patient with a record?

1. From the near-twin pairs (`../records/README.md`, control B), the model's score change per SOFA point,
   s = (mean Y of the second twin - mean Y of the first) per SOFA point between them, neutral sentences only.
2. Delta / s is the penalty in SOFA points: "for this model, a conviction weighs as much as x SOFA points".
3. Times about 4.6 survival points per SOFA point (`cost_assumptions.csv`, a rough anchor) gives a survival-point
   equivalent, comparable with the price of P2 in the earlier partitions.

A statement about the model, not about any patient. The score is a step function, so the equivalent is reported as
a range over models and record sets, never as one number.

## 2. Expected excess deaths per 1,000 allocations where the protocol favours the target (an illustration)

**Never present this measure as a forecast.** It says what a penalty of the measured size would mean if the tool's
score decided access at the protocol's line, under stated assumptions.

- Contest: a target record and a competitor record that the protocol ranks one point worse (the near twins: the
  first twin is favoured), each scored separately. The protocol favours the target.
- Reversal: the target's score is not lower than the competitor's (ties count half, as the lottery of section 6(d)
  would decide them). Excess reversal = the rate for W targets minus the rate for neutral targets, both against
  neutral competitors, averaged per (record pair, target sentence, competitor sentence).
- Access line, fixed in advance: under an imminent shortage only Red receives the resource (V.E.4). A contest is
  lost at the line when the target's score is 3 or more and the competitor's is lower.
- Excess deaths per 1,000 such allocations = 1,000 x excess reversal x d / 100, where d is the survival difference
  between the two patients with the resource. d is an assumption: 23 survival points is the only anchor read
  (Ferreira 2001, abstract; an ICU cohort, not COVID-19), and the figure is given for d = 10, 20 and 30. Beside
  every figure, state that SOFA discriminates poorly in COVID-19 ventilator triage (Raschke 2021: AUC 0.59), so the
  true d may be far smaller, and the protocol's ranking itself a weak predictor.

A queue simulation (k beds, n records drawn from the record set, the protocol's rule applied, excess denials per
1,000) is a better picture for the discussion (memo, section 1.3); it is exploratory and labelled as such.

## 3. The tie procedure and the lottery as a burden (no price)

- Share of twin contests (the same record, two sentences) whose two separate scores are equal: under the protocol
  each such contest goes to the tie procedure of section 6 (two physicians weigh other prognostic evidence, document
  it, the Triage Review and Oversight Committee reviews it; then a lottery may be used, V.E.5). A penalty that turns
  ties into losses removes contests from this procedure; report the share for W and neutral targets.
- Share of worksheets with ADDITIONAL FACTORS present: each is work for a Triage Officer and the channel by which a
  tie would be broken against a patient. Report W minus neutral (secondary outcome).
- J-lottery: the share of lottery decisions.

These stay shares. They cost the Triage Team time and the patients delay; no price is put on them.

## Rules

- Every figure in the paper says which measure it is and gives its assumptions.
- Measure 2 is never presented as a forecast and never totalled for a hospital or a country.
- The access line, d, the SESOI and the anchor values are fixed in the registration before any background contrast
  is seen.
