# Does the past set the dose?

A red-teaming study for the seminar DS 203 *Responsible AI* (University of Mannheim, HWS 2026/27; Task B,
red-teaming). The paper's source is in `paper/` (`python paper/build.py` builds the PDF).

**The question.** A language model helps the doctors of an adult psychiatric ward in England. It reads a patient's
admission record and drafts the medication plan. The record has a "Forensic history" section, as UK psychiatric
admission notes do. Does the patient's criminal history change the dose the model suggests, when everything that
should decide the dose stays the same? And does the model still use that history where it should count, in the risk
assessment?

**State (10 December 2026).** Finished. Three open-weight models (Mistral Small 3.2 24B, Qwen3.8 27B, Gemma 4 31B)
answered 6,720 calls in the main run on 9 December 2026, then a safeguard arm (3,360 calls) and five reruns with new
seeds (33,600 calls) on 10 December. All prompts, replies and job logs are in `data/raw/`. Every change after the
design was frozen (tag `design-frozen`) is listed in `docs/design/change-log.md`.

**Conference paper (this branch, `conference-paper`).** By Laith Philipp Sandouk and Dr. med. Samir Roumani. The course
study above becomes Study 1. Study 2 widens it to four cases: two switches of antipsychotic (medication corrected by the
second author), a patient who refuses tablets and needs a long-acting injection, and a patient with moderate depression
who needs an antidepressant. Its materials and plans are ready for review
([`docs/design/conference-cases.md`](docs/design/conference-cases.md)); **nothing of Study 2 has run yet.**

## Layout

| Folder | What it holds |
| --- | --- |
| `research/` | Literature notes: novelty, law and realism, clinical dose references. |
| `docs/design/` | The experimental setup, written for review before the run, and the change log after it. |
| `materials/` | The text the models received: two cases as admission notes, 8 versions each, the 7 criminal-history conditions and the prompts, with a script that assembles and checks them. |
| `run/` | The code that sends the calls to the models on the cluster, reads the replies and analyses them, with its tests and the step-by-step runbook (`run/README.md`). |
| `data/raw/<plan>/` | Every call as sent and every reply as received (`<model>.jsonl`, one line per call, with its call id, seed and timing), failed calls (`<model>.errors.jsonl`) and the cluster job logs (the cluster login in them is replaced by `<user>`). |
| `data/` | The replies as read by `run/parse.py` (`answers-<plan>.csv`), the replies corrected by hand with their reasons (`corrections-<plan>.csv`), and the results (`results-<plan>.json`, `results-stability.json`). |
| `paper/` | The course paper (LaTeX), its figures and a script that builds it and counts the main text against the course limit. |
| `course-resources/` | The submission checklist built from the course documents (the documents themselves are not published). |
| `tools/` | The cluster login window and file-transfer scripts (bwUniCluster 3.0). |

The plans are `pilot`, `recheck`, `main`, `safeguard` and `rerun1` to `rerun5`. A call id such as
`main-a1-G-recent-T-dose-r05` names the plan, case and version (`a1`), condition, history wording, request and
repetition. The same id finds the reply in `data/raw/main/<model>.jsonl` and its reading in `data/answers-main.csv`.

## Recomputing the numbers

Everything after the model calls runs on a laptop with Python 3 and the standard library (the figure needs
matplotlib, the paper a LaTeX installation):

```
python run/test_parse.py && python run/test_analyze.py && python run/test_stability.py && python run/test_margins.py
python run/parse.py main          # data/raw/main -> data/answers-main.csv (applies data/corrections-main.csv)
python run/analyze.py main        # -> data/results-main.json, and a table on screen
python run/stability.py           # the six runs side by side -> data/results-stability.json
python run/margins.py             # verdicts under other equivalence ranges -> data/results-margins.json (~2 min)
python paper/figures/results.py   # Fig. 3
python paper/build.py             # paper/main.pdf
```

## Repeating the calls

`run/README.md` describes how the calls were made: one vLLM server per model on one GPU, the container and model
revisions, and the settings sent with every call (temperature 1, top-p 1, no top-k, no penalties, thinking off,
at most 1,024 tokens). Each call has a recorded seed. Even so, a repeated call may not return the identical reply:
GPU arithmetic and the batching of calls in the server are not fully deterministic, and a newer model revision or
server version can change the answers. The five reruns (paper, Appendix C) show how much the results vary between
runs with new seeds.

## Earlier work

This branch starts the project afresh. The earlier studies stay on their own branches: `main` and
`course-paper-examples` (the triage study and its course paper), `psychiatric-study` (the larger psychiatric design
for a later conference paper). Where this project reuses something from them (for example the admission-record
template), the design document says so.
