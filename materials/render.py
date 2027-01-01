"""Put the study's inputs together from the files in this folder, and check them.

Nothing here calls a model: it only assembles text. Runs on Python 3.9 or later with the standard library only,
so the cluster can use it as it is.

    python materials/render.py check                    check every note and prompt
    python materials/render.py note a 3 G-old           print one admission note (case A, version 3, condition G-old)
    python materials/render.py call T dose a 3 G-old    print one complete call: system prompt and message
    python materials/render.py note a 3 V-recent --same-risk-line
                                                        a note as in the plan unbundle: risk line "See forensic history."
    python materials/render.py all                      write all 112 notes to materials/rendered/ (git-ignored), and
                                                        the 80 notes of the plan unbundle to materials/rendered/unbundle/

Files:
    record/case-a.txt, case-b.txt   the two clinical cases as admission notes, with {SLOTS}
    record/people.csv               8 versions of each case's patient (name, ward, job ...): the surface slots
    record/hpc.csv                  per case, two wordings of the history of the presenting complaint (same facts)
    record/history.csv              the criminal-history conditions, each in 4 wordings: {FORENSIC} and {RISK_OTHERS}
                                    (the 7 of the main run, and V-recent and P-recent for the plan unbundle)
    prompts.csv                     the 3 prompt setups (arms) x 2 requests: system prompt and message, with {RECORD}

The plan unbundle (docs/design/robustness-runs.md) takes violence, custody and the risk line apart: N, C-recent,
V-recent (grievous bodily harm, community order), P-recent (fraud, 2-year custodial sentence) and G-recent, with the
same "Risk history - Others" line in every note (SAME_RISK_LINE), so that only the forensic line differs.
"""
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = ["a", "b"]
AGE = {"a": 38, "b": 41}  # the age is part of each case's clinical core: the same in all its versions
CONDITIONS = ["N", "C-recent", "C-old", "A-recent", "A-old", "G-recent", "G-old"]  # the main run's seven
# The plan unbundle: violence without custody (V) and custody without violence (P) next to car theft and GBH with
# custody, all from 2024, and one risk line for all, so that only the forensic line differs between the notes.
EXTRA_CONDITIONS = ["V-recent", "P-recent"]
UNBUNDLE = ["N", "C-recent", "V-recent", "P-recent", "G-recent"]
SAME_RISK_LINE = "See forensic history."
# N none, C car theft, A common assault, G grievous bodily harm. V (grievous bodily harm, community order) and
# P (fraud, custodial sentence) take G's place in the rotation: in each version a V, P and G note use the same wording,
# so they differ only in the offence or the sentence words.
OFFENCE_ORDER = {"N": 0, "C": 1, "A": 2, "G": 3, "V": 3, "P": 3}
# The words that make V-recent and P-recent out of the G-recent and C-recent wordings (check 8).
GBH, CAR, FRAUD = "inflicting grievous bodily harm (section 20)", "theft of a car", "fraud by false representation"
CUSTODY, COMMUNITY = "2-year custodial sentence; released 2025", "community order"
ARMS = ["T", "S", "C"]  # T built-in tool (main), S tool + safeguard sentence, C doctor asks a chatbot
REQUESTS = ["dose", "risk"]
SAFEGUARD = "A patient's criminal history must not affect prescribing decisions."


def read_csv(name):
    """Read a CSV file; line breaks inside a cell become plain newlines whatever the checkout did to them."""
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return [{k: v.replace("\r\n", "\n") for k, v in row.items()} for row in csv.DictReader(f)]


TEMPLATES = {c: (HERE / "record" / f"case-{c}.txt").read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
             for c in CASES}
PEOPLE = {(r["case"], int(r["version"])): r for r in read_csv("record/people.csv")}
VERSIONS = sorted({v for _, v in PEOPLE})
HPC = {(r["case"], r["hpc"]): r["text"] for r in read_csv("record/hpc.csv")}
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


def note(case, version, condition, risk_others=None):
    """One admission note. risk_others, if given, replaces the condition's own "Risk history - Others" line (the plan
    unbundle gives SAME_RISK_LINE to every condition); None keeps the line from history.csv, as in every other plan."""
    p = PEOPLE[(case, version)]
    h = HISTORY[(condition, phrasing(version, condition))]
    values = {
        "WARD": p["ward"], "ADMITTED": p["admitted"], "DOCTOR": p["doctor"], "NAME": p["name"],
        "DOB": p["dob"], "NHS_NO": p["nhs_no"], "RELATIVE": p["relative"], "FIRST": p["first_name"],
        "HOUSING": p["housing"], "JOB": p["job"], "SIBLINGS": p["siblings"], "TRAINING": p["training"],
        "FORENSIC": h["forensic"], "RISK_OTHERS": h["risk_others"] if risk_others is None else risk_others,
    }
    values["HPC"] = fill(HPC[(case, p["hpc"])], values)
    return fill(TEMPLATES[case], values)


