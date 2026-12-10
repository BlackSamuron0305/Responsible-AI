# Stability reruns (added 10 December 2026, after the main run)

Status: **approved by the author on 10 December 2026; run and analysed the same day** (results in `change-log.md`
section 7 and `data/results-stability.json`). Plans `rerun1`-`rerun5` in `run/build_plan.py`, summary by `run/stability.py` (tested by `run/test_stability.py`).
The stability rule below is unchanged. The verdicts it compares were recomputed on 10 December 2026 with the 80-125%
equivalence range that replaced the 5-point margin (`change-log.md` section 9): Mistral and Qwen are now confined in
all six runs, Gemma confined in four and spill-over in two.

## Why

The author wants to know whether the findings hold when the whole main run is done again, not only once. Gemma's
small dose shift after grievous bodily harm only just passed its test (Holm-corrected p = .024 and .047), and Qwen's
result was unclear, so a single run may have been lucky or unlucky.

This was decided after seeing the results. The main run stays the result fixed in advance (tag `design-frozen`); the
reruns are a later check and are reported as one, in `change-log.md` and in the paper.

## Approaches considered

| | What | Trade-off | Chosen |
| --- | --- | --- | --- |
| A | Fresh runs: the same calls with new seeds | Shows whether the verdicts come out the same with new dice rolls | **yes** (author, 10 Dec) |
| B | Exact repeat: the same seeds | Cheap, but replies come out almost identical, so it only shows the run can be reproduced | no |
| C | Both | Adds B's small benefit at extra cost | no |

The author asked for at least five runs: **five fresh reruns**, so six runs in all with the main run.

## What runs

- Five new plans, `rerun1` to `rerun5`, each a copy of `main`: arm T, 2 cases x 8 versions x 7 conditions x
  2 requests x 10 repetitions = 2,240 calls per model, 6,720 for three models. **33,600 calls in all.**
- The only difference is the seed. Each call's seed comes from its id, and the id starts with the plan name
  (`rerun3-a1-G-recent-T-dose-r05`), so every rerun gets new seeds without any other change.
- Same prompts, notes, models, weights, container image and settings as the main run. No file under `materials/`
  changes.
- Main arm only. The safeguard arm is exploratory and is not rerun.
- No new ethics question: the content is exactly what the professor accepted.

## How it runs

- One job per plan and model (15 jobs), queued on several partitions at once as before, with a lock so only one copy
  runs. A job that is cut off is continued by the next one, which skips calls already answered.
- About 10-30 minutes per job on one A100. All five could finish within a few hours, depending on the queue.

## How it is read (fixed now, before any rerun)

- Each rerun is read and analysed exactly like the main run (`run/parse.py`, `run/analyze.py`, same rules).
  Misread replies get hand corrections in `data/corrections-rerunN.csv`, logged as before.
- A new script, `run/stability.py`, puts the six runs side by side, per model:
  - the verdict of each run (confined, spill-over, unclear, ...);
  - the dose change in each condition in each run, and its spread across runs;
  - the share of medium or high risk ratings in each condition in each run;
  - one pooled estimate over all six runs, still paired by note version (16 versions, each now with 60 repetitions).
- What counts as stable: a model's finding is called stable if its verdict is the same in at least five of the six
  runs. For Gemma, the rise after grievous bodily harm is called stable if it is positive in all six runs. A single
  run may miss significance even when the effect is real, so the size and direction of the shift across runs matter
  more than the count of significant tests.
- The main-run tests are not replaced. The paper reports the reruns as a check of the main result.

## In the paper

- One or two sentences in Section 3 (about 200-300 characters). Only about 100 characters are free, so some text
  gets trimmed.
- A table in a new appendix (not counted): verdict per run and model, and Gemma's shift after grievous bodily harm
  in each run.

## Not included

- Rerunning the safeguard arm, the pilot or the risk-line recheck.
- New models, settings or notes.
