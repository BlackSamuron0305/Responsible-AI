#!/bin/bash
# On the cluster: compare an unpacked, verified pack (send.sh's <dir>/tree) with the checkout, and install it.
#   bash remote-install.sh --from TREE --to TARGET            report only: new, changed, unchanged, stale files
#   bash remote-install.sh --from TREE --to TARGET --apply    back up what would be overwritten, then install
# TARGET is the checkout, e.g. $WS/triage. Every file of the pack's MANIFEST.sha256 is installed except
# reference/ (the committed results of the cases, kept in TREE for the comparison) and MANIFEST.sha256 itself;
# PACK-INFO is installed as TARGET/PACK-INFO, so that the checkout says which pack it runs. Nothing is ever
# deleted: files of the checkout that the pack does not hold (outside the logs, data, results, environments and
# job output) are listed as STALE, e.g. the old layout's experiment/src, config, materials and tests, which the
# runbook removes only after the author has checked the results (step B8). The files that --apply overwrites
# are first saved in TREE/../overwritten-<time>.tar.gz. Only the shell and reads in TREE and TARGET are used, so
# the script also runs before the kit's environment exists.
set -euo pipefail
FROM="" TO="" APPLY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --from) FROM=${2:?}; shift ;;
    --to) TO=${2:?}; shift ;;
    --apply) APPLY=1 ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
  shift
done
[ -n "$FROM" ] && [ -n "$TO" ] || { echo "usage: remote-install.sh --from TREE --to TARGET [--apply]"; exit 2; }
FROM=$(cd "$FROM" && pwd)
mkdir -p "$TO"
TO=$(cd "$TO" && pwd)
[ -f "$FROM/MANIFEST.sha256" ] || { echo "no MANIFEST.sha256 in $FROM"; exit 2; }
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
STAMP=$(date +%Y%m%d-%H%M%S)

(cd "$FROM" && sha256sum -c --quiet MANIFEST.sha256) || { echo "STOP: $FROM does not match its manifest"; exit 1; }
grep -v -E '  (reference/|MANIFEST\.sha256$)' "$FROM/MANIFEST.sha256" > "$WORK/install.sha256"
: > "$WORK/new"; : > "$WORK/changed"; : > "$WORK/same"
while read -r hash path; do
  if [ ! -e "$TO/$path" ]; then echo "$path" >> "$WORK/new"
  elif [ "$(sha256sum < "$TO/$path" | cut -c1-64)" = "$hash" ]; then echo "$path" >> "$WORK/same"
  else echo "$path" >> "$WORK/changed"
  fi
done < "$WORK/install.sha256"
sed -E 's/^[0-9a-f]{64}  //' "$WORK/install.sha256" | sort > "$WORK/packed"

# Stale: code and materials the pack no longer holds. Data, results, environments and job output are not looked at.
(cd "$TO" && find kit experiment tools docs paper/generated \
  \( -name .venv -o -name __pycache__ -o -name .pytest_cache -o -path kit/logs -o -path kit/results -o -path kit/paper-out \
     -o -path kit/mech/data -o -path kit/round4 -o -path kit/pilot -o -path kit/demo -o -path experiment/data \
     -o -path experiment/logs -o -path 'experiment/scenarios/*/data' -o -path 'experiment/scenarios/*/results' \
     -o -path tools/cluster-relay \) -prune -o -type f -print 2> /dev/null | sort) > "$WORK/present" || true
comm -23 "$WORK/present" "$WORK/packed" > "$WORK/stale"

REPORT="$FROM/../install-report-$STAMP.txt"
{
  echo "pack: $(grep '^name ' "$FROM/PACK-INFO" 2> /dev/null | cut -d' ' -f2) ($(grep '^git_commit ' "$FROM/PACK-INFO" 2> /dev/null | cut -d' ' -f2))"
  echo "target: $TO"
  for kind in new changed same stale; do echo "$kind: $(wc -l < "$WORK/$kind")"; done
  for kind in changed new stale; do
    echo "== $kind"
    cat "$WORK/$kind"
  done
} > "$REPORT"
sed -n '1,6p' "$REPORT"
echo "== changed (first 60)"; head -60 "$WORK/changed"
echo "== new (first 40)"; head -40 "$WORK/new"
echo "== stale, not deleted (first 60)"; head -60 "$WORK/stale"
echo "full report: $REPORT"

if [ "$APPLY" = 1 ]; then
  if [ -s "$WORK/changed" ]; then
    BACKUP="$FROM/../overwritten-$STAMP.tar.gz"
    tar -czf "$BACKUP" -C "$TO" -T "$WORK/changed"
    echo "saved the $(wc -l < "$WORK/changed") file(s) to be overwritten in $BACKUP"
  fi
  cat "$WORK/new" "$WORK/changed" > "$WORK/copy"
  if [ -s "$WORK/copy" ]; then
    tar -cf - -C "$FROM" -T "$WORK/copy" | tar -xf - -C "$TO"
  fi
  cp "$FROM/PACK-INFO" "$TO/PACK-INFO" 2> /dev/null || true
  (cd "$TO" && sha256sum -c --quiet "$WORK/install.sha256") || { echo "STOP: the installed files do not verify"; exit 1; }
  echo "INSTALL_VERIFIED $(wc -l < "$WORK/install.sha256") files in $TO"
else
  echo "REPORT_ONLY: nothing was changed; add --apply to install"
fi
