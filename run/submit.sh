#!/bin/bash
# Queue several jobs for one plan and model, each starting when the one before it has ended (afterany). A job that
# finds nothing left exits at once, so spare jobs cost almost nothing. Run from the project folder on the cluster.
#   bash run/submit.sh PLAN MODEL [JOBS] [PARTITION]        defaults: 2 jobs on dev_gpu_h100
#   bash run/submit.sh main gpt-oss 3 gpu_h100_short
#   GPUS=4 bash run/submit.sh pilot gemma 1 gpu_a100_short  several GPUs (the A100 40 GB nodes)
# The same plan and model may also be queued on several partitions at once: the job that starts first takes the
# lock (job.sbatch), the others exit when they start, and all waiting ones are cancelled when nothing is left.
# The dev QoS (dev_cpu, dev_cpu_il, dev_gpu_h100) accepts at most 4 submitted jobs per user across those queues.
set -euo pipefail
PLAN=${1:?usage: run/submit.sh PLAN MODEL [JOBS] [PARTITION]}
NAME=${2:?usage: run/submit.sh PLAN MODEL [JOBS] [PARTITION]}
JOBS=${3:-2}
PARTITION=${4:-dev_gpu_h100}
GPUS=${GPUS:-}
PREV=""
for _ in $(seq 1 "$JOBS"); do
  PREV=$(sbatch --parsable -p "$PARTITION" -J "dose-$PLAN-$NAME" ${GPUS:+--gres=gpu:$GPUS} \
    ${PREV:+--dependency=afterany:$PREV} run/job.sbatch "$PLAN" "$NAME")
  echo "submitted $PREV ($PLAN, $NAME, $PARTITION${GPUS:+, $GPUS GPUs})"
done
