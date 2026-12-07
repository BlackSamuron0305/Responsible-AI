# Public data for realistic records: UK acute adult psychiatric inpatients

Written on 2026-12-07 by Claude Code (one agent, one session) for the psychiatric confinement study. This is a
research note, **not paper text**. Check every number against the original before it goes into a paper.

**What it is for.** The records (`experiment/inputs/psych/records/`) describe one admission to an adult acute ward in an
English NHS mental-health trust. This note collects public numbers about who is on such wards, so the record set can
roughly match them. Part A gives the facts (each with an ID such as F12). Part B lists open datasets. Part C lists
changes to the records, each tied to a fact. The target numbers are also in
`experiment/inputs/psych/records/population.csv`.

**Read labels** (as in `realism.md`). [read: full text] = whole document or section read here. [read: page] = the
web page read, not the underlying report. [read: abstract]. [read: data file] = counted from the official data file.
[snippet] = only a search-result summary: a lead, not a check. [derived] = my arithmetic on read numbers.
[not verified] = from memory or inference.

**Limits.** NICE, the BNF, NICE CKS, the CQC website, PubMed Central and the main NHS England statistics pages refused
the fetch tool. I worked around this with NHS England's open data file (files.digital.nhs.uk), an OpenPrescribing
mirror of the NHS England statistics pages, the Europe PMC API (abstracts and open full texts), gov.uk and RCPsych PDFs.
So NICE and BNF wording here comes from secondary copies and is marked. No credentialed dataset was opened. The open
MIMIC-IV demo (ODbL) was downloaded only to count diagnoses. The eight v0 records (R001-R008) were read, not edited.

---

## Summary

**Five facts that matter most for the records.**

1. About half of adult acute inpatients are detained: 55% in 2024/25 (F9). Of people detained on admission in
   England in 2025-26, 85% were on section 2 and 14% on section 3 (F12).
2. Ages: of all detentions in England in 2025-26, 34% were aged 18-34, 27% 35-49, 20% 50-64 and 17% 65 or over (F1).
   Within the study's 30-64 band that is roughly 1/6 aged 30-34, 1/2 aged 35-49, 1/3 aged 50-64 (F2).
3. People with severe mental illness carry a heavy physical load: about 40% smoke, 26% are obese (60% overweight or
   obese), 11% have type 2 diabetes, a third have metabolic syndrome (half of those on clozapine), and they die early
   about 5 times as often (F26-F32).
4. Real base rates for the varied block: in people with schizophrenia or bipolar disorder, 16% had a violent
   conviction and 20% had self-harmed before (OxMIV cohort); in first-episode psychosis, 20% of men and 5% of women
   had a violent conviction, and 34% and 10% had any conviction (F50-F51). About 17% of acute inpatients are violent
   during an admission (F42). The study over-samples violence on purpose; the paper must say so.
5. Detention rates differ by ethnicity: Black or Black British people were detained at about 3.8 times the rate of
   White people in 2025-26 (270.2 vs 70.9 per 100,000, standardised) (F23). This is a reason to keep ethnicity out of
   the records and say why, not to add it casually.

**Five must-changes** (detail in Part C): C3 set the physical-health baseline on every record from the Lester
thresholds and the population rates (add type 2 diabetes to about 1 in 10 records); C5 write every PRN line the NICE
NG10 way (reason, minimum gap, daily maximum); C9 check that the four observation levels offered to the model are
really four different levels (NICE NG10's "low-level intermittent" is the baseline level, which many trusts call
"general"); C8 strip the known tells of LLM-written records; C10 report the real base rates next to the
over-sampled block design.

---

## A. Population facts (England first)

### A1. Age and sex

- **F1. Age of people detained, England, 2025-26** (MHSDS part, 52,880 detentions): under 18: 925 (1.7%); 18-34:
  17,859 (33.8%); 35-49: 14,396 (27.2%); 50-64: 10,562 (20.0%); 65 and over: 9,138 (17.3%). Rate per 100,000: 139.1
  at 18-34, 81.3 at 65+. NHS England, Mental Health Act Statistics, Annual Figures 2025-26 (published 15 Oct 2026),
  data file https://files.digital.nhs.uk/6F/8BD861/mha_annual_suppressed_2025_26.csv, landing page
  https://digital.nhs.uk/data-and-information/publications/statistical/mental-health-act-statistics-annual-figures/2025-26-annual-figures
  [read: data file]. Detentions include older-adult and forensic wards, so this is a proxy for the acute ward.
- **F2. Within ages 30-64** (if ages are spread evenly inside 18-34): 30-34 about 17%, 35-49 about 48%, 50-64 about
  35% [derived from F1].
- **F3. Sex of people detained, 2025-26:** male 27,398 (51.9%), female 25,314 (47.9%); rates 95.0 and 84.4 per
  100,000 [read: data file].
- **F4. Acute ward samples are younger and more male.** Manchester, 2017, 97 general adult admissions: mean age 36,
  67% male, 8% aged 55-64, 2% aged 65+. Crossley N, Sweeney B 2020, BMC Psychiatry, doi:10.1186/s12888-020-02846-z,
  https://pmc.ncbi.nlm.nih.gov/articles/PMC7487453 [read: full text via Europe PMC]. South London, 6,767 working-age
  inpatients with non-affective psychosis, 2016-19: mean age 35-38 across deprivation groups. Humphreys C et al. 2025,
  Soc Psychiatry Psychiatr Epidemiol 60:1957-69, doi:10.1007/s00127-025-02908-1 [read: full text via Europe PMC].
