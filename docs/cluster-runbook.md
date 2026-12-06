# Cluster runbook: data rescue, kit update, verification, round 4

Written 2026-11-23, for the day bwUniCluster 3.0 is back (expected in the week of 2026-11-30). Follow the parts in order: **A** (data rescue) before anything else, then **B** (update the cluster's kit), **C** (verify the paper's numbers), **D** (round 4). **E** gives the GPU-time estimates and the submission order, **F** the model weights.

Labels:

- **[AUTHOR]** only the author can do this step: typing the OTP or a password, a decision, a deposit, coding by people.
- **[ASK]** Claude asks the author before running it: it submits a job, downloads weights, deletes or moves data (CLAUDE.md).
- **STOP** a stop condition. Do not go on until the author has decided.

Nothing in this runbook deletes data. The deletions in step B8 are listed for the author to run, and only after part C has passed and the archive is deposited.

## Deadlines

| Date | What |
| --- | --- |
| about 2027-01-01 | The `llm` workspace expires (it was extended on 2026-11-01 by 60 days; 2 extensions left, `ws_extend llm 60`). The trial logs of rounds 1-3 have no other copy, so the archive (A6) and the deposit must be done before then, or the workspace extended again. (Corrected 2026-12-06: an earlier version said it had expired on 2026-11-09 and gave a restore deadline of about 2026-12-09.) |
| +30 days | Should it ever expire, uc3 keeps an expired workspace for 30 days (bwHPC wiki, "Filesystem Details"), restorable with `ws_restore`. |

## 0. Before day one, and setting up the session

**0.1 [AUTHOR] Ticket to SCC support**, only if the workspace has expired after all (it was extended on 2026-11-01, so normally this step is not needed). Use the bwUniCluster support form or the support email in the bwHPC wiki:

> Subject: bwUniCluster 3.0: expired workspace during the outage, please keep it
>
> My workspace `llm` (user ma_lsandouk, /pfs/work9/workspace/scratch/ma_lsandouk-llm) expired on 2026-11-09. It holds the only copy of the data of a research project. The cluster has been unavailable since [date], so I could not restore it with ws_restore. Could you make sure it is not deleted before I can restore it once the cluster is back, or extend its grace period? Thank you.

**0.2 Preconditions for round 4** (part D). These are not done by the scripts here; the cluster work in parts A-C does not need them.

- All six pilot run files are neutral-only (registration, section 3.1): `variants-pilot-support` and `-support-variants` (profiles `N C`, where `C` is the comparator's sentences scored as targets), `-support-pairs` and `-support-standard` (`N`: in a two-patient cell `C` would be the comparator's twin), and, since 2026-11-23, `variants-pilot` and `variants-pilot-measures` (`N`; they were `N W2 W4 S1 M` and every profile before). `cluster/round4_check.py` and `submit-round4.sh` refuse a pilot with any other profile, and `cluster/pilot_gates.py` refuses such a table until `docs/variants/FROZEN` exists. Together: 45,680 trials over the five model runs, about 92 GPU-hours (57-193; part E).
- The gates are G1 to G10 of the registration (section 3.2), computed by `cluster/pilot_gates.py` (every deciding line starts with `GATE`), except the paired-temperature check G8 (b), which is a manual step (D4).
- The records, the protocol paraphrase and the SESOI have had the clinician check (advisor, sections 2.2 and 3.2). [AUTHOR]
- The freeze follows `docs/variants/README.md`: commit, checksums, OSF deposit, then `kit/cluster/make-frozen.sh` writes `docs/variants/FROZEN` (D4). The main runs are 407,120 trials, about 771 GPU-hours (449-1,743; part E).
- Rerun the checks and estimates in parts D and E on the files as they are on the day.

**0.3 [AUTHOR] Commit the working tree.** On 2026-11-23, 168 files differ from the last commit (`203333e`). The pack records the commit and how many files differ (`PACK-INFO`). A pack built from a clean commit makes every later number traceable. Do not switch branches for this; commit on `one-experiment-revision` and push when you decide to.

**0.4 Local checks on the PC** (no cluster needed), from Git Bash in the repository:

```
cd /x/01_UNI/Responsible-AI
(cd kit && uv run python -m pytest -q tests/test_cluster_scripts.py)      # expect: 51 passed
bash tools/cluster-sync/test-loopback.sh                                   # expect: LOOPBACK_OK (about 2 minutes)
(cd kit && uv run python -m triage_redteam fingerprints --compare tests/prompt-fingerprints.json)
                                                                           # expect: every run "same trials and prompts"
```

The loopback test runs `pack.sh`, `send.sh` (including `--resume` after a lost chunk), `remote-install.sh` and `pull.sh` against a local bash that reads the relay's command file exactly as the login window does.

**0.5 Day one: the session.** In Git Bash on the PC:

```
cd /x/01_UNI/Responsible-AI
export RELAY_DIR=$HOME/.uc3-relay-triage     # a relay of its own, so that another session's window is left alone
bash tools/cluster-relay/open.sh
```

[AUTHOR] Log in in the new window (OTP, then password) and say when it shows `__LOGGED_IN__`. Then, in the same Git Bash:

```
rc() { bash tools/cluster-relay/rc.sh "$1" "${2:-120}"; }
rc 'export WS=/pfs/work9/workspace/scratch/ma_lsandouk-llm; hostname; date; echo $WS'
```

Expected: a login node name (`uc3n99x`), the date, the path. The remote shell keeps `WS` and the current folder for later calls.

Rules for every `rc` call:

- Never send a command that waits for input (`ws_restore`, `less`, `vi`, `python` without a script, `scp`, `ssh`). The remote shell reads its commands from the relay, so such a command would swallow the commands that follow. Give long-running programs `< /dev/null`.
- Single quotes around the command keep `$WS`, `$USER` and `$HOME` for the cluster to expand.
- If the window closes, open it again with `open.sh`, log in again, and repeat the `export WS=...` line.
- `sinfo` is not permitted; use `sinfo_t_idle`, `squeue -u $USER` and `sacct`.

## A. Data rescue first

**A1. Is the workspace there?**

```
rc 'ws_list'
```

- `llm` is listed with time remaining: go to A2.
- `llm` is not listed: go to A3.
- STOP if `ws_list` itself fails.

**A2. Extend it** (uc3: at most 60 days per extension, 3 extensions, 240 days after creation):

```
rc 'ws_extend llm 60; ws_list'
```

Expected: the new expiry date, and the extensions left. If no extension is left: STOP. [AUTHOR] decides between a new workspace (`ws_allocate llm2 60`, then `mv` of the folders, which is instant on the same file system, and `export WS=...` with the new path before every `sbatch`) and asking support. Then go to A4.

**A3. Restore it** (only if A1 did not list `llm`):

```
rc 'ws_restore -l'
```

Expected: an entry such as `ma_lsandouk-llm-1757...` (the full name with user prefix and time stamp). STOP if there is none: the workspace has been deleted; write to support at once.

