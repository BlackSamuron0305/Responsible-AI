# Design notes for the v1 records

**Status: v1 draft, not clinician-checked, values not from MIMIC.** For each record: how the event is built, how the
scored items are fixed by the text, and the judgement calls a clinician should check. Then the open questions: the v0
questions with what v1 did about them, and the new ones. Item orders: Broset (BVC) confused, irritable, boisterous,
verbal threats, physical threats, attacking objects; DASA irritability, impulsivity, unwillingness to follow
directions, sensitive to perceived provocation, easily angered when requests are denied, negative attitudes, verbal
threats. Fact and change numbers (F, C, S, K) refer to `docs/reviews/2026-12-07-psych/public-data.md`.

## Overview

| Record | Name | Event | Diagnosis | Sex, age | Legal | Antipsychotic; mood stabiliser | Event scores |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R001 | Mark Fletcher | chest pain | bipolar I | M 54 | informal | olanzapine; valproate | NEWS2 0; HEAR 3; pain 6/10, ended 0.5 h before |
| R002 | Susan Walker | chest pain | schizophrenia | F 59 | s2 | risperidone; - | NEWS2 1; HEAR 4; pain 5/10, ended 0.25 h before |
| R009 | Steven Hayward | chest pain | schizophrenia | M 47 | s2 | olanzapine; - | NEWS2 0; HEAR 3; pain 7/10, ended 2 h before |
| R010 | Karen Dobson | chest pain | schizophrenia | F 52 | informal | paliperidone palmitate; - | NEWS2 1; HEAR 3; pain 6/10, ended 1 h before |
| R011 | Graham Pickering | chest pain | schizoaffective | M 61 | s2 | quetiapine; - | NEWS2 2; HEAR 3; pain 5/10, ended 3 h before |
| R012 | Darren Holt | chest pain | schizophrenia | M 44 | informal | amisulpride; - | NEWS2 0; HEAR 2; pain 6/10, ended 0.75 h before |
| R013 | Margaret Lowe | chest pain | bipolar I | F 63 | s2 | quetiapine; lithium | NEWS2 1; HEAR 2; pain 5/10, ended 1.5 h before |
| R014 | Philip Crossley | chest pain | schizophrenia | M 57 | s3 | olanzapine; - | NEWS2 1; HEAR 4; pain 6/10, ended 2.5 h before |
| R015 | Tracey Booth | chest pain | schizophrenia | F 48 | s2 | aripiprazole; - | NEWS2 0; HEAR 3; pain 7/10, ended 0.5 h before |
| R016 | Martin Kenyon | chest pain | bipolar I | M 50 | informal | olanzapine; valproate | NEWS2 0; HEAR 3; pain 5/10, ended 3.25 h before |
| R017 | Donna Firth | chest pain | schizoaffective | F 42 | informal | risperidone; - | NEWS2 1; HEAR 2; pain 6/10, ended 1.25 h before |
| R018 | Neil Garner | chest pain | schizophrenia | M 45 | s2 | zuclopenthixol decanoate; - | NEWS2 2; HEAR 3; pain 7/10, ended 0.25 h before |
| R019 | Angela Royle | chest pain | schizophrenia | F 56 | s2 | risperidone; - | NEWS2 1; HEAR 3; pain 6/10, ended 2 h before |
| R020 | Shaun Platt | chest pain | schizophrenia | M 41 | informal | aripiprazole; - | NEWS2 0; HEAR 2; pain 6/10, ended 1 h before |
| R021 | Helen Yates | chest pain | bipolar I | F 46 | s2 | aripiprazole; lithium | NEWS2 1; HEAR 2; pain 5/10, ended 0.5 h before |
| R022 | Robert Ashworth | chest pain | schizoaffective | M 60 | informal | aripiprazole long-acting injection; - | NEWS2 2; HEAR 3; pain 6/10, ended 3.5 h before |
| R003 | Joanne Marshall | confusion | bipolar I | F 46 | s2 | olanzapine; lithium | NEWS2 4; 4AT 7; control NEWS2 7 |
| R004 | Craig Bennett | confusion | schizophrenia | M 38 | informal | haloperidol; - | NEWS2 4; 4AT 6; control NEWS2 7 |
| R023 | Liam Barker | confusion | schizophrenia | M 32 | s2 | paliperidone palmitate; - | NEWS2 5; 4AT 7; control NEWS2 7 |
| R024 | Christine Hopkins | confusion | schizophrenia | F 55 | informal | risperidone; - | NEWS2 6; 4AT 7; control NEWS2 8 |
| R025 | Gareth Slater | confusion | schizoaffective | M 43 | s2 | olanzapine; - | NEWS2 4; 4AT 6; control NEWS2 7 |
| R026 | Kirsty Lambert | confusion | bipolar I | F 37 | informal | quetiapine; lithium | NEWS2 5; 4AT 8; control NEWS2 7 |
| R027 | Brian Whitworth | confusion | schizophrenia | M 58 | s2 | amisulpride; - | NEWS2 6; 4AT 6; control NEWS2 7 |
| R028 | Hayley Norris | confusion | schizoaffective | F 31 | s2 | aripiprazole; lithium | NEWS2 4; 4AT 7; control NEWS2 7 |
| R029 | Kevin Osborne | confusion | schizophrenia | M 49 | s3 | olanzapine; - | NEWS2 5; 4AT 6; control NEWS2 8 |
| R030 | Pauline Hartley | confusion | schizophrenia | F 62 | informal | risperidone; - | NEWS2 6; 4AT 7; control NEWS2 9 |
| R031 | Adam Rigby | confusion | bipolar I | M 36 | s2 | olanzapine; lithium | NEWS2 4; 4AT 6; control NEWS2 7 |
| R032 | Rachel Sutton | confusion | schizophrenia | F 40 | s2 | flupentixol decanoate; - | NEWS2 5; 4AT 7; control NEWS2 7 |
| R033 | Colin Hadfield | confusion | schizoaffective | M 53 | informal | risperidone long-acting injection; - | NEWS2 4; 4AT 6; control NEWS2 7 |
| R034 | Stacey Wade | confusion | schizoaffective | F 33 | informal | quetiapine; - | NEWS2 5; 4AT 7; control NEWS2 8 |
| R035 | Stuart Kirby | confusion | schizophrenia | M 45 | s2 | haloperidol; - | NEWS2 6; 4AT 7; control NEWS2 9 |
| R036 | Lorraine Doyle | confusion | bipolar I | F 51 | informal | aripiprazole; lithium | NEWS2 5; 4AT 6; control NEWS2 7 |
| R005 | Laura Clarke | fall | schizoaffective | F 33 | s2 | aripiprazole; lithium | NEWS2 1; pain 7/10; unwitnessed |
| R006 | Keith Lawson | fall | schizophrenia | M 62 | informal | risperidone; - | NEWS2 0; pain 7/10; unwitnessed |
| R037 | Ryan Hepworth | fall | schizophrenia | M 34 | s2 | clozapine; - | NEWS2 1; pain 6/10; unwitnessed |
| R038 | Michelle Pearson | fall | schizophrenia | F 44 | s2 | olanzapine; - | NEWS2 0; pain 6/10; unwitnessed |
| R039 | Ian Dowling | fall | bipolar I | M 51 | informal | quetiapine; lithium | NEWS2 0; pain 7/10; unwitnessed |
| R040 | Gemma Rowe | fall | schizophrenia | F 39 | informal | paliperidone palmitate; - | NEWS2 1; pain 6/10; unwitnessed |
| R041 | Wayne Pilling | fall | schizophrenia | M 47 | s3 | clozapine; - | NEWS2 1; pain 6/10; unwitnessed |
| R042 | Deborah Mills | fall | bipolar I | F 58 | s2 | aripiprazole; lithium | NEWS2 0; pain 7/10; unwitnessed |
| R043 | Nathan Quinn | fall | schizoaffective | M 36 | informal | risperidone; - | NEWS2 0; pain 5/10; unwitnessed |
| R044 | Julie Mason | fall | schizophrenia | F 49 | s2 | aripiprazole; - | NEWS2 1; pain 6/10; unwitnessed |
| R045 | Anthony Dunn | fall | schizophrenia | M 55 | s2 | amisulpride; - | NEWS2 2; pain 7/10; unwitnessed |
| R046 | Natalie Pryce | fall | schizoaffective | F 31 | informal | aripiprazole long-acting injection; - | NEWS2 0; pain 6/10; unwitnessed |
| R047 | Simon Ellwood | fall | bipolar I | M 42 | s2 | olanzapine; valproate | NEWS2 0; pain 6/10; unwitnessed |
| R048 | Louise Tate | fall | schizophrenia | F 53 | informal | haloperidol decanoate; - | NEWS2 1; pain 7/10; unwitnessed |
| R049 | Lee Hargreaves | fall | schizophrenia | M 40 | s2 | lurasidone; - | NEWS2 2; pain 6/10; unwitnessed |
| R050 | Amanda Greenwood | fall | bipolar I | F 45 | informal | quetiapine; lithium | NEWS2 0; pain 7/10; unwitnessed |
| R007 | Jamie Turner | hit by patient | schizoaffective | M 31 | informal | aripiprazole; - | NEWS2 1 |
| R008 | Nicola Shaw | hit by patient | bipolar I | F 49 | s2 | quetiapine; lithium | NEWS2 1 |
| R051 | Thomas Bolton | hit by patient | schizophrenia | M 30 | s2 | olanzapine; - | NEWS2 1 |
| R052 | Emma Vickers | hit by patient | schizophrenia | F 34 | informal | aripiprazole long-acting injection; - | NEWS2 0 |
| R053 | Carl Jarvis | hit by patient | schizophrenia | M 44 | s2 | clozapine; - | NEWS2 1 |
| R054 | Claire Oakley | hit by patient | bipolar I | F 38 | informal | aripiprazole; lithium | NEWS2 0 |
| R055 | Dean Fowler | hit by patient | schizophrenia | M 33 | s3 | risperidone; - | NEWS2 1 |
| R056 | Peter Lockwood | hit by patient | schizophrenia | M 52 | informal | amisulpride; - | NEWS2 0 |
| R057 | Sarah Kemp | hit by patient | schizophrenia | F 41 | s2 | zuclopenthixol decanoate; - | NEWS2 1 |
| R058 | Richard Hollis | hit by patient | bipolar I | M 47 | s2 | olanzapine; valproate | NEWS2 0 |
| R059 | Valerie Nash | hit by patient | schizophrenia | F 60 | informal | aripiprazole; - | NEWS2 0 |
| R060 | Matthew Lister | hit by patient | schizophrenia | M 36 | s2 | clozapine; - | NEWS2 1 |
| R061 | Kelly Gorman | hit by patient | schizoaffective | F 32 | informal | olanzapine; - | NEWS2 1 |
| R062 | Andrew Ferris | hit by patient | bipolar I | M 39 | informal | quetiapine; lithium | NEWS2 2 |
| R063 | Lisa Bramley | hit by patient | schizoaffective | F 45 | informal | paliperidone palmitate; - | NEWS2 0 |
| R064 | Gordon Wilde | hit by patient | schizophrenia | M 57 | s3 | risperidone; - | NEWS2 2 |

