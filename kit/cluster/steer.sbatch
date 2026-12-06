#!/bin/bash
#SBATCH --job-name=steer
#SBATCH --partition=gpu_h100_short
#SBATCH --gres=gpu:2
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=240gb
#SBATCH --time=00:30:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#
# Study 2, part 3 (mech/steer.py) in the vLLM container's PyTorch: directions, then generations. Run from
# the kit folder; the turn-1 replies come from Qwen3's Study 1 logs in the case folders.
#   sbatch cluster/steer.sbatch directions
#   sbatch cluster/steer.sbatch generate     (resumes; submit several with --dependency=afterany:<id>)
# MODEL (default qwen3-32b), OUT (default mech/data) and EXTRA (more steer.py options) can be set.
set -euo pipefail
STEP=${1:?usage: steer.sbatch directions|generate}
export WS=${WS:-/pfs/work9/workspace/scratch/ma_lsandouk-llm}
export XDG_DATA_HOME="$WS" ENROOT_DATA_PATH="$WS/enroot" ENROOT_CACHE_PATH="$WS/enroot-cache"
export ENROOT_RUNTIME_PATH="${TMPDIR:-/tmp}/enroot-runtime-${SLURM_JOB_ID:-$$}"  # private (see vllm.sbatch)
mkdir -p "$ENROOT_RUNTIME_PATH"
MODEL=${MODEL:-qwen3-32b}
OUT=${OUT:-mech/data}
MODEL_DIR=$(readlink -f "$WS/models/$MODEL")
# The kit runs from its own path (inside the workspace mount), so that it finds ../experiment.
MOUNTS=(-m "$WS:$WS" -m "$TMPDIR:/tmp")
LOGS=$(ls ../experiment/scenarios/*/data/raw/study1/qwen.jsonl | sed "s|^|$PWD/|" | tr '\n' ' ')
[[ "$MODEL_DIR" == "$WS"/* ]] || MOUNTS+=(-m "$MODEL_DIR:$MODEL_DIR")
echo "node=$(hostname) step=$STEP model=$MODEL_DIR out=$OUT started=$(date -Is)"
enroot list | grep -qx pyxis_vllm || enroot create -n pyxis_vllm "$WS/images/vllm-openai.sqsh"
enroot start --rw --rc "$PWD/mech/enroot-exec.sh" "${MOUNTS[@]}" -e HF_HUB_OFFLINE=1 -e PYTHONUNBUFFERED=1 \
  -e PYTHONPATH="$PWD/src" pyxis_vllm \
  sh -c "cd $PWD && python3 mech/steer.py $STEP --model-dir $MODEL_DIR --logs $LOGS --out $OUT ${EXTRA:-}"
echo "STEER_DONE finished=$(date -Is)"
