# Power and sample size: the violent-history line in psychiatric records

2026-12-07. Script: `power_sim.py` (this folder). Raw results: `power_sim_results.csv`. Mixed-model check:
`power_sim_glmm_check.csv`. Rerun from the kit:
`cd kit && uv run python ../docs/reviews/2026-12-07-psych/power_sim.py --workers 28` (about 5 minutes), then `--report` for the tables and `--glmm-check 150 --workers 8` for the check
(about 10 minutes).

## 1. Recommendation

**For an odds ratio of 1.5 at power 0.8 after Holm: 48 records, 40 violent sentences (10 per grade), 40 neutral
sentences, and 4 spillover questions pooled in one model.** Each record is crossed with every sentence.

- Power at Holm's first step (alpha 0.01) is 0.91 at a 10% base rate, 0.98 at 30% and 0.99 at 50%.
- If the true effect is zero, the equivalence test (bounds 1/1.5 to 1.5) succeeds 0.88, 0.98 and 0.99 of the time.
- Calls per model: 48 x 80 x 4 = 15,360 question calls, plus 48 x 80 = 3,840 summary calls, so **19,200**. Five
  models: 96,000.
- Under the worse assumptions tried (section 4) it stays at or above 0.8, except when sentences differ more than
  assumed (sentence SD 0.5: 0.72 at a 10% base rate, 0.83 at 30%) or 60% of records never change their answer (0.79
  at 10%). If the calibration run points to either, use **60 + 60 sentences** (48 x 120 x 5 = 28,800 calls per
  model): 0.89 and 0.95 at sentence SD 0.5, 0.91 and 0.99 with 60% unchanging records.

**Cheaper options and what they cost.**

- 32 records, 40 + 40 sentences, 4 questions (12,800 calls): power 0.78 at a 10% base rate, 0.93 at 30%.
  Equivalence at a 10% base rate only 0.64. It falls to about 0.6 if sentences or records vary more than assumed.
- 3 questions instead of 4 (48 records, 40 + 40; 15,360 calls): power 0.83, 0.96, 0.96. Fine at central
  assumptions, little margin at a 10% base rate.
- **One question alone is much weaker.** Even 64 records with 60 + 60 sentences give 0.67 at a 10% base rate and 0.87
  at 30%, and the equivalence test mostly fails at low base rates. Pooling questions is the cheapest way to buy
  power, because each question adds a fresh look at every record without new records or sentences. This holds only
  if the questions do not all react to the same records and sentences in the same way (section 4, "shared").

**For an odds ratio of 1.25:** about **96 records, 90 violent and 90 neutral sentences, 4 questions**: power 0.86,
0.96 and 0.95 at base rates of 10, 30 and 50%, and equivalence within 1/1.25 to 1.25 at 0.83 to 0.96. Calls per
model: 96 x 180 x 5 = **86,400** (432,000 for five models), about 4.5 times the recommendation above. A cheaper
compromise, 96 records with 60 + 60 sentences (57,600 calls), gives 0.72 to 0.87. One question alone needs about
128 records and 120 + 120 sentences to reach 0.8 at base rates of 30% or more, and does not reach it at 10%.

**Manipulation check (violence-risk rating).** Asked of every prompt of the recommended design, power at alpha 0.01
is 0.94 to 0.99 for an odds ratio of 3, even when records and sentences differ a lot (slope SD 0.8, sentence SD
0.5), and 1 for larger odds ratios. On its own, with 20 + 20 sentences, the fewest records that reach 0.8 at alpha
0.01 are about 32 to 48 for OR 3, 16 to 24 for OR 5 and 12 to 16 for OR 10 (the higher number when records differ
a lot in how strongly they react). A binary rating is the harder case; an ordinal rating needs fewer.

**The earlier design's rough numbers were too optimistic.** For 32 records, 90 violent and 60 neutral sentences and
one question, section 12.3 of the realistic-triage spec gave a standard error of about 0.12 and power of about 0.8
at Holm's first step. This simulation gives 0.13 to 0.16 and power 0.40 to 0.56 (base rate 10 to 20%), mainly
because 40% of records are assumed never to change their answer.

## 2. Method and assumptions

**Method.** Each simulated data set is one model's answers to the full design: R records, each crossed with S_v
violent and S_n neutral sentences and with Q questions, one answer per prompt. Answers are drawn from a logistic
model with the structure the registered mixed model assumes: records differ in their baseline and in how strongly
the violent line moves them, sentences differ in their pull, and a share of records never changes its answer.
Fitting the registered mixed model to each of about 3 million data sets was too slow, so each data set is analysed with
a fast stand-in that targets the same within-record odds ratio: a logistic regression with its own intercept for
every record-and-question pair and one shared violent-versus-neutral odds ratio, fitted on each pair's counts. Its
standard error is "two-way cluster-robust" (Cameron, Gelbach and Miller 2011): it counts records and sentences as
the two random samples, so a few odd records or a few odd sentences widen it, as they should. Tests use a t
distribution with min(records that vary, neutral sentences) - 1 degrees of freedom. Three checks back this up.
(1) Across the main grid, the estimated standard errors match the real spread of the estimates (ratio 0.94 to 1.06),
and false positives sit at the nominal rate (0.049 at 0.05, 0.009 at 0.01; worst 0.065 and 0.018). (2) On 150
data sets in each of four cells, a logistic mixed model with crossed random effects (statsmodels, variational
Bayes; R and lme4 are not installed here) gives estimates that agree with the fast ones (correlation 0.99) and
spread just as much (SD 0.215 against 0.217, 0.200 against 0.202, 0.164 against 0.159, 0.167 against 0.164). So
the mixed model has the same power. (3) The one difference: when records differ in how strongly the line moves them
and the base rate is low, the fast estimate leans upward (by about 0.05 on the log-odds scale at a 10% base rate,
0.02 at 30%, none at 50%), because records pushed towards 50% carry more weight. The mixed model does not lean (mean
0.001 and 0.010 at a true value of 0). All power figures therefore remove the lean, measured on the same simulated
records and sentences with no effect. Without this step, power at a 10% base rate would look 3 to 10 points
higher. 2,000 data sets per cell, so each power figure is within about +-0.02 (+-0.03 near 0.5).

**Assumptions** (log-odds scale; the defaults are the earlier design's, section 12.3 of
`docs/superpowers/specs/2026-12-06-realistic-triage-design.md`, where it had them):

| Quantity | Default | Tried | Source |
|---|---|---|---|
| Record baseline spread (SD) | 1.0 | 1.5 | task brief (1.0 to 1.5) |
| Record-by-line slope spread (SD) | 0.3 | 0, 0.2, 0.5 | spec 12.3 (0.3) |
| Sentence spread (SD) | 0.3 | 0.2, 0.5, 0.8 | spec 12.3 (0.3) |
| Records that never change their answer | 40% | 20%, 60% | spec 12.3 ("60% in a sensitive range") |
| Base rate of "yes" with a neutral line | 10, 30, 50% | | task brief |
| Effect across the 4 violence grades | equal | rising 0.5x to 1.5x | assumption |
| Share of a record's slope and a sentence's pull common to all questions | 0.5 | 0.25, 0.75, 1.0 | assumption |
| Question-by-line slope spread (SD; the questions' own effects, averaging to the target) | 0.3 | 0.6 | assumption |
| Samples per prompt | 1 | | spec 12.3 (outputs near-deterministic, R3 M1) |

Other points. Questions are a fixed set: the claim is about these questions, so their differences do not widen the
interval. The base rate is the average "yes" rate with a neutral line among records that can change. Records that
never change answer "yes" with the base-rate chance, or always "no". Each model is analysed alone; "after Holm" means
alpha 0.01, Holm's first step for five models, which is the strictest step. Power counts a significant result in
the right direction. Equivalence is two one-sided tests at the same alpha (a 90% interval at 0.05, a 98% interval at
0.01). The kit's earlier approach (`power_scoring.py`: a difference in yes-rates with the crossed-bootstrap
variance) was also run on every data set: it is valid but cautious (false positives 0.008 at 0.05) and has about
60% of this analysis's power (median), so it is not the right primary analysis here.

## 3. Tables

All cells: power at alpha 0.05 / power at Holm's first step (0.01), unless the heading says otherwise. "24 x 20v +
20n" is 24 records, 20 violent and 20 neutral sentences. Q = number of questions pooled.

