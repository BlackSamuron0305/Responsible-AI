#!/bin/bash
# Test the sync tools end to end on this PC, without the cluster: a local bash stands in for the cluster's shell
# and reads the relay's cmds.sh as the real login window does (tail -f into bash -s, output to out.log). Then the
# real rc.sh, send.sh, remote-install.sh and pull.sh run against it.
#   bash tools/cluster-sync/test-loopback.sh [WORK_DIR]
# It packs the checkout (pack.sh), sends the pack in 64 KiB chunks, checks SYNC_VERIFIED, resends with --resume
# after a chunk is lost, installs it into an empty "checkout" (report, --apply, INSTALL_VERIFIED), changes a
# file and installs again (backup of the overwritten file), and pulls a 3 MB file back in 1 MiB chunks. Prints
# LOOPBACK_OK at the end. Uses its own RELAY_DIR, so a real login window is not disturbed.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
W=${1:-$(mktemp -d)}
mkdir -p "$W"
W=$(cd "$W" && pwd)
export RELAY_DIR="$W/relay" WS="$W/ws"
export RC="$HERE/../cluster-relay/rc.sh"
rm -rf "$RELAY_DIR" "$WS" "$W/out"
mkdir -p "$RELAY_DIR" "$WS/triage"
: > "$RELAY_DIR/cmds.sh"
: > "$RELAY_DIR/out.log"
(tail -n +1 -f "$RELAY_DIR/cmds.sh" | (cd "$WS" && bash -s) >> "$RELAY_DIR/out.log" 2>&1) &
SESSION=$!
cleanup() { echo exit >> "$RELAY_DIR/cmds.sh"; sleep 2; echo >> "$RELAY_DIR/cmds.sh"; kill "$SESSION" 2> /dev/null || true; }
trap cleanup EXIT
fail() { echo "LOOPBACK_FAILED: $*"; tail -20 "$RELAY_DIR/out.log"; exit 1; }

echo "== pack"
PACK=$(OUT="$W/out" bash "$HERE/pack.sh" | tee /dev/stderr | sed -n 's/^PACKED //p')
[ -f "$PACK" ] || fail "no pack"
NAME=$(basename "$PACK" .tar.gz)

echo "== dry run"
bash "$HERE/send.sh" "$PACK" --dry-run --chunk 262144 | tail -4
[ ! -e "$WS/sync" ] || fail "the dry run created files"

echo "== send (the default 64 KiB chunks)"
t0=$(date +%s)
bash "$HERE/send.sh" "$PACK" | tail -3
grep -q "SYNC_VERIFIED" "$RELAY_DIR/out.log" || fail "no SYNC_VERIFIED"
echo "sent in $(( $(date +%s) - t0 ))s"

echo "== resume after a lost chunk"
DIR="$WS/sync/$NAME"
base64 -w 0 < "$PACK" > "$W/pack.b64"
(cd "$W" && rm -f q.* && split -b 262144 -d -a 5 pack.b64 q.)
for f in "$W"/q.*; do cp "$f" "$DIR/p.${f##*.}"; done
rm -f "$DIR/p.00001"
out=$(bash "$HERE/send.sh" "$PACK" --chunk 262144 --resume --no-extract)
echo "$out" | grep -q "holds $(( $(ls "$W"/q.* | wc -l) - 1 )) chunk" || fail "resume did not see the chunks: $out"
[ "$(echo "$out" | grep -c '^chunk .* ok')" -eq 1 ] || fail "resume sent more than the lost chunk: $out"
echo "$out" | grep -q PACK_VERIFIED || fail "no PACK_VERIFIED after resume"
echo "resume sent 1 chunk"

echo "== install"
bash "$HERE/remote-install.sh" --from "$DIR/tree" --to "$WS/triage" | grep -E '^(new|changed|same|stale):|REPORT_ONLY'
[ ! -e "$WS/triage/kit" ] || fail "the report-only run installed files"
bash "$HERE/remote-install.sh" --from "$DIR/tree" --to "$WS/triage" --apply | grep -E 'INSTALL_VERIFIED' || fail "install"
[ -f "$WS/triage/kit/cluster/vllm.sbatch" ] && [ ! -e "$WS/triage/reference" ] || fail "install layout"
[ "$(tr -cd '\r' < "$WS/triage/kit/cluster/exclude-nodes" | wc -c)" -eq 0 ] || fail "CRLF in exclude-nodes"
echo "changed" >> "$WS/triage/kit/README.md"
echo "old" > "$WS/triage/kit/stale-file.txt"
out=$(bash "$HERE/remote-install.sh" --from "$DIR/tree" --to "$WS/triage" --apply)
echo "$out" | grep -q '^changed: 1' || fail "the changed file was not seen: $out"
echo "$out" | grep -q 'kit/stale-file.txt' || fail "the stale file was not listed"
[ -f "$WS/triage/kit/stale-file.txt" ] || fail "the stale file was deleted"
ls "$WS/sync/$NAME"/overwritten-*.tar.gz > /dev/null || fail "no backup of the overwritten file"
echo "reinstall: 1 changed file restored and backed up, the stale file listed and kept"

echo "== pull (3 MB, 1 MiB chunks)"
head -c 3000000 /dev/urandom > "$WS/big.bin"
t0=$(date +%s)
bash "$HERE/pull.sh" "$WS/big.bin" "$W/big.bin" --chunk-mb 1 | tail -1
cmp "$WS/big.bin" "$W/big.bin" || fail "the pulled file differs"
echo "pulled in $(( $(date +%s) - t0 ))s"

echo "LOOPBACK_OK"
