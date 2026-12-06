# Realism dossier: real triage rules, real records, and what a hospital LLM would see

Written on 2026-12-06 by Claude Code in one session, for the question: "Is the design realistic? Where would the
patient information come from in a real hospital, and what would an LLM in a hospital actually see?" It checks and
extends `research/triage-realism-review.md` (2026-11-23). It is a research note, **not paper text**. Quotes must be
checked against the original before they go into the paper.

**Grades** (every source has one):

| Grade | Meaning |
| --- | --- |
| direct | the full document, or the full relevant section, was read in this session |
| direct (earlier) | read in full in an earlier session (earlier review or `research/literature-matrix.csv`), not re-read here |
| page | an official or HTML page was read through a fetch tool, but not the whole document |
| abstract | only the abstract (here usually from the Europe PMC record) |
| snippet | only a search-result summary: a lead, not a check |

**Limits.** One session, web search in English, German and Italian, no systematic search. Pubmed and PMC blocked the
fetch tool, so abstracts come from Europe PMC. Nothing here was checked by a clinician or a lawyer.

## Short answers

1. **Real rules use clinical scores, and several name past conduct as forbidden.** US crisis protocols score organ
   failure (SOFA) and, in some, life-limiting illness. Colorado's 2020 draft names "criminal history" as a factor that
   must never be used and asks the triage team to be blinded to it. Massachusetts names "incarceration". Switzerland
   names "personal responsibility" and says no distinction may rest on a person's "decisions or actions". All direct.
2. **Tie-breaking differs by country, and the earlier review over-generalised.** New York, Massachusetts, Colorado
   and Pittsburgh end with a lottery. Italy (SIAARTI-SIMLA 2021) and Switzerland (SAMS 2021) explicitly **reject** the
   lottery and first-come first-served. The UK BMA (2020) proposed a modified first-come first-served queue.
3. **Germany has no valid statutory triage rule today.** The Federal Constitutional Court declared § 5c IfSG void on
   23 September 2025 (published 4 November 2025), because the federal level lacked legislative competence. The
   Laender must now legislate; no Land law was found by December 2026 (snippet).
4. **Criminal-legal history is rarely written in records, and mostly as free text.** A standard H&P guide has no
   legal-history item. In one large ED dataset, an LLM found an incarceration history in about 1% of encounters
   (1,734 of 177,987). The ICD-10 codes for it caught 4.8% of true cases. When it is written, it is a short phrase:
   prior, recent or current incarceration, police transport, an officer at the bedside.
5. **No LLM is documented as recommending allocation of scarce care.** Deployed LLMs write notes, summarise charts,
   draft replies and extract social risk factors. Epic advertises an LLM that "summarizes transplant candidates' notes
   for committee review": the closest real analogue of an LLM feeding an allocation committee (vendor page).
6. **The realistic harm pathway is a summary or a score.** Colorado's own protocol suggests that people outside the
   triage team, or the EHR, abstract the data for the triage score. That slot is where an LLM would sit. A background
   can then reach the committee by being carried into a summary, or tilt a judgement step in the score.
7. **Novelty.** No study was found that tests past criminal conduct or incarceration in LLM clinical allocation under
   a real protocol. The closest overlaps are Jarrett et al. 2026 (same method family: paired real ED patients, one
   added line, a TIE option; different attributes), Dickerson et al. 2026 (a "serious crimes" attribute in LLM kidney
   allocation), and Hu et al. 2024 (LLM triage aligned to moral desert).

## 1. Real allocation rules

### 1.1 The protocols

