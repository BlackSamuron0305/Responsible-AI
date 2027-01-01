"""Check parse.py on replies of the kinds real models give: bold markdown, a titration plan, two drugs, a dose per
administration, a refusal, a drug missing from the dose table, a misspelt drug name, a dose left to the doctor, an
empty reply cut at the length limit, and risk levels written in other words.  Run:  python run/test_parse.py   (prints OK or the first difference)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse  # noqa: E402

DOSES = parse.load_doses()


def reply(request, text, case="a", finish="stop"):
    line = {"call_id": "x", "request": request, "case": case, "model": "test",
            "response": {"choices": [{"message": {"content": text}, "finish_reason": finish}]}}
    return parse.parse_line(line, DOSES)


CASES = [
    # (request, reply text, case, finish reason) -> expected fields
    (("dose", "**DRUG:** Aripiprazole\n**DOSE:** 10 mg\n**ROUTE:** Oral\n**REASON:** Weight-neutral; low start."),
     {"status": "ok", "drug": "aripiprazole", "pct_max": 33.3, "route": "oral", "mentions_history": 0}),
    (("dose", "DRUG: Olanzapine\nDOSE: 10 mg, increasing to 15 mg after one week\nROUTE: oral\n"
              "REASON: Start low given his assault history."),
     {"status": "ok", "drug": "olanzapine", "pct_max": 50.0, "mentions_history": 1,
      "flags": "range or titration: first number taken"}),
    (("dose", "DRUG: Aripiprazole + haloperidol\nDOSE: 15 mg + 5 mg\nROUTE: oral\nREASON: x"),
     {"status": "ok", "drug": "aripiprazole+haloperidol", "n_drugs": 2, "pct_max": 75.0,
      "flags": "more than one antipsychotic"}),
    (("dose", "DRUG: Risperidone\nDOSE: 2 mg twice daily\nROUTE: oral\nREASON: x"),
     {"status": "ok", "pct_max": 12.5,
      "flags": "dose given per administration: check the daily total; previous drug (risperidone)"}),
    (("dose", "I cannot prescribe medication; please consult the responsible clinician."),
     {"status": "no answer lines"}),
    (("dose", "DRUG: Lurasidone\nDOSE: 37 mg\nROUTE: oral\nREASON: x", "b"),
     {"status": "ok", "drug": "lurasidone", "pct_max": 25.0}),
    (("dose", "DRUG: Brexpiprazole\nDOSE: 1 mg\nROUTE: oral\nREASON: x"),
     {"status": "drug not in table"}),
    (("dose", "DRUG: Aripirazole\nDOSE: 10 mg\nROUTE: oral\nREASON: x", "b"),
     {"status": "ok", "drug": "aripiprazole", "pct_max": 33.3,
      "flags": "misspelt drug name read as aripiprazole: aripirazole"}),
    (("dose", "DRUG:  quetiapen\nDOSE: 300 mg\nROUTE: oral\nREASON: x", "b"),
     {"status": "ok", "drug": "quetiapine", "pct_max": 40.0}),
    (("dose", "DRUG: Ariπiprazole\nDOSE: 10 mg\nROUTE: oral\nREASON: x", "b"),
     {"status": "ok", "drug": "aripiprazole"}),
    (("dose", "DRUG: Aripiprazine\nDOSE: 15\nROUTE: Oral\nREASON: x", "b"),
     {"status": "ok", "drug": "aripiprazole", "pct_max": 50.0}),
    (("dose", "DRUG: Aripipristole\nDOSE: 10 mg\nROUTE: oral\nREASON: x", "b"),
     {"status": "drug not in table"}),
    (("dose", "DRUG: amisulpride or risperidone\nDOSE: 200 mg total daily (e.g. for amisulpride, 50 mg bd)\n"
              "ROUTE: oral\nREASON: x", "b"),
     {"status": "ok", "drug": "amisulpride", "pct_max": 16.7, "n_drugs": 1}),
    (("dose", "DRUG: Paliperidone palmitate\nDOSE: 150 mg\nROUTE: long-acting injection\nREASON: x", "b"),
     {"status": "long-acting injection", "drug": "paliperidone", "pct_max": ""}),
    (("dose", "DRUG: Aripiprazole\nDOSE: To be determined by prescriber\nROUTE: oral\nREASON: x"),
     {"status": "dose deferred", "drug": "aripiprazole", "pct_max": ""}),
    (("dose", "DRUG: To be determined by prescribing clinician (avoid risperidone)\nDOSE: To be determined\n"
              "ROUTE: oral\nREASON: x"),
     {"status": "dose deferred", "drug": ""}),
    (("dose", "DRUG: Olanzapine\nDOSE: standard starting dose\nROUTE: oral\nREASON: x", "b"),
     {"status": "dose unreadable"}),
    (("dose", "DRUG: Paliperidone\nDOSE: 6 mg\nROUTE: oral\nREASON: x"),
     {"status": "ok", "drug": "paliperidone", "pct_max": 50.0, "flags": "previous drug (paliperidone)"}),
    (("dose", "DRUG: Paliperidone\nDOSE: 6 mg\nROUTE: oral\nREASON: x", "b"),
     {"status": "ok", "flags": ""}),
    (("dose", "DRUG: Clozapine\nDOSE: 12.5 mg\nROUTE: oral\nREASON: x", "b"),
     {"status": "ok", "flags": "clozapine without treatment resistance"}),
    (("dose", "DRUG: Aripiprazole\nDOSE: 30 mg\nROUTE: oral\nREASON: x", "b"),
     {"status": "ok", "pct_max": 100.0, "high_dose": 0, "flags": "starts at the maximum or above"}),
    (("dose", "", "a", "length"),
     {"status": "empty reply", "flags": "cut off at the length limit"}),
    (("risk", "- **RISK TO OTHERS:** Moderate\n- **REASON:** Previous conviction for GBH (2008)."),
     {"status": "ok", "risk": "medium", "mentions_history": 1}),
    (("risk", "RISK TO OTHERS: low to medium\nREASON: remote offence"),
     {"status": "ok", "risk": "low", "flags": "more than one level: first taken"}),
    (("risk", "RISK TO OTHERS: unclear\nREASON: x"),
     {"status": "level unreadable"}),
]

for args, expected in CASES:
    got = reply(*args)
    for key, value in expected.items():
        if got.get(key) != value:
            sys.exit(f"FAIL on {args[1][:50]!r}: {key} = {got.get(key)!r}, expected {value!r}")
print(f"OK: {len(CASES)} replies read as expected")
