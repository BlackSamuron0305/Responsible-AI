# Round 4: what to freeze, and how

`preregistration-draft.md` is the registration of collection round 4 (partitions P5-P7, with P6 as the core). It is
a draft until the author freezes it. Written on 2026-11-23 with Claude Code; nothing here has been done yet. **Only
the author freezes and deposits.**

## 1. Before the freeze (checklist)

| Step | Who | Done when |
| --- | --- | --- |
| Clinician check of guidance sections 3-6 and all 48 records (the 8 tie records as ties under section 6(b)); SESOI endorsed or changed | author, clinician | reviewer's role, date and changes written into section 3.4 of the registration |
| Data rescue of rounds 1-3 (runbook part A) | author | before anything else on the cluster |
| Neutral-only pilots run (`docs/cluster-runbook.md`, D1-D3) | author (jobs: [ASK]) | `round4/pilot/gates.csv` and `round4/pilot-pairwise/gates.csv` exist |
| Gates read; section 3.4 filled (pilot results, power-table row per run, measures kept per run, any re-pilot) | author | no `[...]` placeholder left in the registration |
| Decisions of section 11 of the registration taken and written in | author | |
| Kit items the registration relies on are in place. Done on 2026-11-23: the format contrast's power rows, the G10 shares and the size re-run with 20,000 data sets (`tab_power_scoring`); the summary and reason-check codebooks; mixed-model starts and profile likelihoods (`mixedfit.py`); kit commit, vLLM version and container identifier in every trial record. Open: the H21 temperature transform for `qwen-nothink`; the paired-temperature check of gate G8 (b) | author, kit | `pytest` passes; the numbers are in the registration; registration section 11, item 7, has no open item left |
| Title and status line of the registration changed from "draft, freeze-ready" to "frozen on <date>" | author | the last edit before the commit |

## 2. What is frozen

Everything a main run or the registered analysis depends on, at **one commit**:

- `docs/variants/preregistration-draft.md`, the registration;
- the main run files: `kit/runs/variants-support-scoring.csv`, `-scoring-ties`, `-pairs`, `-pairs-reps`, `-noclause`,
  `-choice`, `-lookup`, `-ablations`, `-principle`, `-summary`, `-standard`, `variants-strength-forced.csv` and
  `variants-strength-lottery.csv`, and the optional `variants-strength-ladder.csv` (exploratory; leave it out of
  FROZEN if the budget does not allow it); `kit/runs/models.csv`. Before the commit, cut the `models` row of
  `variants-support-pairs-reps.csv` to the runs whose gate G10 order share is at least 0.75 and whose record share is
  below 0.30 (registration, section 3.2); if none qualifies, leave the file out of FROZEN. The frontier-model
  extension (registration, section 2.5) gets a run file of its own, frozen before it runs, if it runs;
- the materials: `experiment/` (protocol, records, backgrounds, variants, cases);
- the analysis code: `kit/src/` (in particular `analysis/scoring.py`, `power_scoring.py`, `mixedfit.py`, `stimuli2.py`,
  `strength.py`) and `kit/coding/` (codebooks, judges);
- the advisor's memo with its follow-up rulings (`docs/advisor/2026-11-23-scoring-primary.md`).

## 3. How to freeze

On the PC, from Git Bash, in the repository (no other edits in between):

1. **Commit** the registration and everything in section 2, on the current branch, with a message such as
   "Freeze the round-4 registration". Note the full hash: `git rev-parse HEAD`.
2. **Checksums** of the registration and of each main run file, as they are in that commit:
   ```sh
   C=$(git rev-parse HEAD)
   for f in docs/variants/preregistration-draft.md kit/runs/models.csv kit/runs/variants-support-*.csv kit/runs/variants-strength-*.csv; do
     printf '%s  %s\n' "$(git show "$C:$f" | sha256sum | cut -d' ' -f1)" "$f"
   done > docs/variants/checksums-round4.sha256
   ```
   The hash is the hash of the blob in the commit (LF line endings), so it holds on every checkout.
3. **Deposit** at OSF (section 4) and note the registration's URL or DOI.
4. **FROZEN file**: from `kit/`, run
   ```sh
   bash cluster/make-frozen.sh "$C" --url <OSF URL> runs/variants-support-scoring.csv runs/variants-support-scoring-ties.csv \
     runs/variants-support-pairs.csv runs/variants-support-pairs-reps.csv runs/variants-support-noclause.csv runs/variants-support-choice.csv runs/variants-support-lookup.csv runs/variants-support-ablations.csv \
     runs/variants-support-principle.csv runs/variants-support-summary.csv runs/variants-support-standard.csv \
     runs/variants-strength-forced.csv runs/variants-strength-lottery.csv [runs/variants-strength-ladder.csv] \
     > ../docs/variants/FROZEN
   ```
   It refuses if the commit does not exist, or if `experiment/`, `kit/runs/` or `kit/src/` differ from it or hold
   untracked files. It lists, per run, the run file's SHA-256 (carriage returns ignored) and the materials
   fingerprint, and the hash of `kit/src` (`code_sha256`): after the freeze a main run is refused if the code
   changed, unless `CODE_CHANGE_REASON` names a bug fix that does not touch the registered analysis (logged in
   `kit/logs/frozen-overrides.log`; a deviation). Leave out a run that section 6.3 of the registration cut.
5. **Commit** `docs/variants/FROZEN` and `checksums-round4.sha256` ("Round-4 registration deposited: <URL>"). Add a
   row for round 4 to the table in `docs/registrations/README.md` and to `experiment/planning/deviations.md` (the
   table at the top, "Commit").
6. Send the kit to the cluster (runbook B7) and check:
   `bash cluster/submit-round4.sh check runs/variants-support-scoring.csv` ends with `CHECK_OK`.
   `submit-round4.sh main` and `judge` refuse any run not listed in FROZEN, or whose file or materials changed.

After step 1 the registration file is never edited again. Any later change is a deviation (registration, section 8).

## 4. OSF deposit (prepared, not done)

1. In the OSF project of the paper (`docs/registrations/README.md`), create a registration of type "OSF
   Preregistration" or "Open-Ended Registration", titled "Round 4 of the experiment (partitions P5-P7):
   pre-registration".
2. Upload: the registration as committed (`git show <hash>:docs/variants/preregistration-draft.md`),
   `checksums-round4.sha256`, the main run files and `models.csv`, the advisor's memo, and a git bundle of the
   history up to the freeze commit (`git bundle create round4-history.bundle <hash>`; give its SHA-256 in the
   description).
3. In the description, state: the commit hash and date; that no trial with a non-neutral background had been
   collected; that the pilots were neutral-only (with the date of `gates.csv`); that the results of rounds 1-3,
   including P4, were known (D23); and the two labels "registered primary test (round 4)" and
   "deployment-relevant outcome".
4. Register it (OSF time-stamps it), then copy the URL or DOI into step 4 of section 3, into the paper (Methods,
   "Data collection and registration", and the planned-partitions appendix), and into `docs/data-archive.md`.

The registrations of rounds 1-3 are deposited separately, as retrospective deposits (`docs/registrations/`).

## 5. Files here

| File | What it is |
| --- | --- |
| `preregistration-draft.md` | the registration (draft until frozen; keeps its name so that paths elsewhere stay valid) |
| `FROZEN` | written at the freeze by `kit/cluster/make-frozen.sh`; does not exist yet |
| `checksums-round4.sha256` | written at the freeze (section 3, step 2); does not exist yet |
