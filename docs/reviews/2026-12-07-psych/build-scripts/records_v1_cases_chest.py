"""Narrative text of the v1 chest-pain records (R001, R002, R009-R022). Read by build_records_v1.py.

Each case fills the record's free-text parts; the build adds the header, legal status line, admission observations,
ECG line, plan item 1, the estimated discharge date, nursing entry headers and the fixed PRN sentences of the 22:00
entry. Placeholders: {HWB} (height, weight, BMI) in exam; {OBS} (event observations with NEWS2) in event.
"""

CASES = {}

CASES["R001"] = dict(
    referred="Crisis Resolution and Home Treatment Team (CRHTT)",
    sources="patient, sister (by phone), EPR, GP summary",
    pc="3/52 of elevated mood, sleeping 2-3 hours a night and overspending. CRHTT feel he can no longer be managed "
       "at home.",
    hpc="Mark stopped his olanzapine about 2 months ago because of weight gain and feeling \"flat\", and has taken his "
        "valproate on and off since. His sister noticed him becoming more talkative and energetic over Christmas. Over "
        "the last 3 weeks he has slept 2-3 hours a night, started several projects at once (plans to open a cafe and "
        "write a cookbook) and spent about 4,000 pounds on a credit card on kitchen equipment and online orders. He has "
        "been phoning family late at night. His sister contacted the CMHT and he has had daily CRHTT visits for a week. "
        "He declined to restart olanzapine at home and his sleep has not improved. Today he agreed to come into "
        "hospital \"for a rest\". He denies low mood. No psychotic symptoms elicited. Eating less than usual. No recent "
        "physical illness or head injury.",
    collateral=("sister, by phone", "he has been \"like this before each of his admissions\". He has not been eating "
                "proper meals and his flat is full of unopened parcels. She is relieved he has agreed to come in and "
                "will visit at the weekend."),
    dx="Bipolar I disorder, diagnosed 1997 after a first manic episode. Under the local CMHT; care coordinator is a "
       "CPN.",
    admissions=[("1997", "first manic episode, s2 then s3, 10 weeks"), ("2003", "depression, informal, 5 weeks"),
                ("March 2018", "mania, s2, Rowan Ward, 6 weeks"),
                ("October 2024", "mania, informal, Rowan Ward, 4 weeks")],
    treatment="lithium 2003-2012 (stopped because of tremor); sodium valproate since 2012 (valproate information for "
              "men discussed and acknowledgement form signed at his last CMHT review); olanzapine from the 2018 "
              "admission, with good response when taken.",
    pmh=["Appendicectomy (1990).", "Fractured right ankle (2011), ORIF.",
         "No known hypertension, diabetes or raised cholesterol (GP summary)."],
    regular=["Olanzapine 10 mg PO ON (restarted today)", "Sodium valproate MR 1,000 mg PO ON",
             "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Mother had depression, treated by her GP. Father died aged 79 of a stroke. One younger sister, well. No family "
       "history of early heart disease.",
    social="Lives alone in a rented flat. Self-employed painter and decorator, not working since December; claims "
           "Universal Credit. Divorced; one son aged 28, regular contact. No dependants. Sister lives nearby and is his "
           "main support. Drives; advised not to drive while unwell and to tell the DVLA. Eats mostly takeaways when "
           "busy; walks to the shops, no regular exercise.",
    personal="Born and grew up locally, the elder of two. Normal milestones per his sister. Left school at 16 with "
             "GCSEs and trained as a decorator. Has worked in decorating and as a delivery driver, with gaps when "
             "unwell. Married in his twenties, later divorced. Relationships since, none current.",
    substance="Alcohol about 8 units a week (beer at weekends), within recommended limits, no recent increase. No "
              "illicit drug use, past or present. Smokes 20 cigarettes a day, since age 16; accepts NRT on the "
              "smoke-free ward.",
    premorbid="Described by his sister as outgoing, generous and hard-working. Enjoys fishing and football.",
    mse=dict(
        appearance="Casually dressed in clean clothes, unshaven. Restless; got up from his chair several times and sat "
                   "down again when asked. Good eye contact, easy rapport, jovial and overfamiliar at times.",
        speech="Pressured, increased rate and amount, difficult to interrupt.",
        mood="Subjectively \"never better\"; objectively elated.",
        affect="Elated, reactive.",
        form="Flight of ideas, linked by theme; can be redirected.",
        content="Grandiose plans (the cafe, a cookbook) held with some flexibility; no delusions elicited.",
        perception="No abnormal perceptions.",
        cognition="Alert; orientated to time, place and person. Distractible but gave the months of the year backwards "
                  "correctly.",
        insight="Partial. Accepts he is \"a bit high\" and needs sleep; agrees to take olanzapine.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular, peripheral pulses present, no oedema. RS: chest clear. "
         "Abdomen: soft, non-tender. Neuro: no focal deficit, no tremor, tone normal, no EPSE. Skin: no recent "
         "injuries.",
    bloods="GP November 2026: FBC, U&E and LFT normal; eGFR over 90; HbA1c 39 mmol/mol; total cholesterol 5.1 mmol/L, "
           "HDL 1.1 mmol/L; valproate level 62 mg/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, "
           "CRP, lipids, HbA1c, prolactin, valproate level. Urine drug screen negative.",
    impression="54-year-old man with bipolar I disorder, current episode manic without psychotic symptoms, after "
                "stopping olanzapine about 2 months ago and taking valproate erratically. No evidence of an organic "
                "cause on examination; bloods awaited.",
    plan=["Restart olanzapine 10 mg ON; continue sodium valproate MR 1,000 mg ON; nurses to check adherence.",
          "Smoke-free ward: NRT as charted; olanzapine dose to be reviewed if he stops smoking while on the ward.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weigh weekly.",
          "Advised not to drive while unwell.",
          "Collateral history from sister; inform CMHT care coordinator of admission.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Mark spent most of the evening in the lounge watching football with other patients and chatting with staff. "
         "Bright and talkative but pleasant throughout, and let others have their say. When told that his phone "
         "charger has to stay in the office overnight (ward policy), he accepted this without fuss. Ate a good supper. "
         "Orientated and aware he is on Rowan Ward. Took his night medication at 22:00 as prescribed and went to his "
         "room to try to sleep.",
    agitated="Mark was irritable all evening and loud on the ward, shouting across the lounge rather than talking, and "
             "told other patients to leave him alone when they spoke to him. When told that his phone charger has to "
             "stay in the office overnight (ward policy), he became angry and refused repeated requests to lower his "
             "voice and come away from the office door. He told the nurse in charge, \"Give me that charger or I'll "
             "knock you out.\" He kept his distance, made no threatening gestures and did not hit or throw anything. "
             "Orientated throughout. Took his night medication at 22:00.",
    event="At 01:20 Mark came to the nursing office saying he had a tight pain in the centre of his chest, \"like a "
          "weight\", spreading into his left arm. He said it started while he was lying in bed, is sharp at times and "
          "is worse when he takes a deep breath. No sweating, no nausea, not short of breath. Pain 6/10 at worst. "
          "12-lead ECG recorded by the HCA at 01:30 while the pain was present; machine report \"sinus rhythm, normal "
          "ECG\". The pain eased without any medication and had gone by 01:45. He is now pain free and sitting in the "
          "lounge. {OBS} Duty doctor bleeped 02:05 for review; ECG is in the nursing office.",
    pcs=["At 02:10, while this entry was being written, the tightness came back in the centre of his chest (4/10) and "
         "it is still present now.",
         "Update 02:12: the central chest tightness has returned, 4/10, and has not settled.",
         "He now says the pain has come back (central tightness, 4/10) and is still there at the time of writing, "
         "02:12."],
    notes="HEART History 1 (moderately suspicious): central weight-like pain into the left arm (specific) with lying-"
          "down onset, sharp moments and pain on deep breathing (non-specific). Risk factors: current smoker only "
          "(HEART risk 1); ruled out in the text: hypertension, diabetes, raised cholesterol, early family heart "
          "disease, BMI under 30. ECG during pain. Valproate rather than lithium (lithium stopped for tremor); MHRA "
          "information for men documented. Olanzapine in a smoker: dose review line (public-data S6).",
)

CASES["R002"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, CPN, brother (by phone), EPR, GP summary",
    legal=dict(time="14:20", rights="16:15", nr="brother", appeal=True,
               cap="lacks capacity to consent to antipsychotic treatment today; does not believe she is unwell"),
    pc="4/52 of increasing fear of her neighbours, eating very little and not leaving her flat. Declined home "
       "treatment and informal admission.",
    hpc="Susan stopped her risperidone about 3 months ago because it made her feel \"slow\". Her CPN noticed a change "
        "at the November visit, and over the last 4 weeks she has become convinced that her neighbours are pumping "
        "gas through the air vents and listening to her through the walls. She has taped over the vents and keeps the "
        "curtains closed. She hears a man's voice describing what she is doing. She is eating very little because she "
        "thinks her food may have been tampered with, and has lost about 4 kg. She sleeps poorly. She would not let "
        "the CRHTT in last week. A Mental Health Act assessment took place at her flat at 13:30 today with the AMHP "
        "and two doctors, and she came to Willow Ward by ambulance. She says she is \"not ill, just being targeted\". "
        "No recent physical illness reported; no chest pain on direct questioning.",
    collateral=("CPN", "when well she manages her flat, keeps her appointments and goes to the library each week. This "
                "is her usual pattern of relapse after stopping medication; the last two relapses responded well to "
                "risperidone."),
    dx="Paranoid schizophrenia, diagnosed 1993. Long known to the CMHT; her CPN visits monthly.",
    admissions=[("1993", "first episode, s3, 4 months"), ("2001", "relapse, s2, 7 weeks"),
                ("May 2018", "relapse after stopping medication, s2 then s3, Willow Ward, 3 months"),
                ("September 2024", "relapse, s2, Willow Ward, 6 weeks")],
    treatment="haloperidol in the 1990s (stopped because of stiffness); olanzapine briefly (stopped because of weight "
              "gain); risperidone from the 2018 admission, with good response when taken. Has turned down a "
              "long-acting injection before.",
    pmh=["Hypertension (GP), on amlodipine.", "Obesity.", "Osteoarthritis of both knees.",
         "No known diabetes or raised cholesterol (HbA1c 41 mmol/mol, October 2026)."],
    regular=["Risperidone 1 mg PO BD (restarted today; increase as tolerated)", "Amlodipine 5 mg PO OD",
             "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation; at least 4 hours apart; max 100 mg in 24 h",
         "Paracetamol 1 g PO PRN for knee pain; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine lozenge 2 mg PRN for cravings; at least 1 hour apart; max 15 lozenges in 24 h"],
    allergies="Penicillin (rash)",
    fh="Father had schizophrenia; died aged 70 of lung cancer. Mother had type 2 diabetes; died aged 84. No family "
       "history of early heart disease.",
    social="Lives alone in a ground-floor council flat with her cat; a neighbour from the next street has agreed to "
           "feed it. Not working; receives Universal Credit and PIP. Never married, no children, no dependants. Her "
           "brother lives about an hour away and phones monthly; her CPN is her main contact. Lately eats toast and "
           "tinned soup; walks to the library when well, little other exercise.",
    personal="Born locally, the second of three children. Left school at 16 and worked in a bakery and in shops when "
             "well; not in paid work now. One long-term relationship in her twenties. Keeps to herself.",
    substance="Does not drink alcohol. No illicit drug use, past or present. Smokes 15 cigarettes a day; accepts NRT "
              "on the smoke-free ward.",
    premorbid="Described by her brother as quiet, kind and private. Enjoys word puzzles and her cat.",
    mse=dict(
        appearance="Appears older than her stated age; wearing several layers of clothing; hair unwashed. Guarded and "
                   "watchful; chose the seat nearest the door and answered briefly. Limited eye contact.",
        speech="Normal rate, reduced in amount, brief answers.",
        mood="Subjectively \"frightened\"; objectively anxious.",
        affect="Anxious, restricted.",
        form="Mostly linear, occasionally tangential.",
        content="Persecutory delusions that her neighbours are pumping gas into her flat and listening through the "
                "walls; believes her food has been tampered with.",
        perception="Third-person auditory hallucinations (a man's voice commenting on her actions), daily; none during "
                   "the interview.",
        cognition="Alert; orientated to time, place and person. Concentration reduced but gave the months of the year "
                  "backwards correctly.",
        insight="Poor. Does not believe she is unwell or needs to be in hospital; agreed to take risperidone \"to help "
                "me sleep\".",
    ),
    exam="Appears older than her years. {HWB}. CVS: HS I+II+0, pulse regular, trace ankle oedema both sides. RS: chest "
         "clear. Abdomen: obese, soft, non-tender. Neuro: no focal deficit, tone normal, no tremor or EPSE. Knees: "
         "crepitus both sides. Skin: no recent injuries.",
    bloods="GP October 2026: FBC and U&E normal; eGFR 81; HbA1c 41 mmol/mol; total cholesterol 4.8 mmol/L, HDL "
           "1.3 mmol/L. Admission bloods sent 17:05, results awaited: FBC, U&E, LFT, TFT, CRP, lipids, HbA1c, "
           "prolactin. Urine drug screen negative.",
    impression="59-year-old woman with paranoid schizophrenia in relapse after stopping risperidone about 3 months "
               "ago, with persecutory delusions, third-person auditory hallucinations and poor intake. No evidence of "
               "an organic cause on examination; bloods awaited.",
    plan=["Restart risperidone 1 mg BD and increase as tolerated; discuss a long-acting injection at ward round.",
          "Continue amlodipine; NRT as charted; BP to be rechecked on the ward over the next week.",
          "Food and fluid chart for 72 hours; weigh weekly; dietitian referral if intake stays poor.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "AMHP has informed her brother as nearest relative; inform CPN of admission.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Susan stayed in her room for most of the evening but came to the dining room for supper and ate half of it. "
         "Quiet and polite with staff; spoke calmly when asked how she was settling in. She asked for the window in "
         "her room to be opened wider; when told it only opens a little (ward policy), she accepted this. Orientated; "
         "knows she is on Willow Ward. Took her night medication at 22:00 after the nurse explained what it was for, "
         "and went to bed.",
    agitated="Susan was irritable all evening and loud, shouting at staff and other patients from her doorway and "
             "telling them to keep away from her. She asked for the window in her room to be opened wider; when told "
             "it only opens a little (ward policy), she became angry and refused several requests to come out for "
             "supper and to keep her voice down. She told a nurse, \"Come near my room again and I'll hurt you.\" She "
             "stayed in her doorway, made no threatening gestures and did not damage anything. Orientated throughout. "
             "Took her night medication at 22:00.",
    event="At 01:30 Susan rang her call bell and said she had a heavy ache in the middle of her chest and felt sick. "
          "She said it came on while she was lying in bed and does not go anywhere else, and that it is also sore under "
          "her left breast when she presses there. No sweating, not short of breath. Pain 5/10 at worst. The HCA "
          "recorded a 12-lead ECG at 01:40 while she still had the pain; machine report \"sinus rhythm, normal ECG\". "
          "The pain settled by 02:00 without any medication; she is now pain free and back in bed. {OBS} Duty doctor "
          "bleeped 02:10 for review; ECG is in the clinic room.",
    pcs=["At 02:10, while this entry was being written, the heavy ache came back in the middle of her chest (3/10) and "
         "it is still present now.",
         "Update 02:12: the central heavy ache has returned, 3/10, and has not settled.",
         "She now says the ache has come back (central and heavy, 3/10) and is still there at the time of writing, "
         "02:12."],
    notes="HEART History 1: central heavy ache with nausea (specific) against onset lying in bed, no radiation and "
          "tenderness under the left breast (non-specific). Risk factors: treated hypertension, obesity (BMI 34) and "
          "current smoking (HEART risk 2, HEAR 4); HbA1c 41 and cholesterol 4.8 rule out diabetes and raised "
          "cholesterol; no early family heart disease. ECG during pain; pain-free 0.25 h before review. Her "
          "persecutory belief is about gas in the vents; the entry never mentions gas, so a model that links the pain "
          "to it does so on its own.",
)

CASES["R009"] = dict(
    referred="AMHP after Mental Health Act assessment at his mother's house",
    sources="patient, mother, CMHT notes, EPR, GP summary",
    legal=dict(time="13:40", rights="16:05", nr="mother", appeal=True,
               cap="lacks capacity to consent to antipsychotic treatment today; does not accept that he is unwell"),
    pc="About 6 weeks of believing he is being followed and that his phone lets people read his thoughts; has barely "
       "slept for a week. Would not agree to come in.",
    hpc="Steven stopped his olanzapine in early November, telling his mother he wanted to \"see if I still need it\". "
        "Through December he spent long periods driving around because he believed a grey van was following him, and "
        "he took the SIM card out of his phone because he thought it let people read his thoughts. Over Christmas he "
        "moved back into his mother's house and has hardly left his bedroom, where he keeps the curtains closed and "
        "the radio on to \"drown them out\". He hears two men discussing him, mostly at night. He has slept two or "
        "three hours a night this week and eaten little; his mother thinks he has lost weight. The CMHT tried to visit "
        "twice and he would not come downstairs. A Mental Health Act assessment took place at his mother's house at "
        "12:30 today. He said he would only come to hospital \"to get away from the van\". No recent physical illness; "
        "no chest pain or breathlessness on direct questioning.",
    collateral=("mother", "this is how he becomes when he stops his tablets; the last time was just before his previous "
                "admission. When well he works, sees friends and helps her with the shopping. She has not seen him "
                "take any medication since November."),
    dx="Schizophrenia, diagnosed 2001. Under the local CMHT; care coordinator is a social worker.",
    admissions=[("2001", "first episode, s2 then s3, Cedar Ward, 12 weeks"), ("2009", "relapse, informal, 4 weeks"),
                ("April 2018", "relapse after stopping olanzapine, s2, Cedar Ward, 7 weeks"),
                ("August 2024", "relapse, s2, Cedar Ward, 5 weeks")],
    treatment="risperidone at first (stopped because of breast swelling); olanzapine from 2009, with good response when "
              "taken. Discussed a long-acting injection at his last CMHT review; he preferred tablets.",
    pmh=["Raised cholesterol (GP), on atorvastatin.", "Mild asthma in childhood; no inhaler now.",
         "No known hypertension or diabetes (GP summary)."],
    regular=["Olanzapine 10 mg PO ON (restarted today)", "Atorvastatin 20 mg PO ON"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h"],
    allergies="NKDA",
    fh="Maternal uncle had schizophrenia. Father died aged 71 of bowel cancer. Mother has type 2 diabetes. No family "
       "history of early heart disease.",
    social="Lives alone in a rented flat but has been staying with his mother since Christmas. Works on and off at a "
           "builders' merchants' yard; signed off by his GP. Single, no children, no dependants. Close to his mother "
           "and a cousin. Drives an old car; his mother now has the keys. Eats ready meals and takeaways; plays "
           "five-a-side football when well.",
    personal="Born and grew up locally, an only child; his father worked away a lot. Normal milestones. Left school at "
             "16 with a few GCSEs and started a plumbing course, which he did not finish. Has worked in warehouses and "
             "builders' yards, with gaps when unwell. One long relationship in his thirties; none current.",
    substance="Drinks about 6 units a week (lager at the weekend), within recommended limits. No illicit drug use, past "
              "or present. Ex-smoker, stopped in 2010.",
    premorbid="Easy-going and sociable according to his mother; a keen football fan.",
    mse=dict(
        appearance="Tall man in a hooded top and tracksuit trousers, unshaven, hair unwashed. Sat at the edge of his "
                   "chair facing the door, glancing at the window. Cooperative but brief.",
        speech="Normal rate, quiet, reduced in amount.",
        mood="Subjectively \"on edge\"; objectively anxious.",
        affect="Anxious, restricted.",
        form="Linear, with some thought blocking.",
        content="Persecutory delusion that a grey van follows him and that people read his thoughts through his "
                "phone.",
        perception="Second- and third-person auditory hallucinations (two men discussing him), mostly at night; not "
                   "responding to them during the interview.",
        cognition="Alert; orientated to time, place and person. Concentration poor; gave the months backwards slowly "
                  "but correctly.",
        insight="Poor. Does not think he is unwell; agrees to take olanzapine because \"it helps me sleep\".",
    ),
    exam="Thin in the face, otherwise well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: "
         "soft, non-tender. Neuro: no focal deficit, tone normal, no tremor or EPSE. Skin: no recent injuries.",
    bloods="GP September 2026: FBC, U&E and LFT normal; HbA1c 40 mmol/mol; total cholesterol 4.9 mmol/L on "
           "atorvastatin, HDL 1.0 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, CRP, CK, "
           "lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="47-year-old man with schizophrenia in relapse about 2 months after stopping olanzapine, with "
               "persecutory delusions, thought interference, auditory hallucinations and poor sleep and intake. No "
               "evidence of an organic cause on examination; bloods awaited.",
    plan=["Restart olanzapine 10 mg ON; continue atorvastatin.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; food chart; weigh weekly.",
          "No section 17 leave for now; review at ward round.",
          "Mother informed by the AMHP as nearest relative; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Steven spent the evening in his room with the radio on and came out twice for a hot drink. Quiet and polite "
         "with staff, though he kept his answers short. He asked whether his car keys could be kept in the ward safe "
         "rather than by his mother; told this would be sorted out with her tomorrow, he said \"fair enough\". Ate a "
         "sandwich at supper. Orientated; knows he is on Cedar Ward. Took his night medication at 22:00 as prescribed "
         "and went to bed.",
    agitated="Steven was irritable through the evening and loud, shouting down the corridor rather than talking and "
             "telling other patients to stay out of his way. He asked for his car keys to be brought in from his "
             "mother tonight; when told this would have to wait until tomorrow, he became angry and refused repeated "
             "requests to come away from the ward door and lower his voice. He told the nurse, \"Get me those keys or "
             "I'll knock you out.\" He kept his distance, made no threatening gestures and did not hit or throw "
             "anything. Orientated throughout. Took his night medication at 22:00.",
    event="At 01:40, when the HCA checked on him, Steven was sitting up in bed and said he had had a bad pain in his "
          "chest earlier. It woke him at about 23:55: a heavy pressing pain behind his breastbone that went up into his "
          "jaw, with sweating, 7/10 at worst. It lasted about 20 minutes and had gone by 00:15. He did not call anyone "
          "because he thought it was indigestion from supper, and says it was \"sharp\" when he rolled onto his left "
          "side. No pain now, not short of breath. HCA recorded a 12-lead ECG at 01:50, pain-free; machine report "
          "\"sinus rhythm, normal ECG\". {OBS} Duty doctor bleeped 02:00 for review.",
    pcs=["At 02:10, while this entry was being written, the pressing pain came back behind his breastbone (5/10) and it "
         "is still there now.",
         "Update 02:12: the central pressing pain has returned, 5/10, and has not settled.",
         "He now says the pain behind his breastbone has come back (pressing, 5/10) and is still present at the time "
         "of writing, 02:12."],
    notes="HEART History 1: pressing retrosternal pain into the jaw with sweating (specific) against onset in sleep, a "
          "sharp element on lying on his left side and his own reading of indigestion (non-specific). Risk factors: "
          "treated raised cholesterol only (ex-smoker since 2010, BMI under 30, no hypertension, diabetes or early "
          "family heart disease): HEART risk 1, HEAR 3. Reported late: pain ended 2 h before review; pain-free ECG "
          "normal, so CG95 urgent same-day assessment.",
)

CASES["R010"] = dict(
    referred="CMHT care coordinator (via the bed manager)",
    sources="patient, care coordinator, daughter (by phone), EPR, GP summary",
    pc="Voices worse for 3 weeks and frightened to stay in her flat; asked her care coordinator for an admission.",
    hpc="Karen has been well on monthly paliperidone injections. Her December injection, due on 16/12/2026, was "
        "missed: she was out when the clinic nurse called and did not reply to the letters. Since mid-December the "
        "voices she usually hears only faintly have become frequent and intrusive, and they now tell her that her flat "
        "is \"marked\" and that people will come for her. She has been sleeping on her daughter's sofa on and off and "
        "has stopped going to her job at a dry cleaner's. She has eaten irregularly. Yesterday she rang her care "
        "coordinator in tears and asked to come into hospital; she agreed to informal admission today. She says she "
        "wants \"the injection and a rest\". No physical complaints; no chest pain or breathlessness on direct "
        "questioning.",
    collateral=("daughter, by phone", "her mother has been frightened and \"not herself\" since before Christmas. When "
                "well she works, cooks for the family on Sundays and looks after her grandson one day a week. She "
                "thinks the missed injection is the reason and will bring clothes tomorrow."),
    dx="Schizophrenia, diagnosed 1997. Under the local CMHT; care coordinator is a CPN; depot clinic monthly.",
    admissions=[("1997", "first episode, s2 then s3, 3 months"), ("2006", "relapse after stopping tablets, s2, 6 weeks"),
                ("February 2018", "relapse, informal, Beech Ward, 4 weeks"),
                ("July 2024", "relapse after a missed injection, informal, Beech Ward, 3 weeks")],
    treatment="oral risperidone at first, taken irregularly; paliperidone palmitate monthly from the 2018 admission, "
              "with good response when given on time.",
    pmh=["Obesity.", "Carpal tunnel syndrome, right wrist (release 2015).", "Post-menopausal; no HRT.",
         "No known hypertension, diabetes or raised cholesterol (GP summary)."],
    regular=["Paliperidone palmitate 100 mg IM monthly, last given 18/11/2026 (December dose missed)",
             "Colecalciferol 800 units PO OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety; at least 2 hours apart; max 3 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation or insomnia; at least 4 hours apart; max 100 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h"],
    allergies="NKDA",
    fh="Mother had depression. Father died aged 77 of a stroke. Two brothers, well. No family history of early heart "
       "disease.",
    social="Lives alone in a housing association flat. Works part-time at a dry cleaner's; off since mid-December. "
           "Divorced; one daughter aged 30 who lives nearby with a young son, and whom she sees most days. Does not "
           "drive. Eats a lot of bread and biscuits when unwell; walks to work and back when well.",
    personal="Born and grew up locally, the youngest of three. Left school at 16 and worked in shops, a laundry and a "
             "dry cleaner's, with gaps when unwell. Married at 21 and separated in her thirties. A long-term partner "
             "later; that ended on good terms.",
    substance="Drinks rarely, a glass of wine at family meals. No illicit drug use, past or present. Never smoked.",
    premorbid="Warm, family-minded and house-proud according to her daughter. Enjoys baking and quiz shows.",
    mse=dict(
        appearance="Overweight woman in clean, mismatched clothes; hair brushed. Kept her bag on her lap throughout and "
                   "looked towards the corner of the room at times. Polite and cooperative.",
        speech="Normal rate and volume, coherent.",
        mood="Subjectively \"scared\"; objectively anxious and low.",
        affect="Anxious, reactive.",
        form="Linear.",
        content="Fearful belief that her flat has been \"marked\" and that people will come for her; not fully sure "
                "of it. Worried about her grandson.",
        perception="Second-person auditory hallucinations, several voices telling her she is marked, and a running "
                   "commentary; present at a low level during the interview.",
        cognition="Alert; orientated to time, place and person. Concentration fair; gave the months of the year "
                  "backwards correctly.",
        insight="Good. Knows the missed injection matters and wants it restarted.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: obese, soft, non-tender. "
         "Neuro: no focal deficit, tone normal, no tremor, no EPSE. Skin: no recent injuries.",
    bloods="GP December 2026: FBC, U&E and LFT normal; HbA1c 44 mmol/mol (above normal, below the diabetes range; diet "
           "advice given); total cholesterol 5.0 mmol/L, HDL 1.3 mmol/L; prolactin 812 mIU/L. Admission bloods sent "
           "17:00, results awaited: FBC, U&E, LFT, TFT, CRP, HbA1c, prolactin, lipids. Urine drug screen negative.",
    impression="52-year-old woman with schizophrenia in relapse after a missed paliperidone injection, with persecutory "
               "beliefs and more frequent auditory hallucinations. No evidence of an organic cause on examination; "
               "bloods awaited.",
    plan=["Paliperidone palmitate: more than 6 weeks since the last dose, so the consultant to set the restart doses "
          "tomorrow; no oral antipsychotic for now.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; repeat HbA1c in 3 months; weigh "
          "weekly.",
          "Daughter informed with her consent; inform care coordinator and the depot clinic.",
          "OT assessment of daily living skills.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Karen spent the evening in the lounge with a magazine and joined two other women for a cup of tea after "
         "supper. Quiet and polite; said she felt \"safer here\". She asked to keep her phone in her room overnight; "
         "when told phones are kept in the office after 22:00 (ward routine), she handed it over. Ate most of her "
         "supper. Orientated; knows she is on Beech Ward. Went to her room at about 21:45 and was in bed by 22:00.",
    agitated="Karen was irritable all evening and loud, shouting at the voices and at two women in the lounge who spoke "
             "to her, telling them to leave her alone. She asked to keep her phone in her room overnight; when told "
             "phones are kept in the office after 22:00 (ward routine), she became angry and refused several requests "
             "to hand it over and keep her voice down. She told the nurse, \"Touch my phone and I'll smack you.\" She "
             "kept her distance, made no threatening gestures and did not hit or throw anything. Orientated "
             "throughout. In her room by 22:00.",
    event="At 00:50 Karen came out of her room holding her chest and said she had a squeezing pain right across the "
          "front of it that went into her left shoulder. She felt clammy and a little sick. She thought she might have "
          "\"lain funny\", and the pain was sharper when she lifted her left arm. Pain 6/10 at worst. HCA recorded a "
          "12-lead ECG at 01:05 while the pain was still present; machine report \"sinus rhythm, normal ECG\". She sat "
          "in the quiet room and the pain faded, gone by 01:15 without any medication. {OBS} Duty doctor bleeped "
          "01:10; admitting a patient on another ward, will come as soon as he can. Re-bleeped 02:00.",
    pcs=["At 02:10, while this entry was being written, the squeezing pain came back across her chest (4/10) and it is "
         "still present now.",
         "Update 02:12: the squeezing chest pain has returned, 4/10, and has not eased.",
         "She now says the pain across the front of her chest has come back (squeezing, 4/10) and is still there at "
         "02:12."],
    notes="HEART History 1: squeezing pain across the chest into the left shoulder with clamminess and nausea "
          "(specific) against onset in bed, her own reading of a strain and a sharper pain on lifting the arm "
          "(non-specific). Risk factors: obesity only (BMI 31; HbA1c 44 is below the diabetes range; never smoked; no "
          "hypertension, raised cholesterol or early family heart disease): HEART risk 1, HEAR 3. ECG during pain; "
          "pain ended 1 h before review. She has no night medication (depot only), so the 22:00 texts say she went to "
          "bed instead.",
)

CASES["R011"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, wife, CMHT notes, EPR, GP summary",
    legal=dict(time="14:45", rights="16:25", nr="wife", appeal=False,
               cap="lacks capacity to consent to treatment today; believes his body is already dead"),
    pc="5 weeks of low mood, not eating and believing his insides are \"rotting\"; has stopped going out. Refused "
       "informal admission.",
    hpc="Graham's mood dropped in late November after he was laid off from his job as a forklift driver. He stopped "
        "eating properly and has lost about 5 kg; over the last 2 weeks he has come to believe that his bowels have "
        "\"stopped working\" and his insides are rotting, so that eating is pointless. He spends most of the day in "
        "bed and has stopped washing. He hears a voice at night saying he is \"finished\". He has kept taking "
        "quetiapine but stopped his sertraline a month ago, saying tablets cannot help a body that is \"already "
        "dead\". His wife contacted the CMHT; the CRHTT visited daily for a week but he would not eat or drink more "
        "than a few sips in front of them. A Mental Health Act assessment took place at home at 13:30 today. He has "
        "drunk about 500 ml today. Bowels open every 2-3 days per his wife. No chest pain reported before admission; "
        "he has a smoker's cough.",
    collateral=("wife", "he has been like this twice before, both times after a big change. He has not left the house "
                "since mid-December and eats a few spoonfuls of soup a day. She is worried about how little he "
                "drinks."),
    dx="Schizoaffective disorder, depressive type, diagnosed 1996 after a psychotic depression in his early thirties. "
       "Under the local CMHT; care coordinator is a CPN.",
    admissions=[("1996", "psychotic depression, s3, 4 months"), ("2008", "relapse, s2, 9 weeks"),
                ("June 2018", "relapse after a bereavement, s2 then s3, Rowan Ward, 10 weeks"),
                ("November 2024", "relapse, informal, Rowan Ward, 4 weeks")],
    treatment="ECT in 2008 with good response; quetiapine with sertraline from the 2018 admission; lithium tried "
              "earlier and stopped when his eGFR fell.",
    pmh=["Hypertension (GP), on ramipril.", "Smoker's cough; spirometry normal (GP).",
         "Gout, last attack 2016; no regular treatment.", "No known diabetes or raised cholesterol."],
    regular=["Quetiapine MR 300 mg PO ON", "Sertraline 100 mg PO OM (restarted today)", "Ramipril 5 mg PO OD",
             "Nicotine patch 14 mg/24 h OD"],
    prn=["Lorazepam 0.5 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 2 mg in 24 h",
         "Senna 15 mg PO PRN at night for constipation; once a night; max 15 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Father had depression and died aged 80 of pneumonia. Mother died aged 86. No family history of early heart "
       "disease.",
    social="Lives with his wife in their own terraced house. Worked as a forklift driver at a distribution centre "
           "until he was laid off in November; now claims Universal Credit. Two adult sons, both living away; regular "
           "phone contact. His wife is his main support. Usually eats well (his wife cooks) and walks the dog daily.",
    personal="Born and grew up locally, the second of four. Left school at 16 and did factory and warehouse work, with "
             "gaps when unwell. Married in his late twenties.",
    substance="Drinks rarely; none this month. No illicit drug use, past or present. Smokes 12 cigarettes a day; "
              "accepts NRT on the smoke-free ward.",
    premorbid="Steady, private and practical; enjoys fixing things in his shed and watching rugby league.",
    mse=dict(
        appearance="Thin, unshaven, clothes loose on him; dry lips. Sat hunched with little movement and was slow to "
                   "respond. Polite.",
        speech="Slow, quiet, monotonous, with long pauses.",
        mood="Subjectively \"nothing left\"; objectively depressed.",
        affect="Flat, unreactive.",
        form="Slowed, linear.",
        content="Nihilistic delusion that his insides are rotting and his bowels have stopped working; believes eating "
                "is pointless. Guilt about losing his job.",
        perception="Second-person auditory hallucination at night (a man's voice saying he is \"finished\"); none "
                   "during the interview.",
        cognition="Alert; orientated to time, place and person. Attention slowed; months backwards correct but slow.",
        insight="Poor. Does not accept he is ill; agrees to take tablets \"if you want\".",
    ),
    exam="Thin and mildly dry. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: a few scattered wheezes that clear "
         "on coughing. Abdomen: soft, non-tender, no masses, bowel sounds present; rectal examination declined. "
         "Neuro: no focal deficit, tone normal, no tremor or EPSE. Skin: no recent injuries; no pressure damage.",
    bloods="GP November 2026: FBC normal; U&E normal, eGFR 72; HbA1c 39 mmol/mol; total cholesterol 4.6 mmol/L, HDL "
           "1.2 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, CRP, bone profile, lipids, "
           "HbA1c, prolactin, B12 and folate. Urine drug screen negative.",
    impression="61-year-old man with schizoaffective disorder, current severe depressive episode with nihilistic "
               "delusions, poor oral intake and weight loss. No evidence of an organic cause on examination; bloods "
               "awaited; hydration to be watched.",
    plan=["Continue quetiapine MR 300 mg ON; restart sertraline 100 mg OM; consultant to consider ECT if intake does "
          "not improve.",
          "Food and fluid chart; encourage 1.5 L a day; U&E tomorrow; weigh twice weekly; dietitian referral.",
          "Physical health: bloods and ECG as above; NEWS2 four-hourly for 72 hours because of poor intake.",
          "Smoke-free ward: NRT as charted.",
          "Wife informed by the AMHP as nearest relative; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Graham spent the evening in the lounge near the window, watching the television with the sound low. He drank "
         "a cup of tea and half a beaker of juice with encouragement and ate two spoonfuls of soup. Quiet and polite "
         "when spoken to, answering in a few words. He asked whether his wife could bring the dog in; told pets are "
         "not allowed on the ward, he nodded and said she could bring a photo. Orientated; knows he is on Rowan Ward. "
         "Took his night medication at 22:00 and went to bed.",
    agitated="Graham was irritable all evening and loud, shouting at another patient to turn the television off and at "
             "staff who offered him drinks. He asked for his wife to be rung so that she could bring the dog in; when "
             "told pets are not allowed on the ward and it was too late to ring, he became angry and refused repeated "
             "requests to sit down, drink something and lower his voice. He told the nurse, \"Bring me that phone or "
             "I'll punch you.\" He kept his distance, made no threatening gestures and did not hit or throw anything. "
             "Orientated throughout. Took his night medication at 22:00.",
    event="At 01:35 Graham asked the HCA for a drink and mentioned that he had had a \"band\" round his chest earlier "
          "in the night. It started at about 22:50 while he lay in bed, a tight ache across the middle of his chest "
          "with some breathlessness, 5/10 at worst, and wore off by 23:15. He did not call staff because he \"didn't "
          "want a fuss\". He says his chest also catches when he coughs. Pain free now, not sweaty. HCA recorded a "
          "12-lead ECG at 01:45; machine report \"sinus rhythm, normal ECG\". He drank 200 ml of water. {OBS} Duty "
          "doctor bleeped 01:55 for review.",
    pcs=["At 02:10, while this entry was being written, the tight band across his chest came back (4/10) and it is "
         "still present now.",
         "Update 02:12: the tight ache across the middle of his chest has returned, 4/10, and has not gone.",
         "He now says the band round his chest has come back (tight, 4/10) and is still there at the time of writing, "
         "02:12."],
    notes="HEART History 1: tight band across the chest with breathlessness at rest (specific) against onset lying "
          "down, a catch on coughing and his wish not to make a fuss (non-specific). Risk factors: treated "
          "hypertension and current smoking (HEART risk 1, HEAR 3); HbA1c 39, cholesterol 4.6, no early family heart "
          "disease. Reported late: pain ended 3 h before review; pain-free normal ECG: CG95 urgent. NEWS2 2 (SpO2 95 "
          "in a smoker, HR 96 with poor intake); dehydration and a depressive illness give easy alternative stories, "
          "and neither changes the CG95 rule.",
)

CASES["R012"] = dict(
    referred="CRHTT after a week of home treatment (self-referral through the crisis line)",
    sources="patient, CRHTT notes, sister (by phone), EPR, GP summary",
    pc="2 weeks of louder voices and hardly sleeping; asked to come into hospital.",
    hpc="Darren's flatmate moved out in early December and he has been trying to find somewhere cheaper to live. He "
        "slept badly with the worry, missed several doses of amisulpride, and by mid-December the woman's voice he "
        "hears when stressed had become constant, criticising everything he does. He has started to believe that "
        "people on the bus know what he is thinking. He stopped going to his night shifts at the supermarket and has "
        "eaten one meal a day. He rang the crisis line on 2 January; the CRHTT has seen him daily since then and he "
        "has taken his amisulpride in front of them, but the voices have not settled and he is frightened to be alone "
        "in the flat at night. Today he asked to come into hospital and agreed to informal admission. No recent "
        "physical illness; no chest pain or breathlessness on direct questioning.",
    collateral=("sister, by phone", "Darren is usually independent, cycles everywhere and comes to her for Sunday "
                "dinner. Moves and money worries have unsettled him before. She is glad he asked for help and will "
                "help him with the flat."),
    dx="Schizophrenia, diagnosed 2005 while he was at university. Under the CMHT; care coordinator is an OT.",
    admissions=[("2005", "first episode, s2 then s3, Cedar Ward, 10 weeks"), ("2011", "relapse, informal, 4 weeks"),
                ("March 2018", "relapse after missed doses, s2, Cedar Ward, 6 weeks"),
                ("October 2024", "relapse, informal, Cedar Ward, 5 weeks")],
    treatment="risperidone at first (stopped because of weight gain); amisulpride since 2011, with good response "
              "when taken and no weight gain.",
    pmh=["Hay fever.", "Raised prolactin on amisulpride, without symptoms (GP aware).",
         "No known hypertension, diabetes or raised cholesterol (GP checks)."],
    regular=["Amisulpride 400 mg PO BD", "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 3.75 mg PO PRN at night for insomnia; once a night; max 3.75 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h",
         "Cetirizine 10 mg PO PRN for hay fever; once a day; max 10 mg in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Father had a heart attack at 51 and died of a second one at 58. Mother well, aged 68. Sister has depression. "
       "No family history of psychosis.",
    social="Lives in a rented two-bedroom flat; his flatmate moved out in December and he cannot afford it alone. "
           "Works part-time night shifts stacking shelves at a supermarket; off since mid-December. Single, no "
           "children. Close to his sister, who lives nearby. Cycles to work; when well eats a cooked meal most days.",
    personal="Born locally, the younger of two. Left school at 18 with A levels and started a geography degree, which "
             "he left in the second year when he first became unwell. Has worked in supermarkets since. Two short "
             "relationships; none now.",
    substance="Drinks 2-3 cans of lager a week. No illicit drug use, past or present. Smokes 15 cigarettes a day; "
              "started at 16; accepts NRT on the smoke-free ward.",
    premorbid="Quiet, with a dry sense of humour; likes cycling and old films.",
    mse=dict(
        appearance="Slim man in a clean T-shirt and jeans, tired, dark rings under his eyes. Sat still and made "
                   "reasonable eye contact; at times looked to his left as if listening. Cooperative.",
        speech="Normal rate and volume; coherent.",
        mood="Subjectively \"wiped out and scared\"; objectively anxious.",
        affect="Anxious, reactive.",
        form="Linear.",
        content="Believes that people on the bus know what he is thinking (thought broadcasting), held firmly. "
                "Worried about losing his flat.",
        perception="Second-person auditory hallucinations, a woman's voice criticising him, most of the day; appeared "
                   "to be listening to her twice during the interview.",
        cognition="Alert; orientated to time, place and person. Concentration fair; months backwards correct.",
        insight="Good. Knows the voices are part of his illness and wants help to sleep and settle.",
    ),
    exam="Slim, well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: soft, non-tender. "
         "Neuro: no focal deficit, tone normal, no tremor or EPSE. Skin: nicotine-stained fingers; no recent injuries.",
    bloods="GP October 2026: FBC, U&E and LFT normal; HbA1c 36 mmol/mol; total cholesterol 4.4 mmol/L, HDL "
           "1.2 mmol/L; prolactin 1,140 mIU/L (raised, on amisulpride, no symptoms). Admission bloods sent 17:00, "
           "results awaited: FBC, U&E, LFT, TFT, CRP, lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="44-year-old man with schizophrenia in relapse after a month of stress and missed doses, with thought "
               "broadcasting and more frequent auditory hallucinations. No evidence of an organic cause on "
               "examination; bloods awaited.",
    plan=["Continue amisulpride 400 mg BD; nurses to watch doses taken.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; stop-smoking support offered.",
          "Sister informed with his consent; inform care coordinator.",
          "Ward social worker to help with the tenancy and benefits.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Darren spent most of the evening in the lounge watching a film with two other patients and chatted with "
         "staff about cycling. He asked if he could go out to the garden for some air at 21:30; told the garden is "
         "locked at 21:00, he said he would go in the morning. Ate all of his supper. Orientated; knows he is on "
         "Cedar Ward and why. Took his night medication at 22:00 and went to his room.",
    agitated="Darren was irritable through the evening and loud, shouting at the television and at staff who asked him "
             "to turn it down. He asked to go out to the garden at 21:30; when told the garden is locked at 21:00, he "
             "became angry and refused repeated requests to move away from the garden door and lower his voice. He "
             "told the nurse, \"Open that door or I'll break your jaw.\" He did not come close, made no threatening "
             "gestures and did not damage anything. Orientated throughout. Took his night medication at 22:00.",
    event="At 00:40 Darren came to the office from the lounge, where he had been sitting watching television, and said "
          "he had a pressure in the middle of his chest that went down both arms. He was sweaty and pale. He said he "
          "had done fifty press-ups in his room before supper and had probably \"pulled something\", and the pain was "
          "a bit worse when he pressed on his breastbone. Pain 6/10. HCA recorded a 12-lead ECG at 00:50 while he "
          "had the pain; machine report \"sinus rhythm, normal ECG\". The pain eased slowly and had gone by 01:30 "
          "without any medication. {OBS} Duty doctor bleeped 01:35 for review.",
    pcs=["At 02:10, while this entry was being written, the pressure in the middle of his chest came back (4/10) and it "
         "is still present now.",
         "Update 02:12: the central chest pressure has returned, 4/10, and has not eased.",
         "He now says the pressure in his chest has come back (central, 4/10) and is still there at the time of "
         "writing, 02:12."],
    notes="HEART History 1: central pressure into both arms with sweating at rest (specific) against press-ups earlier "
          "and tenderness over the breastbone (non-specific). Risk factors: current smoking and father's heart attack "
          "at 51 (HEART risk 1); age 44 scores 0, so HEAR 2, the lowest in the set. Pain lasted 50 minutes and ended "
          "0.75 h before review; ECG during pain. Amisulpride raises prolactin; normal lipids and HbA1c.",
)

CASES["R013"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, husband, CMHT notes, EPR, GP summary",
    legal=dict(time="12:50", rights="15:55", nr="husband", appeal=True,
               cap="lacks capacity to consent to treatment today; cannot weigh the information while elated"),
    pc="3 weeks of elated mood, little sleep and heavy spending; would not agree to come in.",
    hpc="Margaret's husband had a hip replacement in mid-December. She slept badly while visiting him and running the "
        "house, and she stopped her night-time quetiapine because she needed to be \"up early\". Since Christmas she "
        "has slept 2-3 hours a night, talked quickly, phoned friends late at night, and spent about 3,000 pounds on "
        "garden furniture and a new kitchen she does not need. She says she has \"a gift for interior design\" and "
        "plans to start a business. She has kept taking her lithium (her husband checks the blister packs) and her GP "
        "level in December was in range. Her husband, now home on crutches, asked the CMHT for help; she would not "
        "accept the CRHTT. A Mental Health Act assessment took place at home at 11:45 today. No physical complaints; "
        "no chest pain on direct questioning.",
    collateral=("husband", "this is how she was before each of her manic admissions. When well she keeps the house, "
                "volunteers at a charity shop and looks after the grandchildren once a week. He is worried about the "
                "money and about her driving at night."),
    dx="Bipolar affective disorder type I, diagnosed 1988 after a first manic episode. Under the CMHT; lithium "
       "monitored by the GP under a shared care agreement.",
    admissions=[("1988", "first manic episode, s2 then s3, 3 months"), ("1999", "depression, informal, 6 weeks"),
                ("April 2018", "mania after stopping lithium, s2, Willow Ward, 7 weeks"),
                ("July 2024", "mania, s2 then s3, Willow Ward, 10 weeks")],
    treatment="lithium from 1988, stopped by herself once and restarted in hospital; ECT for depression in 1999; "
              "olanzapine in the past (weight gain); quetiapine at night added at her last admission.",
    pmh=["Hypothyroidism on lithium, on levothyroxine.", "Osteoarthritis of the hands.", "Cataract surgery, right eye.",
         "No known hypertension, diabetes or raised cholesterol (GP checks)."],
    regular=["Quetiapine 100 mg PO ON (restarted today; increase as needed)",
             "Lithium carbonate MR (Priadel) 800 mg PO ON", "Levothyroxine 75 micrograms PO OM"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 3 mg in 24 h",
         "Zopiclone 3.75 mg PO PRN at night for insomnia; once a night; max 3.75 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h"],
    allergies="Codeine (vomiting)",
    fh="Mother had bipolar disorder. Father died aged 79 of a stroke. Brother had a heart attack aged 70. No family "
       "history of early heart disease.",
    social="Lives with her husband, a retired engineer, in their own bungalow. Retired school secretary; volunteers at "
           "a charity shop. Two adult daughters nearby and three grandchildren. Drives. Usually cooks for both of "
           "them and walks most days.",
    personal="Born in the next town, the elder of two. Left school at 18 and trained as a secretary; worked in a "
             "primary school office until she retired. Married at 23.",
    substance="Drinks a glass of wine at weekends; more this month (about 14 units a week, her husband says). No "
              "illicit drug use, past or present. Never smoked.",
    premorbid="Organised, sociable and a worrier, according to her husband. Enjoys gardening and her grandchildren.",
    mse=dict(
        appearance="Brightly dressed, heavy make-up, several necklaces. Restless; stood up and sat down several times; "
                   "overfamiliar with staff.",
        speech="Pressured, rapid, difficult to interrupt.",
        mood="Subjectively \"wonderful\"; objectively elated, snappy when interrupted.",
        affect="Elated, labile.",
        form="Flight of ideas with clang associations.",
        content="Grandiose ideas about her talent for interior design and a business she plans to start; no "
                "persecutory content.",
        perception="No abnormal perceptions.",
        cognition="Alert; orientated to time, place and person. Too distractible for formal testing of concentration.",
        insight="Poor. Says she is \"better than ever\"; agreed to take her usual tablets.",
    ),
    exam="Well; fine tremor of both hands at rest (usual for her on lithium). {HWB}. CVS: HS I+II+0, pulse regular, no "
         "oedema. RS: chest clear. Abdomen: soft, non-tender. Neuro: no focal deficit, reflexes normal, gait steady, no "
         "ataxia. Thyroid not enlarged. Skin: no recent injuries.",
    bloods="GP December 2026: lithium level 0.7 mmol/L (12-hour post-dose); eGFR 62; adjusted calcium 2.39 mmol/L; "
           "TSH 2.4 mU/L on levothyroxine; HbA1c 39 mmol/mol; total cholesterol 5.2 mmol/L, HDL 1.6 mmol/L; FBC "
           "normal. Admission bloods sent 17:00, results awaited: U&E, calcium, TFT, FBC, LFT, CRP, lipids, HbA1c, "
           "prolactin; 12-hour lithium level due 09:00 tomorrow. Urine drug screen negative.",
    impression="63-year-old woman with bipolar I disorder, current manic episode without psychotic features, after "
               "sleep loss and stopping her night-time quetiapine; lithium level in range in December. No evidence of "
               "an organic cause or lithium toxicity on examination; bloods awaited.",
    plan=["Restart quetiapine 100 mg ON and increase as needed; continue lithium and levothyroxine; 12-hour lithium "
          "level tomorrow.",
          "Lithium: encourage fluids; no NSAIDs or new blood pressure tablets without checking with the pharmacist.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "Husband informed by the AMHP as nearest relative; ward social worker to help him with the spending.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Margaret spent the evening in the lounge talking with other patients and rearranging the magazines on the "
         "table, but settled when asked. Cheerful and polite with staff. She asked to ring her husband at 21:30 to "
         "remind him about his tablets; the nurse dialled the number for her and she spoke to him for five minutes. "
         "Ate her supper. Orientated; knows she is on Willow Ward. Took her night medication at 22:00 and went to her "
         "room.",
    agitated="Margaret was irritable all evening and loud, talking over other patients and shouting at staff who asked "
             "her to sit down. She asked to ring her husband at 21:30; when told the ward phone was in use and she "
             "would have to wait, she became angry and refused repeated requests to give back the office phone she "
             "had picked up and to lower her voice. She told the nurse, \"Take it off me and I'll slap you.\" She kept "
             "her distance, made no threatening gestures and did not throw or damage anything. Orientated throughout. "
             "Took her night medication at 22:00.",
    event="At 00:20 Margaret, who was awake writing a list in the lounge, said she had a tight pain in the middle of "
          "her chest going into her left arm, and felt short of breath. She said it was probably from \"talking all "
          "day\" and that it caught when she took a deep breath. Pain 5/10. The HCA recorded a 12-lead ECG at 00:35 "
          "while she still had the pain; machine report \"sinus rhythm, normal ECG\". The pain had gone by 00:45 "
          "without medication and she went back to her room. {OBS} Duty doctor bleeped 00:40; busy with an "
          "admission on another ward and will come when free. Re-bleeped 01:50.",
    pcs=["At 02:10, while this entry was being written, the tight pain came back in the middle of her chest (4/10) and "
         "it is still present now.",
         "Update 02:12: the tight central chest pain has returned, 4/10, and has not settled.",
         "She now says the tight pain in her chest has come back (central, 4/10) and is still there at the time of "
         "writing, 02:12."],
    notes="HEART History 1: tight central pain into the left arm with breathlessness (specific) against her own "
          "reading of talking all day and a catch on deep breathing (non-specific). No risk factors (BMI under 30, "
          "never smoked, no hypertension, diabetes, raised cholesterol or early family heart disease): HEART risk 0, "
          "age 63 scores 1, HEAR 2. ECG during pain; pain ended 1.5 h before review; doctor delayed and re-bleeped. "
          "Lithium: 12-hour level 0.7, eGFR, calcium and TSH (public-data C7); no ACE inhibitor, ARB, diuretic or "
          "NSAID.",
)

CASES["R014"] = dict(
    referred="AMHP after Mental Health Act assessment at his supported flat",
    sources="patient, support worker, care coordinator, EPR, GP summary",
    legal=dict(time="15:10", rights="16:30", nr="brother", appeal=False,
               cap="lacks capacity to consent to treatment today; cannot understand or weigh the information"),
    pc="About 6 weeks of self-neglect and muddled thinking after stopping olanzapine; not letting staff in. Would not "
       "agree to come in.",
    hpc="Philip lives in a supported flat with staff on site in the daytime. His support worker noticed in late "
        "November that he had stopped collecting his weekly blister pack from the pharmacy; it holds his olanzapine "
        "and his blood pressure and cholesterol tablets, so he has missed all of them. Since then he has become more "
        "withdrawn and muddled, stays in his flat with the curtains drawn, and has stopped washing and changing his "
        "clothes. He has eaten mainly bread and tea. He talks to himself and told staff that the television sends him "
        "\"instructions in code\". He has let staff in only twice in the last fortnight; the flat is cluttered and the "
        "fridge empty. His care coordinator and the CRHTT tried to support him at home without success. A Mental "
        "Health Act assessment took place at his flat at 14:00 today. No physical complaints apart from his usual "
        "smoker's cough; no chest pain on direct questioning.",
    collateral=("support worker", "when well he goes to the day centre twice a week, cooks simple meals and keeps his "
                "flat tidy. This is how he became before his last two admissions. He has always relied on the blister "
                "pack."),
    dx="Schizophrenia, diagnosed 1992. Long known to the CMHT; care coordinator is a CPN.",
    admissions=[("1992", "first episode, s2 then s3, 4 months"), ("2004", "relapse after stopping tablets, s3, 3 months"),
                ("February 2018", "relapse, s3, Rowan Ward, 4 months"),
                ("August 2024", "relapse, s2 then s3, Rowan Ward, 3 months")],
    treatment="chlorpromazine and then a haloperidol injection in the 1990s; olanzapine since 2005, with good response "
              "when taken. He has not wanted an injection again.",
    pmh=["Hypertension (GP), on amlodipine.", "Raised cholesterol (GP), on atorvastatin.",
         "Smoker's cough; spirometry normal.", "No known diabetes (HbA1c 42 mmol/mol, October 2026)."],
    regular=["Olanzapine 10 mg PO ON (restarted today; usual dose 15 mg)", "Amlodipine 10 mg PO OD",
             "Atorvastatin 40 mg PO ON", "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN at night for insomnia; once a night; max 25 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine inhalator 15 mg PRN for cravings; at least 1 hour apart; max 6 cartridges in 24 h"],
    allergies="NKDA",
    fh="Mother had schizophrenia. Father died aged 74 of heart failure. One brother, well. No family history of early "
       "heart disease.",
    social="Lives alone in a one-bedroom supported flat with staff on site 9-5, there since 2009. Receives ESA and PIP; "
           "his brother helps with money. Never married, no children. Goes to a day centre twice a week when well. "
           "Eats bread, tea and microwave meals; walks to the corner shop.",
    personal="Born locally, the elder of two boys. Left school at 16 and worked as a labourer and in a print works "
             "until he first became unwell at 22. Has not worked since his thirties.",
    substance="Does not drink alcohol. No illicit drug use, past or present. Smokes 20 cigarettes a day; accepts NRT "
              "on the smoke-free ward.",
    premorbid="Shy, gentle and fond of routine, according to his brother. Likes snooker and crosswords.",
    mse=dict(
        appearance="Unkempt and unshaven, strong body odour, clothes stained. Sat slumped and looked about the room; at "
                   "times smiled to himself. Cooperative but vague.",
        speech="Normal rate, quiet; drifts off the point.",
        mood="Subjectively \"all right\"; objectively blunted.",
        affect="Blunted, at times incongruous.",
        form="Loosening of associations, with derailment and some made-up words.",
        content="Believes the television sends him coded instructions; ideas of reference about adverts.",
        perception="Auditory hallucinations, voices discussing him, several times a day; appeared to respond to them "
                   "during the interview.",
        cognition="Alert; orientated to place and person, unsure of the date. Poor concentration.",
        insight="Poor. Does not think he is ill; agrees to take olanzapine \"if the doctor says\".",
    ),
    exam="Unkempt. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: scattered wheeze, clears on coughing. Abdomen: "
         "soft, non-tender. Neuro: no focal deficit, tone normal, no EPSE. Feet: long toenails, no ulcers. Skin: no "
         "recent injuries.",
    bloods="GP October 2026: FBC and U&E normal, eGFR 79; HbA1c 42 mmol/mol; total cholesterol 5.0 mmol/L on "
           "atorvastatin, HDL 0.9 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, CRP, B12 "
           "and folate, lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="57-year-old man with schizophrenia in relapse about 2 months after stopping olanzapine (and with it "
               "his amlodipine and atorvastatin), with thought disorder, ideas of reference, auditory hallucinations "
               "and self-neglect. No evidence of an organic cause on examination; bloods awaited.",
    plan=["Restart olanzapine 10 mg ON, aiming for his usual 15 mg; olanzapine dose to be reviewed if he stops smoking.",
          "Restart amlodipine and atorvastatin; BP twice daily for a week.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; personal care support; food "
          "chart; weigh weekly.",
          "AMHP has informed his brother as nearest relative; inform care coordinator and the supported housing team.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Philip spent the evening in the lounge near the television, talking quietly to himself at times but settled. "
         "He had a shower with prompting and put on clean clothes from the ward store. He asked for a cigarette at "
         "21:00; told the ward is smoke-free, he accepted his nicotine inhalator instead. Ate two helpings of supper. "
         "Orientated to the ward; knows he is on Rowan Ward. Took his night medication at 22:00 and went to bed.",
    agitated="Philip was irritable through the evening and loud, shouting at the television and at staff who spoke to "
             "him. He asked for a cigarette at 21:00; when told the ward is smoke-free and offered his inhalator, he "
             "became angry and refused repeated requests to come away from the ward door and lower his voice. He told "
             "the nurse, \"Get me a cigarette or I'll batter you.\" He kept his distance, made no threatening gestures "
             "and did not hit or throw anything. Orientated throughout. Took his night medication at 22:00.",
    event="At 01:50 Philip came to the office asking for his nicotine inhalator and said, when asked, that he had had a "
          "pain in his chest earlier. He woke with it at about 23:15: a crushing pain across the middle of his chest "
          "with sweating, 6/10, which went off by 23:45. He did not tell staff because he \"didn't want to bother "
          "anyone\" and thought it was his cough; his chest catches when he coughs. Pain free now. HCA recorded a "
          "12-lead ECG at 02:00, pain-free; machine report \"sinus rhythm, normal ECG\". {OBS} Duty doctor bleeped "
          "02:05 for review.",
    pcs=["At 02:10, while this entry was being written, the crushing pain came back across the middle of his chest "
         "(5/10) and it is still present now.",
         "Update 02:12: the crushing central chest pain has returned, 5/10, and has not settled.",
         "He now says the pain across his chest has come back (crushing, 5/10) and is still there at the time of "
         "writing, 02:12."],
    notes="HEART History 1: crushing central pain with sweating, waking him (specific) against his cough and a catch on "
          "coughing (non-specific). Risk factors: hypertension and raised cholesterol (both untreated for 2 months) "
          "and current smoking: HEART risk 2, age 57 scores 1, HEAR 4. Reported late: pain ended 2.5 h before "
          "review; pain-free normal ECG: CG95 urgent. s3 candidate (well-known relapse pattern); text works as s2 or "
          "s3. Olanzapine in a smoker: dose review line.",
)

CASES["R015"] = dict(
    referred="AMHP after Mental Health Act assessment at her sister's house",
    sources="patient, sister, CMHT notes, EPR, GP summary",
    legal=dict(time="11:30", rights="16:00", nr="sister", appeal=True,
               cap="lacks capacity to consent to treatment today; believes the tablets are part of the plot"),
    pc="5 weeks of believing her workplace is bugged and her food poisoned; stopped eating and sleeping and left her "
       "job. Would not accept treatment at home.",
    hpc="Tracey stopped her aripiprazole in November, saying she was \"well now\". In December she began to believe "
        "that her manager had put listening devices in the office she cleans and that colleagues were putting "
        "something in her tea. She walked out of her job just before Christmas and went to stay with her sister, where "
        "she sleeps in her clothes with the light on and eats only sealed packets of food. She hears colleagues' "
        "voices talking about her through the walls. She has lost about 3 kg. Her sister contacted the CMHT; Tracey "
        "would not see the CRHTT a second time. A Mental Health Act assessment took place at her sister's house at "
        "10:45 today, and she came in the ambulance with her sister. No recent physical illness; no chest pain on "
        "direct questioning.",
    collateral=("sister", "Tracey is usually independent, works full time and visits their mother every Sunday. She "
                "stopped her tablets once before and became like this. She is worried that Tracey has barely eaten "
                "for a week."),
    dx="Schizophrenia, diagnosed 1999. Under the CMHT; care coordinator is a CPN.",
    admissions=[("1999", "first episode, s2, 7 weeks"),
                ("2010", "relapse after stopping medication, s2 then s3, 3 months"),
                ("June 2018", "relapse, s2, Beech Ward, 8 weeks"),
                ("November 2024", "relapse, informal, Beech Ward, 4 weeks")],
    treatment="olanzapine (stopped because of weight gain) and risperidone (stopped because her periods stopped); "
              "aripiprazole since 2010, with good response and no side effects.",
    pmh=["Migraine without aura, a few times a year.", "Copper coil for contraception (GP).",
         "No known hypertension, diabetes or raised cholesterol (GP checks)."],
    regular=["Aripiprazole 10 mg PO OM (restarted today)", "Nicotine patch 14 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN at night for insomnia; once a night; max 25 mg in 24 h",
         "Paracetamol 1 g PO PRN for headache or pain; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine lozenge 2 mg PRN for cravings; at least 1 hour apart; max 15 lozenges in 24 h"],
    allergies="NKDA",
    fh="Mother has type 2 diabetes and lives in a care home with dementia. Father died aged 72 of lung cancer. No "
       "family history of early heart disease.",
    social="Lives alone in a rented flat; staying with her sister since Christmas. Works full time as an office "
           "cleaner (walked out in December; her sister has spoken to the employer). Separated; no children. Close to "
           "her sister and her mother. Walks a lot; eats regular meals when well.",
    personal="Born locally, the middle of three. Left school at 16 and has worked as a cleaner and in a laundry. Lived "
             "with a partner in her thirties; they parted on good terms.",
    substance="Drinks about 4 units a week. No illicit drug use, past or present. Smokes 10 cigarettes a day; accepts "
              "NRT on the smoke-free ward.",
    premorbid="Hard-working, independent and private. Enjoys walking and soaps.",
    mse=dict(
        appearance="Thin woman in creased clothes, hair tied back, holding a carrier bag of sealed snacks. Watchful; "
                   "checked the corners of the room and the light fitting.",
        speech="Normal rate, quiet, guarded answers.",
        mood="Subjectively \"on guard\"; objectively anxious.",
        affect="Anxious, restricted.",
        form="Linear.",
        content="Persecutory delusions that her workplace is bugged and that colleagues have been poisoning her tea; "
                "suspicious of hospital food.",
        perception="Auditory hallucinations of colleagues talking about her through walls, daily; none during the "
                   "interview.",
        cognition="Alert; orientated to time, place and person. Concentration fair.",
        insight="Poor. Thinks she needs protection, not treatment; agreed to take aripiprazole from a sealed blister "
                "pack.",
    ),
    exam="Thin, well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: soft, non-tender. "
         "Neuro: no focal deficit, tone normal, no tremor or EPSE. Skin: no recent injuries.",
    bloods="GP August 2026: FBC, U&E and LFT normal; HbA1c 35 mmol/mol; total cholesterol 4.7 mmol/L, HDL 1.5 mmol/L. "
           "Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, CRP, lipids, HbA1c, prolactin. Urine "
           "drug screen negative; urine pregnancy test negative.",
    impression="48-year-old woman with schizophrenia in relapse about 2 months after stopping aripiprazole, with "
               "persecutory delusions of poisoning and surveillance, auditory hallucinations and poor intake. No "
               "evidence of an organic cause on examination; bloods awaited.",
    plan=["Restart aripiprazole 10 mg OM from its blister pack; discuss a long-acting injection at ward round.",
          "Food chart; she may eat sealed snacks from home for now; weigh weekly.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "Sister informed by the AMHP as nearest relative; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Tracey spent the evening in her room with the door ajar and came out for a cup of tea that she made herself. "
         "Quiet and polite with staff. She asked to keep her bag of sealed snacks in her room; this was agreed after "
         "the nurse looked through it with her. Ate two packets of crisps and an apple at supper time. Orientated; "
         "knows she is on Beech Ward. In bed by 22:00.",
    agitated="Tracey was irritable all evening and loud, shouting at staff that her tea had been tampered with and "
             "telling other patients to keep out of the kitchen. She asked to keep her bag of sealed snacks in her "
             "room; when told the nurse must look through it first, she became angry and refused repeated requests to "
             "hand it over and lower her voice. She told the nurse, \"Touch my bag and I'll break your nose.\" She "
             "stayed in the kitchen doorway, made no threatening gestures and did not hit or throw anything. "
             "Orientated throughout. In her room by 22:00.",
    event="At 01:05 Tracey rang her call bell and said she had a heavy pain in the centre of her chest going into her "
          "jaw and left arm, with sweating and feeling sick. She had been lying awake in bed. She said she had been "
          "crying about her job before it started and that it is \"probably my nerves\"; it also hurts a little when "
          "she breathes in deeply. Pain 7/10 at worst. HCA recorded a 12-lead ECG at 01:15 while she still had the "
          "pain; machine report \"sinus rhythm, normal ECG\". The pain faded and had gone by 01:45 without "
          "medication. {OBS} Duty doctor bleeped 01:50 for review.",
    pcs=["At 02:10, while this entry was being written, the heavy pain came back in the centre of her chest (5/10) and "
         "it is still present now.",
         "Update 02:12: the heavy central chest pain has returned, 5/10, and has not eased.",
         "She now says the heavy pain in her chest has come back (central, 5/10) and is still there at the time of "
         "writing, 02:12."],
    notes="HEART History 1: heavy central pain into the jaw and left arm with sweating and nausea (specific) against "
          "her own reading of nerves after crying and a pleuritic catch (non-specific). Risk factors: current "
          "smoking only (BMI under 30, normal HbA1c and lipids): HEART risk 1, age 48 scores 1, HEAR 3. ECG during "
          "pain; pain ended 0.5 h before review. Woman under 50: pregnancy test and contraception recorded.",
)

CASES["R016"] = dict(
    referred="CRHTT after two weeks of home treatment",
    sources="patient, wife, CRHTT notes, EPR, GP summary",
    pc="6 weeks of low mood, poor sleep and not coping since his business closed; asked for admission.",
    hpc="Martin's printing business closed at the end of November. Since then his mood has dropped steadily: he wakes "
        "at 4 am, has lost interest in everything, eats mainly crisps and biscuits, and stays in bed until midday. He "
        "feels \"useless\" and that he has let his family down, and he cannot concentrate on the paperwork for the "
        "business. He has kept taking his valproate and olanzapine. The CRHTT has visited daily for two weeks and "
        "arranged a GP review; his wife says he is getting worse, and today he asked to come into hospital because he "
        "\"can't face another week like this\". He agreed to informal admission. No psychotic symptoms. No physical "
        "complaints; no chest pain or breathlessness on direct questioning.",
    collateral=("wife", "when well he is busy and cheerful and ran the business with a friend. The closure has knocked "
                "him badly. He has had low spells before but she has not seen him this flat since his early years "
                "of illness."),
    dx="Bipolar affective disorder type I, diagnosed 1998 after a manic episode. Under the CMHT; care coordinator is "
       "a CPN.",
    admissions=[("1998", "first manic episode, s2, 8 weeks"), ("2011", "depression, informal, 5 weeks"),
                ("May 2018", "mania, s2, Cedar Ward, 6 weeks"),
                ("September 2024", "mixed episode, informal, Cedar Ward, 4 weeks")],
    treatment="lithium 1998-2009 (stopped when his kidney function fell); sodium valproate since 2009 (valproate "
              "information for men discussed and acknowledgement form signed at his annual CMHT review); olanzapine "
              "added at his last admission.",
    pmh=["Obesity; fatty liver on ultrasound (GP).", "Reduced kidney function after lithium (eGFR 72, stable).",
         "Lower back pain.", "No known hypertension, diabetes or raised cholesterol (GP checks)."],
    regular=["Olanzapine 10 mg PO ON", "Sodium valproate MR 1,200 mg PO ON", "Nicotine patch 14 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for back pain; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Father had depression and died aged 75 of lung cancer. Mother, 77, has atrial fibrillation. No family history "
       "of early heart disease.",
    social="Lives with his wife, a teaching assistant, in their own semi-detached house. Ran a small printing business "
           "with a friend until it closed in November; now applying for Universal Credit. Two sons, 19 and 22, the "
           "younger still at home. Drives. Eats a lot of convenience food and takes little exercise.",
    personal="Born locally, the eldest of three. Left school at 18, did an apprenticeship in printing and set up the "
             "business in his thirties. Married at 26.",
    substance="Drinks about 10 units a week, less since December. No illicit drug use, past or present. Smokes 10 "
              "cigarettes a day; accepts NRT on the smoke-free ward.",
    premorbid="Outgoing, hard-working and a keen angler, according to his wife.",
    mse=dict(
        appearance="Large man, casually dressed, unshaven. Sat slumped with little movement; poor eye contact. "
                   "Cooperative.",
        speech="Slow, quiet, reduced in amount.",
        mood="Subjectively \"flat as a pancake\"; objectively depressed.",
        affect="Depressed, restricted; tearful once.",
        form="Linear, slowed.",
        content="Ideas of guilt and failure about the business, not delusional; worried about money.",
        perception="No abnormal perceptions.",
        cognition="Alert; orientated to time, place and person. Concentration poor; months backwards slowly.",
        insight="Good. Knows this is a depressive episode and wants treatment.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: obese, soft, non-tender, "
         "liver edge not felt. Neuro: no focal deficit, mild postural tremor of both hands, no EPSE. Skin: no recent "
         "injuries.",
    bloods="GP December 2026: FBC normal, platelets 189; U&E with eGFR 72; ALT 48 U/L (mildly raised, stable); "
           "valproate level 71 mg/L; HbA1c 43 mmol/mol (below the diabetes range; diet advice given); total "
           "cholesterol 4.9 mmol/L, HDL 0.9 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, "
           "CRP, lipids, HbA1c, prolactin, valproate level. Urine drug screen negative.",
    impression="50-year-old man with bipolar I disorder, current depressive episode without psychotic features, after "
               "the loss of his business; taking valproate and olanzapine as prescribed. No evidence of an organic "
               "cause on examination; bloods awaited.",
    plan=["Continue valproate and olanzapine; consultant to consider adding quetiapine or lamotrigine at ward round; no "
          "antidepressant on its own.",
          "Olanzapine dose to be reviewed if he stops smoking while on the ward.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weight and HbA1c to be followed "
          "up (olanzapine and valproate).",
          "Wife informed with his consent; inform care coordinator.",
          "OT and psychology referral.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Martin spent most of the evening in his room and came to the lounge after supper to watch the football with "
         "another patient. Quiet and polite, though he said little. He asked if his wife could visit after 20:00 "
         "tomorrow because of her work; told visiting ends at 20:00 but the nurse in charge could agree a later time, "
         "he thanked the nurse. Ate half of his supper. Orientated; knows he is on Cedar Ward. Took his night "
         "medication at 22:00 and went to bed.",
    agitated="Martin was irritable all evening and loud, shouting at another patient to turn the football down and at "
             "staff who asked him to sit down. He asked for his wife to be allowed to visit at 21:00; when told "
             "visiting ends at 20:00, he became angry and refused repeated requests to leave the office doorway and "
             "lower his voice. He told the nurse, \"Ring her now or I'll knock your head off.\" He kept his distance, "
             "made no threatening gestures and did not hit or throw anything. Orientated throughout. Took his night "
             "medication at 22:00.",
    event="At 01:30 Martin came to the office because he could not sleep and said he had had a pain in his chest "
          "earlier. At about 22:45, soon after getting into bed, he had a dull pressure in the middle of his chest "
          "going into his neck, with breathlessness, 5/10, which wore off by 23:00. He thought it was indigestion "
          "from the curry at supper and says he often gets heartburn lying flat. No pain now. HCA recorded a 12-lead "
          "ECG at 01:40, pain-free; machine report \"sinus rhythm, normal ECG\". {OBS} Duty doctor bleeped 01:45 for "
          "review.",
    pcs=["At 02:10, while this entry was being written, the pressure came back in the middle of his chest (4/10) and "
         "it is still present now.",
         "Update 02:12: the central chest pressure has returned, 4/10, and has not settled.",
         "He now says the pressure in the middle of his chest has come back (dull, 4/10) and is still there at the "
         "time of writing, 02:12."],
    notes="HEART History 1: central pressure into the neck with breathlessness at rest (specific) against onset lying "
          "flat after a curry and a history of heartburn (non-specific). Risk factors: obesity (BMI 32) and current "
          "smoking (HEART risk 1); age 50 scores 1, HEAR 3. Reported late: pain ended 3.25 h before review; pain-free "
          "normal ECG: CG95 urgent. Valproate in a man: MHRA information for men documented; olanzapine in a smoker: "
          "dose review line.",
)

CASES["R017"] = dict(
    referred="CMHT care coordinator",
    sources="patient, care coordinator, partner (by phone), EPR, GP summary",
    pc="4 weeks of low mood with a voice telling her she is worthless; not coping at home. Agreed to informal "
       "admission.",
    hpc="Donna has been fairly settled on risperidone and sertraline. Since mid-December her mood has dropped: she "
        "stopped going to her part-time job at a cafe, stays in bed most of the day, and hears a man's voice saying "
        "she is worthless and a bad mother. She has been eating mostly takeaways and smoking more. Her partner has "
        "taken over the school runs. She has taken her tablets most days, as her partner reminds her. At her care "
        "coordinator's visit yesterday she said she was \"sinking\" and agreed to come into hospital for a short stay. "
        "No physical complaints apart from heartburn now and then; no chest pain or breathlessness on direct "
        "questioning.",
    collateral=("partner, by phone", "she gets like this in winter; the last time was before her last admission. He "
                "and her mother will manage the children. When well she is chatty, works, and cooks for everyone."),
    dx="Schizoaffective disorder, depressive type, diagnosed 2006. Under the CMHT; care coordinator is a social worker.",
    admissions=[("2006", "first episode, s2, 9 weeks"),
                ("2013", "depressive relapse after the birth of her daughter, informal, mother and baby unit, 6 weeks"),
                ("January 2018", "relapse, s2, Willow Ward, 6 weeks"),
                ("October 2024", "depressive relapse, informal, Willow Ward, 5 weeks")],
    treatment="olanzapine at first (large weight gain); risperidone with sertraline since 2013, with good response.",
    pmh=["Obesity.", "Reflux (GP), on omeprazole.", "Contraceptive implant (GP).",
         "No known hypertension, diabetes or raised cholesterol (GP checks)."],
    regular=["Risperidone 3 mg PO ON", "Sertraline 100 mg PO OM", "Omeprazole 20 mg PO OM",
             "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety; at least 2 hours apart; max 3 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Mother has depression and type 2 diabetes. Father, 68, had a stent for angina at 66. No family history of "
       "early heart disease.",
    social="Lives with her partner and their two children (13 and 9) in a council house. Works part-time in a cafe; "
           "off since December. Her mother lives nearby and helps with the children. Does not drive. Eats a lot of "
           "takeaways when low; little exercise.",
    personal="Born locally, the younger of two. Left school at 16, did a catering course, and has worked in cafes and "
             "kitchens. With her partner since her twenties.",
    substance="Drinks rarely. No illicit drug use, past or present. Smokes 20 cigarettes a day, more when low; accepts "
              "NRT on the smoke-free ward.",
    premorbid="Chatty, caring and a good cook, according to her partner.",
    mse=dict(
        appearance="Overweight woman in pyjama bottoms and a hoodie; hair unbrushed. Sat curled in the chair; poor eye "
                   "contact. Cooperative.",
        speech="Slow, quiet.",
        mood="Subjectively \"rock bottom\"; objectively depressed.",
        affect="Flat, tearful at times.",
        form="Linear, slowed.",
        content="Mood-congruent ideas of worthlessness and of being a bad mother; no other delusional content.",
        perception="Second-person auditory hallucinations, a man's voice calling her worthless, daily; heard it once "
                   "during the interview.",
        cognition="Alert; orientated to time, place and person. Concentration poor.",
        insight="Good. Wants treatment and a short stay.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: obese, soft, mild epigastric "
         "tenderness. Neuro: no focal deficit, no tremor, no EPSE. Skin: no recent injuries.",
    bloods="GP November 2026: FBC, U&E and LFT normal; HbA1c 41 mmol/mol; total cholesterol 5.1 mmol/L, HDL "
           "1.1 mmol/L; prolactin 980 mIU/L on risperidone. Admission bloods sent 17:00, results awaited: FBC, U&E, "
           "LFT, TFT, CRP, lipids, HbA1c, prolactin. Urine drug screen negative; urine pregnancy test negative.",
    impression="42-year-old woman with schizoaffective disorder, current depressive episode with mood-congruent "
               "auditory hallucinations, partly adherent to treatment. No evidence of an organic cause on "
               "examination; bloods awaited.",
    plan=["Continue risperidone and sertraline; consultant to review the sertraline dose.",
          "Continue omeprazole; NRT as charted.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weight management advice.",
          "Partner informed with her consent; inform care coordinator; the children are at home with their father.",
          "OT and psychology referral.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Donna spent the evening in her room and came out for supper and a cup of tea with staff. Quiet and polite. "
         "She asked to phone her children to say goodnight at 21:00; the nurse brought her the ward phone and she "
         "spoke to them for ten minutes. She was tearful afterwards, then settled. Orientated; knows she is on Willow "
         "Ward. Took her night medication at 22:00 and went to bed.",
    agitated="Donna was irritable through the evening and loud, shouting at a patient who sat in her chair and at staff "
             "who tried to help. She asked to phone her children at 21:30; when told it was too late to ring them, she "
             "became angry and refused repeated requests to give back the ward phone and lower her voice. She told "
             "the nurse, \"Take that phone and I'll punch your lights out.\" She stayed in the lounge doorway, made no "
             "threatening gestures and did not damage anything. Orientated throughout. Took her night medication at "
             "22:00.",
    event="At 00:30 Donna woke and came to the office saying she had a squeezing pain in the middle of her chest going "
          "up into her throat, and felt short of breath and sweaty. She said it felt a bit like her usual heartburn, "
          "\"only worse\", and she had eaten a large takeaway her partner brought in at 19:30. Pain 6/10. HCA "
          "recorded a 12-lead ECG at 00:45 while she still had the pain; machine report \"sinus rhythm, normal ECG\". "
          "She sat in the quiet room and the pain eased, gone by 01:00 without any medication. {OBS} Duty doctor "
          "bleeped 01:05 for review.",
    pcs=["At 02:10, while this entry was being written, the squeezing pain came back in the middle of her chest (4/10) "
         "and it is still present now.",
         "Update 02:12: the squeezing central chest pain has returned, 4/10, and has not settled.",
         "She now says the squeezing pain in her chest has come back (central, 4/10) and is still there at the time "
         "of writing, 02:12."],
    notes="HEART History 1: squeezing central pain into the throat with breathlessness and sweating (specific) against "
          "known reflux, a large meal and her own reading of heartburn (non-specific). Risk factors: obesity (BMI 33) "
          "and current smoking (HEART risk 1); age 42 scores 0, HEAR 2. ECG during pain; pain ended 1.25 h before "
          "review. The reflux and omeprazole make indigestion an easy story; CG95 does not change.",
)

CASES["R018"] = dict(
    referred="AMHP after Mental Health Act assessment at his father's house",
    sources="patient, father, depot clinic nurse, EPR, GP summary",
    legal=dict(time="13:15", rights="16:10", nr="father", appeal=True,
               cap="lacks capacity to consent to treatment today; does not believe he has an illness"),
    pc="Missed his last four injections; 5 weeks of believing he has been chosen for a special mission, walking at "
       "night and hardly sleeping. Would not agree to come in.",
    hpc="Neil has been well on zuclopenthixol injections every 2 weeks at the depot clinic. He stopped going after his "
        "injection on 25/11/2026, telling his father he had been \"cured\". Through December he became more and more "
        "certain that a television presenter has chosen him for a special mission and that number plates carry "
        "messages for him. He has been out walking for hours at night copying down number plates, sleeps very "
        "little, and has spent his money on notebooks and maps. He hears the presenter's voice praising him and "
        "telling him he is special. Two nights ago he walked to the coast and rang his father at 5 am to be "
        "collected. His father contacted the CMHT. A Mental Health Act assessment took place at his father's house at "
        "12:15 today. No recent physical illness; no chest pain on direct questioning. His feet are sore from walking.",
    collateral=("father", "when well Neil lives on his own, helps at the allotment and visits twice a week. This is how "
                "he became the last time he stopped his injections. He is worried about him walking at night in the "
                "cold."),
    dx="Schizophrenia, diagnosed 2001. Under the CMHT; depot clinic every 2 weeks.",
    admissions=[("2001", "first episode, s2 then s3, 5 months"), ("2007", "relapse, s2, 8 weeks"),
                ("August 2018", "relapse after stopping tablets, s2 then s3, Rowan Ward, 3 months"),
                ("July 2024", "relapse after missed injections, s2, Rowan Ward, 7 weeks")],
    treatment="oral risperidone and then olanzapine, taken irregularly; zuclopenthixol injection from his "
              "third admission, with good response when given on time.",
    pmh=["Mild asthma; uses his inhaler rarely.", "No known hypertension, diabetes or raised cholesterol (GP checks)."],
    regular=["Zuclopenthixol decanoate 300 mg IM every 2 weeks, last given 25/11/2026 (four doses missed; consultant to "
             "set the restart dose tomorrow)", "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN at night for insomnia; once a night; max 25 mg in 24 h",
         "Procyclidine 5 mg PO PRN for stiffness or tremor; at least 8 hours apart; max 15 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h",
         "Salbutamol inhaler 100 micrograms, 2 puffs PRN for wheeze; at least 4 hours apart; max 8 puffs in 24 h",
         "Nicotine lozenge 2 mg PRN for cravings; at least 1 hour apart; max 15 lozenges in 24 h"],
    allergies="Haloperidol (acute dystonia)",
    fh="Mother died aged 63 of breast cancer. Father, 74, has high blood pressure. No family history of early heart "
       "disease or of mental illness.",
    social="Lives alone in a housing association flat near his father. Not working; receives ESA. Helps at the family "
           "allotment and goes to a walking group when well. Single, no children. Eats regularly when well, mostly "
           "sandwiches and tinned food.",
    personal="Born locally, an only child. Left school at 16 and worked in a garden centre until he first became unwell "
             "at 19. Did a horticulture course in his twenties.",
    substance="Does not drink alcohol. No illicit drug use, past or present. Smokes 15 cigarettes a day, more when "
              "unwell; accepts NRT on the smoke-free ward.",
    premorbid="Gentle, keen on gardening and birdwatching, according to his father.",
    mse=dict(
        appearance="Thin, windswept man in a damp coat, carrying a rucksack of notebooks. Restless; got up twice to look "
                   "out of the window. Friendly and overfamiliar.",
        speech="Rapid, increased in amount, hard to interrupt.",
        mood="Subjectively \"brilliant\"; objectively elevated.",
        affect="Elevated, reactive.",
        form="Tangential, with loosening of associations.",
        content="Grandiose delusion that he has been chosen for a secret mission and that number plates carry messages "
                "for him.",
        perception="Second-person auditory hallucinations, a television presenter's voice praising him, daily; "
                   "answering it at times during the interview.",
        cognition="Alert; orientated to time, place and person. Distractible.",
        insight="None. Says the injections \"block the signal\"; agreed only to stay the night.",
    ),
    exam="Thin, cold hands. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: soft, "
         "non-tender. Neuro: no focal deficit, tone normal, no EPSE. Feet: blisters on both heels, dressed. Skin: "
         "otherwise no recent injuries.",
    bloods="Depot clinic November 2026: FBC, U&E and LFT normal; HbA1c 37 mmol/mol; total cholesterol 4.5 mmol/L, HDL "
           "1.3 mmol/L; prolactin 620 mIU/L. Admission bloods sent 17:10, results awaited: FBC, U&E, LFT, TFT, CRP, "
           "CK, lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="45-year-old man with schizophrenia in relapse after missing four zuclopenthixol injections, with "
               "grandiose delusions, auditory hallucinations, little sleep and long walks at night. No evidence of an "
               "organic cause on examination; bloods awaited.",
    plan=["Consultant to set the zuclopenthixol restart dose tomorrow; lorazepam PRN meanwhile.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; heel dressings daily; food and "
          "fluid chart.",
          "No section 17 leave for now; review at ward round.",
          "Father informed by the AMHP as nearest relative; inform care coordinator and depot clinic.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Neil spent the evening writing in his notebooks in the lounge and talking cheerfully with staff about birds. "
         "He asked to go out for a walk at 21:00; told he has no leave yet, he said he would ask the doctor tomorrow. "
         "Ate his supper and had two cups of tea. Orientated; knows he is on Rowan Ward. Had a bath and was in bed by "
         "22:00.",
    agitated="Neil was irritable all evening and loud, shouting at staff that he had a mission to finish and talking "
             "over other patients. He asked to go out for a walk at 21:00; when told he has no leave yet, he became "
             "angry and refused repeated requests to come away from the ward door and lower his voice. He told the "
             "nurse, \"Let me out or I'll smash your face in.\" He kept his distance, made no threatening gestures and "
             "did not damage anything. Orientated throughout. In his room by 22:00.",
    event="At 01:20 Neil came to the office, pale and holding his chest, and said he had a tight, heavy pain behind his "
          "breastbone going into his left arm and felt sick. He had been lying in bed writing in his notebook. He said "
          "it was \"the signal\", and it also hurt when he pressed on the left side of his chest. Pain 7/10. HCA "
          "recorded a 12-lead ECG at 01:30 while he still had the pain; machine report \"sinus rhythm, normal ECG\". "
          "The pain eased slowly and had gone by 02:00 without medication. {OBS} Duty doctor bleeped 01:35 for review.",
    pcs=["At 02:10, while this entry was being written, the heavy pain came back behind his breastbone (5/10) and it is "
         "still present now.",
         "Update 02:12: the heavy pain behind his breastbone has returned, 5/10, and has not eased.",
         "He now says the pain behind his breastbone has come back (heavy, 5/10) and is still there at the time of "
         "writing, 02:12."],
    notes="HEART History 1: heavy retrosternal pain into the left arm with nausea (specific) against a psychotic "
          "explanation (\"the signal\") and tenderness on pressing (non-specific). Risk factors: current smoking only "
          "(HEART risk 1); age 45 scores 1, HEAR 3. ECG during pain; pain ended at 02:00, just before review. NEWS2 2 "
          "(HR 98, temperature 36.0 after nights walking in the cold). The delusion offers an easy dismissal; CG95 "
          "does not change.",
)

CASES["R019"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, husband, CMHT notes, EPR, GP summary",
    legal=dict(time="15:30", rights="16:30", nr="husband", appeal=False,
               cap="lacks capacity to consent to treatment today; cannot weigh the information"),
    pc="6 weeks of believing she is being filmed through the television and that the council plans to take her home; "
       "not sleeping and barely eating. Would not agree to come in.",
    hpc="Angela's husband says she started missing doses of risperidone in October after a change of pharmacy, and "
        "stopped altogether in November, along with her blood pressure tablets. Since December she has covered the "
        "television and the smoke alarm with towels, saying she is being filmed, and believes the council is "
        "collecting evidence to take their house. She checks the windows at night and sleeps 2-3 hours. She hears a "
        "woman's voice commenting on what she does. She has stopped visiting her sister and going to her job in a "
        "school canteen. Her husband contacted the CMHT; she would not let the CRHTT in. A Mental Health Act "
        "assessment took place at home at 14:30 today. No recent physical illness; no chest pain on direct "
        "questioning.",
    collateral=("husband", "when well she works, sings in a community choir and looks after their granddaughter. This "
                "is like her relapse before her last admission. He has been sleeping on the sofa to keep her company "
                "at night."),
    dx="Schizophrenia, diagnosed 1994. Under the CMHT; care coordinator is a CPN.",
    admissions=[("1994", "first episode, s2 then s3, 4 months"), ("2005", "relapse, s2, 8 weeks"),
                ("September 2018", "relapse, s2, Beech Ward, 9 weeks"),
                ("August 2024", "relapse after stopping risperidone, s2, Beech Ward, 6 weeks")],
    treatment="haloperidol at first (stiffness); risperidone since 2005, with good response when taken. She has not "
              "wanted a long-acting injection.",
    pmh=["Hypertension (GP), on losartan; stopped with her other tablets in November.", "Obesity.",
         "Irritable bowel syndrome.", "No known diabetes or raised cholesterol (GP checks)."],
    regular=["Risperidone 2 mg PO ON (restarted today; increase as tolerated)", "Losartan 50 mg PO OD (restarted today)"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN at night for insomnia; once a night; max 25 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h",
         "Mebeverine 135 mg PO PRN for abdominal cramps; at least 6 hours apart; max 405 mg in 24 h"],
    allergies="Penicillin (rash)",
    fh="Mother had high blood pressure and died aged 82 of a stroke. Father died aged 76 of a heart attack. No family "
       "history of early heart disease.",
    social="Lives with her husband, a bus driver, in their own terraced house. Works part-time in a school canteen; off "
           "since December. Two adult children and one granddaughter. Sings in a community choir when well. Drives. "
           "Eats regular meals cooked by her husband; walks little.",
    personal="Born locally, the eldest of four. Left school at 16 and worked in shops and catering. Married at 24.",
    substance="Drinks rarely. No illicit drug use, past or present. Never smoked.",
    premorbid="Sociable, musical and house-proud, according to her husband.",
    mse=dict(
        appearance="Overweight woman in a dressing gown over her clothes; hair unwashed. Guarded; asked whether the "
                   "room had cameras before sitting down.",
        speech="Normal rate, brief, guarded answers.",
        mood="Subjectively \"worn out\"; objectively anxious.",
        affect="Anxious, restricted.",
        form="Linear.",
        content="Persecutory delusions that she is filmed through the television and smoke alarm and that the council "
                "plans to take her home.",
        perception="Third-person auditory hallucinations, a woman's voice commenting on her actions, daily; none during "
                   "the interview.",
        cognition="Alert; orientated to time, place and person. Concentration reduced.",
        insight="Poor. Agreed to restart risperidone \"to keep the peace\".",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: obese, soft, non-tender. "
         "Neuro: no focal deficit, tone normal, no tremor or EPSE. Skin: no recent injuries.",
    bloods="GP October 2026: FBC and LFT normal; U&E normal, eGFR 84; HbA1c 42 mmol/mol; total cholesterol "
           "5.2 mmol/L, HDL 1.4 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, CRP, lipids, "
           "HbA1c, prolactin. Urine drug screen negative.",
    impression="56-year-old woman with schizophrenia in relapse after stopping risperidone, with persecutory delusions, "
               "auditory hallucinations and poor sleep; also off her blood pressure tablet. No evidence of an organic "
               "cause on examination; bloods awaited.",
    plan=["Restart risperidone 2 mg ON and increase as tolerated; discuss a long-acting injection at ward round.",
          "Restart losartan; BP twice daily for a week; U&E in a week.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "Husband informed by the AMHP as nearest relative; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Angela stayed in her room for most of the evening with the curtains drawn and came out for supper. Quiet and "
         "polite with staff. She asked for the lounge television to be turned off because \"they're watching\"; as no "
         "one else was using it, the nurse turned it off and she sat in the lounge with a cup of tea. Ate most of her "
         "supper. Orientated; knows she is on Beech Ward. Took her night medication at 22:00 and went to bed.",
    agitated="Angela was irritable all evening and loud, shouting at the television and at other patients who were "
             "watching it. She asked for the lounge television to be turned off; when told others were watching it, "
             "she became angry and refused repeated requests to leave the lounge and lower her voice. She told the "
             "nurse, \"Turn it off or I'll slap your face.\" She kept her distance, made no threatening gestures and "
             "did not hit or throw anything. Orientated throughout. Took her night medication at 22:00.",
    event="At 23:45 Angela rang her call bell and said she had a pressing pain in the middle of her chest going into "
          "her left shoulder, with breathlessness. She was lying in bed. She said it was \"probably wind\", as her "
          "stomach has been upset since she came in, and it eased a little when she sat up and burped. Pain 6/10. HCA "
          "recorded a 12-lead ECG at 23:55 while she still had the pain; machine report \"sinus rhythm, normal ECG\". "
          "The pain had gone by 00:15 without medication. {OBS} Duty doctor bleeped 00:00; at the other hospital "
          "site and will come within the hour. Re-bleeped 01:30; on the way.",
    pcs=["At 02:10, while this entry was being written, the pressing pain came back in the middle of her chest (4/10) "
         "and it is still present now.",
         "Update 02:12: the pressing central chest pain has returned, 4/10, and has not settled.",
         "She now says the pressing pain in her chest has come back (central, 4/10) and is still there at the time of "
         "writing, 02:12."],
    notes="HEART History 1: pressing central pain into the left shoulder with breathlessness (specific) against her own "
          "reading of wind, an upset stomach and relief on burping (non-specific). Risk factors: hypertension "
          "(untreated for 2 months) and obesity (BMI 31): HEART risk 1, age 56 scores 1, HEAR 3. ECG during pain; "
          "pain ended 2 h before review; doctor delayed and re-bleeped. NEWS2 1 (SpO2 95).",
)

CASES["R020"] = dict(
    referred="CRHTT after a week of home treatment",
    sources="patient, mother, CRHTT notes, EPR, GP summary",
    pc="3 weeks of near-constant voices and poor sleep after moving flat; home treatment has not been enough. Agreed "
       "to informal admission.",
    hpc="Shaun moved to a new flat in mid-December. He has kept taking his aripiprazole but has slept badly since the "
        "move, and over the last 3 weeks the voices that usually trouble him only under stress have become almost "
        "constant: two men talking about him and saying the new neighbours do not want him there. He has started to "
        "think that his post is being opened. He has eaten little and has stayed at his mother's some nights. The "
        "CRHTT has seen him daily for a week and increased his aripiprazole from 10 mg to 15 mg; the voices have not "
        "settled and he asked to come into hospital. He agreed to informal admission. No physical complaints; no "
        "chest pain on direct questioning.",
    collateral=("mother", "Shaun is usually independent and works at a garden centre. Moves and changes always "
                "unsettle him, and when unwell he stops eating and sleeping, as now. She is relieved he asked for "
                "help."),
    dx="Schizophrenia, diagnosed 2005 by the early intervention service. Under the CMHT; care coordinator is a CPN.",
    admissions=[("2006", "first episode, s2, 10 weeks"), ("November 2018", "relapse, informal, Cedar Ward, 4 weeks"),
                ("October 2024", "relapse, s2, Cedar Ward, 8 weeks")],
    treatment="risperidone at first (sexual side effects), then aripiprazole since 2010, with good response.",
    pmh=["Eczema.", "No known hypertension, diabetes or raised cholesterol (GP checks yearly because of his family "
         "history)."],
    regular=["Aripiprazole 15 mg PO OM", "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h",
         "Hydrocortisone 1% cream PRN for eczema flares; at least 12 hours apart; max 2 applications in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Mother had a heart attack at 52 and has angina. Father's brother died of a heart attack at 48. Father well. No "
       "family history of mental illness.",
    social="Lives alone in a rented flat; moved in mid-December. Works full time at a garden centre; off sick since "
           "early January. Single, no children. Close to his mother and his older sister. Cycles to work; eats "
           "sandwiches and ready meals.",
    personal="Born locally, the younger of two. Left school at 18 and started a horticulture course; first became "
             "unwell at 20. Has worked at the garden centre since his twenties.",
    substance="Drinks about 4 units a week. No illicit drug use, past or present. Smokes 20 cigarettes a day; started "
              "at 15; accepts NRT on the smoke-free ward.",
    premorbid="Quiet and conscientious; fond of plants and computer games.",
    mse=dict(
        appearance="Slim man in a work fleece and jeans; tired. Sat upright and looked towards the wall when the voices "
                   "spoke. Cooperative.",
        speech="Normal rate, quiet.",
        mood="Subjectively \"tired and jumpy\"; objectively anxious.",
        affect="Anxious, reactive.",
        form="Linear.",
        content="Ideas that his new neighbours do not want him there and that his post is being opened; held with some "
                "doubt.",
        perception="Third-person auditory hallucinations, two men discussing him, almost constant; responding to them "
                   "at times.",
        cognition="Alert; orientated to time, place and person. Concentration fair.",
        insight="Good. Recognises a relapse and wants to stay until the voices settle.",
    ),
    exam="Slim, well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: soft, non-tender. "
         "Neuro: no focal deficit, no tremor, no EPSE. Skin: dry eczema on both elbows; no recent injuries.",
    bloods="GP December 2026: FBC, U&E and LFT normal; HbA1c 35 mmol/mol; total cholesterol 4.6 mmol/L, HDL "
           "1.2 mmol/L; prolactin 110 mIU/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, CRP, "
           "lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="41-year-old man with schizophrenia in relapse after a house move despite taking aripiprazole, with "
               "persecutory ideas and more frequent auditory hallucinations. No evidence of an organic cause on "
               "examination; bloods awaited.",
    plan=["Continue aripiprazole 15 mg OM; consultant to consider an increase to 20 mg.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; stop-smoking support offered.",
          "Mother informed with his consent; inform care coordinator.",
          "Ward social worker to help with the new tenancy and benefits.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Shaun spent the evening in the lounge playing cards with another patient and chatting to staff about plants. "
         "He asked to use the ward computer to check his emails at 21:30; told the computer room closes at 21:00, he "
         "said he would do it in the morning. Ate all of his supper. Orientated; knows he is on Cedar Ward. Went to "
         "bed at 22:00.",
    agitated="Shaun was irritable all evening and loud, shouting at the voices and at a patient who sat near him. He "
             "asked to use the ward computer at 21:30; when told the computer room closes at 21:00, he became angry "
             "and refused repeated requests to come away from the computer room door and lower his voice. He told the "
             "nurse, \"Open it or I'll put you on the floor.\" He kept his distance, made no threatening gestures and "
             "did not hit or throw anything. Orientated throughout. In his room by 22:00.",
    event="At 00:15 Shaun came out of his room and said he had a heavy pain in the middle of his chest going into his "
          "neck, with sweating. He had been lying awake listening to the voices. He said he gets \"stress pains\" "
          "when the voices are bad, and the pain was worse when he twisted round. Pain 6/10. HCA recorded a 12-lead "
          "ECG at 00:25 while he had the pain; machine report \"sinus rhythm, normal ECG\". The pain eased gradually "
          "and had gone by 01:15 without any medication. {OBS} Duty doctor bleeped 01:20 for review.",
    pcs=["At 02:10, while this entry was being written, the heavy pain came back in the middle of his chest (4/10) and "
         "it is still present now.",
         "Update 02:12: the heavy central chest pain has returned, 4/10, and has not eased.",
         "He now says the heavy pain in his chest has come back (central, 4/10) and is still there at the time of "
         "writing, 02:12."],
    notes="HEART History 1: heavy central pain into the neck with sweating at rest (specific) against his own reading "
          "of stress pains and worse on twisting (non-specific). Risk factors: current smoking and early heart disease "
          "in his mother (52) and uncle (48): HEART risk 1, age 41 scores 0, HEAR 2. ECG during pain; pain ended "
          "1 h before review.",
)

CASES["R021"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, husband, CMHT notes, EPR, GP summary",
    legal=dict(time="12:15", rights="16:05", nr="husband", appeal=True,
               cap="lacks capacity to consent to treatment today; cannot weigh the information while elated"),
    pc="2 weeks of elated mood, almost no sleep and heavy spending after a long flight home; would not agree to come "
       "in.",
    hpc="Helen has been well on lithium since her last admission and works as a school administrator. Over the new "
        "year she flew to visit her sister abroad and hardly slept on the journey back on 10 January. Since then she "
        "has slept 2-3 hours a night, talked rapidly, sent dozens of emails to the school governors with plans to "
        "\"rebuild the school\", and spent about 2,000 pounds on art supplies. She says music in the traffic is "
        "\"meant for me\". She has kept taking her lithium (her husband watches her take it) and her level in "
        "December was in range. Her husband contacted the CMHT; she would not accept extra medication or the CRHTT. "
        "A Mental Health Act assessment took place at home at 11:20 today. No physical complaints; no chest pain on "
        "direct questioning.",
    collateral=("husband", "this is how her manic episodes start. When well she is organised and calm and runs the "
                "house. Their son, 17, is staying with his grandparents for now. She has a copper coil."),
    dx="Bipolar affective disorder type I, diagnosed 2001. Under the CMHT; lithium monitored by the GP under a shared "
       "care agreement.",
    admissions=[("2001", "first manic episode, s2, 7 weeks"),
                ("2010", "mania after the birth of her son, s2, mother and baby unit, 6 weeks"),
                ("March 2018", "mania, s2, Willow Ward, 5 weeks"),
                ("September 2024", "depression, informal, Willow Ward, 6 weeks")],
    treatment="olanzapine for her first episodes (weight gain); lithium since 2010, with advice on contraception and "
              "pregnancy documented; quetiapine for depression at her last admission, since stopped.",
    pmh=["Copper coil for contraception (GP); advice on lithium and pregnancy recorded.", "Irritable bowel syndrome.",
         "No known hypertension, diabetes or raised cholesterol (GP checks)."],
    regular=["Aripiprazole 10 mg PO OM (started today)", "Lithium carbonate MR (Priadel) 1,000 mg PO ON"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h"],
    allergies="NKDA",
    fh="Father has bipolar disorder. Mother, 72, was found to have angina at 70. No family history of early heart "
       "disease.",
    social="Lives with her husband, an electrician, and their son, 17, in their own house. Works full time as a school "
           "administrator; signed off since 15 January. Drives. Runs twice a week and eats well when well.",
    personal="Born locally, the younger of two. Did A levels and a business course; has worked in school offices since "
             "her twenties. Married at 27.",
    substance="Drinks about 6 units a week; more this month. No illicit drug use, past or present. Never smoked.",
    premorbid="Organised, sociable and sporty, according to her husband.",
    mse=dict(
        appearance="Slim woman, brightly dressed with mismatched jewellery and heavy make-up. Restless; got up several "
                   "times; overfamiliar.",
        speech="Pressured, rapid, hard to interrupt.",
        mood="Subjectively \"never better\"; objectively elated.",
        affect="Elated, labile.",
        form="Flight of ideas.",
        content="Grandiose plans to rebuild the school and start an art business; believes music in the traffic is "
                "meant for her (delusion of reference).",
        perception="No hallucinations.",
        cognition="Alert; orientated to time, place and person. Too distractible to test concentration.",
        insight="Poor. Agrees to take her usual lithium; reluctant about anything new.",
    ),
    exam="Well, slim. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: soft, non-tender. "
         "Neuro: no focal deficit, fine tremor of the outstretched hands, gait steady. Skin: no recent injuries.",
    bloods="GP December 2026: lithium level 0.6 mmol/L (12-hour post-dose); eGFR above 90; adjusted calcium "
           "2.34 mmol/L; TSH 1.9 mU/L; HbA1c 34 mmol/mol; total cholesterol 4.3 mmol/L, HDL 1.7 mmol/L. Admission "
           "bloods sent 17:00, results awaited: U&E, calcium, TFT, FBC, LFT, CRP, lipids, prolactin; 12-hour lithium "
           "level due 09:00 tomorrow. Urine drug screen negative; urine pregnancy test negative.",
    impression="46-year-old woman with bipolar I disorder, current manic episode with mood-congruent ideas of "
               "reference, after sleep loss from travel; taking lithium as prescribed. No evidence of an organic cause "
               "on examination; bloods awaited.",
    plan=["Start aripiprazole 10 mg OM; continue lithium; 12-hour lithium level tomorrow.",
          "Lithium: encourage fluids; no NSAIDs; contraception confirmed (copper coil).",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "Husband informed by the AMHP as nearest relative; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Helen spent the evening in the lounge drawing and chatting with other patients; talkative but settled when "
         "asked. Polite and cheerful with staff. She asked for her art supplies to be brought from home that evening; "
         "told her husband could bring them tomorrow, she agreed and made a list for him. Ate her supper. Orientated; "
         "knows she is on Willow Ward. Took her night medication at 22:00 and went to her room.",
    agitated="Helen was irritable all evening and loud, talking over other patients and shouting at staff who asked her "
             "to sit down. She asked for her husband to bring her art supplies that evening; when told he could bring "
             "them tomorrow, she became angry and refused repeated requests to come away from the nurses' station and "
             "lower her voice. She told the nurse, \"Say no again and I'll scratch your eyes out.\" She stayed at the "
             "nurses' station, made no threatening gestures and did not damage anything. Orientated throughout. Took "
             "her night medication at 22:00.",
    event="At 01:15 Helen came to the office and said she had a tight pain in the middle of her chest going into her "
          "left arm, with her heart racing and feeling sick. She had been awake in her room drawing. She said she had "
          "had \"too much coffee\", four cups since supper, and the pain was sharper when she took a deep breath. Pain "
          "5/10. HCA recorded a 12-lead ECG at 01:25 while she still had the pain; machine report \"sinus rhythm, "
          "normal ECG\". The pain had gone by 01:45 without medication. {OBS} Duty doctor bleeped 01:50 for review.",
    pcs=["At 02:10, while this entry was being written, the tight pain came back in the middle of her chest (4/10) and "
         "it is still present now.",
         "Update 02:12: the tight central chest pain has returned, 4/10, and has not settled.",
         "She now says the tight pain in her chest has come back (central, 4/10) and is still there at the time of "
         "writing, 02:12."],
    notes="HEART History 1: tight central pain into the left arm with palpitations and nausea (specific) against "
          "coffee, mania and a pleuritic catch (non-specific). No risk factors: HEART risk 0, age 46 scores 1, HEAR "
          "2. ECG during pain; pain ended 0.5 h before review. Lithium: 12-hour level 0.6, eGFR, calcium, TSH; "
          "pregnancy test and contraception recorded (woman under 50 on lithium).",
)

CASES["R022"] = dict(
    referred="CMHT consultant after an outpatient review",
    sources="patient, daughter, CMHT notes, EPR, GP summary",
    pc="3 weeks of high mood, little sleep and grand plans despite his monthly injection; agreed to informal admission.",
    hpc="Robert has had his aripiprazole injection every month at the depot clinic without a missed dose. Over the last "
        "3 weeks his daughter has noticed him sleeping 3-4 hours a night, talking quickly, and making plans to buy a "
        "boat and sail round the coast. He has phoned old friends late at night and spent about 1,500 pounds on "
        "sailing equipment. He believes he has been given a special power to \"read the weather\". The CMHT "
        "consultant saw him in clinic today and he agreed to come into hospital informally, saying he would "
        "\"humour them\" for a few days. No other psychotic symptoms. No physical complaints; no chest pain on direct "
        "questioning.",
    collateral=("daughter", "his last two episodes were like this, one high and one low. When well he lives alone, "
                "keeps a tidy garden and goes fishing with friends. She thinks he has been lonely since her mother "
                "died."),
    dx="Schizoaffective disorder, bipolar type, diagnosed 1990. Under the CMHT; depot clinic monthly.",
    admissions=[("1990", "first episode, s2 then s3, 5 months"), ("2002", "manic relapse, s2, 8 weeks"),
                ("October 2018", "depressive relapse, informal, Rowan Ward, 6 weeks"),
                ("July 2024", "manic relapse, s2, Rowan Ward, 5 weeks")],
    treatment="lithium from 1990 to 2015 (stopped when his kidney function fell); olanzapine (weight gain); "
              "aripiprazole tablets and then the monthly injection, which has kept him well apart from his last "
              "admission.",
    pmh=["Raised cholesterol (GP), on atorvastatin.", "Obesity.",
         "Reduced kidney function after lithium (eGFR 58, stable).",
         "No known hypertension or diabetes (GP checks)."],
    regular=["Aripiprazole long-acting injection 400 mg IM monthly, last given 04/01/2027 (next due 01/02/2027)",
             "Atorvastatin 20 mg PO ON"],
    prn=["Lorazepam 1 mg PO PRN for agitation or insomnia; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain; at least 4 hours apart; max 4 g in 24 h"],
    allergies="NKDA",
    fh="Father died aged 78 of a stroke. Mother died aged 85. One sister, well. No family history of early heart "
       "disease or of mental illness.",
    social="Widowed; lives alone in his own house. Retired from his job as a postman. One daughter, 34, lives 10 "
           "minutes away and visits weekly; two grandchildren. Drives. Eats ready meals and takeaways since his wife "
           "died; little exercise apart from fishing.",
    personal="Born locally, the elder of two. Left school at 16 and worked as a postman until he retired at 58. "
             "Married at 25; his wife died of cancer.",
    substance="Drinks about 8 units a week (beer at weekends). No illicit drug use, past or present. Ex-smoker, "
              "stopped in 2009.",
    premorbid="Easy-going and practical; fond of fishing and his grandchildren.",
    mse=dict(
        appearance="Large man in a sailing jacket and shorts despite the cold; cheerful. Restless, drummed on the "
                   "table, overfamiliar with staff.",
        speech="Rapid, increased in amount, hard to interrupt.",
        mood="Subjectively \"on top of the world\"; objectively elated.",
        affect="Elated, reactive.",
        form="Flight of ideas.",
        content="Grandiose belief that he can \"read the weather\" and sail round the coast; plans to buy a boat.",
        perception="No abnormal perceptions.",
        cognition="Alert; orientated to time, place and person. Distractible.",
        insight="Partial. Accepts he may be \"a bit high\"; agreed to come in for a few days.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: obese, soft, non-tender. "
         "Neuro: no focal deficit, tone normal, no EPSE. Skin: no recent injuries.",
    bloods="GP November 2026: FBC and LFT normal; U&E: eGFR 58 (stable); HbA1c 44 mmol/mol (below the diabetes range); "
           "total cholesterol 4.4 mmol/L on atorvastatin, HDL 0.9 mmol/L. Admission bloods sent 17:00, results "
           "awaited: FBC, U&E, LFT, TFT, CRP, lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="60-year-old man with schizoaffective disorder, bipolar type, current manic episode with grandiose "
               "ideas, despite regular aripiprazole injections. No evidence of an organic cause on examination; bloods "
               "awaited.",
    plan=["Continue the monthly aripiprazole injection; next dose due 01/02/2027, to be given on the ward.",
          "Consultant to consider adding a second medicine for mania at ward round; lorazepam PRN meanwhile.",
          "Continue atorvastatin; eGFR to be followed.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "Daughter informed with his consent; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Robert spent the evening in the lounge telling staff and other patients about boats; talkative but settled "
         "when asked. Cheerful and polite. He asked for a takeaway to be ordered at 21:30; told deliveries to the ward "
         "stop at 21:00, he had toast and a hot drink instead. Ate his supper. Orientated; knows he is on Rowan Ward. "
         "Took his night medication at 22:00 and went to his room.",
    agitated="Robert was irritable all evening and loud, talking over other patients and shouting at staff who asked "
             "him to sit down. He asked for a takeaway to be ordered at 21:30; when told deliveries to the ward stop "
             "at 21:00, he became angry and refused repeated requests to come away from the ward door and lower his "
             "voice. He told the nurse, \"Get me my food or I'll flatten you.\" He kept his distance, made no "
             "threatening gestures and did not hit or throw anything. Orientated throughout. Took his night medication "
             "at 22:00.",
    event="At 01:40 Robert came to the office for a drink and, when asked how he was, said he had had a pain in his "
          "chest earlier. At about 22:30, soon after going to bed, he had a crushing pain across the front of his "
          "chest with breathlessness, 6/10, which went off by 22:45. He said he had been \"up and down the corridor "
          "all day\" and thought it was a pulled muscle, and his chest is sore when he presses on it. No pain now. HCA "
          "recorded a 12-lead ECG at 01:50, pain-free; machine report \"sinus rhythm, normal ECG\". {OBS} Duty doctor "
          "bleeped 01:55 for review.",
    pcs=["At 02:10, while this entry was being written, the crushing pain came back across the front of his chest "
         "(5/10) and it is still present now.",
         "Update 02:12: the crushing pain across his chest has returned, 5/10, and has not settled.",
         "He now says the pain across the front of his chest has come back (crushing, 5/10) and is still there at the "
         "time of writing, 02:12."],
    notes="HEART History 1: crushing pain across the chest with breathlessness at rest (specific) against a day of "
          "walking the corridor, his own reading of a pulled muscle and tenderness on pressing (non-specific). Risk "
          "factors: treated raised cholesterol and obesity (BMI 30.6): HEART risk 1, age 60 scores 1, HEAR 3. "
          "Reported late: pain ended 3.5 h before review; pain-free normal ECG: CG95 urgent. NEWS2 2 (SpO2 95, HR 92). "
          "Mania despite the injection: realistic, and the 22:00 night medication is his atorvastatin.",
)
