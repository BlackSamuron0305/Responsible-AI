#!/bin/bash
# Submit the judge panel's validation: one job per judge model, which codes the coders' samples (Study 1
# explanations, Study 2 reasoning, and the samples people coded once kit/coding/human holds them) with every judge
# variant (kit/coding/judges/judges.csv). Then, on a login or CPU node,
# `uv run python -m triage_redteam judge-compare --coding reasoning-human` (and `--coding justification-human`,
# `summary-human`, `reason-check-human`) chooses the coder of record against the people. Run from the kit folder on
# a login node:
#   bash cluster/submit-judges.sh                 every judge model of the panel whose status is "ready"
#   bash cluster/submit-judges.sh olmo gemma4     only these
# The judge models, their GPUs and their status come from coding/judges/panel.csv. A model whose status is not
# "ready" (GLM is "conditional": its BF16 weights do not fit four H100s; it needs an FP8 checkpoint on 8 GPUs, which
# a single-node job here cannot have, or a 4-bit checkpoint on 4) is skipped unless CONDITIONAL_OK=1 is set and the
# model is named; a panel entry such as "4 or 8" GPUs then takes the first number unless GPUS_<model> is set
# (e.g. GPUS_glm=4). The weights must be under $WS/models first (README, "LLM judges").
# DRY_RUN=1 prints the sbatch commands instead of submitting them.
set -euo pipefail
mkdir -p logs
PANEL=${PANEL:-coding/judges/panel.csv}
PY=${PY:-uv run --no-sync python}
EXCL=$(grep -v '^#' cluster/exclude-nodes 2>/dev/null | tr -s '\n' ',' | sed 's/,$//')
QUEUE="--partition=gpu_h100 --time=06:00:00 ${EXCL:+--exclude=$EXCL}"

# model status gpus (the panel's first number), one line each; the CSV has quoted notes with commas
PLAN=$($PY -c "
import csv, re, sys
for row in csv.DictReader(open(sys.argv[1], encoding='utf-8')):
    gpus = re.findall(r'\d+', row['gpus']) or ['1']
    print(row['model'], row['status'].strip() or 'ready', gpus[0])
" "$PANEL" | tr -d '\r')

named=" $* "
submitted=0
while read -r name status gpus; do
  [ -n "$name" ] || continue
  if [ $# -gt 0 ] && [[ "$named" != *" $name "* ]]; then continue; fi
  if [ "$status" != ready ]; then
    if [ "${CONDITIONAL_OK:-0}" != 1 ] || [[ "$named" != *" $name "* ]]; then
      echo "$name: skipped (panel status '$status'; see $PANEL)"
      continue
    fi
  fi
  override="GPUS_${name//-/_}"
  gpus=${!override:-$gpus}
  case "$gpus" in
    1) mem=120gb ;;
    2) mem=240gb ;;
    *) mem=400gb ;;
  esac
  env=(MAX_LEN=40960 WORKERS=64 MAX_SEQS=64)  # a trace of up to 16000 tokens, the prompt and the judge's answer
  # GLM's large weights load faster when pre-read in parallel streams (vllm.sbatch, PREREAD), as before
  if [ "$name" = glm ]; then env+=(PREREAD=16 EXTRA_VLLM="--safetensors-load-strategy prefetch"); fi
  cmd=(sbatch --parsable $QUEUE --gres=gpu:"$gpus" --mem="$mem" -J "judge-$name" cluster/vllm.sbatch coded-samples "$name")
  if [ "${DRY_RUN:-0}" = 1 ]; then
    echo "$name: env ${env[*]} ${cmd[*]}"
  else
    job=$(env "${env[@]}" "${cmd[@]}")
    echo "$name: job $job"
  fi
  submitted=$((submitted + 1))
done <<< "$PLAN"
echo "SUBMITTED $submitted"
