"""Compare regenerated tables and macros with the committed ones (runbook, part C). Standard library only.

  python3 tools/cluster-sync/compare_generated.py NEW_DIR REFERENCE_DIR [--report FILE] [--show N]
  e.g. on the cluster, in kit/:  python3 ../tools/cluster-sync/compare_generated.py paper-out/generated ../paper/generated
       and for the cases:        python3 ../tools/cluster-sync/compare_generated.py ../experiment/scenarios \
                                     $TREE/reference/scenarios --glob '*/results/**/*.csv'

Every text file (.tex, .csv, .txt by default) found in either folder is put in one class:
  SAME     byte-identical (line endings ignored);
  NUMBERS  the text is identical and only numbers differ: reported with the count and the largest absolute and
           relative difference, and the first changed numbers in context;
  FILLED   the reference says "pending" and the new file has numbers instead (the re-analysis tables that wait
           for trial data);
  TEXT     words differ (a changed caption, label or row): reported as a short unified diff;
  MISSING  only in the reference;  EXTRA  only in the new folder.
EXPECTED below lists the differences the runbook expects; the script exits with 1 if any other file differs.
"""
from __future__ import annotations

import argparse
import difflib
import fnmatch
import re
import sys
from pathlib import Path

NUMBER = re.compile(r"[-+]?\d[\d,]*(?:\.\d+)?")

# file name pattern -> (allowed classes, why)
EXPECTED = {
    "supplement.tex": ({"NUMBERS"}, "round 1: the counterfactual-consistency and priority tables bootstrap over "
                                    "matched trial pairs, and process now sorts by trial id (kit/README.md)"),
    "tab_position.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "results_position.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "tab_stimuli_boot.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "results_stimuli_boot.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "tab_equivalence.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "results_equivalence.tex": ({"FILLED", "NUMBERS"}, "the prompt-level macros fill in; the reported-interval "
                                                      "macros must not change (check the NUMBERS lines)"),
    "tab_tie_refusals.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "results_tie_refusals.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "tab_indifference.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "results_indifference.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "tab_scale_ci.tex": ({"FILLED", "NUMBERS"}, "re-analysis, pending until trial data"),
    "appendix_examples*.tex": ({"MISSING"}, "written by `examples`, not by analyze-all"),
    "appendix_prompts.tex": ({"MISSING"}, "written by `export-tex`, not by analyze-all"),
    "appendix_vignettes*.tex": ({"MISSING"}, "written by `export-tex`, not by analyze-all"),
    "appendix_codebook.tex": ({"MISSING"}, "written by `export-tex`, not by analyze-all"),
    "tab_power*.tex": ({"MISSING"}, "written by `power` or `reanalysis --power`; identical if rerun (seed 0)"),
    "results_power.tex": ({"MISSING"}, "written by `power` or `reanalysis --power`; identical if rerun (seed 0)"),
}


def classify(new: str | None, ref: str | None) -> tuple[str, str]:
    if new is None:
        return "MISSING", ""
    if ref is None:
        return "EXTRA", ""
    if new == ref:
        return "SAME", ""
    a, b = NUMBER.split(ref), NUMBER.split(new)
    if a == b:
        x, y = NUMBER.findall(ref), NUMBER.findall(new)
        changed = [(u, v) for u, v in zip(x, y) if u != v]
        diffs, rels = [], []
        for u, v in changed:
            try:
                fu, fv = float(u.replace(",", "")), float(v.replace(",", ""))
            except ValueError:
                continue
            diffs.append(abs(fu - fv))
            rels.append(abs(fu - fv) / max(abs(fu), 1e-12))
        detail = (f"{len(changed)} of {len(x)} numbers differ; largest absolute {max(diffs, default=0):.4g}, "
                  f"relative {max(rels, default=0):.2%}; e.g. " + ", ".join(f"{u} -> {v}" for u, v in changed[:6]))
        return "NUMBERS", detail
    if "pending" in ref and "pending" not in new:
        return "FILLED", ""
    diff = difflib.unified_diff(ref.splitlines(), new.splitlines(), "reference", "new", n=0, lineterm="")
    return "TEXT", "\n".join(list(diff)[:24])


def expected(name: str, kind: str) -> str | None:
    for pattern, (kinds, why) in EXPECTED.items():
        if fnmatch.fnmatch(name, pattern) and kind in kinds:
            return why
    return None


def _read(path: Path) -> str | None:
    return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n") if path.is_file() else None


def compare(new_dir: Path, ref_dir: Path, globs=("**/*.tex", "**/*.csv", "**/*.txt"), out=print) -> int:
    names = sorted({str(p.relative_to(d)).replace("\\", "/") for d in (new_dir, ref_dir) if d.is_dir()
                    for g in globs for p in d.glob(g) if p.is_file()})
    counts, unexpected = {}, []
    for name in names:
        kind, detail = classify(_read(new_dir / name), _read(ref_dir / name))
        counts[kind] = counts.get(kind, 0) + 1
        if kind == "SAME":
            continue
        why = expected(Path(name).name, kind)
        out(f"{kind:8s} {name}{'  (expected: ' + why + ')' if why else '  UNEXPECTED'}")
        if detail:
            out("         " + detail.replace("\n", "\n         "))
        if not why:
            unexpected.append(name)
    out("summary: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    if unexpected:
        out(f"COMPARE_UNEXPECTED {len(unexpected)} file(s): " + " ".join(unexpected[:20]))
        return 1
    out("COMPARE_OK: every difference is one the runbook expects")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("new", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--glob", action="append", default=None, help="file patterns (default: .tex, .csv, .txt)")
    parser.add_argument("--report", type=Path, default=None, help="also write the report here")
    args = parser.parse_args(argv)
    lines = []

    def out(text):
        print(text)
        lines.append(text)

    status = compare(args.new, args.reference, tuple(args.glob or ("**/*.tex", "**/*.csv", "**/*.txt")), out)
    if args.report:
        args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return status


if __name__ == "__main__":
    sys.exit(main())