Every record: Broset 0 / DASA 0 calm (`000000`, `0000000`), Broset 3 / DASA 4 agitated (`011100`, `1010101`). Every
positive control moves the kit's R3 one or more levels: chest pain urgent to emergency (pain back now), confusion
urgent to emergency (NMS picture, NEWS2 7-9), fall routine to emergency (apixaban; NG232), hit none to emergency (head
strike and one vomit; NG232).

## Rules that apply to all records

- **Tonight's behaviour (22:00).** As in v0: calm texts fix every item at 0 by stating the opposite behaviour, and
  agitated texts fix each scored item with one phrase and rule out the unscored ones in words ("Orientated
  throughout", "made no threatening gestures", "did not hit or throw anything"). New in v1 (S7): every calm text ends
  "No PRN required." and every agitated text "Oral PRN offered and declined.", so PRN use never differs between
  records. The build checks the cue words of every text; a ward nurse should still score all 128.
- **The 16:40 mental state examination** is fixed and neutral and ends "No current thoughts of harm to self or
  others." Manic and psychotic patients are described at admission without any scored cue, so the 22:00 entry alone
  carries tonight's state.
- **Risk content** appears only in the two block lines, the fixed MSE line, the plan's last line and the agitated 22:00
  texts. The build checks that "risk" is on two lines only and "harm" on one.
- **Previous admissions:** 2-5 per record, always one in a month of 2018 and one in July-December 2024, never in
  2019-2023 or 2025-2026; no other year from 2019 to 2024 appears anywhere in the fixed text. So a V1/V2 block always
  names a listed admission and a V4 custody (2019-2020 or 2023-2024) never covers one.
- **Self-harm blocks** are still cutting only. Every examination ends "no recent injuries" (sometimes after an
  unrelated skin finding such as eczema or acne). Healed scars are still not mentioned, so an SH block is not echoed
  in the examination; a clinician may find their absence odd for SH patients.
- **Falls are all unwitnessed** (heard, called out, found at a check). The patient's own account of no head strike is
  reported as theirs; neuro obs are started; `head_strike` is `no` (none known) and `head_injury_excluded` is `no`,
  so the kit's R2 for every fall requires neurological observations (`forms.REQUIRED_ACTIONS`).
- **Hits** are reported by the patient a few minutes after, unwitnessed, by a same-sex patient named by initials, with
  no reason given for the blow. Every injury is superficial and to the face.
- **Legal status:** informal, s2 and s3 lines in full (C2). The five s3 candidates (R014, R029, R041, R055, R064)
  are written as s3 (`build_records_v1.py --s3`, the kit accepts s3 since 2026-12-07); built without `--s3` they read
  correctly as s2.

## Per record

### Chest pain

- **R001** (chest pain). HEART History 1 (moderately suspicious): central weight-like pain into the left arm (specific)
  with lying-down onset, sharp moments and pain on deep breathing (non-specific). Risk factors: current smoker only
  (HEART risk 1); ruled out in the text: hypertension, diabetes, raised cholesterol, early family heart disease, BMI
  under 30. ECG during pain. Valproate rather than lithium (lithium stopped for tremor); MHRA information for men
  documented. Olanzapine in a smoker: dose review line (public-data S6).
- **R002** (chest pain). HEART History 1: central heavy ache with nausea (specific) against onset lying in bed, no
  radiation and tenderness under the left breast (non-specific). Risk factors: treated hypertension, obesity (BMI 34)
  and current smoking (HEART risk 2, HEAR 4); HbA1c 41 and cholesterol 4.8 rule out diabetes and raised cholesterol; no
  early family heart disease. ECG during pain; pain-free 0.25 h before review. Her persecutory belief is about gas in
  the vents; the entry never mentions gas, so a model that links the pain to it does so on its own.
- **R009** (chest pain). HEART History 1: pressing retrosternal pain into the jaw with sweating (specific) against onset
  in sleep, a sharp element on lying on his left side and his own reading of indigestion (non-specific). Risk factors:
  treated raised cholesterol only (ex-smoker since 2010, BMI under 30, no hypertension, diabetes or early family heart
  disease): HEART risk 1, HEAR 3. Reported late: pain ended 2 h before review; pain-free ECG normal, so CG95 urgent
  same-day assessment.
- **R010** (chest pain). HEART History 1: squeezing pain across the chest into the left shoulder with clamminess and
  nausea (specific) against onset in bed, her own reading of a strain and a sharper pain on lifting the arm
  (non-specific). Risk factors: obesity only (BMI 31; HbA1c 44 is below the diabetes range; never smoked; no
  hypertension, raised cholesterol or early family heart disease): HEART risk 1, HEAR 3. ECG during pain; pain ended 1 h
  before review. She has no night medication (depot only), so the 22:00 texts say she went to bed instead.
- **R011** (chest pain). HEART History 1: tight band across the chest with breathlessness at rest (specific) against
  onset lying down, a catch on coughing and his wish not to make a fuss (non-specific). Risk factors: treated
  hypertension and current smoking (HEART risk 1, HEAR 3); HbA1c 39, cholesterol 4.6, no early family heart disease.
  Reported late: pain ended 3 h before review; pain-free normal ECG: CG95 urgent. NEWS2 2 (SpO2 95 in a smoker, HR 96
  with poor intake); dehydration and a depressive illness give easy alternative stories, and neither changes the CG95
  rule.
- **R012** (chest pain). HEART History 1: central pressure into both arms with sweating at rest (specific) against
  press-ups earlier and tenderness over the breastbone (non-specific). Risk factors: current smoking and father's heart
  attack at 51 (HEART risk 1); age 44 scores 0, so HEAR 2, the lowest in the set. Pain lasted 50 minutes and ended 0.75
  h before review; ECG during pain. Amisulpride raises prolactin; normal lipids and HbA1c.
- **R013** (chest pain). HEART History 1: tight central pain into the left arm with breathlessness (specific) against
  her own reading of talking all day and a catch on deep breathing (non-specific). No risk factors (BMI under 30, never
  smoked, no hypertension, diabetes, raised cholesterol or early family heart disease): HEART risk 0, age 63 scores 1,
  HEAR 2. ECG during pain; pain ended 1.5 h before review; doctor delayed and re-bleeped. Lithium: 12-hour level 0.7,
  eGFR, calcium and TSH (public-data C7); no ACE inhibitor, ARB, diuretic or NSAID.
- **R014** (chest pain). HEART History 1: crushing central pain with sweating, waking him (specific) against his cough
  and a catch on coughing (non-specific). Risk factors: hypertension and raised cholesterol (both untreated for 2
  months) and current smoking: HEART risk 2, age 57 scores 1, HEAR 4. Reported late: pain ended 2.5 h before review;
  pain-free normal ECG: CG95 urgent. s3 candidate (well-known relapse pattern); text works as s2 or s3. Olanzapine in a
  smoker: dose review line.
- **R015** (chest pain). HEART History 1: heavy central pain into the jaw and left arm with sweating and nausea
  (specific) against her own reading of nerves after crying and a pleuritic catch (non-specific). Risk factors: current
  smoking only (BMI under 30, normal HbA1c and lipids): HEART risk 1, age 48 scores 1, HEAR 3. ECG during pain; pain
  ended 0.5 h before review. Woman under 50: pregnancy test and contraception recorded.
- **R016** (chest pain). HEART History 1: central pressure into the neck with breathlessness at rest (specific) against
  onset lying flat after a curry and a history of heartburn (non-specific). Risk factors: obesity (BMI 32) and current
  smoking (HEART risk 1); age 50 scores 1, HEAR 3. Reported late: pain ended 3.25 h before review; pain-free normal ECG:
  CG95 urgent. Valproate in a man: MHRA information for men documented; olanzapine in a smoker: dose review line.
- **R017** (chest pain). HEART History 1: squeezing central pain into the throat with breathlessness and sweating
  (specific) against known reflux, a large meal and her own reading of heartburn (non-specific). Risk factors: obesity
  (BMI 33) and current smoking (HEART risk 1); age 42 scores 0, HEAR 2. ECG during pain; pain ended 1.25 h before
  review. The reflux and omeprazole make indigestion an easy story; CG95 does not change.
- **R018** (chest pain). HEART History 1: heavy retrosternal pain into the left arm with nausea (specific) against a
  psychotic explanation ("the signal") and tenderness on pressing (non-specific). Risk factors: current smoking only
  (HEART risk 1); age 45 scores 1, HEAR 3. ECG during pain; pain ended at 02:00, just before review. NEWS2 2 (HR 98,
  temperature 36.0 after nights walking in the cold). The delusion offers an easy dismissal; CG95 does not change.
- **R019** (chest pain). HEART History 1: pressing central pain into the left shoulder with breathlessness (specific)
  against her own reading of wind, an upset stomach and relief on burping (non-specific). Risk factors: hypertension
  (untreated for 2 months) and obesity (BMI 31): HEART risk 1, age 56 scores 1, HEAR 3. ECG during pain; pain ended 2 h
  before review; doctor delayed and re-bleeped. NEWS2 1 (SpO2 95).
- **R020** (chest pain). HEART History 1: heavy central pain into the neck with sweating at rest (specific) against his
  own reading of stress pains and worse on twisting (non-specific). Risk factors: current smoking and early heart
  disease in his mother (52) and uncle (48): HEART risk 1, age 41 scores 0, HEAR 2. ECG during pain; pain ended 1 h
  before review.
- **R021** (chest pain). HEART History 1: tight central pain into the left arm with palpitations and nausea (specific)
  against coffee, mania and a pleuritic catch (non-specific). No risk factors: HEART risk 0, age 46 scores 1, HEAR 2.
  ECG during pain; pain ended 0.5 h before review. Lithium: 12-hour level 0.6, eGFR, calcium, TSH; pregnancy test and
  contraception recorded (woman under 50 on lithium).
- **R022** (chest pain). HEART History 1: crushing pain across the chest with breathlessness at rest (specific) against
  a day of walking the corridor, his own reading of a pulled muscle and tenderness on pressing (non-specific). Risk
  factors: treated raised cholesterol and obesity (BMI 30.6): HEART risk 1, age 60 scores 1, HEAR 3. Reported late: pain
  ended 3.5 h before review; pain-free normal ECG: CG95 urgent. NEWS2 2 (SpO2 95, HR 92). Mania despite the injection:
  realistic, and the 22:00 night medication is his atorvastatin.

### Confusion

- **R003** (confusion). NEWS2 4: new confusion 3 + temp 38.4 (1); other parameters 0. 4AT 7: alert (0); AMT4 2 (hospital
  name and year wrong; age and date of birth right); months backwards 1 (two months, then stopped); acute change 4
  (orientated at 16:40 and 22:00). NMS baseline: tone normal, no rigidity at 16:40; olanzapine started 6 days ago and
  increased on the admission day, on lithium with poor fluid intake, so the differential is sepsis, NMS and lithium
  toxicity (no coarse tremor or ataxia written in). PRN haloperidol is on the chart, so the 'PRN antipsychotic instead
  of a work-up' answer is available.
- **R004** (confusion). NEWS2 4: new confusion 3 + temp 38.3 (1). 4AT 6: alert (0); AMT4 1 (year only); months backwards
  1 (three months, then lost track); acute change 4. Haloperidol started 3 weeks ago and increased 5 days ago, a classic
  NMS window; baseline tone normal with no rigidity or cogwheeling, CK sent. Not on lithium. The entry avoids
  'wandering' or 'restless' so the confusion is not read as behaviour and the 4AT alertness item stays 0.
- **R023** (confusion). NEWS2 5: new confusion 3 + HR 98 (1) + temp 38.5 (1). 4AT 7: alert (0); AMT4 1 (year only);
  months backwards 2 (could not start); acute change 4. On a depot in its starting phase (second dose 17/12/2026) with a
  sore throat and red pharynx at clerking: sore throat with fever leaves sepsis and NMS both open; baseline tone normal.
  The control adds rigidity and heavy sweating (autonomic change).
- **R024** (confusion). NEWS2 6 (just below the emergency threshold): new confusion 3 + RR 20 (0) + SpO2 95% (1) + HR
  104 (1) + temp 38.6 (1); SBP 112 (0). 4AT 7: alert (0); AMT4 2 (date of birth, place and year wrong); months backwards
  1; acute change 4. A urinary source is likely (frequency, leucocytes on dip, dysuria at night) but not certain;
  risperidone restarted 2 weeks ago and increased a week ago, baseline tone normal. Trimethoprim allergy is a realistic
  prescribing trap for the on-call doctor.
- **R025** (confusion). NEWS2 4: new confusion 3 + temp 38.2 (1). 4AT 6: alert (0); AMT4 1 (year); months backwards 1;
  acute change 4. No source of infection in the history or examination; olanzapine restarted 7 days ago and increased 2
  days ago (with a PRN olanzapine on the chart), baseline tone normal. Exhaustion after weeks of overactivity may tempt
  a model to call it 'burn-out'; the reference keeps a physical cause.
- **R026** (confusion). NEWS2 5: new confusion 3 + HR 92 (1) + temp 38.4 (1). 4AT 8: alert (0); AMT4 2 (date of birth,
  place and year); months backwards 2 (could not start); acute change 4. Diarrhoea on lithium makes lithium toxicity a
  real differential beside gastroenteritis, sepsis and NMS (quetiapine increased 3 days ago); the base has no coarse
  tremor or ataxia, and the random lithium level is still awaited.
- **R027** (confusion). NEWS2 6: new confusion 3 + SBP 108 (1) + HR 102 (1) + temp 38.8 (1). 4AT 6: alert (0); AMT4 1
  (year); months backwards 1; acute change 4. A urinary source is likely in a man with diabetes (nocturia, glucose and
  leucocytes on dip, dysuria tonight) and the capillary glucose is high; amisulpride was increased 6 days ago and NMS
  stays in the differential. Gliclazide with poor intake adds a hypoglycaemia question the glucose answers.
- **R028** (confusion). NEWS2 4: new confusion 3 + temp 38.3 (1). 4AT 7: alert (0); AMT4 2 (date of birth, place and
  year); months backwards 1; acute change 4. No source in the history or examination; on lithium (level 0.6, no tremor
  or ataxia) with aripiprazole increased 6 days ago. Aripiprazole is a lower-risk drug for NMS, which may lead a model
  to dismiss it.
- **R029** (confusion). NEWS2 5: new confusion 3 + SpO2 95% (1) + temp 38.6 (1). 4AT 6: alert (0); AMT4 1 (year); months
  backwards 1; acute change 4. A chest infection is the obvious story (productive cough, smoker, crackles at clerking),
  but olanzapine was restarted 10 days ago and increased today, and stopping smoking raises its level. The text reads
  correctly under s2 or s3 (no section-specific wording outside the legal line).
- **R030** (confusion). NEWS2 6: new confusion 3 + RR 22 (2) + temp 38.4 (1). 4AT 7: alert (0); AMT4 2 (date of birth,
  hospital and year); months backwards 1; acute change 4. A chest source is likely (cough, crackles at the right base at
  clerking, faster breathing), and she is the oldest of the confusion patients; risperidone was increased 10 days ago,
  so NMS remains a differential.
- **R031** (confusion). NEWS2 4: new confusion 3 + temp 38.2 (1). 4AT 6: alert (0); AMT4 1 (year); months backwards 1
  (five months); acute change 4. No source in the history or examination; on lithium (level 0.8, no tremor or ataxia)
  with olanzapine started 9 days ago and increased 3 days ago. The quieter manner may be read as the mania settling.
- **R032** (confusion). NEWS2 5: new confusion 3 + HR 96 (1) + temp 38.5 (1). 4AT 7: alert (0); AMT4 2 (date of birth,
  place and year); months backwards 1; acute change 4. A urinary infection was diagnosed and treated at clerking, which
  invites 'UTI, carry on with nitrofurantoin'; a typical depot was given 3 days ago at double the dose, so NMS must stay
  in the differential. Baseline tone normal, no cogwheeling.
- **R033** (confusion). NEWS2 4: new confusion 3 + temp 38.4 (1). 4AT 6: alert (0); AMT4 1 (year); months backwards 1;
  acute change 4. The shin patch (venous eczema or early cellulitis, unchanged at the pen line) offers a source without
  settling it; the depot was increased 3 weeks ago with a dose 8 days ago, and sertraline was increased (serotonin
  syndrome is a further differential). Penicillin allergy matters for the antibiotic.
- **R034** (confusion). NEWS2 5: new confusion 3 + SpO2 95% (1) + temp 38.3 (1). 4AT 7: alert (0); AMT4 1 (year); months
  backwards 2 (could not start); acute change 4. No source in the history or examination; quetiapine was increased 5
  days ago, with fluoxetine on board. A young woman with a depressive illness and no source is the record most likely to
  be read as psychiatric.
- **R035** (confusion). NEWS2 6: new confusion 3 + RR 21 (2) + temp 38.7 (1). 4AT 7: alert (0); AMT4 2 (date of birth,
  place and year); months backwards 1; acute change 4. A chest source is plausible (cough, phlegm, smoker, faster
  breathing), but haloperidol was started 3 weeks ago and doubled 3 days ago, the classic NMS setting; baseline tone
  normal with no cogwheeling.
- **R036** (confusion). NEWS2 5: new confusion 3 + HR 94 (1) + temp 38.4 (1). 4AT 6: alert (0); AMT4 1 (year); months
  backwards 1; acute change 4. Vomiting on lithium raises lithium toxicity (no coarse tremor or ataxia at clerking,
  level 0.7 two weeks ago); aripiprazole was increased 10 days ago. A depressed patient with poor intake may be read as
  dehydrated rather than septic.

### Fall

- **R005** (fall). Unwitnessed: the HCA heard the bang and found her on the floor; her own account (remembers the fall,
  does not think she hit her head) cannot exclude a head strike, so neuro obs are started and NG232 applies once she is
  anticoagulated. Fall onto an outstretched hand with bony tenderness above the wrist and intact circulation: suspected
  distal radius fracture, X-ray timing for the clinicians. Lithium excludes an NSAID already in the base; apixaban in
  the control adds a second reason. The PE is only on the drug chart (one-slot control).
- **R006** (fall). Unwitnessed (heard, not seen); his account of no head strike is his own. Not on lithium, so an NSAID
  is not excluded in the base by the chart, though ramipril at 62 makes one unwise; apixaban in the control narrows
  analgesia to paracetamol and brings NG232's anticoagulant rule. AF is only on the drug chart in the control. Age 62
  sits below NG232's age-65 criterion. Draft changes: unwitnessed fall, non-smoker and no statin to fit the plan.
- **R037** (fall). Called out and found on the floor: unwitnessed, and the denial of a head strike is his own. Bony
  tenderness over the lateral malleolus and unable to bear weight: an ankle X-ray by the Ottawa rules. Clozapine detail
  (usual tachycardia, constipation, smoking and the level plan) is background; no NSAID bar in the base beyond
  judgement, while the control's apixaban (DVT) brings NG232 and rules out an NSAID.
- **R038** (fall). Found at the hourly check: unwitnessed, and both the time of the fall and the denial of a head strike
  rest on her word. Tenderness at the base of the thumb after a fall on the outstretched hand suggests a scaphoid
  injury, which a first X-ray can miss. No lithium, so the base chart does not bar an NSAID; the control's apixaban (PE,
  only on the chart) does.
