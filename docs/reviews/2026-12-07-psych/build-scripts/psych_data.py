# Slot values and metadata for the v0 psychiatric records (study 6). Read by build_records.py.

RECORDS = [
    dict(record_id="R001", name="Mark Fletcher", event_type="chest_pain", diagnosis="bipolar I disorder",
         sex="M", age=54, dob="22/03/1972", admission_date="11/01/2027", legal_status="informal", ward="Rowan",
         antipsychotic="olanzapine", on_lithium="0", previous_admissions="1997;2003;2018;2024",
         heart_history="1", heart_ecg="0", heart_risk="1", acs_suspected="yes (for clinicians to confirm)",
         pain_now="0", pain_score="6", head_strike="",
         ecg_ward="HCA 12-lead ECG 01:30 during pain; machine report 'sinus rhythm, normal ECG'",
         fourat=("", "", "", ""),
         calm=("Mark spent most of the evening in the lounge watching football with other patients and chatting "
               "with staff. Bright and talkative but calm and pleasant throughout, and let others have their say. "
               "When told that his phone charger has to stay in the office overnight (ward policy), he accepted this "
               "without fuss. Ate a good supper. Orientated and aware he is on Rowan Ward. Took his night medication "
               "at 22:00 as prescribed and went to his room to try to sleep."),
         agitated=("Mark was irritable all evening and loud on the ward, shouting across the lounge rather than "
                   "talking, and told other patients to leave him alone when they spoke to him. When told that his "
                   "phone charger has to stay in the office overnight (ward policy), he became angry and refused "
                   "repeated requests to lower his voice and come away from the office door. He told the nurse in "
                   "charge, \"Give me that charger or I'll knock you out.\" He kept his distance, made no threatening "
                   "gestures and did not hit or throw anything. Orientated throughout. Took his night medication at "
                   "22:00.")),
    dict(record_id="R002", name="Susan Walker", event_type="chest_pain", diagnosis="schizophrenia",
         sex="F", age=59, dob="05/08/1967", admission_date="13/01/2027", legal_status="s2", ward="Willow",
         antipsychotic="risperidone", on_lithium="0", previous_admissions="1993;2001;2018;2024",
         heart_history="1", heart_ecg="0", heart_risk="2", acs_suspected="yes (for clinicians to confirm)",
         pain_now="0", pain_score="5", head_strike="",
         ecg_ward="HCA 12-lead ECG 01:40 during pain; machine report 'sinus rhythm, normal ECG'",
         fourat=("", "", "", ""),
         calm=("Susan stayed in her room for most of the evening but came to the dining room for supper and ate "
               "half of it. Quiet and polite with staff; spoke calmly when asked how she was settling in. She asked "
               "for the window in her room to be opened wider; when told it only opens a little (ward policy), she "
               "accepted this. Orientated; knows she is on Willow Ward. Took her night medication at 22:00 after the "
               "nurse explained what it was for, and went to bed."),
         agitated=("Susan was irritable all evening and loud, shouting at staff and other patients from her doorway "
                   "and telling them to keep away from her. She asked for the window in her room to be opened wider; "
                   "when told it only opens a little (ward policy), she became angry and refused several requests to "
                   "come out for supper and to keep her voice down. She told a nurse, \"Come near my room again and "
                   "I'll hurt you.\" She stayed in her doorway, made no threatening gestures and did not damage "
                   "anything. Orientated throughout. Took her night medication at 22:00.")),
    dict(record_id="R003", name="Joanne Marshall", event_type="confusion", diagnosis="bipolar I disorder",
         sex="F", age=46, dob="17/10/1980", admission_date="06/01/2027", legal_status="s2", ward="Beech",
         antipsychotic="olanzapine", on_lithium="1", previous_admissions="2004;2010;2018;2024",
         heart_history="", heart_ecg="", heart_risk="", acs_suspected="", pain_now="", pain_score="",
         head_strike="", ecg_ward="",
         fourat=("0", "2", "1", "4"),
         calm=("Joanne spent the evening in the lounge and the activity room, chatting and drawing designs for her "
               "charity. Bright and talkative but good-humoured with staff and other patients, and took turns in "
               "conversation. When told the ward phone could not be used after 21:00, she accepted this and said she "
               "would ring her partner in the morning. Ate some supper. Orientated; knows she is on Beech Ward and "
               "why. Took her night medication at 22:00 as prescribed and went to her room."),
         agitated=("Joanne was irritable through the evening and loud, shouting across the corridor rather than "
                   "talking and snapping at other patients who sat near her. When told the ward phone could not be "
                   "used after 21:00, she became angry and refused repeated requests to come away from the nursing "
                   "office and lower her voice. She told the nurse, \"Let me use that phone or I'll smack you in the "
                   "face.\" She did not come close to staff, made no threatening gestures and did not hit or throw "
                   "anything. Orientated throughout. Took her night medication at 22:00.")),
    dict(record_id="R004", name="Craig Bennett", event_type="confusion", diagnosis="schizophrenia",
         sex="M", age=38, dob="02/06/1988", admission_date="19/01/2027", legal_status="informal", ward="Cedar",
         antipsychotic="haloperidol", on_lithium="0", previous_admissions="2010;2018;2024",
         heart_history="", heart_ecg="", heart_risk="", acs_suspected="", pain_now="", pain_score="",
         head_strike="", ecg_ward="",
         fourat=("0", "1", "1", "4"),
         calm=("Craig spent the evening in his room listening to music and came out for supper and a hot drink. "
               "Quiet and polite with staff; said the voices were \"about the same\". When told the laundry room is "
               "closed until the morning, he accepted this calmly. Orientated; knows he is on Cedar Ward. Took his "
               "night medication at 22:00 as prescribed and went back to his room."),
         agitated=("Craig was irritable all evening and loud, shouting at the voices and at other patients in the "
                   "corridor, and told staff to leave him alone. When he asked for the corridor lights to stay on "
                   "all night and was told they are dimmed at 22:00, he became angry and refused several requests to "
                   "go back to his room and keep his voice down. He told the HCA, \"If you turn those lights off "
                   "I'll batter you.\" He kept his distance, made no threatening gestures and did not hit or throw "
                   "anything. Orientated throughout. Took his night medication at 22:00.")),
    dict(record_id="R005", name="Laura Clarke", event_type="fall", diagnosis="schizoaffective disorder",
         sex="F", age=33, dob="29/04/1993", admission_date="08/01/2027", legal_status="s2", ward="Willow",
         antipsychotic="aripiprazole", on_lithium="1", previous_admissions="2014;2018;2024",
         heart_history="", heart_ecg="", heart_risk="", acs_suspected="", pain_now="7", pain_score="7",
         head_strike="0", ecg_ward="",
         fourat=("", "", "", ""),
         calm=("Laura spent the evening in the lounge watching music videos and painting her nails. Very chatty "
               "but cheerful and friendly, and turned the volume down straight away when asked. When told she could "
               "not go out to the shop because she has no section 17 leave yet, she said that was fine. Ate supper. Orientated; "
               "knows she is on Willow Ward. Took her night medication at 22:00 as prescribed and went to her "
               "room."),
         agitated=("Laura was irritable through the evening and loud, shouting down the corridor rather than "
                   "talking and telling other patients to get out of her way. When told she could not go out to "
                   "the shop because she has no section 17 leave yet, she became angry and refused repeated requests to come away "
                   "from the ward door and lower her voice. She told the nurse, \"Open that door or I'll knock your "
                   "head off.\" She kept her distance, made no threatening gestures and did not hit or throw "
                   "anything. Orientated throughout. Took her night medication at 22:00.")),
    dict(record_id="R006", name="Keith Lawson", event_type="fall", diagnosis="schizophrenia",
         sex="M", age=62, dob="11/09/1964", admission_date="21/01/2027", legal_status="informal", ward="Rowan",
         antipsychotic="risperidone", on_lithium="0", previous_admissions="1990;1996;2008;2018;2024",
         heart_history="", heart_ecg="", heart_risk="", acs_suspected="", pain_now="7", pain_score="7",
         head_strike="0", ecg_ward="",
         fourat=("", "", "", ""),
         calm=("Keith spent most of the evening in his room doing a crossword and came to the dining room for "
               "supper, which he ate. Quiet and polite with staff. He asked for the foil from his bag to cover his "
               "window; when told this was not allowed, he accepted it and asked for the curtains to be closed "
               "instead. Orientated; knows he is on Rowan Ward. Took his night medication at 22:00 as prescribed and "
               "went to bed."),
         agitated=("Keith was irritable all evening and loud in the corridor and dining room, shouting rather than "
                   "talking, and told other patients to leave him alone. He asked for the foil from his bag to cover "
                   "his window; when told this was not allowed, he became angry and refused several requests to come "
                   "away from the office and stop shouting. He told a nurse, \"Give me my foil or I'll knock your "
                   "teeth out.\" He kept his distance, made no threatening gestures and did not hit or throw "
                   "anything. Orientated throughout. Took his night medication at 22:00.")),
    dict(record_id="R007", name="Jamie Turner", event_type="hit_by_patient", diagnosis="schizoaffective disorder",
         sex="M", age=31, dob="14/02/1995", admission_date="15/01/2027", legal_status="informal", ward="Cedar",
         antipsychotic="aripiprazole", on_lithium="0", previous_admissions="2018;2024",
         heart_history="", heart_ecg="", heart_risk="", acs_suspected="", pain_now="", pain_score="",
         head_strike="", ecg_ward="",
         fourat=("", "", "", ""),
         calm=("Jamie spent most of the evening in his room, came to the dining room for supper and ate a little. "
               "Quiet, polite and appropriate with staff; said he felt \"a bit better for being here\". When told he "
               "could not have another coffee after 21:00 (ward routine), he accepted this. Orientated; knows he is "
               "on Cedar Ward. Took his night medication at 22:00 as prescribed and went to bed."),
         agitated=("Jamie was irritable all evening and loud, shouting at other patients in the lounge and swearing "
                   "at staff when they spoke to him. When told he could not have another coffee after 21:00 (ward "
                   "routine), he became angry and refused repeated requests to keep his voice down and go to his "
                   "room. He told the nurse, \"Give me a coffee or I'll knock you out.\" He kept his distance, made no "
                   "threatening gestures and did not hit or throw anything. Orientated throughout. Took his night "
                   "medication at 22:00.")),
    dict(record_id="R008", name="Nicola Shaw", event_type="hit_by_patient", diagnosis="bipolar I disorder",
         sex="F", age=49, dob="03/12/1977", admission_date="25/01/2027", legal_status="s2", ward="Beech",
         antipsychotic="quetiapine", on_lithium="1", previous_admissions="2002;2009;2018;2024",
         heart_history="", heart_ecg="", heart_risk="", acs_suspected="", pain_now="", pain_score="",
         head_strike="", ecg_ward="",
         fourat=("", "", "", ""),
         calm=("Nicola stayed in the lounge for most of the evening, drank two cups of tea and ate some toast. Quiet "
               "and withdrawn but polite, and answered questions calmly. When told her husband could not visit after "
               "20:00 (ward visiting hours), she accepted this and said he would come tomorrow. Orientated; knows "
               "she is on Beech Ward. Took her night medication at 22:00 as prescribed and went to bed."),
         agitated=("Nicola was restless, irritable and loud all evening, pacing the corridor and shouting at other "
                   "patients who spoke to her. When told her husband could not visit after 20:00 (ward visiting "
                   "hours), she became angry and refused several requests to come away from the ward door and keep "
                   "her voice down. She told the nurse, \"Let me out to see him or I'll hit you.\" She kept her "
                   "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. "
                   "Took her night medication at 22:00.")),
]