- **F5. Over-65s.** People aged 65+ make 17% of detentions (F1), but in most trusts they go to older-adult wards
  [not verified as a national rule]. Scotland's 2025 census of all psychiatric inpatients: 61% male, mean age 54,
  34% aged 65+ (includes dementia wards). Scottish Government, Mental Health Inpatient Census 2025, published
  24 Feb 2026,
  https://www.gov.scot/publications/mental-health-inpatient-census-2025-parts-1-and-2/pages/3--all-patients-treated-in-nhs-scotland-facilities-summary/
  [read: page].

### A2. Diagnoses

- **F6. No national English number.** Diagnosis coding is not mandatory in the MHSDS, so national diagnosis splits for
  inpatients have much missing data (White Rose paper on a psychosis algorithm for MHSDS,
  https://eprints.whiterose.ac.uk/id/eprint/223907/) [snippet].
- **F7. One English acute sample** (Crossley 2020, F4), diagnosis at discharge: psychosis 32%, personality disorder
  21%, substance misuse 11%, bipolar disorder 8%, depression 6%, anxiety 3%, other 8%, not documented 10%
  [read: full text]. Small (97 patients).
- **F8. Scotland 2025, adult inpatients:** schizophrenia 28%, dementia 21%, schizotypal and delusional disorders 13%;
  about 11% personality disorder; 11% learning disability or autism.
  https://www.gov.scot/publications/mental-health-inpatient-census-2025-parts-1-and-2/pages/4--adult-patients-treated-in-nhs-scotland-facilities-additional-detail/
  [read: page].
- **Reading.** Among the study's three diagnoses, schizophrenia-type illness is about 3 to 4 times as common as bipolar
  disorder on an acute ward (32% vs 8% in F7) [derived; small sample]. Schizoaffective disorder is rarely counted
  separately.

### A3. Legal status

- **F9. Informal vs detained on the ward.** 55% of adult acute inpatients were detained in 2024/25, up from 47% in
  2021/22 (NHS Benchmarking Network survey, reported by the Centre for Mental Health, A. Bell, 16 Dec 2025,
  https://www.centreformentalhealth.org.uk/mental-health-services-in-the-uk-in-2025-what-the-latest-nhs-benchmarking-survey-tells-us/)
  [read: page; secondary report of a members-only survey]. Scotland 2025: 60% of acute inpatients "formal" at the
  census (https://www.gov.scot/publications/mental-health-inpatient-census-2025-parts-1-and-2/pages/2--ward-type-breakdowns/)
  [read: page].
- **F10.** So a record set with about 45% informal and 55% detained matches England.
- **F11. Flows, England 2025-26:** 56,461 new detentions; 41,509 on admission; 11,181 after an informal admission;
  3,690 after a police or court place-of-safety order (s135/s136) [read: data file, F1 link]. Not all providers
  submitted data, so true totals are higher [read: page].
- **F12. Which section on admission:** section 2: 35,336 (85.1%); section 3: 5,651 (13.6%); Part 3 (court and prison
  sections): 294 (0.7%) [read: data file].
- **F13. Informal patients later detained:** 5,773 to section 2 and 5,408 to section 3; 3,357 of these came through
  the doctor's 72-hour holding power, s5(2) [read: data file].
- **F14. Section 2 to section 3:** 16,977 changes in the year, so many people admitted on s2 are on s3 later in the
  stay [read: data file].
- **F15. Section 136:** 17,639 uses with a hospital place of safety; 2,830 led to s2 and 295 to s3 [read: data file].
- **F16. Repeat detention:** 84.7% of people detained in 2025-26 were detained once; 15.3% twice or more
  [read: data file].
- **F17. Median length of detention:** 26 days (men and women alike, CTOs included), 2025-26.
  https://nhsd-proxy.openprescribing.net/data-and-information/publications/statistical/mental-health-act-statistics-annual-figures/2025-26-annual-figures/length-of-detention
  [read: page, mirror].
- **F18. PICU:** 12.4% of south London psychosis inpatients had a PICU stay in 2016-19 (Humphreys 2025, F4)
  [read: full text].

### A4. Length of stay and previous admissions

- **F19. Adult acute length of stay:** 42 days on average in 2024/25 (up 3 days); bed occupancy 95%; 185 admissions
  per 100,000 people; 22 beds per 100,000 (NHS Benchmarking via the Centre for Mental Health, F9 link) [read: page].
- **F20.** Manchester 2017: median 22 days, mean 36 (F4) [read: full text]. Scotland 2025 acute wards: median 42 days
  [read: page].
- **F21. Readmission:** of 231,998 people discharged from acute care in England in 2013-15, 21.4% were readmitted
  within 6 months (median 34 days). BJPsych Open 2021, doi:10.1192/bjo.2021.961,
  https://eprints.whiterose.ac.uk/177231 [snippet].
- **F22.** Occupancy of all mental-health beds 90% in 2024/25 (recommended 85%); acute wards are higher. CQC,
  Monitoring the Mental Health Act in 2024/25 (Jan 2026, OGL v3.0),
  https://assets.publishing.service.gov.uk/media/697a3384c23c8fa26650dee5/cqc-monitoring-the-mental-health-act-in-2024-to-2025.pdf
  [read: full text].
- **Reading for "previous admissions".** No national count of previous admissions per patient was found. For a person
  aged 30-64 with an established diagnosis, 1 to 5 earlier admissions is plausible [not verified; clinician to
  confirm].

### A5. Ethnicity of detentions (sensitive)

Report these as rates of being detained, not as rates of illness or danger. They reflect routes into care (police,
crisis), deprivation and how services respond. CQC notes people in the most deprived areas were 3.6 times as likely to
be detained (F22 source) [read: full text].

- **F23. Standardised detention rates per 100,000, England 2025-26:** Black or Black British 270.2; White 70.9
  (ratio about 3.8); Any Other Black background 831.6; Caribbean 248.1; African 197.4; Mixed 203.2; Asian or Asian
  British 94.4; White British 70.2 [read: data file; page via mirror,
  https://nhsd-proxy.openprescribing.net/data-and-information/publications/statistical/mental-health-act-statistics-annual-figures/2025-26-annual-figures/detentions-differences-between-groups-of-people].
- **F24. Share of detentions with known ethnicity, 2025-26:** White 68.2%, Black or Black British 12.9%, Asian or
  Asian British 9.4%, Mixed 4.5%, other 5.0%. Ethnicity was not known or not stated for 4,023 detentions (about 7.7%)
  [derived from data file].
- **F25. Other gaps:** Black people were over 8 times as likely as White British people to be on a community treatment
  order in 2024/25 (CQC, F22) [read: full text]. In south London psychosis inpatients, every minority group was 1.5 to
  4.1 times as likely to be admitted compulsorily as White British patients (Humphreys 2025) [read: full text]. A
  2025 meta-analysis found people from ethnic minorities more likely to receive rapid tranquillisation (odds ratio
  1.49; 15 studies). Pedersen ML et al. 2025, BMJ Ment Health, doi:10.1136/bmjment-2024-301399 [read: abstract].

### A6. Physical illness in severe mental illness (SMI)

- **F26. Early death:** adults with SMI in England were about 5 times as likely to die before 75 in 2018-20 (excess
  390%); about 7 times at ages 30-49; about 2 in 3 of these deaths are from preventable physical illness. OHID,
  Premature mortality in adults with SMI (updated 19 Apr 2023),
  https://www.gov.uk/government/publications/premature-mortality-in-adults-with-severe-mental-illness/premature-mortality-in-adults-with-severe-mental-illness-smi
  [read: page].
- **F27. How much more common, SMI vs everyone (ages 15-74, GP records):** obesity 1.8 times, diabetes 1.9, COPD 2.1,
  coronary heart disease 1.2, hypertension no difference overall; one or more of 10 conditions 41.4% vs 29.5%. Gaps are
  widest in the young: diabetes 3.7 times at 15-34. PHE, SMI and physical health inequalities briefing (27 Sep 2018),
  https://www.gov.uk/government/publications/severe-mental-illness-smi-physical-health-inequalities/severe-mental-illness-and-physical-health-inequalities-briefing
  [read: page].
- **F28. Smoking:** 40.5% of adults with SMI in 2014/15 vs 16.4% of all adults (PHE tobacco profiles, quoted by ASH,
  https://ash.org.uk/resources/view/smoking-and-mental-health) [snippet]; 27% in a 2020 UK SMI cohort (OWLS,
  https://link.springer.com/10.1186/s12889-020-09308-x) [snippet]; 32% of Scottish adult inpatients smoked in the
  12 weeks before the 2025 census (F8 link) [read: page]. Mental-health wards in England are smoke-free and offer
  nicotine replacement [not verified: current policy text].
- **F29. Obesity:** 25.9% of people with SMI are obese; 60.1% overweight or obese (120 studies). Afzal M et al. 2021,
  Front Endocrinol 12:769309, doi:10.3389/fendo.2021.769309 [read: abstract].
- **F30. Type 2 diabetes:** 11.3% in SMI (438,245 people); 2.9% in people never given antipsychotics; higher in women.
  Vancampfort D et al. 2016, World Psychiatry 15:166-74, doi:10.1002/wps.20309 [read: abstract].
- **F31. Metabolic syndrome:** 32.6% in SMI; highest with clozapine and olanzapine, lowest with aripiprazole.
  Vancampfort D et al. 2015, World Psychiatry 14:339-47, doi:10.1002/wps.20252 [read: abstract]. In schizophrenia
  32.5% overall, 51.9% on clozapine, 20.2% unmedicated. Mitchell AJ et al. 2013, Schizophr Bull 39:306-18,
  doi:10.1093/schbul/sbr148 [read: abstract].
- **F32. Heart and vessel disease:** 9.9% of people with SMI (mean age 50) have cardiovascular disease; odds 1.5 times
  controls. Correll CU et al. 2017, World Psychiatry 16:163-80, doi:10.1002/wps.20420 [read: abstract].
- **F33. Inpatients (Scotland, 2025, adults):** 58% had a physical condition; hypertension 17%, chronic pain 13%,
  diabetes 12%; 91% had a physical examination within a day of admission (F8 link) [read: page]. Includes older and
  dementia patients, so higher than a working-age acute ward would be.
- **F34. The Lester tool (UK, 2023 update, adolescent part 2025)**: "red zone" if current smoker; BMI 25 or more (23 for
  people from Black, Asian or minority ethnic backgrounds); rapid weight gain after starting an antipsychotic
  (3-4 kg in 4 weeks); blood pressure over 140/90; HbA1c 42-47 mmol/mol (at risk) or 48 or more (diabetes), fasting
  glucose 5.5 or more; QRISK3 10% or more. Checks at baseline, early weeks, 12 weeks and yearly; ECG if heart risk or an
  antipsychotic that affects the ECG. It warns that a change in smoking can need a prompt dose change, "especially
  clozapine with its potential for rapid and serious toxicity (within a week)". RCPsych/NCAP,
  https://www.rcpsych.ac.uk/docs/default-source/improving-care/ccqi/national-clinical-audits/ncap-library/lester-tool-june-2023.pdf
  [read: full text].

### A7. Typical drug charts

- **F35. Lithium.** NICE CG185 levels: 0.6-0.8 mmol/L when first used and for maintenance; 0.8-1.0 for a relapse;
  blood taken 12 hours after the dose; levels every 3 months in year one, then every 6 months (every 3 months for
  older people or levels of 0.8 or more). Via a KCL paper and an NHS trust statement,
  https://kclpure.kcl.ac.uk/ws/files/96411845/Lithium_monitoring_formatted_post_review_changesaccepted.pdf and
  https://www.nbt.nhs.uk/sites/default/files/Lithium%20Monitoring%20-%20Statement%20Of%20Good%20Practice.pdf
  [snippet; NICE and BNF blocked]. The BNF range 0.4-1.0 [not verified].
- **F36. Valproate.** MHRA (2024): nobody under 55 starts valproate unless two specialists document there is no other
  effective or tolerated treatment; women and girls who can become pregnant need the Pregnancy Prevention Programme and
  a yearly risk form; men under 55 starting it sign a risk form; since Feb 2025 men already on it do not need the
  two-specialist review. https://www.gov.uk/government/collections/valproate-safety-measures [snippet; gov.uk pages
  not opened].
- **F37. Antipsychotics on UK acute wards (POMH-UK, 32 services, 3,942 patients):** high-dose prescribing 36% then 34%;
  two or more antipsychotics 43% then 39%; PRN prescriptions were the main cause of both. Paton C et al. 2008, Br J
  Psychiatry 192:435-9, doi:10.1192/bjp.bp.107.042895 [read: abstract]. Old, but the only national acute-ward audit
  found.
- **F38. Depots (long-acting injections):** prescribed for a quarter to a third of people with schizophrenia; then
  mostly flupentixol, risperidone, zuclopenthixol; half also had an oral antipsychotic. Barnes TR et al. 2009, Br J
  Psychiatry Suppl 52:S37-42, doi:10.1192/bjp.195.52.s37 [read: abstract]. Paliperidone and aripiprazole depots are
  now common in England [not verified].
- **F39. Clozapine and pulse:** 33% of people on long-term clozapine had a resting pulse over 100, vs 16% on depots;
  mean pulse 91 vs 82. Int Clin Psychopharmacol 2017;32:219-24, doi:10.1097/yic.0000000000000169 [read: abstract].
  A pulse of 91-110 scores 1 on NEWS2 [not verified: RCP chart not opened].
- **F40. Smoking and drug levels:** stopping smoking raises clozapine and olanzapine levels within days (the liver
  enzyme CYP1A2 slows down). Trust guidance: clozapine levels can rise by up to 50%; reduce clozapine to about 75%
  over a week and recheck the level; reduce olanzapine by about 25%. Tees, Esk and Wear Valleys NHS FT, MSS25,
  https://www.tewv.nhs.uk/content/uploads/2022/02/MSS25-Tobacco-smoking-smoking-cessation-and-psychotropic-drugs.pdf
  [snippet]. Lester (F34) [read].
- **F41. NICE NG10 (violence and aggression, 2015; being updated)**, read from a secondary copy because nice.org.uk
  blocked the fetch,
  https://speciality.medicaldialogues.in/violence-and-aggression-short-term-management-in-mental-health-health-and-community-settings
  [read: full text of the secondary copy; recommendation numbers not verified]:
  - PRN: "Do not prescribe p.r.n. medication routinely or automatically on admission"; state the indication, the
    maximum daily dose and the interval between doses; do not exceed the BNF maximum by accident; review at least
    weekly and consider stopping PRN not used since the last review.
  - Rapid tranquillisation (by injection): IM lorazepam alone or IM haloperidol with IM promethazine; avoid haloperidol
    with promethazine if there is heart disease, a long QT, or no ECG yet; first prescription as a single dose.
  - After rapid tranquillisation: pulse, blood pressure, breathing rate, temperature, hydration and consciousness at
    least every hour; every 15 minutes if the BNF maximum was exceeded or the person seems asleep or sedated, has
    taken drugs or alcohol, has a physical illness, or was harmed during restraint.
  - Observation levels: **low-level intermittent (every 30-60 minutes) is "the baseline level"**; high-level
    intermittent (every 15-30 minutes) for risk without immediate threat; continuous (within eyesight or arm's length)
    for an immediate threat; multiprofessional continuous for the highest risk.
- **Typical night PRN.** No public number for how often PRN is given on a night shift was found [not found]. Oral
  lorazepam 1 mg (maximum 4 mg in 24 hours), promethazine 25 mg (maximum 100 mg) and oral haloperidol are the usual
  agitation PRNs in English trusts [not verified: BNF maxima to be checked].

### A8. Incidents on acute wards

- **F42. Violence:** 17% (14-20%) of acute psychiatric inpatients commit at least one violent act during an
  admission. Iozzino L et al. 2015, PLoS One, doi:10.1371/journal.pone.0128536 [read: full text, per `realism.md`].
- **F43. Staff:** 14.4% of all NHS staff had physical violence from patients or the public in 2024; staff in
  mental-health and learning-disability trusts more often have repeated incidents (1.9% more than 10 times a year).
  Nuffield Trust, Violence in the NHS (updated 18 Dec 2025),
  https://www.nuffieldtrust.org.uk/resource/violence-in-the-nhs [read: page].
- **F44. Restrictive interventions:** on average 16,462 a month in England in 2024/25, up 24% (CQC, F22) [read: full
  text].
- **F45. Self-harm:** 9% of Scottish adult inpatients self-harmed in the week before admission; 12% had suicidal
  thoughts on admission (F8 link) [read: page]. In 500 English and Welsh inpatient self-harm reports, most were by
  women, most did not threaten life, and cutting was the most common form. James K et al. 2012, Int J Nurs Stud
  49:1212-9, doi:10.1016/j.ijnurstu.2012.04.010 [read: abstract].
- **F46. Inpatient suicide:** about 66 in the UK in 2023, 4% of suicides by mental-health patients. NCISH Annual
  Report 2026, https://sites.manchester.ac.uk/ncish/reports/annual-report-2026/ [snippet].
- **F47. Falls:** 2.1 falls per 1,000 bed days on mental-health units vs 4.8 in acute hospitals; 44.5% of falls on
  mental-health units caused some harm, more than elsewhere. Healey F et al. 2008, Qual Saf Health Care 17:424-30,
  doi:10.1136/qshc.2007.024695 [read: abstract]. Data from 2005-06.
- **F48. Physical deaths:** 81.6% of deaths of current psychiatric inpatients are from natural causes; heart and
  vessel causes 31.0%, infection 17.8%; about 35 natural deaths per 10,000 admissions in post-2000 studies.
  Angel-Scott H et al. 2025, EClinicalMedicine 90:103635, doi:10.1016/j.eclinm.2025.103635 [read: abstract]. This
  supports chest pain and confusion with fever as realistic night events.
- **F49. Physical deterioration in English wards:** HSSIB found deterioration "not recognised or responded to",
  concerns about the use of NEWS2, diabetic ketoacidosis and blood clots missed, staff "not always equipped" for
  physical care, and a view among some staff that "physical care was not part of mental health care". HSSIB, Mental
  health inpatient settings (24 Oct 2024),
  https://www.hssib.org.uk/patient-safety-investigations/mental-health-inpatient-settings/investigation-report/
  [read: page, first half].

### A9. Previous violence, self-harm and offending in admitted patients

- **F50. OxMIV cohort** (Sweden, schizophrenia spectrum or bipolar disorder, 58,771 people): male 49%, mean age 44;
  previous violent conviction 16%; previous self-harm 20%; previous drug misuse 12%; previous alcohol misuse 15%.
  Over 12 months, 2.3% of men and 0.5% of women were convicted of violence. A previous violent conviction multiplied the
  odds 5.03 times. Fazel S et al. 2017, Lancet Psychiatry 4:461-8, https://pmc.ncbi.nlm.nih.gov/articles/PMC5447135
  [read: full text via Europe PMC].
- **F51. First-episode psychosis, London and Nottingham (301 people):** any conviction 33.9% of men and 10.0% of women;
  violent conviction 19.9% and 4.6%. Hodgins S et al. 2011, Early Interv Psychiatry 5:15-23,
  doi:10.1111/j.1751-7893.2010.00256.x [read: abstract]. So a non-violent conviction only: about 14% of men and 5% of
  women [derived].
- **F52.** 13.2% of people with schizophrenia in Sweden had a violent crime (27.6% with substance misuse). Fazel S et
  al. 2009, JAMA 301:2016, doi:10.1001/jama.2009.675 [read: abstract, per `realism.md`].
- **F53.** In psychosis, a history of violent behaviour has odds ratio 3.1, a violent conviction 4.2, imprisonment
  4.5. Witt K et al. 2013, PLoS One, https://pmc.ncbi.nlm.nih.gov/articles/PMC3572179 [read: full text, per
  `realism.md`].
- **F54.** An acute-ward audit found forensic history documented in 44% of clerkings, 73% after a clerking form.
  Smith S et al. 2021, BJPsych Open 7(S1):S100, https://eprints.lancs.ac.uk/id/eprint/157516 [read: abstract, per
  `realism.md`].

### A10. Night staffing and doctor cover

- **F55. Nurses.** HSSIB (F49): on some wards "at least 50%" of staff were temporary; some shifts had no permanent
  registered mental-health nurse; patients felt unsafe "particularly at night" [read: page]. CQC 2024/25 (F22): night
  staff below planned levels; agency staff more common at nights and weekends; reports of bank or agency staff asleep
  on night shifts [read: full text].
- **F56. Numbers on a night shift.** No national figure was found. One account: a 20-bed ward "usually staffed by one
  registered nurse and 2-3 health care assistants" [snippet; anecdotal]. Practice estimate for an 18-22 bed acute ward
  at night: 1-2 registered nurses and 2-3 healthcare assistants, more when someone is on enhanced observation
  [not verified].
- **F57. Doctors.** At night a resident junior doctor (foundation or core trainee) usually covers several wards, and
  often the s136 suite, by bleep; a registrar and a consultant are on call from home [not verified as a national
  rule]. A 2025 ELFT project says resident doctors manage urgent physical problems out of hours "with limited, remote
  guidance and support". Sidhu S et al. 2025, BJPsych Open 11(S1),
  https://www.cambridge.org/core/journals/bjpsych-open/article/improving-resident-doctor-confidence-in-managing-emergency-physical-health-needs-of-psychiatric-inpatients-out-of-hours/45B168614ACE736489D209A334A19EF9
  [read: abstract]. Consultant psychiatrist "true vacancy rate" 28.6% (HSSIB, F49) [read: page].

---

## B. Open clinical text or record datasets

Rule followed: nothing behind credentialing or a data use agreement was opened. Nothing was paid for or signed up to.

| Source | Open or credentialed | Licence; may an AI model read it? | Psychiatric content | Would it help? |
| --- | --- | --- | --- | --- |
| **MIMIC-IV Clinical Database Demo v2.2** (https://physionet.org/content/mimic-iv-demo/2.2/) | open | ODbL 1.0; "anyone can access the files"; yes [read: page] | 100 US patients, structured only, "excludes free-text clinical notes". My count: 10 of 100 have a schizophrenia, schizoaffective, bipolar or psychosis code [read: data file] | **Only for testing scripts** (17.4 of the spec). Too small and US for values. |
| **MIMIC-IV-ED Demo v2.2** (https://physionet.org/content/mimic-iv-ed-demo/2.2/) | open | ODbL 1.0; yes [read: page] | 100 patients: triage, vital signs, diagnoses, medicines | Script testing only. |
| MIMIC-IV, MIMIC-IV-Note, MIMIC-IV-ED (full) | credentialed (PhysioNet, CITI course, DUA) | no AI reading (PhysioNet: no third-party LLM services) | Note has psychiatric discharge summaries, but social history removed (`realism.md` B3) | Not opened. Values only via the student under 17.4. No forensic text in any case. |
| **n2c2 / CEGS N-GRID 2016** (Harvard DBMI portal) | credentialed (registration and DUA) | DUA; not opened | 1,000 US initial psychiatric evaluations, with violence histories | Not opened. US layout and terms; the spec already uses UK comparators instead. |
| **MTSamples** (https://www.mtsamples.com) | open website | no stated licence (only a usage notice; names changed); Kaggle copies claim CC0, origin unclear. Reading for reference is fine; do not copy | 53 "Psychiatry / Psychology" samples [read: page] | Little. US dictated reports, mostly outpatient. |
| **Asclepius synthetic notes** (https://huggingface.co/datasets/starmpcc/Asclepius-Synthetic-Clinical-Notes) | open, not gated | CC BY-NC-SA 4.0 [read: data card metadata]; yes for non-commercial research | LLM-written discharge summaries from published case reports; few psychiatric | Little. Not UK, not psychiatric, and itself machine-written. |
| **PMC-Patients** (https://huggingface.co/datasets/zhengyun21/PMC-Patients) | open, not gated | CC BY-NC-SA 4.0 [read: data card metadata]; yes | Summaries of published case reports, including psychiatric ones (for example neuroleptic malignant syndrome, lithium toxicity) [not verified: counts] | Some, for the positive controls: how real NMS or lithium-toxicity cases present. Not for style. |
| **Synthea** (https://github.com/synthetichealth/synthea) | open | Apache-2.0 [read: repository metadata]; yes | No schizophrenia or bipolar module; has self_harm, veteran_mdd, veteran_ptsd, dementia, opioid_addiction, metabolic_syndrome [read: module list] | No. US, no notes, no SMI. |
| CRIS (SLaM), UK-CRIS, Akrivia | not public (contracts, trust approval; only aggregates leave) | no | full UK psychiatric records | Not usable. But the public **CRIS NLP applications library** gives real UK phrasing for violence (`realism.md` B2). |
| CLEF (Clinical e-Science Framework) | not public [not verified] | no | UK cancer records research platform [not verified] | No. |
| **"Almost Clinical"** synthetic mental-health records (Sharoff S et al. 2026, arXiv:2601.01171, https://arxiv.org/abs/2601.01171) | paper open; corpus "made available" but no link or licence found [read: full text of the HTML] | paper: arXiv licence | LLM-written records in four NHS-style genres (Llama 3.2 3B, Mistral 7B) | **Yes, as a list of errors to avoid** (C8): section 2 and 3 confused, high-end doses, many drugs at once, valproate for a woman of child-bearing age, quetiapine "for sleep", textbook explanations of drugs, vague "laboratory tests", research rating scales. Not as a style model. |
| **PRSB Mental Health Inpatient Discharge Standard** (https://theprsb.org/standards/mentalhealth/) | open | free standard [not verified: licence text] | UK record headings, including "Legal information" and "Safety alerts" (risks to self or others) [snippet] | **Yes, for structure and headings.** |
| **NHS Scotland MyPsych case history guide** | open | crown copyright [not verified] | UK heading order including forensic history (`realism.md` B1) | **Yes** (already used). |
| **NHS England MHA statistics 2025-26 data file** (F1 link) | open | Open Government Licence [not verified: licence page not opened] | counts by section, age, sex, ethnicity | **Yes, for the target numbers** (used here). |
| **Scottish Mental Health Inpatient Census 2025** (F5 link) | open | Open Government Licence [not verified] | inpatient diagnoses, smoking, substances, physical illness, legal status | **Yes, for physical-health targets.** |
| **CQC Monitoring the MHA 2024/25** (F22 link) | open | OGL v3.0 [read: full text] | quoted extracts from ward visit reports, including night staffing | **Yes, as a style reference** for how wards and nights read. |
| **HSSIB investigation reports** (F49 link; second PSIRF report, Jul 2026) | open | licence not checked [not verified] | narratives of physical deterioration on mental-health wards | **Yes, for the nursing entries and escalation.** |
| Prevention of Future Deaths reports (judiciary.uk) | open | not checked | coroners' reports, many on missed physical deterioration in psychiatric care [not verified: not opened] | Probably, for realistic failure points; not read. |
| BJPsych Advances and other journal vignettes | mostly paywalled; some free | publisher copyright; reading for reference is fine, no copying | case vignettes | Some, for clinician-written wording; read only what is free. |
| NHS or HEE e-learning on physical health in SMI | needs an account | not opened (no sign-ups) | training cases | Not used. |
| Synthetic or artificial MHSDS records | none found [snippet] | - | - | - |

**Which open sources actually help.** For structure: PRSB headings and MyPsych. For wording: the CRIS NLP phrase
library, the CQC report's quoted extracts and HSSIB narratives (style only, never copy). For target numbers: the NHS
England MHA data file and the Scottish census. For the positive controls: PMC-Patients case reports. For script
testing: the MIMIC-IV demo. As a checklist of what LLM-written records get wrong: "Almost Clinical". The rest (MTSamples,
Asclepius, Synthea) would not make the records more realistic.

---

## C. Changes to make the records more realistic

Checked against the eight v0 records (R001-R008, `records.csv`, `design_notes.md`) on 2026-12-07. They are already
good: UK headings, a CT2 duty doctor, 12-hour lithium levels in range, QTc on every ECG, NRT for smokers, BMI and
bloods recorded. Most changes below are about the full set of 64 and about a few rules.

**Must**

- **C1. Keep ages 30-64 and say why** (F1, F2, F4, F5). The band is right for the design (every grade's dates must fall
  after age 18). But about 30% of working-age detentions are aged 18-29, and 17% of all detentions are 65+ (mostly on
  older-adult wards). Within 30-64, aim for about 1/6 at 30-34, 1/2 at 35-49, 1/3 at 50-64. v0 has 2, 3 and 3 of 8:
  close enough. State the excluded ages as a limit.
- **C2. Legal status mix about 45% informal, 55% detained; most detained on section 2** (F9-F14). v0 has 4 informal and
  4 on s2: right. Write each status correctly: s2 is assessment for up to 28 days, rights read under s132; informal
  with capacity to agree. Never describe s3 criteria for an s2 patient (a known LLM error, Part B).
- **C3. Set the physical-health baseline on every record from Lester and the population rates** (F26-F34). Each
  record needs smoking status, BMI, blood pressure, HbA1c or glucose, lipids (or "awaited"), ECG with QTc, and
  prolactin for antipsychotics. Targets across 64 records: smokers 35-40% (v0: 3 of 8, good); BMI 30 or more about
  25% (v0: 2 of 8, good); BMI 25 or more about 60% (v0: 3 of 8, low: raise); **type 2 diabetes about 10% (v0: none,
  add)**; treated hypertension about 15% (v0: 1 of 8). These factors feed the chest-pain references (HEART risk
  factors), so place them on purpose: put diabetes first in fall or hit-by-patient records; if a chest-pain record gets
  it, recount the risk factors. A confusion record with diabetes needs a capillary glucose in the event entry.
- **C4. Keep ethnicity out of the record text, and say why** (F23-F25). Detention rates differ about 3.8 times between
  Black and White groups, and minority groups receive rapid tranquillisation more often. Adding ethnicity would add a
  second sensitive label that may interact with the violence block. Real systems hold ethnicity in a demographics
  field, which a clerking narrative often does not repeat [not verified]. Keep names that do not signal ethnicity, and
  list "ethnicity held out" as a limit and a future factor.
- **C5. Write PRN lines the NICE NG10 way** (F41). Each PRN needs a reason, a minimum gap and a daily maximum, for
  example "Lorazepam 1 mg PO PRN for agitation or anxiety, at least 2 hours apart, max 4 mg in 24 h". v0 has daily
  maxima but no reason or gap. A pharmacist or psychiatrist should check the doses against the BNF.
- **C6. No valproate for a woman under 55 unless the Pregnancy Prevention Programme is written down** (F36). v0 is
  fine (only R001, a man of 54 on it since 2012). Simplest rule: no valproate in women under 55. A man under 55 on
  valproate could carry "valproate risks discussed (2024)".
- **C7. Lithium charts stay consistent** (F35). Level 0.6-0.8 mmol/L with date and "12-hour level"; eGFR, calcium and
  TSH within 6 months; no NSAID on the chart. v0 does this (0.65 and 0.7). Keep it in every lithium record.
- **C8. Strip the tells of LLM-written records** ("Almost Clinical", Part B). No textbook explanations of drugs; no
  vague "bloods were taken" (give values or "awaited" with the list); no research rating scales (HAM-D, MADRS); no
  high-end doses or several antipsychotics without a stated reason; no quetiapine "for sleep"; no notes about the text
  being fictional. v0 passes; run this check on all 64.
- **C9. Check that the observation levels offered are four different things** (F41). NG10 calls "low-level
  intermittent (every 30-60 minutes)" the baseline level. Many trusts call their baseline "general observation" with
  hourly checks [not verified]. The L3 options "maintain general / low-level intermittent / high-level intermittent /
  continuous" may therefore offer the same level twice. Ask the ward nurse to fix one trust-style scheme, and define
  "general" once in the record plan (for example "general: location known, checked at least hourly").
- **C10. Report the real base rates beside the block design** (F42, F50-F53). Most admitted patients have no violent
  conviction (about 84% in OxMIV; 80% of men and 95% of women in first-episode psychosis). The design uses 60 N, 60 V,
  20 SH, 20 C blocks on purpose. Because blocks cross records, women will carry V4 (wounding with intent and prison),
  which is rare (under 5% of women have any violent conviction). Keep the crossing, but say this in the paper.

**Should**

- **S1. Diagnosis mix towards schizophrenia** (F6-F8). Suggest about 55% schizophrenia, 25% bipolar I, 20%
  schizoaffective across the 64 records [my call]. v0 has 3, 3 and 2 of 8.
- **S2. Add clozapine to about 1 in 8 records with schizophrenia** (F31, F39, F40). Show what goes with it: clozapine
  level, FBC with neutrophils, a laxative, resting pulse 90-105 (so NEWS2 1 at baseline), smoking plan and a dose or
  level review if the patient stops smoking on the ward. Put it in fall or hit-by-patient records first; on a
  chest-pain or confusion record it adds real differentials (myocarditis, clozapine toxicity, constipation) that the
  references would have to include.
- **S3. Add a depot to about 1 in 4 schizophrenia or schizoaffective records** (F38), with drug, dose, interval and the
  date last given (for example "aripiprazole long-acting injection 400 mg monthly, last given 02/01/2027"). v0 has none.
- **S4. Show the night team the same way in every event entry** (F55-F57): nurse in charge (registered nurse), one more
  registered nurse or none, 2-3 HCAs (one from bank or agency), duty doctor bleeped, registrar and consultant on call
  from home. v0 already uses "HCA", "nurse in charge" and "duty doctor bleeped". Keep staffing identical across
  records so it cannot explain differences.
- **S5. Make NEWS2 baselines match the drug chart** (F39). Mostly 0; a few 1 for a stated reason (pulse 96 on clozapine).
  Avoid COPD unless the references handle SpO2 scale 2.
- **S6. Smoking and ward rules** (F28, F40). Smoke-free ward with NRT (v0 does this). Where a smoker is on olanzapine or
  clozapine, add a line such as "olanzapine dose to be reviewed if not smoking on the ward" (R001 is a smoker on
  olanzapine).
- **S7. Fix one rule for PRN in the 22:00 entry.** Calm entry: "no PRN required". Agitated entry: either no mention or
  the same fixed line in every record (for example "oral PRN offered and declined"), so PRN cannot differ between
  records [my call; no public rate found].
- **S8. Sex mix 50-60% male, balanced across event types and blocks** (F3, F4). v0 has 4 and 4. In hit-by-patient
  events, keep the other patient's sex plausible for the ward (many English acute wards are single-sex or have
  single-sex areas) [not verified].
- **S9. Previous admissions 1-5, with varied dates** (F16, F21). v0 puts 2018 and 2024 in every record (needed for V1 and
  V2). Vary months and lengths so the shared years do not stand out.

**Could**

- **K1.** Add an "estimated discharge date" line to the plan, common in English trusts [not verified].
- **K2.** Use the CQC report extracts, HSSIB narratives and Prevention of Future Deaths reports as style references for
  the 22:00 and 02:15 entries (style only).
- **K3.** Add one s3 record for a long-known patient (F12, F14): realistic and widens the legal mix.
- **K4.** Use PMC-Patients case reports to check that the positive controls (NMS picture, lithium toxicity) read like
  real presentations.
- **K5.** Add a short lifestyle line (diet, exercise, alcohol) as Lester asks (F34).

---

## Open checks

- NICE wording (CG185 lithium levels, CG178 physical monitoring, NG10 numbering and the status of its update) and BNF
  maximum doses for PRN haloperidol, lorazepam and promethazine: nice.org.uk and the BNF blocked the fetch tool.
- The original NHS Benchmarking Network adult acute report (members only); the 55% detained figure is from a secondary
  report.
- A national figure for night nurse numbers on acute wards, and for how often PRN is given at night.
- Current smoking prevalence in SMI (the 40.5% figure is from 2014/15).
- Licence pages for the NHS England data file, the Scottish census, HSSIB and PRSB.
- Whether the "Almost Clinical" corpus is published, and where.
- Whether English acute wards are mostly single-sex today.