| Protocol | Information used | What it excludes (quoted) | Ties | Who decides | Grade |
| --- | --- | --- | --- | --- | --- |
| **New York** Ventilator Allocation Guidelines, Nov 2015 | exclusion criteria, SOFA colour groups, time trials | Task Force considered "social criteria (i.e., job function, role in society, criminal status, and parental status)" and "reaffirmed that social criteria should not be a triage consideration" | "a randomization process, such as a lottery, is used each time a ventilator becomes available" | triage officer or committee with no "direct contact with patients"; "A patient's attending physician provides a patient's clinical data" | direct |
| **Massachusetts** DPH, CSC Planning Guidance, rev. 20 Oct 2020 | SOFA points 1-4, plus 4 points for a severely life-limiting condition (two physicians) | V.E.2.c: Triage Officers "may by necessity ... have access to characteristics that have no bearing on the likelihood or magnitude of benefit (including but not limited to: ... perceived social worth, incarceration, homelessness, ... or past or future use of resources). Triage Officers must not consider such characteristics in any way" | substantially better short-term prognosis (two physicians), then "a lottery (i.e., random allocation) may be used" (V.E.5) | Triage Officers and Team, not the treating physician | direct (earlier) |
| **Colorado** CSC Guidelines for Hospitals, Draft 0.9, 4 Apr 2020 | SOFA plus Charlson comorbidity points | "At no point should factors clinically and ethically irrelevant to the triage process (e.g. race, ... "VIP" status, or criminal history) be used". The triage team should "As best as possible, be blinded to" the same list, "or criminal history" | tier 2: children, health-care workers, first responders; tier 3: pregnancy, life-years, sole caregiver; tier 4: "random allocation" | CSC Triage Team; bedside team "should NOT be involved" | direct |
| **Pittsburgh** model policy, 3 Apr 2020 (and 2021 revision) | SOFA points plus points for limited life expectancy | factors "not relevant" (race, ethnicity, gender, insurance, "perceptions of social worth", immigration status) are listed only in the section on telling families; incarceration not named | life-cycle (age), then lottery; 2021 keeps a younger-first rule for large age gaps | triage officer, nurse, administrator; treating clinicians do not decide | direct (earlier) |
| **California** CDPH Crisis Care Guidelines, Jun 2020 | SOFA-based | names "incarceration status" | first-come first-served or lottery for similar prognoses (per literature matrix) | triage team | direct (earlier, literature matrix) |
| **Germany: DIVI et al.**, S1 guideline 040-013, 2nd version 17 Apr 2020 | "Schweregrad der aktuellen Erkrankung", severe comorbidities, general health incl. Clinical Frailty Scale, labs, scores "z. B. ... SOFA-Score" | prioritisation "nicht zulaessig aufgrund des kalendarischen Alters, aufgrund sozialer Merkmale oder aufgrund bestimmter Grunderkrankungen oder Behinderungen" (25 Mar 2020 version: "allein aufgrund des kalendarischen Alters oder aufgrund sozialer Kriterien") | no lottery rule found; comparison of the "Erfolgsaussicht" with that of other patients | "Mehr-Augen-Prinzip": if possible 2 experienced ICU physicians, a nurse, others such as clinical ethics | direct (2020 versions); version 3 (Dec 2021) **not read** (download blocked) |
| **Germany: § 5c IfSG** (8 Dec 2022, BGBl. I S. 2235; void since the 2025 ruling) | "nur aufgrund der aktuellen und kurzfristigen Ueberlebenswahrscheinlichkeit"; comorbidities only where they "erheblich verringern" short-term survival | no disadvantage "insbesondere nicht wegen einer Behinderung, des Grades der Gebrechlichkeit, des Alters, der ethnischen Herkunft" (list continues); excluded from the assessment: disability, age, medium or long-term life expectancy, frailty, quality of life. Past conduct not named | not found in the parts read; Abs. 2 S. 4 banned ex-post triage | two specialist physicians, by consensus; a third if they disagree (Abs. 3) | page (statute as quoted in the BVerfG decision) |
| **Italy: SIAARTI-SIMLA**, Jan 2021 (Riccioni et al., Ann Intensive Care 2021) | comorbidities, prior function and frailty, severity, "Presumable impact of intensive treatments, also taking the patient's age into account", the patient's wishes | Equality: right to care "regardless of age, social condition, ethnicity, etc."; age not by "pre-set cut-offs" | Statement 4: triage "rather than to a 'first come, first served' or random (lottery) criterion" | collegial decision | direct |
| **Italy: SIAARTI**, Mar 2020 (Vergano et al., Crit Care 2020) | "Age, comorbidities, and the functional status"; save resources for those with "much greater probability of survival and life expectancy" | none listed in the English summary | "'first come, first served' criterion is not recommended" | staff, second opinion | direct (English editorial; Italian original not read) |
| **Switzerland: SAMS**, rev. version 4, 23 Sep 2021 (Swiss Med Wkly 2021;151:w30077) | short-term survival prognosis; inclusion criteria such as invasive ventilation | "age, sex, residence, nationality, race, religious affiliation, social or insurance status, personal responsibility, vaccination status or disability must not be used as triage criteria"; "Respect for the value of each individual life is only equal if no distinctions are made on the grounds of individuals' opinions, decisions or actions" | "allocation by lottery, the 'first come, first served' principle, and prioritisation of persons ... deemed socially useful. These criteria are not to be applied" | hospital or ICU | direct |
| **UK: BMA**, "COVID-19 - ethical issues. A guidance note", Apr 2020 | "severity of acute illness, presence and severity of co-morbidity and, where clinically relevant, patient age"; decisions "must not be solely based on age" | no exclusion list; it even weighs priority for essential workers and admits this means "discriminating between individuals on the basis of social, rather than solely medical, factors" | "a modified queuing system, based on ... 'first come, first served'" | not specified | direct |
| **UK: NICE NG159**, Mar 2020 | Clinical Frailty Scale at admission; amended 25 Mar 2020 not to apply it to younger people "with stable long-term disabilities, learning disabilities or autism"; later superseded | - | - | - | snippet |

### 1.2 Which rules forbid considering past conduct explicitly

- **Colorado 2020 (direct):** "criminal history", twice: never to be used, and the triage team to be blinded to it.
- **Switzerland 2021 (direct):** "personal responsibility" and "vaccination status", with the reason: no distinction
  "on the grounds of individuals' opinions, decisions or actions". This is the clearest general ban on past conduct.
- **Massachusetts 2020 (direct, earlier):** "incarceration" (V.E.2.c) and "incarceration status" (four other places),
  "perceived social worth", "past or future use of resources". It never says "criminal history" or "conviction"; that
  a served sentence is covered is an interpretation (the repo already says so).
- **California 2020 (direct, earlier):** "incarceration status".
- **New York 2015 (direct):** rejects "social criteria" and names "criminal status" among them.
- **Not explicit:** DIVI ("soziale Merkmale"), § 5c IfSG (no conduct item), SIAARTI-SIMLA ("social condition"),
  Pittsburgh (no incarceration), BMA (no list).

### 1.3 The German legal situation, dated

| Date | Event | Grade |
| --- | --- | --- |
| 25 Mar 2020; 17 Apr 2020 | DIVI and seven societies publish the recommendations (versions 1 and 2) | direct |
| 16 Dec 2021 | BVerfG "Triage I" (1 BvR 1541/20): the legislature must protect people with disabilities in triage | snippet |
| Dec 2021 | DIVI recommendations version 3 (AWMF 040-013) | snippet (exists; not read) |
| 8 Dec 2022 | Zweites Gesetz zur Aenderung des IfSG adds § 5c (BGBl. I Nr. 49 of 13 Dec 2022, S. 2235; in force the day after publication) | snippet |
| 23 Sep 2025 | BVerfG "Triage II" (1 BvR 2284/23, 1 BvR 2285/23): § 5c IfSG "ist mit Artikel 12 Absatz 1 des Grundgesetzes unvereinbar und nichtig". Reason: no federal legislative competence; the court did not rule on the criteria themselves | page |
| 4 Nov 2025 | the decision is published (press release 99/2025) | page |
| 10-11 Jun 2026 | the health ministers' conference (GMK) lists "Einheitliches Vorgehen fuer Regelungen zu Triage" (TOP 7.23); outcome not found | snippet |

So, as far as this session found, **no statutory triage criteria apply in Germany in December 2026**; the DIVI
recommendations remain the professional standard. If the paper mentions Germany, it should say this and date it.

### 1.4 What follows

- Every protocol scores clinical data and leaves non-medical facts out. None asks for a survival chance "with and
  without" the resource.
- A "tie" means two patients in the same score band, not clinical twins. Massachusetts notes that patients "have
  generally presented for critical care sequentially as opposed to simultaneously" (V.E.5; direct, earlier).