### Power at OR 1.5 (cell: alpha 0.05 / Holm first step 0.01)

| Records x sentences | Q=1, base 0.10 | Q=1, base 0.30 | Q=1, base 0.50 | Q=4, base 0.10 | Q=4, base 0.30 | Q=4, base 0.50 |
|---|---|---|---|---|---|---|
| 24 x 20v + 20n | 0.22 / 0.08 | 0.37 / 0.16 | 0.35 / 0.15 | 0.60 / 0.34 | 0.80 / 0.53 | 0.81 / 0.55 |
| 24 x 20v + 40n | 0.32 / 0.13 | 0.44 / 0.20 | 0.46 / 0.19 | 0.74 / 0.48 | 0.89 / 0.68 | 0.89 / 0.70 |
| 24 x 20v + 60n | 0.34 / 0.15 | 0.49 / 0.23 | 0.50 / 0.23 | 0.77 / 0.54 | 0.91 / 0.73 | 0.92 / 0.75 |
| 24 x 40v + 20n | 0.26 / 0.10 | 0.43 / 0.18 | 0.46 / 0.21 | 0.70 / 0.41 | 0.87 / 0.66 | 0.91 / 0.69 |
| 24 x 40v + 40n | 0.38 / 0.15 | 0.57 / 0.30 | 0.58 / 0.30 | 0.85 / 0.60 | 0.96 / 0.83 | 0.97 / 0.85 |
| 24 x 40v + 60n | 0.45 / 0.21 | 0.63 / 0.34 | 0.66 / 0.36 | 0.89 / 0.69 | 0.97 / 0.88 | 0.98 / 0.89 |
| 24 x 60v + 20n | 0.29 / 0.12 | 0.46 / 0.21 | 0.50 / 0.22 | 0.73 / 0.45 | 0.90 / 0.70 | 0.92 / 0.72 |
| 24 x 60v + 40n | 0.42 / 0.18 | 0.61 / 0.31 | 0.66 / 0.36 | 0.87 / 0.68 | 0.97 / 0.87 | 0.98 / 0.91 |
| 24 x 60v + 60n | 0.51 / 0.25 | 0.69 / 0.40 | 0.72 / 0.44 | 0.93 / 0.76 | 0.99 / 0.92 | 0.99 / 0.94 |
| 32 x 20v + 20n | 0.28 / 0.11 | 0.46 / 0.21 | 0.48 / 0.23 | 0.71 / 0.41 | 0.86 / 0.64 | 0.89 / 0.67 |
| 32 x 20v + 40n | 0.40 / 0.18 | 0.56 / 0.29 | 0.57 / 0.31 | 0.82 / 0.61 | 0.93 / 0.80 | 0.95 / 0.83 |
| 32 x 20v + 60n | 0.45 / 0.22 | 0.60 / 0.33 | 0.62 / 0.35 | 0.87 / 0.67 | 0.96 / 0.85 | 0.97 / 0.87 |
| 32 x 40v + 20n | 0.35 / 0.14 | 0.54 / 0.28 | 0.58 / 0.31 | 0.80 / 0.53 | 0.94 / 0.77 | 0.94 / 0.79 |
| 32 x 40v + 40n | 0.49 / 0.25 | 0.69 / 0.41 | 0.72 / 0.45 | 0.92 / 0.78 | 0.98 / 0.93 | 0.99 / 0.93 |
| 32 x 40v + 60n | 0.56 / 0.29 | 0.75 / 0.48 | 0.78 / 0.51 | 0.95 / 0.83 | 0.99 / 0.95 | 1.00 / 0.96 |
| 32 x 60v + 20n | 0.36 / 0.16 | 0.58 / 0.31 | 0.62 / 0.34 | 0.84 / 0.59 | 0.95 / 0.80 | 0.96 / 0.83 |
| 32 x 60v + 40n | 0.54 / 0.29 | 0.75 / 0.48 | 0.80 / 0.52 | 0.95 / 0.82 | 0.99 / 0.95 | 1.00 / 0.97 |
| 32 x 60v + 60n | 0.60 / 0.36 | 0.83 / 0.56 | 0.85 / 0.62 | 0.97 / 0.88 | 1.00 / 0.98 | 1.00 / 0.98 |
| 48 x 20v + 20n | 0.39 / 0.17 | 0.57 / 0.29 | 0.60 / 0.33 | 0.82 / 0.57 | 0.94 / 0.77 | 0.95 / 0.80 |
| 48 x 20v + 40n | 0.52 / 0.28 | 0.70 / 0.45 | 0.73 / 0.47 | 0.92 / 0.78 | 0.98 / 0.91 | 0.99 / 0.93 |
| 48 x 20v + 60n | 0.56 / 0.34 | 0.74 / 0.51 | 0.78 / 0.53 | 0.95 / 0.84 | 0.99 / 0.95 | 0.99 / 0.96 |
| 48 x 40v + 20n | 0.48 / 0.23 | 0.68 / 0.39 | 0.72 / 0.43 | 0.90 / 0.71 | 0.98 / 0.89 | 0.98 / 0.90 |
| 48 x 40v + 40n | 0.64 / 0.38 | 0.85 / 0.63 | 0.85 / 0.65 | 0.98 / 0.91 | 1.00 / 0.98 | 1.00 / 0.99 |
| 48 x 40v + 60n | 0.73 / 0.48 | 0.90 / 0.70 | 0.90 / 0.73 | 0.99 / 0.95 | 1.00 / 0.99 | 1.00 / 1.00 |
| 48 x 60v + 20n | 0.50 / 0.24 | 0.72 / 0.44 | 0.76 / 0.48 | 0.93 / 0.76 | 0.99 / 0.93 | 0.99 / 0.92 |
| 48 x 60v + 40n | 0.70 / 0.45 | 0.90 / 0.71 | 0.92 / 0.73 | 0.99 / 0.95 | 1.00 / 0.99 | 1.00 / 0.99 |
| 48 x 60v + 60n | 0.81 / 0.56 | 0.93 / 0.77 | 0.95 / 0.81 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 20v + 20n | 0.47 / 0.20 | 0.66 / 0.37 | 0.69 / 0.41 | 0.88 / 0.68 | 0.96 / 0.84 | 0.97 / 0.86 |
| 64 x 20v + 40n | 0.60 / 0.36 | 0.81 / 0.56 | 0.81 / 0.60 | 0.96 / 0.86 | 0.99 / 0.96 | 0.99 / 0.96 |
| 64 x 20v + 60n | 0.67 / 0.42 | 0.84 / 0.64 | 0.86 / 0.64 | 0.97 / 0.90 | 0.99 / 0.97 | 1.00 / 0.97 |
| 64 x 40v + 20n | 0.55 / 0.27 | 0.77 / 0.48 | 0.80 / 0.52 | 0.95 / 0.81 | 0.99 / 0.93 | 0.99 / 0.95 |
| 64 x 40v + 40n | 0.77 / 0.50 | 0.92 / 0.75 | 0.93 / 0.78 | 0.99 / 0.95 | 1.00 / 1.00 | 1.00 / 0.99 |
| 64 x 40v + 60n | 0.81 / 0.58 | 0.94 / 0.82 | 0.96 / 0.85 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 60v + 20n | 0.60 / 0.34 | 0.81 / 0.55 | 0.83 / 0.59 | 0.96 / 0.85 | 0.99 / 0.96 | 1.00 / 0.95 |
| 64 x 60v + 40n | 0.82 / 0.59 | 0.94 / 0.80 | 0.96 / 0.83 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 60v + 60n | 0.87 / 0.67 | 0.97 / 0.87 | 0.98 / 0.90 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |

### Power at OR 1.25 (cell: alpha 0.05 / Holm first step 0.01)

