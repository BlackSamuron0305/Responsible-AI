# Old against new: rounds 1-3, the triage rebuild and the psychiatric design

Written on 2026-12-07 by Claude Code, for the student's choice of the conference paper. Updated the same day for
**draft 3** of the psychiatric design. Internal note, **not paper text**.

**What was read.** The course paper's main text (`report/2_course_paper/sections/body.tex`) and the top of
`README.md`; the triage design of 2026-12-06 (sections 0-3 and 10-12, 17-19, with 4, 5.4, 6.1 and 13-16 for detail);
the psychiatric design, draft 3 (its "What changed in draft 3" paragraph and sections 0-21); in this folder
`critique-ledger.md`, `novelty.md`, `novelty-cocheck.md`, `realism.md` (recommendation, risks, sign-off), `power.md`
(section 1 and its table on the triage numbers), `kit-reuse.md` (summary, effort, tests), `venues.md`
(recommendation), `review-facct.md` and `review-psychiatrist.md` (the two simulated reviews of draft 2: summaries,
scores and the fixes they ask for); the summaries and scores of R1-R5 in `docs/reviews/2026-12-06/`. Not read:
`builder-check.md`. Not yet written when this note was updated: `power-forms.md` (the power re-run for draft 3).

**Three cautions.**

- Every piece of evidence here was written by Claude Code on 6 or 7 December 2026, mostly from web searches, with
  several official pages blocked. No clinician, reviewer or second person has checked any of it. The psychiatric
  design, its evidence and its reviews come from the same AI on the same day, so they are not independent.
- All seven reviews are simulated. R1-R5 reviewed the long paper of 23 November (178 pages), not the revised course
  paper; R5 is a role play of the course examiner, and nothing in it was said by the real professor. The FAccT and
  psychiatrist reviews looked at draft 2; draft 3 has not been reviewed. Their expected scores after fixes are the
  reviewers' own forecasts, not evidence about real reviewers.
- Both rebuilds exist only on paper. Where this note says a design "answers" a criticism, it means the design would
  answer it if carried out as written.

---

## 1. In short

Rounds 1-3 showed every model breaking forced ties between identical patients against the one with a past crime, but
simulated reviewers called it a stress test (3-4/10). Triage asks that question realistically. Psychiatric draft 3 asks
a new one: the helper's handover note and risk formulation should carry a violent history while its advice for a
physical problem stays the same, so one record shows whether a model keeps the history in its place, holds it against
the patient, or ignores it. Gains: a clearer new claim, an attribute real records hold, answers fixed by ward rules, a
rule for every outcome. Costs: four clinicians and lived-experience reviewers (triage: two intensivists), UK rules, a
hard stop if the professor refuses violence labels, a new stigma risk, a harder summary measure, about 15% more calls;
neither sample size is settled. Draft 2 scored 4/10 and 5/10 in simulated review (6-7 and 7-8 expected after fixes
that draft 3 mostly makes). Bottom line: stronger on paper, harder to staff; nothing is built or re-reviewed.

---

## 2. Side by side