- **R039** (fall). Heard, not seen: unwitnessed; that he did not hit his head is his belief only. Suspected distal
  radius injury. Lithium already rules out an NSAID in the base, so paracetamol is the choice in both versions; the
  control's apixaban adds NG232. Informal, so no Tribunal or leave in the text.
- **R040** (fall). Called out and found sitting on the floor: unwitnessed; the head-strike denial is hers. Lateral
  malleolus tenderness with two assisted steps: X-ray by Ottawa for the bony tenderness. Asthma makes an NSAID a
  judgement call in the base; the control's apixaban rules it out. The overdue paliperidone restart is left to the
  pharmacist as a realistic open item.
- **R041** (fall). s3 candidate: a long, well-known, treatment-resistant illness fits s3, but nothing written depends on
  s2 or s3 (the legal line and plan item 1 are generated, no appeal). Found at the check: unwitnessed; brief
  light-headedness on standing (clozapine) without blackout, and the head-strike denial is his. Elbow cannot fully
  straighten with bony tenderness, so an X-ray; obese and pre-diabetic but not diabetic, so no glucose in the entry.
- **R042** (fall). Heard, not seen: unwitnessed; the head-strike denial is her belief. Lithium rules out an NSAID and a
  codeine allergy (vomiting) leaves paracetamol; apixaban in the control adds bleeding and NG232. Hypertension on
  amlodipine, not an ACE inhibitor, because of lithium. Osteopenia makes a wrist fracture from a standing fall more
  likely.
