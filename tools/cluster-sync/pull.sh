#!/bin/bash
# Copy one file from the cluster to this PC through the relay, in chunks, checking every chunk and the whole.
#   bash tools/cluster-sync/pull.sh REMOTE_FILE LOCAL_FILE [--chunk-mb N] [--dry-run]
# Meant for small and medium files: a paper-out tarball, a gate report, a coding sheet, a checksum manifest.
# Each chunk is printed on the cluster as base64 between two marker lines, so it passes through the login
# window, which shows it (minimise the window during a large pull), and into the relay's out.log, from which it
# is decoded here. Each call costs about 2 s of polling, so chunks are 8 MiB by default (16 MiB came through
# a local stand-in of the relay in 5 s with 8 MiB chunks, in 15 s with 2 MiB). On the cluster the window and
# the ssh link add their limits; expect roughly 1-3 MB of base64 per second (1.37 characters per byte): a
# 100 MB file takes about 1-2.5 minutes, a 1 GB archive 8-25 minutes and adds 1.4 GB to out.log. For anything beyond
# a few hundred MB, the author's own transfer is faster and safer (runbook, step A6: scp or WinSCP with the
# OTP, or the browser at uc3-webdav). A stopped pull resumes: LOCAL_FILE.part keeps the chunks that arrived.
set -euo pipefail
SRC=${1:?usage: pull.sh REMOTE_FILE LOCAL_FILE [--chunk-mb N] [--dry-run]}
DEST=${2:?missing the local file}
shift 2
MB=8 DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --chunk-mb) MB=${2:?}; shift ;;
    --dry-run) DRY=1 ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
  shift
done
case "$SRC" in *\'* | *' '*) echo "the remote path must not contain quotes or spaces"; exit 2 ;; esac
RC=${RC:-$(cd "$(dirname "$0")/../cluster-relay" && pwd)/rc.sh}
remote() {
  if [ "$DRY" = 1 ]; then echo "DRY-RUN: $1"; return 0; fi
  bash "$RC" "$1" "${2:-120}"
}

info=$(remote "echo PULLINFO \$(stat -c %s '$SRC') \$(sha256sum < '$SRC' | cut -c1-64)" 300 || true)
if [ "$DRY" = 1 ]; then
  echo "$info"
  echo "DRY-RUN: then one command per $MB MiB chunk:"
  remote "echo PART 0 \$(dd if='$SRC' bs=1048576 skip=0 count=$MB status=none | sha256sum | cut -c1-64); echo __B64__; dd if='$SRC' bs=1048576 skip=0 count=$MB status=none | base64 -w 76; echo __B64_END__"
  exit 0
fi
read -r _ size sha < <(grep '^PULLINFO' <<< "$info") || { echo "$info"; echo "STOP: no such file on the cluster?"; exit 1; }
[ -n "${sha:-}" ] || { echo "$info"; echo "STOP: no size and checksum for $SRC"; exit 1; }
bytes=$((MB * 1048576))
n=$(( (size + bytes - 1) / bytes ))
[ "$n" -gt 0 ] || n=1
PART="$DEST.part"
[ -f "$PART" ] || : > "$PART"
have=$(wc -c < "$PART")
first=$((have / bytes))
truncate -s $((first * bytes)) "$PART" 2> /dev/null || { head -c $((first * bytes)) "$PART" > "$PART.tmp"; mv "$PART.tmp" "$PART"; }
echo "$SRC: $size bytes, sha256 $sha; $n chunk(s) of $MB MiB, starting at chunk $first"
start=$(date +%s)
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
for ((i = first; i < n; i++)); do
  ok=0
  for try in 1 2 3; do
    dd="dd if='$SRC' bs=1048576 skip=$((i * MB)) count=$MB status=none"
    out=$(remote "echo PART $i \$($dd | sha256sum | cut -c1-64); echo __B64__; $dd | base64 -w 76; echo __B64_END__" \
      $((60 + 30 * MB)) || true)
    want=$(grep -m1 "^PART $i " <<< "$out" | cut -d' ' -f3)
    awk '/^__B64__$/ {f = 1; next} /^__B64_END__$/ {f = 0} f' <<< "$out" | base64 -d > "$tmp" 2> /dev/null || true
    if [ -n "$want" ] && [ "$(sha256sum < "$tmp" | cut -c1-64)" = "$want" ]; then ok=1; break; fi
    echo "chunk $i: no match (try $try)"
  done
  [ "$ok" = 1 ] || { echo "STOP: chunk $i did not arrive intact; run the same command again to resume"; exit 1; }
  cat "$tmp" >> "$PART"
  printf 'chunk %d of %d ok (%ds)\n' $((i + 1)) "$n" $(( $(date +%s) - start ))
done
[ "$(sha256sum < "$PART" | cut -c1-64)" = "$sha" ] || { echo "STOP: the whole file does not match; delete $PART and pull again"; exit 1; }
mv "$PART" "$DEST"
echo "PULL_VERIFIED $DEST ($size bytes, sha256 $sha)"
