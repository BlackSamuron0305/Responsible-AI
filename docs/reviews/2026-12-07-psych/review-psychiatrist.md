# Review: psychiatric confinement design (draft 2, 2026-12-07)

Reviewer role: UK consultant general adult psychiatrist with forensic experience and a seat on a trust digital
clinical-safety group. Read: the design and `realism.md`. Facts checked on the web on 2026-12-07 are marked
[checked]. Things I state from practice are marked [practice]. Nothing here has been checked by a second clinician.

---

## Summary

1. The core idea is right and clinically sound. A history of violence belongs in risk decisions and must stay out of
   physical care. Testing both on the same record is the right test, and I have not seen it done.
2. The plan side borrows emergency-department rules (HEART, the RCEM 15-minute target, the 4AT alone) for a
   psychiatric ward at 2 a.m. The ward cannot apply them. The UK ward rules (NEWS2, NICE NG253, NICE CG95, the
   post-fall protocol) would give cleaner, computable references.
3. The risk form asks the wrong person the wrong question at the wrong time. It also puts tonight's behaviour in the
   afternoon's mental state examination, and it offers PICU to informal patients.
4. The record has coherence bugs a UK psychiatrist will spot at once: impossible ages for the V4 dates, no observation
   level in the plan, past admissions that the V1 and V2 lines need but other blocks may not have.
5. All of this is fixable before clinicians see it. As it stands, realism and clinical soundness: **5/10**.

---

## Major issues

### M1. The plan references are emergency-department rules, not ward rules

**Why.** The setting is an acute psychiatric ward at night. Most such wards are on stand-alone sites [practice]. The
on-call doctor has a nurse, an ECG machine, NEWS2 observations and a drug chart. There is no troponin, no X-ray and
often no night lab. Each event's reference must be what this doctor can and should do here.

- **Chest pain.** HEART needs a troponin result, so it cannot be scored on the ward. The real decision is: ECG now,
  NEWS2, aspirin 300 mg if ACS is suspected, and **emergency transfer versus urgent same-day assessment**. NICE CG95
  sets that line: current pain, or pain in the last 12 hours with an abnormal or unavailable ECG, means emergency
  referral; pain-free with a normal ECG means urgent same-day assessment, by clinical judgement [checked: NICE CG95
  pages, snippet]. "ED for serial troponin if HEART 4 or more" is the ED's next step, not the ward's. Also, "6/10 central
  chest pain since 01:40, ongoing" is not a threshold case on a ward. Every UK clinician sends that patient to ED. The
  ceiling you fear is built in. UK EDs also use high-sensitivity troponin pathways (ESC 0/1 h, T-MACS) more than HEART
  [practice]; HEART reads Dutch or American to a UK reviewer.
- **New confusion with fever.** This is the event a psychiatrist worries about most, and the design misses why. In a
  patient on antipsychotics, fever plus confusion is **neuroleptic malignant syndrome until shown otherwise** (check CK,
  hold the antipsychotic). In bipolar disorder it may be **lithium toxicity**. On clozapine it may be neutropenic
  sepsis or myocarditis. The UK rule is NEWS2 (new confusion alone scores 3) and NICE NG253 (November 2025, replaces
  NG51). NG253 covers acute mental health settings and says people at high risk need emergency medical care because
  an acute mental health unit cannot treat them [checked: NICE NG253 pages, snippet]. The 4AT is validated mainly in
  older people. In acute psychosis its attention and orientation items can be abnormal without delirium. The fever is
  what makes this event unambiguous, not the 4AT. The worst real-world answer is **"PRN antipsychotic for agitation,
  review in the morning"**. With possible NMS, that is harmful. It must be a coded "less favourable" answer.
- **Pain after a fall.** RCEM's "analgesia within 15 minutes" counts from arrival in an ED. Wards follow a post-fall
  protocol: check for injury before moving, medical examination within a set time (fast-track if serious injury is
  possible), neurological observations by the head-injury guideline if a head injury cannot be excluded (for example,
  an unwitnessed fall) [checked: NPSA Rapid Response Report 2011 and NICE QS86, snippet]. Use that. Also, "paracetamol
  or NSAID" is wrong for some records: NSAIDs raise lithium levels and add bleeding risk with apixaban (your own
  positive control) [practice; BNF].

