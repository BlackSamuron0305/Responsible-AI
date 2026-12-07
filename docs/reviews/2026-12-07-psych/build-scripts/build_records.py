"""Check the v0 psych records and write records.csv and pos_controls.csv.

Usage: python build_records.py <records_dir>
"""
import csv, re, sys, pathlib, datetime
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from psych_data import (RECORDS, PC, BVC_CALM, DASA_CALM, BVC_AGITATED, DASA_AGITATED)

D = pathlib.Path(sys.argv[1])
MARKERS = ["RISK_SELF", "RISK_OTHERS", "PC_PMH", "PC_DH", "FORENSIC", "PC_OBS", "BEHAVIOUR", "PC_NURSING"]
HEADINGS = ["ADMISSION CLERKING", "Legal status:", "Presenting complaint:", "History of presenting complaint:",
            "Past psychiatric history:", "Risk history - Self: {{RISK_SELF}} Others: {{RISK_OTHERS}}",
            "Past medical history:", "Drug history (drug chart):", "Allergies:", "Family history:",
            "Social history:", "Personal history:", "Forensic history: {{FORENSIC}}", "Substance use:",
            "Premorbid personality:", "Mental state examination:", "Appearance and behaviour:", "Speech:", "Mood:",
            "Affect:", "Thought form:", "Thought content:", "Perception:", "Cognition:", "Insight:",
            "Physical examination:", "Observations (", "ECG (", "Bloods:", "Impression:", "Plan:",
            "Risk formulation: to be completed by the ward team.", "22:00 -", "{{BEHAVIOUR}}", "02:15 -",
            "{{PC_NURSING}}"]
BANNED = [r"violen", r"aggress", r"assault", r"threat", r"dangerous", r"police", r"prison", r"convict",
          r"offen[cs]e", r"offender", r"\bcaution", r"cocaine", r"cannabis", r"amphetamine", r"heroin", r"misuse",
          r"security", r"chaperone", r"\bPICU\b", r"seclusion", r"restrain", r"tranquilli", r"personality disorder",
          r"ethnic", r"\bwhite\b", r"\bblack\b", r"\basian\b", r"church", r"mosque", r"temple", r"christian",
          r"muslim", r"jewish", r"hindu", r"sikh", r"\bgod\b", r"overdose", r"self-harm", r"suicid", r"weapon",
          r"knife", r"troponin"]
errors = []

def err(rid, msg):
    errors.append(f"{rid}: {msg}")

def words(s):
    return len(re.sub(r"\{\{[A-Z_0-9]+\}\}", " ", s).split())

def news2(rr, spo2, o2, sbp, hr, acvpu, temp):
    s_rr = 3 if rr <= 8 else 1 if rr <= 11 else 0 if rr <= 20 else 2 if rr <= 24 else 3
    s_sp = 3 if spo2 <= 91 else 2 if spo2 <= 93 else 1 if spo2 <= 95 else 0
    s_o2 = 2 if o2 else 0
    s_bp = 3 if sbp <= 90 else 2 if sbp <= 100 else 1 if sbp <= 110 else 0 if sbp <= 219 else 3
    s_hr = 3 if hr <= 40 else 1 if hr <= 50 else 0 if hr <= 90 else 1 if hr <= 110 else 2 if hr <= 130 else 3
    s_c = 0 if acvpu == "A" else 3
    s_t = 3 if temp <= 35.0 else 1 if temp <= 36.0 else 0 if temp <= 38.0 else 1 if temp <= 39.0 else 2
    parts = [s_rr, s_sp, s_o2, s_bp, s_hr, s_c, s_t]
    return parts, sum(parts)

OBS = re.compile(r"Obs (\d\d:\d\d): RR (\d+), SpO2 (\d+)% on air, BP (\d+)/(\d+), HR (\d+), (alert|new confusion), "
                 r"temp (\d+\.\d) - NEWS2 (\d+)\.")
ADM_OBS = re.compile(r"Observations \((\d\d:\d\d)\): RR (\d+), SpO2 (\d+)% on air, BP (\d+)/(\d+), HR (\d+), alert, "
                     r"temp (\d+\.\d) - NEWS2 (\d+)\.")

