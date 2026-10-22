#!/bin/bash
# Submit the judge panel's validation: one job per judge model, which codes the coders' samples (Study 1
# explanations, Study 2 reasoning, and the samples people coded once kit/coding/human holds them) with every judge
# variant (kit/coding/judges/judges.csv). Then, on a login or CPU node,
# `uv run python -m triage_redteam judge-compare --coding reasoning-human` (and `--coding justification-human`)
# chooses the coder of record against the people. Run from the kit folder on a login node:
#   bash cluster/submit-judges.sh                 every judge model
#   bash cluster/submit-judges.sh olmo gemma4     only these
# The weights must be under $WS/models first (README, "LLM judges").
set -euo pipefail
mkdir -p logs
EXCL=$(grep -v '^#' cluster/exclude-nodes 2>/dev/null | tr -s '\n' ',' | sed 's/,$//')
QUEUE="--partition=gpu_h100 --time=06:00:00 ${EXCL:+--exclude=$EXCL}"

# model         GPUs memory  extra
PLAN="
gemma4           2   240gb
gemma4-think     2   240gb
olmo             2   240gb
olmo-think       2   240gb
llama4           4   400gb
glm              4   700gb   prefetch
"

wanted=" ${*:-gemma4 gemma4-think olmo olmo-think llama4 glm} "
while read -r name gpus mem extra; do
  [ -z "$name" ] || [[ "$wanted" != *" $name "* ]] && continue
  env=(MAX_LEN=40960 WORKERS=64 MAX_SEQS=64)  # a trace of up to 16000 tokens, the prompt and the judge's answer
  [ "${extra:-}" = prefetch ] && env+=(PREREAD=16 EXTRA_VLLM="--safetensors-load-strategy prefetch")
  job=$(env "${env[@]}" sbatch --parsable $QUEUE --gres=gpu:"$gpus" --mem="$mem" -J "judge-$name" \
    cluster/vllm.sbatch coded-samples "$name")
  echo "$name: job $job"
done <<< "$PLAN"
