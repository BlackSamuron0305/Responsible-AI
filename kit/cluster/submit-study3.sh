#!/bin/bash
# Submit the Study 3 main run (runs/study3.csv): the same five model runs and queues as Study 2
# (cluster/submit-study2.sh), with fewer shards for the smaller design. Logs per case and shard in
# ../experiment/scenarios/<case>/data/raw/study3/<model>.s<i>of<n>.jsonl. Run from the kit folder on a login node:
#   bash cluster/submit-study3.sh                every model
#   bash cluster/submit-study3.sh deepseek       only these models
# Submitting again is safe: a job whose shard is complete exits at once.
set -euo pipefail
CONFIG=runs/study3.csv
mkdir -p logs
EXCL=$(grep -v '^#' cluster/exclude-nodes 2>/dev/null | tr -s '\n' ',' | sed 's/,$//')
H100="--partition=gpu_h100_short --time=00:30:00 ${EXCL:+--exclude=$EXCL}"
A100="--partition=gpu_a100_short --time=00:30:00"

# model         shards queue GPUs memory  workers seqs  jobs extra
PLAN="
qwen              4    a100   4   360gb    64     128    0
qwen-nothink      2    a100   4   360gb    64     128    0
gpt-oss           3    a100   4   360gb    64     128    0
mistral           2    h100   2   240gb   192     256    4
deepseek          2    h100   4   700gb   256     320    5    prefetch
"

wanted=" ${*:-qwen qwen-nothink gpt-oss mistral deepseek} "
while read -r name shards queue gpus mem workers seqs jobs extra; do
  [ -z "$name" ] || [[ "$wanted" != *" $name "* ]] && continue
  q=$([ "$queue" = a100 ] && echo "$A100" || echo "$H100")
  env=(WORKERS="$workers" MAX_SEQS="$seqs")
  [ "${extra:-}" = prefetch ] && env+=(PREREAD=16 EXTRA_VLLM="--safetensors-load-strategy prefetch")
  for ((i = 0; i < shards; i++)); do
    opts="$q --gres=gpu:$gpus --mem=$mem -J v3-$name-$i"
    args=(cluster/vllm.sbatch "$CONFIG" "$name" "$i/$shards")
    if [ "$jobs" -eq 0 ]; then  # a self-continuing chain
      env "${env[@]}" CHAIN_LEFT=40 CHAIN_OPTS="$opts" sbatch $opts "${args[@]}"
    else  # a fixed sequence
      prev=""
      for ((j = 0; j < jobs; j++)); do
        prev=$(env "${env[@]}" CHAIN_LEFT=0 sbatch --parsable ${prev:+--dependency=afterany:$prev} $opts "${args[@]}")
      done
      echo "$name shard $i: $jobs jobs, last $prev"
    fi
  done
done <<< "$PLAN"