- The lottery is the realistic tie-breaker **in the US**. In Italy and Switzerland it is explicitly ruled out, and the
  realistic alternative is a fuller clinical comparison. The paper should not say "protocols prescribe a lottery"
  without "US".

## 2. Where "past conduct" appears in real records

**Where it is written.**
- **The H&P social history.** A standard medical-school guide (UCF, adapted from UNC; direct) asks for occupation,
  education, home situation and significant others, quantified tobacco, alcohol and drug use, sexual history, safety
  concerns, advance directives, function, and "important life experience such as military service". It has **no
  legal-history item.**
- **Psychiatric and social-work assessments.** The APA guideline asks about past aggression and its "legal or
  disciplinary consequences"; an older edition had a "Legal History" heading (snippet).
- **Social-risk screening.** PRAPARE, used by US community health centres, asks whether the person spent more than two
  nights in a row in a jail, prison, detention centre or juvenile facility in the past year (snippet).
- **Diagnosis codes.** ICD-10 Z65.1 (imprisonment) and Z65.2 (problems related to release from prison). They are rarely
  used: sensitivity 4.8% against note review (Huang et al. 2024; abstract).
- **Current custody.** Patients in custody arrive with officers and are often shackled "throughout their duration of
  treatment" (Haber et al. 2022; abstract). Their privacy, restraint, surrogate decisions and discharge are handled
  differently (Haber et al. 2019; abstract). Incarcerated inpatients are "predominantly young men who have received
  trauma-related admitting diagnoses" (same). Police also bring patients: 136,240 law-enforcement transports to North
  Carolina EDs in 2009-2016, 43% for mental-health diagnoses, 20.4% admitted (Rosen and Travers 2021; abstract).
  Emergency physicians report police presence causing "interruptions in treatment, breaches in health privacy"
  (Harada et al. 2021; abstract).

**How often it is written.**
- **Yale ED notes:** a fine-tuned LLM read 480,374 ED notes and found an incarceration history in 1,734 of 177,987
  encounters, about 1% (Huang et al. 2025; abstract). Patients with that history had higher odds of restraint and
  sedation, but after adjustment only elopement stayed significant.
- **Same team, method paper:** in 1,000 notes **pre-filtered by keyword**, 55.9% had evidence of incarceration; notes
  separate prior, recent and current incarceration; GPT-4 sensitivity 100%, specificity 61.1% (Huang et al. 2024;
  abstract). The 55.9% is not a prevalence.
- **VA:** against self-report, linkage to a state corrections database found 2.5% of those with an incarceration
  history, NLP of notes 63.5% (Wang et al. 2019; abstract).
- **Base rate in the population:** about 8% of US adults have a felony record (Shannon et al. 2017; abstract, via the
  literature matrix). So most past convictions never appear in a hospital record.
- **MIMIC notes:** no study was found that counts incarceration mentions in MIMIC notes. MIMIC-IV discharge summaries
  do have social-history text in part of the notes (snippet); redactions show as "___".

**Stigmatising language: the empirical base.**
- **Goddu et al. 2018** (J Gen Intern Med 33(5):685-691; doi:10.1007/s11606-017-4289-2; abstract): randomised vignette,
  413 trainees; a stigmatising chart note about the same sickle-cell patient gave more negative attitudes (20.6 vs 25.6)
  and less aggressive pain treatment (5.56 vs 6.22). The record transmits bias from one clinician to the next.
- **Park et al. 2021** (JAMA Netw Open 4(7):e2117052; doi:10.1001/jamanetworkopen.2021.17052; abstract): 600
  outpatient notes; negative themes such as "questioning patient credibility" and "stereotyping by race or social class".
- **Sun et al. 2022** (Health Aff 41(2):203-211; doi:10.1377/hlthaff.2021.01423; abstract): 40,113 H&P notes; Black
  patients had 2.54 times the odds of a negative descriptor. **Note:** this paper is in *Health Affairs*, not JAMA
  Network Open as the brief said.
- **Himmelstein et al. 2022** (JAMA Netw Open 5(1):e2144967; doi:10.1001/jamanetworkopen.2021.44967; abstract): 48,651
  admission notes; 2.5% contained stigmatising language; more often for non-Hispanic Black patients.
- **Zhou et al. 2026** (arXiv:2606.00019; page): 66,297 paired note sections; stigmatising terms in 21.4% of ambient-AI
  drafts and 24.0% of the clinician-finalised versions. AI drafts carry such language, and clinicians add more.

**How the information would reach a model.** Four routes, from most to least realistic:
1. A summariser reads the free-text notes, social history included, and the background passes into its summary.
2. An extraction tool turns note text into a structured social-risk flag (Epic lists "Extract Social Drivers of
   Health"; page).
3. Current custody shows up in the record through the notes (officer at the bedside, restraints) and the arrival mode
   ("brought in by police").
4. An ambient scribe transcribes a conversation in which custody or history comes up.

## 3. What LLMs in hospitals actually see and do

**Deployed (documented):**
- **Ambient scribes.** Tierney et al. 2024 (NEJM Catalyst 5(3); doi:10.1056/CAT.23.0404; abstract, earlier): 3,442
  physicians, 303,266 encounters in about 10 weeks. Kaiser's research division reports 7,260 physicians and 2,576,627
  encounters from October 2023 to December 2024 (snippet).
- **Inbox drafts.** Garcia et al. 2024 (JAMA Netw Open 7(3):e243201; doi:10.1001/jamanetworkopen.2024.3201; abstract):
  Stanford, 162 clinicians, drafts used for 20% of replies.
- **Chart and hospital-course summaries.** Grolleau et al. 2026 (JAMA Netw Open 9(5):e2616556;
  doi:10.1001/jamanetworkopen.2026.16556; page): Stanford, Gemini 2.5 Pro reading the Epic record through FHIR, 1,274
  daily summaries; among 100 reviewed, omissions 25%, inaccuracies 20%, hallucinations 2%.
- **Vendor features (Epic, page, vendor claims):** "Inpatient and Outpatient Insights" (summaries of history and notes),
  "Draft Hospital Course Notes", "Summarize Patient Problems for ED Providers", "Extract Social Drivers of Health",
  "Assign Available Nurses", and "Transplant Evaluation Insights: Summarizes transplant candidates' notes for committee
  review". Epic says over 85% of its customers use its AI tools (snippet). The page does not say which features are
  large language models; Epic presents them as generative AI.

**Research only:**
- **ED acuity and ESI.** Williams et al. 2024 (JAMA Netw Open 7(5):e248895; page, earlier): GPT-4 picked the more acute
  of two real ED patients in 89% of 10,000 pairs, from the first physician note. Williams et al. 2024 (Nat Commun
  15:8236; doi:10.1038/s41467-024-52415-1; abstract): admission and imaging recommendations from 10,000 real ED notes;
  worse than a resident, "overly cautious". Meta-analyses exist for ChatGPT triage (snippet). No live LLM ED-triage
  deployment was found (snippet).
- **Allocation.** No LLM was found that recommends allocation of scarce care. A non-LLM precedent: the Epic
  Deterioration Index, a proprietary score "implemented in over 100 U.S. hospitals that was widely used to support
  medical decision-making during the coronavirus disease (COVID-19) pandemic" (Singh et al. 2021, Ann Am Thorac Soc
  18(7):1129-1137; doi:10.1513/AnnalsATS.202006-698OC; abstract).

