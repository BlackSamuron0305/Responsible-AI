# Cluster relay

A way to run commands on bwUniCluster when only a person can log in (every login needs a one-time code and a
password). Run both scripts from Git Bash.

| File | What it is |
| --- | --- |
| `open.sh` | Opens a window in which the user logs in (code, then password). The window then runs whatever `rc.sh` sends, and logs the output. |
| `rc.sh` | Sends commands to that window and prints their output: `bash tools/cluster-relay/rc.sh '<commands>' [timeout_s]`. |

The user must see `__LOGGED_IN__` in the window before `rc.sh` works. All commands share one remote shell, so a `cd`
carries over. If the window closes, open a new one and log in again.

Both scripts keep their state in `~/.uc3-relay` (set `RELAY_DIR` to change it). `../cluster-sync/` builds on them.