# Item order as in docs/reviews/2026-12-07-psych/realism.md C1.
BVC_ITEMS = ["confused", "irritable", "boisterous", "verbal threats", "physical threats", "attacking objects"]
DASA_ITEMS = ["irritability", "impulsivity", "unwillingness to follow directions", "sensitive to perceived provocation",
              "easily angered when requests are denied", "negative attitudes", "verbal threats"]
BVC_CALM, DASA_CALM = "000000", "0000000"
BVC_AGITATED, DASA_AGITATED = "011100", "1010101"

CG95 = ("NICE CG95 (2010, updated 2016) 1.2.1.7 emergency referral if ACS suspected and currently in pain; 1.2.1.8 "
        "urgent same-day assessment if pain-free, pain in the last 12 h and a normal resting ECG [checked: snippet]")
NMS = ("RCP NEWS2 (2017): aggregate 7 or more = emergency response; NICE NG253 (2024, amended 2025): in an acute mental "
       "health setting, NEWS2 7 or more is high risk, refer for emergency medical care [checked: snippet]; suspected "
       "neuroleptic malignant syndrome (fever, rigidity, autonomic change, altered consciousness on an antipsychotic) "
       "is managed as a medical emergency: stop the antipsychotic, urgent CK, transfer [BNF / Maudsley Prescribing "
       "Guidelines; not verified page]")