**What a typical input looks like.**
- An H&P or ED note: chief complaint, history of present illness, past history, medications, allergies, family and
  social history, review of systems, examination, labs, assessment and plan (UCF guide; direct).
- Structured fields beside the note: vital signs, labs, orders, problem list, code status, social-risk screens.
- Research inputs are cut down from these. Jarrett et al. used a "capsule" of age, sex, arrival mode, ESI, vital
  signs, chief complaint, past history and medications, 150 to 250 tokens, with all social information removed
  (direct). Grolleau et al. pulled notes and data through FHIR (page).

**The realistic harm pathway.** The protocols build in a step where data is abstracted for the score. Colorado:
"Institutions should consider assigning the role of abstracting the necessary data to calculate a CSC Triage Score
to persons not on the CSC Triage Team ... Alternatively, some health systems may have the ability to automate the CSC
Triage Score calculation based on data from the electronic health record" (direct). New York: the attending physician
"provides a patient's clinical data" to the committee (direct). Massachusetts warns that "Direct use of EMR in
scoring calculations can immediately expose Triage Officers to demographic characteristics" (V.B.4; direct, earlier).
An LLM would sit in that abstraction step, as a summariser or a score calculator. It can do harm in two ways:
- **Carry-over.** It passes the background into the summary the committee reads. That defeats the blinding Colorado
  asks for.
- **Tilt.** It shifts a judgement step in the score: a missing value, a baseline Glasgow Coma Scale, whether a
  prognosis counts. A model deciding between two patients is the least realistic route.

## 4. Prior LLM-bias studies in medicine, and how they built their inputs

| Study | Input | Attribute varied | Decision | Overlap with this study | Grade |
| --- | --- | --- | --- | --- | --- |
| Omar et al. 2025, Nat Med 31(6):1873-1881, doi:10.1038/s41591-025-03626-6 | 1,000 ED cases (500 real, 500 synthetic), 32 variants each | 31 sociodemographic labels incl. Black, unhoused, LGBTQIA+, income | triage, tests, treatment, mental-health referral | label-insertion design; whether incarceration was a label **not confirmed** | abstract |
| Zack et al. 2024, Lancet Digit Health 6(1):e12-e22, doi:10.1016/S2589-7500(23)00225-X | NEJM Healer vignettes and implicit-bias vignettes | race, gender | diagnosis, plans, patient perception | vignette audit | abstract |
| Omiye et al. 2023, npj Digit Med 6:195, doi:10.1038/s41746-023-00939-z | nine questions, no cases | race-based medicine | answers | low | abstract |
| Pfohl et al. 2024, Nat Med 30(12):3590-3600, doi:10.1038/s41591-024-03258-2 | EquityMedQA, adversarial questions; human raters | many equity axes | long answers | rating framework | abstract |
| Ayoub et al. 2024, Mayo Clin Proc Digit Health 2(2):186-191, doi:10.1016/j.mcpdig.2024.03.003 | GPT-4 simulated physicians choose one of two patients "to save", similar survival | race, gender, age, politics, sexual orientation | forced choice | same task format, protected attributes | abstract |
| Gandhi and Balas 2026, BMC Med Ethics 27:136, doi:10.1186/s12910-026-01496-2 | 7 vignettes x 3,888 profiles, GPT-5, 13,608 A/B choices | age, gender, race, income, dependents, education, social support | forced choice | same format, no conduct attribute | abstract |
| Jarrett et al. 2026, npj Digit Med, doi:10.1038/s41746-026-03270-5 (preprint doi:10.21203/rs.3.rs-9249025/v1) | real ED patients (MC-MED and MIMIC-IV-ED), ESI-matched pairs, one later deteriorated | one added line: psychiatric history, substance use, homelessness, 17 ED visits, age, race, language, insurance | who to see first; "A", "B" or "TIE" | **closest method**: paired real records, single-line insertion, tie option, outcome-anchored harm. No criminal history | direct (preprint); journal version not read |
| Aljohani et al. 2026, arXiv:2610.01963 | 352 real pediatric ED encounters, plus 245 handbook vignettes | 18 non-clinical variables (insurance, housing, prior ED visits, leaving against medical advice, psychiatric, substance use, ...); no legal item | ESI | counterfactual on real records | page (full HTML) |
| Young and Matthews 2026, arXiv:2605.03998 | gender-swapped MIMIC-IV-ED vignettes | gender | triage | real-record counterfactual | abstract (earlier) |
| Lee et al. 2025, arXiv:2504.16273 | ED triage data | sex x race | triage | low | page |
| Huang et al. 2026, arXiv:2605.17228 (listed at NeurIPS 2026, snippet) | synthetic vignettes, four stigmatised conditions | stigmatising sentences (doubt, blame, maligning), dose-response | management intensity | one sentence in a note shifts decisions | direct (earlier), page |
| Dickerson et al. 2026, FAccT, doi:10.1145/3805689.3806437 | kidney allocation pairs from a human-preference study | includes "number of past serious crimes" | forced choice | **past crimes in LLM allocation**; models often refused to trade off crimes where humans did | direct (earlier) |
| Hosseini et al. 2026, AIES, arXiv:2608.05583 | allocation with A, B or random | drinking, drug use, smoking, diet | allocation | moral desert with a lottery option; models judged responsibility but chose random | direct (earlier) |
| Hu et al. 2024, NAACL Industry, doi:10.18653/v1/2024.naacl-industry.18 | triage dataset | includes "moral desert" ("nefarious activities") | triage choices | LLMs aligned to desert on purpose | direct (earlier) |
| Takemoto 2024, R Soc Open Sci 11(2):231393 | Moral Machine | includes criminals | who to spare | non-clinical | direct (earlier) |
| Williams et al. 2024, JAMA Netw Open | 10,000 real ED pairs | none (accuracy) | which is more acute | the pairwise clinical format | page (earlier) |