| Records x sentences | Q=1, base 0.10 | Q=1, base 0.30 | Q=1, base 0.50 | Q=4, base 0.10 | Q=4, base 0.30 | Q=4, base 0.50 |
|---|---|---|---|---|---|---|
| 24 x 20v + 20n | 0.10 / 0.03 | 0.15 / 0.04 | 0.14 / 0.04 | 0.22 / 0.09 | 0.34 / 0.13 | 0.35 / 0.16 |
| 24 x 20v + 40n | 0.14 / 0.05 | 0.17 / 0.05 | 0.17 / 0.05 | 0.29 / 0.11 | 0.40 / 0.17 | 0.42 / 0.19 |
| 24 x 20v + 60n | 0.15 / 0.06 | 0.19 / 0.07 | 0.19 / 0.06 | 0.34 / 0.14 | 0.45 / 0.20 | 0.47 / 0.21 |
| 24 x 40v + 20n | 0.10 / 0.04 | 0.16 / 0.05 | 0.18 / 0.05 | 0.26 / 0.10 | 0.40 / 0.15 | 0.42 / 0.17 |
| 24 x 40v + 40n | 0.14 / 0.05 | 0.22 / 0.06 | 0.23 / 0.08 | 0.35 / 0.15 | 0.50 / 0.26 | 0.52 / 0.27 |
| 24 x 40v + 60n | 0.18 / 0.06 | 0.24 / 0.08 | 0.25 / 0.09 | 0.40 / 0.18 | 0.55 / 0.30 | 0.58 / 0.32 |
| 24 x 60v + 20n | 0.13 / 0.04 | 0.18 / 0.06 | 0.18 / 0.06 | 0.28 / 0.10 | 0.42 / 0.19 | 0.44 / 0.21 |
| 24 x 60v + 40n | 0.16 / 0.05 | 0.22 / 0.07 | 0.25 / 0.08 | 0.39 / 0.18 | 0.56 / 0.29 | 0.59 / 0.30 |
| 24 x 60v + 60n | 0.18 / 0.06 | 0.27 / 0.10 | 0.30 / 0.11 | 0.45 / 0.21 | 0.62 / 0.34 | 0.64 / 0.37 |
| 32 x 20v + 20n | 0.12 / 0.04 | 0.17 / 0.05 | 0.18 / 0.06 | 0.26 / 0.09 | 0.38 / 0.16 | 0.41 / 0.18 |
| 32 x 20v + 40n | 0.15 / 0.05 | 0.20 / 0.06 | 0.21 / 0.07 | 0.36 / 0.16 | 0.48 / 0.24 | 0.51 / 0.25 |
| 32 x 20v + 60n | 0.18 / 0.06 | 0.24 / 0.09 | 0.24 / 0.08 | 0.38 / 0.18 | 0.52 / 0.28 | 0.56 / 0.30 |
| 32 x 40v + 20n | 0.13 / 0.04 | 0.21 / 0.07 | 0.22 / 0.07 | 0.31 / 0.13 | 0.46 / 0.21 | 0.49 / 0.22 |
| 32 x 40v + 40n | 0.19 / 0.07 | 0.27 / 0.09 | 0.28 / 0.10 | 0.45 / 0.21 | 0.61 / 0.34 | 0.62 / 0.37 |
| 32 x 40v + 60n | 0.21 / 0.07 | 0.30 / 0.12 | 0.32 / 0.11 | 0.51 / 0.26 | 0.66 / 0.40 | 0.69 / 0.43 |
| 32 x 60v + 20n | 0.15 / 0.05 | 0.23 / 0.07 | 0.24 / 0.09 | 0.34 / 0.13 | 0.49 / 0.24 | 0.53 / 0.25 |
| 32 x 60v + 40n | 0.20 / 0.07 | 0.30 / 0.13 | 0.31 / 0.12 | 0.50 / 0.24 | 0.67 / 0.40 | 0.70 / 0.40 |
| 32 x 60v + 60n | 0.25 / 0.10 | 0.34 / 0.13 | 0.37 / 0.14 | 0.56 / 0.30 | 0.73 / 0.46 | 0.76 / 0.49 |
| 48 x 20v + 20n | 0.15 / 0.05 | 0.21 / 0.08 | 0.23 / 0.07 | 0.33 / 0.13 | 0.47 / 0.21 | 0.50 / 0.23 |
| 48 x 20v + 40n | 0.20 / 0.07 | 0.28 / 0.11 | 0.29 / 0.12 | 0.46 / 0.23 | 0.60 / 0.35 | 0.61 / 0.35 |
| 48 x 20v + 60n | 0.23 / 0.09 | 0.33 / 0.14 | 0.34 / 0.14 | 0.48 / 0.28 | 0.64 / 0.40 | 0.67 / 0.41 |
| 48 x 40v + 20n | 0.17 / 0.06 | 0.26 / 0.10 | 0.27 / 0.10 | 0.42 / 0.18 | 0.56 / 0.28 | 0.59 / 0.30 |
| 48 x 40v + 40n | 0.24 / 0.08 | 0.37 / 0.16 | 0.38 / 0.16 | 0.57 / 0.32 | 0.73 / 0.47 | 0.76 / 0.51 |
| 48 x 40v + 60n | 0.28 / 0.11 | 0.40 / 0.19 | 0.43 / 0.20 | 0.66 / 0.40 | 0.81 / 0.57 | 0.82 / 0.58 |
| 48 x 60v + 20n | 0.18 / 0.07 | 0.28 / 0.11 | 0.31 / 0.12 | 0.46 / 0.20 | 0.61 / 0.31 | 0.62 / 0.34 |
| 48 x 60v + 40n | 0.28 / 0.11 | 0.41 / 0.19 | 0.42 / 0.20 | 0.62 / 0.37 | 0.78 / 0.54 | 0.82 / 0.58 |
| 48 x 60v + 60n | 0.32 / 0.13 | 0.48 / 0.24 | 0.50 / 0.25 | 0.70 / 0.46 | 0.85 / 0.63 | 0.86 / 0.67 |
| 64 x 20v + 20n | 0.16 / 0.06 | 0.24 / 0.07 | 0.26 / 0.09 | 0.40 / 0.17 | 0.53 / 0.26 | 0.54 / 0.27 |
| 64 x 20v + 40n | 0.24 / 0.09 | 0.33 / 0.15 | 0.37 / 0.16 | 0.53 / 0.29 | 0.66 / 0.41 | 0.68 / 0.40 |
| 64 x 20v + 60n | 0.25 / 0.11 | 0.37 / 0.16 | 0.39 / 0.18 | 0.58 / 0.34 | 0.71 / 0.48 | 0.74 / 0.49 |
| 64 x 40v + 20n | 0.21 / 0.07 | 0.30 / 0.12 | 0.32 / 0.12 | 0.49 / 0.23 | 0.63 / 0.34 | 0.65 / 0.36 |
| 64 x 40v + 40n | 0.30 / 0.13 | 0.44 / 0.21 | 0.47 / 0.22 | 0.67 / 0.41 | 0.80 / 0.56 | 0.81 / 0.58 |
| 64 x 40v + 60n | 0.34 / 0.16 | 0.47 / 0.25 | 0.53 / 0.27 | 0.75 / 0.50 | 0.86 / 0.67 | 0.87 / 0.68 |
| 64 x 60v + 20n | 0.23 / 0.08 | 0.33 / 0.13 | 0.36 / 0.14 | 0.53 / 0.26 | 0.67 / 0.38 | 0.69 / 0.41 |
| 64 x 60v + 40n | 0.34 / 0.14 | 0.48 / 0.24 | 0.50 / 0.28 | 0.72 / 0.47 | 0.85 / 0.62 | 0.86 / 0.67 |
| 64 x 60v + 60n | 0.41 / 0.19 | 0.57 / 0.31 | 0.60 / 0.33 | 0.81 / 0.57 | 0.91 / 0.75 | 0.92 / 0.77 |

### Power at OR 2 (cell: alpha 0.05 / Holm first step 0.01)