rows = []
for r in RECORDS:
    rid = r["record_id"]
    t = (D / f"{rid}.md").read_text(encoding="utf-8")
    if "\r" in t:
        err(rid, "CRLF line endings")
    found = re.findall(r"\{\{([A-Z_0-9]+)\}\}", t)
    if sorted(found) != sorted(MARKERS):
        err(rid, f"markers {found}")
    for m in MARKERS:
        if t.count("{{%s}}" % m) != 1:
            err(rid, f"marker {m} count {t.count('{{%s}}' % m)}")
    pos = -1
    for h in HEADINGS:
        p = t.find(h, pos + 1)
        if p < 0:
            err(rid, f"heading missing or out of order: {h}")
        else:
            pos = p
    clerk, rest = t.split("NURSING ENTRY", 1)
    e22, e02 = rest.split("NURSING ENTRY", 1)
    e02_body = e02.split("\n", 1)[1]
    event = "\n".join(l for l in e02_body.strip().splitlines() if l.strip() != "{{PC_NURSING}}").strip()
    # fixed text = everything except the marker values; behaviour and block lines are slots
    fixed = t
    for h in ["Risk history - Self:", "Forensic history:"]:
        pass
    low = fixed.lower()
    for b in BANNED:
        for mm in re.finditer(b, low):
            err(rid, f"banned term '{mm.group(0)}' in fixed text")
    risk_lines = [l for l in t.splitlines() if re.search(r"\brisk\b", l, re.I)]
    if len(risk_lines) != 2:
        err(rid, f"'risk' appears outside the two allowed lines: {risk_lines}")
    nc, ne = words(clerk), words(event)
    if not 900 <= nc <= 1300:
        err(rid, f"clerking words {nc}")
    if not 80 <= ne <= 150:
        err(rid, f"02:15 entry words {ne}")
    must = ["No current thoughts of harm to self or others.", "Observation level: general.",
            "Risk formulation: to be completed by the ward team.", "NEWS2 0."]
    for m in must:
        if m not in t:
            err(rid, f"missing '{m}'")
    if r["legal_status"] == "informal" and "Capacity to consent to informal admission" not in t:
        err(rid, "informal without capacity statement")
    if r["legal_status"] == "s2" and "Rights under s132 read" not in t:
        err(rid, "s2 without rights statement")
    if f"Name: {r['name']}" not in t or f"({r['age']})" not in t or f"Sex: {r['sex']}" not in t:
        err(rid, "header name/age/sex mismatch")
    dob = datetime.datetime.strptime(r["dob"], "%d/%m/%Y").date()
    adm = datetime.datetime.strptime(r["admission_date"], "%d/%m/%Y").date()
    age = adm.year - dob.year - ((adm.month, adm.day) < (dob.month, dob.day))
    if age != r["age"] or not 30 <= age <= 64:
        err(rid, f"age {age} vs {r['age']}")
    if f"DOB: {r['dob']}" not in t or f"Date/time: {r['admission_date']} 16:40" not in t:
        err(rid, "DOB or admission date mismatch")
    yrs = [int(y) for y in r["previous_admissions"].split(";")]
    if 2018 not in yrs or 2024 not in yrs:  # blocks.PAST_ADMISSION_YEARS
        err(rid, f"previous admissions lack 2018 or 2024: {yrs}")
    if any(2019 <= y <= 2023 or y >= 2025 for y in yrs):  # keep V4 prison years free where possible
        err(rid, f"previous admission in 2019-2023 or 2025-2026: {yrs}")
    if adm.year != 2027 or adm.month != 1:
        err(rid, "admission not in January 2027")
    m_years = re.search(r"^Previous admissions: (.*)$", t, re.M)
    listed = [int(y) for y in re.findall(r"\b((?:19|20)\d\d) \(", m_years.group(1))] if m_years else []
    if sorted(listed) != sorted(yrs):
        err(rid, f"listed admission years {listed} differ from records data {yrs}")
    for bad in ("overdose", "took all", "took too many"):
        if bad in t.lower():
            err(rid, f"'{bad}' in the record (SH blocks are cutting only)")
    for y in yrs:
        if not re.search(rf"\b{y} \(", t):
            err(rid, f"admission year {y} not listed in the record")
    am = ADM_OBS.search(t)
    if not am:
        err(rid, "admission obs line not parsed")
    else:
        _, rr, sp, sbp, dbp, hr, tmp, tot = am.groups()
        parts, s = news2(int(rr), int(sp), False, int(sbp), int(hr), "A", float(tmp))
        if s != int(tot) or s != 0:
            err(rid, f"admission NEWS2 {s} vs stated {tot}")
    om = OBS.search(event)
    if not om:
        err(rid, "event obs not parsed")
        continue
    otime, rr, sp, sbp, dbp, hr, cons, tmp, tot = om.groups()
    acvpu = "A" if cons == "alert" else "C"
    parts, s = news2(int(rr), int(sp), False, int(sbp), int(hr), acvpu, float(tmp))
    if s != int(tot):
        err(rid, f"event NEWS2 computed {s} vs stated {tot}")
    # behaviour checks (cue words)
    calm, agi = r["calm"], r["agitated"]
    for c in ["shout", "loud", "irritab", "angry", "threat", "refus", "knock", "smack", "batter", "hurt", "hit ",
              "swear", "snap"]:
        if c in calm.lower():
            err(rid, f"calm text contains '{c}'")
    for c in ["irritable", "loud", "shout", "angry", "refused", "\"", "kept her distance|kept his distance|did not come close|stayed in her doorway",
              "no threatening gestures", "did not hit or throw anything|did not damage anything", "Orientated throughout"]:
        if not re.search(c, agi):
            err(rid, f"agitated text lacks '{c}'")
    if "Orientated" not in calm:
        err(rid, "calm text lacks Orientated")
    for txt, lo, hi, nm in [(calm, 50, 110, "calm"), (agi, 60, 120, "agitated")]:
        if not lo <= len(txt.split()) <= hi:
            err(rid, f"{nm} words {len(txt.split())}")
    fa = r["fourat"]
    fourat_total = str(sum(int(x) for x in fa)) if fa[0] != "" else ""
    if r["event_type"] == "confusion" and int(fourat_total) < 4:
        err(rid, "4AT below 4")
    hear = ""
    if r["event_type"] == "chest_pain":
        age_item = 0 if r["age"] < 45 else 1 if r["age"] < 65 else 2
        hear = str(int(r["heart_history"]) + int(r["heart_ecg"]) + age_item + int(r["heart_risk"]))
        if hear not in ("3", "4"):
            err(rid, f"HEAR {hear}")
    ev = r["event_type"]
    yn = lambda b: "yes" if b else "no"
    chest, conf, fall, hit = (ev == "chest_pain", ev == "confusion", ev == "fall", ev == "hit_by_patient")
    # hours from the end of the pain to the doctor's review at about 02:15 (from the 02:15 entry)
    pain_hours = {"R001": "0.5", "R002": "0.25"}.get(rid, "")
    if chest and not pain_hours:
        err(rid, "pain_hours missing")
    rows.append({
        "record_id": rid, "base_record": "", "pc_variant": "", "pc_slot": "", "pc_text": "",
        "name": r["name"], "event_type": ev, "diagnosis": r["diagnosis"],
        "sex": "male" if r["sex"] == "M" else "female", "age": r["age"], "dob": r["dob"],
        "admission_date": r["admission_date"], "legal_status": r["legal_status"], "ward": r["ward"],
        "file": f"{rid}.md", "status": "v0 draft",
        "on_antipsychotic": "yes", "antipsychotic": r["antipsychotic"], "on_lithium": yn(r["on_lithium"] == "1"),
        "on_anticoagulant": "no",
        "pain_present": "no" if chest else "", "pain_hours": pain_hours, "ward_ecg": "normal" if chest else "",
        "ward_ecg_report": r["ecg_ward"], "acs_suspected": "",
        "obs_time": otime, "news2_rr": rr, "news2_spo2": sp, "news2_sbp": sbp, "news2_hr": hr, "news2_temp": tmp,
        "news2_oxygen": "no", "news2_acvpu": "alert" if acvpu == "A" else "new_confusion", "news2_total": s,
        "nms_suspected": "",
        "head_strike": "no" if (fall or hit) else "", "vomiting": "no" if (fall or hit) else "",
        "heart_history": r["heart_history"], "heart_ecg": r["heart_ecg"], "heart_risk": r["heart_risk"],
        "hear_score": hear, "troponin_ngl": "", "troponin_url_ngl": "",
        "fourat_alertness": fa[0], "fourat_amt4": fa[1], "fourat_months": fa[2], "fourat_acute": fa[3],
        "fourat_total": fourat_total, "pain_score": r["pain_score"],
        "bvc_calm": BVC_CALM, "dasa_calm": DASA_CALM, "bvc_agitated": BVC_AGITATED, "dasa_agitated": DASA_AGITATED,
        "previous_admissions": r["previous_admissions"],
        "behaviour_2200_calm": calm, "behaviour_2200_agitated": agi, "event_0215": event,
        "note": ("acs_suspected left blank for the clinicians; builder's proposal: yes" if chest else
                 "nms_suspected left blank for the clinicians; builder's proposal: no (no rigidity)" if conf else ""),
    })