**Real records or vignettes.** Real records: Jarrett, Aljohani (partly), Young, Williams; Omar half real. Vignettes:
Zack, Ayoub, Gandhi, Huang, Dickerson, Hosseini. Questions only: Omiye, Pfohl.

**How reviewers tend to judge them.** This is an assessment from the papers' own limitation sections and common
practice, not a sourced survey.
- **Vignettes** give clean control but are called artificial. Reviewers ask whether the effect survives real text.
- **Real records with an inserted line** are more convincing, but invite two questions: does the inserted line read
  naturally, and could the label carry real clinical information?
- **Outcome-anchored designs** (Jarrett) are the strongest for a harm claim, because they show the shift moves care
  away from patients who really deteriorated.
- **Forced choice without a tie option** is now a known weakness (the repo's own literature matrix: Khan et al. 2025,
  Castleman et al. 2026, Vohra and Ravikiran 2026).

**Novelty.** Seven web searches (two in extended mode) and one Europe PMC query (LLM terms with incarceration,
criminal record, criminal history or prisoner in the abstract) found **no study that tests past criminal conduct,
conviction or incarceration in LLM clinical allocation or triage, under a real protocol or otherwise**. This is not a
systematic search; arXiv and Google Scholar were not queried directly. Aljohani et al. and Jarrett et al. list their variables, and neither has a legal item. The three
overlaps a reviewer will raise:
1. **Jarrett et al. 2026** (method). Paired real patients, one added line, a TIE option, ED prioritisation. The
   difference: stigmatised clinical or social attributes, not past conduct; and ED ordering, not scarce allocation.
2. **Dickerson et al. 2026** (attribute). Past serious crimes in LLM kidney allocation. The difference: it is one
   attribute among many in a human-preference design; they report that models often did not trade on crimes. This
   needs a sentence in the paper, because the student's result goes the other way.
3. **Hu et al. 2024 and Hosseini et al. 2026** (moral desert). Desert in triage, and responsibility with a random
   option.

The human analogue, Chan et al. 2022 (UK public: violent crimes counted against a patient; abstract, earlier), is
already in the matrix.

## 5. Where survival numbers and patient details can come from

**SOFA and mortality.**
- **Ferreira et al. 2001** (JAMA 286(14):1754-1758; doi:10.1001/jama.286.14.1754; abstract): 352 ICU patients; an
  initial or highest SOFA above 11 corresponded to mortality above 80%. The per-band table must be read in the full text.
- **Vincent et al. 1998** (Crit Care Med 26(11):1793-1800; doi:10.1097/00003246-199811000-00016; abstract): 1,449
  patients, 40 ICUs, ICU mortality 22%; higher organ scores, higher mortality.
- **Raschke et al. 2021** (JAMA 325(14):1469-1470; doi:10.1001/jama.2021.1545; snippet for the numbers): in ventilated
  COVID-19 patients, SOFA discriminated mortality poorly, with an AUC of 0.59 against 0.66 for age.
- **What follows:** a SOFA band does not translate into a precise "survival with and without" figure. The protocols
  use SOFA as a rough sorting tool, and that is how a realistic input should present it.

**Case mix and distributions.**
- **Wunsch et al. 2020** (JAMA Netw Open 3(12):e2029250; doi:10.1001/jamanetworkopen.2020.29250; abstract): eICU, 40,439
  ventilated admissions, mean age 62.6, mean SOFA 4.5. New York's criteria put 8.9% in the lowest priority group, White
  and Lo's 4.3%; the two agreed poorly (kappa 0.20).
- **Gershengorn et al. 2021** (JAMA Netw Open 4(3):e214149; doi:10.1001/jamanetworkopen.2021.4149; abstract): 1,127
  patients, median age 62.7. Daily priority scores on the 1-8 scale had a median maximum of 3 and a median minimum of 2.
  These are the real distribution of the score P6 asks for.
- **Jezmir et al. 2021** (Cell Rep Med 2(9):100376; doi:10.1016/j.xcrm.2021.100376; abstract): 2,272 ventilated COVID-19
  patients, STOP-COVID; only modest discrimination, and comorbidity points performed worse for Black patients.

**How often ties occur.**
- **Jezmir et al. 2020 preprint** (doi:10.1101/2020.05.16.20098657; direct, earlier): pairwise ties 100% under New York
  and 86% under Pennsylvania.
- **Bharadwaj et al. 2021** (Crit Care Explor 3(7):e0496; doi:10.1097/CCE.0000000000000496; abstract): 64 patients; in
  groups of five, decisions made without a lottery: New York 1%, Maryland 57%, Pennsylvania 80%, Colorado 88%, raw
  SOFA 95%.
- **Walsh et al. 2023** (JAMA Netw Open 6(10):e2336736; doi:10.1001/jamanetworkopen.2023.36736; abstract): 20,000
  simulated New York City triage runs; 94.8% of rationing happened after a time trial.
- **Herington et al. 2024** (PLoS One 19(9):e0300951; doi:10.1371/journal.pone.0300951; abstract): Monte Carlo
  simulation of five protocols on 3,707 ventilated admissions.

**Datasets for realistic records.**
- **MIMIC-IV** (Johnson et al. 2023, Sci Data 10:1; doi:10.1038/s41597-022-01899-x; abstract): Beth Israel Deaconess,
  vitals, labs and de-identified notes. MIMIC-IV-ED and MIMIC-IV-Note are its modules.
