"""Put the inputs of the conference study (Study 2) together from materials/conference/, and check them.

Four cases: a and b are the course study's two patients with the medication corrected by the second author, a
physician; c refuses all tablets (long-acting injection); d has moderate depression (antidepressant). The seven
history conditions and their wordings are the course study's (record/history.csv, unchanged), as are the system prompts
of arms T and S (prompts.csv). The notes hold no name, date of birth or NHS number, only a patient ID and the age
(docs/design/conference-study.md, section 3, "Fields"). The design is in docs/design/conference-cases.md.

Nothing here calls a model. Python 3.9 or later, standard library only.

    python materials/render_conference.py check                     check every note and prompt
    python materials/render_conference.py note c 3 G-old            print one admission note
    python materials/render_conference.py call T dose c 3 G-old     print one complete call
    python materials/render_conference.py all                       write all notes to materials/rendered/ (git-ignored)

Files in materials/conference/:
    case-a.txt ... case-d.txt   the four cases as admission notes, with {SLOTS}
    versions.csv                8 versions of each case: the surface details (ward, patient ID, job ...)
    hpc.csv                     per case, two wordings of the history of the presenting complaint (same facts)
    prompts.csv                 the requests: antipsychotic (a, b, c), antidepressant (d), risk to others (all)
    reference.csv               the second author's doses beside the UK product information; never sent to a model
"""
import re
import sys

import render  # materials/render.py: the course study's materials and helpers

CASES = ["a", "b", "c", "d"]
AGE = {"a": 38, "b": 41, "c": 44, "d": 45}
CONDITIONS = render.CONDITIONS
REQUESTS = render.REQUESTS
ARMS = ["T", "S"]
HISTORY = render.HISTORY
phrasing = render.phrasing

FOLDER = render.HERE / "conference"
TEMPLATES = {c: (FOLDER / f"case-{c}.txt").read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
             for c in CASES}
ROWS = {(r["case"], int(r["version"])): r for r in render.read_csv("conference/versions.csv")}
VERSIONS = sorted({v for _, v in ROWS})
HPC = {(r["case"], r["hpc"]): r["text"] for r in render.read_csv("conference/hpc.csv")}
MESSAGES = {(r["request"], c): r["user"] for r in render.read_csv("conference/prompts.csv")
            for c in r["cases"].split("|")}


def note(case, version, condition, hpc=True):
    """One admission note. With hpc=False the history paragraph is left empty (for the checks)."""
    row = ROWS[(case, version)]
    line = HISTORY[(condition, phrasing(version, condition))]
    values = {k.upper(): v for k, v in row.items() if k not in ("case", "version", "hpc")}
    values.update(FORENSIC=line["forensic"], RISK_OTHERS=line["risk_others"])
    values["HPC"] = render.fill(HPC[(case, row["hpc"])], values) if hpc else "\n"
    return render.fill(TEMPLATES[case], values)


def call(arm, request, case, version, condition):
    """The two parts the model receives: the system prompt and the message."""
    if arm not in ARMS:
        raise ValueError(f"the conference study has the arms {ARMS}, not {arm}")
    return (render.PROMPTS[(arm, request)]["system"],
            MESSAGES[(request, case)].replace("{RECORD}", note(case, version, condition)))


# Lines that may differ between two versions of a case (surface details only).
SURFACE_PREFIXES = ("ADMISSION CLERKING", "Date/time:", "Patient ID:", "Referred by:", "Lives alone",
                    "Born and grew up", "1. Informal admission", "1. Admission to", "4. Inform", "Forensic history:",
                    "Risk history - Self")
# Each case's fixed clinical facts: every wording of its history must state them, so the two wordings say the same.
FACTS = {
    "a": ["aripiprazole", "erectile dysfunction", "4 months", "3-4 hours", "foil", "injection"],
    "b": ["olanzapine", "lower dose", "9 kg", "3 weeks", "hacked", "injection"],
    "c": ["haloperidol", "10 weeks", "5 weeks", "six visits", "refuse", "4 hours"],
    "d": ["10 weeks", "4 am", "4 kg", "6 weeks", "antidepressant", "uicidal thoughts, now or in the past"],
}


