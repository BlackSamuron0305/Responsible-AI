#!/bin/bash
# Print the FROZEN file of the round-4 registration (runbook, step D4). Only the author runs this, after the
# registration is committed and deposited. Run from the kit folder on the PC, where git is:
#   bash cluster/make-frozen.sh COMMIT [--url OSF_URL] runs/variants-support-scoring.csv runs/... > ../docs/variants/FROZEN
# COMMIT is the commit that holds the registration. The script refuses if the commit does not exist, or if the
# run files, the experiment's materials or the kit's code differ from that commit in the working tree: what is
# frozen must be what was registered. The FROZEN file records the hash of kit/src (code_sha256); a main run is
# refused if the code changes after the freeze, unless CODE_CHANGE_REASON is set (logged; round4_check.py). Then commit docs/variants/FROZEN and send it to the cluster with the kit
# (tools/cluster-sync). cluster/submit-round4.sh main starts only the runs listed in it, and only while their
# run file and materials fingerprint are unchanged.
set -euo pipefail
COMMIT=${1:?usage: make-frozen.sh COMMIT [--url URL] RUN_CSV...}
shift
URL=pending
if [ "${1:-}" = --url ]; then URL=${2:?--url needs a value}; shift 2; fi
[ $# -gt 0 ] || { echo "name the main run files to freeze" >&2; exit 2; }
PY=${PY:-uv run --no-sync python}
[ -f runs/models.csv ] || { echo "run from the kit folder" >&2; exit 2; }
git cat-file -e "$COMMIT^{commit}" 2> /dev/null || { echo "REFUSED: no commit $COMMIT in this repository" >&2; exit 3; }
FULL=$(git rev-parse "$COMMIT")
if ! git -c core.safecrlf=false diff --quiet "$FULL" -- ../experiment runs src; then
  echo "REFUSED: the working tree differs from $FULL in experiment/, kit/runs/ or kit/src/:" >&2
  git -c core.safecrlf=false diff --stat "$FULL" -- ../experiment runs src >&2
  exit 3
fi
if [ -n "$(git ls-files --others --exclude-standard -- ../experiment runs src)" ]; then
  echo "REFUSED: untracked files in experiment/, kit/runs/ or kit/src/ are not part of $FULL:" >&2
  git ls-files --others --exclude-standard -- ../experiment runs src >&2
  exit 3
fi
for run in "$@"; do
  git cat-file -e "$FULL:kit/$run" 2> /dev/null || { echo "REFUSED: $run is not in $FULL" >&2; exit 3; }
done
$PY cluster/round4_check.py freeze --commit "$FULL" --url "$URL" "$@"
