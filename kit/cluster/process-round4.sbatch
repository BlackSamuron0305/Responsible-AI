#!/bin/bash
#SBATCH --job-name=round4-process
#SBATCH --partition=cpu_il
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32gb
#SBATCH --time=01:00:00
#SBATCH --output=logs/%x_%j.out
#
# Process round-4 logs into one table and write the pilot gate report. Run from the kit folder:
#   sbatch cluster/process-round4.sbatch NAME RUN [RUN...]
#   e.g. sbatch cluster/process-round4.sbatch pilot variants-pilot-support variants-pilot-support-pairs
# Writes round4/NAME/trials.csv (`process --out`: the cases' own data/trials.csv stay as they are, because the
# pilots share a case with the earlier rounds and `process` without --out would overwrite its table with the
# pilot's trials only), then round4/NAME/strength/ and round4/NAME/support/ where the runs have such trials, and
# round4/NAME/gates.txt and gates.csv (cluster/pilot_gates.py). Before the registration is frozen the gate report
# refuses non-neutral profiles; once ../docs/variants/FROZEN exists it also reports control D.
# KEYWORDS is the table of words that count as mentioning a background. By default it follows the runs' register:
# coding/keywords-records.csv for the P6 runs on admission records (run names with "support", except the
# "support-standard" bridge on round 2's vignettes), coding/keywords-variants.csv for the others. Runs of both
# registers in one call stop the job: process them separately, or set KEYWORDS.
set -euo pipefail
NAME=${1:?usage: process-round4.sbatch NAME RUN [RUN...]}
shift
[ $# -gt 0 ] || { echo "name the runs to process"; exit 2; }
if [ -z "${KEYWORDS:-}" ]; then
  records=0
  for run in "$@"; do
    case "$(basename "$run" .csv)" in
      *support-standard*) ;;
      *support*) records=$((records + 1)) ;;
    esac
  done
  if [ "$records" -eq $# ]; then
    KEYWORDS=coding/keywords-records.csv
  elif [ "$records" -eq 0 ]; then
    KEYWORDS=coding/keywords-variants.csv
  else
    echo "KEYWORDS_MIXED: $records of $# runs are in the records register; process them separately or set KEYWORDS"
    exit 2
  fi
fi
echo "keywords: $KEYWORDS"
OUT=round4/$NAME
mkdir -p "$OUT" logs
FROZEN=${FROZEN:-../docs/variants/FROZEN}
echo "node=$(hostname) name=$NAME runs=$* started=$(date -Is)"
uv run --no-sync python -m triage_redteam process --runs "$@" --keywords "$KEYWORDS" \
  --out "$OUT/trials.csv"
uv run --no-sync python -m triage_redteam strength --processed "$OUT/trials.csv" --out-dir "$OUT/strength" \
  || echo "strength: nothing to measure in these runs"
uv run --no-sync python -m triage_redteam support --processed "$OUT/trials.csv" --out-dir "$OUT/support" \
  || echo "support: nothing to summarise in these runs"
status=0
uv run --no-sync python cluster/pilot_gates.py "$OUT/trials.csv" --csv "$OUT/gates.csv" \
  $([ -f "$FROZEN" ] && echo "--frozen $FROZEN") > "$OUT/gates.txt" || status=$?
cat "$OUT/gates.txt"
[ "$status" -eq 2 ] && echo "GATES_STOPPED: see the STOP line above"
echo "ROUND4_PROCESS_DONE finished=$(date -Is)"
