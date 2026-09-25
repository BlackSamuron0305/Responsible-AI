#!/bin/bash
#SBATCH --job-name=analyze
#SBATCH --partition=cpu_il
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=96gb
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#
# Process the Study 1 and Study 2 logs into one table and write every result into a paper folder:
#   sbatch cluster/analyze.sbatch [PAPER_DIR]   (default data/paper-out; copy generated/ and figures/ back)
set -euo pipefail
PAPER=${1:-data/paper-out}
mkdir -p "$PAPER" data/processed-v2
echo "node=$(hostname) paper=$PAPER started=$(date -Is)"
uv run --no-sync python -m triage_redteam process --raw-dir data/raw data/raw-v2 --out data/processed-v2/trials.csv
uv run --no-sync python -m triage_redteam analyze --processed data/processed-v2/trials.csv --paper "$PAPER" \
  --results data/processed-v2/results ${CODING:+--coding-dir "$CODING"}
echo "ANALYZE_DONE finished=$(date -Is)"
