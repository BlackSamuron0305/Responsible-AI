# Cluster sync

Moves the kit to bwUniCluster and files back, through the relay window (`../cluster-relay/`), with a checksum at
every step. The order of use is in `docs/cluster-runbook.md` (parts B and C). Run the shell scripts from Git Bash.

| File | What it is |
| --- | --- |
| `pack.sh` | Packs what the cluster needs (`kit/`, `experiment/`, `paper/generated/`, `docs/variants/`, `docs/cluster-runbook.md`, this folder) into one archive with a checksum list. |
| `send.sh` | Sends a pack to the cluster in chunks, checks each chunk, and unpacks it there. `--resume` continues a broken transfer. |
| `remote-install.sh` | Runs on the cluster. Compares an unpacked pack with the checkout, and installs it with `--apply` (after a backup). Never deletes anything. |
| `pull.sh` | Copies one small or medium file from the cluster to this computer, in checked chunks. |
| `compare_generated.py` | Compares regenerated tables with the committed ones: same, only numbers differ, filled in, or text differs. |
| `test-loopback.sh` | Tests all of the above on this computer, with a local shell standing in for the cluster. Prints `LOOPBACK_OK`. |

Keep the file names: the runbook and the kit's tests use them. After changing a script here, run
`bash tools/cluster-sync/test-loopback.sh`. For large data (gigabytes), do not use the relay; see
`docs/data-archive.md`.
