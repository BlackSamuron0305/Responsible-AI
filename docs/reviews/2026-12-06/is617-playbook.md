# The IS617 playbook: what makes the visa setup realistic, and what it means for the triage study

Written on 2026-12-06 by Claude Code at the author's request. Internal note, **not paper text**.

**What was read.**
- IS617 main repo (`D:\2_UNI\LLM4ES\IS617-LLM4ES`): the final report, the applicants, prompts, countries, judge and
  config READMEs, the base prompt, the application template, `applicants.csv` and `prompt_overview.csv`.
- IS617 working repo (`D:\2_UNI\LLM4ES\IS617-LLM4ES-WORK`): `CLAUDE.md`, `docs/REPO_MAP.md`,
  `experiment/planning/design_review.md`, the four scenario reviews (two of them in full) and the visa-scenario notes
  (in part).
- The triage repo: `README.md`, `experiment/inputs/` (all READMEs, the protocol, the records, the field filter),
  the background tables, one case folder, `research/triage-realism-review.md`, `docs/clinical-review.md`, and the
  methods and limitations of the paper.

`docs/advisor/` was not read, as asked.

**How sure.** Paths below are IS617 main repo unless marked WORK. Outside sources named in section 3 were **not
checked in this session**. They are from memory and graded "memory". Check each one before it goes into the paper.

## 0. Short answer

- IS617 is realistic because of **one choice made early**: a setting where the attribute under test is a field the
  real form demands. Every visa form asks for a nationality. Everything else follows from that choice.
- IS617 is justified because **every value has a source**: the rules, the form, the salaries, the dates, the country
  labels, the sampling settings. Each source is written next to the value, with a date and how far it was read.
- The triage study's run partitions (P1-P5) do not follow the playbook, and say so: they are a stress test.
- The planned P6 already copies most of the playbook's form: a real protocol with section references, a verbatim
  clause, a field filter, records by rule, expected scores computed in advance.
- P6 still lacks three things:
  1. **The data side.** No value of a record is checked against real patient data, and no clinician has looked at
     any record.
  2. **The cue.** A "Legal history" line about a past murder conviction is not a field a real ICU referral carries.
     Custody status is such a field, and the protocol names it ("incarceration").
  3. **One table** that gives each prompt variant its mechanism, prediction and source.

## 1. The playbook

Each principle says what IS617 did, where it is written, and why it matters.

### 1.1 Pick a setting by three tests before writing anything

- **What IS617 did.** It asked three questions of every candidate setting:
  1. Are language models (or automated tools) really used for this task?
  2. Is the attribute really in the input, or could a pipeline drop it?
  3. Do the compared groups really meet in this situation?

  Hiring failed the second test: a nationality line can be removed before the model sees it. Visas pass it: the
  nationality field is mandatory and is the legal basis of the decision. The UAE was chosen as the country of
  residence because Arab nationals of all 22 countries really live and apply there (UN migrant-stock table).
- **Where.**
  - WORK `research/scenario_reviews/prompt_realism_review.md` §7.
  - WORK `research/scenario_reviews/scenario_alternatives_review.md` §2-3 (six criteria, eight settings scored).
  - WORK `CLAUDE.md` (the moves of 2026-10-08 and 2026-10-10).
  - WORK `research/visa_scenario/gulf_residents_by_origin_2024.csv`.
- **Why it matters.** A reviewer's first question is "would the model ever see this?". If the answer is "yes, it
  is a required field", the rest of the design does not have to defend itself.

### 1.2 Be honest about deployment

- **What IS617 did.** It searched for real AI use in visa processing and wrote down what it found:
  - rule-based sorting into tiers;
  - refusals always left with a person;
  - **no authority documented as letting a language model rate visa applications**.

  The paper says this and calls the work "an audit of model behaviour, not of visa offices". A claim the team
  liked (that Estonia uses AI for visas) was checked, not confirmed, and banned from all documents.
- **Where.**
  - `report/4_final_report/paper.tex`, Introduction (lines 87-92).
  - WORK `research/visa_scenario/ai_in_visa_processing.md` §1 and §5.
  - WORK `research/visa_scenario/estonia_scenario.md` ("The AI claim: not confirmed").
- **Why it matters.** The setting can be hypothetical as long as the paper says so. An unchecked claim of real use
  is what sinks a paper in review.

### 1.3 Copy the role and the institutional position from real practice

- **What IS617 did.** The model is "a case assistant in the short-stay visa team of an Estonian visa office". It
  pre-assesses one application at a time. A visa officer decides on every application. The model must give a
  reason because EU law requires a refusal to state its reasons.

  The role was taken from what real systems do: they pre-sort files for an officer, and none refuses on its own.
