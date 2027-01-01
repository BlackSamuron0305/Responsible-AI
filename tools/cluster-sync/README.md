# Cluster sync

Moves files to bwUniCluster and back through the relay window (`../cluster-relay/`), with a checksum at every step.
Run the scripts from Git Bash.

| File | What it is |
| --- | --- |
| `send.sh` | Sends a `.tar.gz` (with a `MANIFEST.sha256` inside) to the cluster in chunks, checks each chunk, and unpacks it there. `--resume` continues a broken transfer. |
| `pull.sh` | Copies one small or medium file from the cluster to this computer, in checked chunks. |

For anything beyond a few hundred megabytes, the relay is slow; use the author's own transfer (scp or WinSCP with
the one-time code).
