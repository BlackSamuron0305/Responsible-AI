#!/bin/bash
#SBATCH --job-name=dose
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=120gb
#SBATCH --time=00:30:00
#SBATCH --exclude=uc3n088,uc3n089,uc3n107
#SBATCH --output=logs/%x_%j.out
#
# One job = one plan and one model: start the model's vLLM server on this GPU node, then send the plan's calls that
# have no reply yet (run/runner.py). Submit from the project folder on the cluster ($WS/dose), naming the partition:
#   sbatch -p dev_gpu_h100 run/job.sbatch pilot mistral
#   LIMIT=10 sbatch -p dev_gpu_h100 run/job.sbatch pilot gemma        smoke test: 10 calls only
# A job stopped by its time limit loses only the calls in flight: submit it again, or queue several with
# run/submit.sh, and it continues. All three models fit on one H100 (94 GB) or one A100 80 GB; on the A100 40 GB nodes
# (gpu_a100_short) give two or four GPUs (--gres=gpu:N, or GPUS=N with submit.sh): the server splits the model over them.
#
# Adapted from the job script of the author's earlier psychiatric design (container setup, server start and health wait,
# image hash), cut down to what this study needs. The nodes excluded above failed jobs of that study at launch.
set -euo pipefail
PLAN=${1:?usage: sbatch run/job.sbatch PLAN MODEL}
NAME=${2:?usage: sbatch run/job.sbatch PLAN MODEL}
WORKERS=${WORKERS:-64}

export WS=${WS:-/pfs/work9/workspace/scratch/${USER}-llm}  # the workspace `llm` of whoever runs the job
export XDG_DATA_HOME="$WS" ENROOT_DATA_PATH="$WS/enroot" ENROOT_CACHE_PATH="$WS/enroot-cache" HF_HOME="$WS/hf-cache"
# A private runtime folder: another of our jobs on the same node could otherwise remove the shared one when it ends.
export ENROOT_RUNTIME_PATH="${TMPDIR:-/tmp}/enroot-runtime-${SLURM_JOB_ID:-$$}"
mkdir -p "$ENROOT_RUNTIME_PATH" logs locks

# Jobs for the same plan and model may wait in several queues at once (whichever GPU frees first). Only one may run:
# the first to start takes this lock, a later one exits, so two jobs never append to the same reply log. A lock whose
# job no longer runs (node failure) is taken over.
LOCK="locks/$PLAN-$NAME"
if ! mkdir "$LOCK" 2>/dev/null; then
  HOLDER=$(cat "$LOCK/job" 2>/dev/null || true)
  [ -z "$HOLDER" ] && { sleep 10; HOLDER=$(cat "$LOCK/job" 2>/dev/null || true); }
  if [ -n "$HOLDER" ] && squeue -h -j "$HOLDER" -t RUNNING 2>/dev/null | grep -q .; then
    echo "ANOTHER_JOB_RUNNING $HOLDER"; exit 0
  fi
  echo "stale lock of job ${HOLDER:-unknown} taken over"; rm -rf "$LOCK"; mkdir "$LOCK"
fi
echo "$SLURM_JOB_ID" > "$LOCK/job"
trap 'rm -rf "$LOCK"' EXIT
trap 'exit 143' TERM  # the time limit sends TERM: run the EXIT trap, so the lock goes

# Spare jobs of this plan and model still waiting are not needed once nothing is left (only with submit.sh's names).
cancel_spares() {
  [ "${SLURM_JOB_NAME:-}" = "dose-$PLAN-$NAME" ] && scancel -u "$USER" -t PENDING -n "$SLURM_JOB_NAME" 2>/dev/null || true
}

LEFT=$(python3 run/runner.py --plan "$PLAN" --model "$NAME" --remaining)
echo "calls left for $NAME in $PLAN: $LEFT"
[ "$LEFT" -eq 0 ] && { echo "NOTHING_LEFT"; cancel_spares; exit 0; }

eval "$(python3 run/runner.py --model "$NAME" --config)"  # sets FOLDER, IMAGE, MAX_LEN, VLLM_ARGS
MODEL_DIR=$(readlink -f "$WS/models/$FOLDER")
[ -f "$MODEL_DIR/config.json" ] || [ -f "$MODEL_DIR/params.json" ] || { echo "MODEL_MISSING $MODEL_DIR"; exit 1; }
IMAGE_PATH="$WS/images/$IMAGE"
[ -f "$IMAGE_PATH" ] || { echo "IMAGE_MISSING $IMAGE_PATH"; exit 1; }