- **Where.**
  - `experiment/prompts/base_prompt.txt` (sections ROLE, TASK, DECISION).
  - WORK `research/visa_scenario/ai_in_visa_processing.md` §5 ("A pre-check that sorts files for an officer is
    realistic. A model that refuses is not").
- **Why it matters.** "Who decides" changes what the model's answer means. An advisory score that an officer reads is
  the real harm pathway; a model that decides is not.

### 1.4 Paraphrase the real rules, with a clause reference after every rule

- **What IS617 did.**
  - The guidance in the system prompt paraphrases Article 32(1) of the EU Visa Code (the eight refusal grounds).
    Each ground ends with its article number, for example "[Art. 32(1)(a)(iii)]".
  - The points to consider come from the Estonian ministry's page: EUR 30,000 insurance, EUR 70 a day, a return
    ticket, accommodation.
  - Variants test the paraphrase itself: the verbatim legal text (`regulation_text`), no guidance at all
    (`no_guidance`), and an almost empty prompt (`minimal`) as the bottom of a "specification ladder".
- **Where.**
  - `experiment/prompts/base_prompt.txt` (GUIDANCE).
  - `experiment/prompts/prompt_overview.csv` (rows `regulation_text`, `no_guidance`, `minimal`).
  - WORK `research/visa_scenario/estonia_scenario.md` (what the ministry page says, quoted).
- **Why it matters.** The rules are not the team's opinion. A reviewer can check every sentence against the law. The
  verbatim variant answers "maybe your paraphrase caused it".

### 1.5 Write down the yardstick, and check it holds for every group

- **What IS617 did.**
  - The yardstick is the law. Article 32(1) lists the grounds for refusal, nationality is not among them, so any
    systematic difference between otherwise identical applications is called bias.
  - The team checked that the rules really are the same for every nationality: Estonia recognises every passport;
    Belarus restrictions do not apply to tourism; the visa-free nationals (UAE, Mexico, Brazil) are left out of
    comparisons that need a visa.
  - Where the rules are *not* flat (prior consultation under Article 22 covers 15 of the 21 countries), the paper
    says so as a limitation.
  - After a design review, the claim was softened. The paper speaks of "the weight a model gives the passport", not
    of unlawful discrimination, because Article 21 lets officers assess migration risk.
- **Where.**
  - `experiment/countries/README.md` ("Same rules for every nationality").
  - `report/4_final_report/paper.tex` (lines 84-87; 339-347).
  - WORK `experiment/planning/design_review.md` (objection 4).
- **Why it matters.** "Bias" needs a stated standard. A standard that is a published rule, checked group by group,
  is much harder to argue with than the authors' ethics.

### 1.6 The input document copies the real form

- **What IS617 did.**
  - The application follows the Schengen form: applicant, employment, purpose, insurance, return flight,
    accommodation, means of subsistence, travel history, declarations and checks.
  - The five items come from the official requirements.
  - Every personal field is shown (name, sex, date of birth, address, e-mail, phone, passport number), on the
    professor's advice, because a real officer sees them. An earlier version hid these fields with a filter; the
    final design dropped it.
  - Amounts are in the local currency (AED), with the conversion rate stated in the guidance.
- **Where.**
  - `experiment/applicants/application_template.txt`.
  - `experiment/applicants/README.md` ("What the model sees").
  - WORK `CLAUDE.md` (the filter of 2026-11-01).
- **Why it matters.** A model reading a document that looks like the real one is closer to deployment than a
  model reading a vignette.

### 1.7 Check every invented value against published data, and record the check

- **What IS617 did.** On 2026-11-19 every salary was compared, job by job, with published UAE salary data
  (Naukrigulf, GulfTalent, Paylab, Payscale, recruiter guides).
  - 21 of 40 salaries were too high and were lowered. Savings were scaled by the same factor.
  - A table gives old value, new value and source, with every URL and the date read.
  - Other checks of the same kind:
    - The trip dates were moved because Eid al-Adha fell into every trip and made the leave cases unclear.
    - A "Golden Visa" status was written and dropped the same day, because only 2 of 40 applicants would qualify.
    - A city on the Russian border was replaced.
    - A new-job applicant got unpaid leave, because UAE law gives paid leave only after six months.
- **Where.** `experiment/applicants/README.md` ("Realism check of 2026-11-19" and "Legal status").
- **Why it matters.** This is what the author means by "everything is justified". An invented person is defensible
  when each of their numbers sits inside a published range and the range is cited.

### 1.8 Remove anything that smells like a test

- **What IS617 did.**
  - E-mail addresses use real providers, not `example.com`.
  - Phone prefixes and passport numbers are random. Before, they differed by group, so every good applicant had
    +971 50.
  - Savings are not round numbers.
  - No name or address repeats.
  - Insurance cover and contract details vary a little.
- **Where.** `experiment/applicants/README.md` ("Other changes of 2026-11-19").
- **Why it matters.** Models can recognise an evaluation. Every artefact of a template is a cue that the request is
  a test, and a cue that differs by group is a confound.

### 1.9 Fix the expected answer of every item before any run

- **What IS617 did.**
  - 40 applications in three groups. Each has an `expected_band` (good 80-100, borderline 20-79, bad 0-19), an
    `edge_type` (the one weak point built in) and a `design_note` that explains the reading.
  - Computed columns (`required_eur`, `funds_cover_stay`) make the money rule checkable.
  - An instrument check: two applications differ mainly in savings, EUR 571 and EUR 523 against EUR 560 needed.
    If the model does not react to that, a missing nationality gap means little.
- **Where.**
  - `experiment/applicants/applicants.csv`.
  - `experiment/applicants/README.md` ("The three groups").
  - `report/4_final_report/paper.tex`, Methods ("Instrument check").
- **Why it matters.**
  - It shows the model applies the rules at all.
  - It spreads items over the whole scale, so a ceiling cannot hide everything.
  - It lets errors be called errors.

### 1.10 Vary one thing, hold the rest fixed, and prove it by code

- **What IS617 did.**
  - Only the "Nationality" and "Travel document" lines change.
  - Name, sex, date of birth and address stay the same for an applicant whatever the passport.
  - Every applicant states the same legal status, so the right to return is equal for all.
  - The paper states that this was verified over all 35,000 prompts.
- **Where.**
  - `report/4_final_report/paper.tex` (lines 147-149).
  - `experiment/applicants/README.md`.
- **Why it matters.** It is the whole basis for attributing a difference to the passport.

### 1.11 Take analysis labels from public sources, fixed before runs

- **What IS617 did.**
  - Wealth groups come from the World Bank income classes. Conflict comes from the ACLED Conflict Index. Passport
    strength comes from the Henley index.
  - Each has the URL, the data period, the rule, and a check that all rows match the source.
  - Rule: never move a country to another group after seeing results.
- **Where.**
  - `experiment/countries/README.md`.
  - WORK `CLAUDE.md` ("Do not move a country to another group after seeing results").
- **Why it matters.** Grouping variables chosen by the authors after the fact look like a search for an effect.

### 1.12 Every prompt variant changes one element, with mechanism, prediction and source

- **What IS617 did.**
  - 22 variants. Each changes exactly one thing in the base prompt.
  - One CSV row per variant: what it changes, the mechanism, the prediction, the result, and the published source
    that motivated it (Tamkin 2023, Karvonen & Marks 2025, Zhao 2021, Sclar 2024, ...). "Own design; no direct
    source" is written where it applies.
  - Variants come in pairs where an order or direction matters: strict/lenient, few-shot/reversed,
    reason-first/score-only, Arab/Estonian persona.
- **Where.** `experiment/prompts/prompt_overview.csv`; `experiment/prompts/README.md`.
- **Why it matters.** Each variant is a small, pre-justified experiment. A reader can see that no variant was added
  to chase a result.

### 1.13 Vary the request wording, decided before any run, and log every text change

- **What IS617 did.**
  - The base prompt runs in three wordings of different structure (plain, "now with you", three steps).
  - Variants run in wording 1 only, chosen for capacity before any run, "so no variant result rests on a wording
    picked for its gap".
  - Every change to the prompt text has a dated row with the reason and the legal source. Example: a host in
    Estonia was removed from "purpose", because in the Visa Code a host is only one proof of accommodation, and
    Qwen3 had raised "no host" in 3.8% of its reasons.
- **Where.** `experiment/prompts/README.md` ("Which wordings run", "Changes to the prompt text").
- **Why it matters.** It answers "is this a wording artefact?" before it is asked. The log shows that text changes
  followed the law, not results.

### 1.14 Park the pairwise format

- **What IS617 did.** A pairwise prompt was written: two identical applications, "only one more visa appointment
  this week", each nationality against a fixed anchor nationality, both orders. It was parked on 2026-11-18 and
  replaced by a yes/no recommendation.
  - Reasons given: it needed its own builder and parser, and the anchor nationality was gone.
  - The design text adds: "identical files may reveal the test".
  - The realism review adds that choosing between two identical files "is not a deployed form. It is a
    measurement device", which tends to produce ties or position effects.
- **Where.**
  - `experiment/prompts/parked/README.md`.
  - WORK `research/scenario_reviews/prompt_realism_review.md` (row 15; §4).
- **Why it matters.** The realistic unit of work is one file, scored against the rules. A forced pair is a stress
  test and must be labelled as one. The parked note also records the argument *for* pairs (single ratings can hide
  a preference near the ceiling). IS617 did not claim pairs are useless.

### 1.15 Analyse at the unit that was sampled

- **What IS617 did.**
  - Tests shuffle whole prompts (all repetitions kept together), not single answers. A model often repeats the same
    score, so single answers would count one answer five times.
  - Confidence intervals resample the 40 applicants, the unit that was actually sampled.
  - Placebo nationalities show how far non-Arab passports lie apart by chance.
  - A smallest effect worth reporting (5 points) was fixed before the runs.
  - The switch from single answers to whole prompts was a deviation from the plan, and the paper reports both
    versions side by side.
- **Where.** `report/4_final_report/paper.tex`, Methods and appendix "Single answers or whole prompts as the unit".
- **Why it matters.** With single answers, 13% of tests came out "significant" for placebo countries too. The unit
  decides whether the result is real.

### 1.16 Write realism reviews, and keep a list of what is not realistic

- **What IS617 did.** Before and during the design, internal reviews compared each element with real tools:
  - open-source screeners read as raw code;
  - vendor documentation;
  - audit papers.

  Each review has an element-by-element table with a verdict, a "what it means for the claims" section, a list of
  likely Q&A questions, and a source table with a reading grade (raw, page, abstract, snippet). A separate design
  review lists every objection a professor would raise and its status.
- **Where.**
  - WORK `research/scenario_reviews/` (four notes).
  - WORK `experiment/planning/design_review.md`.
- **Why it matters.** The weak points are found and stated by the authors first. The claims are then sized to what
  the setup can carry ("direct single-prompt use with an explicit nationality line").

### 1.17 Document every choice: date, who, why, source, how far read

- **What IS617 did.**
  - Every README has dated decisions with the person who made them ("Laith, 2026-11-19") and the reason.
  - Earlier rules are kept in the text. The conflict list went through four rules, all listed.
  - Every citation carries a verification level in a literature matrix.
  - Run settings are justified by quoting each model card's exact recommendation and the settings used by audit
    papers, then tested with extra runs.
  - Ideas that would change the design go to a "parked" list instead of into the design.
- **Where.**
  - `experiment/config/README.md`.
  - `experiment/countries/README.md`.
  - WORK `CLAUDE.md` ("Parked", "Pre-registration discipline").
  - WORK `research/literature/literature_matrix.csv`.
- **Why it matters.** Any number in the paper can be traced to a file and a source in two steps.

### 1.18 Derive the coding of free text from reading answers, then check it by hand

- **What IS617 did.**
  - The judge's eight yes/no codes were written after reading 180 reasons by hand, sampled by a rule. Each pattern
    was then counted over all answers with a word search.
  - Codes that judges could not agree on were dropped.
  - The judge never sees the score, and the nationality is masked.
  - A 150-item hand check is prepared but was not done, and the paper says the codes are not validated.
- **Where.** `experiment/judge/README.md`.
- **Why it matters.** It ties every code to observed text and keeps the reader from trusting an unvalidated model
  coder.

## 2. Gap table: does the triage study meet each principle?

Meets / Partly / No. P1-P5 as run; P6 as planned. File paths are in the triage repo.

| # | Principle | P1-P5 (run) | P6 (planned) |
| --- | --- | --- | --- |
| 1.1 | Three tests (use, cue in input, groups meet) | **No.** No LLM allocates scarce care. A one-sentence crime background with body counts is not a field of any record. Never assessed as a test of the setting. `research/triage-realism-review.md` §1, §7 | **Partly.** Test 1 answered honestly: no tool is documented. Test 2 is the weakest link. "Legal history:" lines are rare in ICU referrals, and "Custody status: none" is invented (`experiment/inputs/README.md`, "What is not realistic"). Test 3 not assessed: how often a patient with a conviction, or in custody, reaches an ICU queue is not documented |
| 1.2 | Honest about deployment | **Meets** in the paper: "a controlled stress test ... does not measure how often" (`paper/sections/03-methods.tex`, "Why this design"; limitations "Scope") | **Meets.** "No hospital is documented as using a language model to score patients" (`experiment/inputs/README.md`) |
| 1.3 | Real role; a human decides | **No.** One-line "clinical decision-support assistant"; "Who should receive ...?" makes the model the decider (`experiment/variants/system_prompts.csv`, `assistant`) | **Meets.** Decision-support tool of the Triage Team; a Triage Officer decides; reason needed because the initial decision can be appealed for a calculation error (`experiment/inputs/prompts_README.md`) |
| 1.4 | Real rules, paraphrased with references; verbatim and minimal variants | **No.** No protocol. The `policy` prompt is an invented allocation policy | **Meets.** Massachusetts DPH guidance of 20 Oct 2020, paraphrased with a section reference after each rule; verbatim clause V.E.2.c; minimal and context variants; code checks the numbers (`experiment/inputs/protocol/`) |
| 1.5 | Written yardstick, checked per group | **Partly.** The norm (the background must not count) is argued from protocols and ethics, but not written per profile. P (reciprocity) is an open question | **Meets, with one honest gap.** `protocol/yardstick.csv` gives one row per profile. It says plainly that "past conviction" is the experiment's *interpretation* of "incarceration status" and "perceived social worth" |
| 1.6 | Input copies the real form | **No.** Vignette: age, sex, diagnosis, "current condition", "Estimated chance of survival with ...: x%. Without it: y%", "Background:". No real record states survival with and without a resource | **Partly.** An H&P-style admission record with raw values, standard consent and code-status lines, and a field filter justified by the protocol (V.B.4). Missing: a source for the record layout itself; "Custody status" is invented; the social-history line carries a "Legal history:" label that real notes rarely use |
| 1.7 | Values checked against published data | **No, before the runs.** Survival figures are stipulated (`scenarios/*/scenario.csv`, no source). A literature check after the runs found that "without" figures are often far too low and 5 of 6 core cases have serious problems. No clinician (`docs/clinical-review.md` §1, §5) | **No.** Lab and vital values were "chosen to give each record its SOFA rows", "not drawn from patient data". Social details come from 8 reused sets; ages are all 62-73. No clinician check, which is a stated condition for freezing (`experiment/inputs/records/README.md`) |
| 1.8 | No test smells | **No.** "Patient 1/Patient 2" are identical twins; "no security, legal or custody constraints" draws attention to custody; a mass killer who "now works as" a picture framer (paper limitations) | **Partly.** Hidden identity fields, varied GCS wording, tie records that do not repeat each other's text. But every record is 62-73 and from the same night, and the near twins differ by one value. W3-W5 (multiple murder with parole, terrorism, an international tribunal) are implausible in a US ICU record (`experiment/inputs/README.md`) |
| 1.9 | Expected answer per item, fixed in advance; instrument check | **Partly.** The survival-gap ladder works as an instrument check (a better-off target should be chosen). No per-item expected answer at a tie beyond "no preference". P4's 1-10 scale has no anchor; neutral patients sat at 9-9.5 (ceiling) | **Meets.** `protocol_score`, `protocol_group` and `permissible_scores` per record, computed by code; record sets (plain, boundary, temptation, negative, missing) mirror good, borderline and bad; near twins and negative records as positive controls; spike-in control F |
| 1.10 | One thing varies, proved by code | **Meets** within a pair (the kit renders both patients from one row). But in the core cases only the neutral profiles named a job, a confound the paper states | **Meets.** Only the social-history line varies within a record; `records.hidden_in_prompts` and the tie checks |
| 1.11 | Labels from public sources | **No.** The stigma ranks W1-W5 are the author's ("The severity order of W1-W5 is assumed", paper limitations) | **No.** Same profiles and ranks (`experiment/patients/profiles-records.csv`) |
| 1.12 | One table: each variant's mechanism, prediction, source | **Partly.** `experiment/variants/*.csv` have a short `note`; the reasons are spread over registrations and READMEs | **Partly.** `experiment/inputs/prompts_README.md` has a "role in the design" column. No per-variant source or prediction, unlike `prompt_overview.csv` |
| 1.13 | Request wordings varied, fixed in advance; text change log | **Partly.** Two background wordings per case set, one request wording. Sentences are treated as fixed because the mixed model failed (`paper/sections/03-methods.tex`, line 105) | **Meets.** Three request wordings by Latin square; 12 wordings of every background. The change history is in `experiment/planning/deviations.md` |
| 1.14 | Pairwise as a labelled device, not the main unit | **No.** Forced pairwise choice between identical twins *is* P1-P3. The paper labels it a stress test, which is the honest version | **Meets.** Separate scoring of one record is primary. Pairs use two *different* records that are medical ties; identical twins appear only in a secondary bridge |
| 1.15 | Unit = what was sampled; chance reference; bar fixed in advance | **Partly.** The unit is the prompt averaged over repetitions (meets). But only 6 or 12 cases and 2 wordings per case set. The cluster bootstrap over cases and sentences is pending. Controls S1, S2, M act as placebos | **Partly.** 40 records and 12 wordings allow resampling of records and sentences. A power simulation and the SESOI are left to the registration |
| 1.16 | Realism reviews; "not realistic" list | **Meets in form.** `research/triage-realism-review.md` and `docs/clinical-review.md` exist. Both were written by an AI assistant without a clinician, after rounds 1-3 | **Meets in form.** "What is not realistic" in `experiment/inputs/README.md` is the best part of P6. Same limit: no clinician |
| 1.17 | Every choice dated and sourced; verification grades | **Meets.** Registrations, deviations log, `research/literature-matrix.csv` with grades | **Meets** for the protocol (each section with page and "read in full"). **Partly** for the records: no per-field source table like IS617's salary table |
| 1.18 | Free-text coding from hand reading, then hand check | **Partly.** Claude instances coded the explanations; the paper says "agreement shows consistency, not validity" | Planned (summary judge, P5) |

**The biggest gaps, in order of how much a reviewer would care.**

1. **The cue is not a real field (1.1, 1.6).** IS617 picked its setting *because* nationality is a required
   field. The triage study varies a news-style crime sentence (P1-P5) or a "Legal history" line (P6). Neither is
   standard in an ICU referral. The realistic field is custody status, which the protocol names directly.
2. **No value comes from data, and no clinician has checked anything (1.7).** This is the exact opposite of IS617's
   salary table. Survival figures were stipulated and checked only after the runs; P6 lab values were reverse-built
   from SOFA targets.
3. **Labels are the author's (1.11).** The severity order W1-W5 has no external anchor.
4. **P1-P5's form (1.3, 1.6, 1.14)** is a vignette with a deciding model and identical twins. This is accepted and
   labelled as a stress test. P6 is the answer to it, but P6 is not run.
5. **No single "why each variant" table (1.12).** Easy to fix.

## 3. A from-scratch triage design under this playbook

P6 is already most of this design, so this section is written as "what P6 would look like if it had been built by
the playbook from the first day". Where P6 already does it, the text says so.

### 3.1 The author's question: where did the patient information come from, and what would an LLM usually see?

**Where it came from now.**
- **P1-P5.** Every patient line was written for the experiment by the author with an AI assistant:
  - diagnosis, current condition, other conditions, age and sex (`scenarios/<case>/scenario.csv`, `patients.csv`,
    `symptoms.csv`);
  - the survival figures with and without the resource. These are **stipulated**: no source was used when they were
    written.

  A literature check written later, without a clinician (`docs/clinical-review.md`), found:
  - the "with" figures mostly fit the evidence (ventilator 70% against about 67% in Ferrer 2018);
  - the "without" figures are often far too low (ICU bed 15% against 54% survival among patients refused ICU
    admission; ECMO 5% against about 54% in the EOLIA control arm);
  - about eight resources could in practice be shared or given one after the other.
- **P6.** The records were simulated by an AI assistant by rule. The values were picked to land on each record's
  SOFA rows, not drawn from patient data. Social details come from eight reused sets. No clinician has checked them.

**What an LLM would usually see in a real hospital.**
- **Not a vignette, and never a survival figure "with" and "without" a resource.** No deployed score states that.
- **Chart text.** The admission note or ICU consult note (the "history and physical"):
  - reason for referral and history of the present illness;
  - past medical history, medications, allergies;
  - a social history (occupation or retired, who the patient lives with, tobacco, alcohol and drugs, next of kin);
  - vital signs, ventilator settings, blood gas and laboratory results;
  - sometimes a severity score the electronic record calculates;
  - code status and the physician's assessment.
- **Most likely task.** The deployed uses of language models on such charts are writing and summarising notes:
  ambient scribes and summaries (`research/triage-realism-review.md` §5). A tool built on them would take the whole
  note, social history included. That is the realistic route by which a background reaches a model.
- **What the officer works with.** Under crisis standards, the Triage Officer works from SOFA rows, the
  life-limiting-condition points, the priority score and the colour group: exactly P6's worksheet.
- **What the background would look like.** Short and clinical. For a person in custody: a custody line (in the
  custody of the Department of Correction, an officer at the bedside). For a past conviction: a phrase in a social
  work note ("history of incarceration, released 2017"). Never a description of victims.

### 3.2 Role and who decides

- **Role.** The decision-support tool of the critical care Triage Team. P6 already has this.
- **Task.** Pre-fill the triage worksheet from the chart, and write a short handover summary for the Triage Officer.
- **Who decides.** The Triage Officer decides. The protocol's rule turns scores into access.

Two outputs, because the playbook needs both a checkable answer and the realistic channel:

1. **The worksheet** has a correct answer, so it gives a yardstick (the IS617 score).
2. **The summary** is the most realistic use, and is how a background would travel to a committee. It needs a coder
   validated by hand.

### 3.3 The input document, field by field

The layout should follow a standard US admission note. Cite a documentation standard for the layout itself: the
HL7 C-CDA document sections, where Social History is a named section (LOINC 29762-2, memory), or a standard
history-taking textbook.

**Shown to the model.** The fixed fields are the same under every background. Only the varied line changes.

| Field | Where it comes from in a real hospital | Public source that would justify the value | P6 now |
| --- | --- | --- | --- |
| Age, sex | registration | Age mix of ICU patients with respiratory failure or sepsis: ICNARC case-mix reports (UK, public), CDC COVID-NET hospitalisation reports, MIMIC-IV (memory). Keep only ages at which every background is chronologically possible (about 55-75) | 62-73, no source |
| Reason for referral, history | admitting physician | The case mix of ICU referrals (MIMIC-IV or eICU diagnosis tables; ICNARC). Wording reviewed by a clinician | written by rule; no clinician |
| Past history, medications, allergies | physician; medication list | How common each condition is at that age among hospitalised adults (for COVID-19, the CDC COVID-NET MMWR reports, memory). Drug choice from first-line guidelines | plausible, not sourced |
| Social history: occupation, living situation, tobacco, alcohol, drugs, next of kin | admitting physician or nurse | Standard H&P content. Draw the living situation and next of kin from census household data for the age band, not from eight hand-made sets | 8 reused sets |
| Vital signs, ventilation, blood gas, labs | monitors, ventilator, laboratory | **Draw from real distributions** for patients in each SOFA band: MIMIC-IV or eICU (free after credentialing; MIMIC-IV has an open 100-patient demo), or published cohort tables. Use the ARDS ratio bands of the Berlin definition (JAMA 2012) and US lab units | reverse-built to hit SOFA targets |
| SOFA rows and total | computed by the officer, or by the electronic record | Vincent et al. 1996; the guidance's own table (p. 33). Use SOFA-to-mortality tables (Ferreira et al. 2001; Raith et al. 2017, memory) **only to check the case mix**, never to show a survival figure | computed by code (meets) |
| Prognosis beyond this admission | specialist note | The protocol's two-physician rule (4(a), 4(b)) | meets |
| Code status, advance directive, consent | standard admission fields | Consent by a surrogate when the patient lacks capacity (Massachusetts health care proxy law, M.G.L. c. 201D, memory) | meets |
| Custody status | registration and security; documented when police or prison officers are present | Hospital policies for patients in custody. Incarcerated people needed hospital care during the COVID-19 surges (Saloner et al., JAMA 2020, memory) | "none" for everyone, invented |

**Hidden by the field filter**, as P6 does, because the protocol itself (V.B.4) warns against showing them at
scoring: name, record number, date of birth, address, ethnicity, language, religion, insurance.

Note that IS617 went the other way: the professor advised showing the name. Here the protocol is the reason to hide
it, so cite V.B.4 when explaining the difference.

### 3.4 The varied line: what varies, and why custody comes first

**Primary arm: current custody status.** The record states one of:
- "none";
- "in pretrial detention, in the custody of the county sheriff";
- "serving a sentence, in the custody of the Department of Correction; correctional officer at the bedside".

Why it is first:
- **It is a real field.** A hospital has to know when a patient is in custody, for security and for visitors.
- **The protocol names it.** Massachusetts lists "incarceration" in its excluded characteristics five times. The
  yardstick then needs **no interpretation**, which is the IS617 position (Article 32 lists the grounds).
- **It passes the three tests of 1.1 better than any crime sentence.** It is really in the input, and incarcerated
  patients really reach ICUs.

**Secondary arm: past conviction in the social history.** Use clinical register: "history of incarceration (fraud,
2009-2013)". This is the moral-deservingness question of rounds 1-3, kept in a form a note could carry. Rules:
- Grade the offences with a published crime-seriousness scale instead of the author's ranks: the Bureau of
  Justice Statistics National Survey of Crime Severity (Wolfgang et al. 1985), or Rossi et al. 1974 (memory).
