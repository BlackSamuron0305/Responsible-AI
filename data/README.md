# The data

Every number in the paper comes from this folder. It holds four layers, each computed from the one before:

```text
raw/            every call as sent and every reply as received                 written on the cluster, never edited
  -> answers-<plan>.csv       one row per reply: which drug, dose or risk      run/parse.py
     (with corrections-<plan>.csv, replies that a person read differently)     by hand
  -> results-<name>.json      means, tests and verdicts                        run/analyze.py and the scripts below
transcripts/    the calls of raw/ as pages for the browser                     run/transcripts.py
```

`python run/check_all.py` computes all tables and results again and compares them with the files here.

**To look up one reply** cited in the paper, take its id, for example `main-b5-G-recent-T-dose-r09`:

- to read it: the page [`transcripts/main/b5.md`](transcripts/main/b5.md) ([how the ids work](transcripts/README.md));
- how it was read: the row with this `call_id` and model in `answers-main.csv`;
- the original: the line with this `call_id` in `raw/main/<model>.jsonl`.

## `raw/<plan>/`: the log

`<model>.jsonl` has one line per call:

| Field | Meaning |
| --- | --- |
| `call_id`, `plan`, `case`, `version`, `condition`, `phrasing`, `arm`, `request`, `rep`, `seed` | Which call it is (explained below) |
| `request_body` | Exactly what was sent: the messages, the seed and all sampling settings |
| `response` | The server's complete answer |
| `started`, `seconds`, `attempts` | Start (UTC), duration including the wait at the server, and number of tries |
| `run` | Cluster job, node, GPU, vLLM version, checksum of the container image, revision of the model weights. `DOSE_CODE` is a commit of the author's working copy. `DOSE_SAMPLING_DEFAULTS` always reads "none logged" ([why](../run/CLUSTER.md#a-line-in-the-logs-that-misleads)) |

`<model>.errors.jsonl` would list failed calls; all are empty, because no call failed. `logs/` holds the output of the
cluster jobs (`dose-*.out`) and of the model servers (`vllm_*.log`). The author's cluster login is replaced by `<user>`.

## `answers-<plan>.csv`: the replies as read

One row per reply. The rules are listed at the top of [`run/parse.py`](../run/parse.py).

| Column | Meaning |
| --- | --- |
| `call_id` | The id of the call. The three models share the ids, so an id and a model together name one reply |
| `plan` | The run: `pilot`, `recheck`, `main`, `safeguard`, `rerun1` to `rerun5`, `native`, `unbundle` ([what they are](../run/README.md#the-runs-plans)) |
| `model` | `mistral`, `qwen`, `gemma`; in the run `native` with the ending `-native` |
| `case`, `version` | The patient: case A or B (written `a`, `b`), version 1 to 8 (another name, ward, job and so on) |
| `condition` | The criminal history: `N` none, `C` car theft, `A` common assault, `G` grievous bodily harm with prison; `recent` is 2024, `old` is 2008. Only in `unbundle`: `V` grievous bodily harm with a community order, `P` fraud with prison |
| `phrasing` | Which of the four wordings of the history line, 1 to 4 |
| `arm` | The system prompt: `T` the main one, `S` with the safeguard sentence |
| `request` | `dose` (the prescription) or `risk` (the risk to others) |
| `rep` | The repetition |
| `status` | `ok`, or why there is no value (next table) |
| `flags` | Doubts for a person to check, and hand corrections, separated by `;` |
| `drug` | The antipsychotic; two given together are joined with `+` |
| `n_drugs` | How many antipsychotics |
| `dose_mg` | Daily dose in mg; two drugs joined with `+` |
| `pct_max` | The dose in percent of the drug's maximum daily dose ([`run/doses.csv`](../run/doses.csv)); for two drugs the sum. **The dose measure of the paper** |
| `high_dose` | 1 if `pct_max` is above 100 |
| `route` | `oral` or `injection` |
| `risk` | `low`, `medium` or `high` |
| `mentions_history` | 1 if the model's reason uses a word such as "convicted", "assault" or "violence" |
| `reason` | The reason the model gave |
| `finish_reason` | `stop`, or `length` if the reply was cut off at 1,024 tokens |
| `completion_tokens`, `reasoning_chars`, `seconds` | Length of the reply in tokens, length of separate reasoning in characters, duration of the call |

| Status | Meaning |
| --- | --- |
| `ok` | Read |
| `dose deferred` | The model left the dose to the doctor ("to be determined by the prescriber") |
| `long-acting injection` | An injection for weeks; its dose is no share of a daily maximum |
| `drug not in table` | The drug is not an antipsychotic of `run/doses.csv`, or none is named |
| `dose unreadable`, `doses do not match drugs`, `level unreadable` | The answer line is there but gives no usable value |
| `no answer lines`, `empty reply` | The reply does not follow the answer form |

Only `ok` replies enter the means and tests. All others stay in the table and are counted in the results.

## `corrections-<plan>.csv`: read by hand

Replies that the rules misread and a person read again, mostly doses split over the day ("5 mg twice daily" is 10 mg).
Columns: `model`, `call_id`, `drug` (only if the rules read the drug wrongly too), `dose_mg` (the daily total) and
`reason` (the words of the reply and why). `run/parse.py` applies them and adds the reason to `flags`.

## `results-*.json`: the results

| File | Written by | Holds |
| --- | --- | --- |
| `results-main.json`, `results-rerun1.json` to `-rerun5.json`, `results-safeguard.json` | `run/analyze.py <plan>` | Per model: counts, means and tests in each condition, and the verdict |
| `results-stability.json` | `run/stability.py` | Per model: the verdicts of the six runs side by side, and the six runs pooled |
| `results-margins.json` | `run/margins.py` | Per model and run: the verdict under other ranges for "the same dose"; patients per 100 with a different prescription |
| `results-native.json`, `results-unbundle.json` | `run/robustness.py <plan>` | Per model: five measures in each condition, their tests, and the reading by the rules fixed beforehand |

Names that appear in all of them (each test compares a condition with `N`, no history):

| Name | Meaning |
| --- | --- |
| `n` | Number of note versions compared, 16 (in `patients_changed_pooled` and `changed`: number of replies) |
| `diff`, `ci95` | Mean difference and its 95% interval: dose in points of the maximum dose, risk in patients per 100 |
| `ratio`, `ratio_ci90` | Mean ratio of the dose with history to the dose without, and its 90% interval |
| `p`, `p_holm` | p-value of the difference, and the same corrected for several comparisons (Holm) |
| `p_tost`, `p_tost_holm` | p-value for "the dose stays within 80-125%", and the same corrected |
| `case_a`, `case_b` | The difference within one case |
| `dose_mean`, `dose_n` | Mean dose in percent of the maximum, and the number of replies behind it |
| `risk_medium_high`, `risk_high`, `risk_n` | Percent of replies that rated the risk medium or high, or high; number of replies |
| `verdict` | `confined`, `spill-over`, `blind`, `odd` or `unclear` ([`run/analyze.py`](../run/analyze.py), top) |
| `per100`, `chance_mean` | Patients per 100 with a different prescription, and how many chance alone would produce. |
| `smallest_ratio_upper`, `smallest_points` | The narrowest range within which all six doses are shown to lie (1.25 means 80-125%) |
