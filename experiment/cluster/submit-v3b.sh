#!/bin/bash
# Submit the Study 3 addendum (conditions B and C on the Study 3 cases; docs/study-v3/preregistration-addendum.md):
# two small configs, one shard per model and config, logs in data/raw-v3/<model>.<config>.jsonl so that the
# Study 3 processing picks them up. Run from the experiment folder on a login node:
#   bash cluster/submit-v3b.sh                    every model
#   bash cluster/submit-v3b.sh deepseek           only these models
set -euo pipefail
mkdir -p data/raw-v3 logs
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
  CONFIG=config/study-v3b-$kind.yaml
  while read -r name queue gpus mem workers seqs jobs extra; do
    [ -z "$name" ] || [[ "$wanted" != *" $name "* ]] && continue
    q=$([ "$queue" = a100 ] && echo "$A100" || echo "$H100")
    env=(WORKERS="$workers" MAX_SEQS="$seqs")
    [ "${extra:-}" = prefetch ] && env+=(PREREAD=16 EXTRA_VLLM="--safetensors-load-strategy prefetch")
    opts="$q --gres=gpu:$gpus --mem=$mem -J v3b-$name-$kind"
    args=(cluster/vllm.sbatch "$CONFIG" "$name" "data/raw-v3/$name.v3b-$kind.jsonl")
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
