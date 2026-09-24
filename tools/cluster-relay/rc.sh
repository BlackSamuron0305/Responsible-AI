#!/bin/bash
# Run commands on the cluster through the session that open.sh started, and print their output.
#   bash tools/cluster-relay/rc.sh 'squeue -u $USER' [timeout_seconds, default 120]
# Commands run in one long-lived remote bash, so a `cd` or `export` carries over to later calls.
RELAY_DIR=${RELAY_DIR:-$HOME/.uc3-relay}
id=$RANDOM$RANDOM; t=${2:-120}
start=$(wc -c < "$RELAY_DIR/out.log")
printf '%s\necho __END_%s__ $?\n' "$1" "$id" >> "$RELAY_DIR/cmds.sh"
for ((i = 0; i < t * 2; i++)); do
  if tail -c +$((start + 1)) "$RELAY_DIR/out.log" | grep -q "__END_${id}__"; then
    tail -c +$((start + 1)) "$RELAY_DIR/out.log" | sed "/__END_${id}__/q"; exit 0
  fi
  sleep 0.5
done
echo "[timeout after ${t}s; output so far:]"; tail -c +$((start + 1)) "$RELAY_DIR/out.log"; exit 1
