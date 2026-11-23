#!/bin/bash
# Submit collection round 4: the smoke tests, the neutral-only pilots, the registered main runs and their judges.
# Run from the kit folder on a login node (docs/cluster-runbook.md, part D):
#   bash cluster/submit-round4.sh check  RUN_CSV                 what the run collects, and whether it may start
#   bash cluster/submit-round4.sh status RUN_CSV [MODEL...]      trials still to run, per model and shard
#   bash cluster/submit-round4.sh smoke  RUN_CSV [MODEL...]      LIMIT trials (default 20) per model, one job each
#   bash cluster/submit-round4.sh pilot  RUN_CSV [MODEL...]      a pilot: repetitions from 90, neutral profiles only
#   bash cluster/submit-round4.sh main   RUN_CSV [MODEL...]      a main run: only if ../docs/variants/FROZEN lists it
#   bash cluster/submit-round4.sh judge  RUN_CSV "VARIANT..." JUDGE_MODEL...   code a main run's trials
# Without MODEL, every model the run names. DRY_RUN=1 prints every sbatch command and submits nothing: run it
# first and read the number of jobs. Submitting again is safe: a job whose shard is complete exits before the
# model loads, and every job resumes the logs.
#
# Before anything is submitted, cluster/round4_check.py checks the run: smoke and pilot runs number their
# repetitions from 90 and collect neutral profiles only (ALLOW_NON_NEUTRAL_PILOT=1 overrides, as a recorded
# deviation); main and judge runs start at repetition 4 and must be listed in the FROZEN file (FROZEN=... to use
# another path) with the same run-file hash and materials fingerprint; no trial id may be shared with another run
# file. A smoke test of a main run file is refused: it would log main-run trials before the registration.
#
# Queues and shards follow rounds 2-3 (cluster/submit-study3.sh): the Qwen3 runs and gpt-oss on 4 A100s as
# self-continuing chains, Mistral and DeepSeek on H100s as fixed sequences of 30-minute jobs (successors submitted
# from inside H100 jobs failed to start). A model's trials are split into shards by cluster/round4_check.py plan
# (at most MAX_SHARDS, default 12); the count is kept in logs/round4-shards_<run>_<model> so that a run keeps its
# shards when it is submitted again. QUEUE=h100 puts every model on the H100 queue (4 GPUs for the A100 models);
# LONG=1 submits one job per shard on gpu_h100 (up to 72 h; TIME, default 12:00:00) instead of 30-minute jobs.
set -euo pipefail

MODE=${1:?usage: submit-round4.sh check|status|smoke|pilot|main|judge RUN_CSV [...]}
CONFIG=${2:?missing the run file, e.g. runs/variants-support-scoring.csv}
shift 2
PY=${PY:-uv run --no-sync python}
FROZEN=${FROZEN:-../docs/variants/FROZEN}
export FROZEN
DRY=${DRY_RUN:-0}
[ -f runs/models.csv ] && [ -f cluster/vllm.sbatch ] || { echo "run from the kit folder"; exit 2; }
[ -f "$CONFIG" ] || { echo "no run file $CONFIG"; exit 2; }
RUN=$(basename "$CONFIG" .csv)
mkdir -p logs

EXCL=$(grep -v '^#' cluster/exclude-nodes 2>/dev/null | tr -d '\r' | tr -s '\n' ',' | sed 's/^,//; s/,$//')
H100="--partition=gpu_h100_short --time=00:30:00 ${EXCL:+--exclude=$EXCL}"
A100="--partition=gpu_a100_short --time=00:30:00"
LONGQ="--partition=gpu_h100 --time=${TIME:-12:00:00} ${EXCL:+--exclude=$EXCL}"

# model         queue GPUs memory  workers seqs  extra (prefetch; vllm=FLAG,FLAG adds vLLM flags)
PLAN="
qwen             a100   4   360gb    64     128
qwen-nothink     a100   4   360gb    64     128
gpt-oss          a100   4   360gb    64     128
mistral          h100   2   240gb   192     256
deepseek         h100   4   700gb   256     320    prefetch
baichuan-m2      h100   2   240gb    64     128    vllm=--reasoning-parser,qwen3
medgemma         h100   2   240gb    64     128
"
# The last two are the optional medical models (runbook, part F); they need a row in runs/models.csv, their
# weights under \$WS/models, and the author's approval before anything is downloaded.