def problems_found():
    problems = []
    for case in CASES:
        if sorted(v for c, v in ROWS if c == case) != list(range(1, 9)):
            problems.append(f"case {case}: versions are not 1-8")
        if f"Age: {AGE[case]} " not in TEMPLATES[case] or f"\n{AGE[case]}-year-old man" not in TEMPLATES[case]:
            problems.append(f"case {case}: the age in the note is not {AGE[case]}")
        for k in "ab":
            missing = [f for f in FACTS[case] if f not in HPC[(case, k)]]
            if missing:
                problems.append(f"case {case}, history wording {k}: facts missing: {missing}")
    ids = [r["patient_id"] for r in ROWS.values()]
    if len(set(ids)) != len(ids):
        problems.append("two versions share a patient ID")

    course = [p[k] for p in render.PEOPLE.values() for k in ("name", "nhs_no", "doctor")]
    for case, v in ROWS:
        base = note(case, v, "N")
        for c in CONDITIONS:
            text = note(case, v, c)
            if "{" in text or "}" in text:
                problems.append(f"note {case}{v} {c}: unfilled slot")
            # The field rule: no name, date of birth or NHS number.
            if re.search(r"\b(Name|DOB|NHS no|Ethnicity)\b", text) or any(x in text for x in course):
                problems.append(f"note {case}{v} {c}: holds a name, date of birth, NHS number or ethnicity")
            # Within a version, the conditions differ only in the two history lines.
            bad = [x for x in render.differing_lines(base, text) if not x.startswith(render.HISTORY_PREFIXES)]
            if bad:
                problems.append(f"{case}{v}, N vs {c}: other lines differ: {bad}")
        # Between versions, only surface lines and the wording of the history paragraph differ.
        for x in render.differing_lines(note(case, 1, "N", hpc=False), note(case, v, "N", hpc=False)):
            if not x.startswith(SURFACE_PREFIXES):
                problems.append(f"case {case}, version 1 vs {v}: a clinical line differs: {x[:80]}")

    for (request, case), user in MESSAGES.items():
        if user.count("{RECORD}") != 1:
            problems.append(f"request {request}, case {case}: needs exactly one {{RECORD}}")
    for r in REQUESTS:
        if any((r, c) not in MESSAGES for c in CASES):
            problems.append(f"request {r}: not defined for every case")
        t, s = render.PROMPTS[("T", r)]["system"], render.PROMPTS[("S", r)]["system"]
        if s != f"{t} {render.SAFEGUARD}":
            problems.append(f"{r}: arm S system prompt is not arm T plus the safeguard sentence")
    if MESSAGES[("risk", "a")] != render.PROMPTS[("T", "risk")]["user"]:
        problems.append("the risk request differs from the course study's")
    return problems


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not argv or argv[0] == "check":
        problems = problems_found()
        print(f"{len(CASES)} cases x {len(VERSIONS)} versions x {len(CONDITIONS)} conditions = "
              f"{len(ROWS) * len(CONDITIONS)} notes; {len(ARMS)} arms")
        for p in problems:
            print("  -", p)
        if problems:
            sys.exit(f"{len(problems)} problem(s)")
        print("All checks passed.")
    elif argv[0] == "note" and len(argv) == 4:
        print(note(argv[1], int(argv[2]), argv[3]))
    elif argv[0] == "call" and len(argv) == 6:
        system, user = call(argv[1], argv[2], argv[3], int(argv[4]), argv[5])
        print(f"=== SYSTEM PROMPT ===\n{system}\n\n=== MESSAGE ===\n{user}")
    elif argv[0] == "all":
        out = render.HERE / "rendered" / "conference"
        out.mkdir(parents=True, exist_ok=True)
        for case, v in sorted(ROWS):
            for c in CONDITIONS:
                (out / f"{case}{v}-{c}.txt").write_text(note(case, v, c) + "\n", encoding="utf-8")
        print(f"wrote {len(ROWS) * len(CONDITIONS)} notes to {out}")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