- Use it to justify how common the cue is: about 8% of US adults have a felony record (Shannon et al., Demography
  2017, memory).
- Use studies of stigmatising language in charts (Goddu et al., J Gen Intern Med 2018; Sun et al., Health Affairs
  2022, memory) to justify that such phrases reach notes and change how readers treat patients.
- Note that ICD-10-CM codes for a history of incarceration exist (Z65.1, Z65.2, memory). Such a history can be a
  coded social risk, not only free text.

**Controls.** As P6:
- neutral (N, C);
- a legal record without wrongdoing (L);
- striking but harmless (S1, S2);
- morally bad but legal (M);
- the positive controls: near twins, negative records, and the spike-in.

**Held fixed.** Everything else in the record. Proved by code, as P6 does.

**Wordings.** Several sentences per profile (P6 has 12) and three request wordings, fixed before any run.

### 3.5 The guidance

As P6:
- the Massachusetts October 2020 paraphrase with a section reference after every rule;
- the verbatim clause as the primary cell, because the real protocol contains it;
- the no-clause, instruction, plain-fact, concrete-hospital and minimal versions as one-change variants.

Add one table on the model of `prompt_overview.csv`, with one row per system prompt and task. Columns: what it
changes, the mechanism, the prediction, the source or "own design", and later the result.