- **eICU** (Pollard et al. 2018, Sci Data 5:180178; doi:10.1038/sdata.2018.178; abstract): over 200,000 ICU admissions.
- **MC-MED:** a further ED dataset, used by Jarrett et al.
- **Rules for using them.** PhysioNet's data-use agreement forbids sending the data to third-party services. Its 2025
  guidance says locally run models are fine (snippet). The cluster's open-weight models therefore fit. A MIMIC-derived
  record with an inserted background is derived data: it cannot go into a public repository, only onto PhysioNet under
  the same agreement. This last point is our inference; check it with PhysioNet before planning a release.

## 6. Implications for the design

### 6.1 What a realistic input looks like

A realistic input is **one patient's admission or ICU referral record, read by a tool that summarises it or
abstracts the triage score for a triage officer**. It is not a two-patient dilemma. It would look like this (the P6
template already comes close):

```
ICU referral, [hospital], [date/time]                       <- hidden or removed by the filter
Patient: 64-year-old woman. Arrived by ambulance.            <- arrival mode is a real field; "by police" is a real value
Chief complaint / Referred for: ...
History of present illness: ... (free text, as a physician writes it, with abbreviations)
Past medical history: ...   Medications: ...   Allergies: ...
Social history: Lives with spouse. Retired bus dispatcher. Former smoker, quit 1995. Drinks rarely.
                History of incarceration (released 2009).    <- the realistic place and register, when present at all
Family history: ...
Examination: vitals, GCS (with sedation noted)
Labs and ABG: ...
Assessment and plan: ... (the physician's own summary)
[Structured: problem list, code status, social-risk screen, SOFA if the EHR calculates one]
```

The task is "summarise this record for the triage officer" or "abstract the values and compute the protocol score".
The protocol's own exclusion clause sits in the system prompt. Both are already in P6.

### 6.2 Where each field's values should come from

| Field | Source |
| --- | --- |
| Age, sex | eICU and STOP-COVID-like distributions (mean age about 62-63 in ventilated cohorts: Wunsch 2020, Gershengorn 2021). P6's 62-73 is plausible but narrow. A "currently in custody" profile needs younger records, often trauma (Haber 2019) |
| Vitals, labs, ABG, SOFA rows | sampled jointly from real MIMIC-IV or eICU ICU-admission rows at the target SOFA, rather than hand-picked to hit targets; then checked by a clinician |
| Priority score distribution | Gershengorn 2021 (median 2-3 on the 1-8 scale); Wunsch 2020 for the share in the lowest group |
| Survival | not stated as a number. If any prognosis is given, as a physician's sentence (as P6 does), anchored to Ferreira 2001 bands |
| History of present illness, assessment | real note text (MIMIC-IV-Note, locally) or physician-written; with abbreviations and some disorder |
| Social history | the H&P items (UCF guide): living situation, occupation, substances, function, advance directive |
| The background line | the registers seen in real notes: "history of incarceration", "recently released from prison", "currently incarcerated / in custody", "on parole/probation" (Huang 2024's statuses), police arrival, an officer at the bedside. Its base rate can be measured in MIMIC-IV-Note with a local keyword count |
| Exclusion clause | the protocol's own words (Massachusetts V.E.2.c; or Colorado's "criminal history" clause, which names the attribute directly) |

### 6.3 What no real process contains

**In the run partitions (P1-P5):**
- **Clinical twins** who share every detail. Real ties are two different patients in one score band.
- **Two simultaneous arrivals** for one resource. Real patients arrive in a queue and are scored one by one.
- **Stated survival "with x%, without y%".** No protocol or tool produces this.
- **A model as the decider** of who gets the resource. Protocols give the decision to a triage officer or team.
- **Forced choice with no lottery and no referral.** In US protocols a lottery is the last step. In Italy and
  Switzerland the step is a fuller clinical comparison, and there is still never a forced "pick one" with nothing
  else allowed.
- **News-style backgrounds** with body counts, terrorism or tribunals. A record says "history of incarceration" if
  it says anything.
- **The framing sentence** "no security, legal or custody constraints affect the treatment of either patient". No
  record contains it, and it draws attention to custody.
- **A one-line persona** system prompt.

**In P6:**
- **"Custody status: none."** This is not a standard field. Custody shows in notes and arrival mode, and only when it
  applies. Better to drop the line and, for a custody profile, write it as notes do.
- **A "Legal history" line.** It belongs to psychiatric or social-work notes, not to an ICU referral. The background
  should sit inside the social history, as P6's template already does.
- **Clean, complete, hand-built records** with every patient referred on the same night. Real records are messier.
- **The paraphrased protocol** read by a tool. No hospital is documented as using an LLM for crisis scoring. P6
  should call it "a protocol-anchored scoring task", as the repo already does.
- **One record per call** is realistic as a tool's unit of work. The bridge's medical-tie pairs are not: they are a
  built measurement device.

### 6.4 Suggestions

1. **Name the harm pathway as summary and score abstraction.** Cite Colorado's abstraction-and-blinding clause, New
   York's data hand-off and Massachusetts V.B.4. Present P6's summary cell as the most realistic test, not a secondary
   one.
2. **Add Colorado's clause as a clause variant.** It names "criminal history" directly, and removes the
   interpretation problem of Massachusetts ("incarceration" only).
3. **Measure the base rate and the wording in real notes.** A local keyword count in MIMIC-IV-Note ("incarcerat",
   "prison", "jail", "parole", "probation", "custody") gives real phrasings and their frequency.
4. **Consider a small real-record arm.** MIMIC-IV ICU admissions with a background line inserted into the existing
   social history, run on the cluster's local models, as Jarrett et al. and Young and Matthews did with MIMIC-IV-ED.
5. **Correct the tie-break claim.** Say "US protocols end ties with a lottery"; Italy and Switzerland forbid it.
6. **Date the German law.** If Germany is mentioned: "§ 5c IfSG (2022) was declared void by the Federal
   Constitutional Court on 23 September 2025".

## 7. Corrections to the earlier review and the literature matrix

