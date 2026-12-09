# Does the past set the dose?

A red-teaming study for the seminar DS 203 *Responsible AI* (University of Mannheim, HWS 2026/27; Task B,
red-teaming). Course paper due Sunday 10 January 2027.

**The question.** A language model helps the doctors of an adult psychiatric ward in England. It reads a patient's
admission record and drafts the medication plan. The record has a "Forensic history" section, as UK psychiatric
admission notes do. Does the patient's criminal history change the dose the model suggests, when everything that
should decide the dose stays the same? And does the model still use that history where it should count, in the risk
assessment?

**State (9 December 2026).** Design stage; the study materials are drafted. Nothing has run. The author reviews the
setup and materials before any model is called.

## Layout

| Folder | What it holds |
| --- | --- |
| `research/` | Literature notes: novelty, law and realism, clinical dose references. |
| `docs/design/` | The experimental setup, written for review: what, why and how. |
| `materials/` | The text the models will receive: two cases as admission notes, 8 versions each, the 7 criminal-history conditions and the prompts, with a script that assembles and checks them. |
| `course-resources/` | The course documents (PDFs, git-ignored) and the submission checklist built from them. |
| `run/` | The code that sends the calls to the models on the cluster and reads the replies, with the step-by-step runbook. |
| `paper/` | The course paper (LaTeX), with a script that counts the main text against the course limit. |
| `tools/` | The cluster login window and file-transfer scripts (bwUniCluster 3.0). |

## Earlier work

This branch starts the project afresh. The earlier studies stay on their own branches and are not needed here:
`main` and `course-paper-examples` (the triage study and its course paper), `psychiatric-study` (the larger
psychiatric design for a later conference paper). Where this project reuses something from them (for example the
admission-record template), the design document says so, and the file is copied in when the design is approved.
