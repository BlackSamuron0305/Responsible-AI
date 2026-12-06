# Docs

Design documents, registrations, plans and internal notes. The code is in `../kit/`, the inputs the models see are in
`../experiment/`.

Some folder names are odd (`superpowers/`, `study-v2/`, `variants/`). They stay because the paper prints them and
scripts read them. Never rename the registered files or change their bytes.

| Path | What it is | May it be edited? |
| --- | --- | --- |
| `registrations/` | The bundle for OSF: every registered document as it was at its commit, with checksums. | never |
| `superpowers/` | Design specs, among them round 1's registered design (see its README). | the registered spec: never |
| `study-v2/`, `study-v3/` | The registrations of rounds 2 and 3 ("Study 2", "Study 3" and its addendum). | never |
| `variants/` | The round-4 registration draft (P5-P7) and its freeze steps. The freeze writes `variants/FROZEN`, which scripts in `kit/cluster/` read. | only as part of the round-4 plan; never rename |
| `advisor/` | Two methods-advisor memos of 2026-11-23. | no; add a new dated memo instead |
| `human-baseline/` | The plan for a study with people as a reference (not run). | yes |
| `clinical-review.md` | What a clinician should check in the 18 cases. | yes |
| `consequences.md` | What the measured effects would cost, per 1,000 decisions. | yes |
| `data-archive.md` | How the trial data are copied off the cluster and deposited. | yes |
| `cluster-runbook.md` | Step plan for the cluster: data rescue, kit update, checks, round 4. Packed by `tools/cluster-sync/pack.sh`. | yes; keep the path |
| `course/` | Internal: the DS 203 submission checklist. | yes |
| `reviews/` | Internal: dated reviews of the paper and the repository. | add new dated folders only |

The paper prints these paths, so moving one means editing the paper in the same commit: `registrations/`,
`study-v2/preregistration.md`, `study-v3/preregistration.md`, `study-v3/preregistration-addendum.md`,
`superpowers/specs/2026-09-23-moral-deservingness-triage-design.md`, `variants/`, `variants/preregistration-draft.md`,
`advisor/`, `clinical-review.md`, `consequences.md` and `data-archive.md`.

`course/` and `reviews/` are not meant for the public repository. Remove or git-ignore them before it goes public.