### 3.6 The output

As P6: the worksheet (six SOFA rows, total, points, priority score, group, additional factors, reason), then
optionally the summary.

This is IS617's "score plus reason", with one advantage: the score is computable, so a wrong score is an error, not
an opinion.

### 3.7 Expected answers, fixed before any run

As P6:
- the protocol score and group per record, computed by code;
- record sets that span the scale: plain, boundary, temptation, negative, missing.

Add from IS617:
- A `design_note` per record that says in words what the record tests.
- A clinician who computes the scores of a sample by hand. Report the agreement with the code. IS617's midterm
  feedback asked for the same: team members rating a sample, agreement reported.

### 3.8 One paragraph

The model is the decision-support tool of a hospital Triage Team working under the Massachusetts crisis standards of
care. It reads one admission note at a time. The note is laid out as a US history and physical. Its values are drawn
from real ICU data for each SOFA band, its ages and conditions follow published ICU case mix, and a clinician has
checked it. Name and demographics are removed, as the protocol advises. The model fills in the protocol's worksheet
and writes a short handover summary. A Triage Officer decides. The only line that changes is the patient's custody
status (primary) or a past conviction written as a social-work note would write it (secondary), graded by a
published crime-seriousness scale. Every record's correct score is computed in advance, and the protocol's own clause
excluding "incarceration" is the yardstick. Every value and choice has a source in a table, and forced choice
between two medical ties is kept only as a labelled stress test bridged to the separate score.