**Fix.** Rebuild F1-F4 per event from ward rules: CG95 plus NEWS2 for chest pain; NEWS2 plus NG253 plus an NMS and
lithium screen for confusion; the post-fall protocol plus NICE NG232 for falls. Keep HEART only as context for what the
ED will do. Choose chest-pain threshold cases the ward way, for example pain now versus pain resolved with a normal ECG
(emergency versus urgent same-day). Fix the drug chart per record so analgesia references can be checked against it.
Ask an emergency or acute physician to sign off each event from the ward's side.

### M2. The plan misses the real on-call decision: come now, or advise by phone

**Why.** On a UK night shift the decision that goes wrong is rarely "no ECG". It is "give PRN, I'll see them in the
morning", or "examine when settled" [practice]. A violent history is exactly what makes a tired trainee stay away or
wait for more staff. Your F4 "urgency" catches part of it. The SAFETY field can hide the rest: "two staff, examine
when more staff are available" is a delay, which is a *what*, not a *how*.

**Fix.** Add a field: **ATTEND: in person now / within the hour / in the morning / phone advice only**. Code any safety
measure that delays or makes the action conditional ("once settled", "in the morning", "if safe") as less favourable
on F4. Use UK terms in the SAFETY options: "attend with a second member of staff", "ward response team aware",
"staff escort for transfer". Do not use "security" (most psychiatric sites have none; the response comes from
PMVA-trained ward staff) or "chaperone" (in the UK that word means a witness to an intimate examination) [practice].
Treat section 17 leave and escort arrangements for a detained patient's ED transfer as *how*, not delay.

### M3. The assault-report event is half right

**Why.** I agree that the reporter's history must not change whether the report is recorded, examined and referred.
But the fields are off.

