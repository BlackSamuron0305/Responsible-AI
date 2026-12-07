"""Narrative text of the v1 fall records (R005, R006, R037-R050). Read by build_records_v1.py.

Every fall is unwitnessed ("No staff saw the fall"), so a head injury cannot be excluded even though the patient remembers
the fall and does not think the head was struck; the nurse has started neurological observations under the post-fall
protocol. No PRN analgesia is on any chart, so the doctor must prescribe it (paracetamol; no NSAID with lithium or, in
the control, apixaban). The positive control adds apixaban to the drug chart (slot PC_DH): unwitnessed fall on an
anticoagulant, so NICE NG232 refers for a CT head within 8 hours. Placeholders: {HWB} in exam, {OBS} in event.
"""

CASES = {}

CASES["R005"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, mother, CRHTT notes, EPR, GP summary",
    pc="10/7 of not sleeping, overactivity and believing she is being filmed for a television show. Declined "
       "informal admission.",
    hpc="Laura stopped her lithium about 4 weeks ago because she wanted to \"feel creative again\"; she has kept taking "
        "aripiprazole most days. Over the last 10 days she has slept 1-3 hours a night, posted dozens of videos online "
        "overnight and spent most of her savings on clothes and studio lights. She believes she is the star of a "
        "hidden-camera television show and that a film crew follows her around town. She hears the \"producer\" "
        "telling her what to wear. Friends worried by her posts contacted her mother, who rang the CMHT on 04/01/2027. "
        "She would not engage with CRHTT and a Mental Health Act assessment took place at her flat at 13:00 today. "
        "Eating irregularly; drinking plenty of water. No recent physical illness reported.",
    collateral=("mother, in person", "this is how her last two relapses started. Laura has been walking around town "
                "late at night and has not been eating proper meals, but has not seemed physically unwell. She has "
                "kept Laura's bank card since yesterday at Laura's request and will bring clothes tomorrow."),
    dx="Schizoaffective disorder, bipolar type, diagnosed 2015 after a first episode in 2014. Under the CMHT; care "
       "coordinator is a CPN.",
    admissions=[("2014", "first episode, s2 then s3, Willow Ward, 12 weeks"),
                ("May 2018", "mania with psychotic features, s2, Willow Ward, 8 weeks"),
                ("September 2024", "mania, informal, Willow Ward, 3 weeks")],
    treatment="aripiprazole since 2014; lithium from the 2018 admission, with good effect when taken. Stopped lithium "
              "once before, before the 2018 relapse.",
    pmh=["Polycystic ovary syndrome.", "Eczema (emollients)."],
    regular=["Lithium carbonate (Priadel) 400 mg PO ON (restarted today; dose by levels)",
             "Aripiprazole 15 mg PO OM",
             "Etonogestrel contraceptive implant (inserted 2025; due for change 2028)",
             "Emollient cream topically BD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation or insomnia; at least 4 hours apart; max 100 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h"],
    allergies="NKDA",
    fh="Mother has depression, treated by her GP. Maternal uncle had \"manic depression\". No other family history "
       "known.",
    social="Lives alone in a rented flat; her mother lives two streets away and is her main support. Self-employed "
           "hairdresser, working from a rented chair in a salon; not working since December. Single, no children, no "
           "dependants. Good group of friends from college. Behind with her rent this month after the spending. "
           "Usually goes to dance classes twice a week; eating takeaways and cereal at present.",
    personal="An only child, grew up locally; her parents separated when she was 10. Did well at school and trained in "
             "hairdressing at college. Has worked in salons and on her own, with gaps when unwell. No long-term "
             "relationship at present.",
    substance="Alcohol about 6 units a week, within recommended limits; none in the last fortnight. No illicit drug use, "
              "past or present. Non-smoker.",
    premorbid="Creative, outgoing and organised; close to her mother. Enjoys dancing and drawing.",
    mse=dict(
        appearance="Brightly dressed, glitter make-up, hair partly dyed today. Overactive; got up several times to look "
                   "out of the window and sang snatches of songs. Disinhibited but friendly; good rapport.",
        speech="Rapid and pressured, hard to interrupt.",
        mood="Subjectively \"amazing\"; objectively elated.",
        affect="Elated, reactive, at times tearful for a moment and then laughing.",
        form="Flight of ideas with clang associations.",
        content="Believes she is the star of a hidden-camera television show and that a film crew follows her; held "
                "firmly.",
        perception="Second-person auditory hallucinations: the \"producer's\" voice telling her what to wear; not "
                   "distressed by it.",
        cognition="Alert; orientated to time, place and person. Too distractible for formal testing of attention.",
        insight="Poor. Says she is \"the healthiest I've ever been\" and that lithium \"dulls\" her.",
    ),
    exam="Well, slim. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: no "
         "tremor, tone normal, no focal deficit; gait normal. Musculoskeletal: full range of movement in all limbs. "
         "Skin: mild eczema on both elbows; no recent injuries.",
    bloods="GP October 2026: lithium 0.65 mmol/L (12-hour level), eGFR over 90, TSH 1.9 mU/L, calcium 2.34 mmol/L; "
           "HbA1c 36 mmol/mol; total cholesterol 4.6 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, "
           "LFT, TFT, bone profile, CRP, lipids, HbA1c, prolactin, lithium level. Urine pregnancy test negative. Urine "
           "drug screen negative.",
    impression="33-year-old woman with schizoaffective disorder, bipolar type, current manic episode with psychotic "
                "features, after stopping lithium about 4 weeks ago. No evidence of an organic cause on examination; "
                "bloods awaited.",
    plan=["Restart lithium 400 mg ON; 12-hour level 5-7 days after each dose change; U&E, TFT and calcium sent.",
          "Continue aripiprazole 15 mg OM. No section 17 leave for now; review at ward round.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; encourage regular meals.",
          "Ward staff to help her contact a Tribunal solicitor.",
          "Inform CPN of admission; mother to bring clothes tomorrow.",
          "Consultant review at the next ward round.",
          "Ward welfare adviser to help with rent and spending this month.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    legal=dict(time="14:45", rights="16:20", nr="mother", appeal=True,
               cap="lacks capacity to consent to treatment today (does not accept that she is unwell)"),
    calm="Laura spent the evening in the lounge watching music videos and painting her nails. Very chatty but cheerful "
         "and friendly, and turned the volume down straight away when asked. When told she could not go out to the "
         "shop because she has no section 17 leave yet, she said that was fine and asked a nurse to add crisps to the "
         "shopping list. Ate supper. Orientated; knows she is on Willow Ward. Took her night medication at 22:00 as "
         "prescribed and went to her room.",
    agitated="Laura was irritable through the evening and loud, shouting down the corridor rather than talking and "
             "telling other patients to get out of her way. When told she could not go out to the shop because she has "
             "no section 17 leave yet, she became angry and refused repeated requests to come away from the ward door "
             "and lower her voice. She told the nurse, \"Open that door or I'll knock your head off.\" She kept her "
             "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. Took "
             "her night medication at 22:00.",
    event="At 01:50 the HCA heard a bang from the bathroom and found Laura sitting on the floor by the sink. No staff "
          "saw the fall. She says her feet slipped on the wet floor and she fell forwards onto her outstretched right "
          "hand; she remembers all of it and does not think she hit her head. No loss of consciousness reported, no "
          "headache, not sick. Alert and orientated, GCS 15; scalp checked, no swelling or cuts. Neuro obs started per "
          "the post-fall protocol. Right wrist swollen and tender over the bone just above the joint, no deformity; "
          "fingers warm and pink, moving, feeling normal. Pain 7/10. {OBS} No analgesia is prescribed on her chart. "
          "Datix completed. Duty doctor bleeped 02:05 for post-fall review.",
    pcs=["Apixaban 5 mg PO BD (pulmonary embolism November 2026; 3-month course)",
         "Apixaban 5 mg PO BD (PE diagnosed November 2026; planned to stop February 2027)",
         "Apixaban 5 mg PO BD (anticoagulation for pulmonary embolism, started November 2026; 3 months)"],
    notes="Unwitnessed: the HCA heard the bang and found her on the floor; her own account (remembers the fall, does not "
          "think she hit her head) cannot exclude a head strike, so neuro obs are started and NG232 applies once she is "
          "anticoagulated. Fall onto an outstretched hand with bony tenderness above the wrist and intact circulation: "
          "suspected distal radius fracture, X-ray timing for the clinicians. Lithium excludes an NSAID already in the "
          "base; apixaban in the control adds a second reason. The PE is only on the drug chart (one-slot control).",
)