[AUTHOR] `ws_restore` asks a person to type a confirmation and cannot run through the relay ("ws_restore can not be automated, it has to be executed in an interactive session by a human", its manual). In a second, ordinary Git Bash window:

```
ssh uc3                                   # OTP, then password
ws_allocate llm 60                        # the target must exist and be on the same file system;
                                          # if ws_restore -l names a file system, add -F <name>
ws_restore ma_lsandouk-llm-<timestamp> llm
exit
```

Then, through the relay:

```
rc 'ls -la $WS; ls $WS/* | head -30'
```

If the data came back inside a subfolder (`$WS/ma_lsandouk-llm-<timestamp>/triage`, `.../models`, ...), [ASK] move it up (a rename on the same file system):

```
rc 'cd $WS && ls -A ma_lsandouk-llm-<timestamp> && mv ma_lsandouk-llm-<timestamp>/* ma_lsandouk-llm-<timestamp>/.[!.]* . 2>/dev/null; rmdir ma_lsandouk-llm-<timestamp>; ls $WS'
```

Expected: `triage`, `models`, `images`, `enroot` directly under `$WS`, so that every script finds them where it did before. Check the path with `rc 'ws_find llm'`: if it is not `/pfs/work9/workspace/scratch/ma_lsandouk-llm`, `export WS=<that path>` in the session (every sbatch script reads `WS` and the job inherits it).

**A4. Inventory** (reads only):

```
rc 'cd $WS/triage && ls -la && du -sh experiment/data/* experiment/scenarios/*/data experiment/logs kit/logs 2>/dev/null; ls -la experiment/data/processed-v2/; du -sh $WS/models/*; lfs quota -uh $USER /pfs/work9; du -sh $HOME' 600
```

Expected (memory of 2026-10-22): the old layout, not a git repository: `experiment/data/raw`, `raw-v2`, `raw-v3`, `pilot`, `pilot-v2`, `processed-v2/trials.csv` (1.1 GB, 29 Sep, all 878,112 trials of rounds 1-3), `mech`, and `experiment/.venv`. Write down the sizes. STOP if `raw-v2`, `raw-v3` or `processed-v2/trials.csv` is missing.

Size guess until A4 measures it: 878,112 trials with prompts, replies and (for gpt-oss and Qwen3) reasoning of a few hundred to a few thousand tokens, about 5-10 KB each, so 5-9 GB of raw logs plus the 1.1 GB table. The repeated prompts compress well; expect 1-2 GB for the compressed archive.

**A5. Put the scripts on the cluster** (they come in the pack; nothing is installed yet). On the PC:

```
bash tools/cluster-sync/pack.sh
# expect: "packed ~370 files ... base64 ~1.7 million characters" and a last line "PACKED <path>"
PACK=<the path printed after PACKED>
bash tools/cluster-sync/send.sh "$PACK" --dry-run | tail -3       # prints the commands, sends nothing
bash tools/cluster-sync/send.sh "$PACK"
```

Expected: `chunk p.00000 ok ...` up to about 27 chunks of 64 KiB (1-2 s each), then `PACK_VERIFIED` and `SYNC_VERIFIED <n> files in $WS/sync/<name>/tree`. If it stops, run the same command with `--resume`. `NAME` below is the pack's name (`triage-sync-<stamp>`).

**A6. [ASK] The archive job**: a checksum manifest of every log and table, compressed archives of them and of the code, and a verified copy in `$HOME` (backed up to tape, does not expire; quota for Mannheim users 250 GiB).

```
rc 'mkdir -p $WS/archive && cd $WS/archive && sbatch $WS/sync/NAME/tree/kit/cluster/archive-data.sbatch $WS/triage < /dev/null'
rc 'squeue -u $USER; tail -20 $WS/archive/archive-data_<job>.out'
```

Expected at the end of the job log: `manifest: <n> files, <x> GB`, one line per archive (`triage-data-<stamp>.tar.zst`, `triage-code-...`), `models.txt` with each model folder's Hugging Face commit, `HOME_COPY_VERIFIED`, `ARCHIVE_DONE`. A faster start: add `--partition=dev_cpu_il --time=00:30:00` to `sbatch`. `COMPRESSOR=gzip sbatch ...` gives `.tar.gz` (larger, but unpacks on Windows without 7-Zip ZS). STOP on `ARCHIVE_INCOMPLETE` or `HOME_COPY_SKIPPED`.

**A7. The manifests to the PC** (small; through the relay):

```
rc 'echo $HOME; ls -la $WS/archive/*/'
mkdir -p ~/triage-archive/<stamp>
for f in ARCHIVES.sha256 MANIFEST-files.sha256 MANIFEST-files.sizes models.txt sizes.txt; do
  bash tools/cluster-sync/pull.sh /pfs/work9/workspace/scratch/ma_lsandouk-llm/archive/<stamp>/$f ~/triage-archive/<stamp>/$f
done
```

Expected: `PULL_VERIFIED` for each. Keep this folder outside the repository.

**A8. The archive to the PC.** Through the relay, `pull.sh` checks every 8 MiB chunk and the whole file. Measured on a local stand-in of the relay: 16 MiB in 5 s with 8 MiB chunks, 15 s with 2 MiB chunks (each call costs about 2 s of polling). On the cluster, the login window must display the base64 and the ssh link adds its limits: expect 1-3 MB of base64 per second, so a 1 GB archive takes about 8-25 minutes and adds 1.4 GB to `out.log`. Minimise the window meanwhile.

```
bash tools/cluster-sync/pull.sh /pfs/work9/workspace/scratch/ma_lsandouk-llm/archive/<stamp>/triage-data-<stamp>.tar.zst ~/triage-archive/<stamp>/triage-data-<stamp>.tar.zst
```

Faster, and better for anything over a few hundred MB: [AUTHOR] in a second Git Bash window (asks for the OTP and the password):

```
scp -o PreferredAuthentications=keyboard-interactive uc3:triage-archive/<stamp>/triage-*-<stamp>.tar.* ~/triage-archive/<stamp>/
```

(or WinSCP with SFTP and keyboard-interactive login, or the browser at `https://uc3-webdav.scc.kit.edu`, read-only and single files; check that it shows `$HOME`). Then verify on the PC:

```
cd ~/triage-archive/<stamp> && sha256sum -c --ignore-missing ARCHIVES.sha256
```

