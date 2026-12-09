"""Build the course paper, count its main text, and delete everything LaTeX leaves behind except the PDF.

Usage, from anywhere:
    python paper/build.py           build -> paper/main.pdf, count the characters, delete the leftovers
    python paper/build.py --clean   only delete the leftovers (the build folder and any auxiliary file)

The build runs latexmk twice: the first pass makes the PDF that count_chars.py counts, and count_chars.py writes
charcount.tex, which the title page shows; the second pass puts that count on the title page. Afterwards only
main.pdf (next to main.tex) and charcount.tex remain. The character count is printed; a count outside the course
limit does not stop the build.
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"  # latexmk's output folder while it runs; deleted afterwards
PDF = HERE / "main.pdf"
LEFTOVERS = ("*.aux", "*.bbl", "*.blg", "*.fdb_latexmk", "*.fls", "*.log", "*.out", "*.toc", "*.lof", "*.lot",
             "*.synctex.gz", "*.bcf", "*.run.xml", "*.xdv", "*.nav", "*.snm", "*.vrb")


def clean():
    """Delete the build folder and any auxiliary file in this folder or below it; keep sources and main.pdf."""
    if BUILD.exists():
        shutil.rmtree(BUILD)
    for pattern in LEFTOVERS:
        for path in HERE.rglob(pattern):
            path.unlink()


def latexmk():
    # -pdf: pdflatex; -outdir: every generated file goes to build/; -bibtex: run BibTeX when the citations change;
    # -g: rebuild even if latexmk thinks the PDF is up to date.
    result = subprocess.run(["latexmk", "-pdf", f"-outdir={BUILD.name}", "-bibtex", "-g", "-interaction=nonstopmode",
                             "-halt-on-error", "main.tex"], cwd=HERE, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if result.returncode != 0:
        log = BUILD / "main.log"
        tail = log.read_text(encoding="utf-8", errors="replace")[-3000:] if log.exists() else result.stdout[-3000:]
        sys.exit(f"LaTeX failed; the end of the log:\n{tail}")


def main():
    if "--clean" in sys.argv[1:]:
        clean()
        print("cleaned")
        return
    latexmk()
    count = subprocess.run([sys.executable, "count_chars.py", str(BUILD / "main.pdf")], cwd=HERE,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    latexmk()
    shutil.copy2(BUILD / "main.pdf", PDF)
    clean()
    print(count.stdout.strip() or count.stderr.strip())
    print(f"PDF: {PDF}")


if __name__ == "__main__":
    main()