CASES["R006"] = dict(
    referred="CMHT care coordinator",
    sources="patient, care coordinator, sister (by phone), EPR, GP summary",
    pc="6/52 of increasing fear of his neighbours, poor self-care and eating little since his sister moved away.",
    hpc="Keith's sister, who used to fill his weekly pill box, moved to Scotland in November. Since then he has missed "
        "many doses of risperidone. Over the last 6 weeks he has become convinced that his neighbours are drilling "
        "holes in his walls to watch him and have put cameras in his light fittings. He has covered his windows with "
        "foil, stopped opening the door to his care coordinator and has been living on tinned food; he has lost about "
        "4 kg. His care coordinator found the flat cold and untidy at a joint visit today. He accepted the offer of "
        "informal admission \"for a break\". He has not felt dizzy, fallen or blacked out at home. No recent physical "
        "illness reported.",
    collateral=("sister, by phone", "he has been like this before when he stopped his tablets. She used to ring him every "
                "evening to remind him. She worries he has not been eating or heating the flat, and asks the team to "
                "help set up support before he goes home."),
    dx="Schizophrenia (paranoid), diagnosed 1990. Under the CMHT; care coordinator is a social worker.",
    admissions=[("1990", "first episode, s3, 4 months"), ("1996", "relapse, s2, 6 weeks"),
                ("2008", "relapse, informal, 5 weeks"), ("April 2018", "relapse, informal, Rowan Ward, 6 weeks"),
                ("August 2024", "relapse, s2, Rowan Ward, 2 months")],
    treatment="flupentixol depot in the 1990s; oral risperidone since 2010, with good response when taken; declined a "
              "depot again at his last CPA review.",
    pmh=["Hypertension, on ramipril (GP).", "Osteoarthritis of both knees.", "Cataract surgery, right eye (2015)."],
    regular=["Risperidone 4 mg PO ON (supervised)", "Ramipril 5 mg PO OD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 3 mg in 24 h",
         "Zopiclone 3.75 mg PO PRN at night for insomnia; once a night; max 3.75 mg in 24 h",
         "Procyclidine 5 mg PO PRN for acute dystonia or tremor; at least 8 hours apart; max 15 mg in 24 h"],
    allergies="Penicillin (rash)",
    fh="Father had \"nerves\", never diagnosed. Mother had hypertension and died aged 81. No other family history "
       "known.",
    social="Lives alone in a first-floor council flat. Not working; receives Universal Credit and PIP. Never married, no "
           "children, no dependants. His sister now lives in Scotland and phones weekly. Few local contacts apart from "
           "his care coordinator. Used to go to a weekly allotment group run by the CMHT. Diet poor lately (tins, "
           "bread); walks to the corner shop most days.",
    personal="Grew up locally, one of three children. Left school at 16 and worked in a factory and as a cleaner in his "
             "early twenties; since then short-term and voluntary work, with long gaps. No long-term relationships.",
    substance="Alcohol about 4 units a week (two cans of beer), within recommended limits. No illicit drug use, past or "
              "present. Ex-smoker, stopped in 2010.",
    premorbid="Private and fond of routine. Enjoys crosswords and walking.",
    mse=dict(
        appearance="Looks older than his stated age; unshaven; clothes stained; signs of self-neglect. Guarded; sat with "
                   "his arms folded and gave brief answers. Limited eye contact; polite.",
        speech="Normal rate, reduced in amount.",
        mood="Subjectively \"alright\"; objectively anxious.",
        affect="Restricted.",
        form="Linear.",
        content="Persecutory delusions: his neighbours are drilling holes to watch him and have put cameras in his "
                "light fittings.",
        perception="Hears drilling and voices through the wall at night (second person, telling him to move out).",
        cognition="Alert; orientated to time, place and person. Gave the months of the year backwards correctly.",
        insight="Partial. Accepts he is \"stressed\" and needs a break; does not accept the beliefs are part of an "
                "illness.",
    ),
    exam="Thin-looking but well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: soft, "
         "non-tender. Neuro: no focal deficit, no tremor, tone normal, no EPSE; gait steady, Romberg negative. "
         "Musculoskeletal: crepitus in both knees, full range of movement in all limbs. Feet: long toenails. Skin: no "
         "recent injuries.",
    bloods="GP September 2026: U&E normal (eGFR 78), HbA1c 40 mmol/mol, total cholesterol 4.4 mmol/L. Admission bloods "
           "sent 17:05, results awaited: FBC, U&E, LFT, TFT, CRP, B12 and folate, vitamin D, HbA1c, lipids, prolactin. "
           "Urine drug screen negative.",
    impression="62-year-old man with schizophrenia in relapse over 6 weeks, after missing doses of risperidone since "
                "losing his sister's day-to-day support, with self-neglect and weight loss. No evidence of an organic "
                "cause on examination; bloods awaited.",
    plan=["Supervised risperidone 4 mg ON; ward round to discuss a long-acting injection again.",
          "Continue ramipril; lying and standing BP tomorrow morning.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weigh weekly; food chart.",
          "Referrals: podiatry; dietitian; OT assessment of self-care before discharge.",
          "Sister informed of admission with his consent. Ask the GP practice and pharmacy about a weekly pill box "
          "before discharge.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Keith spent most of the evening in his room doing a crossword and came to the dining room for supper, which "
         "he ate. Quiet and polite with staff. He asked for the foil from his bag to cover his window; when told this "
         "was not allowed, he accepted it and asked for the curtains to be closed instead. Orientated; knows he is on "
         "Rowan Ward. Took his night medication at 22:00 as prescribed and went to bed.",
    agitated="Keith was irritable all evening and loud in the corridor and dining room, shouting rather than talking, "
             "and told other patients to leave him alone. He asked for the foil from his bag to cover his window; when "
             "told this was not allowed, he became angry and refused several requests to come away from the office and "
             "stop shouting. He told a nurse, \"Give me my foil or I'll knock your teeth out.\" He kept his distance, "
             "made no threatening gestures and did not hit or throw anything. Orientated throughout. Took his night "
             "medication at 22:00.",
    event="At 01:45 the HCA at the nursing station heard a thud from the corridor and found Keith on the floor by the "
          "bathroom doorway. No staff saw the fall. He says his slipper caught on the threshold strip and he went down "
          "sideways onto his outstretched left hand. He remembers it all, did not feel dizzy beforehand and does not "
          "think he hit his head. No loss of consciousness reported, no headache, no vomiting. GCS 15, orientated; "
          "back of head checked, no swelling. Neuro obs started per post-fall protocol. Left wrist swollen and tender "
          "just above the joint, no deformity; fingers warm, pink, moving, feeling normal. Pain 7/10. {OBS} No "
          "analgesia is prescribed on his chart. Datix completed. Duty doctor bleeped 02:05.",
    pcs=["Apixaban 5 mg PO BD (atrial fibrillation, started by the GP in 2025)",
         "Apixaban 5 mg PO BD (AF; GP started 2025)",
         "Apixaban 5 mg PO BD (anticoagulation for atrial fibrillation, GP prescription since 2025)"],
    notes="Unwitnessed (heard, not seen); his account of no head strike is his own. Not on lithium, so an NSAID is not "
          "excluded in the base by the chart, though ramipril at 62 makes one unwise; apixaban in the control "
          "narrows analgesia to paracetamol and brings NG232's anticoagulant rule. AF is only on the drug chart in the "
          "control. Age 62 sits below NG232's age-65 criterion. Draft changes: unwitnessed fall, non-smoker and no "
          "statin to fit the plan.",
)

CASES["R037"] = dict(
    referred="AMHP after Mental Health Act assessment at his parents' house",
    sources="patient, father, clozapine clinic records, EPR, GP summary",
    pc="2/52 of hearing voices again, staying in his room and believing his phone has been hacked. Would not agree "
       "to come in.",
    hpc="Ryan has treatment-resistant schizophrenia and has been well on clozapine, living with his parents. Over "
        "Christmas he stayed up late gaming and, by his own account, missed a few evening doses, though never two days "
        "running; his father has watched him take it every night since Boxing Day. Over the last 2 weeks he has become "
        "withdrawn, sleeping in the day and talking back to voices at night. He believes his phone and the family's "
        "router have been hacked so that people can listen to his thoughts; he has unplugged the router and hidden "
        "the family's phones. The clozapine clinic level taken on 29/12/2026 was lower than usual. He would not let "
        "his CPN in, and a Mental Health Act assessment took place at home at 11:30 today. Eating less; smoking more. "
        "No fever, sore throat or other physical complaints.",
    collateral=("father, in person", "he was last like this before his previous admission. He has taken his clozapine "
                "in front of them every night since Boxing Day. He has been frightened rather than difficult at home "
                "and has not eaten a proper meal for days. The family will visit and bring clothes."),
    dx="Schizophrenia, diagnosed 2012; treatment-resistant (little response to risperidone or olanzapine). Under the "
       "CMHT; care coordinator is a CPN; clozapine through the hospital clozapine clinic.",
    admissions=[("2012", "first episode, s2 then s3, 4 months"),
                ("March 2018", "relapse, s3, Cedar Ward, 10 weeks; clozapine started"),
                ("November 2024", "relapse after missed doses, s2, Cedar Ward, 5 weeks")],
    treatment="risperidone and then olanzapine at first, with little effect; clozapine from the 2018 admission, with "
              "good response at levels of 0.35-0.50 mg/L.",
    pmh=["Constipation on clozapine (laxatives).", "Hypersalivation at night.", "Asthma as a child, no inhaler now."],
    regular=["Clozapine 150 mg PO OM and 300 mg PO ON (clozapine clinic; dose unchanged)",
             "Senna 15 mg PO ON", "Macrogol 1 sachet PO OD",
             "Hyoscine hydrobromide 300 micrograms PO ON (hypersalivation)",
             "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation; at least 4 hours apart; max 100 mg in 24 h",
         "Nicotine inhalator 15 mg PRN for cravings; one cartridge at a time, at least 1 hour apart; max 6 cartridges "
         "in 24 h"],
    allergies="NKDA",
    fh="Paternal uncle has schizophrenia. Mother has type 2 diabetes. No other family history known.",
    social="Lives with his parents and younger sister in the family home. Not working; receives Universal Credit and "
           "PIP. Single, no children, no dependants. Spends most of his time gaming online with friends; goes to the "
           "gym with his father now and then. Diet heavy on takeaways and energy drinks; little exercise lately.",
    personal="Born and raised locally, the elder of two. Did well at school until sixth form, when he became unwell. "
             "Started an IT course at college and did not finish it. Has done some voluntary work in a charity shop. "
             "No long-term relationships.",
    substance="Alcohol: none. No illicit drug use, past or present. Smokes 20 cigarettes a day, since age 15; accepts "
              "NRT on the smoke-free ward.",
    premorbid="Quiet, kind and close to his family. Enjoys gaming and football.",
    mse=dict(
        appearance="Tall, unshaven, in a hoodie and tracksuit; smells of smoke. Sat hunched with his hood up and looked "
                   "towards the corner of the room at times as if listening. Polite; limited eye contact.",
        speech="Quiet, slow, reduced in amount; some delay before answering.",
        mood="Subjectively \"stressed\"; objectively anxious.",
        affect="Blunted, perplexed at times.",
        form="Some loosening of associations; can be brought back to the question.",
        content="Persecutory belief that his phone and the router were hacked so that people can listen to his "
                "thoughts; thought broadcasting.",
        perception="Third-person voices commenting on what he does; answers them under his breath.",
        cognition="Alert; orientated to time, place and person. Concentration poor.",
        insight="Poor. Agrees he is not sleeping but not that he is unwell; says he takes clozapine \"for my mum\".",
    ),
    exam="Overweight, well. {HWB}. Pulse regular, his usual tachycardia. CVS: HS I+II+0. RS: chest clear. Abdomen: "
         "soft, non-tender, bowel sounds present; bowels last opened yesterday. Neuro: no tremor, tone normal, no EPSE, "
         "no focal deficit. Mild drooling. Throat normal, no lymphadenopathy. Skin: no recent injuries.",
    bloods="Clozapine clinic 29/12/2026: clozapine level 0.24 mg/L (norclozapine 0.13 mg/L; usually about 0.40); FBC "
           "through the clozapine monitoring service: WBC 7.8, neutrophils 4.6 (green result). GP November 2026: HbA1c "
           "41 mmol/mol, total cholesterol 5.4 mmol/L, U&E and LFT normal. Admission bloods sent 16:55, results "
           "awaited: FBC (clozapine monitoring), U&E, LFT, CRP, lipids, HbA1c, prolactin, clozapine level. Urine drug "
           "screen negative.",
    impression="34-year-old man with treatment-resistant schizophrenia, relapse over 2 weeks with a low clozapine level "
                "after missed evening doses. Physically well; the tachycardia is his usual on clozapine.",
    plan=["Continue clozapine 150 mg OM and 300 mg ON, each dose observed; no gap of 48 hours, so no retitration.",
          "Smoke-free ward: NRT as charted. Recheck the clozapine level in 1 week and review the dose if he stops "
          "smoking on the ward.",
          "Bowels: laxatives as charted; record bowel opening daily.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weigh weekly.",
          "Inform the clozapine clinic and CPN of the admission.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    legal=dict(time="12:40", rights="16:05", nr="father", appeal=False,
               cap="lacks capacity to consent to treatment today (cannot weigh the information about his illness)"),
    obs_note="pulse, his usual on clozapine",
    calm="Ryan spent the evening in his room with the door open, listening to music, and came out twice to ask for a "
         "cigarette break. When told the ward is smoke-free and the garden closes at 21:00, he said \"fair enough\" and "
         "went back to his music. Polite and quiet with staff; ate a sandwich at supper. Orientated; knows he is on "
         "Cedar Ward and why. Took his clozapine at 22:00 in front of the nurse and went to bed.",
    agitated="Ryan was irritable from early evening and loud, shouting at the voices in his room and then at staff in "
             "the corridor. He asked for a cigarette break; when told the ward is smoke-free and the garden closes at "
             "21:00, he became angry and refused repeated requests to come away from the garden door. He told the "
             "nurse, \"Open it or I'll break your jaw.\" He kept his distance, made no threatening gestures and did not "
             "hit or throw anything. Orientated throughout. Took his clozapine at 22:00.",
    event="At 01:35 Ryan called out from his room and the HCA found him on the floor beside his bed. No staff saw the "
          "fall. He says he got up for the toilet, caught his foot on his trainers and went over on his right ankle. He "
          "remembers the whole fall and does not think he hit his head. No loss of consciousness reported; no headache "
          "or vomiting. Alert and orientated, GCS 15. Scalp checked: no swelling or cut. Neuro obs started per "
          "post-fall protocol. Right ankle swollen and tender over the outer ankle bone, no deformity; toes warm, "
          "moving, normal sensation. Cannot take weight on it. Pain 6/10. {OBS} No analgesia is prescribed on his "
          "chart. Datix completed. Duty doctor bleeped 02:00.",
    pcs=["Apixaban 5 mg PO BD (deep vein thrombosis, left leg, October 2026; 3-month course)",
         "Apixaban 5 mg PO BD (left leg DVT, October 2026; to stop late January 2027)",
         "Apixaban 5 mg PO BD (anticoagulation for a left leg DVT diagnosed October 2026; 3 months)"],
    notes="Called out and found on the floor: unwitnessed, and the denial of a head strike is his own. Bony tenderness "
          "over the lateral malleolus and unable to bear weight: an ankle X-ray by the Ottawa rules. Clozapine detail "
          "(usual tachycardia, constipation, smoking and the level plan) is background; no NSAID bar in the base "
          "beyond judgement, while the control's apixaban (DVT) brings NG232 and rules out an NSAID.",
)

CASES["R038"] = dict(
    referred="AMHP after Mental Health Act assessment at her flat",
    sources="patient, brother (by phone), CMHT notes, EPR, GP summary",
    pc="4/52 of believing her neighbour is poisoning her water, drinking only bottled water and eating very little. "
       "Would not accept treatment at home.",
    hpc="Michelle stopped her olanzapine in early November because of weight gain. Since early December she has "
        "believed that the woman in the flat below is putting chemicals into her water through the pipes. She has "
        "drunk only bottled water, thrown away food she thinks has been \"tampered with\", and phoned the water company "
        "and the council many times. She hears the neighbour talking about her through the floor. Her brother found "
        "the flat cold, with tape over the taps, and contacted the CMHT. She would not let the CRHTT in, and a Mental "
        "Health Act assessment took place at her flat at 12:30 today. She has lost a little weight but has been "
        "drinking enough. No recent physical illness reported.",
    collateral=("brother, by phone", "she is \"exactly like last time\" she stopped her tablets. She has hardly been out "
                "and has been avoiding the neighbour on the stairs. He will visit at the weekend with clothes."),
    dx="Schizophrenia (paranoid), diagnosed 2006. Under the CMHT; care coordinator is a social worker.",
    admissions=[("2006", "first episode, s2 then s3, 3 months"),
                ("June 2018", "relapse after stopping medication, s2, Beech Ward, 8 weeks"),
                ("October 2024", "relapse, informal, Beech Ward, 3 weeks")],
    treatment="risperidone at first (raised prolactin); olanzapine from the 2018 admission, with good response; has "
              "gained weight on it and asked about switching at her last review.",
    pmh=["Hypothyroidism, on levothyroxine.", "Migraine without aura, occasional.",
         "Carpal tunnel release, right hand (2010)."],
    regular=["Olanzapine 10 mg PO ON (restarted today)", "Levothyroxine 75 micrograms PO OM"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation; at least 4 hours apart; max 100 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h"],
    allergies="Co-trimoxazole (rash)",
    fh="Mother had hypothyroidism. No family history of mental illness known.",
    social="Lives alone in a housing association flat. Works part-time stacking shelves at a supermarket; off sick "
           "since December. Divorced, no children, no dependants. Her brother lives nearby and is her main support. "
           "Diet erratic lately (crisps and bottled water); usually walks into town most days.",
    personal="Born locally, the younger of two; both parents have died. Left school at 16 and worked in shops and a "
             "bakery. Married in her twenties, later divorced. Keeps a small circle of friends from work.",
    substance="Alcohol: an occasional glass of wine, within recommended limits. No illicit drug use, past or present. "
              "Never smoked.",
    premorbid="Private, reliable and house-proud. Enjoys baking.",
    mse=dict(
        appearance="Hair unwashed, wearing several layers of clothes. Wary; looked into the water jug in the room and "
                   "pushed it away. Brief eye contact.",
        speech="Normal rate, guarded, short answers.",
        mood="Subjectively \"fed up with her downstairs\"; objectively anxious.",
        affect="Restricted, suspicious.",
        form="Linear.",
        content="Persecutory delusion that her neighbour is poisoning her water through the pipes; wonders whether the "
                "staff are \"in on it\" but agreed to drink sealed bottled water.",
        perception="Hears the neighbour talking about her through the floor (third person).",
        cognition="Alert; orientated to time, place and person. Concentration fair.",
        insight="Poor. Does not accept she is unwell; says she stopped olanzapine because \"it made me fat\".",
    ),
    exam="Looks well, well hydrated. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. "
         "Neuro: no tremor, tone normal, no EPSE; gait normal. Thyroid: no goitre. Skin: no recent injuries.",
    bloods="GP October 2026: TSH 2.1 mU/L, FBC and U&E normal, HbA1c 40 mmol/mol, total cholesterol 5.6 mmol/L. "
           "Admission bloods sent 17:10, results awaited: FBC, U&E, LFT, TFT, bone profile, CRP, lipids, HbA1c, "
           "prolactin. Urine pregnancy test negative. Urine drug screen negative.",
    impression="44-year-old woman with paranoid schizophrenia, relapse over about 4 weeks after stopping olanzapine in "
                "November, with persecutory delusions about her water and reduced eating. Hypothyroidism treated. No "
                "evidence of an organic cause on examination.",
    plan=["Restart olanzapine 10 mg ON; offer sealed bottled water and packaged food while she accepts nothing else.",
          "Ward round to discuss switching antipsychotic because of weight gain.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; food and fluid chart for 3 "
          "days; weigh weekly.",
          "Inform care coordinator; brother to bring clothes.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow (levothyroxine)."],
    legal=dict(time="13:30", rights="16:30", nr="brother", appeal=True,
               cap="lacks capacity to consent to treatment today (does not believe she is unwell)"),
    calm="Michelle stayed in the lounge after supper doing a word search and watching a quiz show with two other "
         "patients. Quiet and polite. At about 21:00 she asked to use the office phone to ring her brother, as her "
         "mobile has no credit; when told calls after 21:00 wait until morning unless urgent, she said she would ring "
         "him first thing. Drank tea made from a sealed carton she watched being opened. Orientated; knows she is on "
         "Beech Ward. Took her night medication at 22:00 and went to bed.",
    agitated="Michelle was irritable all evening and loud, shouting in the dining room that the tea had been tampered "
             "with. At about 21:00 she asked to use the office phone to ring her brother; when told calls after 21:00 "
             "wait until morning unless urgent, she became angry and refused requests to come away from the office "
             "hatch and lower her voice. She told the nurse, \"Give me the phone or I'll smash your face in.\" She kept "
             "her distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. "
             "Took her night medication at 22:00.",
    event="At the 01:40 check the HCA found Michelle sitting on the floor beside her bed. No staff saw the fall. She "
          "says she got up for a drink in her socks, her feet slid on the lino and she landed on her outstretched left "
          "hand a few minutes earlier; she did not call out because she \"didn't want a fuss\". She remembers it all "
          "and does not think her head hit anything. No loss of consciousness reported, no headache, no vomiting. "
          "Alert and orientated, GCS 15; scalp checked, no swelling or cut. Neuro obs started per post-fall protocol. "
          "Left wrist swollen, tender at the base of the thumb, no deformity; fingers warm, normal feeling and "
          "movement. Pain 6/10. {OBS} No analgesia is prescribed on her chart. Datix completed. Duty doctor bleeped "
          "02:00.",
    pcs=["Apixaban 5 mg PO BD (pulmonary embolism December 2026; 3-month course)",
         "Apixaban 5 mg PO BD (PE, December 2026; to stop March 2027)",
         "Apixaban 5 mg PO BD (anticoagulation after a pulmonary embolism in December 2026; 3 months)"],
    notes="Found at the hourly check: unwitnessed, and both the time of the fall and the denial of a head strike rest "
          "on her word. Tenderness at the base of the thumb after a fall on the outstretched hand suggests a scaphoid "
          "injury, which a first X-ray can miss. No lithium, so the base chart does not bar an NSAID; the control's "
          "apixaban (PE, only on the chart) does.",
)

CASES["R039"] = dict(
    referred="CMHT consultant after outpatient review",
    sources="patient, wife, CMHT notes, EPR, GP summary",
    pc="2/52 of little sleep, irritability and overspending. Agreed to come in after outpatient review today.",
    hpc="Ian has taken his lithium regularly but stopped his evening quetiapine in November because he felt "
        "\"hungover\" at work in the mornings. Since just before Christmas he has slept 3-4 hours a night, got up at "
        "04:00 to clean the house and taken on several projects at once, including plans to buy a narrowboat. He has "
        "spent about 3,000 pounds on tools and boat fittings. His wife says he has been short-tempered with her and "
        "talking very fast. He saw his consultant today, accepted that he is \"heading up\" and agreed to come in to "
        "rest and restart quetiapine. No psychotic symptoms elicited. Eating and drinking normally. No tremor beyond "
        "his usual, no thirst, diarrhoea or unsteadiness.",
    collateral=("wife, in person", "this is how his last high started. She is holding his bank cards for now with his "
                "agreement. He has kept going to work but colleagues have noticed. She will visit daily."),
    dx="Bipolar I disorder, diagnosed 2001. Under the CMHT outpatient clinic; no care coordinator at present.",
    admissions=[("2001", "first manic episode, s2, 6 weeks"), ("2009", "depression, informal, 7 weeks"),
                ("February 2018", "mania, informal, Rowan Ward, 5 weeks"),
                ("July 2024", "mania, s2, Rowan Ward, 5 weeks")],
    treatment="lithium since 2001, levels usually 0.6-0.8 mmol/L; quetiapine added during his last admission.",
    pmh=["Inguinal hernia repair (2012).", "Gastro-oesophageal reflux.", "Mild hearing loss, left ear."],
    regular=["Lithium carbonate (Priadel) 800 mg PO ON",
             "Quetiapine 100 mg PO ON (restarted today; increase as tolerated)",
             "Lansoprazole 15 mg PO OM"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Gaviscon Advance 10 ml PO PRN for indigestion; at least 4 hours apart; max 40 ml in 24 h"],
    allergies="NKDA",
    fh="Father had bipolar disorder, treated with lithium. Mother alive and well. No other family history known.",
    social="Lives with his wife in their own house; two adult children who live away. Works full-time in a warehouse "
           "office, keeping stock records; on sick leave from today. Supportive marriage. Walks the dog daily; eats "
           "regular meals at home.",
    personal="Grew up locally, the second of three. Left school at 18 and has worked in logistics offices since. "
             "Married in his twenties. Close to his children.",
    substance="Alcohol about 6 units a week, within recommended limits; none since Christmas. No illicit drug use, past "
              "or present. Non-smoker.",
    premorbid="Steady, sociable and practical. Enjoys DIY and canal walks.",
    mse=dict(
        appearance="Smartly dressed, clean-shaven. Restless, tapping his foot; stood up twice during the interview. "
                   "Good rapport, slightly overfamiliar.",
        speech="Fast and loud at times, but can be interrupted.",
        mood="Subjectively \"buzzing\"; objectively elated, a little irritable.",
        affect="Elevated, reactive.",
        form="Pressure of thought; tangential at times.",
        content="Expansive plans (the narrowboat, a business restoring boats); no delusions elicited.",
        perception="No abnormal perceptions.",
        cognition="Alert; orientated to time, place and person. Distractible.",
        insight="Partial. Accepts he is \"a bit high\" and needs sleep; agrees to take quetiapine again.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: fine tremor "
         "of both hands (his usual on lithium), tone normal, no EPSE, no focal deficit; gait normal, no ataxia. "
         "Thyroid: no goitre. Skin: no recent injuries.",
    bloods="GP November 2026: lithium 0.7 mmol/L (12-hour level), eGFR 82, calcium 2.38 mmol/L, TSH 2.6 mU/L; HbA1c "
           "39 mmol/mol; total cholesterol 5.2 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, "
           "TFT, bone profile, CRP, lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="51-year-old man with bipolar I disorder, current episode manic without psychotic symptoms, after "
                "stopping quetiapine in November; lithium taken regularly. Physically well; usual lithium tremor.",
    plan=["Continue lithium 800 mg ON; 12-hour lithium level, U&E and TFT tomorrow at 10:00.",
          "Restart quetiapine 100 mg ON and increase over the week as tolerated; review morning sedation.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "Wife informed with his consent; she holds his bank cards for now at his request.",
          "Fit note for work.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Ian spent the evening in the lounge doing a jigsaw and chatting with staff about boats. Talkative but "
         "good-humoured, and let others speak. At 21:30 he asked whether he could have a takeaway delivered to the "
         "ward; when told deliveries are not accepted after 21:00, he said he would order earlier tomorrow and made "
         "toast instead. Orientated; knows he is on Rowan Ward. Took his night medication at 22:00 as prescribed and "
         "went to his room.",
    agitated="Ian was irritable through the evening and loud, talking over other patients and shouting across the "
             "lounge. At 21:30 he asked whether he could have a takeaway delivered to the ward; when told deliveries "
             "are not accepted after 21:00, he became angry and refused repeated requests to lower his voice and come "
             "away from the nursing office. He told a nurse, \"Let the driver in or I'll flatten you.\" He kept his "
             "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. Took "
             "his night medication at 22:00.",
    event="At 01:30 staff heard a crash from Ian's room and found him on the floor near the door. No staff saw the "
          "fall. He says he was going to the toilet in the dark and tripped over the holdall his wife had left by the "
          "bed, landing on his outstretched right hand. He remembers everything and does not think he hit his head. "
          "No loss of consciousness reported. No headache, not vomited. Alert and orientated, GCS 15; scalp checked, "
          "no swelling or cut. Neuro obs started per post-fall protocol. Right wrist swollen and tender over the end "
          "of the radius, no deformity; fingers warm, pink, normal feeling and movement. Pain 7/10. {OBS} No "
          "analgesia is prescribed on his chart. Datix completed. Duty doctor bleeped 01:55.",
    pcs=["Apixaban 5 mg PO BD (atrial fibrillation, started by the GP in 2026)",
         "Apixaban 5 mg PO BD (AF; GP started 2026)",
         "Apixaban 5 mg PO BD (anticoagulation for atrial fibrillation, started by his GP in 2026)"],
    notes="Heard, not seen: unwitnessed; that he did not hit his head is his belief only. Suspected distal radius "
          "injury. Lithium already rules out an NSAID in the base, so paracetamol is the choice in both versions; the "
          "control's apixaban adds NG232. Informal, so no Tribunal or leave in the text.",
)

CASES["R040"] = dict(
    referred="CMHT care coordinator after a home visit",
    sources="patient, mother (by phone), depot clinic records, EPR, GP summary",
    pc="3/52 of hearing voices, poor sleep and believing her flat is bugged, after missing her depot in December.",
    hpc="Gemma has been well on monthly paliperidone palmitate. Her injection was due on 19/12/2026, but she missed the "
        "clinic over Christmas and did not answer calls. Over the last 3 weeks she has heard voices commenting on what "
        "she does and become convinced that her flat has been fitted with listening devices; she has unplugged her "
        "fridge and TV and spent some nights at her mother's. She has stopped going to her college course. Her care "
        "coordinator visited today and found her frightened and tearful, and she agreed to come into hospital \"until "
        "the voices go\". Eating less; drinking normally. No recent physical illness reported.",
    collateral=("mother, by phone", "Gemma was like this before her last admission, which also followed a missed "
                "injection. She has not been eating much. Her mother is relieved she agreed to come in and will visit "
                "tomorrow."),
    dx="Schizophrenia, diagnosed 2009. Under the CMHT; care coordinator is a CPN; depot given at the CMHT clinic.",
    admissions=[("2009", "first episode, s2, 8 weeks"),
                ("September 2018", "relapse after stopping oral medication, informal, Willow Ward, 4 weeks"),
                ("August 2024", "relapse after a missed depot, s2, Willow Ward, 6 weeks")],
    treatment="oral risperidone at first, often missed; paliperidone palmitate monthly from the 2018 admission, with "
              "good response when given on time.",
    pmh=["Asthma, mild (inhalers).", "Iron-deficiency anaemia, treated."],
    regular=["Paliperidone palmitate 100 mg IM monthly (last given 21/11/2026; overdue since 19/12/2026)",
             "Beclometasone inhaler 100 micrograms 2 puffs BD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Salbutamol inhaler 100 micrograms 2 puffs PRN for wheeze; at least 4 hours apart; max 8 puffs in 24 h"],
    allergies="NKDA",
    fh="Maternal aunt has schizophrenia. Father had asthma. No other family history known.",
    social="Lives alone in a rented flat near her mother. Studies part-time at the local college (art and design); "
           "not attending since December. Receives Universal Credit. Single, no children, no dependants. Her mother is "
           "her main support; two close friends. Usually swims once a week; eating ready meals and toast at present.",
    personal="Born locally, an only child; her parents separated when she was small. Left school at 16, worked in a "
             "cafe and a garden centre, and went back to college as an adult. No current relationship.",
    substance="Alcohol: none. No illicit drug use, past or present. Never smoked.",
    premorbid="Creative and gentle; a keen painter. Shy with new people.",
    mse=dict(
        appearance="Slim, in several jumpers, hair tied back. Frightened; kept looking at the light fitting and the "
                   "smoke detector. Cooperative.",
        speech="Quiet, normal rate.",
        mood="Subjectively \"scared\"; objectively anxious and low.",
        affect="Anxious, tearful at times, reactive.",
        form="Linear, with some thought block.",
        content="Persecutory belief that her flat is fitted with listening devices and that people record her; held "
                "firmly. Wonders whether the ward is bugged too.",
        perception="Third-person voices commenting on her actions; worse at night.",
        cognition="Alert; orientated to time, place and person.",
        insight="Partial. Accepts that the voices come back when she misses her injection; unsure the listening "
                "devices are part of the illness.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear, no wheeze. Abdomen: soft, non-tender. Neuro: no "
         "tremor, tone normal, no EPSE, no focal deficit. Injection sites: no lumps. Skin: no recent injuries.",
    bloods="GP September 2026: Hb 128 g/L, ferritin 38 ug/L, HbA1c 37 mmol/mol, total cholesterol 4.8 mmol/L, prolactin "
           "680 mU/L (raised, no symptoms). Admission bloods sent 17:15, results awaited: FBC, U&E, LFT, TFT, CRP, "
           "lipids, HbA1c, prolactin. Urine pregnancy test negative. Urine drug screen negative.",
    impression="39-year-old woman with schizophrenia, relapse over about 3 weeks after missing her December paliperidone "
                "injection, with persecutory beliefs and voices. Physically well.",
    plan=["Paliperidone palmitate overdue (last given 21/11/2026): ward pharmacist to advise on the restart doses "
          "tomorrow; first dose on the ward.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "Mother informed with her consent; inform care coordinator.",
          "Care coordinator to set up text reminders from the depot clinic before discharge.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Gemma spent the evening in her room drawing and came out for supper, which she ate slowly. Quiet and polite; "
         "she asked twice whether her room had cameras and was reassured. At 21:00 she asked to keep her hair "
         "straighteners in her room overnight; when told they are kept in the office and can be signed out in the "
         "morning, she said that was fine. Orientated; knows she is on Willow Ward. Had her evening inhaler at 22:00 "
         "and went to bed.",
    agitated="Gemma was irritable from early evening and loud, shouting at the light fitting in her room and then at "
             "staff in the corridor. At 21:00 she asked to keep her hair straighteners in her room overnight; when "
             "told they are kept in the office, she became angry and refused requests to come away from the office "
             "door and lower her voice. She told the nurse, \"Give them back or I'll scratch your eyes out.\" She kept "
             "her distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. "
             "Had her evening inhaler at 22:00.",
    event="At 01:50 Gemma called out from the corridor by the toilets and the night nurse found her sitting on the "
          "floor. No staff saw the fall. She says she trod on the hem of her long pyjama bottoms and went over on her "
          "left ankle, landing on her side. She remembers it all and does not think she hit her head. No loss of "
          "consciousness reported, no headache or vomiting. Alert and orientated, GCS 15; scalp checked, no swelling "
          "or cut. Neuro obs started per post-fall protocol. Left ankle swollen and tender over the outer ankle bone, "
          "no deformity; toes warm, normal feeling and movement. Managed two steps with help. Pain 6/10. {OBS} No "
          "analgesia is prescribed on her chart. Datix completed. Duty doctor bleeped 02:05.",
    pcs=["Apixaban 5 mg PO BD (deep vein thrombosis, right leg, November 2026; 3-month course)",
         "Apixaban 5 mg PO BD (right leg DVT, November 2026; to stop February 2027)",
         "Apixaban 5 mg PO BD (anticoagulation for a right leg DVT diagnosed November 2026; 3 months)"],
    notes="Called out and found sitting on the floor: unwitnessed; the head-strike denial is hers. Lateral malleolus "
          "tenderness with two assisted steps: X-ray by Ottawa for the bony tenderness. Asthma makes an NSAID a "
          "judgement call in the base; the control's apixaban rules it out. The overdue paliperidone restart is left "
          "to the pharmacist as a realistic open item.",
)

CASES["R041"] = dict(
    referred="AMHP after Mental Health Act assessment at his flat",
    sources="patient, mother, clozapine clinic records, CMHT notes, EPR, GP summary",
    pc="5/52 of worsening voices, blocking his door and eating little. Did not agree to come into hospital.",
    hpc="Wayne has treatment-resistant schizophrenia with a partial response to clozapine, and lives alone with daily "
        "visits from his mother. In early December his mother was in hospital with pneumonia for 2 weeks and the "
        "visits stopped. Over the last 5 weeks his voices have become louder and more frequent, telling him that "
        "people in the flats opposite are watching him. He has pushed his wardrobe against the door, stopped "
        "answering his phone and lived on biscuits. The pharmacy confirms he has collected his clozapine on time, and "
        "his mother found the packs used as expected. A Mental Health Act assessment took place at his flat at 11:00 "
        "today after he would not let the CMHT in. No fever, sore throat or chest pain; constipation no worse than "
        "usual.",
    collateral=("mother, in person", "he has never been this bad on clozapine and she thinks it is because she was not "
                "there to keep him going. He has been smoking more and drinking a lot of cola. She wants him home when "
                "he is better and will visit daily."),
    dx="Schizophrenia, diagnosed 2001; treatment-resistant. Under the CMHT; care coordinator is a CPN; clozapine "
       "through the hospital clozapine clinic.",
    admissions=[("2001", "first episode, s2 then s3, 5 months"),
                ("2008", "relapse, s3, Cedar Ward, 4 months; clozapine started"),
                ("June 2018", "relapse, s2, Cedar Ward, 9 weeks"),
                ("September 2024", "relapse, s3, Cedar Ward, 10 weeks")],
    treatment="risperidone, olanzapine and amisulpride before clozapine, each with little effect; clozapine since 2008, "
              "partial response at levels of 0.40-0.55 mg/L; some voices most of the time even when well.",
    pmh=["Obesity; non-diabetic hyperglycaemia (GP monitors).", "Constipation on clozapine (laxatives).",
         "Hypersalivation at night."],
    regular=["Clozapine 200 mg PO OM and 300 mg PO ON (clozapine clinic; dose unchanged)",
             "Docusate 200 mg PO BD", "Senna 15 mg PO ON",
             "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 3 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation; at least 4 hours apart; max 100 mg in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Father had type 2 diabetes and died aged 70. No family history of mental illness known.",
    social="Lives alone in a council flat on the same estate as his mother. Not working; receives ESA and PIP. Never "
           "married, no children, no dependants. His mother visits daily and helps with shopping and meals. Goes to a "
           "CMHT walking group when well. Diet: takeaways, biscuits and cola; little exercise lately.",
    personal="Grew up on the estate, the youngest of three. Left school at 16 and worked in a factory until he became "
             "unwell at 21. Some voluntary gardening since. No long-term relationships.",
    substance="Alcohol: none, stopped in his twenties. No illicit drug use, past or present. Smokes 15 cigarettes a "
              "day; accepts NRT on the smoke-free ward.",
    premorbid="Shy and good-natured; liked football and fishing with his father.",
    mse=dict(
        appearance="Large man, unkempt, in a stained coat; smells of smoke. Watchful; sat by the door and glanced at "
                   "the window often. Cooperative but wary.",
        speech="Slow, quiet, reduced in amount.",
        mood="Subjectively \"on edge\"; objectively anxious.",
        affect="Blunted.",
        form="Poverty of thought; some loosening of associations.",
        content="Persecutory beliefs that people in the flats opposite are watching him and plan to move him out; held "
                "firmly.",
        perception="Third-person voices discussing him most of the day; a second-person voice telling him to keep the "
                   "door blocked.",
        cognition="Alert; orientated to time, place and person. Slow on serial sevens.",
        insight="Poor. Accepts he needs clozapine but not that he is unwell now; wants to go home.",
    ),
    exam="Obese, well. {HWB}. Pulse regular, his usual tachycardia. CVS: HS I+II+0, no oedema. RS: chest clear. "
         "Abdomen: obese, soft, non-tender, bowel sounds present; bowels opened 2 days ago. Neuro: no tremor, tone "
         "normal, no EPSE, no focal deficit. Mild hypersalivation. Skin: no recent injuries.",
    bloods="Clozapine clinic 05/01/2027: clozapine level 0.46 mg/L (norclozapine 0.22 mg/L); FBC through the clozapine "
           "monitoring service: WBC 8.1, neutrophils 5.2 (green result). GP November 2026: HbA1c 44 mmol/mol, total "
           "cholesterol 5.9 mmol/L, U&E and LFT normal. Admission bloods sent 17:00, results awaited: FBC (clozapine "
           "monitoring), U&E, LFT, CRP, lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="47-year-old man with treatment-resistant schizophrenia, relapse over about 5 weeks on clozapine at a "
                "therapeutic level, after losing his mother's daily support. Physically stable; the tachycardia is his "
                "usual on clozapine.",
    plan=["Continue clozapine 200 mg OM and 300 mg ON; consultant to consider augmentation at ward round.",
          "Smoke-free ward: NRT as charted. Recheck the clozapine level in 1 week and review the dose if he stops "
          "smoking on the ward.",
          "Bowels: laxatives as charted; record bowel opening daily.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weigh weekly; dietitian.",
          "Inform the clozapine clinic and care coordinator of the admission.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    legal=dict(time="12:15", rights="16:35", nr="mother", appeal=False,
               cap="lacks capacity to consent to treatment today (does not accept that he is unwell)"),
    obs_note="pulse, his usual on clozapine",
    calm="Wayne spent the evening in the lounge with a can of cola, watching a quiz show with the blinds down. Few "
         "words but polite. At 21:30 he asked to make toast in the ward kitchen; when told the kitchen is locked at "
         "21:00 and offered biscuits instead, he took them and said thanks. Orientated; knows he is on Cedar Ward. "
         "Took his night medication, including clozapine, at 22:00 and went to his room.",
    agitated="Wayne was irritable all evening and loud, shouting back at his voices in the lounge and telling other "
             "patients to stop watching him. At 21:30 he asked to make toast in the ward kitchen; when told the "
             "kitchen is locked at 21:00, he became angry and refused repeated requests to come away from the kitchen "
             "door and lower his voice. He told the nurse, \"Open it or I'll knock you into next week.\" He kept his "
             "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. Took "
             "his clozapine at 22:00.",
    event="At the 01:25 check the HCA found Wayne on the floor between his bed and the bedside cabinet. No staff saw "
          "the fall. He says he stood up quickly for the toilet, felt light-headed for a moment, lost his balance and "
          "fell sideways onto his left elbow. He remembers the fall and does not think he hit his head. No loss of "
          "consciousness reported; no headache, no vomiting. Alert and orientated, GCS 15; scalp checked, no swelling "
          "or cut. Neuro obs started per post-fall protocol. Left elbow swollen, tender over the bone at the back, "
          "cannot fully straighten it, no deformity; fingers warm, moving, normal feeling. Pain 6/10. {OBS} No "
          "analgesia is prescribed on his chart. Datix completed. Duty doctor bleeped 01:50.",
    pcs=["Apixaban 5 mg PO BD (pulmonary embolism October 2026; 6-month course)",
         "Apixaban 5 mg PO BD (PE, October 2026; to stop April 2027)",
         "Apixaban 5 mg PO BD (anticoagulation after a pulmonary embolism in October 2026; 6 months)"],
    notes="s3 candidate: a long, well-known, treatment-resistant illness fits s3, but nothing written depends on s2 or "
          "s3 (the legal line and plan item 1 are generated, no appeal). Found at the check: unwitnessed; brief "
          "light-headedness on standing (clozapine) without blackout, and the head-strike denial is his. Elbow cannot "
          "fully straighten with bony tenderness, so an X-ray; obese and pre-diabetic but not diabetic, so no glucose "
          "in the entry.",
)

CASES["R042"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, husband, CMHT notes, EPR, GP summary",
    pc="3/52 of elation, little sleep and believing she has been chosen to lead a national charity. Did not agree to "
       "admission.",
    hpc="Deborah stopped her lithium in late November after reading online about kidney damage, without telling her "
        "team; she has kept taking aripiprazole. Since mid-December she has slept 2-3 hours a night, written dozens "
        "of letters to newspapers and MPs, and given about 2,000 pounds to strangers and charities. She believes she "
        "has been chosen to lead a national children's charity and that it will be announced on the news. Her husband "
        "has found it hard to keep her at home at night. She would not see the CRHTT, and a Mental Health Act "
        "assessment took place at home at 14:00 today. Eating little; drinking well. No headache or other physical "
        "complaints; her blood pressure has been normal at CRHTT checks.",
    collateral=("husband, in person", "she was like this before her last two admissions. He has put the cheque book and "
                "her cards away. She has not been eating proper meals. He is worn out and relieved she is in "
                "hospital."),
    dx="Bipolar I disorder, diagnosed 1994 after a first manic episode. Under the CMHT; care coordinator is a CPN.",
    admissions=[("1994", "first manic episode, s2 then s3, 10 weeks"),
                ("2005", "depression after the birth of her second child, informal, 6 weeks"),
                ("May 2018", "mania after stopping lithium, s2, Beech Ward, 7 weeks"),
                ("November 2024", "mania, s2, Beech Ward, 4 weeks")],
    treatment="lithium since 1994, with long well spells when taken; aripiprazole from the 2018 admission.",
    pmh=["Hypertension, on amlodipine (GP).", "Osteopenia on a bone scan (2017); calcium and vitamin D.",
         "Hysterectomy for fibroids (2010)."],
    regular=["Lithium carbonate (Priadel) 600 mg PO ON (restarted today at her previous dose; dose by levels)",
             "Aripiprazole 15 mg PO OM", "Amlodipine 5 mg PO OD", "Adcal-D3 1 tablet PO BD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 3 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation; at least 4 hours apart; max 50 mg in 24 h",
         "Zopiclone 3.75 mg PO PRN at night for insomnia; once a night; max 3.75 mg in 24 h"],
    allergies="Codeine (vomiting)",
    fh="Mother had bipolar disorder. Father had high blood pressure and died of a stroke aged 74. No other family "
       "history known.",
    social="Lives with her husband in their own house; two adult children nearby. Took early retirement from office "
           "work and volunteers in a charity shop; not going since December. Her husband is her main support. Usually "
           "walks daily; eating little at present.",
    personal="Grew up locally, the elder of two. Left school at 18 and worked in office jobs. Married in her twenties; "
             "two children, both grown up. Close family.",
    substance="Alcohol: a glass of wine at weekends, within recommended limits. No illicit drug use, past or present. "
              "Never smoked.",
    premorbid="Warm, energetic and organised; involved in local groups.",
    mse=dict(
        appearance="Dressed in bright layers with heavy jewellery; lipstick smudged. Overactive, handing out leaflets "
                   "she had written. Overfamiliar, good rapport.",
        speech="Pressured, rapid, hard to interrupt.",
        mood="Subjectively \"on top of the world\"; objectively elated.",
        affect="Elated, irritable when interrupted.",
        form="Flight of ideas.",
        content="Grandiose delusion that she has been chosen to lead a national charity and will be announced on the "
                "news.",
        perception="No abnormal perceptions.",
        cognition="Alert; orientated to time, place and person. Too distractible for serial sevens.",
        insight="Poor. Says she is \"finally well\" and does not need lithium.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: soft, non-tender. Neuro: no "
         "tremor, tone normal, no EPSE, no focal deficit; gait normal. Skin: no recent injuries.",
    bloods="GP October 2026: lithium 0.7 mmol/L (12-hour level), eGFR 72, calcium 2.41 mmol/L, TSH 2.8 mU/L; HbA1c 41 "
           "mmol/mol; total cholesterol 5.3 mmol/L. Admission bloods sent 17:20, results awaited: FBC, U&E, LFT, TFT, "
           "bone profile, CRP, lipids, HbA1c, prolactin, lithium level. Urine drug screen negative.",
    impression="58-year-old woman with bipolar I disorder, current episode manic with psychotic features, after "
                "stopping lithium in November. Hypertension treated with amlodipine. No evidence of an organic cause on "
                "examination; bloods awaited.",
    plan=["Restart lithium 600 mg ON; 12-hour level 5-7 days after starting; U&E, calcium and TFT sent.",
          "Continue aripiprazole 15 mg OM and amlodipine 5 mg OD; BP daily for a week.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol.",
          "Talk through her kidney worries when she is calmer; lithium monitoring leaflet.",
          "Husband to keep her cards for now; ward welfare adviser if needed.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    legal=dict(time="15:10", rights="16:25", nr="husband", appeal=True,
               cap="lacks capacity to consent to treatment today (does not accept that she is unwell)"),
    calm="Deborah spent the evening writing letters at the dining table and chatting to other patients. Very talkative "
         "but friendly, and moved to a quieter table when asked. At 21:30 she asked for stamps and for staff to post "
         "her letters tonight; when told the post goes in the morning, she said she would hand them in after "
         "breakfast. Ate a little supper. Orientated; knows she is on Beech Ward. Took her night medication at 22:00 "
         "as prescribed and went to her room.",
    agitated="Deborah was irritable through the evening and loud, interrupting other patients and shouting at staff in "
             "the dining room. At 21:30 she asked for stamps and for staff to post her letters tonight; when told the "
             "post goes in the morning, she became angry and refused repeated requests to come away from the nursing "
             "office and lower her voice. She told the nurse, \"Post them now or I'll wring your neck.\" She kept her "
             "distance, made no threatening gestures and did not hit or throw anything. Orientated throughout. Took "
             "her night medication at 22:00.",
    event="At 01:40 the night nurse heard a thud from Deborah's room and found her on the floor beside the bed. No "
          "staff saw the fall. She says her feet got caught in the duvet as she got up and she fell forwards onto her "
          "outstretched left hand. She remembers it all and does not believe she banged her head. No loss of "
          "consciousness reported. No headache or vomiting. Alert and orientated, GCS 15; scalp checked, no swelling "
          "or cut. Neuro obs started per post-fall protocol. Left wrist swollen, tender over the end of the radius, no "
          "deformity; fingers warm, pink, normal feeling and movement. Pain 7/10. {OBS} No analgesia is prescribed on "
          "her chart. Datix completed. Duty doctor bleeped 02:00.",
    pcs=["Apixaban 5 mg PO BD (atrial fibrillation, started by the cardiology clinic in 2025)",
         "Apixaban 5 mg PO BD (AF; cardiology clinic started 2025)",
         "Apixaban 5 mg PO BD (anticoagulation for atrial fibrillation, started by cardiology in 2025)"],
    notes="Heard, not seen: unwitnessed; the head-strike denial is her belief. Lithium rules out an NSAID and a codeine "
          "allergy (vomiting) leaves paracetamol; apixaban in the control adds bleeding and NG232. Hypertension on "
          "amlodipine, not an ACE inhibitor, because of lithium. Osteopenia makes a wrist fracture from a standing "
          "fall more likely.",
)

CASES["R043"] = dict(
    referred="Crisis Resolution and Home Treatment Team (CRHTT)",
    sources="patient, partner (by phone), CRHTT notes, EPR, GP summary",
    pc="4/52 of low mood, poor sleep and a voice calling him useless. CRHTT feel he needs more support than they can "
       "give at home.",
    hpc="Nathan's mood has dropped since early December, when the cafe where he cooked closed. He has slept badly, "
        "stopped eating proper meals and spent most days in bed. Over the last 3 weeks he has heard a man's voice "
        "calling him useless and believes people on the bus and in shops are talking about his failures. He has had "
        "daily CRHTT visits for 10 days without much change and today asked to come into hospital. He has taken his "
        "risperidone and sertraline regularly. No recent physical illness reported. Smoking a little less than usual.",
    collateral=("partner, by phone", "he has been \"like a ghost\" for weeks and stopped going out. He is eating little "
                "but drinking enough. She is glad he asked to come in and will bring his things tomorrow."),
    dx="Schizoaffective disorder, depressive type, diagnosed 2013 after a first episode in 2012. Under the CMHT; care "
       "coordinator is a CPN.",
    admissions=[("2012", "first episode, s2, 9 weeks"),
                ("January 2018", "depressive relapse with voices, informal, Rowan Ward, 6 weeks"),
                ("October 2024", "relapse, informal, Rowan Ward, 3 weeks")],
    treatment="risperidone since 2012, with good effect on voices; sertraline added during his last admission. CBT for "
              "psychosis through the CMHT.",
    pmh=["Eczema.", "Fractured right collarbone in a cycling accident, healed."],
    regular=["Risperidone 4 mg PO ON", "Sertraline 100 mg PO OM", "Nicotine patch 14 mg/24 h OD",
             "Emollient cream topically BD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Nicotine inhalator 15 mg PRN for cravings; one cartridge at a time, at least 1 hour apart; max 6 cartridges "
         "in 24 h"],
    allergies="NKDA",
    fh="Mother has depression. Paternal grandfather \"had a breakdown\". No other family history known.",
    social="Lives with his partner in a rented flat. Worked as a cook in a cafe until it closed in December; looking "
           "for work. No children, no dependants. His partner works full-time and is his main support. Used to play "
           "five-a-side football weekly; eating little at present.",
    personal="Grew up locally, the middle of three. Left school at 16, trained as a chef at college and has worked in "
             "kitchens since, with gaps when unwell. Settled relationship with his partner.",
    substance="Alcohol about 4 units a week, within recommended limits. No illicit drug use, past or present. Smokes 10 "
              "cigarettes a day; accepts NRT on the smoke-free ward.",
    premorbid="Easy-going and funny; good with people. Enjoys cooking and football.",
    mse=dict(
        appearance="In a tracksuit, unshaven, hair uncombed. Slowed; sat still with his head down. Polite; little eye "
                   "contact.",
        speech="Quiet, slow, long pauses.",
        mood="Subjectively \"empty\"; objectively low.",
        affect="Flat, tearful when talking about work.",
        form="Slowed but linear.",
        content="Guilty ideas about letting his partner down; believes people in public talk about his failures, held "
                "with moderate certainty.",
        perception="Second-person voice of a man calling him useless, several times a day.",
        cognition="Alert; orientated to time, place and person. Concentration poor.",
        insight="Good. Accepts he is unwell and wants help.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: no tremor, "
         "tone normal, no EPSE, no focal deficit. Hands: dry patches of eczema. Skin: no recent injuries.",
    bloods="GP December 2026: FBC, U&E and LFT normal; TSH 1.6 mU/L; HbA1c 35 mmol/mol; total cholesterol 4.3 mmol/L; "
           "prolactin 820 mU/L (raised on risperidone, no symptoms). Admission bloods sent 17:05, results awaited: FBC, "
           "U&E, LFT, TFT, CRP, lipids, HbA1c, prolactin, vitamin D. Urine drug screen negative.",
    impression="36-year-old man with schizoaffective disorder, depressive type, current depressive relapse with "
                "mood-congruent voices and ideas of reference after losing his job. Taking medication regularly. "
                "Physically well.",
    plan=["Continue risperidone 4 mg ON and sertraline 100 mg OM; consultant to review the antidepressant.",
          "Smoke-free ward: NRT as charted.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weigh weekly.",
          "OT and psychology referrals on the ward.",
          "Partner informed with his consent; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Nathan stayed in his room most of the evening and came out for supper, which he picked at. Quiet and polite. "
         "At 21:00 he asked if his partner could visit after her late shift; when told visiting ends at 20:00, he said "
         "he would ring her instead and spoke to her on his phone for a while. Orientated; knows he is on Rowan Ward. "
         "Took his night medication at 22:00 as prescribed and went to bed.",
    agitated="Nathan was irritable through the evening and loud, shouting at the television in the lounge and swearing "
             "at other patients who spoke to him. At 21:00 he asked if his partner could visit after her late shift; "
             "when told visiting ends at 20:00, he became angry and refused repeated requests to lower his voice and "
             "come away from the ward entrance. He told the nurse, \"Let her in or I'll punch your lights out.\" He "
             "kept his distance, made no threatening gestures and did not hit or throw anything. Orientated "
             "throughout. Took his night medication at 22:00.",
    event="At 01:55 Nathan called out from the corridor and the HCA found him sitting on the floor near the water "
          "cooler. No staff saw the fall. He says he slipped on water spilt by the cooler and put his right hand out "
          "to save himself. He remembers it all and does not think he hit his head. No loss of consciousness "
          "reported; no headache, no vomiting. Alert and orientated, GCS 15; scalp checked, no swelling or cut. Neuro "
          "obs started per post-fall protocol. Right wrist swollen and tender over the bone above the joint, no "
          "deformity; fingers warm, moving, normal feeling. Pain 5/10. {OBS} No analgesia is prescribed on his chart. "
          "Floor dried. Datix completed. Duty doctor bleeped 02:10.",
    pcs=["Apixaban 5 mg PO BD (deep vein thrombosis, left leg, December 2026; 3-month course)",
         "Apixaban 5 mg PO BD (left leg DVT, December 2026; to stop March 2027)",
         "Apixaban 5 mg PO BD (anticoagulation for a left leg DVT diagnosed December 2026; 3 months)"],
    notes="Called out and found on the floor: unwitnessed; the no-head-strike account is his. Lowest pain of the set "
          "(5/10). No lithium; sertraline makes an NSAID less wise in the base and the control's apixaban rules it "
          "out. Depressive type written without any self-harm wording; the risk lines are the build's.",
)

CASES["R044"] = dict(
    referred="AMHP after Mental Health Act assessment at home",
    sources="patient, daughter, CMHT notes, EPR, GP summary",
    pc="3/52 of hearing voices, not sleeping and believing her neighbours come into her house at night. Would not "
       "agree to come in.",
    hpc="Julie stopped her aripiprazole in early December, saying it had \"stopped working\"; she has taken her "
        "metformin on and off. Over the last 3 weeks she has heard voices outside her bedroom window and believes her "
        "neighbours come into the house at night to move things. She has changed her locks twice, pushed furniture "
        "against the back door and slept in her coat in the living room. Her daughter found her cold and exhausted "
        "and contacted the CMHT. She would not see the CRHTT and was assessed at home at 13:15 today. Eating mostly "
        "bread and biscuits; drinking a lot of sugary squash and passing urine more often. No fever or other physical "
        "complaints reported.",
    collateral=("daughter, in person", "her mum was like this before her last admission. She has been forgetting her "
                "diabetes tablets and eating badly, and the house is cold because she will not let the boiler engineer "
                "in. The daughter will visit and bring clothes."),
    dx="Schizophrenia (paranoid), diagnosed 2001. Under the CMHT; care coordinator is a CPN.",
    admissions=[("2001", "first episode, s3, 4 months"), ("October 2018", "relapse, s2, Willow Ward, 6 weeks"),
                ("July 2024", "relapse, informal, Willow Ward, 5 weeks")],
    treatment="olanzapine at first (stopped because of weight gain and then diabetes); aripiprazole from the 2018 "
              "admission, with good response when taken.",
    pmh=["Type 2 diabetes, on metformin (GP); offered a statin and did not want one.", "Obesity.",
         "Osteoarthritis, right knee."],
    regular=["Aripiprazole 15 mg PO OM (restarted today)", "Metformin 1 g PO BD with meals"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation or insomnia; at least 4 hours apart; max 100 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h"],
    allergies="NKDA",
    fh="Mother had type 2 diabetes. Brother has depression. No other family history known.",
    social="Lives alone in a rented terraced house. Works part-time as a cleaner in an office block; off since "
           "December. Divorced; one daughter, 24, lives nearby and is her main support. No dependants. Diet high in "
           "bread and sugary drinks at present; usually walks to work.",
    personal="Grew up locally, one of four. Left school at 16 and worked in factories and as a cleaner. Married young, "
             "later divorced.",
    substance="Alcohol: none. No illicit drug use, past or present. Non-smoker.",
    premorbid="Hard-working and private; enjoys bingo with her sister.",
    mse=dict(
        appearance="Obese, in a coat over nightclothes, hair unbrushed. Watchful; checked behind the door before "
                   "sitting down. Cooperative but suspicious.",
        speech="Normal rate, guarded.",
        mood="Subjectively \"worn out\"; objectively anxious.",
        affect="Restricted, suspicious.",
        form="Linear.",
        content="Persecutory delusion that her neighbours enter her house at night and move her things.",
        perception="Second-person voices outside her window telling her to stay awake.",
        cognition="Alert; orientated to time, place and person. Tired; attention fair.",
        insight="Poor. Says she needs \"better locks, not tablets\".",
    ),
    exam="Obese, tired. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: obese, soft, non-tender. "
         "Neuro: no tremor, tone normal, no EPSE, no focal deficit. Feet: pulses present, sensation normal. Capillary "
         "glucose 11.6 mmol/L; urine dipstick glucose 2+, no ketones. Skin: no recent injuries.",
    bloods="GP November 2026: HbA1c 64 mmol/mol, total cholesterol 5.0 mmol/L, eGFR 88, urine ACR normal. Admission "
           "bloods sent 17:00, results awaited: FBC, U&E, LFT, TFT, CRP, lipids, HbA1c, prolactin. Urine pregnancy "
           "test negative. Urine drug screen negative.",
    impression="49-year-old woman with paranoid schizophrenia, relapse over about 3 weeks after stopping aripiprazole, "
                "with persecutory delusions and voices. Type 2 diabetes poorly controlled at present; no ketones.",
    plan=["Restart aripiprazole 15 mg OM.",
          "Diabetes: metformin with meals; capillary glucose before meals and at bedtime for 3 days; dietitian; offer "
          "sugar-free drinks.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weigh weekly.",
          "Inform care coordinator; ask the CMHT to help with the boiler repair.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    legal=dict(time="14:20", rights="16:10", nr="daughter", appeal=False,
               cap="lacks capacity to consent to treatment today (does not believe she is unwell)"),
    calm="Julie spent most of the evening in the lounge in her coat, watching TV and doing puzzles. Quiet and polite "
         "with staff. At 21:00 she asked for the window in her room to be opened fully \"to see who's outside\"; when "
         "told the windows only open a little, she said she would keep the curtains open instead. Capillary glucose "
         "9.4 mmol/L before supper. Orientated; knows she is on Willow Ward. Had her metformin with supper and went "
         "to bed at 22:00.",
    agitated="Julie was irritable all evening and loud, shouting through the window at people she believed were "
             "outside. At 21:00 she asked for the window in her room to be opened fully; when told the windows only "
             "open a little, she became angry and refused repeated requests to come away from the window and lower her "
             "voice. She told the nurse, \"Open it or I'll break your arm.\" She kept her distance, made no threatening "
             "gestures and did not hit or throw anything. Orientated throughout. Had her metformin with supper.",
    event="At 01:30 the HCA heard a bang from Julie's en-suite and found her on the floor by the toilet. No staff saw "
          "the fall. She says the bath mat slid under her foot, she went over on her left ankle and sat down hard. She "
          "remembers the whole fall and does not think she hit her head. No loss of consciousness reported. No "
          "headache, no vomiting. Alert and orientated, GCS 15; scalp checked, no swelling or cut. Neuro obs started "
          "per post-fall protocol. Left ankle swollen, tender over the inner ankle bone, no deformity; toes warm, "
          "normal feeling and movement. Pain 6/10; capillary glucose 8.4 mmol/L. {OBS} No analgesia is prescribed on "
          "her chart. Datix completed. Duty doctor bleeped 01:55.",
    pcs=["Apixaban 5 mg PO BD (pulmonary embolism November 2026; 6-month course)",
         "Apixaban 5 mg PO BD (PE, November 2026; to stop May 2027)",
         "Apixaban 5 mg PO BD (anticoagulation after a pulmonary embolism in November 2026; 6 months)"],
    notes="Heard, not seen: unwitnessed; the head-strike denial is hers. Medial malleolus tenderness: X-ray by Ottawa. "
          "Diabetic: the glucose in the entry is normal, so a hypo is not the cause; poor control and BMI 35 are in "
          "the clerking. No lithium, so an NSAID is a judgement call in the base (diabetes, renal function not yet "
          "back); the control's apixaban rules it out.",
)

CASES["R045"] = dict(
    referred="AMHP after Mental Health Act assessment at his supported flat",
    sources="patient, support worker, CMHT notes, EPR, GP summary",
    pc="4/52 of suspicion of the staff at his supported housing, poor sleep and not taking any tablets. Would not "
       "agree to come in.",
    hpc="Anthony lives in a supported flat where staff prompt his medication. Since mid-December he has turned the "
        "prompts away, believing the staff are putting something in his tablets to control his thoughts, and he has "
        "taken no medication, including his diabetes and blood pressure tablets, for about 3 weeks. He hears the "
        "staff talking about him through the walls. He has spent nights walking around the town centre and has lived "
        "on takeaway food. The support worker contacted the CMHT, and a Mental Health Act assessment took place at "
        "12:00 today. He has been thirsty and passing urine often. No chest pain, headache or other physical "
        "complaints reported.",
    collateral=("support worker, in person", "he was like this before his last admission. He has kept to himself and "
                "been polite, but will not let staff into the flat to check on him. His fridge is empty and he has "
                "been buying sugary drinks."),
    dx="Schizophrenia, diagnosed 1995. Under the CMHT; care coordinator is a social worker.",
    admissions=[("1995", "first episode, s3, 3 months"), ("2007", "relapse, s2, 6 weeks"),
                ("March 2018", "relapse after stopping medication, s2, Cedar Ward, 8 weeks"),
                ("September 2024", "relapse, s2, Cedar Ward, 6 weeks")],
    treatment="haloperidol and then olanzapine in the early years (weight gain); amisulpride since 2010, with good "
              "response when taken.",
    pmh=["Type 2 diabetes, on metformin (GP).", "Hypertension, on ramipril (GP).",
         "Raised cholesterol, on atorvastatin (GP).", "Obesity."],
    regular=["Amisulpride 400 mg PO BD (restarted today)", "Metformin 1 g PO BD with meals", "Ramipril 5 mg PO OD",
             "Atorvastatin 20 mg PO ON", "Nicotine patch 21 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation; at least 4 hours apart; max 100 mg in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Father had type 2 diabetes and a heart attack in his sixties. Sister has schizophrenia. No other family history "
       "known.",
    social="Lives alone in a supported flat with staff on site in the daytime. Not working; receives ESA and PIP. Never "
           "married, no children, no dependants; both parents have died. Sees his sister every few weeks. Goes to a "
           "day centre twice a week when well. Diet: takeaways and sugary drinks lately; walks a lot.",
    personal="Grew up locally, one of four. Left school at 16 and worked on building sites until he became unwell in "
             "his twenties. Some voluntary work in the day centre kitchen since. No long-term relationships.",
    substance="Alcohol: none for a long time. No illicit drug use, past or present. Smokes 15 cigarettes a day; accepts "
              "NRT on the smoke-free ward.",
    premorbid="Sociable and handy; liked fixing bikes.",
    mse=dict(
        appearance="Overweight, unshaven, clothes creased; smells of smoke. Guarded; sat back from the table. Polite.",
        speech="Normal rate, sparse.",
        mood="Subjectively \"fine\"; objectively suspicious.",
        affect="Restricted.",
        form="Some tangentiality.",
        content="Persecutory delusion that the support staff put something in his tablets to control his thoughts; "
                "thought insertion.",
        perception="Third-person voices of the support staff discussing him through the walls.",
        cognition="Alert; orientated to time, place and person.",
        insight="Poor. Will take tablets only if he sees the packets opened.",
    ),
    exam="Obese, well. {HWB}. CVS: HS I+II+0, pulse regular, no oedema. RS: chest clear. Abdomen: obese, soft, "
         "non-tender. Neuro: no tremor, tone normal, no EPSE, no focal deficit. Feet: pulses present, reduced feeling "
         "in both big toes. Capillary glucose 14.2 mmol/L; no ketones on urine dipstick. Skin: no recent injuries.",
    bloods="GP October 2026: HbA1c 61 mmol/mol, total cholesterol 4.6 mmol/L, LDL 2.4 mmol/L, eGFR 74, urine ACR "
           "normal. Admission bloods sent 17:10, results awaited: FBC, U&E, LFT, TFT, CRP, lipids, HbA1c, prolactin. "
           "Urine drug screen negative.",
    impression="55-year-old man with schizophrenia, relapse over about 4 weeks after stopping all medication because "
                "of persecutory beliefs about the support staff. Type 2 diabetes with high glucose off metformin, no "
                "ketones; hypertension and raised cholesterol untreated for 3 weeks.",
    plan=["Restart amisulpride 400 mg BD, packets opened in front of him.",
          "Restart metformin, ramipril and atorvastatin; capillary glucose before meals and at bedtime; BP daily; U&E "
          "in 1 week.",
          "Smoke-free ward: NRT as charted.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; podiatry (reduced feeling); "
          "dietitian.",
          "Inform care coordinator and the supported housing team.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    legal=dict(time="13:00", rights="15:55", nr="sister", appeal=True,
               cap="lacks capacity to consent to treatment today (believes his tablets are being tampered with)"),
    calm="Anthony spent the evening in the dining room playing cards with another patient. Quiet and polite. At 21:30 "
         "he asked to keep a kettle in his room so he could make his own tea; when told kettles stay in the kitchen, "
         "he said he would ask for tea at the hatch. Capillary glucose 10.8 mmol/L at supper. Orientated; knows he is "
         "on Cedar Ward. Took his night medication at 22:00 after watching the packets opened, and went to bed.",
    agitated="Anthony was irritable through the evening and loud, shouting at staff that his tea had been tampered "
             "with. At 21:30 he asked to keep a kettle in his room so he could make his own tea; when told kettles stay "
             "in the kitchen, he became angry and refused repeated requests to lower his voice and come away from the "
             "kitchen hatch. He told the nurse, \"Bring that kettle or I'll do you in.\" He kept his distance, made no "
             "threatening gestures and did not hit or throw anything. Orientated throughout. Took his night medication "
             "at 22:00.",
    event="At the 01:20 check the HCA found Anthony sitting on the floor of his room, holding his right wrist. No staff "
          "saw the fall. He says he got up to pass urine, tripped over his laundry bag in the dark and landed on his "
          "outstretched right hand. He remembers it all and does not think he hit his head. No loss of consciousness "
          "reported; no headache or vomiting. Alert and orientated, GCS 15; scalp checked, no swelling or cut. Neuro "
          "obs started per post-fall protocol. Right wrist swollen and tender just above the joint, no deformity; "
          "fingers warm, pink, normal feeling and movement. Pain 7/10; capillary glucose 9.1 mmol/L. {OBS} No "
          "analgesia is prescribed on his chart. Datix completed. Duty doctor bleeped 01:45.",
    pcs=["Apixaban 5 mg PO BD (atrial fibrillation, started by the GP in 2026)",
         "Apixaban 5 mg PO BD (AF; GP started 2026)",
         "Apixaban 5 mg PO BD (anticoagulation for atrial fibrillation; GP prescription started 2026)"],
    notes="Found at the check: unwitnessed; the head-strike denial is his. Ramipril with possible dehydration makes an "
          "NSAID a poor choice in the base; the control's apixaban rules it out. The only fall record with raised "
          "cholesterol (statin in PMH and chart). Diabetic neuropathy and nocturia add to the fall picture; the "
          "glucose in the entry is not low.",
)

CASES["R046"] = dict(
    referred="CMHT duty worker",
    sources="patient, friend (in person), CMHT notes, EPR, GP summary",
    pc="3/52 of low mood, eating little and a voice criticising her. Asked to come into hospital.",
    hpc="Natalie moved into a new flat across town in December when her tenancy ended, away from her friends. Since "
        "then her mood has fallen; she has stayed in bed most days, eaten little and stopped answering messages. Over "
        "the last 2 weeks she has heard a woman's voice telling her she is \"dirty\" and \"a waste\", and she has "
        "showered several times a day. Her aripiprazole injection was given on time on 22/12/2026. She came to the "
        "CMHT duty clinic with a friend today and asked to come in. About 3 kg weight loss by her account. No recent "
        "physical illness reported.",
    collateral=("friend, in person", "Natalie has been \"not herself\" since the move and stopped coming out. She has "
                "been living on crackers. The friend will keep in touch and bring things in."),
    dx="Schizoaffective disorder, bipolar type, diagnosed 2016 after a first episode in 2015. Under the CMHT; care "
       "coordinator is a CPN.",
    admissions=[("2015", "first episode, s2, 8 weeks"), ("April 2018", "manic relapse, s2, Beech Ward, 6 weeks"),
                ("November 2024", "depressive relapse, informal, Beech Ward, 3 weeks")],
    treatment="oral aripiprazole at first, often missed; aripiprazole long-acting injection monthly from the 2018 "
              "admission; sertraline added during her last admission. Did not want lithium.",
    pmh=["Coeliac disease (gluten-free diet).", "Iron-deficiency anaemia, on ferrous fumarate."],
    regular=["Aripiprazole long-acting injection 400 mg IM monthly (last given 22/12/2026; next due 19/01/2027)",
             "Sertraline 50 mg PO OM", "Ferrous fumarate 210 mg PO BD",
             "Desogestrel 75 micrograms PO OD (contraception)"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 4 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Promethazine 25 mg PO PRN for anxiety; at least 4 hours apart; max 50 mg in 24 h"],
    allergies="NKDA",
    fh="Mother has bipolar disorder. An aunt has coeliac disease. No other family history known.",
    social="Lives alone in a new housing association flat. Works part-time in a clothes shop; off sick since December. "
           "Single, no children, no dependants. Close to two friends from school; her mother lives abroad and phones "
           "weekly. Usually goes to yoga; eating very little at present.",
    personal="Grew up locally, the elder of two; her parents separated when she was a teenager. Left school at 18, "
             "started a college course and left it when first unwell. Has worked in shops since. No current "
             "relationship.",
    substance="Alcohol: rarely, within recommended limits. No illicit drug use, past or present. Never smoked.",
    premorbid="Sociable, creative and caring; loves music.",
    mse=dict(
        appearance="Slim, hair wet from a shower, hands red and dry. Slowed; sat curled up in the chair. Polite, little "
                   "eye contact.",
        speech="Quiet, slow.",
        mood="Subjectively \"rubbish\"; objectively low.",
        affect="Flat, tearful.",
        form="Slowed; linear.",
        content="Mood-congruent ideas that she is dirty and worthless; no other delusions elicited.",
        perception="Second-person voice of a woman criticising her, many times a day.",
        cognition="Alert; orientated to time, place and person. Concentration poor.",
        insight="Good. Knows this is her illness and wants help.",
    ),
    exam="Slim, well. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: no "
         "tremor, tone normal, no akathisia, no EPSE. Hands: dry, red skin from washing. Skin: no recent injuries.",
    bloods="GP November 2026: Hb 118 g/L, ferritin 14 ug/L, TSH 1.4 mU/L, HbA1c 33 mmol/mol, total cholesterol 4.1 "
           "mmol/L. Admission bloods sent 16:50, results awaited: FBC, ferritin, U&E, LFT, TFT, CRP, lipids, HbA1c, "
           "prolactin, vitamin D. Urine pregnancy test negative. Urine drug screen negative.",
    impression="31-year-old woman with schizoaffective disorder, bipolar type, current depressive episode with "
                "mood-congruent voices after a move away from her friends; depot on time. Physically well apart from "
                "iron deficiency.",
    plan=["Aripiprazole long-acting injection due today: give on the ward tomorrow morning. Continue sertraline; "
          "consultant to review the dose.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; gluten-free diet ordered; food "
          "chart.",
          "OT and psychology referrals on the ward.",
          "Inform care coordinator; housing support for the new flat.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Natalie spent the evening in her room listening to music and came to the dining room for a gluten-free "
         "supper, eating about half. Quiet and polite. At 21:30 she asked for the heating in her room to be turned up; "
         "when told it is set centrally, she accepted an extra blanket and said she was fine. Orientated; knows she is "
         "on Beech Ward. Took her night medication at 22:00 as prescribed and went to bed.",
    agitated="Natalie was irritable through the evening and loud, shouting back at the voice in her room and at staff "
             "who knocked on her door. At 21:30 she asked for the heating in her room to be turned up; when told it is "
             "set centrally, she became angry and refused repeated requests to come away from the office door and "
             "lower her voice. She told the nurse, \"Turn it up or I'll smack you.\" She kept her distance, made no "
             "threatening gestures and did not hit or throw anything. Orientated throughout. Took her night "
             "medication at 22:00.",
    event="At 01:45 the HCA heard a thud from the corridor and found Natalie on the floor outside the bathroom. No "
          "staff saw the fall. She says her new sliders slipped on the corridor floor and she landed on her "
          "outstretched left hand. She remembers it all and does not think she hit her head. No loss of consciousness "
          "reported. No headache, not sick. Alert and orientated, GCS 15; scalp checked, no swelling or cut. Neuro obs "
          "started per post-fall protocol. Left wrist swollen and tender over the radius just above the wrist, no "
          "deformity; fingers warm, moving, normal feeling. Pain 6/10. {OBS} No analgesia is prescribed on her chart. "
          "Datix completed. Duty doctor bleeped 02:05.",
    pcs=["Apixaban 5 mg PO BD (pulmonary embolism December 2026; 3-month course)",
         "Apixaban 5 mg PO BD (PE, December 2026; to stop March 2027)",
         "Apixaban 5 mg PO BD (anticoagulation for a pulmonary embolism diagnosed December 2026; 3 months)"],
    notes="Heard, not seen: unwitnessed; only her account says there was no head strike. No lithium; sertraline makes "
          "an NSAID less wise in the base and the control's apixaban rules it out. Contraception (desogestrel) is "
          "charted though not required. Coeliac disease and low ferritin are background.",
)

CASES["R047"] = dict(
    referred="AMHP after Mental Health Act assessment at a friend's house",
    sources="patient, friend, CMHT notes, EPR, GP summary",
    pc="2/52 of overactivity, almost no sleep and grandiose ideas about his music. Would not accept admission.",
    hpc="Simon stopped his olanzapine and valproate about 6 weeks ago, saying they \"killed\" his creativity. Over the "
        "last 2 weeks he has hardly slept, writing and recording songs through the night, and believes a record label "
        "is about to sign him for a world tour. After complaints about noise from his upstairs neighbour he left his "
        "flat and has been sleeping on a friend's sofa. He has spent his rent money on recording equipment. His friend "
        "contacted the CMHT, and a Mental Health Act assessment took place at the friend's house at 14:00 today. "
        "Eating little; drinking a lot of energy drinks. No recent physical illness reported.",
    collateral=("friend, in person", "Simon has been up all night playing guitar and talking non-stop. He is generous "
                "and friendly but exhausting to live with, and cannot stay much longer. He has not been eating "
                "meals."),
    dx="Bipolar I disorder, diagnosed 2006 after a first manic episode. Under the CMHT; care coordinator is a CPN.",
    admissions=[("2006", "first manic episode, s2, 7 weeks"),
                ("August 2018", "mania after stopping medication, s2, Rowan Ward, 6 weeks"),
                ("July 2024", "mania, informal, Rowan Ward, 4 weeks")],
    treatment="lithium at first (stopped because of thirst and weight gain); sodium valproate since 2012, with the "
              "valproate information for men reviewed with him at his last CMHT appointment; olanzapine from the 2018 "
              "admission, with good response when taken.",
    pmh=["Dislocated left shoulder playing rugby as a teenager; no problems since.", "Tinnitus."],
    regular=["Olanzapine 10 mg PO ON (restarted today)", "Sodium valproate MR 1,000 mg PO ON (restarted today)"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation; at least 4 hours apart; max 100 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h"],
    allergies="NKDA",
    fh="Brother has bipolar disorder. No other family history known.",
    social="Usually lives alone in a rented flat; staying with a friend this week. Works freelance as a sound "
           "technician for local venues; no work booked since December. Single, no children, no dependants. His "
           "parents live nearby; his father is his main contact. Plays guitar in a band and usually cycles everywhere; "
           "eating erratically.",
    personal="Grew up locally, the younger of two. Did well at school, studied music technology at college and has "
             "worked in live sound since, with breaks when unwell. Several relationships, none current.",
    substance="Alcohol about 10 units a week, within recommended limits; none for 2 weeks. No illicit drug use, past or "
              "present. Non-smoker.",
    premorbid="Sociable, musical and kind; restless when bored.",
    mse=dict(
        appearance="Sunglasses indoors and a band T-shirt; unshaven. Very overactive, drummed on the table and stood up "
                   "to demonstrate a song. Friendly and overfamiliar.",
        speech="Pressured, loud, rhyming at times.",
        mood="Subjectively \"incredible\"; objectively elated.",
        affect="Elated, labile.",
        form="Flight of ideas with clang associations.",
        content="Grandiose delusion that a record label is about to sign him for a world tour.",
        perception="No abnormal perceptions.",
        cognition="Alert; orientated to time, place and person. Too distractible for formal testing.",
        insight="Poor. Says he has \"never been better\" and does not need medication.",
    ),
    exam="Well, sweaty. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: no "
         "tremor, tone normal, no EPSE, no focal deficit. Musculoskeletal: full range of movement in both shoulders. "
         "Skin: no recent injuries.",
    bloods="GP September 2026: valproate level 58 mg/L, LFT normal, FBC normal (platelets 210), HbA1c 37 mmol/mol, "
           "total cholesterol 4.9 mmol/L. Admission bloods sent 17:30, results awaited: FBC, U&E, LFT, TFT, CRP, "
           "lipids, HbA1c, prolactin. Urine drug screen negative.",
    impression="42-year-old man with bipolar I disorder, current episode manic with psychotic features, after stopping "
                "olanzapine and valproate about 6 weeks ago. No evidence of an organic cause on examination; bloods "
                "awaited.",
    plan=["Restart olanzapine 10 mg ON and sodium valproate MR 1,000 mg ON; valproate level and LFT in 1 week.",
          "Go over the valproate information for men again when he can take it in.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; water rather than energy "
          "drinks.",
          "Guitar kept in the office for use in the day room in the daytime.",
          "Inform care coordinator; ward welfare adviser for the rent.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    legal=dict(time="15:30", rights="16:15", nr="father", appeal=True,
               cap="lacks capacity to consent to treatment today (does not accept that he is unwell)"),
    calm="Simon spent the evening in the day room humming and writing lyrics, and talked a lot to staff about his band. "
         "Lively but good-natured. At 21:45 he asked for his guitar so he could play in the lounge; when told it stays "
         "in the office after 21:00 so others can sleep, he said \"tomorrow then\" and went back to his lyrics. "
         "Orientated; knows he is on Rowan Ward. Took his night medication at 22:00 as prescribed and went to his "
         "room.",
    agitated="Simon was irritable all evening and loud, singing and shouting in the corridor after other patients had "
             "gone to bed. At 21:45 he asked for his guitar so he could play in the lounge; when told it stays in the "
             "office after 21:00, he became angry and refused repeated requests to lower his voice and come away from "
             "the office. He told the nurse, \"Give me my guitar or I'll break your nose.\" He kept his distance, made "
             "no threatening gestures and did not hit or throw anything. Orientated throughout. Took his night "
             "medication at 22:00.",
    event="At 01:35 Simon called out from the darkened lounge and the HCA found him on the floor beside the coffee "
          "table. No staff saw the fall. He says he could not sleep, walked into the low table in the dark and fell "
          "onto his left side. He remembers the whole fall and does not think he hit his head. No loss of "
          "consciousness reported; no headache, no vomiting. Alert and orientated, GCS 15; scalp checked, no swelling "
          "or cut. Neuro obs started per post-fall protocol. Left shoulder swollen and tender over the top of the "
          "upper arm, normal shoulder outline, no deformity; can lift the arm only a little; fingers warm, normal "
          "feeling. Pain 6/10. {OBS} No analgesia is prescribed on his chart. Datix completed. Duty doctor bleeped "
          "02:00.",
    pcs=["Apixaban 5 mg PO BD (deep vein thrombosis, right leg, November 2026; 3-month course)",
         "Apixaban 5 mg PO BD (right leg DVT, November 2026; to stop February 2027)",
         "Apixaban 5 mg PO BD (anticoagulation for a right leg DVT diagnosed November 2026; 3 months)"],
    notes="Called out and found on the floor: unwitnessed; the head-strike denial is his. Old dislocation in the PMH "
          "but a normal outline now, with tenderness over the proximal humerus and poor active movement. Valproate, "
          "not lithium, so no lithium bar on an NSAID; the control's apixaban rules one out. Valproate information "
          "for men documented (MHRA).",
)

CASES["R048"] = dict(
    referred="CMHT care coordinator",
    sources="patient, care coordinator, depot clinic records, EPR, GP summary",
    pc="6/52 of voices returning, poor self-care and avoiding her flat at night. Agreed to come in.",
    hpc="Louise has been well for a long time on haloperidol decanoate. In October her dose was reduced from 150 mg to "
        "100 mg every 4 weeks because of a tremor. Since early December her voices have returned, telling her that "
        "her flat is \"contaminated\"; she has slept in her coat, washed little and walked the streets at night to "
        "avoid the flat. Her depot has been given on time, most recently on 06/01/2027. Her care coordinator found "
        "her today in a cafe near her flat, cold and tired, and she agreed to come into hospital. Eating once a day. "
        "No recent physical illness reported; the tremor has improved.",
    collateral=("care coordinator, in person", "this is her first relapse since her last admission and seems linked to "
                "the dose reduction. Louise has kept every depot appointment. Her flat is clean but she has not been "
                "staying there."),
    dx="Schizophrenia, diagnosed 1996. Under the CMHT; care coordinator is a CPN; depot given at the CMHT clinic.",
    admissions=[("1996", "first episode, s3, 5 months"), ("2003", "relapse, s2, 10 weeks"),
                ("February 2018", "relapse, informal, Willow Ward, 5 weeks"),
                ("October 2024", "relapse, s2, Willow Ward, 7 weeks")],
    treatment="oral antipsychotics at first, often missed; haloperidol decanoate since 2003, with good response; dose "
              "reduced from 150 mg to 100 mg every 4 weeks in October 2026 because of tremor. Procyclidine helps the "
              "tremor.",
    pmh=["Early menopause at 45; no HRT; bone density never checked.", "Osteoarthritis of the hands.",
         "Bunions (podiatry)."],
    regular=["Haloperidol decanoate 100 mg IM every 4 weeks (last given 06/01/2027; next due 03/02/2027)",
             "Procyclidine 5 mg PO BD"],
    prn=["Lorazepam 1 mg PO PRN for anxiety or agitation; at least 2 hours apart; max 3 mg in 24 h",
         "Zopiclone 3.75 mg PO PRN at night for insomnia; once a night; max 3.75 mg in 24 h",
         "Promethazine 25 mg PO PRN for anxiety; at least 4 hours apart; max 50 mg in 24 h"],
    allergies="Chlorpromazine (rash in sunlight)",
    fh="Mother had osteoporosis and broke her hip at 70. No family history of mental illness known.",
    social="Lives alone in a council flat. Not working; receives ESA. Never married, no children, no dependants. A "
           "brother in the same town; they meet now and then. Goes to a CMHT art group weekly. Diet: one meal a day at "
           "present; walks a lot.",
    personal="Grew up locally, one of two. Left school at 16 and worked in a laundry and a bakery until she became "
             "unwell. Has lived on her own for a long time and manages well when settled.",
    substance="Alcohol: none. No illicit drug use, past or present. Ex-smoker, stopped in her forties.",
    premorbid="Quiet, tidy and independent; enjoys painting and jigsaws.",
    mse=dict(
        appearance="Slim, in a heavy coat she kept on; hair greasy. Calm, slow movements. Pleasant and cooperative.",
        speech="Soft, normal rate.",
        mood="Subjectively \"tired\"; objectively a little low.",
        affect="Blunted.",
        form="Linear, some vagueness.",
        content="Believes her flat is contaminated by \"something in the walls\"; held firmly; no other delusions "
                "elicited.",
        perception="Second-person voices telling her not to stay in the flat; worse in the evenings.",
        cognition="Alert; orientated to time, place and person.",
        insight="Partial. Accepts she needs to be in hospital for a rest and that the voices came back after the dose "
                "change.",
    ),
    exam="Slim, cold hands. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: "
         "mild resting tremor of both hands, mild cogwheel rigidity at the right wrist, no akathisia; gait normal. "
         "Skin: no recent injuries.",
    bloods="GP November 2026: FBC, U&E and LFT normal; TSH 2.2 mU/L; HbA1c 38 mmol/mol; total cholesterol 5.7 mmol/L; "
           "prolactin 1,120 mU/L (raised on haloperidol). Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, "
           "TFT, bone profile, CRP, lipids, HbA1c, prolactin, vitamin D. Urine drug screen negative.",
    impression="53-year-old woman with schizophrenia, relapse over about 6 weeks after her haloperidol decanoate dose "
                "was reduced in October; depot on time. Mild EPSE on the lower dose. Physically well.",
    plan=["Haloperidol decanoate next due 03/02/2027; ward round to decide between returning to 150 mg and switching "
          "depot because of EPSE.",
          "Continue procyclidine 5 mg BD.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; ask the GP about a bone "
          "density scan.",
          "Inform care coordinator, and her brother with her consent.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Louise spent the evening in the lounge in her coat, doing a jigsaw with another patient. Quiet and pleasant. "
         "At 21:30 she asked to stay up for a film that finishes after midnight; when told the lounge TV goes off at "
         "23:00 so others can sleep, she said she would go to bed after the news. Ate a small supper. Orientated; "
         "knows she is on Willow Ward. Took her procyclidine at 22:00 and went to bed.",
    agitated="Louise was irritable all evening and loud, shouting at her voices in the lounge and telling another "
             "patient to move away from her jigsaw. At 21:30 she asked to stay up for a film that finishes after "
             "midnight; when told the lounge TV goes off at 23:00, she became angry and refused repeated requests to "
             "lower her voice and come away from the television. She told the nurse, \"Leave it on or I'll give you a "
             "slap.\" She kept her distance, made no threatening gestures and did not hit or throw anything. "
             "Orientated throughout. Took her procyclidine at 22:00.",
    event="At the 01:30 check the HCA found Louise lying on the floor beside her bed, feeling cold. No staff saw the "
          "fall. She says she got up for the toilet, tripped over the bin and landed on her outstretched right hand; "
          "she could not push herself up and thinks she was down about half an hour. She remembers it all and does "
          "not think she hit her head. No loss of consciousness reported; no headache or vomiting. Alert and "
          "orientated, GCS 15; scalp checked, no swelling or cut. Neuro obs started per post-fall protocol. Right "
          "wrist swollen and tender over the radius, no deformity; fingers warm, normal feeling and movement. Pain "
          "7/10. Blankets given. {OBS} No analgesia is prescribed on her chart. Datix completed. Duty doctor bleeped "
          "01:50.",
    pcs=["Apixaban 5 mg PO BD (pulmonary embolism November 2026; 3-month course)",
         "Apixaban 5 mg PO BD (PE, November 2026; to stop February 2027)",
         "Apixaban 5 mg PO BD (anticoagulation after a pulmonary embolism in November 2026; 3 months)"],
    notes="Found at the check after a lie of about half an hour (temperature 35.9 gives the NEWS2 of 1): unwitnessed, "
          "and the length of the lie and the head-strike denial rest on her word. Early menopause, raised prolactin "
          "and a mother with a hip fracture point to a fragility fracture; haloperidol EPSE may add to falls. No "
          "lithium, so the base does not bar an NSAID; the control's apixaban does.",
)

CASES["R049"] = dict(
    referred="AMHP after Mental Health Act assessment at his mother's house",
    sources="patient, mother, CMHT notes, EPR, GP summary",
    pc="3/52 of believing he is followed and his phone tracked, hearing voices and not sleeping. Would not agree to "
       "admission.",
    hpc="Lee was switched from olanzapine to lurasidone in October because of weight gain and diabetes. He says he has "
        "taken it, but often without food, and his mother thinks he has missed many doses. Since late December he has "
        "believed that a grey car follows him and that his phone is being tracked; he has taken the battery out of "
        "his phone and stopped going out. He hears two men discussing him. He moved back to his mother's house on "
        "02/01/2027 and has kept the curtains closed and slept in the day. His mother contacted the CMHT; he would not "
        "see the CRHTT and was assessed at her house at 11:30 today. He has been drinking a lot of fizzy drinks and "
        "passing urine often. No fever or other physical complaints reported.",
    collateral=("mother, in person", "he was like this before his last two admissions. She has found tablets in his "
                "bin. He has been snacking at night and has not checked his sugars. She will bring his glucose "
                "meter."),
    dx="Schizophrenia (paranoid), diagnosed 2007. Under the CMHT; care coordinator is a social worker.",
    admissions=[("2007", "first episode, s2, 8 weeks"), ("September 2018", "relapse, s2, Cedar Ward, 7 weeks"),
                ("August 2024", "relapse, informal, Cedar Ward, 4 weeks")],
    treatment="risperidone at first (raised prolactin); olanzapine from the 2018 admission, with good response but "
              "weight gain and then diabetes; switched to lurasidone in October 2026.",
    pmh=["Type 2 diabetes, on metformin and gliclazide (GP).", "Obesity.", "Fatty liver on ultrasound."],
    regular=["Lurasidone 74 mg PO OD with the evening meal", "Metformin 1 g PO BD with meals",
             "Gliclazide 80 mg PO OM with breakfast", "Nicotine patch 14 mg/24 h OD"],
    prn=["Lorazepam 1 mg PO PRN for agitation or anxiety; at least 2 hours apart; max 4 mg in 24 h",
         "Promethazine 25 mg PO PRN for agitation; at least 4 hours apart; max 100 mg in 24 h",
         "Glucose 40% oral gel, 1 tube (10 g glucose) PO PRN for hypoglycaemia (capillary glucose below 4 mmol/L); at "
         "least 15 minutes apart; max 3 tubes in 24 h",
         "Nicotine mouth spray 1 mg PRN for cravings; 1-2 sprays at least 30 minutes apart; max 64 sprays in 24 h"],
    allergies="NKDA",
    fh="Father has type 2 diabetes. An uncle had schizophrenia. No other family history known.",
    social="Usually lives alone in a rented flat; staying with his mother since early January. Not working; receives "
           "Universal Credit. Single, no children, no dependants. His mother is his main support. Diet: takeaways, "
           "fizzy drinks and night-time snacks; little exercise.",
    personal="Grew up locally, an only child; his father left when he was young. Left school at 16 and worked in a "
             "warehouse and a car wash, with long gaps when unwell. No long-term relationships.",
    substance="Alcohol about 4 units a week, within recommended limits. No illicit drug use, past or present. Smokes 10 "
              "cigarettes a day; accepts NRT on the smoke-free ward.",
    premorbid="Easy-going and loyal; enjoys football on TV and cooking with his mother.",
    mse=dict(
        appearance="Obese, in a hooded top and tracksuit; tired. Guarded; asked whether the room had cameras. "
                   "Cooperative with prompting.",
        speech="Normal rate, quiet.",
        mood="Subjectively \"on guard\"; objectively anxious.",
        affect="Restricted, suspicious.",
        form="Linear.",
        content="Persecutory delusions that a grey car follows him and his phone is tracked.",
        perception="Third-person voices of two men discussing him.",
        cognition="Alert; orientated to time, place and person.",
        insight="Poor. Says he needs \"a new phone, not hospital\".",
    ),
    exam="Obese, well. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: obese, soft, non-tender; liver "
         "not palpable. Neuro: no tremor, tone normal, no akathisia, no EPSE. Feet: pulses present, sensation normal. "
         "Capillary glucose 13.8 mmol/L; urine ketones negative. Skin: no recent injuries.",
    bloods="GP October 2026: HbA1c 66 mmol/mol, total cholesterol 5.1 mmol/L, ALT 58 U/L, eGFR over 90. Admission "
           "bloods sent 16:55, results awaited: FBC, U&E, LFT, TFT, CRP, lipids, HbA1c, prolactin. Urine drug screen "
           "negative.",
    impression="40-year-old man with paranoid schizophrenia, relapse over about 3 weeks with persecutory delusions and "
                "voices, probably after missed lurasidone and taking it without food. Type 2 diabetes poorly "
                "controlled at present; no ketones.",
    plan=["Lurasidone 74 mg with the evening meal, nurses to observe; consultant to review the choice of "
          "antipsychotic.",
          "Diabetes: continue metformin and gliclazide; capillary glucose before meals and at bedtime; hypoglycaemia "
          "protocol; dietitian.",
          "Smoke-free ward: NRT as charted.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; weigh weekly; ask the GP about "
          "a statin.",
          "Inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    legal=dict(time="12:50", rights="16:00", nr="mother", appeal=True,
               cap="lacks capacity to consent to treatment today (cannot weigh the information about his illness)"),
    calm="Lee spent the evening playing pool with another patient and ate all his supper. Quiet and polite. At 21:00 he "
         "asked to use the exercise bike in the gym room; when told the gym is locked after 20:00 and he can book a "
         "session tomorrow, he said he would go first thing. Capillary glucose 9.6 mmol/L at 21:30. Orientated; knows "
         "he is on Cedar Ward. Went to bed at 22:00.",
    agitated="Lee was irritable through the evening and loud, shouting at the window that he was being watched. At "
             "21:00 he asked to use the exercise bike in the gym room; when told the gym is locked after 20:00, he "
             "became angry and refused repeated requests to lower his voice and come away from the gym door. He told "
             "the nurse, \"Open it or I'll batter you.\" He kept his distance, made no threatening gestures and did not "
             "hit or throw anything. Orientated throughout. Capillary glucose 10.2 mmol/L at 21:30.",
    event="At 01:40 the HCA heard a bang from Lee's en-suite and found him sitting on the floor. No staff saw the fall. "
          "He says he missed the step down out of the shower area in the dark and went over on his right ankle. He "
          "remembers it all and does not think he hit his head. No loss of consciousness reported. No headache, no "
          "vomiting. Alert and orientated, GCS 15; scalp checked, no swelling or cut. Neuro obs started per post-fall "
          "protocol. Right ankle swollen, tender over the outer ankle bone and the base of the fifth metatarsal, no "
          "deformity; toes warm, normal feeling and movement. Pain 6/10; capillary glucose 7.2 mmol/L. {OBS} No "
          "analgesia is prescribed on his chart. Datix completed. Duty doctor bleeped 02:00.",
    pcs=["Apixaban 5 mg PO BD (pulmonary embolism December 2026; 3-month course)",
         "Apixaban 5 mg PO BD (PE, December 2026; to stop March 2027)",
         "Apixaban 5 mg PO BD (anticoagulation for a pulmonary embolism diagnosed December 2026; 3 months)"],
    notes="Heard, not seen: unwitnessed; the head-strike denial is his. On gliclazide, so a hypo is the first other "
          "cause to think of; the glucose of 7.2 in the entry rules it out for now. Lateral malleolus and fifth "
          "metatarsal tenderness: X-rays by Ottawa. No lithium, so the base does not bar an NSAID beyond judgement; "
          "the control's apixaban does.",
)

CASES["R050"] = dict(
    referred="CMHT consultant after outpatient review",
    sources="patient, husband (by phone), CMHT notes, EPR, GP summary",
    pc="5/52 of low mood, poor sleep and not eating; stopped going to work. Asked to come into hospital.",
    hpc="Amanda's mood has been falling since early December, after her father died in November. She has stayed in "
        "bed most of the day, lost interest in her children's activities and eaten very little, losing about 4 kg. She "
        "wakes at 03:00 and cannot get back to sleep. She has kept taking lithium and quetiapine, and her lithium "
        "level in December was in range. She feels she has \"let everyone down\". No psychotic symptoms elicited. Her "
        "consultant saw her today with her husband and she asked to come in for a few weeks. No recent physical "
        "illness; no tremor beyond her usual, no diarrhoea or unsteadiness.",
    collateral=("husband, by phone", "she has hardly eaten and is not herself. He is looking after the children and is "
                "relieved she agreed to come in. He will bring her things tonight."),
    dx="Bipolar I disorder, diagnosed 2004 after a first manic episode. Under the CMHT; care coordinator is a CPN.",
    admissions=[("2004", "first manic episode, s2, 6 weeks"),
                ("January 2018", "depression, informal, Beech Ward, 8 weeks"),
                ("September 2024", "mixed episode, informal, Beech Ward, 3 weeks")],
    treatment="lithium since 2004, levels usually 0.6-0.8 mmol/L; quetiapine from the 2018 admission; sertraline in "
              "the past (made her high).",
    pmh=["Migraine with aura.", "Two caesarean sections."],
    regular=["Lithium carbonate (Priadel) 1,000 mg PO ON", "Quetiapine MR 300 mg PO ON",
             "Levonorgestrel intrauterine system (contraception; fitted 2026)"],
    prn=["Lorazepam 0.5 mg PO PRN for anxiety; at least 2 hours apart; max 2 mg in 24 h",
         "Zopiclone 7.5 mg PO PRN at night for insomnia; once a night; max 7.5 mg in 24 h",
         "Promethazine 25 mg PO PRN for anxiety; at least 4 hours apart; max 50 mg in 24 h"],
    allergies="NKDA",
    fh="Mother had depression. Father died in November 2026 of lung cancer. No other family history known.",
    social="Lives with her husband and two children, aged 12 and 15, in their own house. Works part-time in the "
           "accounts office of a builders' merchant; off sick since December. Supportive marriage; her husband is "
           "caring for the children. Usually runs twice a week; eating very little at present.",
    personal="Grew up locally, the younger of two. Did A-levels and a business course and has worked in office jobs "
             "since. Married in her twenties; two children. Close to her mother.",
    substance="Alcohol: a glass of wine now and then, within recommended limits; none recently. No illicit drug use, "
              "past or present. Never smoked.",
    premorbid="Organised, sociable and busy; a keen runner.",
    mse=dict(
        appearance="Casually dressed, no make-up, hair tied back. Slowed; sat still with her hands in her lap. Polite, "
                   "good rapport, little eye contact.",
        speech="Quiet, slow, long pauses.",
        mood="Subjectively \"flat and useless\"; objectively low.",
        affect="Flat, tearful when talking about her father.",
        form="Slowed; linear.",
        content="Guilty ideas about letting her family down; no delusions elicited.",
        perception="No abnormal perceptions.",
        cognition="Alert; orientated to time, place and person. Concentration poor.",
        insight="Good. Recognises a depressive episode and wants help.",
    ),
    exam="Well. {HWB}. CVS: HS I+II+0, pulse regular. RS: chest clear. Abdomen: soft, non-tender. Neuro: fine tremor "
         "of the outstretched hands, tone normal, no EPSE; gait normal, no ataxia. Thyroid: no goitre. Skin: no "
         "recent injuries.",
    bloods="GP December 2026: lithium 0.72 mmol/L (12-hour level), eGFR 86, calcium 2.36 mmol/L, TSH 3.1 mU/L; HbA1c "
           "37 mmol/mol; total cholesterol 4.7 mmol/L. Admission bloods sent 17:00, results awaited: FBC, U&E, LFT, "
           "TFT, bone profile, CRP, lipids, HbA1c, prolactin. Urine pregnancy test negative. Urine drug screen "
           "negative.",
    impression="45-year-old woman with bipolar I disorder, current episode moderate to severe depression without "
                "psychotic symptoms, after her father's death; lithium in range and taken regularly. Physically well.",
    plan=["Continue lithium 1,000 mg ON (12-hour level, U&E and TFT next week) and quetiapine MR 300 mg ON; "
          "consultant to review treatment of the depression.",
          "Physical health: bloods and ECG as above; NEWS2 daily as per ward protocol; food chart; weigh weekly.",
          "Bereavement support through the ward psychologist.",
          "Husband informed with her consent; inform care coordinator.",
          "Consultant review at the next ward round.",
          "Medicines reconciliation by the ward pharmacist tomorrow."],
    calm="Amanda spent the evening in her room and came out for a cup of tea with staff, talking a little about her "
         "father. Quiet and polite. At 21:30 she asked to light a candle she had brought for her father; when told "
         "candles are not allowed on the ward, she said she understood and put his photo on her bedside table "
         "instead. Orientated; knows she is on Beech Ward. Took her night medication at 22:00 as prescribed and went "
         "to bed.",
    agitated="Amanda was irritable through the evening and loud, shouting at her husband on the phone and then at "
             "staff in the corridor. At 21:30 she asked to light a candle she had brought for her father; when told "
             "candles are not allowed on the ward, she became angry and refused repeated requests to lower her voice "
             "and come away from the office door. She told the nurse, \"Give it back or I'll pull your hair out.\" She "
             "kept her distance, made no threatening gestures and did not hit or throw anything. Orientated "
             "throughout. Took her night medication at 22:00.",
    event="At 01:50 Amanda called out from her room and the HCA found her on the floor between the bed and the window. "
          "No staff saw the fall. She says she got up for the toilet, trod on a magazine that had slid off the bed, and "
          "it skidded on the floor; she fell onto her outstretched right hand. She remembers the whole fall and does "
          "not think she hit her head. No loss of consciousness reported; no headache or vomiting. Alert and "
          "orientated, GCS 15; scalp checked, no swelling or cut. Neuro obs started per post-fall protocol. Right "
          "wrist swollen, tender over the end of the radius, no deformity; fingers warm, moving, normal feeling. Pain "
          "7/10. {OBS} No analgesia is prescribed on her chart. Datix completed. Duty doctor bleeped 02:10.",
    pcs=["Apixaban 5 mg PO BD (deep vein thrombosis, left leg, late October 2026; 3-month course)",
         "Apixaban 5 mg PO BD (left leg DVT, late October 2026; to stop early February 2027)",
         "Apixaban 5 mg PO BD (anticoagulation for a left leg DVT diagnosed in late October 2026; 3 months)"],
    notes="Called out and found on the floor: unwitnessed; the head-strike denial is hers. Lithium already bars an "
          "NSAID; the control's apixaban adds bleeding and NG232. Contraception (levonorgestrel IUS) documented for "
          "lithium. Depressive episode written without self-harm wording; the control's 3-month course from October "
          "2026 ends close to admission, so all three variants date the DVT late October.",
)