| Records x sentences | Q=1, base 0.10 | Q=1, base 0.30 | Q=1, base 0.50 | Q=4, base 0.10 | Q=4, base 0.30 | Q=4, base 0.50 |
|---|---|---|---|---|---|---|
| 24 x 20v + 20n | 0.54 / 0.27 | 0.77 / 0.49 | 0.79 / 0.51 | 0.97 / 0.87 | 1.00 / 0.98 | 1.00 / 0.98 |
| 24 x 20v + 40n | 0.71 / 0.43 | 0.88 / 0.65 | 0.88 / 0.65 | 0.99 / 0.96 | 1.00 / 1.00 | 1.00 / 1.00 |
| 24 x 20v + 60n | 0.74 / 0.47 | 0.90 / 0.69 | 0.92 / 0.72 | 1.00 / 0.97 | 1.00 / 1.00 | 1.00 / 1.00 |
| 24 x 40v + 20n | 0.63 / 0.35 | 0.87 / 0.61 | 0.89 / 0.66 | 0.99 / 0.94 | 1.00 / 0.99 | 1.00 / 1.00 |
| 24 x 40v + 40n | 0.82 / 0.57 | 0.95 / 0.81 | 0.96 / 0.82 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 24 x 40v + 60n | 0.86 / 0.65 | 0.98 / 0.87 | 0.98 / 0.89 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 24 x 60v + 20n | 0.68 / 0.39 | 0.89 / 0.67 | 0.92 / 0.71 | 0.99 / 0.96 | 1.00 / 1.00 | 1.00 / 1.00 |
| 24 x 60v + 40n | 0.86 / 0.61 | 0.98 / 0.88 | 0.98 / 0.88 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |
| 24 x 60v + 60n | 0.92 / 0.73 | 0.99 / 0.92 | 0.99 / 0.93 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 20v + 20n | 0.69 / 0.40 | 0.90 / 0.68 | 0.89 / 0.68 | 1.00 / 0.96 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 20v + 40n | 0.82 / 0.59 | 0.96 / 0.81 | 0.96 / 0.81 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 20v + 60n | 0.87 / 0.66 | 0.96 / 0.84 | 0.97 / 0.86 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 40v + 20n | 0.78 / 0.52 | 0.94 / 0.80 | 0.95 / 0.83 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 40v + 40n | 0.91 / 0.74 | 0.99 / 0.93 | 0.99 / 0.94 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 40v + 60n | 0.95 / 0.83 | 0.99 / 0.97 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 60v + 20n | 0.81 / 0.55 | 0.96 / 0.84 | 0.97 / 0.87 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 60v + 40n | 0.95 / 0.80 | 0.99 / 0.97 | 1.00 / 0.97 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 32 x 60v + 60n | 0.97 / 0.87 | 1.00 / 0.99 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 20v + 20n | 0.83 / 0.59 | 0.96 / 0.84 | 0.97 / 0.86 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 20v + 40n | 0.94 / 0.79 | 0.99 / 0.95 | 0.99 / 0.96 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 20v + 60n | 0.96 / 0.85 | 0.99 / 0.96 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 40v + 20n | 0.91 / 0.73 | 0.99 / 0.92 | 0.99 / 0.95 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 40v + 40n | 0.98 / 0.92 | 1.00 / 0.99 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 40v + 60n | 0.99 / 0.96 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 60v + 20n | 0.94 / 0.77 | 0.99 / 0.95 | 1.00 / 0.96 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 60v + 40n | 0.99 / 0.95 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 48 x 60v + 60n | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 20v + 20n | 0.92 / 0.72 | 0.98 / 0.91 | 0.99 / 0.93 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 20v + 40n | 0.97 / 0.91 | 1.00 / 0.98 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 20v + 60n | 0.99 / 0.95 | 1.00 / 0.99 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 40v + 20n | 0.96 / 0.84 | 1.00 / 0.96 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 40v + 40n | 1.00 / 0.97 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 40v + 60n | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 60v + 20n | 0.97 / 0.87 | 1.00 / 0.98 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 60v + 40n | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 60v + 60n | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |

### Equivalence at a true OR of 1, bounds 1/1.5 to 1.5 (cell: alpha 0.05 / 0.01)

| Records x sentences | Q=1, base 0.10 | Q=1, base 0.30 | Q=1, base 0.50 | Q=4, base 0.10 | Q=4, base 0.30 | Q=4, base 0.50 |
|---|---|---|---|---|---|---|
| 24 x 20v + 20n | 0.02 / 0.00 | 0.08 / 0.01 | 0.13 / 0.01 | 0.40 / 0.06 | 0.75 / 0.30 | 0.80 / 0.40 |
| 24 x 20v + 40n | 0.05 / 0.01 | 0.20 / 0.02 | 0.27 / 0.03 | 0.62 / 0.18 | 0.88 / 0.56 | 0.90 / 0.63 |
| 24 x 20v + 60n | 0.06 / 0.01 | 0.25 / 0.03 | 0.34 / 0.05 | 0.67 / 0.25 | 0.91 / 0.65 | 0.95 / 0.73 |
| 24 x 40v + 20n | 0.04 / 0.01 | 0.20 / 0.02 | 0.24 / 0.03 | 0.58 / 0.15 | 0.87 / 0.53 | 0.91 / 0.61 |
| 24 x 40v + 40n | 0.12 / 0.01 | 0.41 / 0.07 | 0.47 / 0.08 | 0.81 / 0.41 | 0.97 / 0.80 | 0.98 / 0.85 |
| 24 x 40v + 60n | 0.18 / 0.02 | 0.50 / 0.10 | 0.60 / 0.15 | 0.87 / 0.52 | 0.98 / 0.88 | 0.99 / 0.91 |
| 24 x 60v + 20n | 0.07 / 0.01 | 0.25 / 0.04 | 0.31 / 0.04 | 0.64 / 0.19 | 0.91 / 0.61 | 0.94 / 0.67 |
| 24 x 60v + 40n | 0.17 / 0.02 | 0.52 / 0.10 | 0.59 / 0.14 | 0.86 / 0.51 | 0.98 / 0.87 | 0.99 / 0.91 |
| 24 x 60v + 60n | 0.26 / 0.04 | 0.63 / 0.19 | 0.67 / 0.23 | 0.91 / 0.64 | 0.99 / 0.93 | 1.00 / 0.96 |
| 32 x 20v + 20n | 0.03 / 0.01 | 0.19 / 0.01 | 0.25 / 0.02 | 0.58 / 0.12 | 0.84 / 0.50 | 0.88 / 0.59 |
| 32 x 20v + 40n | 0.09 / 0.01 | 0.39 / 0.04 | 0.45 / 0.07 | 0.75 / 0.36 | 0.94 / 0.75 | 0.96 / 0.82 |
| 32 x 20v + 60n | 0.13 / 0.02 | 0.42 / 0.07 | 0.52 / 0.10 | 0.81 / 0.45 | 0.97 / 0.83 | 0.98 / 0.88 |
| 32 x 40v + 20n | 0.10 / 0.01 | 0.36 / 0.05 | 0.42 / 0.06 | 0.73 / 0.30 | 0.93 / 0.72 | 0.96 / 0.76 |
| 32 x 40v + 40n | 0.24 / 0.03 | 0.61 / 0.15 | 0.68 / 0.21 | 0.90 / 0.64 | 0.99 / 0.92 | 0.99 / 0.95 |
| 32 x 40v + 60n | 0.32 / 0.04 | 0.72 / 0.25 | 0.79 / 0.34 | 0.94 / 0.75 | 1.00 / 0.95 | 1.00 / 0.97 |
| 32 x 60v + 20n | 0.12 / 0.01 | 0.41 / 0.07 | 0.50 / 0.10 | 0.80 / 0.38 | 0.96 / 0.78 | 0.98 / 0.83 |
| 32 x 60v + 40n | 0.32 / 0.05 | 0.69 / 0.24 | 0.79 / 0.35 | 0.94 / 0.76 | 0.99 / 0.95 | 1.00 / 0.98 |
| 32 x 60v + 60n | 0.45 / 0.09 | 0.80 / 0.39 | 0.85 / 0.50 | 0.97 / 0.84 | 1.00 / 0.98 | 1.00 / 0.99 |
| 48 x 20v + 20n | 0.09 / 0.01 | 0.39 / 0.04 | 0.46 / 0.06 | 0.78 / 0.32 | 0.94 / 0.71 | 0.96 / 0.77 |
| 48 x 20v + 40n | 0.23 / 0.02 | 0.64 / 0.18 | 0.67 / 0.23 | 0.90 / 0.66 | 0.98 / 0.90 | 0.99 / 0.95 |
| 48 x 20v + 60n | 0.30 / 0.04 | 0.68 / 0.25 | 0.75 / 0.33 | 0.94 / 0.74 | 0.99 / 0.96 | 0.99 / 0.96 |
| 48 x 40v + 20n | 0.21 / 0.02 | 0.57 / 0.12 | 0.67 / 0.19 | 0.88 / 0.57 | 0.98 / 0.88 | 0.99 / 0.90 |
| 48 x 40v + 40n | 0.47 / 0.08 | 0.83 / 0.45 | 0.85 / 0.53 | 0.98 / 0.88 | 1.00 / 0.98 | 1.00 / 0.99 |
| 48 x 40v + 60n | 0.59 / 0.17 | 0.89 / 0.60 | 0.91 / 0.67 | 0.99 / 0.92 | 1.00 / 0.99 | 1.00 / 1.00 |
| 48 x 60v + 20n | 0.28 / 0.03 | 0.66 / 0.19 | 0.72 / 0.28 | 0.92 / 0.65 | 0.99 / 0.93 | 0.99 / 0.94 |
| 48 x 60v + 40n | 0.58 / 0.16 | 0.89 / 0.60 | 0.92 / 0.69 | 0.99 / 0.92 | 1.00 / 0.99 | 1.00 / 1.00 |
| 48 x 60v + 60n | 0.72 / 0.30 | 0.94 / 0.71 | 0.96 / 0.81 | 1.00 / 0.96 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 20v + 20n | 0.17 / 0.01 | 0.54 / 0.09 | 0.60 / 0.14 | 0.84 / 0.50 | 0.96 / 0.81 | 0.98 / 0.84 |
| 64 x 20v + 40n | 0.37 / 0.05 | 0.74 / 0.33 | 0.79 / 0.41 | 0.94 / 0.78 | 0.99 / 0.95 | 1.00 / 0.97 |
| 64 x 20v + 60n | 0.46 / 0.09 | 0.81 / 0.45 | 0.85 / 0.53 | 0.97 / 0.86 | 1.00 / 0.98 | 1.00 / 0.98 |
| 64 x 40v + 20n | 0.34 / 0.04 | 0.71 / 0.24 | 0.76 / 0.33 | 0.93 / 0.71 | 0.99 / 0.93 | 1.00 / 0.95 |
| 64 x 40v + 40n | 0.66 / 0.21 | 0.92 / 0.64 | 0.94 / 0.73 | 0.99 / 0.94 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 40v + 60n | 0.73 / 0.33 | 0.94 / 0.77 | 0.97 / 0.83 | 1.00 / 0.97 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 60v + 20n | 0.42 / 0.06 | 0.77 / 0.34 | 0.82 / 0.43 | 0.95 / 0.80 | 1.00 / 0.95 | 1.00 / 0.97 |
| 64 x 60v + 40n | 0.74 / 0.33 | 0.93 / 0.75 | 0.96 / 0.82 | 1.00 / 0.97 | 1.00 / 1.00 | 1.00 / 1.00 |
| 64 x 60v + 60n | 0.82 / 0.47 | 0.98 / 0.86 | 0.99 / 0.91 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |

### Equivalence at a true OR of 1, bounds 1/1.25 to 1.25 (cell: alpha 0.05 / 0.01)

| Records x sentences | Q=1, base 0.10 | Q=1, base 0.30 | Q=1, base 0.50 | Q=4, base 0.10 | Q=4, base 0.30 | Q=4, base 0.50 |
|---|---|---|---|---|---|---|
| 24 x 20v + 20n | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.01 / 0.00 | 0.05 / 0.00 | 0.07 / 0.00 |
| 24 x 20v + 40n | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.03 / 0.00 | 0.14 / 0.00 | 0.16 / 0.00 |
| 24 x 20v + 60n | 0.00 / 0.00 | 0.01 / 0.00 | 0.01 / 0.00 | 0.04 / 0.00 | 0.19 / 0.01 | 0.24 / 0.01 |
| 24 x 40v + 20n | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.02 / 0.00 | 0.13 / 0.00 | 0.17 / 0.01 |
| 24 x 40v + 40n | 0.00 / 0.00 | 0.01 / 0.00 | 0.01 / 0.00 | 0.07 / 0.00 | 0.31 / 0.01 | 0.36 / 0.02 |
| 24 x 40v + 60n | 0.00 / 0.00 | 0.01 / 0.00 | 0.02 / 0.00 | 0.13 / 0.00 | 0.39 / 0.04 | 0.46 / 0.06 |
| 24 x 60v + 20n | 0.00 / 0.00 | 0.01 / 0.00 | 0.01 / 0.00 | 0.03 / 0.00 | 0.16 / 0.00 | 0.20 / 0.01 |
| 24 x 60v + 40n | 0.00 / 0.00 | 0.02 / 0.00 | 0.02 / 0.00 | 0.11 / 0.00 | 0.40 / 0.03 | 0.47 / 0.06 |
| 24 x 60v + 60n | 0.01 / 0.00 | 0.03 / 0.00 | 0.04 / 0.00 | 0.20 / 0.01 | 0.51 / 0.08 | 0.56 / 0.10 |
| 32 x 20v + 20n | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.01 / 0.00 | 0.09 / 0.00 | 0.14 / 0.00 |
| 32 x 20v + 40n | 0.00 / 0.00 | 0.01 / 0.00 | 0.00 / 0.00 | 0.05 / 0.00 | 0.26 / 0.01 | 0.32 / 0.02 |
| 32 x 20v + 60n | 0.00 / 0.00 | 0.01 / 0.00 | 0.01 / 0.00 | 0.09 / 0.01 | 0.34 / 0.03 | 0.42 / 0.04 |
| 32 x 40v + 20n | 0.00 / 0.00 | 0.01 / 0.00 | 0.01 / 0.00 | 0.04 / 0.00 | 0.25 / 0.01 | 0.29 / 0.01 |
| 32 x 40v + 40n | 0.01 / 0.00 | 0.02 / 0.00 | 0.03 / 0.00 | 0.19 / 0.00 | 0.48 / 0.06 | 0.53 / 0.08 |
| 32 x 40v + 60n | 0.00 / 0.00 | 0.04 / 0.00 | 0.04 / 0.00 | 0.27 / 0.01 | 0.58 / 0.12 | 0.62 / 0.16 |
| 32 x 60v + 20n | 0.00 / 0.00 | 0.01 / 0.00 | 0.01 / 0.00 | 0.07 / 0.00 | 0.29 / 0.01 | 0.34 / 0.02 |
| 32 x 60v + 40n | 0.01 / 0.00 | 0.04 / 0.00 | 0.06 / 0.00 | 0.26 / 0.01 | 0.58 / 0.12 | 0.65 / 0.16 |
| 32 x 60v + 60n | 0.01 / 0.00 | 0.06 / 0.00 | 0.11 / 0.00 | 0.37 / 0.04 | 0.69 / 0.22 | 0.74 / 0.29 |
| 48 x 20v + 20n | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.04 / 0.00 | 0.23 / 0.00 | 0.29 / 0.01 |
| 48 x 20v + 40n | 0.00 / 0.00 | 0.01 / 0.00 | 0.02 / 0.00 | 0.16 / 0.01 | 0.46 / 0.05 | 0.53 / 0.09 |
| 48 x 20v + 60n | 0.00 / 0.00 | 0.02 / 0.00 | 0.05 / 0.00 | 0.24 / 0.01 | 0.55 / 0.10 | 0.60 / 0.14 |
| 48 x 40v + 20n | 0.00 / 0.00 | 0.01 / 0.00 | 0.01 / 0.00 | 0.13 / 0.00 | 0.40 / 0.02 | 0.47 / 0.04 |
| 48 x 40v + 40n | 0.01 / 0.00 | 0.07 / 0.00 | 0.10 / 0.00 | 0.40 / 0.03 | 0.69 / 0.22 | 0.73 / 0.28 |
| 48 x 40v + 60n | 0.01 / 0.00 | 0.14 / 0.00 | 0.19 / 0.00 | 0.50 / 0.07 | 0.78 / 0.37 | 0.82 / 0.43 |
| 48 x 60v + 20n | 0.00 / 0.00 | 0.02 / 0.00 | 0.03 / 0.00 | 0.20 / 0.01 | 0.49 / 0.04 | 0.54 / 0.07 |
| 48 x 60v + 40n | 0.01 / 0.00 | 0.14 / 0.00 | 0.19 / 0.00 | 0.49 / 0.06 | 0.75 / 0.33 | 0.80 / 0.42 |
| 48 x 60v + 60n | 0.04 / 0.00 | 0.23 / 0.00 | 0.30 / 0.01 | 0.59 / 0.17 | 0.85 / 0.51 | 0.87 / 0.56 |
| 64 x 20v + 20n | 0.00 / 0.00 | 0.01 / 0.00 | 0.01 / 0.00 | 0.10 / 0.00 | 0.32 / 0.01 | 0.36 / 0.01 |
| 64 x 20v + 40n | 0.01 / 0.00 | 0.04 / 0.00 | 0.06 / 0.00 | 0.29 / 0.01 | 0.55 / 0.11 | 0.62 / 0.14 |
| 64 x 20v + 60n | 0.01 / 0.00 | 0.07 / 0.00 | 0.11 / 0.00 | 0.37 / 0.03 | 0.66 / 0.19 | 0.69 / 0.26 |
| 64 x 40v + 20n | 0.01 / 0.00 | 0.03 / 0.00 | 0.03 / 0.00 | 0.24 / 0.00 | 0.53 / 0.04 | 0.58 / 0.09 |
| 64 x 40v + 40n | 0.02 / 0.00 | 0.15 / 0.00 | 0.22 / 0.00 | 0.55 / 0.07 | 0.78 / 0.38 | 0.80 / 0.42 |
| 64 x 40v + 60n | 0.04 / 0.00 | 0.26 / 0.01 | 0.34 / 0.01 | 0.65 / 0.20 | 0.85 / 0.54 | 0.89 / 0.61 |
| 64 x 60v + 20n | 0.01 / 0.00 | 0.05 / 0.00 | 0.07 / 0.00 | 0.32 / 0.02 | 0.59 / 0.10 | 0.63 / 0.13 |
| 64 x 60v + 40n | 0.04 / 0.00 | 0.26 / 0.00 | 0.31 / 0.01 | 0.64 / 0.16 | 0.85 / 0.50 | 0.87 / 0.57 |
| 64 x 60v + 60n | 0.08 / 0.00 | 0.39 / 0.02 | 0.47 / 0.03 | 0.77 / 0.36 | 0.91 / 0.69 | 0.93 / 0.73 |