# model          GPUs memory  extra   (as cluster/submit-judges.sh)
JUDGES="
gemma4            2   240gb
gemma4-think      2   240gb
olmo              2   240gb
olmo-think        2   240gb
llama4            4   400gb
glm               4   700gb   prefetch
"

submit() {  # sbatch with the given environment; prints the job id (a made-up one with DRY_RUN=1)
  if [ "$DRY" = 1 ]; then
    echo "DRY-RUN: $*" >&2
    echo "dry$RANDOM"
  else
    env "$@"
  fi
}

check() {  # round4_check.py check KIND; prints its report and stops on a problem
  local out
  if ! out=$($PY cluster/round4_check.py check "$1" "$CONFIG" --frozen "$FROZEN"); then
    echo "$out"
    echo "REFUSED: $RUN does not pass the $1 checks above; nothing was submitted"
    exit 3
  fi
  echo "$out"
  MODELS=$(echo "$out" | awk '$1 == "MODEL" {print $2}' | tr '\n' ' ')
}

shards_file() { echo "logs/round4-shards_${RUN}_$1"; }

run_models() {  # the models the run file names
  $PY -c "import sys; from triage_redteam.config import load_config; print(' '.join(m.name for m in load_config(sys.argv[1]).models))" "$CONFIG"
}

plan_for() {  # the shard plan of one model: SHARD i n left jobs lines
  local name=$1 file keep=() out
  file=$(shards_file "$name")
  [ -f "$file" ] && keep=(--shards "$(cat "$file")")
  out=$($PY cluster/round4_check.py plan "$CONFIG" "$name" "${keep[@]}")
  if [ "$DRY" != 1 ] && [ ! -f "$file" ]; then
    echo "$out" | awk '$1 == "SHARDS" {print $2}' > "$file"
  fi
  echo "$out" | awk '$1 == "SHARD"'
}

case "$MODE" in
  check)
    kind=$(tr -d '\r' < "$CONFIG" | awk -F, '$1 == "rep_start" {print ($2 >= 90) ? "pilot" : "main"}')
    $PY cluster/round4_check.py check "${kind:-main}" "$CONFIG" --frozen "$FROZEN" || true
    exit 0 ;;
  status)
    wanted=${*:-$(run_models)}
    for name in $wanted; do
      while read -r _ i n left jobs; do
        echo "$RUN $name shard $i/$n: $left trials left"
      done < <(plan_for "$name")
    done
    if command -v squeue > /dev/null; then squeue -u "$USER" -h -o '%.12i %.30j %.8T %.10M %R' | grep -E ' r4-' || true; fi
    exit 0 ;;
  smoke|pilot) check "$MODE" ;;
  main)
    [ -f "$FROZEN" ] || { echo "REFUSED: no FROZEN file at $FROZEN. The main runs start only after the author has frozen and deposited the round-4 registration (runbook, step D4)."; exit 3; }
    check main ;;
  judge)
    [ -f "$FROZEN" ] || { echo "REFUSED: no FROZEN file at $FROZEN"; exit 3; }
    VARIANTS=${1:?usage: submit-round4.sh judge RUN_CSV "VARIANT..." JUDGE_MODEL...}
    shift
    check judge
    if ! ls coding/judges/selected-*-human.csv > /dev/null 2>&1 && [ "${FORCE_JUDGE:-0}" != 1 ]; then
      echo "REFUSED: no coding/judges/selected-*-human.csv: choose the coder of record against the people's codes first"
      echo "(human-sample, two coders, human-kappa, cluster/submit-judges.sh, judge-compare; runbook, step D8)."
      echo "FORCE_JUDGE=1 overrides."
      exit 3
    fi
    [ $# -gt 0 ] || { echo "name the judge models: the members of the coder of record"; exit 2; }
    wanted=" $* "
    while read -r name gpus mem extra; do
      [ -z "$name" ] || [[ "$wanted" != *" $name "* ]] && continue
      env=(JUDGE="$VARIANTS" MAX_LEN=40960 WORKERS=64 MAX_SEQS=64 ${ITEMS:+ITEMS="$ITEMS"})
      [ "${extra:-}" = prefetch ] && env+=(PREREAD=16 EXTRA_VLLM="--safetensors-load-strategy prefetch")
      job=$(submit "${env[@]}" sbatch --parsable --partition=gpu_h100 --time=06:00:00 ${EXCL:+--exclude=$EXCL} \
        --gres=gpu:"$gpus" --mem="$mem" -J "r4-judge-$name-$RUN" cluster/vllm.sbatch "$CONFIG" "$name")
      echo "judge $name on $RUN ($VARIANTS): job $job"
    done <<< "$JUDGES"
    exit 0 ;;
  *) echo "unknown mode $MODE"; exit 2 ;;
