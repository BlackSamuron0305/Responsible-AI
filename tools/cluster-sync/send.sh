#!/bin/bash
# Send a pack (tools/cluster-sync/pack.sh) to the cluster through the relay, chunk by chunk, and check it there.
#   bash tools/cluster-sync/send.sh PACK.tar.gz                 send, reassemble, verify, unpack into <dir>/tree
#   bash tools/cluster-sync/send.sh PACK.tar.gz --dry-run       print the commands (payloads shortened), send nothing
#   bash tools/cluster-sync/send.sh PACK.tar.gz --dry-run --write FILE   write the full commands to FILE
#   bash tools/cluster-sync/send.sh PACK.tar.gz --resume        skip the chunks the cluster already holds intact
# Options: --remote-dir DIR (default $WS/sync/<pack name>), --chunk N (base64 characters per chunk, a multiple
# of 4; default 65536), --no-extract. RELAY_DIR and RC (path of rc.sh) as for tools/cluster-relay/rc.sh.
#
# Needs the login window of tools/cluster-relay/open.sh, logged in (__LOGGED_IN__). Each chunk is one rc.sh call:
# `printf '%s' '<base64>' > <dir>/p.NNNNN`, answered with the chunk's size and SHA-256, which must match the local
# chunk (three tries). rc.sh passes the command as one argument (Git Bash hands even 1 MB to a child bash) and the
# remote bash reads it as one line from the ssh pipe (no terminal, so no line-length limit); 64 KiB keeps each
# line short for the remote bash, which reads its script byte by byte, and the cost is the round trip: about
# 1-1.5 s per chunk (rc.sh polls every 0.5 s, the window's tail -f every 1 s), i.e. 1.7 MB of base64 in about
# 30-40 s. The remote side then concatenates the chunks, decodes them, checks the pack's SHA-256, unpacks it into
# <dir>/tree and checks every file against MANIFEST.sha256. Nothing outside <dir> is touched: installing the tree
# into the checkout is tools/cluster-sync/remote-install.sh, a separate step.
set -euo pipefail
PACK=${1:?usage: send.sh PACK.tar.gz [--dry-run [--write FILE]] [--resume] [--remote-dir DIR] [--chunk N]}
shift
DRY=0 WRITE="" RESUME=0 EXTRACT=1 CHUNK=65536
# The workspace on the cluster: $WS, else built from the cluster login (CLUSTER_USER, else the User of the ssh
# alias uc3, read from ~/.ssh/config without connecting).
CLUSTER_USER=${CLUSTER_USER:-$(ssh -G uc3 2>/dev/null | awk 'tolower($1) == "user" {print $2; exit}')}
WS=${WS:-/pfs/work9/workspace/scratch/${CLUSTER_USER:?set WS or CLUSTER_USER to your cluster login}-llm}
NAME=$(basename "$PACK" .tar.gz)
DIR="$WS/sync/$NAME"
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --write) WRITE=${2:?}; shift ;;
    --resume) RESUME=1 ;;
    --no-extract) EXTRACT=0 ;;
    --remote-dir) DIR=${2:?}; shift ;;
    --chunk) CHUNK=${2:?}; shift ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
  shift
done
[ $((CHUNK % 4)) -eq 0 ] && [ "$CHUNK" -ge 1024 ] || { echo "--chunk must be a multiple of 4 and at least 1024"; exit 2; }
[ -f "$PACK" ] || { echo "no pack $PACK"; exit 2; }
case "$DIR" in *\'* | *' '*) echo "the remote directory must not contain quotes or spaces"; exit 2 ;; esac
RC=${RC:-$(cd "$(dirname "$0")/../cluster-relay" && pwd)/rc.sh}
TIMEOUT=${TIMEOUT:-60}

SHA=$(sha256sum < "$PACK" | cut -c1-64)
if [ -f "$PACK.sha256" ] && [ "$(cut -c1-64 < "$PACK.sha256")" != "$SHA" ]; then
  echo "STOP: $PACK does not match $PACK.sha256"; exit 1
