"""Pack the committed code and materials for the cluster: one .tar.gz with a checksum list inside.

    python run/pack.py            -> packs/dose-<commit>.tar.gz

The pack holds materials/ and run/ exactly as in the last commit (git archive, so with the line endings Linux
needs), plus MANIFEST.sha256 (every file's SHA-256, checked on the cluster by tools/cluster-sync/send.sh) and
PACK-INFO (the commit; every job logs it). It refuses to pack while materials/ or run/ have uncommitted changes, so
that what runs on the cluster is always a commit. Send it with
    bash tools/cluster-sync/send.sh packs/dose-<commit>.tar.gz
and install it with the commands in run/CLUSTER.md.
"""
import hashlib
import io
import subprocess
import sys
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATHS = ["materials", "run"]


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout


def main():
    if git("status", "--porcelain", "--", *PATHS).strip():
        sys.exit("materials/ or run/ has uncommitted changes: commit them first")
    commit = git("rev-parse", "HEAD").decode().strip()
    archive = tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", "HEAD", *PATHS)))
    files = {m.name: archive.extractfile(m).read() for m in archive.getmembers() if m.isfile()}
    manifest = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items()))
    info = (f"git_commit {commit}\ncreated_utc {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n"
            f"files {len(files)}\n")
    files["MANIFEST.sha256"] = manifest.encode()
    files["PACK-INFO"] = info.encode()
    out = ROOT / "packs" / f"dose-{commit[:7]}.tar.gz"
    out.parent.mkdir(exist_ok=True)
    with tarfile.open(out, "w:gz") as tar:
        for name, data in sorted(files.items()):
            member = tarfile.TarInfo(name)
            member.size, member.mtime, member.mode = len(data), int(time.time()), 0o644
            tar.addfile(member, io.BytesIO(data))
    print(f"{out.relative_to(ROOT)}: {len(files) - 2} files from commit {commit[:7]}, {out.stat().st_size / 1e3:.0f} kB")


if __name__ == "__main__":
    main()
