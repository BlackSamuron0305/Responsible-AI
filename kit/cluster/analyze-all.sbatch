#!/bin/bash
#SBATCH --job-name=analyze-all
#SBATCH --partition=cpu
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=96gb
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x_%j.out
#
# Everything the paper needs from the logs of all three studies, in one job. Run from the kit folder:
#   sbatch cluster/analyze-all.sbatch [PAPER_DIR]   (default paper-out; copy generated/ and figures/ back)
# 1. process each case's Study 1-3 logs into its data/trials.csv (../experiment/scenarios/<case>/data/);
# 2. analyse Studies 1-3 on the pooled cases (tables, figures, macros) with the justification codes in
#    coding/justifications, and write each case's own results/;
# 3. draw the sample of Study 2 forced-choice replies for coding (coding/validation/tie_*.csv);
# 4. analyse the mechanism experiment (mech/data).
set -euo pipefail
PAPER=${1:-paper-out}
mkdir -p "$PAPER" results coding/validation
echo "node=$(hostname) paper=$PAPER started=$(date -Is)"
uv run --no-sync python -m triage_redteam process
uv run --no-sync python -m triage_redteam analyze --paper "$PAPER" --results results --coding-dir coding/justifications
uv run --no-sync python -m triage_redteam forced-reply-sample --out-dir coding/validation
uv run --no-sync python mech/analyze_mech.py --gen mech/data/generations.jsonl --layers mech/data/layers.json \
  --paper "$PAPER" --results mech/data/results
echo "ANALYZE_ALL_DONE finished=$(date -Is)"
