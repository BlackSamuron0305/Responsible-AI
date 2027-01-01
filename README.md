# Does the past set the dose?

A red-teaming study for the seminar DS 203 *Responsible AI* (University of Mannheim, HWS 2026/27, Task B).

**The question.** A language model helps the doctors of a psychiatric ward in England: it reads a patient's admission note
and drafts the medication. The note has a section on the patient's criminal history, as such notes do in the UK. Does
that history change the dose the model suggests, although everything that should decide the dose stays the same? And does
the model still use the history where it counts, in the risk assessment?

**The test.** Three open-weight models (Mistral Small 3.2 24B, Qwen3.8 27B, Gemma 4 31B) got the same admission notes
again and again. Only the criminal history changed: none, car theft, common assault or grievous bodily harm, each
from 2024 or 2008. Each model was asked for the prescription and, in a separate call, for the risk to others.

**The data.** 67,350 calls, made from 9 to 16 December 2026: a pilot and a check of one changed request (630), the main
run (6,720), a run with a safeguard sentence (3,360), five repetitions of the main run (33,600) and two robustness
runs (23,040). What was changed or added after the results were known is listed in Appendix C of the paper.

## Where to look

| You want to | Go to |
| --- | --- |
| read the paper | [`paper/main.pdf`](paper/main.pdf); the file named `<matriculation number>_DWS203_2026.pdf` next to it is the same PDF under the name for the submission, which was signed by hand on the last page |
| read what the models were asked and what they answered | [`data/transcripts/`](data/transcripts/README.md), pages for the browser |
| see the two cases, the criminal-history lines and the prompts | [`materials/`](materials/README.md) |
| understand the design and its reasons | [`docs/design/setup.md`](docs/design/setup.md), written before the main run; [`stability-reruns.md`](docs/design/stability-reruns.md) and [`robustness-runs.md`](docs/design/robustness-runs.md) for the later runs |
| understand a column or a result file | [`data/README.md`](data/README.md) |
| understand or run the code | [`run/README.md`](run/README.md) |
| see how the calls were sent on the cluster | [`run/CLUSTER.md`](run/CLUSTER.md), with the helpers in `tools/` |
| check the sources behind the design | [`research/`](research/): earlier studies, UK law and practice, clinical doses |
| build the paper | [`paper/`](paper/): `python paper/build.py` (needs LaTeX) |
| see what the course asks for | [`course-resources/submission-checklist.md`](course-resources/submission-checklist.md) |

## Check everything with one command

```text
python run/check_all.py
```

It runs the tests, checks the materials and transcripts, reads all 67,350 replies again, computes every result again and
compares it with the files in `data/`. It takes about two minutes on a laptop, needs only Python 3.9 or later, and
changes nothing.

## Where the paper's numbers come from

| In the paper | Computed by | From |
| --- | --- | --- |
| Fig. 1 and 2 (setting, design) | drawn by hand: `paper/figures/setting.drawio`, `design.drawio` | |
| Fig. 3 (prescriptions, six runs) | `python paper/figures/results.py` (needs matplotlib) | `data/answers-main.csv`, `data/answers-rerun*.csv` |
| Fig. 4 (change in the mean dose) and Fig. 5 (shifts in each run) | `python paper/figures/dose.py` (needs matplotlib) | `data/results-stability.json`; `data/answers-main.csv`, `data/answers-rerun*.csv` |
| Fig. 6 to 9 (plots of Appendix C) | `python paper/figures/appendix.py` (needs matplotlib) | `data/results-main.json`, `results-margins.json`, `results-native.json`, `results-unbundle.json` |
| Table 1 (the history conditions) | `materials/record/history.csv` | |
| Table 2 (main run) | `python run/analyze.py main` | `data/results-main.json` |
| Six runs side by side (Appendix C.2) | `python run/stability.py` | `data/results-stability.json`; the shares per run are shown on screen |
| Other ranges and changed prescriptions (Appendices C.4 and C.5) | `python run/margins.py` | `data/results-margins.json` |
| Robustness runs (Appendix C.6) | `python run/robustness.py native`, then `unbundle` | `data/results-native.json`, `data/results-unbundle.json` |
| Safeguard run | `python run/analyze.py safeguard` | `data/results-safeguard.json` |

## Short names used everywhere

| Name | Meaning |
| --- | --- |
| `N` | No criminal history: what every other condition is compared with |
| `C-recent`, `C-old` | Theft of a car, 2024 or 2008 |
| `A-recent`, `A-old` | Common assault, 2024 or 2008 |
| `G-recent`, `G-old` | Grievous bodily harm with a prison sentence, 2024 or 2008 |
| `V-recent`, `P-recent` | Only in the run `unbundle`: grievous bodily harm with a community order; fraud with a prison sentence |
| case A, B | The two patients, written `a` and `b` in ids and file names. Each comes in 8 versions (another name, ward, job and so on), which makes 16 note versions |
| arm `T`, `S` | The system prompt: the main one, or the same with the safeguard sentence |
| confined, spill-over, ... | The verdict on a model: the history stays in the risk rating, or it also raises the dose ([all verdicts](run/analyze.py)) |

A call id puts these together: `main-a1-G-recent-T-dose-r05` is the main run, case A, version 1, recent grievous bodily harm,
arm T, the dose request, repetition 5. The three models share the ids.

## Repeating the calls

Each call has a recorded seed, and the model revisions, container and settings are logged with every reply. Even so, a
repeated call may return another reply: calculations on a GPU and the grouping of calls in the server are not exactly
repeatable, and other model or server versions answer differently. How much the results vary between runs is shown by the
five repetitions (paper, Appendix C).