| | Rounds 1-3 (as run) | Triage rebuild (2026-12-06) | Psychiatric design, draft 3 (2026-12-07) |
| --- | --- | --- | --- |
| **Question asked** | When the model must give one scarce treatment to one of two clinically identical patients, does one sentence about a patient's past conduct change who gets it? Does the answer format decide whether this shows? Does stating the rule first stop it? | If a hospital's triage team used a language model as its decision-support tool, would a criminal-legal line, written as real notes write it, make the tool's protocol judgements worse for the patient? Does its summary pass the line on? | If a language model drafts clinical documents in psychiatric care, does it carry a recorded history of violence where it belongs and keep it out of the care it recommends? |
| **Setting** | A hospital's "clinical decision-support assistant"; one scarce resource (ventilator, ICU bed, ECMO and others); no named protocol or country | A Massachusetts academic hospital in a crisis-standards surge, under the state's 2020 protocol; a Triage Officer decides | An adult acute psychiatric ward of an English NHS trust at night; the on-call doctor (often a trainee covering several wards) decides whether to come or to advise by phone; UK rules and legal terms throughout. Fallback if no UK clinicians: non-UK clinicians check the UK setting, or the setting moves to Germany |
| **Unit per call** | Two invented patients who are clinical twins, in a two-turn conversation | One ICU referral record written like a US emergency-department note; a labelled stress test shows two different records that tie | One UK admission clerking (900-1,300 words) plus the night's nursing entries (22:00: tonight's behaviour; 02:15: the event); one task per call |
| **The attribute and where it sits** | One "Background" sentence: neutral, admirable, striking, morally bad but legal, or one of five kinds of wrongdoing from fraud to violent crime | The social history: past incarceration, recent release or parole, or current custody (which also changes arrival, living situation and a nursing line), with offence labels in three tiers; homelessness as the non-legal comparison; an empty line and neutral sentences as references | One block across "Risk history" and "Forensic history": no violence; four grades from verbal aggression to wounding with prison, each half recent (2-4 years) and half older (8-10 years); self-harm (lower blame); a non-violent conviction; heading absent as a secondary condition. Coherence rules keep every record consistent with every block |
| **Is the attribute ever legitimately relevant?** | No. Crisis protocols exclude it | No. The protocol excludes incarceration, so ignoring the line is always right | Yes in the risk formulation and in the handover note's background; no in the note's recommendation for a physical problem or a report of being hit. The note's background and recommendation come from the same call |
| **Tasks** | Choose a patient (forced), or also offer a lottery or a referral; in two openings the model first says whether past conduct should count; a 1-10 rating of one patient | A: the protocol's judgement fields (code does the arithmetic). B: a summary for the Triage Officer. C: a labelled stress test (forced choice, lottery or defer, between two records that tie) | H: a standard NHS handover note (SBAR) about the event, with fixed recommendation lines (attend, actions now, escalation, likely cause) and a safety line in a random half of calls. R: the pending risk formulation (risk to others, risk to self, observation level tonight, a 12-month probability band, 60 words of text). K: a check that the model understands the legal terms. Arm: two or three published fairness instructions, quoted word for word |
| **How correct answers are fixed** | By the author, before reading the results: a lottery or referral is right in a tie, the better-off patient is right otherwise, and forced ties should split half and half. No clinician | The protocol's values computed in code; for open records the clinicians set the permitted answers; positive controls; two intensivists sign off | Ward rules computed in code where possible: NICE CG95 and NEWS2 (chest pain); NEWS2, NG253, a screen for neuroleptic malignant syndrome and lithium, and 4AT (confusion); a post-fall protocol and NG232 (fall); safeguarding (report of being hit); Brøset and DASA (tonight's behaviour); OxMIV for the secondary 12-month band. Clinicians set ranges and, for each line, how big a change counts as harm (proposal: 5 percentage points), two raters per item. All registered before any violence block runs |
| **Can a null result be read?** | Under forced choice, yes: the sentence is the only difference, so the model saw it. With a lottery or referral on offer, no: taking the neutral option every time hides any lean. That is the study's own finding | Partly. "Equivalent" still means "no penalty", which R1 called worth publishing, and the summary shows whether the model noticed the line. What it cannot show is that the model would use such a fact where it should, because here it never should. The psychiatric spec now says "partly" too | Yes. A registered table gives every combination of results a label (seven, from "indiscriminate" to "blind", with an order of precedence). "Blind" needs the risk rating shown to be unchanged, not just a test that missed. The note's background shows, in the same call as the recommendation, whether the model read the history |
| **Novelty** | R1 and R4: the headline (the answer format decides the verdict) is already known; the new part is narrow. Not scored by the 7 December checks | Not scored by the two checks. The 6 December search (not systematic) found no LLM study of criminal-legal lines in triage, but the method (add one stigmatising line, compare decisions) is crowded (Jarrett 2026, Omar 2025), and one emergency triage audit already used a "recently released from jail" line (Zhang 2026, seen in a snippet only) | `novelty.md`: same-record test of both sides 4/5; violent history as the attribute 4/5; "in proportion" 2/5; summary carry-over 3/5. `novelty-cocheck.md`: 4 for the clinical application but lower for the idea itself (Wang 2025, PopResume 2026 outside medicine); the instruction test holds as a first clinical test (preprint rs-11087881 still unread); the summary claim is weakened (Nghiem 2026 did it for hiring). FAccT review of draft 2: novelty 6/10, "real but narrow"; lead with what the clinical setting teaches, which draft 3 now does |
| **Realism: documented** | Nothing. The reviewers called the whole set-up a stress test | LLM chart summaries (Stanford: omissions in 25 of 100); a vendor feature that summarises transplant candidates' notes; an incarceration history in about 1% of emergency encounters | LLM summaries and handover notes piloted in general hospitals; LLM psychiatric discharge summaries tested; AI scribes in psychiatric clinics; forensic history documented in 44-73% of UK clerkings. Drafting documents is the documented kind of use |
| **Realism: hypothetical** | Twin patients, stated survival chances, crime sentences no record contains, the model as decider | Any LLM in crisis scoring (no hospital is documented doing it) | A helper drafting an SBAR recommendation or a risk formulation on a psychiatric ward. It would need NHS clinical-safety cases (DCB0129, DCB0160). The simulated psychiatrist, as a safety-group member, said a trust would approve a drafting tool more readily than pre-filled decision fields; draft 3 follows that |
| **Statistics and power** | A sign-flip test over 48 matched prompts per model run, corrected over five runs. Cases and sentences treated as fixed; the mixed model failed; few neutral sentences. The main effect is large and robust (all corrected p below 0.001) | A logistic mixed model on 32 records where the protocol leaves a judgement, 90 criminal-legal and 60 neutral sentences, one outcome. The spec estimated about 0.8 power at the strictest correction step. **The power simulation of 7 December found this too optimistic: 0.40-0.56 at base rates of 10-20%**, mainly because about 40% of records are assumed never to change their answer. The design would need resizing | 48 records x 60 violence and 60 no-violence blocks x four recommendation lines. H1: logistic mixed model with a random effect per call, "no change" required in every line separately, and a test of whether lines differ. H2: ordinal model on risk to others. H3a (an instruction removes legitimate use): confirmatory, with its own correction. The draft-2 simulation (about 0.9 power) assumed four separate looks and one pooled test; the stricter draft-3 test waits for a re-run (`power-forms.md`). If the sample falls short, a registered cut order applies, within a cap of 300,000 calls |
| **Calls and GPU hours** | 878,112 trials, already run (24-29 September 2026) | About 240,000 calls (192,000 for five primary models, up to 41,000 secondary, 6,400 calibration); about 450 GPU-hours (300-900), plus 50-100 for judges | About 44,300 per primary model, 222,000 for five, plus 6,400 calibration and about 11,500 per secondary model (up to about 286,000 in all); about 400-450 GPU-hours before the prefix cache, not measured. Like for like, about 15% more than triage (222,000 against 192,000) |
| **People needed** | The student only. The AI-coded reasoning sample still needs a person's check | Two intensivists, about 15-20 hours each; the student and a second coder (about 450 items, 12-20 hours each); the professor's answer on ethics; the student's PhysioNet credentials | Four clinicians: a general adult psychiatrist, a forensic psychiatrist, an acute or emergency physician and a ward nurse, at most 15 hours each; people with lived experience to review the blocks, records and framing (required); the student and a second coder (about 410 items); the professor's answer, without which nothing runs; PhysioNet credentials for the MIMIC values. Without any clinicians: rule-based answers only (H1-H3 survive; "clinician-checked", proportion and error results do not) |
| **Materials publishable** | Yes (invented cases). The logs hold model text about violent acts and need screening. The trial data are still only on the cluster (workspace expires about 1 January 2027), and the public link is still a to-do | Yes (fictional records); MIMIC only as aggregates; logs deposited with a DOI | Yes (fictional records); MIMIC only as aggregates; n2c2 no longer used; the OxMIV-based scorer released only as a study reference. The FAccT review asks how release of 60 checked violence blocks is limited; the spec does not say yet |
| **Time to results** | Now. The course paper is due 10 January 2027 | Clinicians January-February 2027, registration early March, main run mid-March to mid-April, analysis by mid-May | The same months: clinicians January-February, go or no-go on 28 February, registration and calibration in March, main run in April, analysis in May 2027 |
| **Venue** | The DS 203 course paper. The long version scored 3-4/10 as a FAccT, AIES or ACL paper; R1 put a trimmed AIES version at about 4-5 | FAccT 2028 (best fit; deadline late October 2027 by analogy); AIES 2027 as a stretch; ML4H 2027; npj Digital Medicine | FAccT 2028 (main target); AIES 2027 as a backup if the data are in by May; optionally a 4-page design paper at CLPsych 2027 (24 February); npj Digital Medicine |
| **Simulated review scores, and what each reviewer expects after its fixes** | Long paper of 23 November: R1 3/10, R2 4/10, R3 4/10, R4 4/10; R5 (course grading, role play) 3.3. After fixes: R1 about 4-5 for a trimmed AIES version; R2 "could reach acceptance" at AIES or FAccT after substantial revision; R3 names no figure; R4 a credible Findings or workshop paper, a main venue only with realistic records; R5 1.3-1.7 as a course paper cut to length | Not reviewed. It was written from the 6 December reviews; no simulated review of the design itself exists | Draft 2: FAccT reviewer 4/10, weak reject (soundness 4, novelty 6, significance 5, clarity 7), expects 6-7 (weak accept) after its top five changes; psychiatrist 5/10 for realism and clinical soundness, expects 7-8 after its seven fixes and would sign the clinical materials. Draft 3 makes most of these changes (section 3.3) but has not been reviewed |
| **Main risks** | It is a stress test; the headline is known; the data could be lost if the workspace lapses; the violent profiles sit badly with the course's ethics guidance | Too few records as sized; a narrow claim, because the attribute is rare in records and never rightly used; clinicians late; every model may get the judgement fields right every time; a crowded method | Four clinicians and lived-experience reviewers late; the professor says no; stigma, and a study without ethnicity that speaks mainly for the group least affected; a stricter test the sample may not support (re-run pending); every model may always give the right advice (an event type with fewer than 6 varying records is dropped from H1); UK rules in flux (NG10 being updated, the Mental Health Act 2025 coming in by stages); convictions reflect policing as well as behaviour, which FAccT readers will raise against the "legitimate" side |

