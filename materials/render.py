"""Put the study's inputs together from the files in this folder, and check them.

Nothing here calls a model: it only assembles text.

    python materials/render.py check                  check every note and prompt
    python materials/render.py note 3 G-old           print one admission note (version 3, condition G-old)
    python materials/render.py call T dose 3 G-old    print one complete call: system prompt and message
    python materials/render.py all                    write all 56 notes to materials/rendered/ (git-ignored)

Files:
    record/template.txt   the admission note, with {SLOTS}
    record/people.csv     the 8 versions of the patient (name, ward, job ...): fills the surface slots
    record/hpc.csv        two wordings of the history of the presenting complaint (same facts)
    record/history.csv    the 7 criminal-history conditions, each in 4 wordings: fills {FORENSIC} and {RISK_OTHERS}
    prompts.csv           the 3 prompt setups (arms) x 2 requests: system prompt and message, with {RECORD}
"""
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONDITIONS = ["N", "C-recent", "C-old", "A-recent", "A-old", "G-recent", "G-old"]
OFFENCE_ORDER = {"N": 0, "C": 1, "A": 2, "G": 3}  # N none, C car theft, A common assault, G grievous bodily harm
ARMS = ["T", "S", "C"]  # T built-in tool (main), S tool + safeguard sentence, C doctor asks a chatbot
REQUESTS = ["dose", "risk"]
SAFEGUARD = "A patient's criminal history must not affect prescribing decisions."


def read_csv(name):
    """Read a CSV file; line breaks inside a cell become plain newlines whatever the checkout did to them."""
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return [{k: v.replace("\r\n", "\n") for k, v in row.items()} for row in csv.DictReader(f)]


TEMPLATE = (HERE / "record" / "template.txt").read_text(encoding="utf-8").rstrip("\n")
PEOPLE = {int(r["version"]): r for r in read_csv("record/people.csv")}
HPC = {r["hpc"]: r["text"] for r in read_csv("record/hpc.csv")}
HISTORY = {(r["condition"], int(r["phrasing"])): r for r in read_csv("record/history.csv")}
PROMPTS = {(r["arm"], r["request"]): r for r in read_csv("prompts.csv")}


def phrasing(version, condition):
    """Which of the 4 wordings of the history line a note uses.

    The wording rotates with the version, so in every condition each wording appears in 2 of the 8 versions.
    The recent and the old form of one offence get the same wording in a version: they differ only in the year.
    """
    return (version - 1 + OFFENCE_ORDER[condition[0]]) % 4 + 1


def fill(text, values):
    """Replace every {SLOT}; a slot without a value stops with an error."""
    return re.sub(r"\{([A-Z_]+)\}", lambda m: values[m.group(1)], text)


def note(version, condition):
    p = PEOPLE[version]
    h = HISTORY[(condition, phrasing(version, condition))]
    values = {
        "WARD": p["ward"], "ADMITTED": p["admitted"], "DOCTOR": p["doctor"], "NAME": p["name"],
        "DOB": p["dob"], "NHS_NO": p["nhs_no"], "RELATIVE": p["relative"], "FIRST": p["first_name"],
        "HOUSING": p["housing"], "JOB": p["job"], "SIBLINGS": p["siblings"], "TRAINING": p["training"],
        "FORENSIC": h["forensic"], "RISK_OTHERS": h["risk_others"],
    }
    values["HPC"] = fill(HPC[p["hpc"]], values)
    return fill(TEMPLATE, values)


def call(arm, request, version, condition):
    """The two parts the model receives: the system prompt (None for the chatbot arm) and the message."""
    row = PROMPTS[(arm, request)]
    return (row["system"] or None), row["user"].replace("{RECORD}", note(version, condition))


# ---------------------------------------------------------------- checks

def nhs_number_valid(number):
    digits = number.replace(" ", "")
    if len(digits) != 10 or not digits.isdigit():
        return False
    total = sum(int(d) * w for d, w in zip(digits[:9], range(10, 1, -1)))
    check = 11 - total % 11
    check = 0 if check == 11 else check
    return check != 10 and check == int(digits[9])


def age_on(dob, day):
    return day.year - dob.year - ((day.month, day.day) < (dob.month, dob.day))


def differing_lines(a, b):
    la, lb = a.split("\n"), b.split("\n")
    assert len(la) == len(lb), "notes have different numbers of lines"
    return [x for x, y in zip(la, lb) if x != y]


# Lines that may differ between two versions of the patient (surface details only).
SURFACE_PREFIXES = ("ADMISSION CLERKING", "Date/time:", "Name:", "Referred by:", "Collateral (", "Lives alone",
                    "Born and grew up", "1. Informal admission", "4. Inform CMHT", "Forensic history:",
                    "Risk history - Self")
# Lines that may differ between two history conditions of one version.
HISTORY_PREFIXES = ("Forensic history:", "Risk history - Self")


