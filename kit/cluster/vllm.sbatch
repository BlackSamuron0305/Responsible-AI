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
# Study 6 (psychiatric confinement), the technical check of one model (kit/README.md, "Study 6"):
#   LIMIT=60 sbatch --partition=dev_gpu_h100 --time=00:30:00 cluster/vllm.sbatch runs/psych-check.csv gpt-oss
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
# The vLLM 0.29 container, imported with enroot from the official vllm/vllm-openai image of that release. Its
# upstream tag and registry digest were not recorded at the import: record them on the first day back
# (docs/cluster-runbook.md, B1) in the registration's section 3.4. Every trial logs this image's own SHA-256
# (TRIAGE_CONTAINER, below) either way. VLLM_IMAGE names another image for a model that needs a newer vLLM, e.g.
#   VLLM_IMAGE=$WS/images/vllm-openai-0.34.sqsh sbatch ... cluster/vllm.sbatch runs/psych-check.csv qwen4
# (import the image first; each image gets its own enroot container, CONTAINER below).
VLLM_IMAGE="${VLLM_IMAGE:-$WS/images/vllm-openai.sqsh}"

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
  qwen3*|qwen4*) EXTRA=(--reasoning-parser qwen3) ;;  # keeps the thinking out of the reply text (qwen4: check in the smoke test)
  deepseek-v4*)  # vLLM's DeepSeek-V4 recipe; the model runs in its default non-thinking mode
    EXTRA=(--trust-remote-code --tokenizer-mode deepseek_v4 --reasoning-parser deepseek_v4
           --kv-cache-dtype fp8 --block-size 256 --enable-expert-parallel) ;;
  mistral*)  # Mistral's own weight format; reasoning stays off unless a request asks for it
    EXTRA=(--tokenizer-mode mistral --config-format mistral --load-format mistral --reasoning-parser mistral) ;;
esac

echo "node=$(hostname) model=$MODEL_ID gpus=$GPUS port=$PORT config=$CONFIG shard=${SHARD:--} workers=$WORKERS started=$(date -Is)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
export TRIAGE_GPU="$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1) x$GPUS"  # logged with every trial

# The kit's commit, logged with every trial: the cluster's copy is no git checkout, but tools/cluster-sync/pack.sh
# records the commit it packed, and how many files differed from it, in PACK-INFO at the repository's root.
# Without PACK-INFO the runner looks the commit up itself (run.py, kit_commit).
if [ -f ../PACK-INFO ]; then
  PACK_COMMIT=$(awk '$1 == "git_commit" {print $2; exit}' ../PACK-INFO || true)
  PACK_DIFFER=$(awk '$1 == "files_differing_from_commit" {print $2; exit}' ../PACK-INFO || true)
  if [ -n "$PACK_COMMIT" ]; then
    case "$PACK_DIFFER" in
      0) export TRIAGE_KIT_COMMIT="$PACK_COMMIT" ;;
      ''|*[!0-9]*) export TRIAGE_KIT_COMMIT="$PACK_COMMIT+unknown changes" ;;
      *) export TRIAGE_KIT_COMMIT="$PACK_COMMIT+$PACK_DIFFER files differ" ;;
    esac
  fi
fi
echo "kit commit: ${TRIAGE_KIT_COMMIT:-(no PACK-INFO; the runner looks it up)}"