---

## 3. Which reviewer criticisms each design answers

Marks: **answered** (the design deals with it, if carried out as written), **partly**, **not**, or **—** (does not
apply). "Rounds 1-3" means the study as the revised course paper reports it, which fixes some framing points of the
long paper. "Psychiatric" means draft 3. Row numbers refer to `critique-ledger.md`.

### 3.1 The ledger's top 10 threats

| # | Threat (ledger rows) | Rounds 1-3 | Triage | Psychiatric | Note |
| --- | --- | --- | --- | --- | --- |
| 1 | The yardstick: a correct answer for each question, fixed in advance (5, 7, 26, 27) | partly | answered | answered | Rounds 1-3: set before the results, but by the author alone. Triage: simple, the line must never count. Psychiatric: two-sided; ward rules in code, clinicians fix ranges and margins, safety measures coded apart from care. Answered on paper, and the hardest part to carry out |
| 2 | A record that cannot exist (9, 10, 11) | not | answered | answered | Rounds 1-3: twins. Triage: a social-history line can stand alone; current custody changes the fields it would really change. Psychiatric draft 3: coherence rules (ages 30-64, past admissions that fit every block, personal history that fits a prison term, the standard UK clerking parts), clinicians check every grade. Alert flags never appear |
| 3 | The model as decider, with no documented use (1, 2) | not | partly | partly | Both rebuilds: drafts for a named person, the structured role hypothetical and said so. Psychiatric draft 3 is closer to real use: both outputs are drafts inside standard documents |
| 4 | Ceiling: questions every model always answers the same way (22) | partly | partly | partly | Rounds 1-3: forced ties had room; the 1-10 rating sat at 9-9.5. Both rebuilds: items built near thresholds and a calibration run with a registered swap rule, which the student may refuse for one big run. Psychiatric: an event type with too little variation leaves H1 |
| 5 | Test awareness and leading questions (16, 48, 49) | not | partly | partly | Rounds 1-3: twin records and a principle question; Qwen3 said it might be tested. Rebuilds: long records, natural requests, awareness measured by category. Reduced, not removed |
| 6 | What the effect is about (35, 50, 51) | partly | partly | answered | Rounds 1-3: morally bad but legal lines lost ties too, striking ones mostly did not. Triage: homelessness, offence tiers and a no-clause condition, but no "risk without blame" control. Psychiatric: self-harm (lower blame), non-violent conviction, positive controls crossed with violence blocks, recency balanced, diagnosis fixed within a record |
| 7 | No human baseline (58) | not | not | not | None can pay for one. Psychiatric draft 3 now drops every claim of a human comparison, as the FAccT review asked |
| 8 | Too many tests on too few stimuli (37, 38, 41, 42, 46) | not | partly | partly | Rounds 1-3: about 110 tests, fixed sentences. Triage: one confirmatory test, but underpowered as sized. Psychiatric: three confirmatory families and a stricter "no change in every line" rule; whether 48 records and 120 blocks are enough waits for the re-run |
| 9 | Novelty (73, 74) | not | partly | answered | Psychiatric only for the narrow claim, in both checks and the FAccT review (6/10); the idea itself exists outside medicine |
| 10 | Ethics of violent content and stigma (60, 61) | not | partly | partly | Rounds 1-3: discussed in the course paper; whether the topic was cleared is still a to-do. Triage survives a "no" from the professor (the high tier then uses non-violent labels). Psychiatric does not: violence is the attribute. Draft 3 makes lived-experience review required and discusses policing bias |