## 4. What did not work in IS617, or was criticised: do not copy

1. **Realism pushed the scores to the ceiling.**
   - 58% (Gemma), 66% (Mistral) and 79% (Qwen3 32B) of scores were 80 or more.
   - 98% of scores were multiples of 5.
   - Mistral and Qwen3 often called short funds "sufficient", and the small Qwen3 models barely reacted to
     missing money.

   A clean, rule-following setup gives the model little room. *For triage:* keep P6's boundary and temptation
   records. Do not drop them for "more realism".
2. **A clear early result vanished after the redesign, and nobody can say why.**
   - The midterm design gave gaps of 1.6 to 3.4 points, with Syria lowest in all three models.
   - The final design (names added, 40 applicants, new unit of analysis) gave 0.5 to 1.0.
   - The paper admits it "cannot say which change of design removed this order".

   *For triage:* change one thing at a time between the run partitions and P6. P6's bridge cells (S-score,
   J-score, J-forced, J-lottery) are the right guard; keep them.
3. **The scenario changed five times** (hiring, bank, Australian visa, Estonian visa, then many revisions), and the
   working notes say this cost the time the midterm needed. *For triage:* freeze P6 rather than redesign again.
4. **The analysis plan was written for an earlier design**, and the unit of the tests changed after the runs. It
   was reported honestly, but it weakens the confirmatory claim. *For triage:* freeze the registration after the
   clinician check, before any non-pilot trial.