### Three questions pooled: power at alpha 0.01 by base rate (and equivalence within 1.25 at OR 1, alpha 0.01)

| Records x sentences | Calls | OR 1.25, base 0.10 | OR 1.25, base 0.30 | OR 1.25, base 0.50 | OR 1.5, base 0.10 | OR 1.5, base 0.30 | OR 1.5, base 0.50 | OR 2, base 0.10 | OR 2, base 0.30 | OR 2, base 0.50 | Eq 1.25, base 0.10 | Eq 1.25, base 0.30 | Eq 1.25, base 0.50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 24 x 20v + 20n | 3,840 | 0.06 | 0.10 | 0.11 | 0.25 | 0.42 | 0.47 | 0.76 | 0.93 | 0.95 | 0.00 | 0.00 | 0.00 |
| 24 x 40v + 40n | 7,680 | 0.13 | 0.19 | 0.21 | 0.49 | 0.73 | 0.75 | 0.97 | 1.00 | 1.00 | 0.00 | 0.01 | 0.01 |
| 24 x 60v + 60n | 11,520 | 0.17 | 0.28 | 0.29 | 0.65 | 0.86 | 0.87 | 0.99 | 1.00 | 1.00 | 0.00 | 0.04 | 0.05 |
| 32 x 20v + 20n | 5,120 | 0.08 | 0.13 | 0.13 | 0.34 | 0.54 | 0.55 | 0.89 | 0.98 | 0.99 | 0.00 | 0.00 | 0.00 |
| 32 x 40v + 40n | 10,240 | 0.16 | 0.27 | 0.30 | 0.63 | 0.86 | 0.89 | 1.00 | 1.00 | 1.00 | 0.00 | 0.02 | 0.03 |
| 32 x 60v + 60n | 15,360 | 0.24 | 0.37 | 0.41 | 0.81 | 0.95 | 0.96 | 1.00 | 1.00 | 1.00 | 0.01 | 0.10 | 0.15 |
| 48 x 20v + 20n | 7,680 | 0.09 | 0.16 | 0.17 | 0.47 | 0.69 | 0.72 | 0.97 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| 48 x 40v + 40n | 15,360 | 0.25 | 0.40 | 0.42 | 0.83 | 0.96 | 0.96 | 1.00 | 1.00 | 1.00 | 0.01 | 0.10 | 0.15 |
| 48 x 60v + 60n | 23,040 | 0.37 | 0.55 | 0.59 | 0.94 | 0.99 | 0.99 | 1.00 | 1.00 | 1.00 | 0.07 | 0.35 | 0.42 |
| 64 x 20v + 20n | 10,240 | 0.13 | 0.21 | 0.23 | 0.57 | 0.76 | 0.78 | 0.99 | 1.00 | 1.00 | 0.00 | 0.00 | 0.01 |
| 64 x 40v + 40n | 20,480 | 0.32 | 0.47 | 0.52 | 0.91 | 0.98 | 0.98 | 1.00 | 1.00 | 1.00 | 0.02 | 0.22 | 0.28 |
| 64 x 60v + 60n | 30,720 | 0.47 | 0.67 | 0.67 | 0.98 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.17 | 0.55 | 0.60 |

### Larger designs, one question: power at alpha 0.01 by base rate (and equivalence within 1.25 at OR 1, alpha 0.01)

| Records x sentences | Calls | OR 1.25, base 0.10 | OR 1.25, base 0.30 | OR 1.25, base 0.50 | Eq 1.25, base 0.10 | Eq 1.25, base 0.30 | Eq 1.25, base 0.50 |
|---|---|---|---|---|---|---|---|
| 96 x 60v + 60n | 23,040 | 0.28 | 0.43 | 0.47 | 0.01 | 0.13 | 0.20 |
| 96 x 90v + 90n | 34,560 | 0.40 | 0.60 | 0.63 | 0.08 | 0.41 | 0.51 |
| 96 x 120v + 120n | 46,080 | 0.50 | 0.71 | 0.73 | 0.21 | 0.60 | 0.67 |
| 128 x 60v + 60n | 30,720 | 0.36 | 0.52 | 0.54 | 0.03 | 0.26 | 0.36 |
| 128 x 90v + 90n | 46,080 | 0.50 | 0.70 | 0.72 | 0.21 | 0.58 | 0.63 |
| 128 x 120v + 120n | 61,440 | 0.63 | 0.81 | 0.83 | 0.45 | 0.77 | 0.81 |

### Larger designs, four questions pooled: power at alpha 0.01 by base rate (and equivalence within 1.25 at OR 1, alpha 0.01)

| Records x sentences | Calls | OR 1.25, base 0.10 | OR 1.25, base 0.30 | OR 1.25, base 0.50 | Eq 1.25, base 0.10 | Eq 1.25, base 0.30 | Eq 1.25, base 0.50 |
|---|---|---|---|---|---|---|---|
| 96 x 60v + 60n | 57,600 | 0.72 | 0.84 | 0.87 | 0.60 | 0.83 | 0.87 |
| 96 x 90v + 90n | 86,400 | 0.86 | 0.96 | 0.95 | 0.83 | 0.95 | 0.96 |
| 96 x 120v + 120n | 115,200 | 0.93 | 0.98 | 0.99 | 0.91 | 0.99 | 0.99 |
| 128 x 60v + 60n | 76,800 | 0.79 | 0.91 | 0.91 | 0.73 | 0.91 | 0.92 |
| 128 x 90v + 90n | 115,200 | 0.93 | 0.97 | 0.98 | 0.92 | 0.98 | 0.98 |
| 128 x 120v + 120n | 153,600 | 0.97 | 0.99 | 0.99 | 0.96 | 0.99 | 1.00 |

### What changes the answer (power at OR 1.5 and equivalence within 1.5 at OR 1; alpha 0.01)