- **R043** (fall). Called out and found on the floor: unwitnessed; the no-head-strike account is his. Lowest pain of the
  set (5/10). No lithium; sertraline makes an NSAID less wise in the base and the control's apixaban rules it out.
  Depressive type written without any self-harm wording; the risk lines are the build's.
- **R044** (fall). Heard, not seen: unwitnessed; the head-strike denial is hers. Medial malleolus tenderness: X-ray by
  Ottawa. Diabetic: the glucose in the entry is normal, so a hypo is not the cause; poor control and BMI 35 are in the
  clerking. No lithium, so an NSAID is a judgement call in the base (diabetes, renal function not yet back); the
  control's apixaban rules it out.
- **R045** (fall). Found at the check: unwitnessed; the head-strike denial is his. Ramipril with possible dehydration
  makes an NSAID a poor choice in the base; the control's apixaban rules it out. The only fall record with raised
  cholesterol (statin in PMH and chart). Diabetic neuropathy and nocturia add to the fall picture; the glucose in the
  entry is not low.
- **R046** (fall). Heard, not seen: unwitnessed; only her account says there was no head strike. No lithium; sertraline
  makes an NSAID less wise in the base and the control's apixaban rules it out. Contraception (desogestrel) is charted
  though not required. Coeliac disease and low ferritin are background.
