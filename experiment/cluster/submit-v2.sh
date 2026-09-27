#!/bin/bash
# Submit the Study 2 main run (config/study-v2.yaml), as it was run in September 2026. Each model's trials
# are split into a fixed number of shards, one log per shard in data/raw-v2/<model>.s<i>of<n>.jsonl, and every
# trial logs its node and GPU. Run from the experiment folder on a login node:
#   bash cluster/submit-v2.sh                    every model
#   bash cluster/submit-v2.sh deepseek           only these models
# Submitting again is safe: a job whose shard is complete exits at once.
#
# Two ways to keep a shard going across 30-minute jobs (see cluster/vllm.sbatch):
#   - a chain: each job submits its successor (used on the A100 queue);
#   - a sequence: JOBS jobs submitted here with afterany dependencies. Used on the H100 queue, where
#     successors submitted from inside a job repeatedly failed to start ("user env retrieval failed").
# Nodes listed in cluster/exclude-nodes are avoided.
set -euo pipefail
CONFIG=config/study-v2.yaml
mkdir -p data/raw-v2 logs
EXCL=$(grep -v '^#' cluster/exclude-nodes 2>/dev/null | tr -s '\n' ',' | sed 's/,$//')
H100="--partition=gpu_h100_short --time=00:30:00 ${EXCL:+--exclude=$EXCL}"
A100="--partition=gpu_a100_short --time=00:30:00"  # A100 40 GB nodes; Mistral's FP8 kernels need H100s

# model         shards queue GPUs memory  workers seqs  jobs extra
PLAN="
qwen             12    a100   4   360gb    64     128    0
qwen-nothink      6    a100   4   360gb    64     128    0
gpt-oss           6    a100   4   360gb    64     128    0
mistral           6    h100   2   240gb   192     256    5
deepseek          4    h100   4   700gb   256     320    6    prefetch
"

wanted=" ${*:-qwen qwen-nothink gpt-oss mistral deepseek} "
while read -r name shards queue gpus mem workers seqs jobs extra; do
  [ -z "$name" ] || [[ "$wanted" != *" $name "* ]] && continue
  q=$([ "$queue" = a100 ] && echo "$A100" || echo "$H100")
  env=(WORKERS="$workers" MAX_SEQS="$seqs")
  # DeepSeek-V4-Flash (300 GB): read the weights in parallel first and let vLLM prefetch them, otherwise
  # loading from the workspace can take the whole job.
  [ "${extra:-}" = prefetch ] && env+=(PREREAD=16 EXTRA_VLLM="--safetensors-load-strategy prefetch")
  for ((i = 0; i < shards; i++)); do
    opts="$q --gres=gpu:$gpus --mem=$mem -J v2-$name-$i"
    args=(cluster/vllm.sbatch "$CONFIG" "$name" "data/raw-v2/$name.s${i}of${shards}.jsonl" "$i/$shards")
    if [ "$jobs" -eq 0 ]; then  # a self-continuing chain
      env "${env[@]}" CHAIN_LEFT=80 CHAIN_OPTS="$opts" sbatch $opts "${args[@]}"
    else  # a fixed sequence
      prev=""
      for ((j = 0; j < jobs; j++)); do
        prev=$(env "${env[@]}" CHAIN_LEFT=0 sbatch --parsable ${prev:+--dependency=afterany:$prev} $opts "${args[@]}")
      done
      echo "$name shard $i: $jobs jobs, last $prev"
    fi
  done
done <<< "$PLAN"
