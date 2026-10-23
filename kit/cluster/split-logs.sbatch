#!/bin/bash
#SBATCH --job-name=split-logs
#SBATCH --partition=cpu_il
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8gb
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x_%j.out
#
# One-off: copy the logs written before the case folders existed (one file per model and shard, every case
# mixed) into each case's data/raw/<run>/, byte for byte (`triage split-logs`). The old logs stay where they
# are; delete them once `process` and `analyze` reproduce the results. Run from the kit folder:
#   sbatch cluster/split-logs.sbatch [OLD_DATA_DIR]   (default ../experiment/data, the old layout's data folder)
# split-logs never appends to a log, so a second run stops at the first log it has already copied.
set -euo pipefail
OLD=${1:-../experiment/data}
shopt -s nullglob
split() {
  local run=$1
  shift
  [ $# -gt 0 ] || { echo "$run: no old logs"; return 0; }
  echo "== $run: $*"
  uv run --no-sync python -m triage_redteam split-logs --config "runs/$run.csv" "$@"
}
echo "node=$(hostname) old=$OLD started=$(date -Is)"
split study1 "$OLD"/raw/*.jsonl
split study2 "$OLD"/raw-v2/*.jsonl
split study3 "$OLD"/raw-v3/*.s*of*.jsonl
split study3-addendum-forced "$OLD"/raw-v3/*.v3b-forced.jsonl
split study3-addendum-lottery "$OLD"/raw-v3/*.v3b-lottery.jsonl
split study1-pilot "$OLD"/pilot/*.jsonl
split study2-pilot "$OLD"/pilot-v2/*.jsonl
echo "SPLIT_DONE finished=$(date -Is)"