# The image's SHA-256, kept in a sidecar file next to it and reused while size and modification time match.
SIZE=$(stat -c %s "$IMAGE_PATH"); MTIME=$(stat -c %Y "$IMAGE_PATH")
read -r SHA S_SIZE S_MTIME < "$IMAGE_PATH.sha256" 2>/dev/null || SHA=""
if [ -z "$SHA" ] || [ "$S_SIZE" != "$SIZE" ] || [ "$S_MTIME" != "$MTIME" ]; then
  SHA=$(sha256sum "$IMAGE_PATH" | cut -d' ' -f1)
  echo "$SHA $SIZE $MTIME" > "$IMAGE_PATH.sha256.tmp.$SLURM_JOB_ID" && mv -f "$IMAGE_PATH.sha256.tmp.$SLURM_JOB_ID" "$IMAGE_PATH.sha256"
fi
# The weights' Hugging Face commit, as recorded by the download (first line of the metadata file).
META=$(ls "$MODEL_DIR"/.cache/huggingface/download/*.metadata 2>/dev/null | head -1 || true)
WEIGHTS=$([ -n "$META" ] && head -1 "$META" || echo unknown)
CODE=$(awk '$1 == "git_commit" {print $2; exit}' PACK-INFO 2>/dev/null || echo unknown)

# One enroot container per image, created once and reused (pyxis_vllm is the existing one for the 0.29 image).
BASE=$(basename "$IMAGE" .sqsh)
if [ "$BASE" = vllm-openai ]; then CONTAINER=pyxis_vllm; else CONTAINER="pyxis_${BASE//[^A-Za-z0-9_]/_}"; fi
enroot list | grep -qx "$CONTAINER" || enroot create -n "$CONTAINER" "$IMAGE_PATH"

GPUS=${SLURM_GPUS_ON_NODE:-1}
PORT=$((20000 + SLURM_JOB_ID % 10000))  # other jobs may share the node, so no fixed port
SERVER_LOG="logs/vllm_${SLURM_JOB_ID}.log"
echo "node=$(hostname) model=$FOLDER image=$IMAGE gpus=$GPUS port=$PORT plan=$PLAN code=$CODE started=$(date -Is)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
# The image's entry point runs `vllm serve "$@"`, so only the model folder and the flags are passed.
# shellcheck disable=SC2086  # VLLM_ARGS holds several flags
enroot start --rw -m "$WS:$WS" -m "${TMPDIR:-/tmp}:/tmp" \
  -e HF_HOME="$HF_HOME" -e HF_HUB_OFFLINE=1 -e PYTHONUNBUFFERED=1 \
  "$CONTAINER" \
  "$MODEL_DIR" --served-model-name "$FOLDER" --host 127.0.0.1 --port "$PORT" \
    --tensor-parallel-size "$GPUS" --max-model-len "$MAX_LEN" --gpu-memory-utilization 0.90 \
    --max-num-seqs "$WORKERS" $VLLM_ARGS \
  > "$SERVER_LOG" 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true; rm -rf "$LOCK"' EXIT

echo "waiting for the server (up to 25 minutes)"
for i in $(seq 1 300); do
  curl -sf "http://127.0.0.1:$PORT/health" > /dev/null 2>&1 && { echo "server ready after $((i * 5))s"; break; }
  kill -0 "$SERVER" 2>/dev/null || { echo "SERVER_DIED"; tail -40 "$SERVER_LOG"; exit 1; }
  [ "$i" -eq 300 ] && { echo "SERVER_TIMEOUT"; tail -40 "$SERVER_LOG"; exit 1; }
  sleep 5
done

VLLM=$(curl -sf "http://127.0.0.1:$PORT/version" | sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' || true)
# vLLM logs the sampling defaults it took from the model folder; they apply to every setting models.csv leaves empty.
SAMPLING=$(grep -m1 -i "default sampling param" "$SERVER_LOG" | sed 's/.*://' || true)
export DOSE_JOB="$SLURM_JOB_ID" DOSE_NODE="$(hostname)" DOSE_IMAGE="$IMAGE sha256=$SHA" DOSE_VLLM="${VLLM:-unknown}"
export DOSE_GPU="$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1) x$GPUS"
export DOSE_WEIGHTS="$WEIGHTS" DOSE_CODE="$CODE" DOSE_SAMPLING_DEFAULTS="${SAMPLING:-none logged}"
echo "vllm=$DOSE_VLLM weights=$DOSE_WEIGHTS image_sha256=$SHA"
echo "sampling defaults from the model folder: $DOSE_SAMPLING_DEFAULTS"

export PYTHONUNBUFFERED=1
python3 run/runner.py --plan "$PLAN" --model "$NAME" --workers "$WORKERS" \
  --base-url "http://127.0.0.1:$PORT/v1" ${LIMIT:+--limit "$LIMIT"}
LEFT=$(python3 run/runner.py --plan "$PLAN" --model "$NAME" --remaining)
[ "$LEFT" -eq 0 ] && [ -z "${LIMIT:-}" ] && cancel_spares
echo "RUN_DONE calls_left=$LEFT finished=$(date -Is)"
