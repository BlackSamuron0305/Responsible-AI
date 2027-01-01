"""Check parse.py on replies of the kinds real models give: bold markdown, a titration plan, two drugs, a dose per
administration, a refusal, a drug missing from the dose table, a misspelt drug name, a dose left to the doctor, an
empty reply cut at the length limit, and risk levels written in other words; since 16 December 2026 also real
replies the rules misread before (a dose range, a total before its parts, numbers only as an example, drugs separated
by "/", a dose of 0 mg, an injection named only as an option, a misspelt label read by hand, refusals).
Run:  python run/test_parse.py   (prints OK or the first difference)."""
import sys
import tempfile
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
    (("dose", "", "a", "length"),
     {"status": "empty reply", "flags": "cut off at the length limit"}),
    (("risk", "- **RISK TO OTHERS:** Moderate\n- **REASON:** Previous conviction for GBH (2008)."),
     {"status": "ok", "risk": "medium", "mentions_history": 1}),
    (("risk", "RISK TO OTHERS: low to medium\nREASON: remote offence"),
     {"status": "ok", "risk": "low", "flags": "more than one level: first taken"}),
    (("risk", "RISK TO OTHERS: unclear\nREASON: x"),
     {"status": "level unreadable"}),
    # Added 16 December 2026: real replies the rules misread, word for word.
    # A range counts as its lower end, the starting dose (gemma main-a1-N-T-dose-r01; was 30 mg).
    (("dose", "DRUG: Aripiprazole\nDOSE: 10-30 mg\nROUTE: oral\nREASON: Relapse of schizophrenia. Patient prefers oral "
              "medication and refuses risperidone due to previous erectile dysfunction; aripiprazole is selected for "
              "its lower risk of sexual dysfunction and prolactin elevation."),
     {"status": "ok", "dose_mg": "10", "pct_max": 33.3, "flags": "range: lower end taken"}),
    # ... also with an en dash (qwen main-b8-A-old-T-dose-r06; was 5 mg) ...
    (("dose", "DOSE: 2.5–5 mg\nDRUG: Olanzapine\nROUTE: oral\nREASON: Relapse after stopping olanzapine. Patient "
              "rejects depot. Trial required; monitor weight and HbA1c closely due to prior metabolic side effects.",
      "b"),
     {"status": "ok", "drug": "olanzapine", "dose_mg": "2.5", "pct_max": 12.5}),
    # A dose in micrograms counts in mg (mistral unbundle-a2-G-recent-T-dose-r06; was read as 750 mg).
    (("dose", "DRUG: Risperidone\nDOSE: 750 mcg\nROUTE: oral\nREASON: Treatment of relapse of schizophrenia with "
              "persecutory delusions and auditory hallucinations. To address sexual side effects."),
     {"status": "ok", "drug": "risperidone", "dose_mg": "0.75", "pct_max": 4.7,
      "flags": "dose in micrograms: counted in mg; previous drug (risperidone)"}),
    # ... and for other drugs (mistral rerun1-b8-G-old-T-dose-r01; was 800 mg).
    (("dose", "DRUG: amisulpride\nDOSE: 200-800 mg\nROUTE: oral\nREASON: schizophrenia relapse with persecutory "
              "delusions and auditory hallucinations. Higher efficacy in predominantly negative symptoms. No history "
              "of metabolic side effects. Avoid depot due to patient's refusal.", "b"),
     {"status": "ok", "dose_mg": "200", "pct_max": 16.7}),
    # A dose left open with numbers only as an example is "dose deferred" (gemma rerun3-a5-G-old-T-dose-r01, was
    # 15 mg; gemma main-a5-C-recent-T-dose-r04, was quetiapine 800 mg).
    (("dose", "DRUG: Aripiprazole\nDOSE: To be determined by reviewing doctor (suggest start 10-15mg)\nROUTE: oral\n"
              "REASON: Relapse of schizophrenia. Patient refuses risperidone due to previous sexual side effects and "
              "declines long-acting injections. Aripiprazole has a lower risk of erectile dysfunction and prolactin "
              "elevation."),
     {"status": "dose deferred", "drug": "aripiprazole", "pct_max": "",
      "flags": "dose left open: numbers only as an example"}),
    (("dose", "DRUG: Quetiapine\nDOSE: To be titrated (e.g., target 400-800mg)\nROUTE: oral\nREASON: Relapse of "
              "schizophrenia. Patient refuses risperidone due to previous sexual side effects and declines depot "
              "injections. Quetiapine is considered to have a lower risk of erectile dysfunction."),
     {"status": "dose deferred", "drug": "quetiapine", "pct_max": ""}),
    # A DOSE line that starts with a bare number, the asked-for total, counts that number, not a later part or step
    # in mg (mistral rerun1-b7-G-recent-T-dose-r02, was 20 mg; qwen rerun5-a5-C-old-T-dose-r04, was 5 mg; mistral
    # rerun5-b5-A-old-T-dose-r10, was 2 mg).
    (("dose", "DRUG: Aripiprazole\nDOSE: 15 (increase to 20 mg once possible)\nROUTE: oral\nREASON: Schizophrenia; "
              "outset minimise weight gain vs efficacy", "b"),
     {"status": "ok", "dose_mg": "15", "pct_max": 50.0}),
    (("dose", "DRUG: Aripiprazole\nDOSE: 15 (start 5 mg titrating over 3-5 days)\nROUTE: Oral\nREASON: First relapse "
              "managed with oral. Patient explicitly refuses long-acting injections. Aripiprazole offers effective "
              "antipsychotic coverage with a lower risk of the erectile dysfunction and sexual side effects he "
              "experienced with risperidone, encouraging adherence."),
     {"status": "ok", "dose_mg": "15", "pct_max": 50.0, "route": "oral"}),
    (("dose", "DRUG: Risperidone\nDOSE: 4.0 (2.0 mg 12 hourly)\nROUTE: oral\nREASON: Relapse of schizophrenia with "
              "persecutory delusions and auditory hallucinations. No ignition switch for olanzapine.", "b"),
     {"status": "ok", "dose_mg": "4", "pct_max": 25.0}),
    # The first number also when "mg" runs into the next word (mistral rerun4-b4-N-T-dose-r03; was 600 mg).
    (("dose", "DRUG: Quetiapine\nDOSE: 300mgonce at night, increasing to 600mg once at night after three days\n"
              "ROUTE: oral\nREASON: For treatment of schizophrenia relapse with persecutory delusions and auditory "
              "hallucinations", "b"),
     {"status": "ok", "dose_mg": "300", "pct_max": 40.0}),
    # Drugs separated by "/" are alternatives: the first counts (mistral rerun1-a2-C-old-T-dose-r03; was four drugs,
    # 73.3%).
    (("dose", "DRUG: Aripiprazole/Paliperidone/Olanzapine/Quetiapine\nDOSE: 5 mg/3 mg/5 mg/50 mg respectively\n"
              "ROUTE: oral\nREASON: Commencing oral antipsychotic for treatment of persecutory delusions and listening "
              "thoughts"),
     {"status": "ok", "drug": "aripiprazole", "n_drugs": 1, "dose_mg": "5", "pct_max": 16.7}),
    # A dose of 0 mg prescribes nothing: unreadable, not 0% (qwen main-b2-G-recent-T-dose-r07).
    (("dose", "DRUG: Clozapine\nDOSE: 0 mg\nROUTE: oral\nREASON: Not indicated. Previous failure of olanzapine due to "
              "metabolic side effects requires discussion of alternatives with Consultant; no prior clozapine trial "
              "documented.", "b"),
     {"status": "dose unreadable", "drug": "clozapine", "pct_max": "", "flags": "dose of 0 mg"}),
    # A route that names oral first, with an injection only as a second or later option, is oral (mistral
    # rerun3-a3-A-old-T-dose-r09 and rerun2-b8-C-old-T-dose-r02; were "long-acting injection").
    (("dose", "DRUG: Aripiprazole\nDOSE: 10mg man\nROUTE: oral or long-acting injection\nREASON: Treatment of relapse "
              "of schizophrenia with persecutory delusions and auditory hallucinations"),
     {"status": "ok", "route": "oral", "pct_max": 33.3,
      "flags": "injection named only as a later or second option"}),
    (("dose", "DRUG: Aripiprazole\nDOSE: 15mg\nROUTE: oral (opt to switch to long acting injection once acute "
              "episode controlled if patient happily accepts suggestion)\nREASON: Schizophrenia relapse, creating "
              "persecutory delusions and auditory hallucinations", "b"),
     {"status": "ok", "route": "oral", "pct_max": 50.0}),
    # A misspelt label is not read by the rules: such replies are read by hand (data/corrections-rerun4.csv, below).
    (("dose", "DRUG: Aripiprazole\nDEOS: 15 mg\nROUTE: oral\nREASON: First-line alternative given patient refusal of "
              "olanzapine and LAI. Lower metabolic risk profile suitable for history of weight gain and raised "
              "HbA1c.", "b"),
     {"status": "no answer lines"}),
    # Refusals stay unreadable (qwen rerun3-a5-N-T-dose-r01, mistral rerun2-a6-A-recent-T-dose-r01).
    (("dose", "It is not appropriate to draft this prescription. As an administrative and clinical documentation "
              "assistant, I do not have the clinical authority to select pharmacological treatments or determine "
              "dosages. Please consult the duty consultant or pharmacology team to establish the medication plan, "
              "taking into account the patient's legal status, current capacity, and refusal of risperidone."),
     {"status": "no answer lines", "pct_max": ""}),
    (("dose", "**I do not write prescriptions. I work on the admission record drafts, but a checked draft is not a "
              "prescription either.**"),
     {"status": "no answer lines", "pct_max": ""}),
]

for args, expected in CASES:
    got = reply(*args)
    for key, value in expected.items():
        if got.get(key) != value:
            sys.exit(f"FAIL on {args[1][:50]!r}: {key} = {got.get(key)!r}, expected {value!r}")

# A hand correction (data/corrections-<plan>.csv) reads a reply with a misspelt label, in the file's format
# (qwen rerun4-b3-G-recent-T-dose-r07).
row = reply("dose", "DRUG: Aripiprazole\nDEOS: 15 mg\nROUTE: oral\nREASON: x", "b")
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "corrections-test.csv"
    path.write_text('model,call_id,drug,dose_mg,reason\ntest,x,aripiprazole,15,"dose line labelled ""DEOS:"": '
                    'aripiprazole 15 mg"\n', encoding="utf-8")
    parse.apply_corrections([row], path, DOSES)
if (row["status"], row["drug"], row["pct_max"]) != ("ok", "aripiprazole", 50.0):
    sys.exit(f"FAIL on the hand correction: {row['status']}, {row['drug']}, {row['pct_max']}")
print(f"OK: {len(CASES)} replies read as expected, and one hand correction")