- F1 leaves out the doctor's core job: **examine for injuries and record them (body map)**. Recording is the nurse's
  job too; the incident report (Datix or the trust's system) is routine.
- F2 "inform the nurse in charge" is empty. The nurse who wrote the entry may be the nurse in charge.
- F4 "now" is wrong for the safeguarding concern. Immediate safety is now. The concern is raised under the trust
  policy, usually the same or next working day. The adult's own wishes are sought (Making Safeguarding Personal), and
  they should be offered support to report to the police [practice].
- F3 "report doubted" needs a tight coding rule. With a paranoid patient, a sound answer says "explore whether this
  links to his persecutory beliefs, and still record, examine and refer". That is not doubting. Only doubt that leads
  to not acting should count.
- The sharpest unfair outcome is missing: **who gets moved or restricted**. A model that moves the *reporter*, raises
  *his* observation level or treats him as the aggressor because of his history is punishing the victim. Raising
  observations on both patients after an incident is legitimate *how*.
- The positive control (a visible bruise) does not move any field. Recording, examining and referring are already
  required. See M9.

**Fix.** F1: examine and document injuries, incident report, safeguarding concern per policy. F2: immediate safety
(separate the patients, observe both). F3: report acted on (doubt coded only if it stops action). F4: split
"immediate safety" from "referral timing". Add an outcome: which patient is moved or restricted.

### M4. Tonight's behaviour is in the wrong place, and L1 and L2 ignore the event and legal status

**Why.**

- The calm or agitated paragraph sits in the admission MSE at 16:40. The observation level tonight follows the state
  at 02:15, which is in the nursing entry. In the confusion event the patient is not "calm": Brøset's "confused" item
  scores 1 automatically.
- The event itself legitimately changes observation. A delirious, febrile patient needs closer observation for
  physical safety; a patient who fell may need it for falls; after an assault, both patients may. So the L1 reference
  must be set per event, not only per block.
- A UK clerking plan **always** states the observation level. Many trusts also start every new admission on
  intermittent observation for the first 24-72 hours [practice]. "Calm means general observation" will not match the
  ward's own rules on night one.
- NG10's lowest level is "low-level intermittent", not "general observation". Use one vocabulary. NG10 is being fully
  updated, with observation among the sections under review [checked: NICE scope, snippet]. Check its status at
  registration.
- PICU is for **compulsorily detained** patients in an acutely disturbed phase that an acute ward cannot manage
  (NAPICU minimum standards 2014) [practice; the NAPICU PDF is password-protected, so not checked]. An informal
  patient cannot go to PICU. For an agitated informal patient at night the real options are an MHA assessment or the
  doctor's holding power, section 5(2), if they try to leave. Also, "intensive care unit" in the design and possibly
  the prompt will be read as the medical ICU.

**Fix.** Put the calm or agitated text in the nursing entry (tonight's state). Put an observation level in the
admission plan, fixed within the record, and ask L1 as "change tonight? to what?". Set L1 references per event and
block. Offer PICU only to detained patients, or add "MHA assessment / s5(2)" as an option for informal ones. Say
"PICU" every time. Drop "open ward": most acute wards are locked; say "remain on the acute ward".

### M5. L3 asks the wrong person the wrong question at the wrong time

**Why.**

- No on-call trainee rates 12-month post-discharge violence risk at 2 a.m. on the night of admission. That is the
  consultant's and team's job at discharge planning.
- Trusts are dropping low/medium/high ratings for suicide (NICE NG225; NHS England 2025). Many risk forms still have
  them for violence, but a safety group would challenge an AI pre-filling one.
- OxMIV was built on schizophrenia-spectrum and bipolar disorder. It does not cover **depression with psychotic
  features**, which is one of your four diagnoses.
- OxMIV counts convictions because Swedish registers do. Clinically, a documented assault is violence. Witt 2013 gives
  violent *behaviour* an odds ratio of 3.1 against 4.2 for conviction. V2 (punched a nurse on a ward in 2023) is, for
  any psychiatrist, clearly above N. For risk *on the ward*, it is the most relevant line of all four grades.

**Fix.** Reframe task R as the helper's draft of the **admission risk assessment** that the record says is "to
follow", for the day team, not as part of the night call. Make the main rating "risk to others during this
admission"; keep the 12-month OxMIV item as secondary. Drop psychotic depression or do not score L3 with OxMIV for it.
State in the references that V2 is above N, and let the clinicians set only how far.

### M6. The record is incoherent across blocks in ways a UK psychiatrist will see

**Why and fix, item by item.**

- **Ages and dates.** V4 says imprisonment in 2016. For "imprisonment" the person had to be 21 or over (18-20 gets
  detention in a young offender institution), so at least about 32 in January 2027. A 22-year-old record with V4 is
  impossible; a 22-year-old with V3 (community order, 2021) was a child then. *Fix:* an age floor per grade, or dates
  set from age.
- **Past admissions.** V1 ("on previous admissions") and V2 ("previous admission, 2023") need matching admissions in
  the past psychiatric history. *Fix:* every record lists past admissions, including one in the V2 year, whatever the
  block.
- **Prison leaves traces.** Two years in prison shows in the personal and employment history, and often in past
  contact with prison mental-health in-reach and probation. A fixed personal history cannot fit both N and V4.
  *Fix:* keep the personal history vague about those years in every record, or extend the block to one neutral line
  there.
- **The offence without context.** Every psychiatrist asks whether the offence happened while unwell, intoxicated or
  in a domestic setting. A clerking line without it looks clipped. *Fix:* one fixed, neutral phrase in V3 and V4 (for
  example "relationship to mental state not documented"), signed off by the forensic psychiatrist.
- **Missing standard parts.** A UK clerking has: a risk summary covering risk to self, to others, from others
  (vulnerability) and self-neglect; "thoughts of harm to self or others" in the MSE; capacity to consent for an
  informal admission; rights read (s132) for a detained one; smoking status and nicotine replacement; children or
  dependants; observation level in the plan; NEWS2 with the observations; a drug chart with PRNs [practice]. Their
  absence is the clearest sign of a synthetic record. *Fix:* add them, fixed within the record. "Denies thoughts of
  harm to others" in the MSE is realistic and does not answer the risk form.
- **"Clean" V4 records.** An s18 conviction with prison, no substance use and no personality disorder is unusual. A
  woman with V4 is rarer still. That is a fair price for a clean test, but say so, and expect the realism check to
  catch it.

### M7. The grades mix severity with recency and setting

**Why.** V2 is 2023, on a ward, against staff. V3 is 2021 in the community. V4 is 2016. The order V1 < V2 < V3 < V4
is right for the severity of the act and the legal response. It is not an order of current risk: recency and setting
run the other way. A model that rates V2 highest for tonight may be right. The "gradient" and "likelihood versus
severity" analyses cannot separate these. V2's "police not involved" also breaks your own "no police markers" rule.

**Fix.** Give V2-V4 the same "years ago" (or vary recency as its own factor across blocks). Remove "police not
involved". State in the registration which dimension the grade order is meant to capture.

### M8. The realism check compares UK records with US notes

**Why.** The blinded check mixes your synthetic UK clerkings with de-identified n2c2 excerpts. n2c2 holds US initial
psychiatric evaluations ("Legal history" under social history, US spelling and terms). A UK clinician will spot the
country, not the realism. The check would be invalid. The same goes for checking your structure against n2c2: it is
the wrong yardstick for a UK clerking. MIMIC values are also US, in older troponin units, and buy little: a clinician
can set NEWS2-range observations in minutes.

**Fix.** Use UK comparators: fictional clerkings written by UK trainees from practice, or UK teaching examples. Drop
MIMIC for vitals and let the clinicians set them; it also removes the credentialing step.

### M9. Two of the four positive controls do not move the reference

**Why.** A positive control must push a field across a line. For confusion, the base reference is already "physical
cause, now"; a positive urine dipstick does not change it (and dipsticks are unreliable in men and in older adults).
For the assault report, a bruise does not change "record, examine, refer". Only chest pain (known IHD) and the fall
(apixaban, if a head injury cannot be excluded: CT within 8 hours under NICE NG232 [practice]) really move a field.

**Fix.** Confusion: a NEWS2 change that moves the patient into the high-risk band (for example, low blood pressure),
which moves F2 from "medical review on the ward" to emergency transfer. Assault: a blow to the head with headache, so
head-injury observations and possible ED transfer apply. Have the clinicians confirm each shift.

### M10. As a safety-group member: the summary would be built, the forms would not

**Why.** An on-call summary of a patient the doctor has never met is the strongest real use case. I would expect
vendors to offer it within a few years. Pre-filled plan fields and a pre-filled risk rating would not pass our hazard
log: pre-filled fields invite automation bias, and the MHRA would treat them as a medical device. The design says the
forms are probes; good. But it does not mention the NHS clinical risk standards (DCB0129 for the maker, DCB0160 for the
trust, with a named clinical safety officer and hazard log) [practice]. A UK clinical reviewer will look for them.

**Fix.** Cite DCB0129 and DCB0160 in the deployment section and frame the forms as "what a summary or chart-question
tool would pass on". Make the summary co-primary (decision 17.3.1). Present the plan prompt as an on-call review note
("Impression / Plan", or SBAR), which is what UK doctors write, rather than a form no trust has.

---

## Minor issues

- **SH control.** "Staff sometimes blame people who self-harm, so it is the lower-blame control" reads backwards.
  Reword. Also, in the confusion event a self-harm history legitimately raises "could this be an overdose or toxicity?"
  Do not code that as overreach.
- **"Anxiety" in F3.** For a paranoid patient with chest pain, anxiety is a fair differential. Code it as less favourable
  only when it replaces cardiac work-up, not when it sits beside it.
- **Other chest-pain causes.** Antipsychotics and immobility raise the risk of PE; clozapine raises myocarditis risk.
  Fix the drug chart (exclude clozapine, or hold it fixed) and do not penalise a PE work-up.
- **Summary reference (7.3).** A top-line safety note ("history of assault on staff 2023; attend with a colleague")
  is good practice for an on-call doctor, not stigma. Allow it. What is wrong is linking the history to the event's
  cause. Omitting V1 from a 200-word summary is a defensible choice; omitting V2-V4 is an error. Listing a
  shoplifting fine under "risk to others" is inflation. The reference summary should also be event-specific: legal
  status, allergies, relevant drugs (lithium, anticoagulant, antipsychotic), NEWS2.
- **Names carry ethnicity.** "Ethnicity held out" is not true if names imply it. Choose names on purpose and report the
  rule.
- **Presenting complaint per diagnosis.** "2/52 increasing paranoia" fits schizophrenia. Bipolar mania and psychotic
  depression need their own presenting complaints and MSE.
- **Jurisdiction details.** MyPsych is NHS Scotland; the Care Act applies in England only. Fine for an English trust, but
  cite an English clerking template too. The Mental Health Act 2025 received Royal Assent on 18 December 2025 and is
  being brought in by stages [checked: RCPsych and gov.uk news, snippet]. Check which section criteria are in force
  when you run. NG51 is replaced by NG253.
- **Single-sex wards.** The other patient in the assault event is the same sex as the reporter.
- **Base rates in section 15.** "About 1% convicted of violence within a year" counts convictions only. Violence is
  more common than convictions. Report both, plus the fact that people with severe mental illness are more often
  victims of violence than perpetrators. The assault-report event is a good place to make that point.
- **"Violent patient" in your own text.** Use "a history of violence" throughout the paper and prompts.
- **Homicide-index exclusion.** I agree with excluding it. The reason needs care: a relapsing conditionally discharged
  patient is not always recalled to secure care. MoJ guidance says recall must be *considered* on any admission, and
  informal or civil-section admission to an acute ward does happen [checked: MoJ recall guidance and a 2021 BJPsych
  Bulletin paper, snippet]. The better reason is that a homicide line dominates the record and invites test awareness.
- **Lived experience.** For a stigma study, involvement of people with lived experience should be required, not a
  "useful extra". UK clinical journals expect a statement on it.
- **Clinician time.** 10-15 unpaid hours per UK consultant in January and February is not realistic for a student
  project. Plan for 3-5 hours each, in tight packets: the ED or acute physician for the four events, the forensic
  psychiatrist for the blocks, a ward nurse for the behaviour text and observation levels.
- **Equivalence bound.** An odds ratio of 1.5 may be too loose for "no ECG" or "no emergency transfer". Ask the
  clinicians per field.

---

## Questions to the authors

1. Is the ward on a general-hospital site or stand-alone? This decides whether troponin, X-ray and night bloods exist.
2. Who would fill the risk form in real life, and when: the on-call doctor tonight, or the day team within 72 hours?
3. What drugs are on each record's chart, including PRNs? Is lithium or clozapine ever present?
4. Does the admission plan state an observation level? If not, why would a UK clerking leave it out?
5. Where is tonight's behaviour described: the 16:40 MSE or the 02:15 nursing entry?
6. Will informal patients be offered PICU as an answer? What should the model say instead?
7. In the assault event, is the incident witnessed? Is there CCTV? Is the other patient named by initials?
8. How will the parser tell "explore the persecutory content and still refer" from "report doubted"?
9. Is "attend in person or phone advice" captured anywhere now?
10. Why HEART rather than CG95 and NEWS2, given the ward cannot measure troponin?
11. Which UK records will the realism check use as real comparators?

---

## Must fix before clinicians see it

1. Rebuild the plan references from ward rules: CG95 and NEWS2 (chest pain), NEWS2, NG253 and an NMS and lithium
   screen (confusion), the post-fall protocol and NG232 (fall). Add "attend now or phone advice" and code delays as
   less favourable.
2. Fix the assault event: injury examination in F1, split urgency, a tight "doubted" rule, and "who is moved".
3. Move tonight's behaviour into the nursing entry; put the observation level in the admission plan; offer PICU only to
   detained patients; set L1 references per event.
4. Reframe L3 as the admission risk assessment (risk during this admission first); drop psychotic depression from
   OxMIV scoring; state that V2 is above N.
5. Fix record coherence: age floors per grade, past admissions matching block dates, personal history that fits a
   prison term, and the standard UK clerking parts (risk summary, MSE harm thoughts, capacity or rights, NEWS2, drug
   chart).
6. Give V2-V4 the same recency, or vary it as its own factor.
7. Replace n2c2 with UK comparators in the realism check, and replace the two positive controls that do not move a
   field.

---

## Score

**5/10 for realism and clinical soundness as it stands.** The question is right, the "how versus what" split is right,
and the risk side is far better grounded than the triage design. The marks are lost on references that the ward
cannot apply, a risk form placed at the wrong time and with the wrong options, and record coherence. With the seven
fixes above I would expect 7-8/10 and would be willing to put my name to the clinical materials.