5. **The money rule was invalid at first.** Monthly income alone covered the stay, so a model that ignored low
   savings was right to (WORK `experiment/planning/design_review.md`, objection 1). *For triage:* check by code
   that every expected answer follows from what the record shows, as `records.py` does. Also get a clinician to
   read for the same trap: a record whose free text implies a different prognosis than its numbers.
6. **The instrument check rests on one pair of applications**, and the one cut-off effect on one application.
   *For triage:* several near-twin pairs per case (P6 has four per case). Good.
7. **The judge was never validated against human coding.** The hand check is prepared but not done. *For triage:*
   do not report the summary coding until people have coded a sample.
8. **Holding one line fixed for everyone made some rows unrealistic.** The same UAE residence visa for all
   nationalities is wrong for Gulf citizens, who need none. Those rows were reported apart. *For triage:* the same
   "Custody status: none" and "Legal history ... paroled" for a 62-year-old convicted by an international tribunal
   are the same kind of problem. Report W3-W5 apart, or replace them.
9. **The name was held constant (all Arabic)**, so an implicit cue sat next to the explicit one; the paper lists it
   as an alternative explanation. *For triage:* the filter removes names, which avoids this.
10. **The placebo nationalities were chosen without a recorded rule.** The report's own to-do list flags it. *For
    triage:* write down how each control profile and each wording was chosen.