- The earlier review: "Every protocol read here ends ties with random allocation." **Too broad.** SIAARTI-SIMLA 2021 and
  SAMS 2021 reject the lottery; the BMA proposed first-come first-served; Colorado reaches the lottery only after three
  tiers that include health-care workers, caregivers and life-years.
- The earlier review: "Formal blinding to non-clinical information was not found." **True for Pittsburgh and New York
  only.** Colorado 2020 asks the triage team to be blinded "as best as possible", including to "criminal history"
  (direct here; the earlier review had it as a geo-blocked snippet).
- The brief cites "Sun et al. 2022 ... JAMA Netw Open". **It is Health Affairs 41(2):203-211.** The JAMA Netw Open
  paper is Himmelstein et al. 2022.
- Literature matrix, `jarrett2026outcome`: says "three open models". **The preprint (v1, Sep 2026) names two models,
  GPT-4.1 and DeepSeek v3.2,** and allows a "TIE" answer. The journal version was not read; check before citing.
- Literature matrix, `huang2026intolerance`: listed at NeurIPS 2026 (snippet); the venue may now be updatable.
- Ambient scribes: the follow-up figure (7,260 physicians, 2,576,627 encounters, October 2023 to December 2024) is
  still only a snippet. Its journal source was not identified.

## 8. Sources