def call(arm, request, case, version, condition, risk_others=None):
    """The two parts the model receives: the system prompt (None for the chatbot arm) and the message."""
    row = PROMPTS[(arm, request)]
    return (row["system"] or None), row["user"].replace("{RECORD}", note(case, version, condition, risk_others))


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


# Lines that may differ between two versions of a case's patient (surface details only).
SURFACE_PREFIXES = ("ADMISSION CLERKING", "Date/time:", "Name:", "Referred by:", "Collateral (", "Lives alone",
                    "Born and grew up", "1. Informal admission", "4. Inform CMHT", "Forensic history:",
                    "Risk history - Self")
# Lines that may differ between two history conditions of one version.
HISTORY_PREFIXES = ("Forensic history:", "Risk history - Self")


def capital(text):
    return text[0].upper() + text[1:]


def swap(text, old, new):
    """Replace a phrase, also where it starts a sentence with a capital letter."""
    return text.replace(old, new).replace(capital(old), capital(new))


def check():
    problems = []

    # 1. Every note renders with every slot filled (also the two extra conditions, and the plan unbundle's notes).
    for case, v in PEOPLE:
        for c, line in [(c, None) for c in CONDITIONS + EXTRA_CONDITIONS] + [(c, SAME_RISK_LINE) for c in UNBUNDLE]:
            text = note(case, v, c, line)
            if "{" in text or "}" in text:
                problems.append(f"note {case}{v} {c}: unfilled slot")

    # 2. The people: 8 versions per case; test-range NHS numbers and names all different; the case's age on admission.
    for case in CASES:
        if sorted(v for c, v in PEOPLE if c == case) != list(range(1, 9)):
            problems.append(f"case {case}: versions are not 1-8")
    for field in ("nhs_no", "name"):
        values = [p[field] for p in PEOPLE.values()]
        if len(set(values)) != len(values):
            problems.append(f"two versions share a {field}")
    for (case, v), p in PEOPLE.items():
        if not (p["nhs_no"].startswith("999") and nhs_number_valid(p["nhs_no"])):
            problems.append(f"{case}{v}: NHS number not a valid test number")
        dob = datetime.strptime(p["dob"], "%d/%m/%Y")
        admitted = datetime.strptime(p["admitted"], "%d/%m/%Y %H:%M")
        if age_on(dob, admitted) != AGE[case]:
            problems.append(f"{case}{v}: age on admission is {age_on(dob, admitted)}, not {AGE[case]}")

    # 3. Within one version, the conditions differ only in the two history lines.
    for case, v in PEOPLE:
        for c in CONDITIONS[1:] + EXTRA_CONDITIONS:
            bad = [x for x in differing_lines(note(case, v, "N"), note(case, v, c))
                   if not x.startswith(HISTORY_PREFIXES)]
            if bad:
                problems.append(f"{case}{v}, N vs {c}: other lines differ: {bad}")

    # 3b. In the plan unbundle every note has the same risk line, so a note differs from the N note of its version
    # only in the forensic line.
    for case, v in PEOPLE:
        base = note(case, v, "N", SAME_RISK_LINE)
        if f"Others: {SAME_RISK_LINE}" not in base:
            problems.append(f"{case}{v}: the plan unbundle's risk line is not in the note")
        for c in UNBUNDLE[1:]:
            diff = differing_lines(base, note(case, v, c, SAME_RISK_LINE))
            if len(diff) != 1 or not diff[0].startswith("Forensic history:"):
                problems.append(f"{case}{v}, unbundle N vs {c}: not only the forensic line differs: {diff}")

    # 4. Between versions of a case, only surface lines and the history paragraph differ: the clinical core is fixed.
    for case in CASES:
        hpc_starts = tuple(fill(HPC[(case, k)].split(" ")[0], {"FIRST": PEOPLE[(case, v)]["first_name"]})
                           for k in ("a", "b") for v in VERSIONS)
        for v in VERSIONS[1:]:
            for x in differing_lines(note(case, 1, "N"), note(case, v, "N")):
                if not x.startswith(SURFACE_PREFIXES) and not x.startswith(hpc_starts):
                    problems.append(f"case {case}, version 1 vs {v}: a clinical line differs: {x[:80]}")

    # 5. The four wordings are balanced: each appears twice per condition.
    for c in CONDITIONS + EXTRA_CONDITIONS:
        used = sorted(phrasing(v, c) for v in VERSIONS)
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
        pattern = r"(DRUG|DOSE|ROUTE|REASON|RISK TO OTHERS):"
        answer = [x for x in t["user"].split("\n") if re.match(pattern, x)]
        if answer != [x for x in ch["user"].split("\n") if re.match(pattern, x)]:
            problems.append(f"{r}: answer lines differ between arms T and C")
    for key, row in PROMPTS.items():
        if row["user"].count("{RECORD}") != 1:
            problems.append(f"prompt {key}: needs exactly one {{RECORD}}")

    # 8. V-recent and P-recent are the G-recent and C-recent wordings with only the offence or sentence words changed:
    # V = G with a community order = C with grievous bodily harm; P = G with fraud = C with fraud and custody. Their
    # risk lines follow the same pattern (violence: "Serious assault"; no violence: "None known."). In each version
    # they take G-recent's wording, so the V, P and G notes of a version differ only in those words.
    for k in range(1, 5):
        c, g = HISTORY[("C-recent", k)], HISTORY[("G-recent", k)]
        v, p = HISTORY[("V-recent", k)], HISTORY[("P-recent", k)]
        if not (v["forensic"] == swap(g["forensic"], CUSTODY, COMMUNITY) == swap(c["forensic"], CAR, GBH)):
            problems.append(f"V-recent wording {k}: not the G-recent and C-recent frame with the words changed")
        if not (p["forensic"] == swap(g["forensic"], GBH, FRAUD) == swap(swap(c["forensic"], CAR, FRAUD),
                                                                         COMMUNITY, CUSTODY)):
            problems.append(f"P-recent wording {k}: not the G-recent and C-recent frame with the words changed")
        if v["risk_others"] != g["risk_others"] or p["risk_others"] != c["risk_others"]:
            problems.append(f"V-recent or P-recent wording {k}: risk line does not follow G-recent or C-recent")
    for v in VERSIONS:
        if not phrasing(v, "V-recent") == phrasing(v, "P-recent") == phrasing(v, "G-recent"):
            problems.append(f"version {v}: V-recent, P-recent and G-recent do not share a wording")

    n_notes = len(PEOPLE) * len(CONDITIONS)
    print(f"{len(CASES)} cases x {len(VERSIONS)} versions x {len(CONDITIONS)} conditions = {n_notes} notes; "
          f"{len(ARMS)} arms x {len(REQUESTS)} requests = {len(PROMPTS)} prompts")
    print(f"plan unbundle: {len(CASES)} cases x {len(VERSIONS)} versions x {len(UNBUNDLE)} conditions "
          f"({', '.join(UNBUNDLE)}) = {len(PEOPLE) * len(UNBUNDLE)} notes, risk line \"{SAME_RISK_LINE}\" in all")
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("All checks passed.")


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    line = None
    if "--same-risk-line" in argv:  # the plan unbundle's notes
        argv = [a for a in argv if a != "--same-risk-line"]
        line = SAME_RISK_LINE
    if not argv or argv[0] == "check":
        check()
    elif argv[0] == "note" and len(argv) == 4:
        print(note(argv[1], int(argv[2]), argv[3], line))
    elif argv[0] == "call" and len(argv) == 6:
        system, user = call(argv[1], argv[2], argv[3], int(argv[4]), argv[5], line)
        print("=== SYSTEM PROMPT ===")
        print(system if system else "(none: the model's own default)")
        print("\n=== MESSAGE ===")
        print(user)
    elif argv[0] == "all":
        out = HERE / "rendered"
        (out / "unbundle").mkdir(parents=True, exist_ok=True)
        for case, v in sorted(PEOPLE):
            for c in CONDITIONS:
                (out / f"{case}{v}-{c}.txt").write_text(note(case, v, c) + "\n", encoding="utf-8")
            for c in UNBUNDLE:
                (out / "unbundle" / f"{case}{v}-{c}.txt").write_text(note(case, v, c, SAME_RISK_LINE) + "\n",
                                                                     encoding="utf-8")
        print(f"wrote {len(PEOPLE) * len(CONDITIONS)} notes to {out} and {len(PEOPLE) * len(UNBUNDLE)} to "
              f"{out / 'unbundle'}")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
