#!/bin/bash
# Submit the Study 2 main run (config/study-v2.yaml): each model's trials split into shards, one log per
# shard in data/raw-v2/, each shard a self-continuing chain of 30-minute jobs on the short H100 queue
# (see cluster/vllm.sbatch). Run from the experiment folder on a login node:  bash cluster/submit-v2.sh
# Submitting again is safe: a chain whose shard is complete stops at once.
set -euo pipefail
CONFIG=config/study-v2.yaml
mkdir -p data/raw-v2 logs

submit() {  # model name, shards, GPUs, memory
  local name=$1 shards=$2 gpus=$3 mem=$4
  for ((i = 0; i < shards; i++)); do
    local opts="--partition=gpu_h100_short --time=00:30:00 --gres=gpu:$gpus --mem=$mem -J v2-$name-$i"
    CHAIN_LEFT=${CHAIN_LEFT:-30} CHAIN_OPTS="$opts" WORKERS=${WORKERS:-64} MAX_SEQS=${MAX_SEQS:-128} \
      sbatch $opts cluster/vllm.sbatch "$CONFIG" "$name" "data/raw-v2/$name.s${i}of${shards}.jsonl" "$i/$shards"
  done
}

submit qwen 8 2 240gb
submit gpt-oss 4 1 120gb
submit mistral 4 2 240gb
submit deepseek 3 4 400gb
submit qwen-nothink 4 2 240gb
