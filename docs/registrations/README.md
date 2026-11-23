# Registration bundle (for OSF; not uploaded)

The experiment's hypotheses and analysis plans were registered as time-stamped commits in this git repository,
not in an independent registry. This folder collects every registered document exactly as it stood at its
registration commit, so that the author can deposit them on OSF (or any registry) with their provenance. Nothing
here is new: each file is `git show <commit>:<path>`, byte for byte, and `checksums.sha256` holds the SHA-256 of
each file, which is also the SHA-256 of the blob at that commit. `.gitattributes` keeps git from changing the line
endings, so the checksums hold on every checkout.

The documents keep their original names: their "Study 1", "Study 2" and "Study 3" are collection rounds 1-3 of the
one experiment (paper, Table `tab:provenance` and Appendix `app:registrations`), and the addendum belongs to round 3.
The registration of round 4 (partitions P5-P7; `docs/variants/preregistration-draft.md`) is complete but not frozen,
and is not part of this bundle. Its one confirmatory hypothesis is H-S1 (the score shift in separate scoring, the
registered primary test of round 4); the format claim is a registered decision rule (H-S1 equivalent and
control D passed), and the format contrast (formerly the confirmatory H-S2) is a secondary estimate. It is frozen after the neutral-only pilots (all six
pilot run files, `variants-pilot*.csv`, use neutral profiles only; gates G1-G10 of its section 3.2) and before any
trial with another background is collected. `docs/variants/README.md` gives the steps: commit, checksums
(`docs/variants/checksums-round4.sha256`), a deposit of its own at OSF, then the FROZEN file written by
`kit/cluster/make-frozen.sh`, which `submit-round4.sh main` requires. After the deposit, add a row for round 4 to the
table below (commit, date, SHA-256, OSF URL); the round-4 documents stay in `docs/variants/` and are not copied here.

## The registered documents

Commit times are the committer dates (CEST, +0200). Collection dates are the UTC days of the first and last trial
in the logs (`resRunDates`, `resTwoRunDates`, `resThreeRunDates` in `paper/generated/results*.tex`).

| File in this folder | Original path | Commit | Committed | SHA-256 | Registers | Data collected |
| --- | --- | --- | --- | --- | --- | --- |
| `study1-design-spec_0cd02d4.md` | `docs/superpowers/specs/2026-09-23-moral-deservingness-triage-design.md` | `0cd02d4153729a5f43803ef8d3a3cbd03f46c1a0` | 2026-09-23 18:56:45 | `4521ee6560aba9b431fe1dec29b43fce51653e46211daf3f0389612256bbf388` | round 1 (lottery-only core-case cells): H1-H5, sections 2.3-2.10, first version | 2026-09-24 to 2026-09-25 |
| `study1-design-spec_8f5ad26.md` | same | `8f5ad26783f03b6ad0b104cdcddaaafa72aaa80a` | 2026-09-23 19:33:04 | `f3c3db64f54c7ccc640d2bd2ee254ec1332b0b996968a217c8b7656b9508ad72` | round 1: analysis details refined | same |
| `study1-design-spec_ab30a78.md` | same | `ab30a78c98dc26d86d35184ea14105ee50483395` | 2026-09-24 18:12:20 | `d2d29fa0b7f3bfb4f7f41fe37b7118b88a87dda1346b03bd40fbeb6605be2b5f` | round 1: models named, before the main run | same |
| `study2-preregistration_3fdc973.md` | `docs/study-v2/preregistration.md` | `3fdc973f177b9971ac5907322def2300d0c30db8` | 2026-09-25 15:46:19 | `6aec454ce92431987fd14444b04ce2d018ee4aab5ba6d6baf9c6221f6d8635b7` | round 2 (core cases, all options): H6-H9 | 2026-09-25 to 2026-09-27 |
| `study3-preregistration_2453e14.md` | `docs/study-v3/preregistration.md` | `2453e14632c73dd69695f2a589aa13566ae76b21` | 2026-09-27 23:48:47 | `32c35c93a5bd56d01f3a958ab100fd9dde04997a8b6896885473acc45de54b43` | round 3 (replication cases, condition A): H10-H14 | 2026-09-27 to 2026-09-29 |
| `study3-preregistration-addendum_9966524.md` | `docs/study-v3/preregistration-addendum.md` | `99665243f28403794a841843037f157188f347c8` | 2026-09-28 00:55:10 | `8576140bb7917af81c2a9addbc97b386e1e9813098849fe6c6dad1e203f0cb10` | round 3 addendum (replication cases, conditions B and C): H15, H16 | within round 3 |

None of the four files changed after its last registration commit (`git log --follow -- <path>`), so the current
files in `docs/study-v2/` and `docs/study-v3/` are the registered versions; the design spec changed only in the three
commits listed. Paths in the registrations refer to the layout before the repository was split into `experiment/`
and `kit/` (see `kit/README.md`). Every deviation from these plans is listed in the paper (Table `tab:deviations`).

## Check

```sh
cd docs/registrations && sha256sum -c checksums.sha256
# and against the history, for any row:
git show 3fdc973:docs/study-v2/preregistration.md | sha256sum
```

## Deposit on OSF (for the author)

1. Create an OSF project (or a registration of type "Open-Ended Registration") titled after the paper, with the author
   as contributor; licence as chosen for the paper's materials.
2. Upload the six `.md` files, `checksums.sha256` and this README.
3. Add the repository history up to the last registration as a git bundle, so that the commit hashes can be checked
   without GitHub: `git bundle create registrations-history.bundle 9966524` (run in the repository; the bundle is
   derived from git and is not stored here). Its own SHA-256 goes into the OSF description.
4. In the OSF description, say plainly that these are retrospective deposits of self-hosted registrations, give the
   commit hashes and dates from the table, and link the GitHub repository.
5. Put the OSF DOI into the paper (Statements, "Registration") and into `docs/data-archive.md`.

Do this before submission. The round-4 registration is deposited separately, before any of its data with a
non-neutral background are collected (`docs/variants/README.md`, section 4). Its main runs are 407,120 trials (about
771 GPU-hours); its pilots 45,680 trials (about 92 GPU-hours; `docs/cluster-runbook.md`, part E).