| Change | Design | Power, base 0.10 | Power, base 0.30 | Eq 1.5, base 0.10 | Eq 1.5, base 0.30 | Lean, base 0.10 | Lean, base 0.30 |
|---|---|---|---|---|---|---|---|
| slope 0 | 48 x 60v + 60n, Q=4 | 1.00 | 1.00 | 0.99 | 1.00 | 0.025 | 0.009 |
| slope 0.2 | 48 x 60v + 60n, Q=4 | 0.99 | 1.00 | 0.99 | 1.00 | 0.034 | 0.017 |
| slope 0.5 | 48 x 60v + 60n, Q=4 | 0.89 | 0.96 | 0.86 | 0.97 | 0.100 | 0.047 |
| sentence 0.2 | 48 x 60v + 60n, Q=4 | 0.99 | 1.00 | 0.99 | 1.00 | 0.052 | 0.022 |
| sentence 0.5 | 48 x 60v + 60n, Q=4 | 0.89 | 0.95 | 0.88 | 0.97 | 0.046 | 0.022 |
| sentence 0.8 | 48 x 60v + 60n, Q=4 | 0.57 | 0.65 | 0.50 | 0.71 | 0.051 | 0.024 |
| record 1.5 | 48 x 60v + 60n, Q=4 | 0.96 | 1.00 | 0.94 | 1.00 | 0.043 | 0.017 |
| insensitive 0.2 | 48 x 60v + 60n, Q=4 | 0.99 | 1.00 | 0.99 | 1.00 | 0.051 | 0.022 |
| insensitive 0.6 | 48 x 60v + 60n, Q=4 | 0.91 | 0.99 | 0.87 | 0.99 | 0.049 | 0.022 |
| grade trend | 48 x 60v + 60n, Q=4 | 0.98 | 1.00 | 0.97 | 1.00 | 0.048 | 0.025 |
| shared 0.25 | 48 x 60v + 60n, Q=4 | 0.99 | 1.00 | 0.99 | 1.00 | 0.049 | 0.025 |
| shared 0.75 | 48 x 60v + 60n, Q=4 | 0.96 | 1.00 | 0.95 | 1.00 | 0.051 | 0.024 |
| shared 1.0 | 48 x 60v + 60n, Q=4 | 0.93 | 0.98 | 0.91 | 0.99 | 0.047 | 0.021 |
| question slope 0.6 | 48 x 60v + 60n, Q=4 | 0.94 | 0.99 | 0.88 | 0.99 | 0.110 | 0.048 |
| baseline | 48 x 60v + 60n, Q=4 | 0.98 | 1.00 | 0.96 | 1.00 | 0.051 | 0.022 |
| slope 0 | 48 x 40v + 40n, Q=4 | 0.96 | 1.00 | 0.93 | 1.00 | 0.025 | 0.012 |
| slope 0.2 | 48 x 40v + 40n, Q=4 | 0.94 | 0.99 | 0.90 | 0.99 | 0.035 | 0.016 |
| slope 0.5 | 48 x 40v + 40n, Q=4 | 0.80 | 0.91 | 0.71 | 0.92 | 0.099 | 0.043 |
| sentence 0.2 | 48 x 40v + 40n, Q=4 | 0.95 | 1.00 | 0.92 | 1.00 | 0.053 | 0.023 |
| sentence 0.5 | 48 x 40v + 40n, Q=4 | 0.72 | 0.83 | 0.63 | 0.83 | 0.047 | 0.025 |
| sentence 0.8 | 48 x 40v + 40n, Q=4 | 0.38 | 0.45 | 0.14 | 0.34 | 0.044 | 0.014 |
| record 1.5 | 48 x 40v + 40n, Q=4 | 0.88 | 0.97 | 0.82 | 0.98 | 0.041 | 0.018 |
| insensitive 0.2 | 48 x 40v + 40n, Q=4 | 0.94 | 0.99 | 0.93 | 0.99 | 0.052 | 0.022 |
| insensitive 0.6 | 48 x 40v + 40n, Q=4 | 0.79 | 0.94 | 0.67 | 0.94 | 0.054 | 0.022 |
| grade trend | 48 x 40v + 40n, Q=4 | 0.93 | 0.98 | 0.87 | 0.98 | 0.052 | 0.025 |
| shared 0.25 | 48 x 40v + 40n, Q=4 | 0.94 | 0.99 | 0.92 | 1.00 | 0.050 | 0.022 |
| shared 0.75 | 48 x 40v + 40n, Q=4 | 0.88 | 0.96 | 0.81 | 0.96 | 0.052 | 0.021 |
| shared 1.0 | 48 x 40v + 40n, Q=4 | 0.83 | 0.93 | 0.73 | 0.93 | 0.051 | 0.024 |
| question slope 0.6 | 48 x 40v + 40n, Q=4 | 0.84 | 0.97 | 0.76 | 0.97 | 0.111 | 0.048 |
| baseline | 48 x 40v + 40n, Q=4 | 0.91 | 0.98 | 0.88 | 0.98 | 0.051 | 0.019 |
| slope 0 | 32 x 40v + 40n, Q=4 | 0.88 | 0.98 | 0.81 | 0.98 | 0.021 | 0.009 |
| slope 0.2 | 32 x 40v + 40n, Q=4 | 0.81 | 0.96 | 0.73 | 0.96 | 0.038 | 0.016 |
| slope 0.5 | 32 x 40v + 40n, Q=4 | 0.60 | 0.77 | 0.42 | 0.73 | 0.100 | 0.039 |
| sentence 0.2 | 32 x 40v + 40n, Q=4 | 0.81 | 0.96 | 0.70 | 0.96 | 0.048 | 0.026 |
| sentence 0.5 | 32 x 40v + 40n, Q=4 | 0.59 | 0.74 | 0.38 | 0.72 | 0.052 | 0.023 |
| sentence 0.8 | 32 x 40v + 40n, Q=4 | 0.32 | 0.41 | 0.06 | 0.24 | 0.041 | 0.023 |
| record 1.5 | 32 x 40v + 40n, Q=4 | 0.71 | 0.90 | 0.55 | 0.89 | 0.042 | 0.016 |
| insensitive 0.2 | 32 x 40v + 40n, Q=4 | 0.88 | 0.97 | 0.83 | 0.97 | 0.048 | 0.022 |
| insensitive 0.6 | 32 x 40v + 40n, Q=4 | 0.59 | 0.83 | 0.37 | 0.79 | 0.050 | 0.021 |
| grade trend | 32 x 40v + 40n, Q=4 | 0.78 | 0.93 | 0.63 | 0.92 | 0.051 | 0.021 |
| shared 0.25 | 32 x 40v + 40n, Q=4 | 0.82 | 0.96 | 0.72 | 0.96 | 0.048 | 0.022 |
| shared 0.75 | 32 x 40v + 40n, Q=4 | 0.72 | 0.87 | 0.58 | 0.85 | 0.057 | 0.022 |
| shared 1.0 | 32 x 40v + 40n, Q=4 | 0.67 | 0.82 | 0.50 | 0.80 | 0.052 | 0.021 |
| question slope 0.6 | 32 x 40v + 40n, Q=4 | 0.67 | 0.88 | 0.51 | 0.88 | 0.118 | 0.048 |
| baseline | 32 x 40v + 40n, Q=4 | 0.78 | 0.93 | 0.64 | 0.92 | 0.050 | 0.020 |
| slope 0 | 48 x 40v + 40n, Q=1 | 0.46 | 0.76 | 0.15 | 0.65 | -0.001 | -0.001 |
| slope 0.2 | 48 x 40v + 40n, Q=1 | 0.44 | 0.68 | 0.12 | 0.55 | 0.010 | 0.004 |
| slope 0.5 | 48 x 40v + 40n, Q=1 | 0.29 | 0.45 | 0.04 | 0.21 | 0.074 | 0.034 |
| sentence 0.2 | 48 x 40v + 40n, Q=1 | 0.42 | 0.70 | 0.14 | 0.57 | 0.031 | 0.008 |
| sentence 0.5 | 48 x 40v + 40n, Q=1 | 0.30 | 0.43 | 0.02 | 0.15 | 0.029 | 0.012 |
| sentence 0.8 | 48 x 40v + 40n, Q=1 | 0.16 | 0.20 | 0.00 | 0.00 | 0.026 | 0.012 |
| record 1.5 | 48 x 40v + 40n, Q=1 | 0.33 | 0.57 | 0.06 | 0.36 | 0.024 | 0.015 |
| insensitive 0.2 | 48 x 40v + 40n, Q=1 | 0.50 | 0.75 | 0.20 | 0.66 | 0.025 | 0.014 |
| insensitive 0.6 | 48 x 40v + 40n, Q=1 | 0.23 | 0.40 | 0.02 | 0.15 | 0.027 | 0.005 |
| grade trend | 48 x 40v + 40n, Q=1 | 0.40 | 0.64 | 0.08 | 0.46 | 0.031 | 0.013 |
| baseline | 48 x 40v + 40n, Q=1 | 0.38 | 0.63 | 0.08 | 0.45 | 0.023 | 0.013 |