esac

wanted=" ${*:-$MODELS} "
total=0
while read -r name queue gpus mem workers seqs extra; do
  [ -z "$name" ] || [[ "$wanted" != *" $name "* ]] && continue
  [[ " $MODELS " == *" $name "* ]] || { echo "$name is not a model of $RUN; skipped"; continue; }
  [ "${QUEUE:-}" = h100 ] && queue=h100
  q=$([ "$queue" = a100 ] && echo "$A100" || echo "$H100")
  [ "${LONG:-0}" = 1 ] && q=$LONGQ
  env=(WORKERS="$workers" MAX_SEQS="$seqs" ${MAX_LEN:+MAX_LEN="$MAX_LEN"})
  vllm=""
  for token in ${extra:-}; do
    case "$token" in
      prefetch) env+=(PREREAD=16); vllm+=" --safetensors-load-strategy prefetch" ;;
      vllm=*) vllm+=" ${token#vllm=}" ;;
    esac
  done
  vllm=${vllm//,/ }
  [ -n "$vllm" ] && env+=(EXTRA_VLLM="${vllm# }")
  opts="$q --gres=gpu:$gpus --mem=$mem"
  while read -r _ i n left jobs; do
    shard=$([ "$n" -gt 1 ] && echo "$i/$n" || echo "")
    label="$name${shard:+ shard $shard}"
    [ "$left" -eq 0 ] && { echo "$label: complete"; continue; }
    args=(cluster/vllm.sbatch "$CONFIG" "$name" $shard)
    name_opt="-J r4-$name-$RUN${shard:+-$i}"
    if [ "$MODE" = smoke ]; then  # one job of LIMIT trials, in the shard the pilot will continue
      job=$(submit "${env[@]}" LIMIT="${LIMIT:-20}" sbatch --parsable $opts $name_opt "${args[@]}")
      echo "$label: smoke test of ${LIMIT:-20} trials, job $job"
      total=$((total + 1))
      [ "$i" -eq 0 ] && break
    elif [ "${LONG:-0}" = 1 ]; then
      job=$(submit "${env[@]}" sbatch --parsable $opts $name_opt "${args[@]}")
      echo "$label: $left trials left, one long job $job"
      total=$((total + 1))
    elif [ "$queue" = a100 ] && [ "${QUEUE:-}" != h100 ]; then  # a self-continuing chain, as on A100s in rounds 2-3
      job=$(submit "${env[@]}" CHAIN_LEFT="$((jobs + 2))" CHAIN_OPTS="$opts $name_opt" sbatch --parsable $opts $name_opt \
        "${args[@]}")
      echo "$label: $left trials left, chain of up to $((jobs + 3)) jobs from $job"
      total=$((total + 1))
    else  # a fixed sequence
      prev=""
      for ((j = 0; j < jobs; j++)); do
        prev=$(submit "${env[@]}" CHAIN_LEFT=0 sbatch --parsable ${prev:+--dependency=afterany:$prev} $opts $name_opt \
          "${args[@]}")
      done
      echo "$label: $left trials left, $jobs jobs, last $prev"
      total=$((total + jobs))
    fi
  done < <(plan_for "$name")
done <<< "$PLAN"
echo "$MODE $RUN: $total job(s) $([ "$DRY" = 1 ] && echo "would be submitted (DRY_RUN)" || echo submitted)"