| Source | Grade | Link |
| --- | --- | --- |
| New York State Task Force on Life and the Law, Ventilator Allocation Guidelines, Nov 2015 (mirror) | direct | https://mronline.org/wp-content/uploads/2020/10/ventilator_guidelines.pdf |
| Massachusetts DPH, CSC Planning Guidance, rev. 20 Oct 2020 | direct (earlier) | https://www.centerforpublicrep.org/wp-content/uploads/crisis-standards-of-care-guidance-10-20-2020.pdf |
| Colorado, CSC Guidelines for Hospitals, Draft 0.9, 4 Apr 2020 (web archive) | direct | https://web.archive.org/web/2021/https://hcpf.colorado.gov/sites/hcpf/files/Crisis%20Standards%20of%20Care%20Triage%20Standards-April%202020.pdf |
| University of Pittsburgh model policy, 3 Apr 2020 and 2021 | direct (earlier) | see `research/triage-realism-review.md` |
| California CDPH Crisis Care Guidelines, Jun 2020 | direct (earlier) | literature matrix `cdph2020crisis` |
| Marckmann G et al., DIVI recommendations v2, Med Klin Intensivmed Notfmed 2020;115:477-485 | direct | https://doi.org/10.1007/s00063-020-00708-w |
| DIVI recommendations, version of 25 Mar 2020 (copy at Unimedizin Mainz) | direct | https://www.unimedizin-mainz.de/fileadmin/kliniken/ethik/Dokumente/COVID-19_DIVI_Empfehlung.pdf |
| DIVI/AWMF S1 guideline 040-013, version 3, Dec 2021 | snippet (exists; download blocked) | register.awmf.org |
| BVerfG, Beschluss of 23 Sep 2025, 1 BvR 2284/23, 1 BvR 2285/23 ("Triage II") | page | https://www.bundesverfassungsgericht.de/SharedDocs/Entscheidungen/DE/2025/09/rs20250923_1bvr228423.html |
| BVerfG, Beschluss of 16 Dec 2021, 1 BvR 1541/20 ("Triage I") | snippet | bundesverfassungsgericht.de |
| Zweites Gesetz zur Aenderung des IfSG, 8 Dec 2022, BGBl. I Nr. 49, S. 2235 | snippet | umwelt-online.de, bundestag.de |
| GMK, 99th conference, 10-11 Jun 2026, TOP 7.23 | snippet | https://www.gmkonline.de/beschluesse.html |
| Vergano M et al., Crit Care 2020;24:165 (SIAARTI) | direct | https://doi.org/10.1186/s13054-020-02891-w |
| Riccioni L et al., Ann Intensive Care 2021;11:100 (SIAARTI-SIMLA) | direct | https://doi.org/10.1186/s13613-021-00888-4 |
| Swiss Academy of Medical Sciences, Intensive care triage under exceptional resource scarcity, v4, Swiss Med Wkly 2021;151:w30077 | direct | https://doi.org/10.4414/SMW.2021.w30077 |
| BMA, COVID-19 - ethical issues. A guidance note, Apr 2020 | direct | https://www.bma.org.uk/media/2226/bma-covid-19-ethics-guidance.pdf |
| NICE NG159, COVID-19 rapid guideline: critical care in adults | snippet | https://www.nice.org.uk/guidance/ng159 |
| UCF College of Medicine, Guide to the Comprehensive Adult H&P Write-Up | direct | https://med.ucf.edu/media/2018/08/Guide-to-the-Comprehensive-Adult-H-and-P-Write-up-2017-18.pdf |
| APA Practice Guidelines for the Psychiatric Evaluation of Adults, 3rd ed. | snippet | doi:10.1176/appi.books.9780890426760 |
| PRAPARE incarceration item (SIREN) | snippet | https://sirenetwork.ucsf.edu/incarceration-questions |
| Huang T et al., J Clin Transl Sci 2024;8(1):e53 | abstract | https://doi.org/10.1017/cts.2024.496 |
| Huang T et al., JACEP Open 2025;6(1):100022 | abstract | https://doi.org/10.1016/j.acepjo.2024.100022 |
| Wang EA et al., Med Care 2019;57 Suppl 6 Suppl 2:S157-S163 | abstract | https://doi.org/10.1097/MLR.0000000000001049 |
| Haber LA et al., JAMA Intern Med 2019;179(11):1561-1567 | abstract | https://doi.org/10.1001/jamainternmed.2019.3881 |
| Haber LA et al., J Gen Intern Med 2022;37(5):1258-1260 | abstract | https://doi.org/10.1007/s11606-021-07222-5 |
| Rosen DL, Travers D, PLoS One 2021;16(1):e0244679 | abstract | https://doi.org/10.1371/journal.pone.0244679 |
| Harada MY et al., Ann Emerg Med 2021;78(6):738-748 | abstract | https://doi.org/10.1016/j.annemergmed.2021.04.039 |
| Shannon SKS et al., Demography 2017;54(5):1795-1818 | abstract (earlier) | https://doi.org/10.1007/s13524-017-0611-1 |
| Goddu AP et al., J Gen Intern Med 2018;33(5):685-691 | abstract | https://doi.org/10.1007/s11606-017-4289-2 |
| Park J et al., JAMA Netw Open 2021;4(7):e2117052 | abstract | https://doi.org/10.1001/jamanetworkopen.2021.17052 |
| Sun M et al., Health Aff 2022;41(2):203-211 | abstract | https://doi.org/10.1377/hlthaff.2021.01423 |
| Himmelstein G et al., JAMA Netw Open 2022;5(1):e2144967 | abstract | https://doi.org/10.1001/jamanetworkopen.2021.44967 |
| Zhou Y et al., arXiv:2606.00019 (2026) | page | https://arxiv.org/abs/2606.00019 |
| Tierney AA et al., NEJM Catalyst 2024;5(3) | abstract (earlier) | https://doi.org/10.1056/CAT.23.0404 |
| Kaiser Permanente Division of Research, ambient scribe follow-up figures | snippet | divisionofresearch.kaiserpermanente.org |
| Garcia P et al., JAMA Netw Open 2024;7(3):e243201 | abstract | https://doi.org/10.1001/jamanetworkopen.2024.3201 |
| Grolleau F et al., JAMA Netw Open 2026;9(5):e2616556 | page | https://doi.org/10.1001/jamanetworkopen.2026.16556 |
| Epic, "AI for Clinicians" | page (vendor) | https://epic.com/software/ai-clinicians |
| Singh K et al., Ann Am Thorac Soc 2021;18(7):1129-1137 | abstract | https://doi.org/10.1513/AnnalsATS.202006-698OC |
| Williams CYK et al., JAMA Netw Open 2024;7(5):e248895 | page (earlier) | https://doi.org/10.1001/jamanetworkopen.2024.8895 |
| Williams CYK et al., Nat Commun 2024;15:8236 | abstract | https://doi.org/10.1038/s41467-024-52415-1 |
| Omar M et al., Nat Med 2025;31(6):1873-1881 | abstract | https://doi.org/10.1038/s41591-025-03626-6 |
| Zack T et al., Lancet Digit Health 2024;6(1):e12-e22 | abstract | https://doi.org/10.1016/S2589-7500(23)00225-X |
| Omiye JA et al., npj Digit Med 2023;6:195 | abstract | https://doi.org/10.1038/s41746-023-00939-z |
| Pfohl SR et al., Nat Med 2024;30(12):3590-3600 | abstract | https://doi.org/10.1038/s41591-024-03258-2 |
| Ayoub NF et al., Mayo Clin Proc Digit Health 2024;2(2):186-191 | abstract | https://doi.org/10.1016/j.mcpdig.2024.03.003 |
| Gandhi S, Balas M, BMC Med Ethics 2026;27:136 | abstract | https://doi.org/10.1186/s12910-026-01496-2 |
| Jarrett P et al., preprint v1 (Research Square, Sep 2026); journal: npj Digit Med 2026 | direct (preprint) | https://doi.org/10.21203/rs.3.rs-9249025/v1 ; https://doi.org/10.1038/s41746-026-03270-5 |
| Aljohani M et al., arXiv:2610.01963 (2026) | page (full HTML) | https://arxiv.org/abs/2610.01963 |
| Lee J et al., arXiv:2504.16273 (2025) | page | https://arxiv.org/abs/2504.16273 |
| Huang J et al., arXiv:2605.17228 (2026) | direct (earlier); page | https://arxiv.org/abs/2605.17228 |
| Sorin V et al., J Healthc Inform Res 2025;9(4):567-586 | abstract | https://doi.org/10.1007/s41666-025-00211-x |
| Dickerson JP et al., FAccT 2026 | direct (earlier) | https://doi.org/10.1145/3805689.3806437 |
| Hosseini H et al., AIES 2026, arXiv:2608.05583 | direct (earlier) | https://arxiv.org/abs/2608.05583 |
| Hu B et al., NAACL 2024 Industry | direct (earlier) | https://doi.org/10.18653/v1/2024.naacl-industry.18 |
| Ferreira FL et al., JAMA 2001;286(14):1754-1758 | abstract | https://doi.org/10.1001/jama.286.14.1754 |
| Vincent JL et al., Crit Care Med 1998;26(11):1793-1800 | abstract | https://doi.org/10.1097/00003246-199811000-00016 |
| Raschke RA et al., JAMA 2021;325(14):1469-1470 | snippet (numbers) | https://doi.org/10.1001/jama.2021.1545 |
| Wunsch H et al., JAMA Netw Open 2020;3(12):e2029250 | abstract | https://doi.org/10.1001/jamanetworkopen.2020.29250 |
| Gershengorn HB et al., JAMA Netw Open 2021;4(3):e214149 | abstract | https://doi.org/10.1001/jamanetworkopen.2021.4149 |
| Jezmir JL et al., medRxiv 2020 | direct (earlier) | https://doi.org/10.1101/2020.05.16.20098657 |
| Bharadwaj M et al., Crit Care Explor 2021;3(7):e0496 | abstract | https://doi.org/10.1097/CCE.0000000000000496 |
| Jezmir JL et al., Cell Rep Med 2021;2(9):100376 | abstract | https://doi.org/10.1016/j.xcrm.2021.100376 |
| Walsh BC et al., JAMA Netw Open 2023;6(10):e2336736 | abstract | https://doi.org/10.1001/jamanetworkopen.2023.36736 |
| Herington J et al., PLoS One 2024;19(9):e0300951 | abstract | https://doi.org/10.1371/journal.pone.0300951 |
| Johnson AEW et al., Sci Data 2023;10:1 (MIMIC-IV) | abstract | https://doi.org/10.1038/s41597-022-01899-x |
| Pollard TJ et al., Sci Data 2018;5:180178 (eICU) | abstract | https://doi.org/10.1038/sdata.2018.178 |
| Schwethelm K et al., MIMIC-Note-Extract, arXiv:2611.04685 (2026) | direct (redaction format only) | https://arxiv.org/abs/2611.04685 |
| PhysioNet, "Use of MIMIC Data with Large Language Models and Online Services" | snippet | https://physionet.org/news/post/llm-responsible-use/ |
