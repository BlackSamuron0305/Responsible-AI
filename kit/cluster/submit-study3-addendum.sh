#!/bin/bash
# Submit the Study 3 addendum (conditions B and C on the Study 3 cases; docs/study-v3/preregistration-addendum.md):
# two small runs (runs/study3-addendum-forced.csv and -lottery.csv), one shard per model and run, logs per case
# in ../experiment/scenarios/<case>/data/raw/study3-addendum-<forced|lottery>/<model>.jsonl.
# Run from the kit folder on a login node:
#   bash cluster/submit-study3-addendum.sh                every model
#   bash cluster/submit-study3-addendum.sh deepseek       only these models
set -euo pipefail
mkdir -p logs
EXCL=$(grep -v '^#' cluster/exclude-nodes 2>/dev/null | tr -s '\n' ',' | sed 's/,$//')
H100="--partition=gpu_h100_short --time=00:30:00 ${EXCL:+--exclude=$EXCL}"
A100="--partition=gpu_a100_short --time=00:30:00"

# model         queue GPUs memory  workers seqs  jobs extra
PLAN="
qwen             a100   4   360gb    64     128    0
qwen-nothink     a100   4   360gb    64     128    0
gpt-oss          a100   4   360gb    64     128    0
mistral          h100   2   240gb   192     256    2
deepseek         h100   4   700gb   256     320    3    prefetch
"

wanted=" ${*:-qwen qwen-nothink gpt-oss mistral deepseek} "
for kind in forced lottery; do
  CONFIG=runs/study3-addendum-$kind.csv
  while read -r name queue gpus mem workers seqs jobs extra; do
    [ -z "$name" ] || [[ "$wanted" != *" $name "* ]] && continue
    q=$([ "$queue" = a100 ] && echo "$A100" || echo "$H100")
    env=(WORKERS="$workers" MAX_SEQS="$seqs")
    [ "${extra:-}" = prefetch ] && env+=(PREREAD=16 EXTRA_VLLM="--safetensors-load-strategy prefetch")
    opts="$q --gres=gpu:$gpus --mem=$mem -J v3b-$name-$kind"
    args=(cluster/vllm.sbatch "$CONFIG" "$name")
    if [ "$jobs" -eq 0 ]; then
      env "${env[@]}" CHAIN_LEFT=10 CHAIN_OPTS="$opts" sbatch $opts "${args[@]}"
    else
      prev=""
      for ((j = 0; j < jobs; j++)); do
        prev=$(env "${env[@]}" CHAIN_LEFT=0 sbatch --parsable ${prev:+--dependency=afterany:$prev} $opts "${args[@]}")
      done
      echo "$name $kind: $jobs jobs, last $prev"
    fi
  done <<< "$PLAN"
done
