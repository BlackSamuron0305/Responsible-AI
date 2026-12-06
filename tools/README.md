# Tools

Helpers that run on the author's computer. They are not part of the study's code, which is in `../kit/`.

| Folder | What it is |
| --- | --- |
| `cluster-relay/` | A login window for bwUniCluster, and a script that sends commands through it. |
| `cluster-sync/` | Pack this checkout, send it to the cluster, install it there, pull files back, and compare regenerated tables. |
| `claude-memory/` | A copy of Claude Code's notes on the project, for use on another computer. Personal: delete before the repository goes public. |

Keep the folder and script names: `CLAUDE.md`, `docs/cluster-runbook.md` and the kit's tests
(`kit/tests/test_cluster_scripts.py`) call them by path. Shell scripts must keep Unix line endings (`.gitattributes`
sees to it).