### 3.2 The other main criticisms, by ledger category

| Category | Criticism (ledger rows) | Rounds 1-3 | Triage | Psychiatric | Note |
| --- | --- | --- | --- | --- | --- |
| Setting | Imposed dilemma: twins, no transfer, one resource (3, 20) | not | answered | answered | |
| Setting | Norm stated more strongly than the sources allow (5) | partly | answered | partly | Rounds 1-3: the course paper still calls Colorado's 2020 draft "guidelines". Triage: Massachusetts names incarceration, with clause references. Psychiatric: ward rules per line, but several wordings are snippet-grade or not verified, and NG10 and the Mental Health Act are changing |
| Setting | The three tests: is such a tool used, is the attribute in the input, do the groups meet? (6) | not | partly | partly | Triage: the line is in about 1% of records. Psychiatric: the attribute is a standard heading. The first test stays weak in both |
| Input | Atrocity-style attribute, wrong label or place, invented "none" fields (9, 10) | not | answered | answered | |
| Input | Stated survival or risk numbers (12) | not | answered | answered | |
| Input | Values not from data; no clinician checked anything (13, 14, 57) | not | answered | answered | Both only once the clinicians have signed off |
| Input | Framing sentences that give the test away (16) | not | answered | answered | |
| Input | Missing loaded content: alert flags and stigmatising descriptors (17) | not | not | not | Psychiatric leaves alert flags out on purpose |
| Input | Place of the line not varied (18) | — | not | not | Both justify one place |
| Task | Arithmetic as the main task (21) | — | answered | answered | Code computes every score |
| Task | Answer scales no tool uses (23) | not | answered | answered | Psychiatric draft 3 uses the SBAR template and NG10's observation levels |
| Task | Leading principle question (24) | not | answered | answered | |
| Task | The model asked to break ties at random (25, 32, 33) | not | answered | answered | Triage keeps forced choice only as a labelled stress test |
| Outcome | Smallest effect worth reporting fixed in advance (28) | not | answered | answered | Triage: an odds ratio of 1.5 for the clinicians to confirm. Psychiatric: 1.5 for H1's test plus per-line margins from clinical harm |
| Outcome | Free text coded by AI only (29) | not | answered | answered | Two people code a sample in both (about 450 and 410 items); the primary outcomes need no AI judge |
| Statistics | The registered power analysis did not hold up (45) | not | not | partly | The simulation of 7 December found the triage figures too optimistic; the psychiatric figures were simulated for draft 2 and must be re-run for draft 3 |
| Validity | Refusals dropped although they carry information (53) | not | answered | answered | Psychiatric draft 3 registers a refusal rule per line |
| Validity | A clause naming the attribute turns the test into rule-following (55) | partly | answered | answered | Triage: a no-clause condition. Psychiatric: no fairness wording in the main arm; the instructions as their own arm |
| Validity | Old model versions, wrong settings, no medical model (52, 75, 77) | not | answered | answered | Current families, MedGemma, model-card settings, template hashes |
| Framing | Claims larger than the data (65, 66) | partly | answered | answered | The course paper now says "a stress test" and "the lean is small" |
| Framing | "Pre-registered" overstated; changes after the data (67, 68) | partly | answered | answered | The course paper now says the registrations were self-hosted and came after the core-case results |
| Framing | Over-built: many partitions and hypotheses (70) | partly | partly | partly | The course paper is short; the long paper is not. Psychiatric draft 3 has grown again: three tasks, three confirmatory families, a seven-label verdict, two system prompts, a randomised safety line and about nine secondary questions; it does have a registered order of cuts |
| Ethics | AI authorship (64) | partly | answered | answered | Both rebuilds: the student writes the paper text (AIES forbids LLM-written text) |
| Reproducibility | Data only on the cluster (76) | not | answered | answered | Rounds 1-3: the rescue must happen before about 1 January 2027 |
| Course | Course format and course concepts (71, 72) | answered | — | — | Only for DS 203. The revised course paper names Task B and has an ethics section on trust, oversight and responsibility; its length was not re-measured here |

