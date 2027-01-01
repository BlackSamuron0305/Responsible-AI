"""Export every draw.io figure in this folder to a cropped PDF next to it, for the paper.

    python paper/figures/export.py

The .drawio files are the sources (drawn with the draw.io MCP tools and editable in draw.io); the PDFs are what
main.tex includes and are committed, so building the paper does not need draw.io. Run this after changing a figure.
Needs draw.io desktop (set DRAWIO to its executable if it is not in the usual place).
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANDIDATES = [Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "draw.io" / "draw.io.exe",
              Path(r"C:\Program Files\draw.io\draw.io.exe")]
DRAWIO = os.environ.get("DRAWIO") or next((str(p) for p in CANDIDATES if p.exists()), "draw.io")


def main():
    sources = sorted(HERE.glob("*.drawio"))
    if not sources:
        sys.exit("no .drawio files here")
    for src in sources:
        out = src.with_suffix(".pdf")
        result = subprocess.run([DRAWIO, "--export", "--format", "pdf", "--crop", "--output", str(out), str(src)],
                                capture_output=True, text=True)
        if result.returncode != 0 or not out.exists():
            sys.exit(f"export failed for {src.name}: {result.stderr.strip() or result.stdout.strip()}")
        print(f"{src.name} -> {out.name} ({out.stat().st_size // 1024} kB)")


if __name__ == "__main__":
    main()
