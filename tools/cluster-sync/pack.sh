#!/bin/bash
# Pack what the cluster needs from this checkout into one tar.gz with a checksum manifest (runbook, part B).
# Run from Git Bash anywhere inside the repository:
#   bash tools/cluster-sync/pack.sh            -> $OUT/triage-sync-<stamp>.tar.gz (+ .sha256, PACK-INFO)
#   OUT=/some/dir bash tools/cluster-sync/pack.sh
# What goes in: the files git would commit (tracked and untracked, not ignored) under kit/, experiment/,
# paper/generated/, docs/variants/, docs/cluster-runbook.md and tools/cluster-sync/. .gitignore already keeps out
# kit/.venv, caches, kit/results, kit/demo, kit/logs, kit/paper-out, kit/mech/data, kit/.env and the cases'
# data/. The cases' committed results/ go to reference/scenarios/<case>/results/, so that the cluster's analysis
# can be compared with them without overwriting them (tools/cluster-sync/compare_generated.py).
# Shell scripts, sbatch scripts and kit/cluster/exclude-nodes are converted to LF (sbatch rejects CRLF), and the
# packer stops if any of them still holds a carriage return. MANIFEST.sha256 (inside, at the root) lists every
# file's SHA-256; PACK-INFO records the git commit, how many files differ from it, and the date.
set -euo pipefail
REPO=$(git rev-parse --show-toplevel)
cd "$REPO"
OUT=${OUT:-$HOME/.uc3-sync}
STAMP=$(date -u +%Y%m%d-%H%M%S)
NAME=triage-sync-$STAMP
STAGE="$OUT/stage-$STAMP"
mkdir -p "$STAGE"
trap 'rm -rf "$STAGE"' EXIT

PATHS=(kit experiment paper/generated docs/variants docs/cluster-runbook.md tools/cluster-sync)
git ls-files -z --cached --others --exclude-standard -- "${PATHS[@]}" \
  | while IFS= read -r -d '' f; do [ -f "$f" ] && printf '%s\0' "$f"; done \
  | grep -zv -E '(^|/)(__pycache__|\.pytest_cache|\.venv)/|\.pyc$|^kit/\.env$' > "$STAGE.list" || true
count=$(tr -cd '\0' < "$STAGE.list" | wc -c)
[ "$count" -gt 0 ] || { echo "nothing to pack"; exit 1; }
tar --null -T "$STAGE.list" -cf - | tar -xf - -C "$STAGE"
rm -f "$STAGE.list"

# The committed results of each case are a reference for the comparison, not files to install.
for results in "$STAGE"/experiment/scenarios/*/results; do
  [ -d "$results" ] || continue
  case=$(basename "$(dirname "$results")")
  mkdir -p "$STAGE/reference/scenarios/$case"
  mv "$results" "$STAGE/reference/scenarios/$case/results"
done

# LF for everything a shell or sbatch reads. (Carriage returns are counted with tr: Git Bash's grep drops a
# trailing CR from its pattern and would match every line.)
has_cr() { [ "$(tr -cd '\r' < "$1" | wc -c)" -gt 0 ]; }
converted=0
bad=""
while IFS= read -r -d '' f; do
  if has_cr "$f"; then sed -i 's/\r$//' "$f"; converted=$((converted + 1)); fi
  if has_cr "$f"; then bad+=" $f"; fi
done < <(find "$STAGE" -type f \( -name '*.sh' -o -name '*.sbatch' -o -path '*/kit/cluster/exclude-nodes' \) -print0)
[ -z "$bad" ] || { echo "STOP: carriage returns left in:$bad"; exit 1; }

commit=$(git rev-parse HEAD)
dirty=$(git status --porcelain -- "${PATHS[@]}" | wc -l)
{
  echo "name $NAME"
  echo "created_utc $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "git_commit $commit"
  echo "git_branch $(git rev-parse --abbrev-ref HEAD)"
  echo "files_differing_from_commit $dirty"
  echo "files $count"
  echo "lf_converted $converted"
} > "$STAGE/PACK-INFO"
# "hash  path" lines, paths relative to the pack's root (Git Bash's sha256sum marks files "*./path").
(cd "$STAGE" && find . -type f -print0 | sort -z | xargs -0 sha256sum | sed -E 's/^([0-9a-f]{64}) [ *]\.\//\1  /') \
  > "$STAGE.manifest"
mv "$STAGE.manifest" "$STAGE/MANIFEST.sha256"

tar --sort=name --owner=0 --group=0 --numeric-owner -cf - -C "$STAGE" . | gzip -n -9 > "$OUT/$NAME.tar.gz"
(cd "$OUT" && sha256sum "$NAME.tar.gz" > "$NAME.tar.gz.sha256")
cp "$STAGE/PACK-INFO" "$OUT/$NAME.PACK-INFO"
size=$(wc -c < "$OUT/$NAME.tar.gz")
echo "packed $count files ($converted converted to LF) into $OUT/$NAME.tar.gz: $size bytes,"
echo "  base64 $(( (size + 2) / 3 * 4 )) characters; sha256 $(cut -d' ' -f1 < "$OUT/$NAME.tar.gz.sha256")"
echo "  git $commit, $dirty file(s) differ from it$([ "$dirty" -gt 0 ] && echo ': commit first if this pack is what the cluster should run')"
echo "PACKED $OUT/$NAME.tar.gz"