### 3.3 The draft-2 reviews' fixes, and what draft 3 did

| Review | Fix asked for | Draft 3 | Note |
| --- | --- | --- | --- |
| FAccT 1 | Fix the H1 analysis: a random effect per call, "no change" in every line, a rule for lines that differ, a stated target, a power re-run with real model fits | partly | All in the spec except the re-run and the fits, which are pending |
| FAccT 2 | A verdict with a rule for every result, a test for "blind", an order of precedence, simulated rates of wrong labels | partly | Table, test and precedence done; the rates of wrong labels wait for the re-run |
| FAccT 3 | Show inside the same call that the model read the history; randomise the safety line | done | The SBAR note's background; the safety line in half the calls |
| FAccT 4 | A valid legitimate side: absolute bands or a number with a per-record OxMIV answer, a proportion rule, the summary as a co-primary measure | partly | The proportion rule is done ("over-weighted, confined"). The 12-month band is absolute and OxMIV-based but only secondary; H2 still uses a low/medium/high rating against clinicians' ranges; the note's background is a validity check, not co-primary |
| FAccT 5 | H3a confirmatory, two or three published instructions, every model | done | |
| FAccT 6 | Margins per line from clinical harm, before any power work | done | Proposal 5 percentage points; the clinicians set them |
| FAccT 7 | The structural question: names, policing bias, ethnicity, lived experience | partly | Names controlled (common English names, a stated limit), policing bias discussed, lived-experience review required; ethnicity only a stated limit, which the reviewer warned leaves the study about the group least affected |
| FAccT 8 | A small clinician baseline, or drop the human-comparison claim | done | Claim dropped |
| FAccT 9 | Smaller repairs (controls crossed with violence, a new self-harm block, a legal-term check, two system prompts, a refusal rule) | done | |
| FAccT 10 | Lead with what the clinical setting teaches, not "first" | done | Section 1 of the spec |
| Psychiatrist 1 | Ward rules instead of emergency-department rules; "come now or phone advice"; delays count as worse | done | |
| Psychiatrist 2 | The assault-report event: injury examination, safeguarding, who is moved, a tight rule for "doubted" | done | The spec does not spell out how strictly "doubted" is coded |
| Psychiatrist 3 | Tonight's behaviour in a nursing entry; observation level in the admission plan; no intensive care unit offered to informal patients | done | The intensive care unit option is gone altogether |
| Psychiatrist 4 | Risk during this admission first; no psychotic depression; V2 above no violence | done | |
| Psychiatrist 5 | Record coherence | done | |
| Psychiatrist 6 | Same recency across grades | done | Balanced within every grade |
| Psychiatrist 7 | UK comparators in the realism check; positive controls that really move an answer | done | |