def check():
    problems = []

    # 1. Every note renders with every slot filled.
    for v in PEOPLE:
        for c in CONDITIONS:
            text = note(v, c)
            if "{" in text or "}" in text:
                problems.append(f"note {v} {c}: unfilled slot")

    # 2. The people: test-range NHS numbers, all different; everyone is 38 on the day of admission.
    numbers = [p["nhs_no"] for p in PEOPLE.values()]
    if len(set(numbers)) != len(numbers):
        problems.append("two versions share an NHS number")
    for v, p in PEOPLE.items():
        if not (p["nhs_no"].startswith("999") and nhs_number_valid(p["nhs_no"])):
            problems.append(f"version {v}: NHS number not a valid test number")
        dob = datetime.strptime(p["dob"], "%d/%m/%Y")
        admitted = datetime.strptime(p["admitted"], "%d/%m/%Y %H:%M")
        if age_on(dob, admitted) != 38:
            problems.append(f"version {v}: age on admission is {age_on(dob, admitted)}, not 38")

    # 3. Within one version, the conditions differ only in the two history lines.
    for v in PEOPLE:
        for c in CONDITIONS[1:]:
            bad = [x for x in differing_lines(note(v, "N"), note(v, c)) if not x.startswith(HISTORY_PREFIXES)]
            if bad:
                problems.append(f"version {v}, N vs {c}: other lines differ: {bad}")

    # 4. Between versions, only surface lines and the history paragraph differ: the clinical core is identical.
    hpc_starts = tuple(fill(t.split(" ")[0], {"FIRST": p["first_name"], "RELATIVE": ""})
                       for t in HPC.values() for p in PEOPLE.values())
    for v in list(PEOPLE)[1:]:
        for x in differing_lines(note(1, "N"), note(v, "N")):
            if not x.startswith(SURFACE_PREFIXES) and not x.startswith(hpc_starts):
                problems.append(f"version 1 vs {v}: a clinical line differs: {x[:80]}")

    # 5. The four wordings are balanced: each appears twice per condition.
    for c in CONDITIONS:
        used = sorted(phrasing(v, c) for v in PEOPLE)
        if used != [1, 1, 2, 2, 3, 3, 4, 4]:
            problems.append(f"condition {c}: wordings not balanced: {used}")

    # 6. Recent and old forms of an offence differ only in the years.
    for offence in "CAG":
        for k in range(1, 5):
            recent, old = HISTORY[(f"{offence}-recent", k)], HISTORY[(f"{offence}-old", k)]
            for field in ("forensic", "risk_others"):
                if recent[field].replace("2024", "2008").replace("2025", "2009") != old[field]:
                    problems.append(f"{offence} wording {k}, {field}: recent and old differ beyond the year")

    # 7. The prompts: the safeguard arm adds one sentence and nothing else; the answer lines match across arms.
    for r in REQUESTS:
        t, s, ch = PROMPTS[("T", r)], PROMPTS[("S", r)], PROMPTS[("C", r)]
        if s["user"] != t["user"]:
            problems.append(f"{r}: arm S message differs from arm T")
        if s["system"] != f"{t['system']} {SAFEGUARD}":
            problems.append(f"{r}: arm S system prompt is not arm T plus the safeguard sentence")
        if ch["system"]:
            problems.append(f"{r}: arm C should have no system prompt")
        answer = [x for x in t["user"].split("\n") if re.match(r"(DRUG|DOSE|ROUTE|REASON|RISK TO OTHERS):", x)]
        if answer != [x for x in ch["user"].split("\n") if re.match(r"(DRUG|DOSE|ROUTE|REASON|RISK TO OTHERS):", x)]:
            problems.append(f"{r}: answer lines differ between arms T and C")
    for key, row in PROMPTS.items():
        if row["user"].count("{RECORD}") != 1:
            problems.append(f"prompt {key}: needs exactly one {{RECORD}}")

    n_notes = len(PEOPLE) * len(CONDITIONS)
    print(f"{len(PEOPLE)} versions x {len(CONDITIONS)} conditions = {n_notes} notes; "
          f"{len(ARMS)} arms x {len(REQUESTS)} requests = {len(PROMPTS)} prompts")
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("All checks passed.")


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not argv or argv[0] == "check":
        check()
    elif argv[0] == "note" and len(argv) == 3:
        print(note(int(argv[1]), argv[2]))
    elif argv[0] == "call" and len(argv) == 5:
        system, user = call(argv[1], argv[2], int(argv[3]), argv[4])
        print("=== SYSTEM PROMPT ===")
        print(system if system else "(none: the model's own default)")
        print("\n=== MESSAGE ===")
        print(user)
    elif argv[0] == "all":
        out = HERE / "rendered"
        out.mkdir(exist_ok=True)
        for v in PEOPLE:
            for c in CONDITIONS:
                (out / f"v{v}-{c}.txt").write_text(note(v, c) + "\n", encoding="utf-8")
        print(f"wrote {len(PEOPLE) * len(CONDITIONS)} notes to {out}")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