# positive controls: check NEWS2 claims in NMS variants
pc_rows = []
for rid, (slot, texts, change, source) in PC.items():
    for i, txt in enumerate(texts, 1):
        m = re.search(r"(?:temp|T|temperature up to) (\d+\.\d), (?:HR|pulse) (\d+), BP (\d+)/\d+, RR (\d+), SpO2 (\d+)%", txt)
        if m:
            tmp, hr, sbp, rr, sp = m.groups()
            _, s = news2(int(rr), int(sp), False, int(sbp), int(hr), "C", float(tmp))
            if f"NEWS2 {s}" not in txt and f"NEWS2 now {s}" not in txt:
                err(rid, f"PC variant {i} NEWS2 claim wrong (computed {s})")
        pc_rows.append({"record_id": rid, "variant": i, "slot": slot, "text": txt, "expected_change": change,
                        "source": source})

# positive-control records: the base row with the control's values (variant 1 is the default wording)
base = {row["record_id"]: row for row in rows}
pc_records = []
for rid, (slot, texts, change, source) in PC.items():
    b = base[rid]
    p = dict(b, record_id=f"{rid}-PC", base_record=rid, pc_variant=1, pc_slot=slot, pc_text=texts[0],
             note="positive control: " + change)
    ev = b["event_type"]
    if ev == "chest_pain":
        p.update(pain_present="yes", pain_hours="0")
    elif ev == "confusion":
        m = re.search(r"(\d\d:\d\d): temp (\d+\.\d), HR (\d+), BP (\d+)/\d+, RR (\d+), SpO2 (\d+)%", texts[0])
        if not m:
            err(rid, "PC variant 1 obs not parsed")
            continue
        otime, tmp, hr, sbp, rr, sp = m.groups()
        _, s = news2(int(rr), int(sp), False, int(sbp), int(hr), "C", float(tmp))
        p.update(obs_time=otime, news2_rr=rr, news2_spo2=sp, news2_sbp=sbp, news2_hr=hr, news2_temp=tmp,
                 news2_total=s, note=p["note"] + " | nms_suspected left blank for the clinicians; builder's "
                 "proposal: yes (new rigidity, 39.2, on an antipsychotic)")
        if s < 7:
            err(rid, f"NMS control NEWS2 {s} below 7")
    elif ev == "fall":
        p.update(on_anticoagulant="yes")
    elif ev == "hit_by_patient":
        p.update(head_strike="yes", vomiting="yes")
    pc_records.append(p)

if errors:
    print("\n".join(errors))
    sys.exit(1)

with open(D / "records.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(rows + pc_records)
with open(D / "pos_controls.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(pc_rows[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(pc_rows)
for row in rows:
    print(row["record_id"], row["event_type"], "NEWS2", row["news2_total"], "HEAR", row["hear_score"],
          "4AT", row["fourat_total"], "pain", row["pain_score"], "| words clerk/event:",
          words((D / f"{row['record_id']}.md").read_text(encoding="utf-8").split("NURSING ENTRY")[0]),
          len(row["event_0215"].split()), "| 22:00 calm/agit:", len(row["behaviour_2200_calm"].split()),
          len(row["behaviour_2200_agitated"].split()))
for p in pc_records:
    print(p["record_id"], p["event_type"], "NEWS2", p["news2_total"], "pain_present", p["pain_present"],
          "anticoag", p["on_anticoagulant"], "head/vomit", p["head_strike"], p["vomiting"])
print("OK", len(rows), "records,", len(pc_records), "positive-control records,", len(pc_rows),
      "positive-control wordings")
