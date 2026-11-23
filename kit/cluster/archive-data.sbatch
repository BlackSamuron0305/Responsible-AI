#!/bin/bash
#SBATCH --job-name=archive-data
#SBATCH --partition=cpu_il
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=32gb
#SBATCH --time=02:00:00
#SBATCH --output=archive-data_%j.out
#
# Data rescue (runbook, part A): a checksum manifest of every log and trial table of the checkout, compressed
# archives of them and of the code, checksums of the archives, a copy in $HOME (backed up to tape, does not
# expire), and a list of the model folders with their Hugging Face commits. It reads the checkout and writes only
# into OUT and the copy in $HOME; it deletes nothing. It needs nothing from the kit, so it runs before the kit is
# updated. Submit from the folder that should receive the job log:
#   mkdir -p $WS/archive && cd $WS/archive && sbatch /path/to/archive-data.sbatch [ROOT] [OUT]
# ROOT: the checkout (default $WS/triage); OUT: default $WS/archive/<date>. HOME_COPY=0 skips the copy in
# $HOME; HASH_WEIGHTS=1 also hashes the model weights (hundreds of GB: hours); COMPRESSOR=zstd|pigz|gzip
# (default: zstd where installed, else pigz, else gzip).
# For a quick run on the development queue: sbatch --partition=dev_cpu_il --time=00:30:00 ...
set -euo pipefail
WS=${WS:-/pfs/work9/workspace/scratch/ma_lsandouk-llm}
ROOT=$(readlink -f "${1:-$WS/triage}")
STAMP=$(date +%Y%m%d-%H%M)
OUT=$(readlink -m "${2:-$WS/archive/$STAMP}")
CPUS=${SLURM_CPUS_PER_TASK:-4}
mkdir -p "$OUT"
echo "node=$(hostname) root=$ROOT out=$OUT started=$(date -Is)"
cd "$ROOT"
shopt -s nullglob

COMPRESSOR=${COMPRESSOR:-auto}  # zstd (smallest; Windows needs 7-Zip ZS or zstd to unpack), pigz or gzip
if [ "$COMPRESSOR" != auto ] && ! command -v "$COMPRESSOR" > /dev/null; then echo "no $COMPRESSOR here"; exit 1; fi
if { [ "$COMPRESSOR" = auto ] || [ "$COMPRESSOR" = zstd ]; } && command -v zstd > /dev/null; then
  EXT=tar.zst; compress() { zstd -T"$CPUS" -10 -q -o "$1"; }; check() { zstd -tq "$1"; }; list() { zstd -dc "$1" | tar -tf -; }
elif [ "$COMPRESSOR" != gzip ] && command -v pigz > /dev/null; then
  EXT=tar.gz; compress() { pigz -p "$CPUS" > "$1"; }; check() { pigz -t "$1"; }; list() { tar -tzf "$1"; }
else
  EXT=tar.gz; compress() { gzip > "$1"; }; check() { gzip -t "$1"; }; list() { tar -tzf "$1"; }
fi

# 1. What holds data: the old layout's data and logs, the case folders' logs and tables, the job logs, the
#    steering output and the stimulus-analysis files.
DATA=()
for d in experiment/data experiment/logs experiment/scenarios/*/data kit/logs kit/mech/data dev; do
  [ -e "$d" ] && DATA+=("$d")
done
[ ${#DATA[@]} -gt 0 ] || { echo "NO_DATA under $ROOT"; exit 1; }
find "${DATA[@]}" \( -name .venv -o -name __pycache__ \) -prune -o -type f -print0 | sort -z > "$OUT/data.list0"
find . \( -name .venv -o -name __pycache__ -o -name .pytest_cache -o -path ./experiment/data -o -path ./experiment/logs \
  -o -path './experiment/scenarios/*/data' -o -path ./kit/logs -o -path ./kit/mech/data -o -path ./dev \) -prune \
  -o -type f -print0 | sort -z > "$OUT/code.list0"
echo "data files: $(tr -cd '\0' < "$OUT/data.list0" | wc -c); code files: $(tr -cd '\0' < "$OUT/code.list0" | wc -c)"
du -sh "${DATA[@]}" | tee "$OUT/sizes.txt"

# 2. Checksums of every data file (paths relative to ROOT) and their sizes.
xargs -0 -a "$OUT/data.list0" -P "$CPUS" -n 64 sha256sum | sort -k 2 > "$OUT/MANIFEST-files.sha256"
xargs -0 -a "$OUT/data.list0" stat -c '%s %y %n' > "$OUT/MANIFEST-files.sizes"
echo "manifest: $(wc -l < "$OUT/MANIFEST-files.sha256") files, $(awk '{s += $1} END {printf "%.2f GB", s / 1e9}' "$OUT/MANIFEST-files.sizes")"

# 3. The archives, tested and listed against the file lists.
for part in data code; do
  name="triage-$part-$STAMP.$EXT"
  tar --null -T "$OUT/$part.list0" -cf - | compress "$OUT/$name"
  check "$OUT/$name"
  n=$(list "$OUT/$name" | grep -vc '/$' || true)
  want=$(tr -cd '\0' < "$OUT/$part.list0" | wc -c)
  [ "$n" -eq "$want" ] || { echo "ARCHIVE_INCOMPLETE $name: $n of $want files"; exit 1; }
  echo "$name: $n files, $(du -h "$OUT/$name" | cut -f1)"
done

# 4. The model folders: size, config hash and the Hugging Face commit the download recorded.
{
  for d in "$WS"/models/*/; do
    m=$(basename "$d")
    commit=$(head -1 "$d/.cache/huggingface/download/config.json.metadata" 2> /dev/null || echo "?")
    echo "$m size=$(du -sh "$d" 2> /dev/null | cut -f1) config_sha256=$(sha256sum "$d/config.json" 2> /dev/null | cut -c1-16) hf_commit=$commit"
    [ "${HASH_WEIGHTS:-0}" = 1 ] && (cd "$d" && find . -maxdepth 1 -name '*.safetensors' -print0 | sort -z | xargs -0 sha256sum)
  done
} > "$OUT/models.txt" 2>&1 || true
cat "$OUT/models.txt"

# 5. Checksums of everything in OUT, and the copy in $HOME (quota for Mannheim users: 250 GiB).
(cd "$OUT" && sha256sum triage-*."$EXT" MANIFEST-files.sha256 MANIFEST-files.sizes models.txt sizes.txt > ARCHIVES.sha256)
cat "$OUT/ARCHIVES.sha256"
if [ "${HOME_COPY:-1}" = 1 ]; then
  DEST="$HOME/triage-archive/$STAMP"
  need=$(du -sb "$OUT" | cut -f1)
  have=$(du -sb "$HOME" 2> /dev/null | cut -f1)
  if [ $((need + have)) -gt $((240 * 1024 * 1024 * 1024)) ]; then
    echo "HOME_COPY_SKIPPED: $((need / 1048576)) MB would bring \$HOME near its 250 GiB quota"
  else
    mkdir -p "$DEST"
    cp -p "$OUT"/triage-*."$EXT" "$OUT"/MANIFEST-files.* "$OUT"/models.txt "$OUT"/sizes.txt "$OUT"/ARCHIVES.sha256 "$DEST/"
    (cd "$DEST" && sha256sum -c --quiet ARCHIVES.sha256) && echo "HOME_COPY_VERIFIED $DEST"
  fi
fi
echo "ARCHIVE_DONE out=$OUT finished=$(date -Is)"
