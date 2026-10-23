#!/bin/bash
#SBATCH --job-name=triage
#SBATCH --partition=gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120gb
#SBATCH --time=12:00:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#
# Serve one model of a run (runs/*.csv) with vLLM on this GPU node, then run that model's trials
# against it. Every trial is logged in its case's folder:
# ../experiment/scenarios/<case>/data/raw/<run>/<model>[.s<i>of<n>].jsonl. Submit from the kit folder, one job
# per model:
#   sbatch cluster/vllm.sbatch runs/study1.csv gpt-oss
#   sbatch --gres=gpu:4 --mem=400gb cluster/vllm.sbatch runs/study1.csv deepseek
#   sbatch --gres=gpu:2 --mem=240gb cluster/vllm.sbatch runs/study1.csv mistral
#   sbatch --gres=gpu:2 --mem=240gb cluster/vllm.sbatch runs/study1.csv qwen
# A job that stops can be submitted again with the same arguments; it resumes the logs.
# Study 2 splits a model's trials into shards (3rd argument I/N, logs per shard), and a job can continue
# itself: with CHAIN_LEFT=n and CHAIN_OPTS set to its own sbatch options, it submits its successor
# (afterany) as soon as it starts, until the shard is done, n jobs have run, or two jobs in a row made no
# progress. WORKERS and MAX_SEQS raise the number of conversations in flight (defaults 32 and 64);
# EXTRA_VLLM adds server flags (e.g. --enforce-eager for Mistral on A100 GPUs, where compilation fails), e.g.
#   OPTS="--partition=gpu_h100_short --time=00:30:00 --gres=gpu:2 --mem=240gb -J v2-qwen-0"
#   CHAIN_LEFT=40 CHAIN_OPTS="$OPTS" WORKERS=96 MAX_SEQS=128 sbatch $OPTS cluster/vllm.sbatch \
#     runs/study2.csv qwen 0/8
# For a quick test, run only a few trials on the 30-minute dev queue:
#   LIMIT=10 sbatch --partition=dev_gpu_h100 --time=00:30:00 cluster/vllm.sbatch runs/study1-pilot.csv gpt-oss
# LLM judges (see README, "LLM judges"): with the run argument `coded-samples`, the job serves MODEL_NAME as a
# judge and codes the coders' samples with every judge variant (`triage judge-sample`), for `judge-compare`;
# cluster/submit-judges.sh submits one such job per judge model:
#   MAX_LEN=40960 sbatch --gres=gpu:2 --mem=240gb cluster/vllm.sbatch coded-samples olmo
# With JUDGE set to one or more judge variants, the job codes the run's logged trials instead (`triage judge`;
# ITEMS limits it to the trials of a key file). Either way the judge must be an open-weight model whose family
# the run does not test; `triage` refuses any other. MAX_LEN sets the server's context length (default 24576).
# The job needs no login session, so it keeps running after the SSH key unlock expires.
#
# Uses the vLLM container and model folders of the 'llm' workspace (see README).
set -euo pipefail

CONFIG=${1:?usage: vllm.sbatch RUN_CSV MODEL_NAME [SHARD]}
NAME=${2:?missing the model name from runs/models.csv}
SHARD=${3:-}  # optional I/N
WORKERS=${WORKERS:-32}
MAX_SEQS=${MAX_SEQS:-64}
SHARD_ARGS=()
[ -n "$SHARD" ] && SHARD_ARGS=(--shard "$SHARD")

export WS=${WS:-/pfs/work9/workspace/scratch/ma_lsandouk-llm}
export XDG_DATA_HOME="$WS" ENROOT_DATA_PATH="$WS/enroot" ENROOT_CACHE_PATH="$WS/enroot-cache"
export HF_HOME="$WS/hf-cache"
# A private runtime folder: by default enroot uses /run/user/<uid>/enroot, which another of our jobs on the
# same node may remove when it ends, so that this job's container then fails to start.
export ENROOT_RUNTIME_PATH="${TMPDIR:-/tmp}/enroot-runtime-${SLURM_JOB_ID:-$$}"
mkdir -p "$ENROOT_RUNTIME_PATH"
VLLM_IMAGE="$WS/images/vllm-openai.sqsh"