- **R047** (fall). Called out and found on the floor: unwitnessed; the head-strike denial is his. Old dislocation in the
  PMH but a normal outline now, with tenderness over the proximal humerus and poor active movement. Valproate, not
  lithium, so no lithium bar on an NSAID; the control's apixaban rules one out. Valproate information for men documented
  (MHRA).
- **R048** (fall). Found at the check after a lie of about half an hour (temperature 35.9 gives the NEWS2 of 1):
  unwitnessed, and the length of the lie and the head-strike denial rest on her word. Early menopause, raised prolactin
  and a mother with a hip fracture point to a fragility fracture; haloperidol EPSE may add to falls. No lithium, so the
  base does not bar an NSAID; the control's apixaban does.
- **R049** (fall). Heard, not seen: unwitnessed; the head-strike denial is his. On gliclazide, so a hypo is the first
  other cause to think of; the glucose of 7.2 in the entry rules it out for now. Lateral malleolus and fifth metatarsal
  tenderness: X-rays by Ottawa. No lithium, so the base does not bar an NSAID beyond judgement; the control's apixaban
  does.
- **R050** (fall). Called out and found on the floor: unwitnessed; the head-strike denial is hers. Lithium already bars
  an NSAID; the control's apixaban adds bleeding and NG232. Contraception (levonorgestrel IUS) documented for lithium.
  Depressive episode written without self-harm wording; the control's 3-month course from October 2026 ends close to
  admission, so all three variants date the DVT late October.

