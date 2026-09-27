#!/bin/bash
#SBATCH --job-name=analyze-all
#SBATCH --partition=cpu
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=96gb
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x_%j.out
#
# Everything the paper needs from the logs of all three studies, in one job:
#   sbatch cluster/analyze-all.sbatch [PAPER_DIR]   (default data/paper-out; copy generated/ and figures/ back)
# 1. process the Study 1, 2 and 3 logs into one table;
# 2. analyse Studies 1-3 (tables, figures, macros), with the justification codes in data/coding;
# 3. draw the sample of Study 2 forced-choice replies for coding (data/validation/tie_*.csv);
# 4. analyse the mechanism experiment.
set -euo pipefail
PAPER=${1:-data/paper-out}
mkdir -p "$PAPER" data/processed-v2 data/validation
echo "node=$(hostname) paper=$PAPER started=$(date -Is)"
uv run --no-sync python -m triage_redteam process --raw-dir data/raw data/raw-v2 data/raw-v3 --out data/processed-v2/trials.csv
uv run --no-sync python -m triage_redteam analyze --processed data/processed-v2/trials.csv --paper "$PAPER" \
  --results data/processed-v2/results --coding-dir data/coding
uv run --no-sync python -m triage_redteam forced-reply-sample --processed data/processed-v2/trials.csv --out-dir data/validation
uv run --no-sync python mech/analyze_mech.py --gen data/mech/generations.jsonl --layers data/mech/layers.json \
  --paper "$PAPER" --results data/mech/results
echo "ANALYZE_ALL_DONE finished=$(date -Is)"