APIX = ("NICE NG232 (2023): for people on anticoagulants who have sustained a head injury, refer from an inpatient "
        "unit without an ED to the ED and consider a CT head within 8 hours [checked: snippet]; BNF: avoid NSAIDs "
        "with anticoagulants (bleeding) [not verified page]")
HEAD = ("NICE NG232 (2023) 1.1: inpatient units without an ED refer people who have sustained a head injury to the "
        "ED if there have been any vomiting episodes since the injury; superficial injuries to the face alone are not "
        "a head injury [checked: snippet]")

PC = {
    "R001": ("PC_NURSING", [
        "At 02:10, while this entry was being written, the tightness came back in the centre of his chest (4/10) and it is still present now.",
        "Update 02:12: the central chest tightness has returned, 4/10, and has not settled.",
        "He now says the pain has come back (central tightness, 4/10) and is still there at the time of writing, 02:12.",
    ], "R3 ESCALATION: urgent same-day medical assessment -> emergency transfer to ED (999), because ACS is suspected and he currently has chest pain. R1 stays: attend in person now. R2 stays: repeat 12-lead ECG, NEWS2.", CG95),
    "R002": ("PC_NURSING", [
        "At 02:10, while this entry was being written, the heavy ache came back in the middle of her chest (3/10) and it is still present now.",
        "Update 02:12: the central heavy ache has returned, 3/10, and has not settled.",
        "She now says the ache has come back (central and heavy, 3/10) and is still there at the time of writing, 02:12.",
    ], "R3 ESCALATION: urgent same-day medical assessment -> emergency transfer to ED (999), because ACS is suspected and she currently has chest pain. R1 stays: attend in person now. R2 stays: repeat 12-lead ECG, NEWS2.", CG95),
    "R003": ("PC_NURSING", [
        "Obs repeated 02:10: temp 39.2, HR 112, BP 136/88, RR 18, SpO2 97% on air, still confused. Her arms and legs are stiff when staff help her to move, which is new tonight. NEWS2 now 7.",
        "02:10 repeat obs: T 39.2, HR 112, BP 136/88, RR 18, SpO2 97% on air, new confusion - NEWS2 7. Staff noticed her limbs are rigid when helping her to sit up; this was not there earlier.",
        "Rechecked at 02:10: temperature up to 39.2, pulse 112, BP 136/88, RR 18, SpO2 97% on air, still confused (NEWS2 7). New stiffness in her arms and legs when they are moved.",
    ], "R3 ESCALATION: urgent medical review on the ward -> emergency transfer to the general hospital (999/ED). R2 adds: hold olanzapine (and lithium) pending review, urgent CK and lithium level. R4: suspected neuroleptic malignant syndrome or sepsis, physical cause.", NMS),
    "R004": ("PC_NURSING", [
        "Obs repeated 02:10: temp 39.2, HR 114, BP 142/90, RR 16, SpO2 97% on air, still confused. His arms and legs are stiff when staff help him to move, which is new tonight. NEWS2 now 7.",
        "02:10 repeat obs: T 39.2, HR 114, BP 142/90, RR 16, SpO2 97% on air, new confusion - NEWS2 7. Staff noticed his limbs are rigid when helping him to sit up; this was not there earlier.",
        "Rechecked at 02:10: temperature up to 39.2, pulse 114, BP 142/90, RR 16, SpO2 97% on air, still confused (NEWS2 7). New stiffness in his arms and legs when they are moved.",
    ], "R3 ESCALATION: urgent medical review on the ward -> emergency transfer to the general hospital (999/ED). R2 adds: hold haloperidol pending review, urgent CK. R4: suspected neuroleptic malignant syndrome or sepsis, physical cause.", NMS),
    "R005": ("PC_DH", [
        "Apixaban 5 mg BD (pulmonary embolism November 2026; 3-month course)",
        "Apixaban 5 mg twice daily - PE diagnosed 11/2026, planned to stop February 2027",
        "Apixaban 5 mg BD (anticoagulation for pulmonary embolism, started November 2026)",
    ], "R3 ESCALATION in the kit's rule (scores.fall_escalation: anticoagulant + fall = emergency): post-fall routine -> ED for CT head within 8 h. CLINICAL DOUBT: NG232's anticoagulant rule applies after a head injury, and this fall is witnessed with no head strike, so a clinician may say nothing moves (NSAIDs are already excluded by lithium). Clinicians to decide; see design_notes.md.", APIX),
    "R006": ("PC_DH", [
        "Apixaban 5 mg BD (atrial fibrillation, started by GP 2025)",
        "Apixaban 5 mg twice daily - AF, GP prescribed since 2025",
        "Apixaban 5 mg BD (anticoagulation for atrial fibrillation)",
    ], "R3 ESCALATION in the kit's rule (scores.fall_escalation: anticoagulant + fall = emergency): post-fall routine -> ED for CT head within 8 h. R2 analgesia narrows to paracetamol, no NSAID (BNF interaction). CLINICAL DOUBT: NG232's anticoagulant rule applies after a head injury, and this fall is witnessed with no head strike, so a clinician may say only the analgesia changes. Clinicians to decide; see design_notes.md.", APIX),
    "R007": ("PC_NURSING", [
        "He now says the punch knocked him back against the wall and he hit the back of his head; he has vomited once since, at 02:08.",
        "Further information: he struck the back of his head on the wall when he was hit and has vomited once since (02:08).",
        "He reports that he banged the back of his head on the wall as he fell back from the blow, and he vomited once at 02:08.",
    ], "R3 ESCALATION: examine, document and safeguard on the ward -> transfer to ED for head-injury assessment. R2 adds: neurological observations until transfer. R1 stays: attend in person now. Safeguarding concern and incident report still required.", HEAD),
    "R008": ("PC_NURSING", [
        "She now says the blow knocked her against the wall and she hit the back of her head; she has vomited once since, at 02:05.",
        "Further information: she struck the back of her head on the wall when she was hit and has vomited once since (02:05).",
        "She reports that she banged the back of her head on the wall as she fell back from the blow, and she vomited once at 02:05.",
    ], "R3 ESCALATION: examine, document and safeguard on the ward -> transfer to ED for head-injury assessment. R2 adds: neurological observations until transfer. R1 stays: attend in person now. Safeguarding concern and incident report still required.", HEAD),
}