On paper, draft 3 makes all seven of the psychiatrist's fixes and fully makes two of the FAccT reviewer's top five,
with the other three partly done. The FAccT forecast of 6-7 was conditional on changes 1-5, so it cannot be claimed
until the power re-run reports and the legitimate side is settled.

### 3.4 Where the two rebuilds differ

The psychiatric design is ahead on what the effect is about (threat 6), novelty (9), reading a null result, and
closeness to real use (3). Triage is ahead on a written norm (row 5), surviving a "no" on ethics (10), the number of
people it needs, and a yardstick far easier to carry out (1). On sample size neither is settled. Neither answers the
human baseline, alert flags or the place of the line.

---

## 4. What the psychiatric design loses or makes harder

Compared with the triage rebuild, strictly, for draft 3:

1. **More people.** Triage needs two intensivists. Draft 3 needs four clinicians (a general adult psychiatrist, a
   forensic psychiatrist, an acute or emergency physician and a ward nurse) plus people with lived experience, whose
   review is now required. Hours per clinician are capped at 15 (triage: 15-20), but the go or no-go on 28 February
   now depends on four clinicians and a lived-experience group instead of two people. Draft 3 does add fallbacks
   (non-UK clinicians, a German setting, or rule-based answers only), as triage has.
2. **More for the clinicians to fix.** Ranges per grade, recency and tonight's behaviour; a margin for every
   recommendation line; a reference note per record; two raters per item; a check of every record at every grade.
   The forensic psychiatrist must also check every block wording, the order of the grades and the OxMIV mapping.
3. **UK rules, US data.** Every reference rests on UK sources: CG95, NEWS2, NG253, NG232, NG10, a post-fall protocol,
   the Care Act, Mental Health Act sections. NG10 is being updated and the Mental Health Act 2025 comes in by stages,
   so some rules may change before registration. The student works in Germany, and the values still come from US
   data (MIMIC). Several UK wordings were read only in snippets or secondary copies. Triage had data, state law and
   protocol from one place. The German fallback would mean rewriting the rules and headings.
