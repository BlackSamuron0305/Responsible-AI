"""Count the main text of the course paper in characters including spaces, as the DS 203 guide asks.

The guide (section 7): the main text has 18,000-21,000 characters including spaces; the table of contents,
references and appendix do not count. This script counts a PDF from the heading "Abstract" up to the heading
"References", so the abstract, every section, the tables and the figure captions all count. The guide does not say
whether the labels inside a figure count. The paper leaves them out and says so on its last page: build.py makes the
counted PDF with empty figures, and prints the count with the labels as well. Page numbers are dropped, lines are joined
with single spaces, and a word broken at a line end by a hyphen is joined again with its hyphen kept (at most one
extra character per break, so the count errs on the high side).

Usage: build.py runs it. By hand, from this folder:  python count_chars.py main.pdf  (labels inside figures included)
Writes charcount.tex (read by the last page, after the references) and exits with an error if the count is out of range or if a TODO
marker is still in the main text.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOW, HIGH = 18_000, 21_000


def main_text(pdf):
    text = subprocess.run(["pdftotext", "-enc", "UTF-8", "-nopgbrk", str(pdf), "-"],
                          capture_output=True, text=True, encoding="utf-8", check=True).stdout
    # The LNCS layout runs "Abstract." into the first line of the abstract; the references have their own heading.
    start = re.search(r"\n\s*Abstract\b", text).start()
    end = text.index("\nReferences\n", start)
    lines = [ln.strip() for ln in text[start:end].splitlines()]
    lines = [ln for ln in lines if ln and not re.fullmatch(r"\d+", ln)]
    joined = ""
    for ln in lines:
        if joined.endswith("-") and ln[:1].islower():
            joined += ln
        else:
            joined += (" " if joined else "") + ln
    return re.sub(r"\s+", " ", joined)


def main():
    pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "build" / "main.pdf"
    body = main_text(pdf)
    n = len(body)
    todos = body.count("[TODO:")
    in_range = LOW <= n <= HIGH
    (HERE / "charcount.tex").write_text(
        f"The main text, from the abstract to the end of the conclusion with tables and captions but without the "
        f"labels inside figures, has "
        f"{n:,} characters including spaces (course limit: {LOW:,}--{HIGH:,}).\n",
        encoding="utf-8")
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build" / "main_text.txt").write_text(body, encoding="utf-8")
    print(f"main text: {n:,} characters including spaces (allowed {LOW:,}-{HIGH:,}): "
          f"{'OK' if in_range else 'OUT OF RANGE'}")
    print(f"TODO markers in the main text: {todos}")
    if not in_range or todos:
        sys.exit(1)


if __name__ == "__main__":
    main()
