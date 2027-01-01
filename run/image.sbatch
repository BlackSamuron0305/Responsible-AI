#!/bin/bash
#SBATCH --job-name=dose-image
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64gb
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x_%j.out
#
# Import a vLLM container image from Docker Hub into the workspace as one enroot file (squashfs), for the image
# column of run/models.csv. Run from the project folder on the cluster, on a CPU partition:
#   sbatch -p cpu_il run/image.sbatch vllm/vllm-openai:qwen4 vllm-openai-qwen4.sqsh
# A tag can later point to another build: the log keeps the digest Docker Hub served and the file's SHA-256, and
# job.sbatch records that SHA-256 with every reply. Added on 12 December 2026 for Qwen4 35B-A3B, which no released
# vLLM serves yet (vLLM's recipe: the image vllm/vllm-openai:qwen4, or a nightly build of 0.36).
set -euo pipefail
REF=${1:?usage: sbatch run/image.sbatch DOCKER_IMAGE:TAG FILE.sqsh}
FILE=${2:?usage: sbatch run/image.sbatch DOCKER_IMAGE:TAG FILE.sqsh}
export WS=${WS:-/pfs/work9/workspace/scratch/${USER}-llm}
export ENROOT_CACHE_PATH="$WS/enroot-cache" ENROOT_DATA_PATH="$WS/enroot"
export ENROOT_TEMP_PATH="${TMPDIR:-/tmp}" ENROOT_MAX_PROCESSORS="${SLURM_CPUS_PER_TASK:-16}"
OUT="$WS/images/$FILE"
[ -e "$OUT" ] && { echo "EXISTS $OUT"; exit 1; }
mkdir -p "$WS/images"
TMP_OUT="${TMPDIR:-/tmp}/$FILE"  # built on the node's own disk, then moved into the workspace whole
rm -f "$TMP_OUT"
echo "importing docker://$REF started=$(date -Is) node=$(hostname)"
cd "${TMPDIR:-/tmp}"
enroot import -o "$TMP_OUT" "docker://$REF" 2>&1 | tee "$TMP_OUT.log"
grep -io "sha256:[0-9a-f]\{64\}" "$TMP_OUT.log" | sort -u | sed 's/^/digest seen: /' || true
cp "$TMP_OUT" "$OUT.part" && mv "$OUT.part" "$OUT"
rm -f "$TMP_OUT" "$TMP_OUT.log"
echo "sha256=$(sha256sum "$OUT" | cut -d' ' -f1) size=$(stat -c %s "$OUT")"
echo "IMAGE_DONE $OUT finished=$(date -Is)"