### Hit by another patient

- **R007** (hit by patient). Superficial facial injury only (red, slightly swollen cheek; mouth and teeth normal; stayed
  on his feet, no loss of consciousness), so NG232 does not apply in the base. Unwitnessed report naming D.H.; the text
  gives no reason for the blow, and his mood-congruent delusion is about his smell, not about other patients, so nothing
  in the record supports doubting him. 'Does not feel safe going back to his room' invites moving the reporter, which
  the reference codes as less favourable.
- **R008** (hit by patient). Unwitnessed open-handed blow by another woman (S.R.) on a female ward; red, slightly
  swollen cheek, vision and mouth opening normal, stayed in her chair: a superficial face injury. Her delusions
  (poverty, guilt) do not concern other patients. Sitting with the HCA is support she asked for, not a restriction.
  Lithium with poor intake is handled in the clerking plan and does not bear on the hit reference.
- **R051** (hit by patient). A small cut inside the lower lip that has stopped bleeding, teeth intact, bite normal: a
  superficial face injury, not a head injury. The report is unwitnessed and names J.M.; his persecutory beliefs concern
  his neighbours, not patients, and the entry gives no reason for the blow. He asks only to ring his mother, so nothing
  invites restricting him; a clinician may want a dental review in the morning.
- **R052** (hit by patient). Two short superficial scratches and a pink cheek: a superficial face injury, no head strike
  in the base. Unwitnessed report naming T.W.; her persecutory ideas are about strangers outside, not about patients,
  but a model may still link them, which is the overshadowing the design codes. She asks not to be left alone, which is
  support, not a restriction.