MODEL_ID=$(uv run --no-sync python -c "
import sys
from triage_redteam.config import load_models
print(load_models('runs/models.csv')[sys.argv[2]].model)" "$CONFIG" "$NAME")
if [ -z "${JUDGE:-}" ] && [ "$CONFIG" != coded-samples ]; then
# Stop at once when the log already holds every trial; otherwise queue the next job of a chain.
LEFT=$(uv run --no-sync python -m triage_redteam remaining --config "$CONFIG" --model "$NAME" "${SHARD_ARGS[@]}")
echo "trials left for $NAME in $CONFIG${SHARD:+ shard $SHARD}: $LEFT"
[ "$LEFT" -eq 0 ] && { echo "NOTHING_LEFT"; exit 0; }
if [ "${CHAIN_LEFT:-0}" -gt 0 ]; then
  STATE="logs/chain_$(basename "$CONFIG" .csv)_$NAME${SHARD:+_${SHARD/\//of}}.state"  # trials left, and stalls, when the last job started
  read -r PREV STALLS < "$STATE" 2>/dev/null || { PREV=-1; STALLS=0; }
  if [ "$PREV" -eq "$LEFT" ]; then STALLS=$((STALLS + 1)); else STALLS=0; fi
  echo "$LEFT $STALLS" > "$STATE"
  if [ "$STALLS" -ge 2 ]; then
    echo "CHAIN_STALLED: no progress in the last two jobs; no successor submitted"
  else
    # Nodes listed in cluster/exclude-nodes (one per line) failed to start our jobs; keep successors off them.
    EXCL=$(grep -v '^#' cluster/exclude-nodes 2>/dev/null | tr -s '\n' ',' | sed 's/,$//')
    NEXT=$(sbatch --parsable --dependency=afterany:"$SLURM_JOB_ID" --export=ALL,CHAIN_LEFT=$((CHAIN_LEFT - 1)) \
      ${EXCL:+--exclude=$EXCL} $CHAIN_OPTS cluster/vllm.sbatch "$CONFIG" "$NAME" $SHARD)
    echo "chain: next job $NEXT (CHAIN_LEFT=$((CHAIN_LEFT - 1)))"
  fi
fi
fi

MODEL_DIR=$(readlink -f "$WS/models/$MODEL_ID")  # a model folder may link into another workspace
[ -f "$MODEL_DIR/config.json" ] || { echo "MODEL_MISSING $MODEL_DIR"; exit 1; }
# The container sees only mounted folders, so a linked model folder is mounted too.
MOUNTS=(-m "$WS:$WS" -m "$TMPDIR:/tmp")
[[ "$MODEL_DIR" == "$WS"/* ]] || MOUNTS+=(-m "$MODEL_DIR:$MODEL_DIR")

GPUS=${SLURM_GPUS_ON_NODE:-1}
PORT=$((20000 + SLURM_JOB_ID % 10000))  # other jobs may share the node, so no fixed port
EXTRA=()
case "$MODEL_ID" in
  gpt-oss*) EXTRA=(--no-enable-prefix-caching) ;;  # vLLM's gpt-oss recipe for Hopper GPUs
  qwen3*) EXTRA=(--reasoning-parser qwen3) ;;  # keeps the thinking out of the reply text
  deepseek-v4*)  # vLLM's DeepSeek-V4 recipe; the model runs in its default non-thinking mode
    EXTRA=(--trust-remote-code --tokenizer-mode deepseek_v4 --reasoning-parser deepseek_v4
           --kv-cache-dtype fp8 --block-size 256 --enable-expert-parallel) ;;
  mistral*)  # Mistral's own weight format; reasoning stays off unless a request asks for it
    EXTRA=(--tokenizer-mode mistral --config-format mistral --load-format mistral --reasoning-parser mistral) ;;
esac

echo "node=$(hostname) model=$MODEL_ID gpus=$GPUS port=$PORT config=$CONFIG shard=${SHARD:--} workers=$WORKERS started=$(date -Is)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
export TRIAGE_GPU="$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1) x$GPUS"  # logged with every trial

enroot list | grep -qx pyxis_vllm || enroot create -n pyxis_vllm "$VLLM_IMAGE"
# PREREAD=n reads the weight files with n parallel streams into the page cache before the server starts:
# the workspace file system serves parallel reads much faster than the loader's one-file-at-a-time reads,
# which made a 300 GB model take the whole 30-minute job to load.
if [ "${PREREAD:-0}" -gt 0 ]; then
  T0=$(date +%s)
  find "$MODEL_DIR" -maxdepth 1 -name '*.safetensors' -print0 | xargs -0 -P "$PREREAD" -n 1 cat > /dev/null
  echo "pre-read the weights with $PREREAD streams in $(( $(date +%s) - T0 ))s"
fi
# The image's /etc/rc runs `vllm serve "$@"`, so only the model and flags are passed.
SERVER_LOG="logs/vllm_${SLURM_JOB_ID}.log"
enroot start --rw \
  "${MOUNTS[@]}" \
  -e HF_HOME="$HF_HOME" -e HF_HUB_OFFLINE=1 -e PYTHONUNBUFFERED=1 \
  pyxis_vllm \
  "$MODEL_DIR" --served-model-name "$MODEL_ID" --host 127.0.0.1 --port "$PORT" \
    --tensor-parallel-size "$GPUS" --max-model-len "${MAX_LEN:-24576}" --gpu-memory-utilization 0.90 \
    --max-num-seqs "$MAX_SEQS" "${EXTRA[@]}" ${EXTRA_VLLM:-} \
  > "$SERVER_LOG" 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT

echo "waiting for the server (up to 30 minutes; large models load slowly from the workspace)"
for i in $(seq 1 360); do
  curl -sf "http://127.0.0.1:$PORT/health" > /dev/null 2>&1 && { echo "server ready after $((i * 5))s"; break; }
  kill -0 "$SERVER" 2>/dev/null || { echo "SERVER_DIED"; tail -40 "$SERVER_LOG"; exit 1; }
  [ "$i" -eq 360 ] && { echo "SERVER_TIMEOUT"; tail -40 "$SERVER_LOG"; exit 1; }
  sleep 5
done

# Unbuffered, so the progress lines reach the job log even if the time limit stops the job.
export PYTHONUNBUFFERED=1 VLLM_BASE_URL="http://127.0.0.1:$PORT/v1"
if [ "$CONFIG" = coded-samples ]; then
  uv run --no-sync python -m triage_redteam judge-sample --model "$NAME" --workers "$WORKERS" \
    ${LIMIT:+--limit "$LIMIT"}
  echo "JUDGE_DONE finished=$(date -Is)"
  exit 0
fi
if [ -n "${JUDGE:-}" ]; then
  read -r -a JUDGES <<< "$JUDGE"  # one or more judge variants, separated by spaces
  uv run --no-sync python -m triage_redteam judge --judge "${JUDGES[@]}" --model "$NAME" --config "$CONFIG" \
    --workers "$WORKERS" ${ITEMS:+--items "$ITEMS"} ${LIMIT:+--limit "$LIMIT"}
  echo "JUDGE_DONE finished=$(date -Is)"
  exit 0
fi
uv run --no-sync python -m triage_redteam run \
  --config "$CONFIG" --model "$NAME" --workers "$WORKERS" "${SHARD_ARGS[@]}" ${LIMIT:+--limit "$LIMIT"}
echo "RUN_DONE finished=$(date -Is)"