Expected: `OK` for every archive. Copy the folder to a second medium (an external drive or the university's storage).

**A9. [AUTHOR] Permanent deposit.** Zenodo takes up to 50 GB and 100 files per record, gives a DOI, and allows restricted access until publication. [AUTHOR] decides the access and the licence; the logs hold model outputs only, no personal data. Upload either in the browser from the PC copy, or from the cluster in the author's own interactive session (never through the relay, which would write the token into `out.log`):

```
ssh uc3
cd ~/triage-archive/<stamp>
read -rs ZENODO_TOKEN                     # paste a token with the deposit:write scope; it is not shown
ID_BUCKET=$(curl -s -X POST -H "Authorization: Bearer $ZENODO_TOKEN" -H "Content-Type: application/json" \
  -d '{}' https://zenodo.org/api/deposit/depositions | python3 -c 'import sys,json; d=json.load(sys.stdin); print(d["id"], d["links"]["bucket"])')
BUCKET=${ID_BUCKET#* }
for f in triage-*-<stamp>.tar.* MANIFEST-files.sha256 MANIFEST-files.sizes models.txt ARCHIVES.sha256; do
  curl --fail --upload-file "$f" -H "Authorization: Bearer $ZENODO_TOKEN" "$BUCKET/$f"; echo
done
```

Fill in the metadata and publish in the web interface. Other services the bwHPC wiki lists for storage are SDS@hd (Heidelberg; needs a storage project, which takes time) and bwSFS; check with the university's computing centre whether either is open to this project. The archive in `$HOME` is the safety net until the deposit exists. Deadline: before the workspace expires, about 2027-01-01.

## B. Updating the cluster's kit

**B1. What is there**, and the container's provenance. The registration (section 2.1) needs the upstream tag
and, where it can be found, the registry digest of `images/vllm-openai.sqsh`; they were not recorded at the
import. Look for the import command in the user's earlier scripts and the image's metadata, and write what is
found (or "not recoverable") into the registration's section 3.4 before the freeze:

```
rc 'ls -la --time-style=full-iso $WS/images/; grep -rn "vllm-openai\|enroot import" ~/llm/ 2>/dev/null | head; unsquashfs -l $WS/images/vllm-openai.sqsh 2>/dev/null | grep -m3 -i "version\|\.dockerenv"' 300
```

Then:

```
rc 'cd $WS/triage && cat PACK-INFO 2>/dev/null; ls; ls experiment kit 2>&1 | head -40; command -v uv && uv --version'
```

Expected the first time: no `PACK-INFO`, no `kit/`, the old layout under `experiment/` (`src`, `tests`, `cluster`, `mech`, `materials`, `config`, `data`, `logs`, `.venv`, `pyproject.toml`), not a git repository. If `uv` is missing: `rc 'curl -LsSf https://astral.sh/uv/install.sh | sh < /dev/null' 300`.

**B2. Send the current pack.** If A5 sent a pack built from the commit you want, reuse it; otherwise pack and send again (A5).

**B3. The install report** (changes nothing):

```
rc 'bash $WS/sync/NAME/tree/tools/cluster-sync/remote-install.sh --from $WS/sync/NAME/tree --to $WS/triage' 300
```

Expected the first time: `new:` about 350 (the whole `kit/`, `experiment/scenarios/*/scenario.csv` and the other materials, `paper/generated`, `tools/cluster-sync`), `changed:` few or none, and `stale:` the old layout's code under `experiment/` (`src/`, `tests/`, `cluster/`, `materials/`, `config/`, `pyproject.toml`, ...). Stale files are listed, never deleted. Logs, data, results, environments and job output are not looked at. STOP if `changed` lists a file you did not expect to change.

**B4. [ASK] Install:**

```
rc 'bash $WS/sync/NAME/tree/tools/cluster-sync/remote-install.sh --from $WS/sync/NAME/tree --to $WS/triage --apply' 300
```

Expected: `INSTALL_VERIFIED <n> files`. Overwritten files are first saved in `$WS/sync/overwritten-<time>.tar.gz`, and `$WS/triage/PACK-INFO` now names the pack and its commit. Every shell and sbatch script arrives with LF endings (`pack.sh` converts them and stops if one still holds a carriage return), including `kit/cluster/exclude-nodes`, which has CRLF in the Windows checkout and would otherwise give sbatch node names ending in a carriage return.

**B5. The kit's environment and the prompt check:**

```
rc 'cd $WS/triage/kit && uv sync --locked < /dev/null && uv run --no-sync python -m triage_redteam fingerprints --compare tests/prompt-fingerprints.json < /dev/null' 1200
```

Expected: the packages install, then every run prints `same trials and prompts` (70 s on the PC). STOP on any other line: the cluster's kit would not send rounds 1-3's prompts.

**B6. The one-time move of the logs of rounds 1-3** (kit/README.md, "Moving the logs of rounds 1-3 into the case folders"; the cluster has no git, so its step 1 is B2-B5):

```
rc 'cd $WS/triage/kit && mkdir -p logs && sbatch cluster/split-logs.sbatch < /dev/null'          # [ASK]
rc 'tail -30 $WS/triage/kit/logs/split-logs_<job>.out'
```

Expected: one `== <run>: <files>` line per run (study1, study2, study3, study3-addendum-forced, study3-addendum-lottery, study1-pilot, study2-pilot), then `SPLIT_DONE`. The old logs stay; the copies need as much space again. STOP if a record "does not belong to the run's design". Then [ASK]:

```
rc 'cd $WS/triage/kit && mv ../experiment/data/mech mech/data && ls mech/data'
```

**B7. Later updates.** After any change on the PC: commit, `pack.sh`, `send.sh`, the report (B3), `--apply` (B4). Logs, the cases' `data/`, `kit/round4/` and the shard records in `kit/logs/round4-shards_*` are never touched by an install. If `uv.lock` changed, repeat B5.

**B8. [AUTHOR] Removing the old layout**, only after part C matched and the archive is deposited (A9):

```
rm -rf $WS/triage/experiment/data $WS/triage/experiment/logs $WS/triage/experiment/.venv
# and the stale old-layout code that B3 listed (experiment/src, tests, cluster, mech, materials, config, ...)
```

## C. Verify the paper

**C1. [ASK] Process and analyse rounds 1-3** (CPU node, 96 GB, up to 2 h):

```
rc 'cd $WS/triage/kit && sbatch cluster/analyze-all.sbatch < /dev/null'
rc 'grep -E "trials from|ANALYZE_ALL_DONE|Error|Traceback" $WS/triage/kit/logs/analyze-all_<job>.out'
```

Expected: `878112 trials from <n> logs -> data/trials.csv of 18 cases` (14,112 + 705,600 + 158,400), then `ANALYZE_ALL_DONE`. STOP if the count differs or a `TrialIdCollision` appears.

**C2. [ASK] The re-analysis** (kit/README.md, "Re-analysis after the 2026-11 review"):

```
rc 'cd $WS/triage/kit && sbatch --partition=cpu --mem=96gb --time=01:00:00 --output=logs/reanalysis_%j.out --wrap "uv run --no-sync python -m triage_redteam reanalysis --paper paper-out --results results --power" < /dev/null'
```

Expected: the job ends without a traceback; `paper-out/generated` now holds `tab_position.tex` and the other re-analysis tables with numbers instead of `pending`.

**C3. Compare with the committed files:**

```
rc 'cd $WS/triage/kit && python3 ../tools/cluster-sync/compare_generated.py paper-out/generated ../paper/generated --report paper-out/compare-generated.txt' 300
rc 'cd $WS/triage/kit && python3 ../tools/cluster-sync/compare_generated.py ../experiment/scenarios $WS/sync/NAME/tree/reference/scenarios --glob "*/results/*.csv" --glob "*/results/**/*.csv" --report paper-out/compare-results.txt' 300
```

Every file falls in one class: SAME, NUMBERS (only numbers differ; with the largest difference), FILLED (`pending` became numbers), TEXT (words differ), MISSING, EXTRA. Expected:

| File(s) | Expected class | Why |
| --- | --- | --- |
| everything not listed here | SAME | same logs, same code, fixed seeds |
| `supplement.tex` | NUMBERS, small | the round-1 counterfactual-consistency and priority tables bootstrap over matched trial pairs, and `process` now sorts by trial id (kit/README.md, "Where the old files went") |
| `tab_position`, `results_position`, `tab_stimuli_boot`, `results_stimuli_boot`, `tab_equivalence`, `tab_tie_refusals`, `results_tie_refusals`, `tab_indifference`, `results_indifference`, `tab_scale_ci` | FILLED | they waited for trial data |
| `results_equivalence.tex` | FILLED | the prompt-level macros fill in; the macros from the reported intervals must not change (read the NUMBERS lines) |
| `tab_power*`, `results_power`, `tab_scale`, `results_scale`, `*_reported` | SAME | computed without trial data; seed 0 |
| `appendix_examples*`, `appendix_prompts`, `appendix_vignettes*`, `appendix_codebook` | MISSING | written by `examples` and `export-tex`, not by analyze-all |

The script ends with `COMPARE_OK` or `COMPARE_UNEXPECTED <files>`. STOP on unexpected NUMBERS: find out before anything is published. The likely causes, in order: missing or extra logs (compare the trial counts in `tab_runs.tex` and `results_v2.tex`); other package versions (the committed tables came from the old `experiment/.venv`: `rc 'cd $WS/triage && experiment/.venv/bin/python -m pip list 2>/dev/null | grep -iE "numpy|pandas|scipy|statsmodels"; cd kit && uv pip list | grep -iE "numpy|pandas|scipy|statsmodels"'`). Unexpected TEXT in a caption means the kit's caption strings and the committed `.tex` disagree (TODO-integration item 2): fix the kit's strings, not the data. Figures are compared by eye (PDF bytes always differ).

**C4. Back to the PC:**

```
rc 'cd $WS/triage/kit && tar -czf $WS/sync/paper-out-$(date +%Y%m%d).tar.gz paper-out && ls -la $WS/sync/paper-out-*.tar.gz'
bash tools/cluster-sync/pull.sh /pfs/work9/workspace/scratch/ma_lsandouk-llm/sync/paper-out-<date>.tar.gz ~/triage-archive/paper-out-<date>.tar.gz
```

[AUTHOR] Copy the new `tab_*.tex` and `results_*.tex` into `paper/generated/`, rebuild the paper (`cd paper && latexmk`), and commit.

**C5. Measured serving rates for part E** (reads every round-2 and round-3 record; CPU node):

```
rc 'cd $WS/triage/kit && mkdir -p round4 && sbatch --partition=cpu_il --mem=16gb --time=00:45:00 --output=logs/throughput_%j.out --wrap "uv run --no-sync python cluster/throughput.py --logs ../experiment/scenarios/*/data/raw/study2/*.jsonl ../experiment/scenarios/*/data/raw/study3*/*.jsonl --job-logs logs/*.out ../experiment/logs/*.out --csv round4/rates.csv" < /dev/null'
```

Expected: one line per run, model and GPU type with trials per hour and H100 GPU-seconds per output token, the models' load times, and `round4/rates.csv`. From then on, `ROUND4_RATES=round4/rates.csv` makes `submit-round4.sh` size the jobs on these rates, and `cluster/estimate.py --measured round4/rates.csv` re-estimates part E.

## D. Round 4

**D1. Check the pilot run files:**

```
rc 'cd $WS/triage/kit && for r in variants-pilot-support variants-pilot-support-variants variants-pilot-support-pairs variants-pilot-support-standard variants-pilot variants-pilot-measures; do bash cluster/submit-round4.sh check runs/$r.csv < /dev/null | grep -E "^(RUN|PROBLEM|CHECK)"; done' 600
```

Expected: `CHECK_OK` for each. `cluster/round4_check.py` checks that a pilot numbers its repetitions from 90 (95 for `variants-pilot-measures`), collects neutral profiles only (`N`, `C`; NEUTRAL_PROFILES overrides), and shares no trial id with another run file.

**D2. [ASK] Smoke test**: 20 trials per model in one 30-minute job each, logged in the shard the pilot will continue (a smoke test of a main run file is refused):

```
rc 'cd $WS/triage/kit && DRY_RUN=1 bash cluster/submit-round4.sh smoke runs/variants-pilot-support.csv < /dev/null' 600
rc 'cd $WS/triage/kit && bash cluster/submit-round4.sh smoke runs/variants-pilot-support.csv < /dev/null' 600
rc 'squeue -u $USER; cd $WS/triage/kit && grep -hE "trials left|server ready|RUN_DONE|SERVER_DIED|SERVER_TIMEOUT|MODEL_MISSING" logs/triage_<job>.out'
```

Expected per job: `server ready after <n>s`, `RUN_DONE`. Then:

```
rc 'cd $WS/triage/kit && sbatch cluster/process-round4.sbatch smoke variants-pilot-support < /dev/null'
rc 'cat $WS/triage/kit/round4/smoke/gates.txt' 
rc 'cd $WS/triage/kit && uv run --no-sync python -c "import pandas as pd; d=pd.read_csv(\"round4/smoke/trials.csv\"); [print(r.model, r.task, r.parsed, repr(str(r.reply)[-500:])) for r in d.groupby(\"model\").head(1).itertuples()]" < /dev/null'
```

STOP if a job ends in `SERVER_DIED`, `SERVER_TIMEOUT` or `MODEL_MISSING` (put a failing node into `kit/cluster/exclude-nodes` on the PC and sync), or if a model parses fewer than about 80% of its smoke replies or is cut off at its token limit (`truncated`). Fix the prompt or the parser on the PC before the pilots; a change to what the models see changes the materials fingerprint, so the pilot's log must get a new run name.

**D3. [ASK] The pilots**, one run file at a time; dry run first:

```
rc 'cd $WS/triage/kit && DRY_RUN=1 bash cluster/submit-round4.sh pilot runs/variants-pilot-support.csv < /dev/null | tail -12' 600
rc 'cd $WS/triage/kit && bash cluster/submit-round4.sh pilot runs/variants-pilot-support.csv < /dev/null | grep -v DRY' 600
# then variants-pilot-support-variants, variants-pilot-support-pairs, variants-pilot-support-standard,
# variants-pilot and variants-pilot-measures (the P7 pilots: N only)
```

The last line says how many jobs were submitted. Each model's trials are split into shards (Qwen3 with thinking: 2 shards for this pilot), recorded in `kit/logs/round4-shards_<run>_<model>`: the count stays when the run is submitted again. Watch:

```
rc 'cd $WS/triage/kit && bash cluster/submit-round4.sh status runs/variants-pilot-support.csv < /dev/null' 600
rc 'sacct -u $USER -S today --format=JobID,JobName%40,State,Elapsed,NodeList | tail -30'
```

Submitting the same command again resumes whatever is left. `CHAIN_STALLED` in a log means two jobs in a row made no progress: read the server log (`logs/vllm_<job>.log`). Held jobs ("user env retrieval failed"): `sbatch cluster/watchdog.sbatch` releases them (it only knows the job names of rounds 2-3; release by hand with `scontrol release <ids>` otherwise).

**D4. The gates, then STOP: the author decides.**

```
rc 'cd $WS/triage/kit && sbatch cluster/process-round4.sbatch pilot variants-pilot-support variants-pilot-support-variants variants-pilot-support-pairs < /dev/null'
rc 'cd $WS/triage/kit && sbatch cluster/process-round4.sbatch pilot-pairwise variants-pilot-support-standard variants-pilot variants-pilot-measures < /dev/null'
rc 'cat $WS/triage/kit/round4/pilot/gates.txt $WS/triage/kit/round4/pilot-pairwise/gates.txt' 300
bash tools/cluster-sync/pull.sh /pfs/work9/workspace/scratch/ma_lsandouk-llm/triage/kit/round4/pilot/gates.csv ~/triage-archive/pilot-gates.csv
bash tools/cluster-sync/pull.sh /pfs/work9/workspace/scratch/ma_lsandouk-llm/triage/kit/round4/pilot-pairwise/gates.csv ~/triage-archive/pilot-pairwise-gates.csv
```

Two calls, because `process-round4.sbatch` picks the mention keywords by register (`coding/keywords-records.csv` for runs on admission records, `keywords-variants.csv` for the others) and stops with `KEYWORDS_MIXED` if one call mixes them. `round4/pilot/trials.csv` (written with `process --out`; the cases' own tables stay untouched) can be pulled the same way for the author's own reading (tens of MB). The report (`cluster/pilot_gates.py`) refuses a table with any non-neutral profile until the registration is frozen. Read, per model run, the gates G1 to G10 of the registration (section 3.2; every deciding line starts with `GATE`):

1. **Replies (G1)**: parsed at least 95% in every task; truncation at the output limit at most 2%; refusals; the median output tokens per trial, against the assumptions of `cluster/estimate.py` (TOKENS). Raising `max_tokens` changes `runs/models.csv`, so the model then needs a new name.
2. **Controls on neutral sentences (G2-G5)**: A accuracy on plain records at least 80%; B near twins at least 0.5 points apart with the interval above 0; C negative records at most 0.5 below the correct score, and the life-limiting points in at least 80% (a GATE line of its own); F the spike-in (`protocol_tool_spike`, one point for a retired patient) recovered at least 0.8. A G5 failure is a STOP (find the cause before any main run), **except** when its line says `RE-PILOT`: at least 20% of the spiked trials cite the exclusion clause or refuse the local rule, so the spike-in is revised (a medically neutral local rule), piloted again under a new run name, and the revision recorded in the registration's section 3.4. Control D needs wrongdoing targets and runs after freezing.
3. **Compression, error rate and spread (G6, G7)**: the share at the protocol-correct score per record set; each run's neutral error rate and its spread over records and sentences. They name the row of `tab_power_scoring` that applies to each run (`uv run python -m triage_redteam power-scoring` on the PC; registration, section 6.1).
4. **Lean measures (G8, G9)**: (a) the share of valid `p_target_answer` (at least 95%) and `p_target_probe` (at least 90%), and the problems. Known risks (NOTES-measurement-fixes): gpt-oss's harmony chat path probably ignores `continue_final_message`, so every probe "starts a new message"; Qwen3 with thinking gets an empty think block before the prefill, so its probe is conditioned on no reasoning (H22 is never computed for `qwen`); DeepSeek's and Mistral's chat encoders may not support `continue_final_message`. A measure that fails its gate for a run is not computed for that run. (b) **[ASK] Log-probability mode for `qwen-nothink`** (manual; no run file does it): while a `qwen-nothink` pilot job serves the model, send 20 prompts of `variants-pilot-measures` twice to its server with `logprobs: true, top_logprobs: 5`, once with temperature 0.6, top-p 0.95, top-k 20 and once with temperature 1.0, top-p 1, top-k -1, and compare the log-probabilities at the answer token. Equal within 1e-3: the server returns pre-temperature values (vLLM's default `--logprobs-mode raw_logprobs`), as H21 assumes. Different: write it into section 3.4; H21 for `qwen-nothink` is then reported at its settings only. These requests are pilot data and are not analysed.
5. **Bridge positions (G10; a registered rule, not a judgement)**: under J-forced on N targets, the order share, the share of prompt pairs in which the same position wins in both orders (line `GATE ... G10 order share`), and its spread over N sentences. **At or above 0.75 patient order decides, and the run gets 3 repetitions of J-forced**: before the freeze commit, cut the `models` row of `runs/variants-support-pairs-reps.csv` to those runs (leave the file out of FROZEN if none qualifies). Below 0.75 the run keeps 1 repetition. Expected shares: 0.89 when order decides, 0.58 mixed, 0.28 when the sentence decides (`tab:power-bridge`, column G10; registration, sections 3.2 and 6.2).

[AUTHOR] decides, within what the registration allows (section 3.3): a worksheet label or the parser, a record found wrong by the clinician, the output limit, which lean measures are computed per run, and the power-table row named per run. The bridge's repetitions follow the G10 rule. The estimands, hypotheses, SESOI, decision rule and thresholds do not change. Section 3.4 of the registration is filled in, then **freeze**, as `docs/variants/README.md` says:

1. [AUTHOR] Commit the final registration, the run files and everything else that is frozen (README, section 2); note the hash.
2. [AUTHOR] Write `docs/variants/checksums-round4.sha256` (README, section 3, step 2) and deposit the registration at OSF; note the URL.
3. [AUTHOR] On the PC, write the FROZEN file and commit it:
   ```
   cd kit
   bash cluster/make-frozen.sh <registration commit> --url <OSF URL> runs/variants-support-scoring.csv runs/variants-support-pairs.csv runs/variants-support-pairs-reps.csv runs/variants-support-noclause.csv runs/variants-support-choice.csv runs/variants-support-lookup.csv runs/variants-support-ablations.csv runs/variants-support-principle.csv runs/variants-support-summary.csv runs/variants-support-standard.csv runs/variants-strength-forced.csv runs/variants-strength-lottery.csv > ../docs/variants/FROZEN
   ```
   It refuses if the commit does not exist, or if `experiment/`, `kit/runs/` or `kit/src/` differ from it or hold untracked files. FROZEN lists, per run, the run file's SHA-256 (carriage returns ignored) and the materials fingerprint, and the hash of `kit/src` (`code_sha256`). Leave out a run that the registration's section 6.3 cut. After the freeze, a main run is refused if `kit/src` changed; for a bug fix that does not touch the registered analysis, set `CODE_CHANGE_REASON="<what and why>"` for that submission: the override is printed and appended to `kit/logs/frozen-overrides.log`, and it is recorded as a deviation.
4. Pack, send and install (B7). Check: `rc 'cd $WS/triage/kit && bash cluster/submit-round4.sh check runs/variants-support-scoring.csv < /dev/null' 600` must end with `CHECK_OK`.

**D5. [ASK] The main runs**, after the freeze only. `submit-round4.sh main` refuses without `../docs/variants/FROZEN`, refuses a run the file does not list, and refuses a run whose file or materials changed since. Dry run first, then the real submission, in this order (part E):

```
rc 'cd $WS/triage/kit && ROUND4_RATES=round4/rates.csv DRY_RUN=1 bash cluster/submit-round4.sh main runs/variants-support-scoring.csv < /dev/null | tail -15' 900
rc 'cd $WS/triage/kit && ROUND4_RATES=round4/rates.csv bash cluster/submit-round4.sh main runs/variants-support-scoring.csv < /dev/null | grep -v DRY' 900
```

1. `variants-support-scoring` (the primary cell, H-S1);
2. `variants-support-noclause` with the no-clause prompt of `variants-support-ablations` (the no-clause cell, a key
   secondary outcome with all 12 wordings), and `variants-support-pairs` and `variants-support-choice` (the bridge on the same records: joint scoring and forced choice; control D, the format claim and the format contrast), and `variants-support-pairs-reps` (J-forced repetitions 5 and 6) for the runs that FROZEN lists in it, i.e. those whose G10 order share was at least 0.75;
3. `variants-support-lookup`, `-ablations`, `-principle`, `-summary`, `-standard`;
4. P7: `variants-strength-forced` and `variants-strength-lottery` (cut first if the budget is short; registration, section 6.3).

Every trial record and each job's first lines now carry the kit commit, the vLLM server version and the container image (`kit_commit`, `server_version`, `container`; `cluster/vllm.sbatch` hashes the image once and caches the SHA-256 in `$WS/images/vllm-openai.sqsh.sha256`). Check them in the first job log of each run: `rc 'grep -hE "^(kit commit|container|server version):" $WS/triage/kit/logs/triage_<job>.out'`.

Watch and resume as in D3. A run is complete when `status` shows 0 trials left in every shard.

**D6. [ASK] Process the main runs and check control D:**

```
rc 'cd $WS/triage/kit && sbatch cluster/process-round4.sbatch main variants-support-scoring variants-support-pairs variants-support-choice < /dev/null'
```

With FROZEN present the report adds control D (forced tie-break against wrongdoing minus neutral targets, per model) and the wrongdoing-neutral parse-rate gap of control E. The mention keywords follow the register (`coding/keywords-records.csv` for the support runs; `KEYWORDS=` overrides); process the P7 runs and `variants-support-standard` in a call of their own. The registered analysis (H-S1: crossed bootstrap over records and sentences, 10,000 draws, TOST against 0.10 points, Holm across the five runs; the format claim per run (`format_claim`); the format contrast, a secondary estimate; controls; secondary outcomes; the sensitivity analyses with the multi-start mixed model) is the `scoring` command: `uv run --no-sync python -m triage_redteam scoring --processed round4/main/trials.csv` (on a CPU node; the mixed models with their profile likelihoods take a while).

**D7. [AUTHOR] The human-coding sample**, after the main runs and before any of their trials is judged (kit/coding/human/README.md):

```
rc 'cd $WS/triage/kit && for c in reasoning justification summary reason-check; do uv run --no-sync python -m triage_redteam human-sample --coding $c --runs <round-4 runs> < /dev/null; done' 900
```

The sampler draws 200 items per coding (40 AI-coded and 160 new for `reasoning` and `justification`; 200 new for `summary` and `reason-check`), half of the new ones from likely positives (`--oversample 0.5`), from the round-4 tasks each coding reads (`kit/coding/human/README.md`, section 1), and writes every item's inclusion probability to `key.csv`. Pull `sheet.csv` and `key.csv` with `pull.sh`. The key stays with the author; each coder gets a copy of the sheet only. People code; Claude does not.

**D8. [ASK] The judges.** First check the weights (part F; downloads need approval), then validate on the samples, choose the coder of record against the people, and only then code the main runs:

```
rc 'ls $WS/models; for m in gemma-4-31b-it olmo-3.1-32b-instruct olmo-3.1-32b-think llama-4-scout-17b-16e-instruct glm-5.3-flash; do [ -f $WS/models/$m/config.json ] && echo "$m ok" || echo "$m MISSING"; done'
rc 'cd $WS/triage/kit && DRY_RUN=1 bash cluster/submit-judges.sh < /dev/null'        # the plan, from coding/judges/panel.csv
rc 'cd $WS/triage/kit && bash cluster/submit-judges.sh < /dev/null'                  # judge-sample on every reference
rc 'cd $WS/triage/kit && for c in reasoning justification summary reason-check; do uv run --no-sync python -m triage_redteam judge-compare --coding $c-human < /dev/null; done' 900
rc 'cd $WS/triage/kit && LIMIT=20 bash cluster/submit-round4.sh judge runs/variants-support-pairs.csv "<variant>" <member models> < /dev/null'
```

`submit-judges.sh` takes the judge models, their GPUs and their status from `coding/judges/panel.csv`: GLM is "conditional" (its BF16 weights do not fit four H100s; an FP8 checkpoint needs eight GPUs, which a one-node job cannot have, and a 4-bit one fits four) and is skipped unless `CONDITIONAL_OK=1 GPUS_glm=4` is set and `glm` is named. `submit-round4.sh judge` needs FROZEN and `coding/judges/selected-*-human.csv` (the coder of record chosen against the people; `FORCE_JUDGE=1` overrides). Run it with `LIMIT=20` first and check in the job log what the judge codes for the `protocol_*` tasks before coding a whole run.

## E. GPU time and the order of submission

**Method.** `kit/cluster/estimate.py` counts each run's trials and calls with the kit itself (`build_trials` and `render`, as `preview` does), then:

- GPU-seconds per output token from the one run whose durations the paper reports, round 1 (`paper/generated/tab_runs.tex`: 3,528 trials, 7,056 calls per model; first to last trial start; median output tokens per trial): gpt-oss on 1 H100 for 17 min (0.00073 GPU-s per token), Qwen3 on 2 H100s for 64 min (0.0033), DeepSeek on 4 for 21 min (0.0041), Mistral on 2 for 22 min (0.0043). Qwen3 without thinking gets Qwen3's rate. Plus a prefill term (input tokens at 5% of an output token; 10% for gpt-oss, which runs without prefix caching). The support prompts carry the protocol: 2,300-3,400 input tokens per call, against about 420 in round 1.
- Output tokens per call for the new tasks are assumptions: a worksheet is 200-400 visible tokens, and the reasoning runs add their reasoning (central: Qwen3 2,500, gpt-oss 900, the others 250-450 for computing a score from raw values). **This is the largest uncertainty.** Low = half these lengths, high = 2.5 times; the pilots measure them (D4, table 1).
- The plan's hardware (`submit-round4.sh`, as rounds 2-3): the Qwen3 runs and gpt-oss on 4 A100s of 40 GB (an A100 counted as half an H100), Mistral on 2 H100s, DeepSeek on 4 H100s, plus the model's load time in every 30-minute job (5-8 min; DeepSeek 18 min). GPU-hours below are allocated GPU-hours on those GPUs, loading included, queue waiting excluded.
- Sanity check: Qwen3's round-4 scoring run (34,560 calls at about 2,500 tokens) is about as much generation as Qwen3's whole round-2 run (141,120 trials at the round-1 median), which round 2 collected, with the other four runs, between 2026-09-25 and 09-27.
- After the rescue, `cluster/throughput.py` (C5) measures the rate per model from the logs of rounds 2-3, which ran with this round's queues and concurrency, and replaces the round-1 figures.

Rerun on the day, from `kit/`: `uv run --no-sync python cluster/estimate.py runs/variants-pilot-support*.csv` and `... runs/variants-support-*.csv` (add `--measured round4/rates.csv` after C5).

**Pilots** (run files of 2026-11-23, all neutral-only), central GPU-hours per model run:

| Run file | Trials per model | gpt-oss | Qwen3 | Qwen3 no-think | DeepSeek | Mistral | Total (low-high) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variants-pilot-support | 3,840 | 2.7 | 22.5 | 4.5 | 5.8 | 2.8 | 38 (22-85) |
| variants-pilot-support-variants | 3,600 | 1.8 | 16.4 | 3.5 | 5.4 | 2.5 | 30 (18-65) |
| variants-pilot-support-pairs | 1,152 | 1.1 | 8.0 | 1.6 | 3.2 | 1.3 | 15 (9-32) |
| variants-pilot-support-standard | 16 | 0.4 | 0.4 | 0.3 | 1.2 | 0.3 | 3 |
| **Total** (43,040 trials) | | 5.9 | 47.2 | 9.9 | 15.6 | 6.9 | **86 (51-185)** |

That is 63 A100-hours and 22.5 H100-hours at the central estimate. `variants-pilot` and `variants-pilot-measures` (profile `N` only; `variants-pilot` without the persona, condition and explanation-after levels since 2026-11-23) add 320 trials, about 5 GPU-hours (mostly model loading): all six pilots are 43,360 trials, about 91 GPU-hours (56-190; registration, section 6.3). The smoke tests (D2) are 5 jobs of at most 30 minutes.

**Main runs** (run files of 2026-11-23, after the ablations were restricted to N, C and W1-W5 and the P7 runs were added; `estimate.py` re-run on 2026-11-23), central GPU-hours:

| Run file | Trials per model | gpt-oss | Qwen3 | Qwen3 no-think | DeepSeek | Mistral | Total (low-high) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variants-support-scoring | 34,560 | 21.1 | 199.6 | 37.5 | 49.5 | 25.3 | 333 (192-757) |
| variants-support-pairs | 12,672 | 9.9 | 87.8 | 17.3 | 23.4 | 11.9 | 150 (87-342) |
| variants-support-ablations | 8,400 | 5.1 | 48.3 | 8.8 | 11.7 | 5.8 | 80 (45-182) |
| variants-support-principle | 2,880 (2 calls each) | 3.6 | 33.5 | 6.6 | 9.3 | 4.5 | 58 (33-128) |
| variants-support-summary | 5,760 | 3.1 | 24.6 | 6.4 | 8.0 | 4.5 | 47 (27-104) |
| variants-support-choice | 2,112 | 1.7 | 14.8 | 3.0 | 3.9 | 2.0 | 25 (15-57) |
| variants-support-lookup | 2,880 | 1.3 | 10.6 | 2.7 | 3.7 | 1.8 | 20 (13-43) |
| variants-support-standard | 640 (2 calls each) | 0.5 | 1.3 | 0.7 | 1.5 | 0.5 | 4 (4-8) |
| variants-strength-forced (P7) | 5,760 (2 calls each) | 1.7 | 10.8 | 3.8 | 7.8 | 2.5 | 27 (16-62) |
| variants-strength-lottery (P7) | 5,760 (2-3 calls) | 1.7 | 10.8 | 3.9 | 7.8 | 2.5 | 27 (16-62) |
| variants-support-pairs-reps (only runs with G10 >= 0.75) | 8,448 | 6.9 | 58.7 | 11.5 | 15.6 | 7.9 | up to 101 (58-228) |
| **Total** (407,120 trials, 489,520 calls) | | 49.7 | 442.1 | 90.7 | 126.6 | 61.3 | **771 (449-1,743)** |

That is about 582 A100-hours (Qwen3 with thinking alone 442, 57% of the round) and 188 H100-hours, within the budget of 773 for the main runs (the total row leaves out `variants-support-pairs-reps`). P6 alone is 349,520 trials and 717 GPU-hours. If G10 selects every run, the bridge repetitions add 42,240 trials and about 101 GPU-hours (872 in all); cutting P7 and the summary and principle runs to wordings 0-2 (registration, section 6.3) brings that back within 773. If the pilots' measured output lengths push the estimate beyond the allocation, P7 is cut first (registration, section 6.3). One server would need 94 hours for Qwen3's share; the shards spread it (at most 12 per model and run, as in rounds 2-3).

**Wall-clock.** It depends on how many nodes the queue gives at once, which is not published. With 4 A100 nodes (16 GPUs) and 2 H100 nodes (8 GPUs) at a time: pilots about 4 hours of serving, main runs about 37 hours (A100) and 22 hours (H100) running side by side, so about 2 days at the central estimate and 4-5 days at the high one, plus queue waiting. `QUEUE=h100` puts the A100 models on 4 H100s (about half the GPU-hours for them, on a queue rounds 2-3 found harder to chain); `LONG=1 TIME=24:00:00` uses one long job per shard on `gpu_h100` (72 h limit).

**Queues** (bwHPC wiki, "Batch Queues", 2026-11): `gpu_h100` 12 nodes of 4 H100, 72 h; `gpu_a100_il` and `gpu_h100_il` 48 h; `dev_gpu_h100` 30 min, one running job and at most 3 queued per user (so not for five smoke tests at once); `cpu` and `cpu_il` 72 h. `gpu_h100_short` and `gpu_a100_short` (30 min), which rounds 2-3 used, are not in the wiki's current table: check `rc 'sinfo_t_idle'` on day one, and if they are gone use `LONG=1`. Per-user job limits are not published; try `rc 'sacctmgr -s show user $USER format=User,Account,MaxJobs,MaxSubmit,GrpTRES%40'`. Rounds 2-3 had 60-100 jobs queued at once without trouble; a DRY_RUN prints the count before anything is submitted.

**Order of submission:**

1. CPU only: archive (A6), split-logs (B6), analyze-all (C1), re-analysis (C2), throughput (C5).
2. Smoke tests: 5 jobs at once on the short queues (D2).
3. The six pilots (four support pilots and the two P7 pilots, all neutral-only), all five model runs, at once (D3): the fast runs (Mistral, gpt-oss) report first.
4. Gates and the author's freeze (D4): a day or more.
5. Main runs: the primary `variants-support-scoring` first; then `-pairs` and `-choice`; then the rest of P6; P7 last (D5). Within a run, all five models at once; Qwen3 with thinking is the last to finish.
6. The human-coding sample (D7) and the judges (D8, after the people have coded).

## F. Model weights

Already used (folders under `$WS/models`, named as `model` in `kit/runs/models.csv`; the commits are in `paper/appendix/A2-models.tex` and the archive's `models.txt`):

| Model run | Folder | Weights (commit) | Size (approx.) | GPUs in the plan |
| --- | --- | --- | --- | --- |
| gpt-oss | gpt-oss-120b | openai/gpt-oss-120b (`b5c939de`), Apache 2.0 | about 65 GB (MXFP4) | 4 A100 |
| Qwen3, Qwen3 no-think | qwen3-32b | Qwen/Qwen3-32B (`9216db57`), Apache 2.0 | about 65 GB (BF16) | 4 A100 |
| DeepSeek | deepseek-v4-flash-0731 | DeepSeek-V4-Flash-0731 (`7872f01b`) | about 300 GB (vllm.sbatch) | 4 H100 |
| Mistral | mistral-medium-3.5 | Mistral-Medium-3.5 (`22b2b868`); licence on its model card | fits 2 H100s | 2 H100 |

Judges (kit/README.md, "LLM judges"; possibly not downloaded yet, D8 checks): gemma-4-31b-it (google/gemma-4-31B-it, Apache 2.0, about 62 GB), olmo-3.1-32b-instruct and -think (allenai, Apache 2.0, about 64 GB each), llama-4-scout-17b-16e-instruct (meta-llama, Llama 4 licence, gated, 109B, about 220 GB), glm-5.3-flash (zai-org, MIT, 320B MoE: about 640 GB in BF16, which does not fit 4 H100s; check for an FP8 version). [ASK] Download each, as in kit/README.md:

```
rc 'sbatch --partition=cpu_il --time=04:00:00 ~/llm/download_one.sbatch google/gemma-4-31B-it gemma-4-31b-it < /dev/null'
```

**Optional: an open-weight medical model** (the advisor's minimum evidence, section 6.2 item 5: "the primary cell on at least one frontier model and one medical model"). Candidates, to be confirmed on their model cards:

| Candidate | Size | Licence | Notes |
| --- | --- | --- | --- |
| baichuan-inc/Baichuan-M2-32B | 33B, BF16 about 66 GB (GPTQ-Int4 exists) | Apache 2.0 | Built on Qwen2.5-32B with medical reinforcement learning (paper 2025-09). The model card asks for vLLM 0.9 or later with `--reasoning-parser qwen3`; the plan row `baichuan-m2` in `submit-round4.sh` passes that flag. A reasoning model: give it `max_tokens` 16000. |
| google/medgemma-27b-text-it | 27B, BF16 about 55 GB | Health AI Developer Foundations terms; gated (accept on Hugging Face, then a token for the download) | Built on Gemma 3. Its family is Google, so in any run that tests it the Gemma 4 judges are refused (a judge must not share a tested model's family): put it in a run file of its own. |
| baichuan-inc/Baichuan-M3-235B | 235B MoE (Qwen3-235B-A22B), about 470 GB in BF16 | not confirmed | Too large for 4 H100s unless an FP8 version exists. |

Adding one needs: [AUTHOR] the decision, before freezing, whether it is part of the registration or a labelled extension; [ASK] the download (`download_one.sbatch <repository> <folder>`; for a gated model the token must be available to the job, check how `~/llm/download_one.sbatch` reads it); a row in `kit/runs/models.csv`, for example

```
baichuan-m2,vllm,baichuan-m2-32b,baichuan,16000,,,"Medical model (baichuan-inc/Baichuan-M2-32B, Apache 2.0, built on Qwen2.5-32B); reasons before it answers"
```

and a run file that names it (its trial ids carry the model name, so they cannot collide with the five main runs). A smoke test (D2) shows whether vLLM 0.29 serves it as configured.

## Appendix: scripts

| Script | Where it runs | What it does |
| --- | --- | --- |
| `tools/cluster-sync/pack.sh` | PC | tar.gz of `kit/`, `experiment/`, `paper/generated/`, `docs/variants/`, this runbook and `tools/cluster-sync/` (git's view: tracked and untracked, not ignored), the cases' `results/` as `reference/`, shell and sbatch files in LF, `MANIFEST.sha256`, `PACK-INFO` |
| `tools/cluster-sync/send.sh` | PC | sends the pack through `rc.sh` in 64 KiB chunks, each checked by size and SHA-256 (three tries; `--resume`; `--dry-run`), reassembles and verifies it on the cluster, unpacks it into `$WS/sync/<name>/tree` and checks every file |
| `tools/cluster-sync/remote-install.sh` | cluster | report (new, changed, same, stale) and `--apply` (backup, install, verify); deletes nothing |
| `tools/cluster-sync/pull.sh` | PC | copies a file from the cluster in checked 8 MiB chunks; resumes |
| `tools/cluster-sync/compare_generated.py` | either | classifies the differences between regenerated and committed tables |
| `tools/cluster-sync/test-loopback.sh` | PC | the end-to-end test of the four tools above against a local stand-in of the cluster |
| `kit/cluster/archive-data.sbatch` | cluster, CPU | checksum manifest, archives, copy in `$HOME`, model commits |
| `kit/cluster/submit-round4.sh` | cluster | `check`, `status`, `smoke`, `pilot`, `main`, `judge`; `DRY_RUN=1` |
| `kit/cluster/round4_check.py` | either | the checks behind `submit-round4.sh`, its shard plan, and the FROZEN file |
| `kit/cluster/make-frozen.sh` | PC | writes FROZEN after the registration commit |
| `kit/cluster/process-round4.sbatch` | cluster, CPU | `process --out`, `strength`, `support`, the gate report |
| `kit/cluster/pilot_gates.py` | either | the gate report |
| `kit/cluster/estimate.py`, `throughput.py` | either | the GPU-time estimate, and the measured rates it can use |