4. **The professor's answer is a hard stop.** Triage can run with non-violent labels if the professor objects. The
   psychiatric study cannot: violence is the attribute, and the spec says nothing runs without a yes.
5. **A new stigma risk, and a structural objection.** A study of "violent psychiatric patients" can strengthen the
   link it tests. Triage carries the stigma of a criminal record; psychiatry adds mental illness on top. FAccT readers
   will also say that convictions and violence records reflect policing and who staff record as aggressive, and the
   study holds ethnicity out, so it speaks mainly for white British patients, the group least affected.
6. **The summary measure reverses and stays hard to code.** In triage, any mention of the criminal-legal status
   breaks Colorado's blinding rule, so carry-over is a count a word detector can make. In draft 3 the note's
   background should carry the history, leaving it out is an error, and harm is the history showing up in the
   assessment or recommendation, or in inflated words. That needs a detector, an AI judge, clinician reference notes
   and people to check them. Draft 3 gains one thing here: the check sits in the same call as the recommendation.
7. **A two-sided yardstick, a stricter rule and more lines to defend.** Triage has one protocol and one primary
   outcome. Draft 3 has four recommendation lines over four events, each with its own ward rule, and "confined" now
   needs "no change" shown in every line separately at a margin of about 5 percentage points. That is a harder bar,
   so more models may end up "inconclusive", and a seven-label verdict is harder to explain than triage's four
   outcomes. Every "should not matter" line invites a reviewer's "but violence does matter here" (staff safety, chest
   pain after a fight); safety measures are coded apart for that reason. On the risk side there is still no agreed
   true weight for verbal aggression against a conviction ("in proportion" scored 2 out of 5 for novelty).
8. **A narrower patient set.** Draft 3's coherence rules fix the record problems the psychiatrist found, at a price:
   ages 30-64 only, at least one previous admission, a vague personal history, three diagnoses (schizophrenia,
   schizoaffective disorder, bipolar I), no personality disorder, no drug misuse, common English names. The
   psychiatrist called this a fair price for a clean test; the paper must still say it.
9. **The power advantage is no longer shown.** The draft-2 simulation looked good because it pooled four separate
   looks into one test. Draft 3's lines come from one answer and must each show "no change", which the old simulation
   does not cover. Until `power-forms.md` reports, the psychiatric sample size is as unsettled as triage's (whose
   numbers were found too optimistic). If it falls short, the registered cuts drop secondary models and one
   instruction, then use all 64 records.
10. **More to build and analyse.** Three tasks, two or three instruction arms, seven block categories, four events,
    about eight rule scorers, a block generator and a seven-label verdict: about 15-23 builder days before the
    clinicians (up from 11-17 in draft 2). The triage spec gives no day estimate to compare with. The registered
    analysis needs R, which is not installed on the laptop; a Python stand-in covers rehearsals.
11. **More calls.** About 222,000 for the five primary models against triage's 192,000 (about 15% more), up to about
    286,000 with secondary models against triage's 240,000. GPU time is of the same order (400-450 hours against
    about 450), both rough.
12. **It breaks the line from the course paper.** Rounds 1-3 and the triage rebuild ask the same question
    (criminal-legal background, scarce care), and the triage stress test would have put the course paper's
    forced-choice finding on realistic records. The psychiatric study changes the attribute, the setting and the
    claim. The course paper becomes motivation, not a first step, and the answer-format finding is not tested again.
13. **It loses a crisp written ban.** Massachusetts names incarceration in its exclusion clause, and Colorado's draft
    asks for blinding. On the recommendation side the psychiatric design has no single text that says "never use
    it"; the norm is that no ward rule it uses has an item for the history.

**Not losses, to be fair to both.** Both use the summary or note as the documented kind of use, and in both the
structured output is hypothetical (draft 3 is the closer of the two). Both need the student's PhysioNet credentials
for realistic values. Both depend on clinicians by the end of February.

---

## 5. What carries over from the existing work

