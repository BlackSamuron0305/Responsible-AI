"""Build the course paper, count its main text, and delete everything LaTeX leaves behind except the PDF.

Usage, from anywhere:
    python paper/build.py           build -> paper/main.pdf, count the characters, delete the leftovers
    python paper/build.py --clean   only delete the leftovers (the build folder and any auxiliary file)

The build runs latexmk twice: the first pass makes a PDF with empty figures, which count_chars.py counts, so that the
labels inside figures do not count; count_chars.py writes charcount.tex, which the last page shows. The second pass
makes the real PDF with that count on the last page. Afterwards only
main.pdf (next to main.tex) and charcount.tex remain, and, if the git-ignored matrikel.tex gives the matriculation
number, a copy of the PDF named <number>_DWS203_2026.pdf. Both PDFs are committed,
unsigned. The character count is printed; a count outside the course limit does not stop the build.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave no __pycache__ next to the paper
from count_chars import main_text  # noqa: E402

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


def latexmk(*options):
    # -pdf: pdflatex; -outdir: every generated file goes to build/; -bibtex: run BibTeX when the citations change;
    # -g: rebuild even if latexmk thinks the PDF is up to date.
    result = subprocess.run(["latexmk", "-pdf", f"-outdir={BUILD.name}", "-bibtex", "-g", "-interaction=nonstopmode",
                             "-halt-on-error", *options, "main.tex"], cwd=HERE, capture_output=True, text=True,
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
    latexmk(r"-usepretex=\def\nofigures{}")
    count = subprocess.run([sys.executable, "count_chars.py", str(BUILD / "main.pdf")], cwd=HERE,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    latexmk()
    with_labels = len(main_text(BUILD / "main.pdf"))
    shutil.copy2(BUILD / "main.pdf", PDF)
    upload = upload_copy()
    clean()
    print(count.stdout.strip() or count.stderr.strip())
    print(f"with the labels inside figures: {with_labels:,}")
    print(f"PDF: {PDF}")
    print(f"For the upload: {upload}" if upload else "No matrikel.tex: the title page shows a TODO, no upload copy made")


def upload_copy():
    """Save the PDF under the name the lecturer asked for, <matriculation number>_DWS203_2026.pdf, if the number is
    known. The git-ignored matrikel.tex holds \\def\\matrikel{...}."""
    source = HERE / "matrikel.tex"
    found = re.search(r"\\def\\matrikel\{\s*(\d+)\s*\}", source.read_text(encoding="utf-8")) if source.exists() else None
    if not found:
        return None
    target = HERE / f"{found.group(1)}_DWS203_2026.pdf"
    shutil.copy2(PDF, target)
    return target


if __name__ == "__main__":
    main()
