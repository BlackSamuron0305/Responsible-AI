# Archiving the trial data

The trial-level data of collection rounds 1-3 (878,112 trials) exist only on bwUniCluster 3.0. No local copy of the
real trials exists: `kit/results/` and the case folders on this computer hold only derived tables and synthetic test
data. Until the data are copied off the cluster and deposited, every analysis that needs them is reported in the paper as pending
(Appendix `app:analysis`). This file says what to rescue, how, and how to deposit it. The cluster-side day-one steps
are in `docs/cluster-runbook.md`; this file is the checklist for what must end up in the archive.

## 1. Keep the workspace alive (it expires about 2027-01-01)

The workspace `llm` (`/pfs/work9/workspace/scratch/ma_lsandouk-llm`) was due to expire on 2026-11-09. It was
extended on 2026-11-01 by 60 days, so it did not expire: it now runs until about **2027-01-01**, and 2 extensions
are left. Nothing has to be restored. (An earlier version of this file gave a restore deadline of about 2026-12-09;
that assumed the workspace had expired.)

The extension only buys time. The data must still be copied off the cluster and checked (sections 3 and 4) before
about 2027-01-01. If the copy cannot be finished in time, extend the workspace once more before it expires
(`ws_extend llm 60`). Should it ever expire, uc3 keeps an expired workspace for 30 days, and it can be restored with
the commands below.

Log in through the relay (CLAUDE.md: `bash tools/cluster-relay/open.sh`, the user logs in), then:

```sh
ws_list                      # is `llm` still listed, and until when?
ws_extend llm 60             # only if the copy will not be done before the expiry date (2 extensions left)
ws_restore -l                # if it is not listed: the expired workspaces that can still be restored, with their full ids
ws_allocate llm 60           # a fresh workspace to restore into (any name; `llm` keeps the paths in CLAUDE.md)
ws_restore <full-id-from-ws_restore--l> llm
ws_list                      # check the new expiry date
```

The restored data land in a subdirectory of the target workspace named after the old id; move them back to the
paths below, or adjust the paths in the manifest. Ask the user before deleting anything on the cluster.

## 2. What to archive

| Item | Where on the cluster (old layout, before `experiment/` and `kit/` were split) | Notes |
| --- | --- | --- |
| Raw logs of rounds 1-3 | `triage/experiment/data/raw/`, `raw-v2/`, `raw-v3/` (one JSONL per model run and shard; `raw-v3/<model>.v3b-*.jsonl` for the addendum) | Every request, reply, logged reasoning, model id and timestamp. Pilots (`data/pilot/`, `data/pilot-v2/`) separately, marked as not analysed. |
| Processed trials | `triage/experiment/data/processed-v2/trials.csv` (about 1.1 GB, 29 Sep 2026) | All 878,112 trials of rounds 1-3, as analysed for the paper. |
| Steering experiment | `triage/experiment/data/mech/` | Appendix `app:mechanism`. |
| Job logs | `triage/kit/logs/` or `triage/experiment/logs/` (whichever exists) | vLLM versions, GPU types, start and end times. |
| Served model revisions | `models/<name>/` (`config.json`, `generation_config.json`, the Hugging Face commit in `.cache/huggingface` or the download log `~/llm/*.out`) | Record the repository and commit of each model (paper, Table in Appendix `app:models`); do not archive the weights. |
| Earlier analysis outputs | `triage/dev/stimuli/` | The mixed-model fits behind `tab_stimuli.tex`. |

After the logs are moved into the case folders (`kit/README.md`, "Moving the logs ... into the case folders"), the
same files live in `experiment/scenarios/<case>/data/raw/<run>/`; archive the files as they were collected (old
layout) and, if the move is done, the case folders too, with both in the manifest.

## 3. Checksums

On the cluster, before anything is copied:

```sh
cd /pfs/work9/workspace/scratch/ma_lsandouk-llm
find triage/experiment/data triage/dev models -type f \( -name '*.jsonl' -o -name '*.csv' -o -name '*.json' -o -name '*.out' \) \
  -not -path '*/.venv/*' -print0 | sort -z | xargs -0 sha256sum > MANIFEST.sha256
wc -l MANIFEST.sha256 && sha256sum MANIFEST.sha256
```

Keep `MANIFEST.sha256` with the archive and its own SHA-256 in the deposit description. After every copy
(cluster to local disk, local disk to Zenodo), check with `sha256sum -c MANIFEST.sha256`. The processed table must
reproduce the committed tables: `analyze-all.sbatch` on the trial data, then compare with `paper/generated/`
(`git diff --stat paper/generated`); the round-1 bootstrap intervals may move (memory note: tables are now sorted by
trial id), nothing else should.

Copying off the cluster: there is no scp without a registered key (CLAUDE.md), so either get the key accepted or
use the cluster's data-transfer options (bwSync&Share / bwHPC storage; ask support). Do not stream gigabytes through
the relay.

## 4. Zenodo deposit (plan; not uploaded)

- **Upload type**: dataset. **Title**: "Answer Options Decide a Tie Audit: trial data (rounds 1-3)". **Creator**: the author
  (University of Mannheim). **Description**: what the trials are (one experiment, partitions P1-P5, case sets,
  rounds as provenance), the file layout, the manifest's SHA-256, and links to the GitHub repository (tagged release
  of the paper's version) and the OSF registration bundle.
- **Files**: raw logs (compressed per round, `tar.zst` or `zip`), `trials.csv` (compressed), `mech/`, job logs,
  `models.csv` with the served revisions, `MANIFEST.sha256`, a README with the column dictionary of `trials.csv`.
- **Licence**: to be chosen by the author; proposed CC BY 4.0 for the data (the repository has no licence file yet;
  the code needs its own, for example MIT). The logs contain model-generated text about violent acts (paper,
  Statements): say so in the description.
- **Embargo**: none. **Access**: open.
- **Versioning**: one version per collection round set; round 4 gets a new version of the same concept DOI.
- Put the DOI into the paper (Statements, "Data availability") and into this file.

## 5. Registrations

The registration bundle for OSF is in `docs/registrations/` (every registered file at its commit, with SHA-256 and
dates; upload steps in its README). It does not need the cluster.

## Status

| Step | Status |
| --- | --- |
| Workspace extended | done on 2026-11-01: expires about 2027-01-01; 2 extensions left |
| Manifest written | open |
| Copy off the cluster, checked | open; must be done before about 2027-01-01 |
| Re-analysis on the trial data (`triage reanalysis`) | open |
| Zenodo deposit | open |
| OSF registration bundle | prepared in `docs/registrations/`, not uploaded |