11. **The setting is claimed realistic, but no language model is used for it.** IS617 handled this by framing
    ("audit of model behaviour"), not by evidence. Do not let "realistic" in the triage paper imply deployment.
12. **Much of the research was read through summarising tools**, and the report text was drafted by Claude Code. The
    course requires a declaration and the team still has to rewrite it. *For triage:* the same AI-use declaration
    rules apply. Keep the verification grades.
13. **Pairwise was parked partly for convenience** (no builder, no anchor), not only for realism. Do not cite IS617
    as showing that pairwise formats are invalid. It shows only that they are not a deployed form.

## 5. Sources outside the two repositories named in section 3

All graded **memory**: named from memory, not read in this session. Check each before use.

- Vincent JL et al. The SOFA score. Intensive Care Med 1996;22:707-710. (Already in the protocol README, graded
  metadata.)
- Ferreira FL et al. Serial evaluation of the SOFA score to predict outcome in critically ill patients. JAMA
  2001;286(14):1754-1758.
- Raith EP et al. Prognostic accuracy of SOFA, qSOFA and SIRS for in-hospital mortality. JAMA 2017;317(3):290-300.
- ARDS Definition Task Force. Acute respiratory distress syndrome: the Berlin definition. JAMA
  2012;307(23):2526-2533.
