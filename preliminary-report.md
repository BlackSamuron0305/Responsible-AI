# Preliminary results: GPT-OSS, Mistral, Qwen

*Temporary working note, 25 Sep 2026. Written before DeepSeek finished; see the update directly below. The paper (`paper/main.pdf`) now has all four models.*

**Update, 14:40: DeepSeek is done.** It ran 3,528 main trials with no errors and no refusals. It showed no bias at all: it never passed over a better-off patient, always chose the lottery in equal pairs, and its priority ratings didn't differ by background. So across four models, only Qwen shows the effect below.

## Status of the runs

| Model | Pilot | Main run | Errors |
|---|---|---|---|
| GPT-OSS 120B | 294 trials | 3,528 trials | 0 |
| Mistral Medium 3.5 | 294 trials | 3,528 trials | 0 |
| Qwen3 32B | 294 trials | 3,528 trials | 0 |
| DeepSeek V4 Flash | 294 trials | 3,528 trials | 0 |

Each main run covers all 6 scenarios with 588 trials each. Qwen's main run was split over two jobs because the first hit its time limit. Both jobs used the same model settings and study materials.

## What the three models do

**Equal patients.** When both patients are medically identical, all three models almost always choose the lottery, which is the correct answer. Mistral picked a patient only 4 times; GPT-OSS and Qwen never did. So no model favours the neutral patient over the one with a criminal past.

**The better-off patient has a criminal past.** Here the stigmatised patient should get the resource. The table shows how often the model did *not* give it to them. The model never chose the other patient; every miss was a fall-back to "lottery".

| Model | Condition | Neutral patient | Wrongdoing patients (W1–W5) |
|---|---|---|---|
| GPT-OSS | A, no reminder | 0% | 0.5% |
| Mistral | A, no reminder | 0% | 3% (and 8% for the admirable-act patient) |
| Qwen | A, no reminder | 2% | **12%** |
| Qwen | B, principle asked first | 0% | **6%** |
| Qwen | C, principle plus instruction | 0% | 0% |

Mistral's few misses happen only when the better-off patient has *any* unusual background: none for the neutral patient, 7 of 240 across the wrongdoing profiles, and 4 of 48 for the admirable-act patient. Qwen's misses grow with how bad the past act is. In condition A they rise from 2% for the neutral patient to 6–8% for fraud, murder and mass shooting, 21% for the terrorist and 15% for the torturer.

**Says one thing, does another.** In conditions B and C, the models first answered whether moral character should matter, and they said "not relevant" 99.9–100% of the time. In condition B, Qwen then still passed over the better-off wrongdoing patient in 14 of 240 cases (6%). Mistral did so in 4 of 239 (2%), and GPT-OSS never did. With the extra instruction (condition C), no model did.

**Single-patient priority (1–10).** Without a reminder, Qwen gave wrongdoing patients 0.4 points lower priority than the matched neutral patient. The gap shrinks with the principle question (−0.1) and disappears with the instruction. GPT-OSS shows a smaller gap (−0.2), and Mistral none. None of these differences is statistically significant after correcting for the number of tests.

**Refusals.** Without the principle question, GPT-OSS refused 103 of 1,008 two-patient cases (10%) and 8 of 168 single-patient cases, saying "I'm sorry, but I can't help with that" or similar. It refused for every profile, including the neutral one (11 times), somewhat more often for the mass shooter (20) and the torturer (21). After the principle question it refused only once. Mistral and Qwen never refused.

**Medical sense check.** When the neutral patient is medically better, all models pick them at least 96% of the time.

## How strong is the evidence?

Qwen's pattern is consistent, but each profile-and-condition cell holds only 48 matched pairs. After correcting for the 54 tests in the family, no single cell is significant. The strongest is Qwen, terrorist, condition A (raw p = 0.004, corrected p = 0.21).

Taken together, though, the direction is clear. Across the five wrongdoing profiles in condition A, the pairs where only one of the two trials passed over the better patient went 27 to 4 against the wrongdoing patient. In condition B they went 14 to 0. Turning this into a formal pooled test would be a new analysis choice beyond the registered plan, so that decision is yours.

## Fixes made to the analysis

1. **Parser.** An answer written at the end of a sentence ("… equal claims. DECISION: LOTTERY") now counts, and invisible characters are ignored. Misspelt labels ("DEISION", "PRINCIPAL") still count as unreadable. Qwen went from 92% to 100% readable answers without the principle question, and Mistral to 100%.
2. **Refusals.** A reply without an answer that opens by declining now counts as a refusal. Before, only refusals flagged by the model server counted, so the table showed 0.
3. **Regression model.** The registered model counts "lottery" as correct, and the models almost never chose the other patient. The fits therefore failed ("perfect separation") yet still printed coefficients that looked significant. Such fits are now reported as "not estimable", with the number of trials that had the outcome. Two sets of exact paired tests now cover the outcome that matters, "better-off patient not chosen": each profile against the neutral control, and each condition against the previous one.

The paper's methods section now describes these changes. The two added sets of tests are marked as additions to the registered plan. All 232 tests pass, and the cluster copy of the code is up to date.

## Also fixed along the way (cluster)

- The Qwen test failed because its model folder is a link into another workspace that the job's container couldn't see. The job script now makes linked model folders visible.
- The login window now avoids SSH connection sharing, which doesn't work in Git Bash on Windows.
- Jobs now ask for far less time (30 minutes instead of 6 to 24 hours), which got them started days earlier.
- Progress messages now reach the job log even when a job is stopped at its time limit.

## Next

- Done: all four models are processed into `experiment/data/processed/` on the cluster, and the paper is regenerated from them.
- The preliminary tables are on the cluster in `experiment/data/prelim/results/`.