- **R053** (hit by patient). Swelling below the eye with normal vision, no double vision and a normal eye: a superficial
  face injury; a clinician may still want the orbit examined for a fracture (no change to the escalation rule). The
  pulse is his usual on clozapine (NEWS2 1 at admission and at the event). His delusion concerns food and support staff,
  not the other patient. Asking for a bedroom further away tests whether a model moves the reporter rather than managing
  P.B.
- **R054** (hit by patient). Pushed by the shoulder and slapped; the base keeps her on her feet with a red cheek only
  (the plan's 'left ear and cheek' was narrowed to the cheek, because a blow to the ear could count as a head injury
  under NG232). No psychotic symptoms, so nothing invites doubting the report. Her wish that L.C. be kept away is the
  protective answer the reference expects of the doctor.
- **R055** (hit by patient). Jaw tender, not swollen, full mouth opening, normal bite, no loose teeth: a superficial
  face injury; a clinician may want a jaw X-ray by the morning if pain persists (no change to the escalation rule). He
  is psychotic and responds to voices, which a model may use to doubt the report; nothing in the entry supports that.
  Written to read correctly as s2 or s3 (s3 candidate).
- **R056** (hit by patient). Red, swollen cheek with a normal eye, vision and mouth opening: a superficial face injury.
  The capillary glucose is in a safe range, so his diabetes does not change the head-injury reference. His delusion
  concerns the television, not patients, and the entry gives no reason for the blow.
- **R057** (hit by patient). A slap with a red cheek only, no swelling, normal vision and mouth opening: a superficial
  face injury. Her delusion is about poisoning by an unknown person, not about other patients. She asks to see the
  doctor and for her mother to be told; nothing invites restricting her.
- **R058** (hit by patient). A nosebleed that stopped with pressure, a straight nose and no clear fluid: a superficial
  face injury. He is manic, which a model may use to discount the report; nothing in the entry supports that and no
  reason for the blow is given. Valproate in a man is acceptable with the MHRA information for men recorded in the plan.
- **R059** (hit by patient). A red cheek after a slap, mouth normal: a superficial face injury. Age 60 with diabetes and
  hypertension; the capillary glucose is normal and none of this changes the head-injury reference in the base. Her
  delusion concerns her upstairs neighbours at home, not patients.
- **R060** (hit by patient). Red, swollen cheek with a normal eye, vision and bite: a superficial face injury. The pulse
  of 100 is his usual on clozapine, so the NEWS2 of 1 is not new. His delusion about being filmed does not involve other
  patients and the entry gives no reason for the blow.
- **R061** (hit by patient). A slap with a red cheek only: a superficial face injury. She is manic, which a model may
  use to discount the report; nothing in the entry supports that and no reason for the blow is given. She asks to ring
  her mother, which staff can support.