fi
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
base64 -w 0 < "$PACK" > "$WORK/pack.b64"
(cd "$WORK" && split -b "$CHUNK" -d -a 5 pack.b64 p.)
mapfile -t CHUNKS < <(cd "$WORK" && ls p.*)
N=${#CHUNKS[@]}
echo "pack $NAME: $(wc -c < "$PACK") bytes, sha256 $SHA, $(wc -c < "$WORK/pack.b64") base64 characters in $N chunks of $CHUNK"
echo "remote directory $DIR"

[ -n "$WRITE" ] && : > "$WRITE"
remote() {  # remote COMMAND TIMEOUT: run it through rc.sh (or print it in a dry run); prints the output
  local cmd=$1 shown
  if [ "$DRY" = 1 ]; then
    shown=$(printf '%s' "$cmd" | sed -E "s/'([A-Za-z0-9+\/=]{32})[A-Za-z0-9+\/=]{32,}'/'\1...'/")
    echo "DRY-RUN: $shown"
    [ -n "$WRITE" ] && printf '%s\n' "$cmd" >> "$WRITE"
    return 0
  fi
  bash "$RC" "$cmd" "${2:-$TIMEOUT}"
}

out=$(remote "mkdir -p '$DIR' && echo READY '$DIR'" 30 || true)
grep -q "^READY" <<< "$out" || [ "$DRY" = 1 ] \
  || { echo "$out"; echo "STOP: the cluster did not answer; is the login window open and logged in?"; exit 1; }

declare -A HAVE=()
if [ "$RESUME" = 1 ] && [ "$DRY" = 0 ]; then
  listing=$(remote "(cd '$DIR' && for f in p.*; do [ -f \"\$f\" ] && sha256sum \"\$f\"; done)" 120 || true)
  while read -r hash file; do
    HAVE[$(basename "${file#\*}")]=$hash
  done < <(grep -E '^[0-9a-f]{64} ' <<< "$listing" || true)
  echo "the cluster holds ${#HAVE[@]} chunk(s) already"
fi

start=$(date +%s)
sent=0
for f in "${CHUNKS[@]}"; do
  want=$(sha256sum < "$WORK/$f" | cut -c1-64)
  size=$(wc -c < "$WORK/$f")
  [ "${HAVE[$f]:-}" = "$want" ] && continue
  cmd="printf '%s' '$(cat "$WORK/$f")' > '$DIR/$f' && echo \"CHUNK $f \$(wc -c < '$DIR/$f') \$(sha256sum < '$DIR/$f' | cut -c1-64)\""
  ok=0
  for try in 1 2 3; do
    out=$(remote "$cmd" || true)
    if grep -q "^CHUNK $f $size $want\$" <<< "$out" || [ "$DRY" = 1 ]; then ok=1; break; fi
    echo "chunk $f: no match (try $try)"
  done
  [ "$ok" = 1 ] || { echo "STOP: chunk $f did not arrive intact; run again with --resume"; exit 1; }
  sent=$((sent + 1))
  [ "$DRY" = 1 ] || printf 'chunk %s ok (%d of %d, %ds)\n' "$f" "$sent" "$N" "$(( $(date +%s) - start ))"
done

assemble="(cd '$DIR' && n=\$(ls p.* | wc -l) && [ \"\$n\" -eq $N ] && cat p.* > pack.b64 && base64 -d pack.b64 > '$NAME.tar.gz'"
assemble+=" && echo '$SHA  $NAME.tar.gz' | sha256sum -c --quiet - && rm -f pack.b64 p.* && echo PACK_VERIFIED $NAME.tar.gz)"
out=$(remote "$assemble" 300 || true)
grep -q '^PACK_VERIFIED' <<< "$out" || [ "$DRY" = 1 ] || { echo "$out"; echo "STOP: the pack did not verify on the cluster"; exit 1; }
[ "$DRY" = 1 ] || echo "PACK_VERIFIED on the cluster: $DIR/$NAME.tar.gz"
if [ "$EXTRACT" = 1 ]; then
  extract="(cd '$DIR' && rm -rf tree && mkdir tree && tar -xzf '$NAME.tar.gz' -C tree && cd tree"
  extract+=" && sha256sum -c --quiet MANIFEST.sha256 && echo SYNC_VERIFIED \$(wc -l < MANIFEST.sha256) files in '$DIR/tree')"
  out=$(remote "$extract" 300 || true)
  grep -q '^SYNC_VERIFIED' <<< "$out" || [ "$DRY" = 1 ] || { echo "$out"; echo "STOP: the unpacked files did not verify"; exit 1; }
  [ "$DRY" = 1 ] || grep '^SYNC_VERIFIED' <<< "$out"
fi
echo "next (a dry run, changes nothing): bash $DIR/tree/tools/cluster-sync/remote-install.sh --from $DIR/tree --to \$WS/triage"
[ "$DRY" = 1 ] && echo "DRY_RUN: $((N + 2 + EXTRACT)) commands, nothing sent"
exit 0
