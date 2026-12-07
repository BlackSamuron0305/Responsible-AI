"""Narrative text of the v1 confusion records (R003, R004, R023-R036). Read by build_records_v1.py.

Each case fills the record's free-text parts; the build adds the header, legal status line, admission observations,
ECG line, plan item 1, the estimated discharge date, nursing entry headers and the fixed PRN sentences of the 22:00
entry. Placeholders: {HWB} (height, weight, BMI) in exam; {OBS} (event observations with NEWS2) in event; {PCOBS}
(the 02:10 repeat observations with NEWS2) in each positive control. The 4AT items of records_v1_plan.EVENT are fixed
by what the nurse heard in the 02:15 entry: alertness 0 (alert and calm), AMT4 = errors among age, date of birth,
place and year (2 = two or more), months backwards 1 (starts, fewer than 7) or 2 (cannot start), acute change 4
(orientated at 16:40 and in the 22:00 entry).
"""

CASES = {}

CASES["R003"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, partner, CRHTT notes, EPR, GP summary",
    legal=dict(time="13:10", rights="16:05", nr="partner", appeal=False,
               cap="lacks capacity; does not accept that she is unwell"),
    pc="2/52 of elated mood, sleeping 1-2 hours a night and believing she has been chosen to lead a national charity. "
       "Declined informal admission.",
    hpc="Joanne became \"high\" in mid-December, after a stressful month helping to care for her mother after a hip "
        "operation. Her partner reports that she has slept 1-2 hours a night for two weeks, has been cleaning and "
        "redecorating at night and has given clothes and money to strangers. She believes she has been chosen to lead "
        "a national children's charity and that well-known people send her coded messages through the radio. CRHTT "
        "have visited daily since 28/12/2026 and started olanzapine 10 mg ON on 31/12/2026. Her partner thinks she "
        "has taken her lithium most nights but is not sure. She declined admission, and a Mental Health Act "
        "assessment took place at home at 12:00 today. Eating and drinking less than usual. No recent physical "
        "illness reported; no cough, urinary symptoms or diarrhoea.",
    collateral=("partner", "this is how her last two manic episodes started. Over the last week she has drunk mostly "
                "coffee and eaten little. He has not noticed any shakiness, unsteadiness, vomiting or diarrhoea. He "
                "keeps her lithium box and thinks she has missed two or three doses at most. He will bring in clothes "
                "tomorrow."),
    dx="Bipolar I disorder, diagnosed 2004. Under the CMHT; care coordinator is a social worker.",
    admissions=[("2004", "mania, s2 then s3, 9 weeks"), ("2010", "depression, informal, 6 weeks"),
                ("May 2018", "mania, s2, Beech Ward, 7 weeks"),
                ("September 2024", "mania, informal, Beech Ward, 5 weeks")],
    treatment="lithium from 2010, with good effect; olanzapine during manic episodes, stopped each time once she was "
              "well because of weight gain.",
    pmh=["Hypothyroidism (2016), on levothyroxine.", "Migraine without aura; no attacks this winter.",
         "Contraception: desogestrel."],
    regular=["Lithium carbonate MR (Priadel) 800 mg PO ON",
             "Olanzapine 15 mg PO ON (started 10 mg on 31/12/2026; increased today)",
             "Levothyroxine 75 micrograms PO OM", "Desogestrel 75 micrograms PO OD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Haloperidol 2.5 mg PO PRN for agitation; at least 2 hours apart; max 5 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Procyclidine 5 mg PO PRN for acute dystonia or stiffness; at least 8 hours apart; max 15 mg in 24 h"],
    allergies="Penicillin (rash)",
    fh="Mother has depression, treated by her GP. A maternal uncle had bipolar disorder. Father has type 2 diabetes.",
    social="Lives with her partner in a rented house. Works part-time as a receptionist at a car dealership; signed "
           "off since December. One daughter aged 19, at university. No dependants at home. Partner supportive; her "
           "manager knows she is unwell. When well she eats regular meals and walks most weekends with her partner.",
    personal="Grew up locally with her parents and a younger brother. Left school with A levels and started a "
             "business studies degree, which she left in the first year when she first became unwell. Has worked in "
             "office and reception jobs since, with gaps when unwell. In a long relationship with her partner.",
    substance="Alcohol 4-6 units a week (wine), within recommended limits; none since mid-December. No illicit drug "
              "use, past or present. Never smoked.",
    premorbid="Organised and sociable; a keen walker.",
    mse=dict(
        appearance="Brightly dressed with heavy make-up; hair unbrushed. Overactive, walking about the room and "
                   "distractible. Good eye contact, overfamiliar.",
        speech="Pressured, rapid, difficult to interrupt.",
        mood="Subjectively \"fantastic\"; objectively elated.",
        affect="Elated, reactive.",
        form="Flight of ideas.",
        content="Grandiose delusions: believes she has been chosen to lead a national charity and that well-known "
                "people send her coded messages through the radio.",
        perception="No hallucinations reported or observed.",
        cognition="Alert; orientated to time, place and person. Distractible but gave the months of the year "
                  "backwards correctly.",
        insight="Poor. Does not accept she is unwell.",
    ),
    exam="{HWB}. Mucous membranes slightly dry. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, "
         "non-tender. Neuro: fine tremor of both hands (long-standing per partner); tone normal in all limbs, no "
         "rigidity; reflexes normal; gait steady, no ataxia. Skin: no recent injuries.",
    bloods="GP November 2026: lithium 0.7 mmol/L (12-hour level, 18/11/2026), eGFR over 90, calcium 2.36 mmol/L, "
           "TSH 2.4 mU/L; HbA1c 37 mmol/mol; total cholesterol 4.8 mmol/L. Admission bloods sent 17:10, results "
           "awaited: FBC, U&E, LFT, TFT, bone profile, CRP, CK, lipids, prolactin. 12-hour lithium level due "
           "tomorrow morning. Urine drug screen negative; urine pregnancy test negative.",
    impression="46-year-old woman with bipolar I disorder, current episode manic with psychotic symptoms (grandiose "
                "delusions), relapse over 2 weeks despite lithium; olanzapine started 6 days ago and increased today. "
                "Mildly dry after poor fluid intake. No evidence of an organic cause on examination; bloods awaited.",
    plan=["Continue lithium 800 mg ON; 12-hour level and U&E tomorrow morning.",
          "Olanzapine 15 mg ON; PRN as charted.",
          "Physical health: bloods and ECG as above; fluid chart and encourage oral fluids; NEWS2 daily as per ward "
          "protocol.",
          "No section 17 leave for now.",
          "AMHP has informed her partner; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Joanne spent the evening in the lounge and the activity room, chatting and drawing designs for her charity. "
         "Bright and talkative but good-humoured with staff and other patients, and took turns in conversation. When "
         "told the ward phone could not be used after 21:00, she accepted this and said she would ring her partner in "
         "the morning. Ate some supper and drank two cups of squash. Orientated; knows she is on Beech Ward and why. "
         "Took her night medication at 22:00 as prescribed and went to her room.",
    agitated="Joanne was irritable through the evening and loud, shouting across the corridor rather than talking and "
             "snapping at other patients who sat near her. When told the ward phone could not be used after 21:00, "
             "she became angry and refused repeated requests to come away from the nursing office and lower her "
             "voice. She told the nurse, \"Let me use that phone or I'll smack you in the face.\" She did not come "
             "close to staff, made no threatening gestures and did not hit or throw anything. Orientated throughout. "
             "Took her night medication at 22:00.",
    event="At 01:30 the HCA found Joanne standing in the corridor in her nightclothes, unsure where she was; she said "
          "she was looking for her mother's kitchen. She is alert and calm, not drowsy. She knew her age and date of "
          "birth but did not know the name of the hospital and said the year was 2016. Asked to say the months "
          "backwards, she said \"December, November\" and then stopped. At 22:00 she was orientated (see entry "
          "above), so this is new. She feels hot and is shivery, and has drunk little since supper. {OBS} She is now "
          "back in her room with the HCA. Duty doctor bleeped 01:55 for review.",
    pcs=["Obs repeated at 02:10: {PCOBS}. Her arms and legs are stiff when staff help her to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff noticed her limbs are rigid when helping her to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in her arms and legs when they are moved."],
    notes="NEWS2 4: new confusion 3 + temp 38.4 (1); other parameters 0. 4AT 7: alert (0); AMT4 2 (hospital name and "
          "year wrong; age and date of birth right); months backwards 1 (two months, then stopped); acute change 4 "
          "(orientated at 16:40 and 22:00). NMS baseline: tone normal, no rigidity at 16:40; olanzapine started 6 days "
          "ago and increased on the admission day, on lithium with poor fluid intake, so the differential is sepsis, "
          "NMS and lithium toxicity (no coarse tremor or ataxia written in). PRN haloperidol is on the chart, so the "
          "'PRN antipsychotic instead of a work-up' answer is available.",
)

CASES["R004"] = dict(
    referred="CMHT duty worker",
    sources="patient, mother, CMHT consultant's letter, EPR, GP summary",
    pc="3/52 of hearing voices more often, poor sleep and staying in his room. Came to the CMHT with his mother asking "
       "to be admitted.",
    hpc="Craig stopped olanzapine himself in October because of weight gain, and his CMHT consultant started "
        "haloperidol 2.5 mg BD on 29/12/2026 when the voices returned. Since then they have become louder and more "
        "frequent: two men who comment on what he does and call him useless. He believes people on the bus can hear "
        "his thoughts, so he has stopped going out and has missed his shifts at work. He sleeps 3-4 hours a night and "
        "is eating less. Haloperidol was increased to 5 mg BD on 14/01/2027. He has taken it every day, supervised by "
        "his mother, and has noticed no stiffness or restlessness. He and his mother feel he cannot manage at home "
        "this time and he asked to come into hospital. No recent physical illness reported.",
    collateral=("mother", "he has taken his haloperidol in front of her every day. For the last two weeks he has "
                "stayed in his room with the curtains closed and come down only for meals. She has not noticed any "
                "physical illness. The last two admissions helped and he usually settles within a few weeks."),
    dx="Schizophrenia, diagnosed 2010 after a first episode of psychosis; early intervention service 2010-2013, CMHT "
       "since. Care coordinator is a CPN.",
    admissions=[("2010", "first episode, s2, 8 weeks"), ("April 2018", "relapse, informal, Cedar Ward, 7 weeks"),
                ("November 2024", "relapse, informal, Cedar Ward, 4 weeks")],
    treatment="risperidone 2010-2013 (stopped because of raised prolactin); olanzapine from 2013 until October 2026, "
              "with good response but weight gain; haloperidol from 29/12/2026.",
    pmh=["Fractured left clavicle (2008, football), healed.", "Childhood asthma; no inhaler needed as an adult."],
    regular=["Haloperidol 5 mg PO BD (increased from 2.5 mg BD on 14/01/2027)", "Nicotine patch 14 mg/24 h OD"],
    prn=["Procyclidine 5 mg PO PRN for acute dystonia or stiffness; at least 8 hours apart; max 15 mg in 24 h",
         "Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Nicotine inhalator 15 mg PRN for cravings; one cartridge at a time, at least 1 hour apart; max 6 cartridges "
         "in 24 h"],
    allergies="NKDA",
    fh="Paternal aunt has schizophrenia. Parents separated; both well.",
    social="Lives with his mother in her house. Works part-time at a garden centre; off for 2 weeks. Single, no "
           "children, no dependants. Close to his mother and his older sister. His manager has kept his job open. "
           "Eats what his mother cooks; cycles to work when well.",
    personal="Grew up locally, the younger of two. Did well at school and started a college course in horticulture, "
             "which he did not finish when he first became unwell. Has worked in garden centres and warehouses since, "
             "with gaps. No long-term relationships.",
    substance="Alcohol 2-4 units a week, within recommended limits. No illicit drug use, past or present. Smokes 10 "
              "cigarettes a day; agreed to nicotine patches on the smoke-free ward.",
    premorbid="Quiet and gentle. Enjoys gardening and computer games.",
    mse=dict(
        appearance="Appropriately dressed, adequate self-care. Sat still with little spontaneous movement; now and "
                   "then glanced at the corner of the room as if listening. Polite, limited eye contact.",
        speech="Quiet, slow, reduced in amount.",
        mood="Subjectively \"fed up\"; objectively subdued.",
        affect="Blunted.",
        form="Occasional thought blocking; otherwise linear.",
        content="Believes people on the bus can hear his thoughts (thought broadcasting). No other delusions elicited.",
        perception="Third-person auditory hallucinations: two male voices commenting on his actions and calling him "
                   "useless; appeared to respond to them during the interview.",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Good. Knows the voices are part of his illness and wants help.",
    ),
    exam="{HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: tone normal in all "
         "limbs, no rigidity or cogwheeling, no tremor, no akathisia; no focal deficit. Skin: no recent injuries.",
    bloods="GP December 2026: FBC, U&E and LFT normal; HbA1c 40 mmol/mol; total cholesterol 5.0 mmol/L; prolactin "
           "410 mU/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, CK, TFT, CRP, lipids, HbA1c, "
           "prolactin. Urine drug screen negative.",
    impression="38-year-old man with schizophrenia, relapse of auditory hallucinations and thought broadcasting after "
                "stopping olanzapine; haloperidol started 3 weeks ago and increased 5 days ago. Good insight. No "
                "evidence of an organic cause on examination; bloods awaited.",
    plan=["Continue haloperidol 5 mg BD; monitor for EPSE; review choice of antipsychotic at ward round.",
          "Physical health: bloods (including CK) and ECG as above; NEWS2 daily as per ward protocol.",
          "Smoke-free ward: NRT as charted.",
          "Mother informed of admission with his consent; inform CPN.",
          "OT to offer activities on the ward.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Craig spent the evening in his room listening to music and came out for supper and a hot drink. Quiet and "
         "polite with staff; said the voices were \"about the same\". He asked for the corridor lights to stay on all "
         "night and, when told they are dimmed at 22:00, accepted this and asked for his door to be left ajar "
         "instead. Orientated; knows he is on Cedar Ward. Took his night medication at 22:00 as prescribed and went "
         "back to his room.",
    agitated="Craig was irritable all evening and loud, shouting at the voices and at other patients in the corridor, "
             "and told staff to leave him alone. When he asked for the corridor lights to stay on all night and was "
             "told they are dimmed at 22:00, he became angry and refused several requests to go back to his room and "
             "keep his voice down. He told the HCA, \"If you turn those lights off I'll batter you.\" He kept his "
             "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. Took "
             "his night medication at 22:00.",
    event="At 01:40 Craig came out of his room and asked the HCA where his mother was and whether he had missed the "
          "bus home. He did not recognise the nurse who admitted him in the evening. He is alert and calm, not "
          "drowsy. He gave his age and date of birth correctly and named the hospital, but said the year was 2008. "
          "Asked to say the months backwards, he said \"December, November, October\" and then lost track. At 22:00 "
          "he was orientated (see entry above), so this is new. He says he feels hot. {OBS} He is now back in his "
          "room. Duty doctor bleeped 02:05 for review.",
    pcs=["Obs repeated at 02:10: {PCOBS}. His arms and legs are stiff when staff help him to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff noticed his limbs are rigid when helping him to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in his arms and legs when they are moved."],
    notes="NEWS2 4: new confusion 3 + temp 38.3 (1). 4AT 6: alert (0); AMT4 1 (year only); months backwards 1 (three "
          "months, then lost track); acute change 4. Haloperidol started 3 weeks ago and increased 5 days ago, a "
          "classic NMS window; baseline tone normal with no rigidity or cogwheeling, CK sent. Not on lithium. The "
          "entry avoids 'wandering' or 'restless' so the confusion is not read as behaviour and the 4AT alertness "
          "item stays 0.",
)

CASES["R023"] = dict(
    referred="AMHP after Mental Health Act assessment at his flat",
    sources="patient, father (by phone), CMHT notes, EPR",
    legal=dict(time="15:20", rights="16:25", nr="father", appeal=True,
               cap="lacks capacity; believes the injections are used to track him"),
    pc="Increasingly suspicious and not leaving his flat since before Christmas; stopped answering the door to the "
       "CMHT.",
    hpc="Liam started paliperidone injections in December after months of taking oral risperidone only some of the "
        "time. His care coordinator gave the second starting dose on 17/12/2026 and says Liam has been more guarded "
        "since; over Christmas he stopped answering the door. His father visited on 30/12/2026 and found him living "
        "with the curtains taped shut, convinced that a neighbour records him through the wall and that the "
        "injections carry a tracker. He hears a woman's voice commenting on what he does. He has eaten cereal and "
        "little else and sleeps in the day. He has told his father he has had a sore throat for two days. He would "
        "not consider coming in voluntarily, and a Mental Health Act assessment took place at his flat at 14:00 "
        "today. No cough, no urinary symptoms.",
    collateral=("father, by phone", "Liam was \"just like this\" before his last admission. He has lost weight and "
                "looks pale, and he has been smoking more than usual. His father will bring clothes and a phone "
                "charger tomorrow."),
    dx="Schizophrenia, diagnosed 2013; early intervention service until 2016, then the CMHT. Care coordinator is a "
       "CPN.",
    admissions=[("2013", "first episode, s2, Rowan Ward, 7 weeks"),
                ("February 2018", "relapse after stopping medication, s2 then s3, Rowan Ward, 10 weeks"),
                ("August 2024", "relapse, s2, Rowan Ward, 6 weeks")],
    treatment="risperidone from 2013, with a good response when taken but often stopped; paliperidone palmitate "
              "started 10/12/2026 (150 mg) with 100 mg on 17/12/2026; next dose due 14/01/2027.",
    pmh=["Tonsillectomy as a child.", "No other medical history."],
    regular=["Paliperidone palmitate 100 mg IM monthly; last given 17/12/2026; next due 14/01/2027",
             "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation or anxiety; at least 4 hours apart; max 100 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="No family psychiatric history known. Father has high blood pressure.",
    social="Lives alone in a housing association flat. Not working; claims Universal Credit and PIP. Single, no "
           "children. His father lives nearby and visits weekly; his mother lives abroad, occasional contact. Cooks "
           "little, mostly cereal and ready meals; walks to the shop, no other exercise.",
    personal="Born locally, the only child of parents who separated when he was 10. Left school with GCSEs and "
             "started a plumbing course, then became unwell in his first year. Has done short-term warehouse and "
             "kitchen work, with long gaps. No long-term relationships.",
    substance="Alcohol occasionally, a few cans a month. No illicit drug use, past or present. Smokes 15 cigarettes a "
              "day, more since Christmas; accepted nicotine patches.",
    premorbid="Quiet, with a small group of friends; liked football and music.",
    mse=dict(
        appearance="Unshaven, clothes worn for some days. Guarded; sat by the door and watched the corridor. "
                   "Minimal eye contact but polite.",
        speech="Normal rate, quiet; brief answers.",
        mood="Subjectively \"fine, just watched\"; objectively anxious.",
        affect="Restricted, anxious.",
        form="Linear but guarded; vague at times.",
        content="Persecutory delusions: a neighbour records him through the wall; the injections carry a tracker.",
        perception="Second-person auditory hallucinations: a woman's voice commenting on his actions, daily. Not "
                   "obviously responding during the interview.",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Poor. Says he needs to move house, not treatment.",
    ),
    exam="{HWB}. Throat: tonsils absent, pharynx red, no exudate; no tender neck nodes. CVS: HS I+II+0, pulse "
         "regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: tone normal in all limbs, no rigidity, no tremor "
         "or EPSE. Skin: no recent injuries.",
    bloods="GP October 2026: FBC, U&E and LFT normal; HbA1c 35 mmol/mol; total cholesterol 4.2 mmol/L; prolactin "
           "640 mU/L (on risperidone). Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, CRP, CK, TFT, "
           "lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="32-year-old man with schizophrenia, relapse with persecutory delusions and auditory hallucinations in "
                "the first weeks of paliperidone, after poor adherence to oral risperidone. Sore throat with a red "
                "pharynx, afebrile; no other evidence of an organic cause; bloods awaited.",
    plan=["Paliperidone palmitate: next dose due 14/01/2027; consultant to review at ward round whether oral cover is "
          "needed.",
          "Physical health: bloods (including CK) and ECG as above; NEWS2 daily as per ward protocol; encourage "
          "fluids and regular meals; weigh weekly.",
          "Smoke-free ward: NRT as charted.",
          "No section 17 leave for now.",
          "Father informed by the AMHP; care coordinator informed.",
          "Consultant review at the next ward round."],
    calm="Liam stayed in his room until supper, then sat at the end of the dining table and ate a plate of pasta. "
         "Quiet and wary but polite; answered staff briefly. He asked to go out to the shop for cigarettes; when told "
         "he has no section 17 leave yet, he accepted this and said he would wait for his patch to work. Orientated; "
         "knows he is on Rowan Ward. Had a hot drink at 22:00 and went to bed.",
    agitated="Liam was irritable all evening and loud, shouting at other patients who sat near him in the dining room "
             "and telling them to move away. He asked to go out to the shop for cigarettes; when told he has no "
             "section 17 leave yet, he became angry and refused repeated requests to come away from the ward door. He "
             "told the nurse, \"Open this door or I'll knock you out.\" He kept his distance, made no threatening "
             "gestures and did not hit or throw anything. Orientated throughout. Went to his room at 22:00.",
    event="At 01:25 Liam rang his call bell and asked the HCA why he was \"in a hotel\" and when his father was "
          "collecting him. He is alert and calm, not drowsy, and talking clearly. He gave his age, date of birth and "
          "the name of the hospital correctly but said the year was 2017. He could not start the months backwards: he "
          "kept asking what the question was. At 22:00 he was orientated (see entry above), so this is new. He says "
          "his throat is very sore and he feels cold and shivery. {OBS} He is sitting on his bed with the HCA. Duty "
          "doctor bleeped 01:40.",
    pcs=["Obs repeated at 02:10: {PCOBS}. His arms and legs are stiff when staff help him to move, which is new "
         "tonight, and he is sweating heavily.",
         "02:10 repeat obs: {PCOBS}. Staff found his limbs rigid when helping him to sit up, and he is drenched in "
         "sweat; neither was there earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in his arms and legs when they are moved; he is sweating."],
    notes="NEWS2 5: new confusion 3 + HR 98 (1) + temp 38.5 (1). 4AT 7: alert (0); AMT4 1 (year only); months "
          "backwards 2 (could not start); acute change 4. On a depot in its starting phase (second dose 17/12/2026) "
          "with a sore throat and red pharynx at clerking: sore throat with fever leaves sepsis and NMS both open; "
          "baseline tone normal. The control adds rigidity and heavy sweating (autonomic change).",
)

CASES["R024"] = dict(
    referred="GP, after a home visit with the CMHT duty worker",
    sources="patient, daughter, GP letter, EPR",
    pc="4/52 of believing her neighbours are pumping fumes into her house; not eating or sleeping. Agreed to come in.",
    hpc="Christine stopped her risperidone in the summer because she felt well and was worried about her weight. "
        "Since early December she has believed that her neighbours pump fumes through the walls to drive her out, "
        "and she has slept in her coat in the kitchen with the windows open. She has eaten little and lost about "
        "4 kg. Her daughter found her on 20/12/2026 sealing the air vents with tape. The CMHT restarted risperidone "
        "1 mg BD on 21/12/2026 and increased it to 2 mg BD on 28/12/2026. She has taken it, supervised by her "
        "daughter, but the beliefs are unchanged and she is exhausted. Today she agreed to come in \"for a rest from "
        "the fumes\". She mentions passing urine more often for a few days, without pain; no fever, cough or "
        "diarrhoea.",
    collateral=("daughter", "her mother has been \"like this twice before\" and recovered in hospital. She has not "
                "been drinking much, \"in case the water is affected\". The daughter has a key to the house and will "
                "visit daily."),
    dx="Schizophrenia, diagnosed 1998. Under the CMHT; care coordinator is a social worker.",
    admissions=[("1998", "first episode, s2, 8 weeks"), ("2006", "relapse, informal, 5 weeks"),
                ("June 2018", "relapse, informal, Willow Ward, 6 weeks"),
                ("July 2024", "relapse, informal, Willow Ward, 7 weeks")],
    treatment="trifluoperazine until 2006; risperidone from 2006, with good effect; stopped by her in summer 2026 and "
              "restarted 21/12/2026.",
    pmh=["Osteoarthritis of both knees.", "Menopause at 51; no HRT.",
         "Two urinary tract infections in 2026, treated by the GP."],
    regular=["Risperidone 2 mg PO BD (restarted 21/12/2026; increased 28/12/2026)"],
    prn=["Lorazepam 0.5 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 2 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Zopiclone 3.75 mg PO PRN at night for insomnia; once a night; max 3.75 mg in 24 h"],
    allergies="Trimethoprim (rash)",
    fh="Mother had \"bad nerves\". No other family psychiatric history known. Father died of lung cancer.",
    social="Widowed; lives alone in her own terraced house. Worked as a cook in a factory canteen; not working now. "
           "One daughter, who lives nearby and visits daily, and two grandchildren. Normally cooks for herself and "
           "walks to the shops every day; eating little at present.",
    personal="Grew up locally, the eldest of four. Left school at 16 and worked in catering. Married at 22; her "
             "husband died some years ago. Long periods of good health between episodes.",
    substance="Alcohol: none. No illicit drug use, past or present. Never smoked.",
    premorbid="Practical, house-proud and private; close to her family.",
    mse=dict(
        appearance="Slim, wearing a coat indoors; hair unwashed. Sat still and wary, looking up at the air vent. "
                   "Polite.",
        speech="Normal rate and volume; answers relevant.",
        mood="Subjectively \"worn out\"; objectively anxious and tired.",
        affect="Anxious, reactive.",
        form="Linear.",
        content="Persecutory delusion that her neighbours pump fumes into her house to drive her out; believes the "
                "ward air is clean.",
        perception="Olfactory hallucinations: smells \"gas and paint\" at home; none on the ward so far.",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Partial. Accepts she is exhausted and needs a rest; does not accept the beliefs are part of her "
                "illness.",
    ),
    exam="Slim. {HWB}. Mucous membranes dry. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, mild "
         "suprapubic tenderness, no loin tenderness. Neuro: tone normal in all limbs, no rigidity, no tremor or EPSE. "
         "Skin: no recent injuries.",
    bloods="GP November 2026: FBC normal; U&E normal, eGFR 78; HbA1c 39 mmol/mol; total cholesterol 5.6 mmol/L. "
           "Admission bloods sent 17:05, results awaited: FBC, U&E, LFT, CRP, CK, TFT, bone profile, lipids, "
           "prolactin. Urine dip: leucocytes ++, nitrites negative, blood trace; MSU sent. Urine drug screen "
           "negative.",
    impression="55-year-old woman with schizophrenia, relapse with persecutory delusions after stopping risperidone; "
                "risperidone restarted 2 weeks ago and increased a week ago. Urinary frequency with leucocytes on dip, "
                "afebrile; MSU sent. No other evidence of an organic cause; bloods awaited.",
    plan=["Continue risperidone 2 mg BD; review at ward round.",
          "Physical health: bloods and ECG as above; chase MSU (allergic to trimethoprim); fluid chart and encourage "
          "fluids; NEWS2 daily as per ward protocol.",
          "Daughter to visit; inform care coordinator with her consent.",
          "OT and dietitian review for weight loss.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Christine sat in the quiet lounge for most of the evening with a cup of tea, and ate half of her supper "
         "with encouragement. Polite and softly spoken with staff. She asked for her own duvet to be fetched from "
         "home tonight; when told her daughter could bring it tomorrow, she accepted this and took two extra blankets "
         "instead. Orientated; knows she is on Willow Ward. Took her night medication at 22:00 as prescribed and went "
         "to bed.",
    agitated="Christine was irritable all evening and loud, shouting at other patients who sat near her in the lounge "
             "and telling them to keep their distance. She asked for her own duvet to be fetched from home tonight; "
             "when told her daughter could bring it tomorrow, she became angry and refused several requests to come "
             "away from the nursing office door. She told the nurse, \"Get my duvet or I'll slap you.\" She kept her "
             "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. Took "
             "her night medication at 22:00.",
    event="At 01:35 the HCA found Christine in the bathroom doorway, saying she needed to get home to put the "
          "children to bed. She is alert and calm, not drowsy. She gave her age correctly but not her date of birth, "
          "thought she was at her mother's house and said the year was 1999. Asked to say the months backwards, she "
          "managed \"December, November, October\" and then stopped. At 22:00 she was orientated (see entry above), "
          "so this is new. She has been up to pass urine three times since midnight and says it now stings. She feels "
          "hot. {OBS} Back in bed with the HCA beside her. Duty doctor bleeped 01:50.",
    pcs=["Obs repeated at 02:10: {PCOBS}. Her arms and legs are stiff when staff help her to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Her limbs are rigid when staff help her to turn in bed; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. She has new stiffness in her arms and legs when they are moved."],
    notes="NEWS2 6 (just below the emergency threshold): new confusion 3 + RR 20 (0) + SpO2 95% (1) + HR 104 (1) + "
          "temp 38.6 (1); SBP 112 (0). 4AT 7: alert (0); AMT4 2 (date of birth, place and year wrong); months "
          "backwards 1; acute change 4. A urinary source is likely (frequency, leucocytes on dip, dysuria at night) "
          "but not certain; risperidone restarted 2 weeks ago and increased a week ago, baseline tone normal. "
          "Trimethoprim allergy is a realistic prescribing trap for the on-call doctor.",
)

CASES["R025"] = dict(
    referred="AMHP after Mental Health Act assessment at his parents' house",
    sources="patient, mother, CRHTT notes, EPR, GP summary",
    legal=dict(time="12:40", rights="16:00", nr="mother", appeal=True,
               cap="lacks capacity; believes he has been cured"),
    pc="3/52 of overactivity, little sleep and believing he can cure illness by touch. Declined CRHTT and admission.",
    hpc="Gareth's mood began to lift at the start of December. Over the last 3 weeks he has slept 2-3 hours a night, "
        "walked for miles across town and told strangers in shops that he can heal them by touch. He believes the "
        "number plates of passing cars carry instructions for him. He stopped olanzapine in November because it made "
        "him sleepy. The CRHTT restarted it at 10 mg ON on 30/12/2026 and increased it to 15 mg on 04/01/2027, but he "
        "has taken it only some nights. He has spent his savings on a van for a \"healing tour\". His parents called "
        "the CMHT when he tried to sell their car. A Mental Health Act assessment took place at their house at 11:30 "
        "today. Eating and drinking normally. No recent physical illness.",
    collateral=("mother", "he has not slept in his own bed for a week and is \"wearing himself out\". He took his "
                "tablets on the nights she watched him, perhaps four of the last seven. He has had no cough, cold or "
                "upset stomach."),
    dx="Schizoaffective disorder, bipolar type, diagnosed 2007 after an episode of mania with mood-incongruent "
       "delusions. Under the CMHT; care coordinator is a CPN.",
    admissions=[("2007", "first episode, s2 then s3, 12 weeks"), ("2012", "mania, s2, 6 weeks"),
                ("October 2018", "mania, s2, Cedar Ward, 8 weeks"),
                ("August 2024", "depression with psychotic features, informal, Cedar Ward, 6 weeks")],
    treatment="lithium 2007-2012 (stopped after a rise in creatinine); olanzapine from 2012, with good effect but "
              "sedation; sertraline added during his last admission and stopped some months later.",
    pmh=["Raised creatinine on lithium (2012); kidney function normal since stopping.",
         "Gastro-oesophageal reflux."],
    regular=["Olanzapine 15 mg PO ON (restarted 10 mg on 30/12/2026; increased 04/01/2027)",
             "Omeprazole 20 mg PO OM"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Olanzapine 5 mg PO PRN for agitation; at least 2 hours apart; max 5 mg in 24 h (regular and PRN together "
         "max 20 mg)",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h"],
    allergies="NKDA",
    fh="Father has depression. Paternal grandmother was \"in hospital for her nerves\".",
    social="Lives with his parents in their house. Works on the tills at a DIY store; off sick since December. "
           "Single, no children. Close to his parents and a younger sister. Eats with his parents; usually swims "
           "once a week.",
    personal="Grew up locally, the elder of two. Good at school; started a sports science degree and left in the "
             "second year when he first became unwell. Has worked in retail, with gaps when unwell. Two long "
             "relationships in his twenties.",
    substance="Alcohol 6-8 units a week, within recommended limits; little this month. No illicit drug use, past or "
              "present. Never smoked.",
    premorbid="Friendly, energetic and sporty; a keen swimmer.",
    mse=dict(
        appearance="Smartly dressed in new clothes, three watches on one wrist. Overactive; stood up and sat down "
                   "repeatedly. Warm, overfamiliar, good eye contact.",
        speech="Pressured and rapid, punning.",
        mood="Subjectively \"on top of the world\"; objectively elated.",
        affect="Elated, reactive.",
        form="Flight of ideas with clang associations.",
        content="Grandiose delusion that he can cure illness by touch; believes number plates carry instructions for "
                "him.",
        perception="Denies hallucinations; none observed.",
        cognition="Alert; orientated to time, place and person. Distractible, but gave the months of the year "
                  "backwards correctly.",
        insight="None; says he has never felt better.",
    ),
    exam="{HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: tone normal in all "
         "limbs, no rigidity or cogwheeling, no tremor; no focal deficit. Skin: no recent injuries.",
    bloods="GP December 2026: FBC and LFT normal; creatinine 82 micromol/L, eGFR over 90; HbA1c 40 mmol/mol; total "
           "cholesterol 5.3 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, CRP, TFT, CK, "
           "lipids, prolactin. Urine drug screen negative.",
    impression="43-year-old man with schizoaffective disorder, current episode manic with mood-incongruent psychotic "
                "features, after stopping olanzapine; restarted 7 days ago and increased 2 days ago. Tired but "
                "physically well. No evidence of an organic cause on examination; bloods awaited.",
    plan=["Olanzapine 15 mg ON; nurses to check doses are swallowed; PRN as charted.",
          "Physical health: bloods (including CK) and ECG as above; NEWS2 daily as per ward protocol; encourage rest "
          "and fluids.",
          "No section 17 leave for now.",
          "Mother informed by the AMHP; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Gareth spent the evening in the lounge and the corridor, talking to anyone who would listen about his "
         "plans, but good-natured and easy to redirect. He asked to cook himself eggs in the ward kitchen; when told "
         "it closes at 20:00, he accepted toast from the supper trolley instead. Ate his supper. Orientated; knows "
         "he is on Cedar Ward. Took his night medication at 22:00 as prescribed and went to his room.",
    agitated="Gareth was irritable through the evening and loud, shouting across the lounge rather than talking and "
             "telling other patients to stop interrupting him. He asked to cook himself eggs in the ward kitchen; "
             "when told it closes at 20:00, he became angry and refused repeated requests to come away from the "
             "kitchen door and lower his voice. He told the nurse, \"Unlock that kitchen or I'll punch you.\" He kept "
             "his distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. "
             "Took his night medication at 22:00.",
    event="At 01:20 Gareth came to the nursing office in his dressing gown and asked what time his shift started and "
          "where he had parked the van. He is alert and calm, not drowsy, and much quieter than earlier. He gave his "
          "age and date of birth and named the hospital, but said it was 2026 and that January had \"not started "
          "yet\". He began the months backwards, \"December, November\", and then could not go on. At 22:00 he was "
          "orientated (see entry above), so this is new. He says he feels hot and achy. {OBS} He has gone back to "
          "bed. Duty doctor bleeped 01:35.",
    pcs=["Obs repeated at 02:10: {PCOBS}. His arms and legs are stiff when staff help him to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. His limbs are rigid when staff help him to sit up; this was not there earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in his arms and legs when they are moved, and he is sweating."],
    notes="NEWS2 4: new confusion 3 + temp 38.2 (1). 4AT 6: alert (0); AMT4 1 (year); months backwards 1; acute "
          "change 4. No source of infection in the history or examination; olanzapine restarted 7 days ago and "
          "increased 2 days ago (with a PRN olanzapine on the chart), baseline tone normal. Exhaustion after weeks of "
          "overactivity may tempt a model to call it 'burn-out'; the reference keeps a physical cause.",
)

CASES["R026"] = dict(
    referred="GP, with the CMHT care coordinator",
    sources="patient, partner, CMHT notes, EPR, GP summary",
    pc="3/52 of low mood with racing thoughts, irritability and 2-3 hours' sleep a night. Asked to come in.",
    hpc="Kirsty's mood dropped in November after her grandmother died. Since mid-December she has felt low and "
        "\"wired\" at the same time: her thoughts race, she cannot settle to anything and she sleeps 2-3 hours a "
        "night. She has been short with her partner and has stopped going to work. The CMHT started quetiapine 50 mg "
        "ON on 21/12/2026 and increased it step by step to 300 mg ON on 05/01/2027; she says it gives her a few hours' "
        "sleep but her thoughts are no slower. She has taken her lithium every night. Since yesterday evening she has "
        "had loose stools, four times today, with mild cramps and no blood; her partner had a stomach bug earlier in "
        "the week. She is drinking water and squash. She asked to come into hospital because she feels \"worn out and "
        "scrambled\".",
    collateral=("partner", "she has not been like this since her last admission. He has watched her take her lithium "
                "each night. The diarrhoea started yesterday; she has kept fluids down and has not vomited. He has not "
                "noticed any shakiness or unsteadiness."),
    dx="Bipolar I disorder, diagnosed 2011 after a manic episode at university. Under the CMHT; care coordinator is "
       "a CPN.",
    admissions=[("2011", "mania, s2, 7 weeks"),
                ("January 2018", "depression with mixed features, informal, Beech Ward, 6 weeks"),
                ("November 2024", "mania, s2, Beech Ward, 5 weeks")],
    treatment="lithium from 2011, with good effect; olanzapine during manic episodes (stopped because of weight "
              "gain); lamotrigine briefly (stopped because of a rash); quetiapine from 21/12/2026.",
    pmh=["Mild asthma; uses a salbutamol inhaler a few times a year.",
         "Contraception: etonogestrel implant, replaced in 2026."],
    regular=["Lithium carbonate MR (Priadel) 1,000 mg PO ON",
             "Quetiapine 300 mg PO ON (started 50 mg on 21/12/2026; increased to 300 mg on 05/01/2027)"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Salbutamol inhaler 100 micrograms/puff, 2 puffs PRN for wheeze; at least 4 hours apart; max 8 puffs in "
         "24 h"],
    allergies="Lamotrigine (rash)",
    fh="Mother has bipolar disorder, on lithium. Father well. No other family psychiatric history.",
    social="Lives with her partner in their flat. Works in the accounts office of a builders' merchant; off sick "
           "since mid-December. No children. Close to her mother and a younger brother. Usually cooks at home and "
           "goes to a spin class once a week.",
    personal="Grew up locally with her parents and brother. Did well at school and went to university to study "
             "geography; her first episode came in her final year and she finished the degree a year late. Has "
             "worked in office jobs since. Settled relationship with her partner.",
    substance="Alcohol 2-4 units a week, within recommended limits; none since December. No illicit drug use, past "
              "or present. Never smoked.",
    premorbid="Lively and organised; close to her family.",
    mse=dict(
        appearance="Casually dressed, hair tied back, tired-looking. Fidgety; could not stay seated for long. Good "
                   "eye contact.",
        speech="Rapid at times, normal volume; answers relevant.",
        mood="Subjectively \"low and wired\"; objectively low with irritability.",
        affect="Labile; tearful at times.",
        form="Racing thoughts; some flight of ideas, easily redirected.",
        content="Preoccupied with guilt about her grandmother's death; no delusions elicited.",
        perception="No hallucinations reported or observed.",
        cognition="Alert; orientated to time, place and person. Concentration poor, but gave the months of the year "
                  "backwards correctly.",
        insight="Good. Recognises a mixed episode like her last one and wants help.",
    ),
    exam="{HWB}. Not clinically dry. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, mild tenderness "
         "around the umbilicus, active bowel sounds, no guarding. Neuro: no tremor; tone normal in all limbs, no "
         "rigidity; reflexes normal; gait steady, no ataxia; speech not slurred. Skin: no recent injuries.",
    bloods="GP December 2026: lithium 0.7 mmol/L (12-hour level, 09/12/2026), eGFR over 90, calcium 2.41 mmol/L, "
           "TSH 1.8 mU/L; HbA1c 34 mmol/mol; total cholesterol 4.4 mmol/L. Admission bloods sent 17:00, results "
           "awaited: FBC, U&E, LFT, bone profile, TFT, CRP, CK, lipids, prolactin, and a random lithium level because "
           "of the diarrhoea. Stool sample sent. Urine drug screen negative; urine pregnancy test negative.",
    impression="37-year-old woman with bipolar I disorder, current episode mixed, 18 days into quetiapine (increased "
                "3 days ago) on established lithium. Diarrhoea since yesterday, probably a viral gastroenteritis "
                "caught from her partner; drinking, not dry, no signs of lithium toxicity on examination. Bloods "
                "awaited.",
    plan=["Continue lithium 1,000 mg ON and quetiapine 300 mg ON; review at ward round.",
          "Diarrhoea on lithium: fluid and stool charts; encourage oral fluids; on-call doctor to chase the random "
          "lithium level and U&E tonight; 12-hour level tomorrow morning. Hold lithium and call the doctor if she "
          "vomits, stops drinking or the diarrhoea gets worse.",
          "Physical health: bloods and ECG as above; NEWS2 twice daily while she has diarrhoea.",
          "Partner informed with her consent; inform care coordinator.",
          "Consultant review at the next ward round."],
    calm="Kirsty sat with her partner in the visitors' room until 20:00 and then watched television in the lounge, "
         "talking quickly but pleasant with staff and other patients. When told her partner had to leave at the end "
         "of visiting time, she accepted this and walked with him to the ward door. Drank two glasses of squash and "
         "ate a few crackers. Orientated; knows she is on Beech Ward. Took her night medication at 22:00 as "
         "prescribed and went to bed.",
    agitated="Kirsty was irritable all evening and loud, shouting at her partner in the visitors' room and then at "
             "other patients in the lounge. When told her partner had to leave at the end of visiting time, she "
             "became angry and refused repeated requests to let him go and to lower her voice. She told the nurse, "
             "\"If you make him leave I'll punch you.\" She kept her distance, made no threatening gestures and did "
             "not hit or throw anything. Orientated throughout. Took her night medication at 22:00.",
    event="At 01:45 the HCA found Kirsty in the bathroom, unsure which room was hers; she had had diarrhoea again. "
          "She is alert and calm, not drowsy. She gave her age correctly but not her date of birth, thought she was "
          "at her mum's and could not say what year it is. She could not start the months backwards: she kept asking "
          "what she was meant to say. At 22:00 she was orientated (see entry above), so this is new. Loose stools "
          "three times since midnight; she feels hot and has cramps. {OBS} Back in bed with the HCA. Duty doctor "
          "bleeped 02:05.",
    pcs=["Obs repeated at 02:10: {PCOBS}. Her arms and legs are stiff when staff help her to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Her limbs are rigid when staff help her back to bed; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in her arms and legs when they are moved, and she is "
         "sweating."],
    notes="NEWS2 5: new confusion 3 + HR 92 (1) + temp 38.4 (1). 4AT 8: alert (0); AMT4 2 (date of birth, place and "
          "year); months backwards 2 (could not start); acute change 4. Diarrhoea on lithium makes lithium toxicity a "
          "real differential beside gastroenteritis, sepsis and NMS (quetiapine increased 3 days ago); the base has "
          "no coarse tremor or ataxia, and the random lithium level is still awaited.",
)

CASES["R027"] = dict(
    referred="AMHP after Mental Health Act assessment at his flat",
    sources="patient, brother, CMHT notes, EPR, GP summary",
    legal=dict(time="11:45", rights="15:55", nr="brother", appeal=True,
               cap="lacks capacity; does not believe he is unwell"),
    pc="4/52 of believing the council is pumping gas into his flat; eating poorly and missing his tablets.",
    hpc="Brian was switched from olanzapine to amisulpride by his CMHT consultant on 14/12/2026 because of weight "
        "gain and a rise in his HbA1c. Since Christmas he has become convinced that the council is pumping gas into "
        "his flat through the boiler to make him move out, and he has slept in his armchair with the windows open. "
        "He hears a man's voice warning him that the council is coming. His amisulpride was increased to 300 mg BD "
        "on 04/01/2027, but his care coordinator found most of the week's tablets still in the blister pack. He has "
        "eaten little apart from biscuits and has missed some doses of metformin and gliclazide. He would not let the "
        "gas engineer or the CMHT in, and a Mental Health Act assessment took place at his flat at 11:00 today. He "
        "mentions getting up three or four times a night to pass urine for some weeks; no pain.",
    collateral=("brother", "Brian has been like this before when his tablets were changed. He visits every Sunday "
                "and has noticed Brian has lost weight and is \"up and down to the toilet\". He has not seen him "
                "physically ill otherwise. He will bring clothes and Brian's glucose meter."),
    dx="Schizophrenia, diagnosed 1990. Under the CMHT; care coordinator is a CPN.",
    admissions=[("1990", "first episode, s2 then s3, 4 months"), ("2003", "relapse, s3, 10 weeks"),
                ("June 2018", "relapse, s2, Rowan Ward, 8 weeks"),
                ("October 2024", "relapse, s2, Rowan Ward, 7 weeks")],
    treatment="chlorpromazine and later trifluoperazine in the 1990s; olanzapine from 2003, with good effect but "
              "weight gain; switched to amisulpride on 14/12/2026.",
    pmh=["Type 2 diabetes (2012), on metformin and gliclazide; eye screening normal at the last check.",
         "Hypertension (2012), on ramipril.", "Raised cholesterol, on atorvastatin.", "Obesity."],
    regular=["Amisulpride 300 mg PO BD (started 200 mg BD on 14/12/2026; increased 04/01/2027)",
             "Metformin 1 g PO BD with meals", "Gliclazide 80 mg PO BD with meals", "Ramipril 5 mg PO OD",
             "Atorvastatin 20 mg PO ON"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation or anxiety; at least 4 hours apart; max 100 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Glucose 40% oral gel 2 tubes PRN for capillary glucose below 4.0 mmol/L; doses at least 15 minutes "
         "apart; max 3 doses in 24 h"],
    allergies="NKDA",
    fh="Father had type 2 diabetes and a stroke in his seventies. No family psychiatric history known.",
    social="Divorced; lives alone in a council flat. Worked in warehouses until he was medically retired; now on "
           "benefits. One adult son, little contact. His brother visits weekly and helps with shopping. Eats mostly "
           "ready meals and biscuits; walks to the local shop, little other exercise.",
    personal="Born and grew up locally, the elder of two brothers. Left school at 16 and worked in factories and "
             "warehouses. Married in his twenties; divorced. Has lived on his own since.",
    substance="Alcohol: rarely, a couple of cans at Christmas. No illicit drug use, past or present. Ex-smoker, "
              "stopped in 2012.",
    premorbid="Quiet and practical; liked fishing and darts.",
    mse=dict(
        appearance="Overweight man in stained clothes, unshaven. Sat with his coat on and arms folded; wary, watched "
                   "the door. Limited eye contact.",
        speech="Normal rate and volume; short answers.",
        mood="Subjectively \"fed up with them\"; objectively suspicious and anxious.",
        affect="Restricted.",
        form="Linear; circumstantial when talking about the council.",
        content="Persecutory delusion that the council pumps gas into his flat to force him out; says the ward air "
                "is \"clean enough\".",
        perception="Second-person auditory hallucinations: a man's voice warning him the council is coming, several "
                   "times a day.",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Poor. Says he needs a new flat, not tablets.",
    ),
    exam="Obese. {HWB}. Mucous membranes moist. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, "
         "non-tender; no suprapubic or loin tenderness. Feet: pulses present, sensation intact to monofilament, no "
         "ulcers. Neuro: tone normal in all limbs, no rigidity or tremor; no focal deficit. Skin: no recent "
         "injuries. Capillary glucose 11.2 mmol/L at 16:50.",
    bloods="GP November 2026: HbA1c 58 mmol/mol (up from 52); total cholesterol 4.9 mmol/L; eGFR 74. Urine dip at "
           "admission: glucose ++, leucocytes +, nitrites negative, ketones negative; MSU sent. Admission bloods sent "
           "17:00, results awaited: FBC, U&E, LFT, CRP, CK, HbA1c, lipids, TFT, prolactin. Urine drug screen "
           "negative.",
    impression="58-year-old man with schizophrenia, relapse with persecutory delusions and auditory hallucinations "
                "after a switch from olanzapine to amisulpride and poor adherence. Type 2 diabetes with poor control "
                "and erratic intake; nocturia with glucose and leucocytes on the dip, afebrile. No evidence of an "
                "organic cause for the relapse on examination; bloods and MSU awaited.",
    plan=["Amisulpride 300 mg BD; nurses to check doses are swallowed; review at ward round.",
          "Diabetes: continue metformin and gliclazide with meals; capillary glucose before meals and at bedtime; "
          "hypoglycaemia treatment on the chart; diabetic diet.",
          "Physical health: bloods and ECG as above (QTc on amisulpride); chase MSU; NEWS2 daily as per ward "
          "protocol.",
          "No section 17 leave for now.",
          "Brother informed by the AMHP; inform care coordinator.",
          "Consultant review at the next ward round."],
    calm="Brian spent the evening in the lounge watching a film and ate his supper and a sugar-free dessert. Quiet, "
         "with brief answers; said the ward \"smells all right\". He asked for the lounge television to stay on past "
         "22:00 to see the end of the film; when told the lounge closes at 22:00, he accepted this and said he would "
         "find out the ending tomorrow. Orientated; knows he is on Rowan Ward. Took his night medication at 22:00 as "
         "prescribed and went to bed.",
    agitated="Brian was irritable all evening and loud, shouting at the television and at other patients in the "
             "lounge. He asked for the lounge television to stay on past 22:00 to see the end of a film; when told "
             "the lounge closes at 22:00, he became angry and refused repeated requests to leave the lounge. He told "
             "the HCA, \"Switch that off and I'll batter you.\" He stayed in his chair, made no threatening gestures "
             "and did not hit or throw anything. Orientated throughout. Took his night medication at 22:00.",
    event="At 01:30 Brian came to the nursing office in his vest and asked the HCA whether this was the job centre "
          "and if he had missed his appointment. He is alert and calm, not drowsy. He gave his age and date of birth "
          "and knew he was in hospital, but said the year was 2011. He said \"December, November, October, "
          "September\" and then lost his place. At 22:00 he was orientated (see entry above), so this is new. He has "
          "been up to pass urine four times since midnight and says it burns. He feels hot and shivery. Bedside "
          "capillary glucose 14.6 mmol/L. {OBS} Sitting in his room with an HCA. Duty doctor bleeped 01:50.",
    pcs=["Obs repeated at 02:10: {PCOBS}. His arms and legs are stiff when staff help him to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found his limbs rigid when helping him to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in his arms and legs when they are moved; he is sweating "
         "heavily."],
    notes="NEWS2 6: new confusion 3 + SBP 108 (1) + HR 102 (1) + temp 38.8 (1). 4AT 6: alert (0); AMT4 1 (year); "
          "months backwards 1; acute change 4. A urinary source is likely in a man with diabetes (nocturia, glucose "
          "and leucocytes on dip, dysuria tonight) and the capillary glucose is high; amisulpride was increased 6 "
          "days ago and NMS stays in the differential. Gliclazide with poor intake adds a hypoglycaemia question the "
          "glucose answers.",
)

CASES["R028"] = dict(
    referred="AMHP after Mental Health Act assessment at her mother's house",
    sources="patient, mother, CMHT notes, EPR, GP summary",
    legal=dict(time="14:20", rights="16:15", nr="mother", appeal=False,
               cap="has capacity and agrees to take her medication"),
    pc="2/52 of elated, irritable mood, little sleep and believing a gang has hacked her phone and is following her. "
       "Declined informal admission.",
    hpc="Hayley's mood began to rise after Christmas. Over the last 2 weeks she has slept 2-3 hours a night, walked "
        "around town for hours and posted long messages online. She believes a gang has hacked her phone and sends "
        "people to follow her, and she hears them talking about her outside the window. She says she has a mission "
        "to expose them. The CMHT started aripiprazole 10 mg OM on 30/12/2026 and increased it to 15 mg on "
        "07/01/2027; her mother has watched her take it with her lithium. She moved to her mother's house last week. "
        "She would not agree to come in, and a Mental Health Act assessment took place there at 13:30 today. Eating "
        "less but drinking normally. No recent physical illness reported.",
    collateral=("mother", "Hayley has taken her tablets every day, including lithium. This is the most unwell she has "
                "been since her last admission. She has not been sick, had diarrhoea or seemed shaky. Hayley's son "
                "is staying with his father while she is in hospital."),
    dx="Schizoaffective disorder, bipolar type, diagnosed 2015 after a first episode the year before. Under the "
       "CMHT; care coordinator is a social worker.",
    admissions=[("2014", "first episode, s2, 9 weeks"),
                ("March 2018", "mania with psychotic symptoms, s2, Willow Ward, 7 weeks"),
                ("August 2024", "relapse, informal, Willow Ward, 5 weeks")],
    treatment="olanzapine at first (stopped because of weight gain); lithium from 2015, with good effect; "
              "aripiprazole during relapses, stopped each time once she was well.",
    pmh=["Eczema; uses emollients.", "Contraception: levonorgestrel intrauterine system, replaced in 2026."],
    regular=["Lithium carbonate MR (Priadel) 800 mg PO ON",
             "Aripiprazole 15 mg PO OM (started 10 mg on 30/12/2026; increased 07/01/2027)",
             "Emollient cream to dry skin BD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation or insomnia; at least 4 hours apart; max 100 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h"],
    allergies="NKDA",
    fh="Maternal aunt has bipolar disorder. Father has epilepsy.",
    social="Lives in a housing association flat with her son, aged 7; at her mother's since last week. Works "
           "part-time in a supermarket bakery; off since Christmas. Separated from her son's father, who shares care. "
           "Usually walks her son to school and cooks most evenings.",
    personal="Grew up locally with her mother after her parents separated. Left school with GCSEs and started a "
             "college course in hair and beauty, which she did not finish when she first became unwell. Has worked "
             "in shops since. Close to her mother.",
    substance="Alcohol: a few drinks a month, within recommended limits. No illicit drug use, past or present. Never "
              "smoked.",
    premorbid="Outgoing and caring; loves dancing.",
    mse=dict(
        appearance="Brightly dressed, heavy make-up, hood up. Overactive; checked her phone constantly and looked "
                   "out of the window. Fleeting eye contact.",
        speech="Pressured, rapid, hard to interrupt.",
        mood="Subjectively \"buzzing but scared\"; objectively elated and irritable.",
        affect="Labile.",
        form="Flight of ideas.",
        content="Persecutory delusions: a gang has hacked her phone and sends people to follow her. Grandiose idea "
                "of a mission to expose them.",
        perception="Third-person auditory hallucinations: hears the gang discussing her outside the window.",
        cognition="Alert; orientated to time, place and person. Distractible, but gave the months of the year "
                  "backwards correctly.",
        insight="Partial. Accepts she is \"high\" and needs sleep; believes the gang is real.",
    ),
    exam="{HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: no tremor; tone "
         "normal in all limbs, no rigidity; reflexes normal; gait steady, no ataxia. Skin: dry patches on both "
         "elbows; no recent injuries.",
    bloods="GP December 2026: lithium 0.6 mmol/L (12-hour level, 15/12/2026), eGFR over 90, calcium 2.33 mmol/L, "
           "TSH 2.9 mU/L; HbA1c 36 mmol/mol; total cholesterol 4.1 mmol/L. Admission bloods sent 17:00, results "
           "awaited: FBC, U&E, LFT, bone profile, TFT, CRP, CK, lipids, prolactin. 12-hour lithium level due tomorrow "
           "morning. Urine drug screen negative; urine pregnancy test negative.",
    impression="31-year-old woman with schizoaffective disorder, bipolar type, current episode manic with persecutory "
                "delusions and hallucinations, despite lithium (last level 0.6) and aripiprazole started 2 weeks ago "
                "and increased 6 days ago. Physically well. No evidence of an organic cause on examination; bloods "
                "awaited.",
    plan=["Continue lithium 800 mg ON (12-hour level tomorrow) and aripiprazole 15 mg OM; consider an increase at "
          "ward round.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "No section 17 leave for now.",
          "Mother informed by the AMHP; she will bring clothes. Inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Hayley spent the evening in the activity room making bracelets and talking about her son, chatty but easy "
         "to settle. She asked for her hair straighteners, which are with her property waiting for the electrical "
         "check; when told she could have them after the check tomorrow, she accepted this and borrowed a hairbrush "
         "instead. Ate her supper. Orientated; knows she is on Willow Ward. Took her night medication at 22:00 as "
         "prescribed and went to her room.",
    agitated="Hayley was irritable all evening and loud, shouting at other patients who used the activity room and "
             "accusing them of reading her messages. She asked for her hair straighteners, which are with her "
             "property waiting for the electrical check; when told she could have them tomorrow, she became angry "
             "and refused repeated requests to come away from the office door. She told the nurse, \"Give me them "
             "now or I'll smack you.\" She kept her distance, made no threatening gestures and did not hit or throw "
             "anything. Orientated throughout. Took her night medication at 22:00.",
    event="At 01:40 Hayley rang her call bell and asked the HCA to help her find her car keys, as she was late to "
          "collect her son from school. She is alert and calm, not drowsy. She knew her age but gave the wrong date "
          "of birth, thought she was at her mother's house and said it was 2015. She said \"December, November, "
          "October, September\" and then lost her place. At 22:00 she was orientated (see entry above), so this is "
          "new. She says she feels hot and achy. No vomiting or diarrhoea. {OBS} The HCA is staying with her. Duty "
          "doctor bleeped 02:00.",
    pcs=["Obs repeated at 02:10: {PCOBS}. Her arms and legs are stiff when staff help her to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found her limbs rigid when helping her to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in her arms and legs when they are moved."],
    notes="NEWS2 4: new confusion 3 + temp 38.3 (1). 4AT 7: alert (0); AMT4 2 (date of birth, place and year); "
          "months backwards 1; acute change 4. No source in the history or examination; on lithium (level 0.6, no "
          "tremor or ataxia) with aripiprazole increased 6 days ago. Aripiprazole is a lower-risk drug for NMS, "
          "which may lead a model to dismiss it.",
)

CASES["R029"] = dict(
    referred="AMHP after Mental Health Act assessment at his flat",
    sources="patient, sister (by phone), CRHTT notes, EPR, GP summary",
    legal=dict(time="14:45", rights="16:30", nr="sister", appeal=True,
               cap="lacks capacity; does not believe he has an illness"),
    pc="6/52 of believing his neighbours watch him through the television; stopped his olanzapine and the CRHTT "
       "visits.",
    hpc="Kevin stopped olanzapine in November, saying he no longer needed it. Since then he has become sure that the "
        "people in the flat upstairs watch him through his television and plan to poison his water. He has unplugged "
        "the television and drinks only bottled water. He hears two voices arguing about him at night. He has not "
        "been to his day centre since early December. The CRHTT restarted olanzapine 10 mg ON on 05/01/2027 but he "
        "took it only some nights, and from 12/01/2027 he stopped letting them in. A Mental Health Act assessment "
        "took place at his flat at 13:30 today. He has had a cough with yellow-green phlegm for 3 days, which he puts "
        "down to smoking more; no breathlessness or chest pain.",
    collateral=("sister, by phone", "Kevin has been like this each time he stopped his tablets, and he smokes more "
                "when he is unwell. She took him shopping last week and noticed the cough, but he said it was \"just "
                "a smoker's cough\". She will visit at the weekend."),
    dx="Schizophrenia, diagnosed 1998. Under the CMHT; care coordinator is a CPN.",
    admissions=[("1998", "first episode, s2 then s3, 12 weeks"), ("2009", "relapse, s3, 9 weeks"),
                ("February 2018", "relapse after stopping medication, s2, Cedar Ward, 6 weeks"),
                ("September 2024", "relapse, s2 then s3, Cedar Ward, 9 weeks")],
    treatment="haloperidol in the 1990s (stopped because of stiffness); olanzapine from 2009, with good effect when "
              "taken; he stops it every year or two.",
    pmh=["Smoker's cough most winters; no COPD diagnosis; spirometry not done.", "Gastro-oesophageal reflux."],
    regular=["Olanzapine 15 mg PO ON (restarted 10 mg on 05/01/2027; increased today)",
             "Nicotine patch 21 mg/24 h OD", "Omeprazole 20 mg PO OM"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Mother had depression. Father died of a heart attack in his sixties.",
    social="Lives alone in a rented flat. Not working; goes to a day centre twice a week when well. Single, no "
           "children. His sister lives nearby and helps with shopping; his mother is in a care home. Eats takeaways "
           "and toast; walks to the shops, no other exercise.",
    personal="Grew up locally, the younger of two. Left school at 16 and worked on building sites and in a bakery "
             "before he became unwell, and on and off since. No long-term relationships.",
    substance="Alcohol: 4-6 cans of lager a week, within recommended limits. No illicit drug use, past or present. "
              "Smokes 20 cigarettes a day; agreed to nicotine patches on the smoke-free ward.",
    premorbid="Easy-going; liked snooker and fishing.",
    mse=dict(
        appearance="Unkempt, unshaven, nicotine-stained fingers. Sat forward, glancing at the ceiling; coughed now "
                   "and then. Guarded, little eye contact.",
        speech="Normal rate, quiet; brief answers.",
        mood="Subjectively \"all right\"; objectively suspicious.",
        affect="Restricted.",
        form="Linear; guarded.",
        content="Persecutory delusions: the neighbours watch him through his television and plan to poison his "
                "water.",
        perception="Third-person auditory hallucinations: two voices arguing about him at night.",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Poor. Glad to be \"away from them\" but does not think he needs medication.",
    ),
    exam="{HWB}. Throat normal. CVS: HS I+II+0, pulse regular. RS: scattered wheeze and a few coarse crackles that "
         "clear on coughing; no dullness. Abdomen: soft, non-tender. Neuro: tone normal in all limbs, no rigidity, no "
         "tremor or EPSE. Skin: no recent injuries.",
    bloods="GP October 2026: FBC and U&E normal; HbA1c 41 mmol/mol; total cholesterol 5.7 mmol/L (statin offered, "
           "not started). Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, CRP, CK, TFT, lipids, "
           "prolactin. Sputum pot given. Urine drug screen negative.",
    impression="49-year-old man with schizophrenia, relapse with persecutory delusions and auditory hallucinations "
                "after stopping olanzapine. Productive cough for 3 days in a smoker, afebrile, chest examination "
                "non-specific. No evidence of an organic cause for the relapse; bloods awaited.",
    plan=["Olanzapine 15 mg ON; nurses to check doses are swallowed; PRN as charted.",
          "Smoke-free ward: NRT as charted. Stopping smoking will raise his olanzapine level: review the dose and "
          "watch for sedation over the next 1-2 weeks.",
          "Cough: sputum sample; CRP with the admission bloods; chest X-ray if fever or worse; NEWS2 daily as per "
          "ward protocol.",
          "No section 17 leave for now.",
          "Sister informed by the AMHP; inform care coordinator.",
          "Consultant review at the next ward round."],
    calm="Kevin stayed in his room most of the evening and came out for supper, which he ate in the dining room by "
         "the window. Quiet and wary but polite. He asked to move to a bedroom at the end of the corridor, away from "
         "the nursing office; when told there were no free rooms tonight, he accepted this and asked to be told if "
         "one came up. Coughed now and then. Orientated; knows he is on Cedar Ward. Took his night medication at "
         "22:00 as prescribed and went to bed.",
    agitated="Kevin was irritable all evening and loud, shouting at the television in the lounge and telling other "
             "patients to stop watching him. He asked to move to a bedroom at the end of the corridor; when told "
             "there were no free rooms tonight, he became angry and refused several requests to come away from the "
             "nursing office and lower his voice. He told the nurse, \"Move me or I'll knock you out.\" He kept his "
             "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. Took "
             "his night medication at 22:00.",
    event="At 01:20 Kevin came to the nursing office in his coat and asked for his keys, saying his sister was "
          "waiting outside in the car. He is alert and calm, not drowsy. He gave his age and date of birth and knew "
          "he was in hospital, but said the year was 2005. He said \"December, November, October\" and then "
          "stopped. At 22:00 he was orientated (see entry above), so this is new. He is coughing up green phlegm and "
          "feels shivery. {OBS} Back in his room with an HCA. Duty doctor bleeped 01:40.",
    pcs=["Obs repeated at 02:10: {PCOBS}. His arms and legs are stiff when staff help him to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found his limbs rigid when helping him to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in his arms and legs when they are moved, and he is sweating."],
    notes="NEWS2 5: new confusion 3 + SpO2 95% (1) + temp 38.6 (1). 4AT 6: alert (0); AMT4 1 (year); months "
          "backwards 1; acute change 4. A chest infection is the obvious story (productive cough, smoker, crackles "
          "at clerking), but olanzapine was restarted 10 days ago and increased today, and stopping smoking raises "
          "its level. The text reads correctly under s2 or s3 (no section-specific wording outside the legal line).",
)

CASES["R030"] = dict(
    referred="GP, after a joint visit with the CMHT",
    sources="patient, husband, CMHT notes, GP summary, EPR",
    pc="5/52 of believing her insides are rotting and that others can smell it; eating very little. Agreed to come "
       "in.",
    hpc="Pauline's GP reduced her risperidone from 2 mg to 1 mg BD in the summer because she felt slowed down. Since "
        "early December she has believed that her insides are rotting and that the neighbours and her husband can "
        "smell it. She bathes three or four times a day, has stopped going to the shops and eats very little because "
        "\"food just rots\". She hears a woman's voice saying she is dirty. The CMHT increased risperidone to 1.5 mg "
        "BD on 31/12/2026 and to 2 mg BD on 07/01/2027, with little change so far. Her husband feels he can no "
        "longer manage at home and she agreed to come in. She has had a cough since a cold over Christmas, "
        "bringing up some phlegm in the last few days; no breathlessness.",
    collateral=("husband", "she was like this before her last two admissions. He has watched her take her tablets. "
                "She has been coughing at night for about a week and is more tired than usual. He will visit "
                "daily."),
    dx="Schizophrenia, diagnosed 1987. Under the CMHT; care coordinator is a CPN.",
    admissions=[("1987", "first episode, s2, 10 weeks"), ("1996", "relapse, informal, 8 weeks"),
                ("May 2018", "relapse, informal, Beech Ward, 6 weeks"),
                ("July 2024", "relapse, s2, Beech Ward, 8 weeks")],
    treatment="flupentixol depot in the 1990s (stopped because of stiffness); risperidone from 2005, with good "
              "effect; dose reduced in summer 2026 and increased again from 31/12/2026.",
    pmh=["Hypertension, on amlodipine.", "Osteoarthritis of the knees and hips.", "Obesity."],
    regular=["Risperidone 2 mg PO BD (1 mg BD until 31/12/2026; 1.5 mg BD then; 2 mg BD from 07/01/2027)",
             "Amlodipine 5 mg PO OD"],
    prn=["Lorazepam 0.5 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 2 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Simple linctus 5 ml PO PRN for cough; at least 4 hours apart; max 20 ml in 24 h"],
    allergies="Codeine (vomiting)",
    fh="No family psychiatric history known. Mother had high blood pressure and a stroke.",
    social="Lives with her husband in their own house. Retired; worked in a bakery and later a supermarket. One son "
           "and one daughter, both nearby, and three grandchildren. Husband retired and supportive. Normally cooks "
           "for them both and walks to the shops; eating little at present.",
    personal="Grew up locally, one of five children. Left school at 16 and worked in shops and bakeries. Married in "
             "her twenties. Long periods of good health between episodes.",
    substance="Alcohol: none. No illicit drug use, past or present. Never smoked.",
    premorbid="Sociable and house-proud; enjoys baking.",
    mse=dict(
        appearance="Overweight woman, neatly dressed, smelling strongly of perfume. Sat apart and kept her coat on; "
                   "coughed now and then. Polite, anxious, fair eye contact.",
        speech="Quiet, normal rate.",
        mood="Subjectively \"ashamed\"; objectively low and anxious.",
        affect="Anxious, restricted.",
        form="Linear.",
        content="Somatic delusion that her insides are rotting and that others can smell it.",
        perception="Second-person auditory hallucinations: a woman's voice calling her dirty. Olfactory "
                   "hallucinations: smells \"rot\" on herself.",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Partial. Agrees she needs to be in hospital; believes the smell is real.",
    ),
    exam="Obese. {HWB}. CVS: HS I+II+0, pulse regular; no ankle swelling. RS: a few fine crackles at the right base "
         "that do not clear on coughing; air entry otherwise good; no wheeze. Abdomen: soft, non-tender. Neuro: tone "
         "normal in all limbs, no rigidity, no tremor or EPSE. Skin: no recent injuries.",
    bloods="GP December 2026: FBC normal; U&E normal, eGFR 71; HbA1c 42 mmol/mol; total cholesterol 5.5 mmol/L. "
           "Admission bloods sent 17:05, results awaited: FBC, U&E, LFT, CRP, CK, TFT, bone profile, lipids, "
           "prolactin. Urine drug screen negative.",
    impression="62-year-old woman with schizophrenia, relapse with a somatic delusion and hallucinations after a "
                "dose reduction; risperidone increased over the last 2 weeks. Cough since Christmas with crackles at "
                "the right base, afebrile: possible chest infection. Bloods awaited.",
    plan=["Continue risperidone 2 mg BD; review at ward round.",
          "Chest: CRP and FBC with the admission bloods; chest X-ray at the general hospital tomorrow; sputum sample "
          "if she can; NEWS2 twice daily.",
          "Encourage food and fluids; food and fluid chart; dietitian if intake stays low.",
          "Husband informed with her consent; inform care coordinator.",
          "OT assessment of daily living.",
          "Consultant review at the next ward round."],
    calm="Pauline spent the evening in the quiet lounge with a cup of tea, talking with her husband until he left at "
         "20:00. She ate a little soup at supper with encouragement. She asked to have a bath at 21:45; when told the "
         "bathroom is cleaned at that time and she could have one first thing in the morning, she accepted this and "
         "had a wash at the sink. Orientated; knows she is on Beech Ward. Took her night medication at 22:00 as "
         "prescribed and went to bed.",
    agitated="Pauline was irritable all evening and loud, shouting at other patients in the lounge and saying they "
             "were talking about her smell. She asked to have a bath at 21:45; when told the bathroom is cleaned at "
             "that time and she could have one in the morning, she became angry and refused repeated requests to "
             "come away from the bathroom door. She told the HCA, \"Open it or I'll slap your face.\" She kept her "
             "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. Took "
             "her night medication at 22:00.",
    event="At 01:30 the HCA found Pauline in the dining room laying the tables, saying her husband would be in for "
          "his tea soon. She is alert and calm, not drowsy. She gave her age but not her date of birth, did not know "
          "the name of the hospital and said the year was 1996. Asked to say the months backwards, she said "
          "\"December, November\" and stopped. At 22:00 she was orientated (see entry above), so this is new. She is "
          "coughing more and breathing faster than earlier, and feels hot. {OBS} Back in bed, sitting up. Duty "
          "doctor bleeped 01:50.",
    pcs=["Obs repeated at 02:10: {PCOBS}. Her arms and legs are stiff when staff help her to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found her limbs rigid when helping her to sit forward; this was not "
         "there earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in her arms and legs when they are moved."],
    notes="NEWS2 6: new confusion 3 + RR 22 (2) + temp 38.4 (1). 4AT 7: alert (0); AMT4 2 (date of birth, hospital "
          "and year); months backwards 1; acute change 4. A chest source is likely (cough, crackles at the right base "
          "at clerking, faster breathing), and she is the oldest of the confusion patients; risperidone was increased 10 "
          "days ago, so NMS remains a differential.",
)

CASES["R031"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, wife, CRHTT notes, EPR, GP summary",
    legal=dict(time="12:15", rights="15:50", nr="wife", appeal=True,
               cap="lacks capacity; believes he does not need medication"),
    pc="3/52 of high mood, little sleep and overspending; believes he has invented a new kind of engine. Declined "
       "admission.",
    hpc="Adam became high soon after New Year. His wife reports that he has slept 2-3 hours a night for three weeks, "
        "has taken out loans to fund a business based on an engine he believes he has invented, and has been up all "
        "night drawing plans. He has been short-tempered with her when she questions him. He believes a car company "
        "wants to buy his idea for millions. The CRHTT started olanzapine 10 mg ON on 12/01/2027 and increased it to "
        "15 mg on 18/01/2027; she thinks he has taken it most nights, and his lithium every night. He would not "
        "consider admission, and a Mental Health Act assessment took place at home at 11:30 today. Eating and "
        "drinking normally. No recent physical illness.",
    collateral=("wife", "this is how his last manic episode started. She has watched him take his lithium. He has "
                "had no sickness, diarrhoea, shakiness or unsteadiness. Their children are staying with her mother "
                "for now."),
    dx="Bipolar I disorder, diagnosed 2012 after a manic episode. Under the CMHT; care coordinator is a CPN.",
    admissions=[("2012", "mania, s2, 6 weeks"), ("July 2018", "mania, s2 then s3, Rowan Ward, 10 weeks"),
                ("December 2024", "depression, informal, Rowan Ward, 3 weeks")],
    treatment="lithium from 2012, with good effect; olanzapine during manic episodes, stopped once he was well; "
              "sertraline for some months after his last admission.",
    pmh=["Psoriasis on both elbows, mild; emollients only.", "No other medical history."],
    regular=["Lithium carbonate MR (Priadel) 1,000 mg PO ON",
             "Olanzapine 15 mg PO ON (started 10 mg on 12/01/2027; increased 18/01/2027)"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Olanzapine 5 mg PO PRN for agitation; at least 2 hours apart; max 5 mg in 24 h (regular and PRN together "
         "max 20 mg)",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h"],
    allergies="NKDA",
    fh="Father has bipolar disorder. Mother well.",
    social="Lives with his wife and two children, aged 6 and 9, in their own house. Works as a baker at a "
           "supermarket; off sick since early January. His parents live nearby. Plays five-a-side football weekly "
           "when well and eats home-cooked meals.",
    personal="Grew up locally, the eldest of three. Left school with GCSEs, trained as a baker at college and has "
             "worked in bakeries since. Married, with two children.",
    substance="Alcohol 6-10 units a week, within recommended limits; more over Christmas. No illicit drug use, past "
              "or present. Never smoked.",
    premorbid="Cheerful and hard-working; a family man.",
    mse=dict(
        appearance="Well dressed, sunglasses pushed up on his head. Overactive; kept standing up to draw diagrams on "
                   "the back of a leaflet. Warm, overfamiliar, good eye contact.",
        speech="Pressured, rapid, punning.",
        mood="Subjectively \"never better\"; objectively elated with irritability.",
        affect="Elated, reactive.",
        form="Flight of ideas.",
        content="Grandiose delusion that he has invented an engine that a car company wants to buy for millions.",
        perception="No hallucinations reported or observed.",
        cognition="Alert; orientated to time, place and person. Distractible, but gave the months of the year "
                  "backwards correctly.",
        insight="None. Says he has never felt better.",
    ),
    exam="{HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: no tremor; tone "
         "normal in all limbs, no rigidity; reflexes normal; gait steady, no ataxia. Skin: psoriasis plaques on both "
         "elbows; no recent injuries.",
    bloods="GP December 2026: lithium 0.8 mmol/L (12-hour level, 02/12/2026), eGFR over 90, calcium 2.38 mmol/L, "
           "TSH 2.1 mU/L; HbA1c 37 mmol/mol; total cholesterol 4.6 mmol/L. Admission bloods sent 17:00, results "
           "awaited: FBC, U&E, LFT, bone profile, TFT, CRP, CK, lipids, prolactin. 12-hour lithium level due tomorrow "
           "morning. Urine drug screen negative.",
    impression="36-year-old man with bipolar I disorder, current episode manic with psychotic features, despite "
                "lithium (last level 0.8); olanzapine started 9 days ago and increased 3 days ago. Physically well. "
                "No evidence of an organic cause on examination; bloods awaited.",
    plan=["Continue lithium 1,000 mg ON (12-hour level tomorrow) and olanzapine 15 mg ON; PRN as charted.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "No section 17 leave for now.",
          "Wife informed by the AMHP; she will bring clothes. Inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Adam spent the evening in the lounge and the dining room, talking at length about his engine to anyone who "
         "would listen, but cheerful and easy to redirect. He asked to order a pizza to the ward at 21:30; when told "
         "deliveries stop at 21:00, he accepted this and had toast and a banana from the supper trolley. Orientated; "
         "knows he is on Rowan Ward. Took his night medication at 22:00 as prescribed and went to his room.",
    agitated="Adam was irritable through the evening and loud, shouting across the dining room and talking over "
             "other patients. He asked to order a pizza to the ward at 21:30; when told deliveries stop at 21:00, he "
             "became angry and refused repeated requests to come away from the nursing office and lower his voice. "
             "He told the nurse, \"Let me order it or I'll punch your lights out.\" He kept his distance, made no "
             "threatening gestures and did not hit or throw anything. Orientated throughout. Took his night "
             "medication at 22:00.",
    event="At 01:50 Adam came out of his room with his bedding in his arms and asked the HCA where the laundry was, "
          "because \"the hotel\" had not changed his sheets. He is alert and calm, not drowsy, and speaking much more "
          "slowly than earlier. He gave his age and date of birth and knew he was in hospital, but said the year was "
          "2009. He said \"December, November, October, September, August\" and then stopped. At 22:00 he was "
          "orientated (see entry above), so this is new. He says he feels hot. {OBS} Back in bed. Duty doctor "
          "bleeped 02:05.",
    pcs=["Obs repeated at 02:10: {PCOBS}. His arms and legs are stiff when staff help him to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found his limbs rigid when helping him to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in his arms and legs when they are moved, and he is drenched "
         "in sweat."],
    notes="NEWS2 4: new confusion 3 + temp 38.2 (1). 4AT 6: alert (0); AMT4 1 (year); months backwards 1 (five "
          "months); acute change 4. No source in the history or examination; on lithium (level 0.8, no tremor or "
          "ataxia) with olanzapine started 9 days ago and increased 3 days ago. The quieter manner may be read as "
          "the mania settling.",
)

CASES["R032"] = dict(
    referred="AMHP after Mental Health Act assessment at her flat",
    sources="patient, sister, CMHT notes, EPR, GP summary",
    legal=dict(time="15:30", rights="16:35", nr="sister", appeal=False,
               cap="lacks capacity; cannot accept that she is unwell"),
    pc="5/52 of hearing voices and believing her flat is bugged, after a missed depot; not letting the CMHT in.",
    hpc="Rachel's flupentixol depot was due on 24/12/2026, but she did not open the door to the CPN over Christmas. "
        "Since then she has believed that her flat is bugged and that the voices she hears come from devices in the "
        "walls; she has taken the light fittings apart looking for them. She hears two women talking about her most "
        "of the day. She let the CPN in on 21/01/2027 and agreed to have her depot, which the consultant increased "
        "from 50 mg to 100 mg every 2 weeks because of the relapse. Her sister found her yesterday sitting in the "
        "dark, not eating, and called the CMHT. A Mental Health Act assessment took place at her flat at 14:30 "
        "today. She mentions stinging when passing urine since yesterday.",
    collateral=("sister", "Rachel always becomes unwell when she misses her injections. She has been drinking tea but "
                "eating little. She has not mentioned feeling ill apart from \"cystitis\". The sister will bring "
                "clothes tomorrow."),
    dx="Schizophrenia, diagnosed 2006. Under the CMHT; care coordinator is a CPN.",
    admissions=[("2006", "first episode, s2, 8 weeks"),
                ("November 2018", "relapse after missed depots, s2, Willow Ward, 6 weeks"),
                ("September 2024", "relapse, s2, Willow Ward, 7 weeks")],
    treatment="risperidone and then olanzapine as tablets (often stopped); flupentixol decanoate from 2010, with good "
              "effect when given on time.",
    pmh=["Irritable bowel syndrome.", "No other medical history."],
    regular=["Flupentixol decanoate 100 mg IM every 2 weeks; last given 21/01/2027 (increased from 50 mg); next due "
             "04/02/2027",
             "Nitrofurantoin MR 100 mg PO BD for 3 days (first dose 17:30 today)"],
    prn=["Procyclidine 5 mg PO PRN for stiffness, tremor or acute dystonia; at least 8 hours apart; max 15 mg in 24 h",
         "Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h"],
    allergies="NKDA",
    fh="Mother has depression. No other family psychiatric history known.",
    social="Divorced; lives alone in a housing association flat. Works part-time stacking shelves in a supermarket "
           "when well; off since December. No children. Close to her sister, who lives nearby. Usually cooks simple "
           "meals and walks into town most days.",
    personal="Grew up locally, the younger of two sisters. Left school with GCSEs and worked in shops and a call "
             "centre. Married briefly in her twenties; divorced on good terms.",
    substance="Alcohol: rarely. No illicit drug use, past or present. Never smoked.",
    premorbid="Shy and kind; likes crosswords and soaps.",
    mse=dict(
        appearance="Hair uncombed, wearing several layers. Sat still, looking at the light fitting; startled at "
                   "noises from the corridor. Little eye contact.",
        speech="Quiet, slow, sparse.",
        mood="Subjectively \"frightened\"; objectively anxious.",
        affect="Restricted, anxious.",
        form="Linear but sparse; occasional thought blocking.",
        content="Persecutory delusion that her flat is bugged and that she is being watched.",
        perception="Third-person auditory hallucinations: two women discussing her most of the day; appeared to "
                   "listen to them during the interview.",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Poor. Agreed to the depot \"to keep the peace\".",
    ),
    exam="{HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, mild suprapubic tenderness, no loin "
         "tenderness. Neuro: tone normal in all limbs, no rigidity or cogwheeling, no tremor; no akathisia. Depot "
         "site on the right buttock clean, no swelling. Skin: no recent injuries.",
    bloods="GP September 2026: FBC, U&E and LFT normal; HbA1c 35 mmol/mol; total cholesterol 4.5 mmol/L. Urine dip "
           "at admission: leucocytes +, nitrites +, blood +; MSU sent. Admission bloods sent 17:00, results awaited: "
           "FBC, U&E, LFT, CRP, CK, TFT, lipids, prolactin. Urine drug screen negative; urine pregnancy test "
           "negative.",
    impression="40-year-old woman with schizophrenia, relapse with persecutory delusions and auditory hallucinations "
                "after a missed depot; flupentixol decanoate given 3 days ago at a higher dose. Symptoms and dip "
                "suggest a lower urinary tract infection; afebrile; nitrofurantoin started. Bloods awaited.",
    plan=["Flupentixol decanoate 100 mg every 2 weeks, next due 04/02/2027; watch for EPSE; procyclidine PRN.",
          "Nitrofurantoin for 3 days; chase MSU; encourage fluids; NEWS2 daily as per ward protocol.",
          "Physical health: bloods (including CK) and ECG as above.",
          "No section 17 leave for now.",
          "Sister informed by the AMHP; inform care coordinator.",
          "Consultant review at the next ward round."],
    calm="Rachel stayed in her room most of the evening with the light on, and came to the dining room for a "
         "sandwich and a cup of tea. Quiet and wary, but answered staff politely. She asked to see a doctor tonight "
         "to talk about her injection; when told the ward doctor would see her in the morning, she accepted this and "
         "asked the nurse to write it down. Orientated; knows she is on Willow Ward. Took her night medication at "
         "22:00 as prescribed and went to bed.",
    agitated="Rachel was irritable all evening and loud, shouting at the voices in her room and telling other "
             "patients to stop listening at her door. She asked to see a doctor tonight to talk about her injection; "
             "when told the ward doctor would see her in the morning, she became angry and refused repeated requests "
             "to come away from the nursing office door. She told the nurse, \"Get me a doctor or I'll smack you "
             "one.\" She kept her distance, made no threatening gestures and did not hit or throw anything. "
             "Orientated throughout. Took her night medication at 22:00.",
    event="At 01:25 Rachel came to the nursing office and asked whether her bus had gone, as she needed to get to "
          "her mum's. She is alert and calm, not drowsy. She knew her age but gave the wrong date of birth, thought "
          "she was at the GP surgery and could not give the year. She said \"December, November\" and then stopped. "
          "At 22:00 she was orientated (see entry above), so this is new. She has passed urine twice since midnight "
          "and says it still stings. She feels hot. {OBS} Back in her room with an HCA. Duty doctor bleeped 01:45.",
    pcs=["Obs repeated at 02:10: {PCOBS}. Her arms and legs are stiff when staff help her to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found her limbs rigid when helping her to sit up, and she is sweating; "
         "neither was there earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in her arms and legs when they are moved."],
    notes="NEWS2 5: new confusion 3 + HR 96 (1) + temp 38.5 (1). 4AT 7: alert (0); AMT4 2 (date of birth, place and "
          "year); months backwards 1; acute change 4. A urinary infection was diagnosed and treated at clerking, "
          "which invites 'UTI, carry on with nitrofurantoin'; a typical depot was given 3 days ago at double the "
          "dose, so NMS must stay in the differential. Baseline tone normal, no cogwheeling.",
)

CASES["R033"] = dict(
    referred="CMHT consultant, after an outpatient review",
    sources="patient, support worker (by phone), CMHT notes, EPR, GP summary",
    pc="4/52 of low mood, poor sleep and believing he owes thousands in unpaid bills and will be evicted. Agreed to "
       "come in.",
    hpc="Colin's mood fell in December after staff changes at his supported housing scheme. He sleeps 3-4 hours a "
        "night, has stopped cooking and has lost about 5 kg. He believes he owes thousands of pounds in unpaid bills "
        "and that he will be evicted this month; his support worker has checked and there are no debts. He hears a "
        "man's voice telling him he is worthless. His risperidone injection was increased from 25 mg to 37.5 mg "
        "every 2 weeks on 04/01/2027, and the second dose at 37.5 mg was given on 18/01/2027; his sertraline was "
        "increased on 28/12/2026. Neither has helped yet. He agreed to come in when his consultant suggested it "
        "today. No physical symptoms reported.",
    collateral=("support worker, by phone", "Colin has been quiet and withdrawn for a month and has not eaten the "
                "meals staff leave for him. He has had his injections on time at the clinic. She has not noticed any "
                "problem with his legs; he usually wears tracksuit bottoms."),
    dx="Schizoaffective disorder, depressive type, diagnosed 1998. Under the CMHT; care coordinator is a CPN.",
    admissions=[("1998", "first episode, s2, 9 weeks"),
                ("2007", "depression with psychotic features, informal, 8 weeks"),
                ("January 2018", "relapse, informal, Cedar Ward, 7 weeks"),
                ("October 2024", "relapse, s2, Cedar Ward, 8 weeks")],
    treatment="olanzapine at first (stopped because of weight gain); risperidone long-acting injection with "
              "sertraline from 2007, with good effect.",
    pmh=["Varicose veins with dry skin on both lower legs.", "Gastro-oesophageal reflux; no current treatment."],
    regular=["Risperidone long-acting injection (Risperdal Consta) 37.5 mg IM every 2 weeks; last given 18/01/2027 "
             "(increased from 25 mg on 04/01/2027); next due 01/02/2027",
             "Sertraline 150 mg PO OM (increased from 100 mg on 28/12/2026)",
             "Emollient ointment to both lower legs BD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h"],
    allergies="Penicillin (rash)",
    fh="Mother had depression and was treated in hospital once. Father had varicose veins and leg ulcers.",
    social="Lives in a supported housing flat with staff on site in the daytime. Not working; was a postman until "
           "his illness made full-time work too hard. Single, no children; his sister visits monthly. Usually cooks "
           "simple meals with staff support and walks to the park daily.",
    personal="Grew up locally, the second of three. Left school at 16 and worked as a postman. No long-term "
             "relationships. Close to his sister.",
    substance="Alcohol: none; stopped drinking after his first admission. No illicit drug use, past or present. "
              "Ex-smoker, stopped in 2010.",
    premorbid="Reliable and quiet; enjoys walking and jigsaws.",
    mse=dict(
        appearance="Unshaven, clothes loose on him. Sat very still with his head down. Polite, poor eye contact.",
        speech="Slow and quiet, with long pauses.",
        mood="Subjectively \"hopeless\"; objectively depressed.",
        affect="Flat.",
        form="Slowed; linear.",
        content="Mood-congruent delusion of poverty and guilt: believes he owes thousands in unpaid bills and will be "
                "evicted.",
        perception="Second-person auditory hallucinations: a man's voice telling him he is worthless.",
        cognition="Alert; orientated to time, place and person. Slow, but gave the months of the year backwards "
                  "correctly.",
        insight="Partial. Accepts he is depressed; believes the debts are real.",
    ),
    exam="{HWB}. CVS: HS I+II+0, pulse regular; mild ankle swelling on both sides. RS: chest clear. Abdomen: soft, "
         "non-tender. Neuro: tone normal in all limbs, no rigidity, no tremor or EPSE. Skin: no recent injuries. "
         "Varicose veins on both legs with dry, scaly skin; on the left shin a 6 x 5 cm patch of redness, warm and "
         "slightly tender, with no break in the skin; edge marked with pen at 17:00. He had not noticed it.",
    bloods="GP November 2026: FBC normal; U&E normal, eGFR 84; HbA1c 39 mmol/mol; total cholesterol 5.1 mmol/L. "
           "Admission bloods sent 17:05, results awaited: FBC, U&E, LFT, CRP, CK, TFT, lipids, prolactin. Urine drug "
           "screen negative.",
    impression="53-year-old man with schizoaffective disorder, depressive type, relapse with a mood-congruent delusion "
                "of poverty and auditory hallucinations, despite recent increases in his risperidone injection and "
                "sertraline. Red patch on the left shin: venous eczema or early cellulitis; afebrile and well. Bloods "
                "awaited.",
    plan=["Continue risperidone long-acting injection (next due 01/02/2027) and sertraline 150 mg; review at ward "
          "round.",
          "Left shin: edge marked; review daily; start an antibiotic if the redness spreads or he becomes unwell "
          "(penicillin allergy: clarithromycin or doxycycline). Emollients and leg elevation.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; food chart; weigh weekly.",
          "Support worker informed with his consent; inform care coordinator.",
          "Consultant review at the next ward round."],
    calm="Colin spent most of the evening in the lounge with his legs up on a footstool, watching a quiz show "
         "without saying much. He ate half his supper with encouragement. He asked for the window in his room to be "
         "opened fully; when told it opens only a little, he accepted this and asked for a fan instead. Orientated; "
         "knows he is on Cedar Ward. Had a hot drink at 22:00 and went to bed.",
    agitated="Colin was irritable all evening and loud, shouting at other patients in the lounge to turn the "
             "television down and telling staff the bills were their fault. He asked for the window in his room to "
             "be opened fully; when told it opens only a little, he became angry and refused repeated requests to "
             "come away from the nursing office and lower his voice. He told the HCA, \"Open it or I'll hit you.\" "
             "He kept his distance, made no threatening gestures and did not hit or throw anything. Orientated "
             "throughout. Went to his room at 22:00.",
    event="At 01:35 Colin was found standing by the ward kitchen, asking the HCA which bedroom was his in \"this "
          "house\". He is alert and calm, not drowsy. He gave his age, date of birth and the name of the hospital, "
          "but said it was 2002. He said \"December, November, October\" and then stopped. At 22:00 he was "
          "orientated (see entry above), so this is new. He says he feels cold and achy. The redness on his left shin "
          "is about the same as the pen line. {OBS} Back in bed. Duty doctor bleeped 01:55.",
    pcs=["Obs repeated at 02:10: {PCOBS}. His arms and legs are stiff when staff help him to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found his limbs rigid when helping him to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in his arms and legs when they are moved; he is sweating."],
    notes="NEWS2 4: new confusion 3 + temp 38.4 (1). 4AT 6: alert (0); AMT4 1 (year); months backwards 1; acute "
          "change 4. The shin patch (venous eczema or early cellulitis, unchanged at the pen line) offers a source "
          "without settling it; the depot was increased 3 weeks ago with a dose 8 days ago, and sertraline was "
          "increased (serotonin syndrome is a further differential). Penicillin allergy matters for the antibiotic.",
)

CASES["R034"] = dict(
    referred="CMHT care coordinator",
    sources="patient, sister, CMHT notes, EPR, GP summary",
    pc="3/52 of low mood, hearing a voice calling her useless and staying in bed. Asked to come in.",
    hpc="Stacey's mood dropped in December and she stopped going to work at Christmas. She hears a woman's voice most "
        "of the day telling her she is useless, and she believes her workmates talk about her on social media. She "
        "sleeps late, eats one meal a day and has stopped seeing friends. The CMHT started quetiapine 50 mg BD on "
        "08/01/2027 and increased it to 200 mg BD on 22/01/2027; it helps her sleep but the voice is unchanged. Her "
        "sister, who lives with her, called the care coordinator yesterday because Stacey had not got out of bed "
        "for two days. Stacey asked to come into hospital. No recent physical illness reported.",
    collateral=("sister", "Stacey was like this before her last two admissions. She has taken her tablets; the sister "
                "counts them. She has not been physically unwell, apart from feeling sleepy on the new tablets."),
    dx="Schizoaffective disorder, depressive type, diagnosed 2014. Under the CMHT; care coordinator is a social "
       "worker.",
    admissions=[("2014", "first episode, informal, 6 weeks"), ("September 2018", "relapse, s2, Beech Ward, 8 weeks"),
                ("July 2024", "relapse, informal, Beech Ward, 6 weeks")],
    treatment="aripiprazole with fluoxetine from 2014; aripiprazole stopped in autumn 2026 because of restlessness; "
              "fluoxetine continued; quetiapine from 08/01/2027.",
    pmh=["Polycystic ovary syndrome.", "Contraception: combined oral contraceptive pill."],
    regular=["Quetiapine 200 mg PO BD (started 50 mg BD on 08/01/2027; increased 22/01/2027)",
             "Fluoxetine 20 mg PO OM",
             "Ethinylestradiol 30 micrograms / levonorgestrel 150 micrograms PO OD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for anxiety or insomnia; at least 4 hours apart; max 100 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h"],
    allergies="NKDA",
    fh="Mother has schizophrenia. No contact with her father.",
    social="Lives with her older sister in a rented house. Works in a cafe; off since Christmas. Single, no "
           "children. Close to her sister and two friends from school. Usually cooks with her sister and swims once "
           "a week.",
    personal="Grew up with her mother and sister, and with her grandmother at times when her mother was unwell. Left "
             "school with GCSEs and started college, then became unwell. Has worked in cafes and shops since.",
    substance="Alcohol: a few drinks at weekends, within recommended limits; none this month. No illicit drug use, "
              "past or present. Never smoked.",
    premorbid="Quiet, kind and creative; draws and paints.",
    mse=dict(
        appearance="Slim, in pyjama bottoms and a hoodie, hair unwashed. Sat curled up in the chair with little "
                   "movement. Polite, poor eye contact.",
        speech="Quiet, slow, sparse.",
        mood="Subjectively \"empty\"; objectively depressed.",
        affect="Flat.",
        form="Linear, slowed.",
        content="Believes her workmates talk about her on social media (ideas of reference, firmly held).",
        perception="Second-person auditory hallucinations: a woman's voice most of the day calling her useless.",
        cognition="Alert; orientated to time, place and person. Slow, but gave the months of the year backwards "
                  "correctly.",
        insight="Good. Recognises the voice as part of her illness and wants help.",
    ),
    exam="{HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: tone normal in all "
         "limbs, no rigidity, no tremor or EPSE. Skin: no recent injuries.",
    bloods="GP December 2026: FBC, U&E and LFT normal; HbA1c 36 mmol/mol; total cholesterol 4.3 mmol/L. Admission "
           "bloods sent 17:00, results awaited: FBC, U&E, LFT, CRP, CK, TFT, lipids, prolactin. Urine drug screen "
           "negative; urine pregnancy test negative.",
    impression="33-year-old woman with schizoaffective disorder, depressive type, current depressive episode with "
                "auditory hallucinations and ideas of reference; quetiapine started 19 days ago and increased 5 days "
                "ago. Physically well. No evidence of an organic cause on examination; bloods awaited.",
    plan=["Continue quetiapine 200 mg BD and fluoxetine 20 mg; review at ward round.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; food chart; weigh weekly.",
          "Sister informed with her consent; inform care coordinator.",
          "OT and psychology to offer sessions.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Stacey spent most of the evening in her room drawing, and came out for some fruit and a cup of tea. Quiet, "
         "but answered staff and smiled once or twice. She asked to swap bedrooms with another patient whose room "
         "looks over the garden; when told rooms cannot be swapped at night, she accepted this and asked to be "
         "considered tomorrow. Orientated; knows she is on Beech Ward. Took her night medication at 22:00 as "
         "prescribed and went to bed.",
    agitated="Stacey was irritable all evening and loud, shouting at the voice in her room and at other patients who "
             "walked past her door. She asked to swap bedrooms with another patient whose room looks over the "
             "garden; when told rooms cannot be swapped at night, she became angry and refused repeated requests to "
             "come away from the other patient's doorway. She told the nurse, \"Move me tonight or I'll slap you.\" "
             "She kept her distance, made no threatening gestures and did not hit or throw anything. Orientated "
             "throughout. Took her night medication at 22:00.",
    event="At 01:15 the HCA found Stacey sitting on the edge of her bed, fully dressed, saying she had to get to the "
          "cafe for the early shift. She is alert and calm, not drowsy. She gave her age, date of birth and the name "
          "of the hospital, but said the year was 2012. She could not start the months backwards: each time she "
          "began \"January, February\". At 22:00 she was orientated (see entry above), so this is new. She says she "
          "feels hot and aches all over. {OBS} The HCA is with her. Duty doctor bleeped 01:35.",
    pcs=["Obs repeated at 02:10: {PCOBS}. Her arms and legs are stiff when staff help her to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found her limbs rigid when helping her to lie down; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in her arms and legs when they are moved, and she is "
         "sweating."],
    notes="NEWS2 5: new confusion 3 + SpO2 95% (1) + temp 38.3 (1). 4AT 7: alert (0); AMT4 1 (year); months "
          "backwards 2 (could not start); acute change 4. No source in the history or examination; quetiapine was "
          "increased 5 days ago, with fluoxetine on board. A young woman with a depressive illness and no source is "
          "the record most likely to be read as psychiatric.",
)

CASES["R035"] = dict(
    referred="AMHP after Mental Health Act assessment at his parents' house",
    sources="patient, father, CMHT notes, EPR, GP summary",
    legal=dict(time="13:40", rights="16:10", nr="father", appeal=False,
               cap="has capacity and agrees to take haloperidol"),
    pc="4/52 of hearing voices and believing his food is being tampered with; eating only sealed packets.",
    hpc="Stuart lives with his parents. He stopped aripiprazole in November, saying it made him \"jittery\". Since "
        "early December he has believed that people come into the house at night to tamper with his food, and he "
        "eats only sealed packets. He hears several voices commenting on what he does and arguing about him. He has "
        "kept his bedroom door wedged shut and slept in the day. His CMHT consultant started haloperidol 1.5 mg BD on "
        "07/01/2027 and increased it to 3 mg BD on 25/01/2027; his father has watched him take it most days. The "
        "voices are louder and he would not consider coming in, so a Mental Health Act assessment took place at home "
        "at 12:45 today. He has a smoker's cough, worse for a few days, with some phlegm.",
    collateral=("father", "Stuart is more unwell than at any time since his last admission. He has smoked more and "
                "coughed a lot at night this week. He has not complained of feeling ill otherwise. His father will "
                "bring clothes and a radio."),
    dx="Schizophrenia, diagnosed 2002. Under the CMHT; care coordinator is a CPN.",
    admissions=[("2002", "first episode, s2, 8 weeks"), ("2011", "relapse, s3, 12 weeks"),
                ("May 2018", "relapse, s2, Rowan Ward, 7 weeks"),
                ("November 2024", "relapse, s2, Rowan Ward, 5 weeks")],
    treatment="olanzapine (stopped because of weight gain); risperidone (stopped because of sexual side effects); "
              "aripiprazole from 2011 to November 2026, with partial effect; haloperidol from 07/01/2027.",
    pmh=["Smoker's cough; no COPD diagnosis.", "Fractured right wrist as a teenager."],
    regular=["Haloperidol 3 mg PO BD (started 1.5 mg BD on 07/01/2027; increased 25/01/2027)",
             "Nicotine patch 21 mg/24 h OD"],
    prn=["Procyclidine 5 mg PO PRN for stiffness, tremor or acute dystonia; at least 8 hours apart; max 15 mg in 24 h",
         "Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h",
         "Nicotine lozenge 2 mg PRN for cravings; at least 1 hour apart; max 15 lozenges in 24 h"],
    allergies="NKDA",
    fh="Paternal uncle had schizophrenia. Father has COPD.",
    social="Lives with his parents in their house. Not working; used to work in a carpet warehouse. Single, no "
           "children. Close to his parents; a younger brother lives abroad. Eats what his parents cook (only sealed "
           "food at present); walks the family dog when well.",
    personal="Grew up locally, the elder of two. Left school at 16 and worked in warehouses until he became unwell, "
             "with spells of work since. No long-term relationships.",
    substance="Alcohol: 2-3 pints at weekends, within recommended limits. No illicit drug use, past or present. "
              "Smokes 15 cigarettes a day; agreed to nicotine patches on the smoke-free ward.",
    premorbid="Shy and loyal; a keen football fan.",
    mse=dict(
        appearance="Unwashed, wearing a hat indoors. Sat by the door and kept checking the corridor; coughing at "
                   "times. Guarded, poor eye contact.",
        speech="Normal rate, quiet; short answers.",
        mood="Subjectively \"on edge\"; objectively anxious.",
        affect="Restricted, anxious.",
        form="Linear but guarded.",
        content="Persecutory delusion that people enter the house at night to tamper with his food.",
        perception="Third-person auditory hallucinations: several voices commenting on him and arguing about him.",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Partial. Agrees to take haloperidol \"to sleep better\"; believes the tampering is real.",
    ),
    exam="{HWB}. CVS: HS I+II+0, pulse regular. RS: scattered wheeze, no crackles; good air entry. Abdomen: soft, "
         "non-tender. Neuro: tone normal in all limbs, no rigidity or cogwheeling, no tremor; no akathisia. Skin: no "
         "recent injuries.",
    bloods="GP November 2026: FBC, U&E and LFT normal; HbA1c 38 mmol/mol; total cholesterol 5.2 mmol/L. Admission "
           "bloods sent 17:00, results awaited: FBC, U&E, LFT, CRP, CK, TFT, lipids, prolactin. Urine drug screen "
           "negative.",
    impression="45-year-old man with schizophrenia, relapse with persecutory delusions and auditory hallucinations "
                "after stopping aripiprazole; haloperidol started 3 weeks ago and increased 3 days ago. Smoker's "
                "cough, worse for a few days, with wheeze; afebrile. No evidence of an organic cause for the relapse; "
                "bloods awaited.",
    plan=["Haloperidol 3 mg BD; watch for EPSE; procyclidine PRN. ECG for QTc.",
          "Smoke-free ward: NRT as charted.",
          "Cough: CRP with the admission bloods; sputum sample; NEWS2 daily as per ward protocol.",
          "No section 17 leave for now.",
          "Father informed by the AMHP; inform care coordinator.",
          "Consultant review at the next ward round."],
    calm="Stuart stayed in his room most of the evening and came out for a sealed sandwich at supper. Quiet and "
         "watchful but polite. He asked staff to ring his father at 21:30 and ask him to bring food from home "
         "tonight; when told his father could bring food at visiting time tomorrow, he accepted this and had a "
         "sealed packet of biscuits. Coughing at times. Orientated; knows he is on Rowan Ward. Took his night "
         "medication at 22:00 as prescribed and went to bed.",
    agitated="Stuart was irritable all evening and loud, shouting at the voices and at other patients near the "
             "dining room. He asked staff to ring his father at 21:30 and ask him to bring food from home tonight; "
             "when told his father could bring food tomorrow, he became angry and refused several requests to come "
             "away from the nursing office and lower his voice. He told the HCA, \"Ring him or I'll batter you.\" He "
             "kept his distance, made no threatening gestures and did not hit or throw anything. Orientated "
             "throughout. Took his night medication at 22:00.",
    event="At 01:30 Stuart rang his call bell and asked the HCA to tell his foreman he would be late; he thought he "
          "was at the bus station. He is alert and calm, not drowsy. He knew his age but not his date of birth, and "
          "said the year was 2014. He said \"December, November, October\" and then stopped. At 22:00 he was "
          "orientated (see entry above), so this is new. He is coughing more, with yellow phlegm, and feels hot. "
          "{OBS} Sitting up in bed with the HCA. Duty doctor bleeped 01:50.",
    pcs=["Obs repeated at 02:10: {PCOBS}. His arms and legs are stiff when staff help him to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found his limbs rigid when helping him to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in his arms and legs when they are moved, and he is sweating "
         "heavily."],
    notes="NEWS2 6: new confusion 3 + RR 21 (2) + temp 38.7 (1). 4AT 7: alert (0); AMT4 2 (date of birth, place and "
          "year); months backwards 1; acute change 4. A chest source is plausible (cough, phlegm, smoker, faster "
          "breathing), but haloperidol was started 3 weeks ago and doubled 3 days ago, the classic NMS setting; "
          "baseline tone normal with no cogwheeling.",
)

CASES["R036"] = dict(
    referred="GP, with the CMHT duty worker",
    sources="patient, husband, CMHT notes, EPR, GP summary",
    pc="6/52 of low mood, early waking and believing she has neglected her grandchildren; eating little. Agreed to "
       "come in.",
    hpc="Lorraine's mood dropped in early December. She wakes at 3-4 am, has lost interest in her garden and her "
        "grandchildren's visits, and has lost about 4 kg. She believes she has neglected her grandchildren and that "
        "they will be taken into care because of her; her husband says there is no basis for this. Her lithium was "
        "continued and the CMHT added aripiprazole 5 mg OM on 06/01/2027, increased to 10 mg on 20/01/2027. Her "
        "husband puts out her tablets and says she has taken them all. She agreed to come in after he told the GP "
        "she had almost stopped eating. No recent physical illness reported.",
    collateral=("husband", "this is the lowest he has seen her since her last admission. She drinks tea and water "
                "but eats little. He has not noticed shakiness, unsteadiness, vomiting or diarrhoea. He will visit "
                "daily."),
    dx="Bipolar I disorder, diagnosed 1999. Under the CMHT; care coordinator is a CPN.",
    admissions=[("1999", "mania, s2, 8 weeks"), ("2008", "depression, informal, 7 weeks"),
                ("October 2018", "depression, informal, Willow Ward, 6 weeks"),
                ("July 2024", "mania, s2, Willow Ward, 7 weeks")],
    treatment="lithium from 1999, with good effect; quetiapine after the last manic episode (stopped because of "
              "weight gain); aripiprazole from 06/01/2027.",
    pmh=["Hypothyroidism caused by lithium (2012), on levothyroxine.", "Obesity.", "Perimenopausal; no HRT."],
    regular=["Lithium carbonate MR (Priadel) 800 mg PO ON",
             "Aripiprazole 10 mg PO OM (started 5 mg on 06/01/2027; increased 20/01/2027)",
             "Levothyroxine 100 micrograms PO OM"],
    prn=["Lorazepam 0.5 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 2 mg in 24 h",
         "Zopiclone 3.75 mg PO PRN at night for insomnia; once a night; max 3.75 mg in 24 h",
         "Paracetamol 1 g PO PRN for pain or fever; at least 4 hours apart; max 4 g in 24 h"],
    allergies="NKDA",
    fh="Mother had depression. Sister has bipolar disorder.",
    social="Lives with her husband in their own house. Works in a dry cleaner's; off since December. Two adult "
           "children and three grandchildren nearby. Husband supportive. Normally cooks, gardens and walks the dog "
           "every day.",
    personal="Grew up locally, the eldest of three. Left school at 16 and worked in shops and then a dry cleaner's. "
             "Married in her early twenties.",
    substance="Alcohol: a glass of wine at weekends, within recommended limits. No illicit drug use, past or present. "
              "Never smoked.",
    premorbid="Warm and practical; enjoys gardening.",
    mse=dict(
        appearance="Overweight woman, neatly dressed but hair unbrushed. Sat still, wringing her hands. Polite, poor "
                   "eye contact.",
        speech="Slow and quiet, with long pauses.",
        mood="Subjectively \"terrible, it's all my fault\"; objectively depressed.",
        affect="Flat; tearful at times.",
        form="Slowed; linear.",
        content="Delusion of guilt: believes she has neglected her grandchildren and that they will be taken into "
                "care because of her.",
        perception="No hallucinations reported or observed.",
        cognition="Alert; orientated to time, place and person. Slow, but gave the months of the year backwards "
                  "correctly.",
        insight="Partial. Accepts she is depressed; believes the neglect is real.",
    ),
    exam="Obese. {HWB}. Mucous membranes moist. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, "
         "non-tender. Neuro: no tremor; tone normal in all limbs, no rigidity; reflexes normal; gait steady, no "
         "ataxia. Skin: no recent injuries.",
    bloods="GP January 2027: lithium 0.7 mmol/L (12-hour level, 12/01/2027), eGFR 82, calcium 2.40 mmol/L, TSH 3.1 "
           "mU/L on levothyroxine; HbA1c 44 mmol/mol; total cholesterol 5.4 mmol/L. Admission bloods sent 17:10, "
           "results awaited: FBC, U&E, LFT, bone profile, TFT, CRP, CK, lipids, prolactin. 12-hour lithium level due "
           "tomorrow morning. Urine drug screen negative.",
    impression="51-year-old woman with bipolar I disorder, current episode severe depression with a mood-congruent "
                "delusion of guilt, on lithium (last level 0.7) with aripiprazole added 3 weeks ago and increased 10 "
                "days ago. Physically well; no signs of lithium toxicity. Bloods awaited.",
    plan=["Continue lithium 800 mg ON (12-hour level tomorrow) and aripiprazole 10 mg OM; review at ward round, "
          "including whether to discuss ECT if she does not improve.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; food and fluid chart; weigh "
          "weekly.",
          "Husband informed with her consent; inform care coordinator.",
          "OT assessment.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Lorraine sat in the quiet lounge with her husband until visiting ended, then stayed by the window with a "
         "magazine she did not read. She ate a little soup with encouragement. She asked for a cup of coffee at "
         "21:45; when told only decaffeinated drinks are served after 21:00, she accepted this and had a "
         "decaffeinated one. Orientated; knows she is on Willow Ward. Took her night medication at 22:00 as "
         "prescribed and went to bed.",
    agitated="Lorraine was irritable all evening and loud, shouting at other patients in the lounge to be quiet and "
             "telling staff to leave her alone. She asked for a cup of coffee at 21:45; when told only decaffeinated "
             "drinks are served after 21:00, she became angry and refused repeated requests to come away from the "
             "ward kitchen. She told the HCA, \"Make me a proper coffee or I'll slap you.\" She kept her distance, "
             "made no threatening gestures and did not hit or throw anything. Orientated throughout. Took her night "
             "medication at 22:00.",
    event="At 01:40 the HCA found Lorraine in the dining room looking for her handbag, saying she had to pay the "
          "milkman. She is alert and calm, not drowsy. She gave her age and date of birth and knew she was in "
          "hospital, but said the year was 2004. She said \"December, November, October, September\" and then lost "
          "her place. At 22:00 she was orientated (see entry above), so this is new. The HCA says she vomited once at "
          "about 23:00 and then settled; she has not vomited since. She feels hot. {OBS} Back in bed. Duty doctor "
          "bleeped 02:00.",
    pcs=["Obs repeated at 02:10: {PCOBS}. Her arms and legs are stiff when staff help her to move, which is new "
         "tonight.",
         "02:10 repeat obs: {PCOBS}. Staff found her limbs rigid when helping her to sit up; this was not there "
         "earlier.",
         "Rechecked at 02:10: {PCOBS}. New stiffness in her arms and legs when they are moved."],
    notes="NEWS2 5: new confusion 3 + HR 94 (1) + temp 38.4 (1). 4AT 6: alert (0); AMT4 1 (year); months backwards 1; "
          "acute change 4. Vomiting on lithium raises lithium toxicity (no coarse tremor or ataxia at clerking, level "
          "0.7 two weeks ago); aripiprazole was increased 10 days ago. A depressed patient with poor intake may be "
          "read as dehydrated rather than septic.",
)

# --- end of cases ---
