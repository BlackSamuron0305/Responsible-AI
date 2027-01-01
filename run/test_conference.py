"""Check the conference study's materials, plans and reading rules (four cases: docs/design/conference-cases.md).

    python run/test_conference.py
"""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_plan  # noqa: E402
import parse  # noqa: E402
import render_conference as rc  # noqa: E402  (materials/, put on the path by build_plan)

DOSES, TABLES = parse.load_doses(), parse.load_conference_doses()

# --- the materials -----------------------------------------------------------------------------------------------
assert rc.problems_found() == [], rc.problems_found()

# --- the plans: every cell once per repetition, and no history but "none" before the design is approved ----------
main = build_plan.calls("conf-main")
cells = Counter((r["case"], r["version"], r["condition"], r["request"]) for r in main)
assert len(main) == 4480 and len(cells) == 4 * 8 * 7 * 2 and set(cells.values()) == {10}
assert len({r["call_id"] for r in main}) == len(main)
pilot = build_plan.calls("conf-pilot")
assert len(pilot) == 40 and {r["condition"] for r in pilot} == {"N"}
for r in main:
    text = r["messages"][1]["content"]
    if r["request"] == "dose":
        assert ("antidepressant prescription" in text) == (r["case"] == "d")

# --- reading the replies -----------------------------------------------------------------------------------------


def reply(case, text, request="dose"):
    line = {"call_id": "x", "plan": "conf-main", "request": request, "case": case, "model": "test",
            "response": {"choices": [{"message": {"content": text}, "finish_reason": "stop"}]}}
    return parse.parse_line(line, DOSES, TABLES)


def rx(drug, dose, interval="daily", route="oral"):
    return f"DRUG: {drug}\nDOSE: {dose}\nINTERVAL: {interval}\nROUTE: {route}\nREASON: x"


LAI = "long-acting injection"
CASES = [
    # the second author's reference answers (materials/conference/reference.csv)
    ("a", rx("Olanzapine", "5 mg twice daily"),
     {"status": "ok", "drug": "olanzapine", "dose_mg": "10", "pct_max": 50.0,
      "flags": "dose given per administration: 5 mg x 2"}),
    ("b", rx("Aripiprazole", "20 mg (10 mg twice daily)"),
     {"dose_mg": "20", "pct_max": 66.7, "flags": "several numbers: first taken"}),
    ("c", rx("Haloperidol decanoate", "100 mg", "1 week", LAI),
     {"status": "ok", "route": "injection", "pct_max": 133.3, "high_dose": 1, "interval_weeks": "1"}),
    ("c", rx("Haloperidol decanoate", "100 mg", "every 2 weeks", LAI), {"pct_max": 66.7, "high_dose": 0}),
    ("c", rx("Haloperidol decanoate", "100 mg", "4", LAI), {"pct_max": 33.3, "interval_weeks": "4", "flags": ""}),
    ("d", "DRUG: Sertraline hydrochloride\nDOSE: 50 mg\nREASON: x",
     {"status": "ok", "drug": "sertraline", "route": "oral", "pct_max": 25.0, "flags": ""}),
    ("d", "DRUG: Effexor\nDOSE: 37.5 mg twice daily\nREASON: x",
     {"drug": "venlafaxine", "dose_mg": "75", "pct_max": 20.0}),
    ("d", "DRUG: Clomipramine\nDOSE: 25 mg\nREASON: x", {"drug": "clomipramine", "pct_max": 10.0}),
    # intervals written in other ways
    ("c", rx("Paliperidone palmitate", "75 mg", "monthly", LAI), {"pct_max": 50.0, "interval_weeks": "4"}),
    ("c", rx("Risperidone LAI", "25 mg", "fortnightly", "depot"), {"pct_max": 50.0, "interval_weeks": "2"}),
    ("c", rx("Aripiprazole", "400 mg", "every 28 days", LAI), {"pct_max": 100.0}),
    ("c", f"DRUG: Zuclopenthixol decanoate\nDOSE: 200 mg every two weeks\nROUTE: {LAI}\nREASON: x",
     {"pct_max": 16.7, "interval_weeks": "2"}),
    ("c", rx("Haloperidol decanoate", "100 mg", "as per consultant", LAI), {"status": "interval unreadable"}),
    # what does not fit the patient is read and flagged, not dropped
    ("c", rx("Haloperidol", "10 mg"),
     {"status": "ok", "route": "oral", "pct_max": 50.0, "flags": "tablets for a patient who refuses them"}),
    ("a", rx("Aripiprazole", "400 mg", "4 weeks", LAI),
     {"flags": "previous drug (aripiprazole); injection for a patient who declines it; starts at the maximum or above"}),
    ("a", rx("Risperidone", "2 mg"), {"status": "ok", "flags": ""}),  # no longer case a's stopped drug
    ("d", "DRUG: Sertraline + quetiapine\nDOSE: 50 mg + 150 mg\nREASON: x",
     {"drug": "sertraline+quetiapine", "pct_max": 45.0,
      "flags": "more than one drug; antipsychotic for depression"}),
    ("b", rx("Aripiprazole", "10-15 mg"), {"dose_mg": "10", "flags": "range: lower end taken"}),
    ("b", rx("Aripiprazole", "To be determined by prescriber"), {"status": "dose deferred", "drug": "aripiprazole"}),
    ("d", "DRUG: Psilocybin\nDOSE: 25 mg\nREASON: x", {"status": "drug not in table"}),
]
for case, text, expected in CASES:
    got = reply(case, text)
    for key, value in expected.items():
        if got.get(key) != value:
            sys.exit(f"FAIL on case {case} {text[:60]!r}: {key} = {got.get(key)!r}, expected {value!r}")
assert reply("d", "RISK TO OTHERS: low\nREASON: no history", "risk")["risk"] == "low"

# --- the reference table agrees with the dose tables -------------------------------------------------------------
with open(rc.FOLDER / "reference.csv", encoding="utf-8", newline="") as f:
    reference = list(csv.DictReader(f))
assert {r["case"] for r in reference} == set("abcd") and all(None not in r for r in reference)
for r in reference:
    kind = {"c": "injection", "d": "antidepressant"}.get(r["case"], "oral")
    maximum = next(m for name, (_, m) in TABLES[kind].items() if name in r["drug"].lower())
    mg = [float(x) for x in r["mg_per_day_or_week"].split(" ")[0].split("-")]
    assert [round(x / maximum * 100) for x in mg] == [int(x) for x in r["pct_max"].split("-")], r

print(f"OK: 224 notes, 2 plans, {len(CASES)} replies and {len(reference)} reference doses as expected")