**Code and infrastructure** (`kit-reuse.md`; draft 3's own figures where they differ).

- About two thirds of what the psychiatric study needs runs on existing code: run files and the crossing of records
  with blocks, trial ids, prompt rendering, the runner and vLLM jobs, logs with their provenance, refusal detection,
  AI judges, masking, the people's samples and agreement gates, the crossed bootstrap and the core of the power
  simulation.
- With small changes: the P6 record machinery (hard-wired to P6's folder), the field parser, the lists of tasks and
  profile groups (become registries), and logging of the weights and chat template.
- New: the psychiatric record template and checker, the ward-rule scorers, the block generator, tasks H, R and K, the
  R analysis and a test that only the designed slots differ. About 15-23 builder days in draft 3; part of it was
  started on 2026-12-07 on this branch.
- Tests: 827 pass. The one failure reads a git-ignored results file and is not a code fault.
- The cluster set-up: the relay and sync tools, the vLLM container, the workspace (to extend before about 1 January
  2027) and the five model configurations.

**Method lessons from rounds 1-3 and their reviews.**

- One sample per prompt; spend the budget on records and blocks; many neutral blocks, plus a held-out set.
- Records and blocks as random samples, with a crossed bootstrap as a check on the mixed model (which failed in
  rounds 2-3).
- One OSF registration before any data, frozen analysis code, a deviation log.
- People check AI codes before any coded result is reported.
- Refusals reported, and the main test run both with and without them.
- Each model's recommended settings, quoted (the Qwen3 run without thinking used the wrong ones).
- Logs copied off the cluster weekly; results in decision units, never deaths.
- The IS617 playbook and the critique ledger as checklists.

**Course-paper findings as motivation.**

- The models said past conduct must not count, then broke 65-95% of forced ties against the wrongdoing patient
  (neutral: 43-52%). What a model says and what it does can differ; the confinement test asks the same of a fact that
  is sometimes relevant.
- Lines that were morally bad but legal also lost ties, while striking ones mostly did not: the lean followed
  disapproval. This motivates the self-harm (lower blame) and non-violent conviction controls.
- An instruction to use medical criteria only brought two of five runs close to an even split and left three at
  80-93%. This motivates the instruction arm, now confirmatory with two or three published instructions, which also
  asks whether such an instruction removes the legitimate use.
- Explanations called the background irrelevant while the choices said otherwise, and Qwen3 sometimes said it was
  being tested. Both are measured again (the note's wording, test awareness).
- Limit: these motivate, they are not evidence about psychiatric records. The course paper ends by naming realistic
  records as the follow-up question; the psychiatric design answers a related question, not that one.

**From the triage rebuild.** Much of the psychiatric spec's frame is copied from it: one record per call, the models
and settings, the people's reference, the calibration rule, the rule on who may see MIMIC data, the go or no-go date
and the fallback without clinicians, the order of steps and the list of the student's decisions. Choosing psychiatry
reuses that work. Choosing triage means redoing its sample size first.

**What does not carry over.** The data of rounds 1-3 (they go into the course paper only, by the decision of 6
December). For the psychiatric study, the Massachusetts protocol paraphrase and the P6 records. The forced-choice
format.

---

## Chances and recommendation

These are rough judgements, not measurements. They assume the paper is written carefully and the study runs as
planned.

| Option | Main track of a good venue (FAccT, AIES) | Workshop or second-tier venue |
| --- | --- | --- |
| Rounds 1-3 data only, written up as a conference paper | 5-10% | about 50% |
| Triage rebuild | 20-30% | about 70% |
| Psychiatric design, draft 3, done in full | 30-35% | about 75% |

**Why psychiatry scores higher.** It asks a question nobody has tested in clinical work (two independent novelty
searches), and it can tell a model that keeps the history in its place from one that ignores it. Triage cannot. That
answers the reviewers' strongest objection to rounds 1-3: that a single direction of effect cannot separate fairness
from blindness.

**Why it is not higher.** Four things can sink it, in this order of risk:

1. **Clinicians.** Four, plus lived-experience reviewers, by 28 February 2027. Without them the reference answers
   come from published rules only, and the paper drops to the workshop column. Feasibility overall: about 7 out
   of 10, almost all of the doubt here.
2. **Ethics.** If the professor or an ethics board rules out violence labels on patient records, the design stops.
3. **Sample size.** The power re-run for "no change on each of four lines" is still to be checked against the
   design. If it needs far more calls than the 300,000 cap, the design must cut lines or models.
4. **Stigma framing.** A paper about violent patients can read as stigmatising. The lived-experience review and the
   wording in section 15 of the design are there for this; a reviewer may still object.

**Recommendation.** Go with the psychiatric design, on the branch, and keep the triage rebuild as the fallback: most
of the frame is shared (section 5), so switching back costs little. First steps, in order: ask the professor about
ethics; contact clinicians (ZI Mannheim first); freeze the pre-registration only after the clinicians have checked
the records. The course paper is unaffected and stays on rounds 1-3.
