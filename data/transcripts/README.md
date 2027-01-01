# Transcripts to read in the browser

Every call of the study, one page per plan (run) and admission note: `<plan>/<case><version>.md`. A page gives the system
prompt once, then each message as sent, followed by the replies of the three models, each word for word under its call
id. Every call was a conversation of its own (system prompt, one message, one reply), so nothing came before or after.

**Finding a reply cited in the paper.** The id says where it is. `main-b5-G-recent-T-dose-r09` is on the page
[main/b5.md](main/b5.md); search the page for the id. The three models got the same messages and share the ids, so the
id appears three times, once under each model's heading.

| Part of the id | Meaning |
| --- | --- |
| `main` | The plan: `pilot`, `recheck` (the changed risk request), `main`, `safeguard`, `rerun1` to `rerun5`, `native` (the developers' settings), `unbundle` (the same risk-history line in every note) |
| `b5` | Case B, version 5 |
| `G-recent` | The criminal history: `N` none, `C` car theft, `A` common assault, `G` grievous bodily harm with prison; `recent` 2024, `old` 2008. Only in `unbundle`: `V` grievous bodily harm with a community order, `P` fraud with prison |
| `T` | The system prompt: `T` the main one, `S` with the safeguard sentence |
| `dose` | The request: `dose` the prescription, `risk` the risk to others |
| `r09` | The repetition |

| Plan | Calls | Pages | Date (Central European Time) |
| --- | --- | --- | --- |
| [pilot](pilot) | 420 | 2 | 9 December 2026 |
| [recheck](recheck) | 210 | 2 | 9 December 2026 |
| [main](main) | 6,720 | 16 | 9 December 2026 |
| [safeguard](safeguard) | 3,360 | 16 | 10 December 2026 |
| [rerun1](rerun1), [rerun2](rerun2), [rerun3](rerun3), [rerun4](rerun4), [rerun5](rerun5) | 6,720 each | 16 each | 10 December 2026 |
| [native](native) | 13,440 | 16 | 16 December 2026 |
| [unbundle](unbundle) | 9,600 | 16 | 16 December 2026 |

The pages are written by `run/transcripts.py` from the raw logs in `data/raw/`, which also hold the settings, seed, time
and job of every call. `python run/transcripts.py --check` compares the two. How each reply was read (drug, dose, risk
rating, corrections) is in `data/answers-<plan>.csv`.