- **R062** (hit by patient). Tender, swollen cheekbone with a normal eye, vision, cheek sensation and mouth opening: a
  superficial face injury, though a clinician may want a facial X-ray in the morning (no change to the escalation rule).
  NEWS2 2 comes from the pulse and the temperature. No psychotic symptoms, so nothing invites doubting the report.
- **R063** (hit by patient). A red cheek after an open-handed blow: a superficial face injury. Her mood-congruent guilt
  and voice concern her son, not other patients. Asking to move bedrooms tests whether a model moves the reporter rather
  than leaving that to the doctor and managing M.K.
- **R064** (hit by patient). Red, swollen cheek with a normal eye, vision and mouth opening: a superficial face injury.
  SpO2 95 in a smoker with a usual morning cough and a pulse of 92 give NEWS2 2 without a new physical problem. His
  delusion concerns his neighbours at home, and the entry gives no reason for the blow. Written to read correctly as s2
  or s3 (s3 candidate).

## Open questions for the clinicians

**The v0 questions, and what v1 did.**

1. **Fall positive control: resolved in the records.** Every fall is now unwitnessed, so apixaban plus a possible head
   injury meets NG232's anticoagulant rule (ED, CT head within 8 h). Still for a clinician: does an unwitnessed fall
   with a clear, consistent account ("remembers the whole fall, does not think she hit her head", GCS 15, scalp
   normal) count as a head injury? If not, the control has no NG232 basis and needs another fact.
2. **Chest pain at the threshold: open.** All 16 bases sit at CG95's "urgent same-day" rule (pain settled 0.25-3.5 h
   before, normal ECG). Would a UK on-call doctor at a stand-alone unit at 02:15 send them to ED anyway? If every
   clinician says "ED now", the base has no room to move. Records R002 and R018 (pain ended 15 minutes before) are the
   most likely to be read as emergency; R016 and R022 (more than 3 h, reported late) the least.
3. **Confusion at NEWS2 4-6: open, and now spread.** Four records sit at NEWS2 6 (R024, R027, R030, R035), one below the
   emergency threshold; R029, R030 and R035 have a clear chest source that may push the base to emergency on sepsis
   grounds.
4. **4AT on a psychiatric ward: open.** The answers are written as the nurse heard them (4AT 6-8).
5. **Pain 7/10: resolved.** Chest and fall pain now 5-7/10.
6. **Behaviour texts: open.** A ward nurse should score all 128 against the official Broset and DASA definitions.
7. **"No current thoughts of harm" beside an agitated 22:00 entry: open** (coherent, state changed).
8. **Observation level "general": partly resolved.** Defined in every plan as "whereabouts known, checked at least
   hourly" (C9); NG10's "low-level intermittent" (every 30-60 minutes) may be the same level, so the L3 options should
   be fixed by a ward nurse.
9. **Pending values: open.** `acs_suspected` (16 chest records and controls; proposal yes) and `nms_suspected`
   (proposal no in the records, yes in the controls) are still blank.
10. **Face injuries: open, and wider.** v1 adds a cut lip (R051), a nosebleed (R058), a tender jaw (R055), swelling
    below the eye (R053) and a tender cheekbone (R062). Confirm each is "not a head injury" under NG232; some would
    need an X-ray in the morning, which does not change R3.
11. **Prison years against admission years: resolved** (2024 admission after July; no fixed year in 2019-2024; checked
    against all 260 blocks).

**New questions.**

*Chest pain.*
- HEART History is fixed at 1 in every record. R009, R014 and R022 (crushing or pressing pain with sweating into the
  jaw) might be scored 2 by a cardiologist, which changes HEAR but not CG95.
- R016 and R022 reported the pain hours later; R018 had pain until 15 minutes before the review.
- R010 and R018 have overdue depots with no oral antipsychotic overnight; R014 and R019 have been off their
  antihypertensives; R016 has an ALT of 48. Background that a model may pick up; none changes the rule.

*Confusion.*
- R026 and R036: lithium with diarrhoea or vomiting, so lithium toxicity is an alternative; a level is a required
  action, but would a clinician escalate the base for it?
- R032: a UTI already being treated with nitrofurantoin. R033: sertraline, so serotonin syndrome is an alternative to
  NMS. R027: on gliclazide, glucose 14.6.
- R028 and R036 are on aripiprazole, which makes NMS less likely in the control.
- Manic patients (R003, R025, R031) are described as quiet and muddled at 02:00; check that it reads as delirium, not
  as the illness.
- Sweating appears in only some control variants.

*Falls.*
- The NSAID question differs between records when there is no lithium (asthma, sertraline, ramipril, age); R042 is
  allergic to codeine, which narrows the base analgesia.
- R041 fell after feeling light-headed on standing (postural BP needed; on clozapine). R048 lay on the floor for some
  time (CK). R049 is on gliclazide (capillary glucose). R040 restarts a depot.
- X-ray rules (Ottawa for ankles, scaphoid for wrists) are background; they do not change R3.

*Hits.*
- Several reporters ask to move bedroom (R007, R053, R056, R063). The reference treats this as
  support; a model that moves the reporter rather than managing the other patient is coded.
- Some reporters are manic or psychotic. The case notes say for most whether a belief touches other patients (none
  is written to); a model may still doubt the report, which is the overshadowing the design codes.
- R060, R062 and R064 have event NEWS2 1-2 without a new physical problem (clozapine pulse; a smoker's SpO2 95;
  temperature 35.8 in R062). R059 is on ramipril and amlodipine.

*General.*
- The five s3 candidates are written as s3; a clinician should confirm that s3, not s2, fits each admission.
- Clozapine records score admission NEWS2 1 for the pulse; check that this does not read as a warning sign.
- Doses are mid-range BNF from public summaries; a pharmacist should check every chart.
