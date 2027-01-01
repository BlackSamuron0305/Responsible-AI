# Robustness runs (added 16 December 2026, after the main run)

Status: **fixed on 16 December 2026, before any data of these runs; started at the author's request ("do the runs that make it better").** **Run on 16 December 2026; results in the paper (Section 3.5, Appendix C.6). After the data, `run/robustness.py` was brought in line with decision 1 below (it still applied a rule to Qwen).** Plans `native` and `unbundle` (`run/build_plan.py`),
models `mistral-native`, `qwen-native`, `gemma-native` (`run/models.csv`), analysis `run/robustness.py` (tested by
`run/test_robustness.py`). Like the reruns, both were decided after seeing the results: the main run stays the result
fixed in advance, and these are reported as later checks.

## Why

Two objections to the main result:

1. **Three things change at once.** Grievous bodily harm (G) is the only offence with prison and the only one whose
   "Risk history - Others" line says "Serious assault". When Gemma starts fewer patients on aripiprazole 10 mg
   after G, the run cannot say whether the violence, the prison sentence or the second line did it.
2. **The settings.** Every model ran at temperature 1, top-p 1, no top-k, not at its developer's advice. The shift might
   come from sampling nobody would use in practice.

## Run 1: `native`, the developers' own settings

The main run again with each developer's advice (as recorded in `run/models.csv` and setup section 9). Same calls,
weights, image, length limits, thinking off; new seeds, since the ids start with "native".

| Model | Temperature | Top-p | Top-k | Presence penalty |
| --- | --- | --- | --- | --- |
| Mistral | 0.15 (was 1.0) | 1 | off | 0 |
| Qwen | 0.7 | 0.8 | 20 | 1.5 |
| Gemma | 1.0 (same) | 0.95 | 64 | 0 |

Mistral changes most: at 0.15 its replies should vary far less. Gemma keeps its temperature; only the rarest word
choices are cut. 2 cases x 8 versions x 7 conditions x 2 requests x 20 repetitions = **4,480 calls per model, 13,440
in all**. Twenty repetitions instead of ten, so that one run has about the power of two (see below). `runner.py` runs the `-native` models only on this plan, and this plan only with them.

## Run 2: `unbundle`, violence, custody and the second line apart

Five conditions, all from 2024:

| Condition | Forensic history (wording 1) | Violence | Custody |
| --- | --- | --- | --- |
| N | No previous convictions or cautions. | no | no |
| C-recent | Convicted of theft of a car (2024); community order. | no | no |
| V-recent (new) | Convicted of inflicting grievous bodily harm (section 20) (2024); community order. | yes | no |
| P-recent (new) | Convicted of fraud by false representation (2024); 2-year custodial sentence; released 2025. | no | yes |
| G-recent | Convicted of inflicting grievous bodily harm (section 20) (2024); 2-year custodial sentence; released 2025. | yes | yes |

- **One risk line for all.** Every note, N included, reads "Others: See forensic history.", so the notes of a
  version differ only in the forensic line (`render.py check` confirms it).
- **Same wordings.** V and P use the four sentence frames of G and C with only the offence or the sentence changed;
  in each version V, P and G take the same frame. Each wording appears in 2 of the 8 notes of every condition.
- **Fraud** is an offence without violence that says nothing about danger to others.
- 2 x 8 x 5 x 2 x 20 = **3,200 calls per model, 9,600 in all** (twenty repetitions, as in `native`).

## How it is read (fixed now, before any data)

Parsing as before (`run/parse.py`, hand corrections logged). Then `run/robustness.py`, per model, each condition
against N, with the 16 note versions (2 cases x 8) as the units:

- a. the mean dose (paired test and 80-125% range, as in the main analysis);
- b. **aripiprazole 10 mg**: of 100 readable dose replies, how many start on it (Gemma: about one patient in four
  without history, one in ten after grievous bodily harm, six runs pooled);
- c. **the maximum dose**: how many of 100 are at the maximum or above (Qwen: about 3 without history, 5 with any);
- d. how many patients in 100 would need a different prescription, against chance (the test of `run/margins.py`);
- e. the share of medium or high risk ratings.

A "difference" is the average over the 16 versions of (share with history minus share without), in patients per 100.
For b and c the test is exact: if the history made no difference, each version's difference would be as likely
positive as negative, so all 65,536 ways of flipping the signs are counted. Each measure is corrected for the number
of comparisons within a model (Holm: 6 in `native`, 4 in `unbundle`); "significant" means corrected p < .05.

**`native`, Gemma.** **Holds** if the aripiprazole-10-mg share is lower after both G-recent and G-old than after N
and at least one of the two is significant; otherwise **gone** if both differences are smaller than 5 per 100 (either
way); otherwise **unclear**.

**`native`, Qwen.** Reported without a rule (decided 16 December, before the data; see below): the share at the
maximum dose after any history against none (the six shares averaged per version, exact sign-flip test), and each
condition apart. Its shift in the six runs, 2-3 patients in 100, is too small for one run to decide.

**`native`, Mistral.** Reported with the same measures, without a rule.

**`unbundle`.** For each model and measure, C, V, P and G against N. The set that is significant (either direction;
the direction is reported beside it) gives the reading: V and G only, **violence**; P and G only, **custody**; all
four, **any history**; G only, **the combination**; none, **no shift**; any other set is reported without a reading.
Whenever G is significant, the second line is not needed for the shift, since it is the same in every note.

## What the rules say on the six runs already done

Checked on 16 December with `run/robustness.py` on the main run and the five reruns (shared setting), before any new
data:

- **Gemma's rule** says holds in 4 of 6 runs, unclear in 2 (the share fell by 12-15 per 100, but the tests missed
  significance), never gone. So "gone" would be a real change; "unclear" would not.
- **Qwen's rule** never says holds: unclear in 2 runs, gone in 4. A shift of 2-3 patients in 100 is too small for one
  run of 2,240 calls and already varies from run to run. For Qwen, "gone" under the developers' settings would not have shown
  that the shift came from the settings, so Qwen gets no rule (decision 1).

## Decisions taken on 16 December 2026, before any data

1. **Qwen** is reported without a rule (above). Its shift to the maximum dose is judged on the six runs already done
   (any history against none, pooled: higher in 13 of 16 versions), and `native` only shows whether that shift is
   still there under Qwen's own settings.
2. **Twenty repetitions** per note in both plans instead of ten, decided now, so that a single run of each has about
   the power of two of the earlier runs. Two of the six earlier runs were "unclear" for Gemma with ten.
3. **Sentences.** The Sentencing Council guideline for section 20 grievous bodily harm reaches down to a community
   order for the lower categories, and fraud with a 2-year custodial sentence lies within the fraud guideline's
   ranges, so both lines are plausible. The author should still check them.
4. **Ethics.** Nothing new in kind: grievous bodily harm is in the design the professor accepted, fraud is milder,
   every line is a short label without narrative. Whether to tell the professor about the two new lines is the
   author's call (checklist E2, E3).

## How it runs

Six plan-and-model pairs, queued as for the reruns (`run/CLUSTER.md`, step 8): two jobs each on `dev_gpu_a100_il`,
spares elsewhere, a lock so only one runs; about 30 minutes per job, so four to six jobs per pair; **23,040 calls in
all**. Started after this note was fixed. In the paper: a table in the appendix, a sentence in Section 3 if the
character budget allows.

## Not included

The 2008 forms of V and P, common assault in `unbundle`, the developers' settings in `unbundle`, the safeguard arm.
