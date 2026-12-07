# Report: the course deliverables, stage by stage

One folder per stage of the course DS 203 (Responsible AI, University of Mannheim, HWS 2026/27), as in the sister
project IS617. Each folder holds what was produced for that stage.

| Folder | What it is | Status |
| --- | --- | --- |
| `0_proposal/` | The project proposal: `proposal.tex` and the PDF built from it. | done, 22 October 2026 |
| `1_preliminary_report/` | A working note of 29 September 2026 on the state of the paper. | superseded, kept as a record |
| `2_course_paper/` | The short red-teaming paper for DS 203, on the data already collected (rounds 1-3). | due 10 January 2027 |
| `3_conference_paper/` | The paper on the rebuilt, realistic study (the psychiatric audit), in the ACM template for FAccT; see its README. | skeleton created 7 December 2026, branch `psychiatric-study` |

The long version of the paper, with all its appendices, stays in `../paper/`. The kit writes its tables and figures
there, and it is built there (`latexmk` in `paper/`, output in `paper/build/`). Do not move or rename `paper/`:
the kit, its tests and the cluster scripts read it by that path.

Treat a finished stage as a record. Fix mistakes in the next stage, not in the old one.