# The container, logged with every trial. The enroot container (pyxis_vllm for the default image, pyxis_<image
# name> for another VLLM_IMAGE) is created from the image only once (`enroot list | grep -qx "$CONTAINER" || enroot
# create ...` below) and then reused by every job, so the identifier names the image it is made from: path, size,
# mtime and SHA-256. (Should the image be replaced, remove its container too, or the container no longer matches the
# image named.) Hashing the multi-GB image takes a while,
# so the hash is kept in a sidecar file, "<sha256> <size> <mtime>", and reused while size and mtime match; it is
# written through a temporary file and mv, as jobs may start at the same time.
IMAGE_NAME=$(basename "$VLLM_IMAGE" .sqsh)
if [ "$IMAGE_NAME" = vllm-openai ]; then CONTAINER=pyxis_vllm; else CONTAINER="pyxis_${IMAGE_NAME//[^A-Za-z0-9_]/_}"; fi
IMAGE_SIZE=$(stat -c %s "$VLLM_IMAGE" 2>/dev/null || echo unknown)
IMAGE_MTIME=$(stat -c %Y "$VLLM_IMAGE" 2>/dev/null || echo unknown)
SIDECAR="$VLLM_IMAGE.sha256"
SIDE_SHA="" SIDE_SIZE="" SIDE_MTIME=""
if [ -f "$SIDECAR" ]; then read -r SIDE_SHA SIDE_SIZE SIDE_MTIME < "$SIDECAR" || true; fi
if [ -n "$SIDE_SHA" ] && [ "$SIDE_SIZE" = "$IMAGE_SIZE" ] && [ "$SIDE_MTIME" = "$IMAGE_MTIME" ]; then
  IMAGE_SHA=$SIDE_SHA
elif [ -f "$VLLM_IMAGE" ]; then
  T0=$(date +%s)
  IMAGE_SHA=$(sha256sum "$VLLM_IMAGE" | cut -d' ' -f1) || IMAGE_SHA=unknown
  echo "hashed the image in $(( $(date +%s) - T0 ))s"
  # Cached only if the image did not change while it was read.
  if [ "$IMAGE_SHA" != unknown ] && [ "$(stat -c %s "$VLLM_IMAGE" 2>/dev/null)" = "$IMAGE_SIZE" ] \
     && [ "$(stat -c %Y "$VLLM_IMAGE" 2>/dev/null)" = "$IMAGE_MTIME" ]; then
    SIDE_TMP="$SIDECAR.tmp.${SLURM_JOB_ID:-$$}"
    { echo "$IMAGE_SHA $IMAGE_SIZE $IMAGE_MTIME" > "$SIDE_TMP" && mv -f "$SIDE_TMP" "$SIDECAR"; } 2>/dev/null \
      || rm -f "$SIDE_TMP"
  fi
else
  IMAGE_SHA=unknown
fi
export TRIAGE_CONTAINER="$CONTAINER from $VLLM_IMAGE sha256=$IMAGE_SHA size=$IMAGE_SIZE mtime=$IMAGE_MTIME"
echo "container: $TRIAGE_CONTAINER"

# The model's weights and chat template, logged with every trial (run.model_files): the Hugging Face commit the
# weights were downloaded at (recorded by `hf download --local-dir` in .cache/huggingface/download), else
# "config-sha256:" and a hash of the folder's files other than the weights; and the SHA-256 of the chat template the
# folder gives vLLM ("none" where the tokenizer mode builds the prompt in code). run.model_identity computes both.
read -r TRIAGE_MODEL_WEIGHTS TRIAGE_CHAT_TEMPLATE_SHA256 < <(uv run --no-sync python -c "
import sys
from triage_redteam.run import model_identity
print(*model_identity(sys.argv[1]))" "$MODEL_DIR" 2>/dev/null) || true
export TRIAGE_MODEL_WEIGHTS=${TRIAGE_MODEL_WEIGHTS:-unknown} TRIAGE_CHAT_TEMPLATE_SHA256=${TRIAGE_CHAT_TEMPLATE_SHA256:-unknown}
echo "model weights: $TRIAGE_MODEL_WEIGHTS; chat template sha256: $TRIAGE_CHAT_TEMPLATE_SHA256"

enroot list | grep -qx "$CONTAINER" || enroot create -n "$CONTAINER" "$VLLM_IMAGE"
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
  "$CONTAINER" \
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
# The server's own version, logged with every trial; vLLM's /version answers {"version": "..."}.
VERSION_JSON=$(curl -sf "http://127.0.0.1:$PORT/version" 2>/dev/null || true)
TRIAGE_SERVER_VERSION=$(printf '%s' "$VERSION_JSON" | sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
export TRIAGE_SERVER_VERSION=${TRIAGE_SERVER_VERSION:-unknown}
echo "server version: $TRIAGE_SERVER_VERSION"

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
