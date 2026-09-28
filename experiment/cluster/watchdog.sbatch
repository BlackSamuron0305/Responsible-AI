#!/bin/bash
#SBATCH --job-name=watchdog
#SBATCH --partition=cpu_il
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2gb
#SBATCH --time=16:00:00
#SBATCH --output=logs/%x_%j.out
#
# Keeps the study chains moving while nobody is logged in: every 10 minutes it releases our jobs that
# Slurm held after a failed start ("user env retrieval failed ... held") and logs the queue. It submits
# nothing new, so a chain that stopped on purpose (CHAIN_STALLED) stays stopped.
#   sbatch cluster/watchdog.sbatch
set -uo pipefail
while true; do
  held=$(squeue -u "$USER" -h -o '%i %r' | grep -iE 'held' | cut -d' ' -f1 | tr '\n' ',' | sed 's/,$//')
  [ -n "$held" ] && scontrol release "$held" && echo "$(date -Is) released $held"
  echo "$(date -Is) running: $(squeue -u "$USER" -h -t R -o %j | sort | tr '\n' ' ')"
  mine=$(squeue -u "$USER" -h -o %j | grep -cE '^v(2|3|3b)-')
  [ "$mine" -eq 0 ] && { echo "$(date -Is) no study jobs left; stopping"; exit 0; }
  sleep 600
done
