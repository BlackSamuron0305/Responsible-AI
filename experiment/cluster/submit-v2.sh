#!/bin/bash
# Submit the Study 2 main run (config/study-v2.yaml). Each model's trials are split into a fixed number of
# shards, one log per shard in data/raw-v2/<model>.s<i>of<n>.jsonl; each shard runs as a self-continuing
# chain of jobs (cluster/vllm.sbatch). Any shard may run on any queue; every trial logs its node and GPU.
# Run from the experiment folder on a login node:
#   bash cluster/submit-v2.sh                  every model
#   bash cluster/submit-v2.sh qwen qwen-nothink  only these models
# Submitting again is safe: a chain whose shard is complete stops at once.
set -euo pipefail
CONFIG=config/study-v2.yaml
mkdir -p data/raw-v2 logs
H100="--partition=gpu_h100_short --time=00:30:00"
A100="--partition=gpu_a100_il --time=02:00:00"

# model    shards  GPUs  memory  queue for each shard (h = H100 short, a = A100)
PLAN="
qwen          12    2    240gb   hhhhhhhhaaaa
qwen-nothink   6    2    240gb   hhhhaa
gpt-oss        6    1    120gb   ${GPT_QUEUES:-hhhhhh}
mistral        6    2    240gb   ${MISTRAL_QUEUES:-hhhhhh}
deepseek       4    4    400gb   hhhh
"

wanted=" ${*:-qwen qwen-nothink gpt-oss mistral deepseek} "
while read -r name shards gpus mem queues; do
  [ -z "$name" ] || [[ "$wanted" != *" $name "* ]] && continue
  for ((i = 0; i < shards; i++)); do
    case ${queues:i:1} in
      a) queue=$A100; [ "$name" = mistral ] && gpus=4 && mem=400gb ;;  # 128B in bf16 needs 4 A100s
      *) queue=$H100 ;;
    esac
    opts="$queue --gres=gpu:$gpus --mem=$mem -J v2-$name-$i"
    CHAIN_LEFT=${CHAIN_LEFT:-40} CHAIN_OPTS="$opts" WORKERS=${WORKERS:-64} MAX_SEQS=${MAX_SEQS:-128} \
      sbatch $opts cluster/vllm.sbatch "$CONFIG" "$name" "data/raw-v2/$name.s${i}of${shards}.jsonl" "$i/$shards"
  done
done <<< "$PLAN"