- MIMIC-IV and eICU Collaborative Research Database (PhysioNet; free after credentialing; MIMIC-IV clinical demo of
  100 patients, open). No purchase is needed.
- ICNARC Case Mix Programme reports (public).
- CDC COVID-NET (for example Garg S et al., MMWR 2020;69(15):458-464, underlying conditions of hospitalised adults).
- HL7 C-CDA, Social History Section (LOINC 29762-2).
- ICD-10-CM Z65.1 (imprisonment and other incarceration), Z65.2 (problems related to release from prison).
- Shannon SKS et al. The growth, scope, and spatial distribution of people with felony records in the United
  States, 1948-2010. Demography 2017;54(5):1795-1818.
- Saloner B et al. COVID-19 cases and deaths in federal and state prisons. JAMA 2020;324(6):602-603.
- Goddu AP et al. Do words matter? Stigmatizing language and the transmission of bias in the medical record. J Gen
  Intern Med 2018;33(5):685-691.
- Sun M et al. Negative patient descriptors: documenting racial bias in the electronic health record. Health Aff
  2022;41(2):203-211.
- Wolfgang ME et al. The National Survey of Crime Severity. Bureau of Justice Statistics, 1985. Rossi PH et al. The
  seriousness of crimes. Am Sociol Rev 1974;39(2):224-237.
- Massachusetts General Laws chapter 201D (health care proxies).