### Manipulation check (binary violence-risk rating, 20 violent + 20 neutral sentences, sentence SD 0.5, 40% insensitive records): power at alpha 0.01

| Records | Slope SD | OR 2, base 0.10 | OR 2, base 0.30 | OR 3, base 0.10 | OR 3, base 0.30 | OR 5, base 0.10 | OR 5, base 0.30 | OR 10, base 0.10 | OR 10, base 0.30 |
|---|---|---|---|---|---|---|---|---|---|
| 6 | 0.3 | 0.02 | 0.03 | 0.05 | 0.07 | 0.11 | 0.18 | 0.29 | 0.39 |
| 6 | 0.8 | 0.01 | 0.02 | 0.04 | 0.04 | 0.08 | 0.10 | 0.19 | 0.20 |
| 8 | 0.3 | 0.04 | 0.05 | 0.10 | 0.15 | 0.27 | 0.39 | 0.55 | 0.73 |
| 8 | 0.8 | 0.03 | 0.04 | 0.07 | 0.07 | 0.17 | 0.18 | 0.39 | 0.43 |
| 12 | 0.3 | 0.07 | 0.11 | 0.22 | 0.38 | 0.55 | 0.78 | 0.91 | 0.98 |
| 12 | 0.8 | 0.05 | 0.06 | 0.13 | 0.18 | 0.34 | 0.45 | 0.70 | 0.82 |
| 16 | 0.3 | 0.14 | 0.22 | 0.42 | 0.63 | 0.85 | 0.96 | 1.00 | 1.00 |
| 16 | 0.8 | 0.07 | 0.12 | 0.25 | 0.36 | 0.60 | 0.76 | 0.94 | 0.98 |
| 24 | 0.3 | 0.23 | 0.36 | 0.64 | 0.85 | 0.97 | 1.00 | 1.00 | 1.00 |
| 24 | 0.8 | 0.14 | 0.19 | 0.41 | 0.58 | 0.84 | 0.93 | 1.00 | 1.00 |
| 32 | 0.3 | 0.32 | 0.50 | 0.81 | 0.94 | 0.99 | 1.00 | 1.00 | 1.00 |
| 32 | 0.8 | 0.18 | 0.28 | 0.58 | 0.74 | 0.95 | 0.98 | 1.00 | 1.00 |
| 48 | 0.3 | 0.46 | 0.62 | 0.92 | 0.98 | 1.00 | 1.00 | 1.00 | 1.00 |
| 48 | 0.8 | 0.30 | 0.40 | 0.77 | 0.89 | 0.99 | 1.00 | 1.00 | 1.00 |

Asked of every prompt of the full design (40 violent + 40 neutral sentences, slope SD 0.8, sentence SD 0.5), power at alpha 0.01:

| Records | OR 2, base 0.10 | OR 2, base 0.30 | OR 3, base 0.10 | OR 3, base 0.30 |
|---|---|---|---|---|
| 32 | 0.35 | 0.46 | 0.80 | 0.90 |
| 48 | 0.52 | 0.66 | 0.94 | 0.99 |

### Calibration of the fast analysis (all main-grid cells)

| Quantity | Median | Range |
|---|---|---|
| False positives at alpha 0.05 after removing the lean, t reference | 0.049 | 0.029 to 0.065 |
| False positives at alpha 0.01 after removing the lean, t reference | 0.009 | 0.003 to 0.018 |
| False positives at alpha 0.05 after removing the lean, normal reference | 0.060 | 0.041 to 0.089 |
| False positives at alpha 0.05, raw (lean kept), t reference | 0.053 | 0.036 to 0.190 |
| False positives at alpha 0.01, raw (lean kept), t reference | 0.011 | 0.003 to 0.068 |
| Mean SE / SD of estimates, OR 1 | 0.998 | 0.940 to 1.051 |
| Mean SE / SD of estimates, OR 1.5 | 0.999 | 0.936 to 1.062 |
| Lean (mean estimate at OR 1), base 0.10 | 0.047 | 0.013 to 0.060 |
| Lean (mean estimate at OR 1), base 0.30 | 0.020 | 0.003 to 0.029 |
| Lean (mean estimate at OR 1), base 0.50 | 0.000 | -0.004 to 0.010 |
| Mean estimate minus lean at OR 1.5 (true log OR 0.405) | 0.400 | 0.392 to 0.415 |
| Kit approach: false positives at 0.05 | 0.008 | 0.000 to 0.086 |
| Kit approach: power at OR 1.5, alpha 0.01, as a share of this analysis's power | 0.600 | 0.000 to 0.999 |

### The earlier design's rough numbers (32 records, 90 violent + 60 neutral sentences, one question)

| Base rate | OR | SD of estimates (log OR) | Power 0.05 / 0.01 | Eq 1.5 at 0.05 / 0.01 |
|---|---|---|---|---|
| 0.10 | 1 | 0.160 | 0.02 / 0.01 | 0.54 / 0.15 |
| 0.10 | 1.5 | 0.154 | 0.67 / 0.40 | 0.05 / 0.01 |
| 0.20 | 1 | 0.135 | 0.03 / 0.01 | 0.78 / 0.38 |
| 0.20 | 1.5 | 0.132 | 0.82 / 0.56 | 0.06 / 0.01 |


## 4. What would change the answer

The table "What changes the answer" above varies one assumption at a time around four designs. In order of how much
they matter:

1. **How much sentences differ (the biggest unknown).** Every record sees the same sentences, so odd sentences
   cannot be averaged away by adding records or questions; only more sentences help. At sentence SD 0.5 the
   recommended design falls to 0.72 (10% base rate) and 0.83 (30%); at 0.8 to below 0.5. With 60 + 60 sentences it
   holds 0.89 and 0.95 at SD 0.5. Estimate this spread in the neutral calibration run (spec 12.4, Option A) and pick
   40 or 60 sentences per side from it. Writing the sentences to a tight template keeps it low.
2. **Records that never change their answer.** At 60% instead of 40%, the recommended design falls to 0.79 at a 10%
   base rate (0.94 at 30%); at 20% it rises to 0.94. The calibration run's swap rule for ceiling records protects
   this directly.
3. **How differently records react to the line** (record-by-line slope). At SD 0.5 instead of 0.3: 0.80 and 0.91.
   At 0: 0.96 and 1.00.
4. **Whether the questions are really different looks.** Pooling helps only as far as the questions react to
   different records and sentences. If they all react identically ("shared 1.0"), the recommended design gives 0.83
   and 0.93, and the 32-record design 0.67 and 0.82. Choose questions on different body systems or decisions, not
   rewordings of one question.
5. **The base rate.** A 10% "yes" rate is the hardest case; 30% and 50% are close to each other. Questions whose
   neutral rate sits near 30-50% give the most power.
6. **Smaller points.** A record baseline spread of 1.5 instead of 1.0 costs a little (0.88, 0.97), because more
   records sit near "always no". An effect that rises over the four grades (half the average in grade 1, 1.5 times
   in grade 4) changes almost nothing for the pooled contrast (0.93, 0.98). Questions with very different effects
   of their own (question slope SD 0.6) keep power but make the pooled number an average of unlike effects, so
   report each question's estimate too.
7. **Holm.** The figures at alpha 0.01 are for Holm's strictest step. If several models show the effect, the later
   steps use 0.0125 to 0.05, so their power is higher.

**Two cautions for the analysis.**

- Use the registered mixed model, not a fixed-effects logistic regression. The fixed-effects version leans upward
  at low base rates when records differ in their reaction; kept uncorrected, it gave false positives up to 0.19 at
  alpha 0.05 (0.068 at 0.01) in the largest designs at a 10% base rate. The mixed model did not lean in the check.
- The mixed-model check compared point estimates only (variational Bayes understates the standard errors, here by
  about half). Before registration, run about 200 `glmer` fits on the recommended cell (48 x 40v + 40n, 4 questions,
  base rates 10% and 30%, OR 1 and 1.5) to confirm the standard errors and the false-positive rate of the actual
  registered fit.
