#!/bin/bash
# Queue several jobs for one plan and model, each starting when the one before it has ended (afterany). A job that
# finds nothing left exits at once, so spare jobs cost almost nothing. Run from the project folder on the cluster.
#   bash run/submit.sh PLAN MODEL [JOBS] [PARTITION]        defaults: 2 jobs on dev_gpu_h100
#   bash run/submit.sh main gpt-oss 3 gpu_h100_short
# dev_gpu_h100 accepts at most 4 submitted jobs per user, so on that queue submit one or two models at a time.
set -euo pipefail
PLAN=${1:?usage: run/submit.sh PLAN MODEL [JOBS] [PARTITION]}
NAME=${2:?usage: run/submit.sh PLAN MODEL [JOBS] [PARTITION]}
JOBS=${3:-2}
PARTITION=${4:-dev_gpu_h100}
PREV=""
for _ in $(seq 1 "$JOBS"); do
  PREV=$(sbatch --parsable -p "$PARTITION" -J "dose-$PLAN-$NAME" ${PREV:+--dependency=afterany:$PREV} \
    run/job.sbatch "$PLAN" "$NAME")
  echo "submitted $PREV ($PLAN, $NAME, $PARTITION)"
done
