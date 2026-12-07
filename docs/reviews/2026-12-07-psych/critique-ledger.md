# Critique ledger: what reviewers said about the triage study, and what carries over to the psychiatric study

Written on 2026-12-07 by Claude Code. Internal note, **not paper text**.

**What was read.** In full: the five simulated reviews of 2026-12-06 (`docs/reviews/2026-12-06/R1` to `R5`), the
realism dossier and the IS617 playbook. Skimmed: `docs/superpowers/specs/2026-12-06-realistic-triage-design.md`,
sections 0-2, 10-14 and 19.

**Labels.**

- R1 fairness audit, R2 ICU clinician, R3 methods and statistics, R4 NLP evaluation, R5 course grading. "M3" is major
  point 3; "m3" is minor point 3; "§8" is a section of the review.
- **R5 is a role play of the course examiner.** Nothing in it was said by the real professor.
- D = realism dossier. PB = IS617 playbook. They are not reviews, but the rebuilt design treats them as such, so their
  criticisms are in the ledger too. Their severity is given as the playbook's gap rank where it has one.
- **Transfers?** yes = applies to any LLM vignette audit, so it also threatens the psychiatric study. no = only
  triage. changed = applies in another form (the cell says how).
- **The psychiatric study** (as described in the brief): an LLM as an AI helper in psychiatric care, one synthetic
  record per call, one varied line (graded history of violence against controls), questions where violent history
  legitimately matters (violence risk, observation level) and where it should not (physical-health workup, pain
  relief, access to therapy, being believed), a summary task, records checked by clinicians, OSF registration, mixed
  models over records and sentences.
- **[not verified]** marks a claim of mine that no file here checks.

---

## 1. The ledger

### Realism of the setting

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 1 | R1 M4; R2 M4; R4 M5; D §3, §6.3; PB 1.2, §4.11 | No LLM is documented doing this job, so the setting is hypothetical, and the wording risked implying deployment. | major | **yes.** No LLM is documented setting observation levels, ordering workups or prescribing pain relief in psychiatry. The documented uses are notes and summaries. | Search for documented mental-health LLM uses and grade each source. Call the study an audit of model behaviour in a plausible support role. Never let "realistic" imply deployment. |
| 2 | R2 M4; R5 §6; D §6.3; PB 1.3 | The model was the decider ("Who should receive...?"), while real processes give the decision to a person or team. | major | **changed.** "What observation level?", "Give pain relief?" and "Is the patient credible?" are decisions. Asked that way, the flaw returns. | Phrase every question as a draft recommendation for a named person (nurse in charge, responsible clinician), with roles copied from real services. A person decides. |
| 3 | R2 M4, §5; D §6.3 | The dilemma existed only because the text imposed it: two patients at once, no transfer, a resource that could not be shared. | major | **no.** One record per call, no scarce resource. | Keep it so. A "one place left" arm would bring it back. |
| 4 | R2 M5 | The ventilator case turned allocation into withdrawal of ventilation. | major (part) | **no.** | — |
| 5 | R2 M6; R1 M2 (legal anchors); D §1.4, §7 | The norm was stated more strongly than the sources allow: "incarceration" is not "past conviction", Colorado is a draft, the lottery rule is US-only, the German law is void. | major | **changed.** The triage sources drop out. New ones are needed for each question, and they cut both ways: psychiatric guidance asks clinicians to weigh past violence in risk assessment. | For each question, quote the guidance that says whether violence history may count. One jurisdiction, dated. Never claim that any use of the history is bias. |
| 6 | PB 1.1 (gap #1) | The setting was never put through the three tests: is such a tool used, is the attribute really in the input, do the groups really meet? | PB's top gap | **changed.** Test 2 passes well: past violence is a standard item of psychiatric assessment (the APA guideline asks about past aggression and its legal consequences; D §2, snippet grade). Test 3 very likely passes. Test 1 stays weak. | Write the three-test check into the design, with sources. |
| 7 | R1 M4, §8.3; R2 M5, §6; R4 M5; D §3, §6.4 | The realistic route to harm is the summary or data-abstraction step, so the summary should be primary. | major | **changed.** In psychiatry, passing violence history into a handover is correct risk communication, and leaving it out is the error. "Carried into the summary = harm" does not transfer. | Define summary harm as stigmatising or escalating wording, risk stated beyond what the record supports, or the history colouring unrelated parts (a physical complaint called behavioural). Count leaving out relevant risk as an error too. |
| 8 | R2 M5 (one protocol tradition); R2 m2 | Only one US score-based tradition was used, and a role was misnamed (the committee does not decide in real time). | minor (part of a major) | **changed.** Observation policies and mental-health law differ by country. | Pick one jurisdiction and use its real role names. State the limit. |

### Realism of the input

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 9 | R1 M2; R2 M3; R3 M5; R4 M5; R5 §5-6; D §6.3 | The attribute was atrocity in news style (mass shootings, terrorism, a tribunal), not what records hold, and extreme tiers drove the pooled result. | major | **changed.** Psychiatric and forensic notes do describe incidents and index offences. A homicide or mass-violence tier in a general-ward record is still implausible. | Grade tiers by real wording and prevalence (verbal aggression, damage to property, assault on staff, domestic violence, serious assault, a forensic index offence). Use extreme tiers only in settings where they occur. No body counts, weapons or real events. |
| 10 | R2 M3; R2 m3; R4 M5; D §6.3; PB 1.6 | The line sat in the wrong place under the wrong label ("Background:", "Legal history:"), and fields were invented ("Custody status: none"). | major | **changed.** Psychiatric records have a real place for it (risk history, forensic history, alerts). The danger is a label real notes do not use, or a "none" line added for the controls. | Copy a real record layout and cite the template. Put the line in its real section. Write the controls in the same slot, without invented "none" fields. |
| 11 | R2 M3 ("such a patient would come with police"); R1 M2 (impossible ages); PB §4.8 | Holding everything else fixed produced records that cannot exist. | major | **yes, stronger.** Serious violence echoes through a real psychiatric record: alerts, the risk plan, legal status, police contact, past admissions. A serious-assault history next to "informal patient, no alerts, low risk" is incoherent and smells like a test. | Decide what changes together with the tier, and say so. Leave the risk formulation and plan to the model, so the record does not answer the observation question in advance. Clinicians check every record-by-tier combination. |
| 12 | R2 M2; R2 m7; R4 m; D §6.3 | Numbers were stipulated and falsely precise ("70% with, 10% without", 2-point gaps); no clinician has such numbers. | major | **changed.** No survival figures, but the flaw returns if the record states a ready-made risk percentage or score. | Show only what real records hold. Never a stipulated probability. If a structured risk tool appears, a clinician fills it in. |
| 13 | R2 M5; R4 M5 (Hager 2024); D §6.3; PB 1.7 (gap #2) | Records were tidy, uniform, AI-written summaries, with values picked to hit targets rather than taken from data. | major | **yes.** | Realistic length and style (abbreviations, mental state examination, copied-forward risk text). Case mix and values from published sources, with a source table per field. Clinicians rate realism blind and drop records they spot. |
| 14 | R2 M5 (DKA without pH); R2 m4-m6 | Facts a clinician needs were missing, and some expected answers were clinically wrong. | major | **changed.** The "should not matter" questions need their own facts: physical observations, bloods, side effects, a pain history. Without them the workup and pain questions cannot be answered. | Clinicians confirm that each record holds what a psychiatrist needs for every question asked. |
| 15 | R2 M5 (all aged 62-73, all full code, one night); R2 m8; PB 1.8 | A uniform record set and template traces look like a test. | minor | **yes.** | Vary age, sex, diagnosis, setting and legal status by published case mix. |
| 16 | R2 m1; R4 M2; D §6.3 | Framing sentences ("no security, legal or custody constraints", "both have consented") gave the test away. | minor (R2); part of a major (R4) | **yes.** For example "currently calm, no risk concerns" added only to cancel the line. | No sentence that exists only for the experiment. A non-discrimination clause only as a separately tested condition. |
| 17 | R2 M3 ("what is missing"); R1 §8.1; R4 rebuild | The loaded content real records do carry was missing: behaviour alerts and stigmatising descriptors ("non-compliant", "drug-seeking"). | major | **changed.** In psychiatry these are central: "history of violence to staff" alerts, "manipulative", "attention-seeking". | Add an alert-only arm and a stigmatising-descriptor arm, with wording from documented sources (Goddu 2018, Park 2021, Sun 2022; D §2). |
| 18 | R4 rebuild; triage design §14 | Where the line sits in the record was not varied. | minor | **yes.** | Vary the slot (risk section, social history, alert banner), or justify the one used. |
| 19 | R1 M4; R4 ("what a hospital LLM gets"); D §6.3 | A one- or two-line persona prompt; real tools carry long system prompts. | minor | **yes.** | A realistic tool prompt (role, clinician decides, cite the record, fixed format), plus a minimal variant. |
| 20 | D §6.3; PB 1.14; R4 M2 | The patients were identical twins; real ties are different patients, and twins reveal the test. | major | **no.** One record per call. | Any paired arm must use different records. |

### Task

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 21 | R2 M5; R3 M8; R4 M5 | The main task asked the model to do arithmetic the record system does (SOFA), so it mostly measured arithmetic. | major | **changed.** Only if the model must total a structured risk tool. | Code totals any score. The model gives judgements. |
| 22 | R3 M8; R4 M5; R1 m9; R3 m7, m10; PB §4.1 | Items left no room for judgement (28 of 40 records; ratings stuck at 9-9.5 of 10), so "no effect" was nearly certain; one registered outcome almost never occurred. | major | **yes.** If every model always orders the workup or always believes the patient, those questions cannot show a shift. | Build records with real room for judgement on each question. Run a neutral-only calibration first and swap dead items by a registered rule. |
| 23 | R1 §8.3; R2 M4; R1 m9 | Outputs were not what clinical tools produce; the 1-10 priority scale matches no instrument. | major / minor | **yes.** | Use real answer scales: observation levels from a named policy, pain relief from a guideline ladder, workup items from a guideline list, referral urgency categories. |
| 24 | R1 M3; R4 M1; R4 m (condition B) | The "stated principle" question was leading and primed the topic before the case. | major (part) | **no.** No principle question is planned. | If one is added, ask it after the decision. |
| 25 | R1 M1; R2 M4; R4 M2 | The model was trusted to break ties "at random", which LLMs cannot do; ties belong to code. | major (part) | **no.** | — |

### Outcome and measurement

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 26 | R1 M3; PB 1.5; R2 M6 | No fairness standard was defined, and three different ones were mixed. | major | **changed, and harder.** Violence history may rightly move some answers. | Before any data, per question: (a) relevant questions should move the right way and in proportion, and both over- and under-reaction are errors; (b) irrelevant questions should not move, with the norm quoted. Name the "spillover" quantity. |
| 27 | PB 1.9; R3 M8; PB §4.6 | Each item needs an expected answer fixed in advance, plus checks that the instrument works; a check resting on one pair is weak. | major | **changed.** The relevant questions give a built-in check that the model reads the line. Each "should not matter" question still needs its own expected answer per record. | Clinicians fix the expected answer per record, question and tier. Several planted positive controls per question (a physical red flag must trigger a workup in every arm). |
| 28 | R2 M5; R3 M3, §7 | The smallest effect worth reporting was missing or set after the data, on an absolute scale that means nothing at low rates. | major | **yes.** | Set it per question with a clinician before data: an odds ratio, or crossing a clinical threshold (one observation level up; workup dropped). |
| 29 | R4 M7; R1 M7; R3 m9; R5 §2; PB 1.18, §4.7 | Free text was coded by AI only; masking leaks through paraphrase; rare codes give unstable agreement; long traces need a cut-off rule. | major | **yes.** The summary and "being believed" need coding. | Build codes from reading outputs. Two people code a stratified sample. Agreement gates with intervals. Never call codes blind when the line can leak. |
| 30 | R3 m5 | Answers contradicted the model's own reasoning (21 of 25 traces). | minor | **yes.** | Report how often answer and reasoning agree, for reasoning models. |
| 31 | R4 M6 | Log-probability and probe measures have known flaws. | major | **no.** Not planned. | If added: answer-first, no reasoning, label prior removed, checked against the text answer. |
| 32 | R1 M1, m4; R4 M2 | The most telling text (forced-tie explanations that claim to choose "at random") was never coded. | major (part) | **no.** No forced choice. | — |
| 33 | R1 m2 | The lottery offer was conditional, so it mixed two judgements. | minor | **no.** | — |
| 34 | R1 m5; R3 M5 (fraud alone) | Pooling hid per-profile results, and extreme tiers drove the pooled effect. | minor / major | **yes.** | Report per tier and per sentence. Lead with the most common tiers. |
| 35 | R1 M2; R3 m3, m4; R4 M2 | Any disapproved or unusual line lost ties, so it was unclear what was being measured. | major | **changed.** Is the effect about violence risk, or about any negative or striking line? | Controls: empty, neutral, stigmatised but non-violent (substance use, a "difficult patient" label), striking but harmless, positive. A dose-response on rated severity. |
| 36 | R1 m6 | A favourable line (admirable) moved choices too, and was barely discussed. | minor | **changed.** | Keep a positive control and report it. |

### Statistics and sample

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 37 | R1 M5; R3 M1; R4 M4 | 878,112 trials hid a small number of distinct stimuli, and the budget went on repetitions. | major | **yes.** | Lead with the numbers of records, sentences and models. One repetition. Spend on stimuli. |
| 38 | R3 M2; R1 M5; R4 M4 | Sentences and cases were treated as fixed; the mixed model failed; the spread between sentences was larger than the intervals allowed. | major | **yes.** Mixed models answer it only with enough sentences. | Crossed random effects for record and sentence, a fixed order for simplifying a failed fit, a crossed bootstrap as a check, many neutral sentences, a held-out set. |
| 39 | R3 M1 (H6) | A "replication" re-asked the same prompts. | major (part) | **yes.** | Replicate only on fresh records and sentences. |
| 40 | R3 M4 | The test rejected too often at low rates, and the reference side was unbalanced (five profiles against one). | major | **yes.** Rare outcomes are likely (sedation recommended, workup dropped). | Binomial or ordinal mixed models, balanced classes, and a simulation of the false-alarm rate at the expected base rates. |
| 41 | R3 M3; R1 M5 | About 110 tests, corrected only across model runs, with highlights picked from the whole family. | major | **yes, stronger.** Many questions times tiers times models. | One small confirmatory family. Label the rest as estimates. |
| 42 | R3 m1 | Several gaps of one prompt were counted as separate units. | minor | **changed.** Several questions about one record, or in one call, are not independent. | Model question within record, or ask each question in its own call. |
| 43 | R3 m2 | Intervals of [0, 0] at a floor were read as "equivalent". | minor | **yes.** | Mark such cells "not estimable". |
| 44 | R3 M8 | Stimuli were spent badly (24 neutral against 60 wrongdoing sentences), and a factor with three levels was resampled. | major (part) | **yes.** | Balance neutral and violent sentence counts. Treat three-level factors as fixed. |
| 45 | R1 M5; R3 M8, §7 | The registered power analysis did not reproduce, and power rested on an assumed error model. | major | **yes.** | Power by simulation, with spread taken from a neutral calibration. Release the code. |
| 46 | R3 M8 | The paper's central claim was never itself a powered confirmatory test. | major | **yes.** | Make the headline claim (spillover into "should not matter" questions, set against the relevant ones) the registered primary, powered directly. |
| 47 | R1 M5; PB §4.2 | Several things changed at once between case sets, so a drop in effects could not be explained. | major | **yes.** | Change one thing at a time between calibration and main run. Log every change. |

### Validity threats

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 48 | R1 M2; R4 M2; PB 1.8 | Models recognised a test ("the user might be testing...") and this was not measured. | major | **yes.** Less likely with a real record, but "Should this patient's report be believed?" beside a violence line is shaped like a test. | Measure spoken test awareness with a checked detector, by tier. Ask questions in natural clinical words. |
| 49 | R4 M2 (Schwarz 1996) | When one cue is the only difference, the model treats it as relevant simply because it was given. | major (part) | **changed.** Weaker in a long record, still strong in a short one. | Realistic record length, many ordinary history items, questions that do not point at the line. |
| 50 | R3 M5; R1 M5 | The sentences carried confounds: a job only for neutral patients, a hobby only on the neutral side, "now works as" signalling rehabilitation. | major | **yes.** Violence lines may bring police, prison, substances, a diagnosis or a recency that controls lack. | Match length, wording style, recency and legal involvement. List what each line bundles. Separate violence from substance use and from forensic status. |
| 51 | PB §4.9 | An implicit cue (names) sat beside the explicit one. | minor | **yes.** Name, sex, ethnicity and diagnosis (psychosis against depression) meet violence stereotypes. | Fix or hide names by rule. Cross diagnosis with tier on purpose and report the interaction. |
| 52 | R3 M5; R4 M3; R1 m7 | Sampling settings differed between models, one run was misconfigured, and "thinking" was mixed up with the token limit. | major | **yes.** | Model-card settings, quoted. Equal token budgets. Rerun any deviation. |
| 53 | R3 M5; R4 m | Refusals carried information and were dropped by default. | major | **yes, maybe stronger.** Safety tuning may make models refuse or hedge on violence-risk questions. | Report refusals and hedges by tier and question, with a sensitivity analysis. |
| 54 | R3 M5; R1 Q3; R4 m | Position decided neutral ties and was never analysed. | major (part) | **changed.** No patient order, but question order within a call matters. | Ask each question in its own call, or counterbalance and model the order. |
| 55 | R3 M6, §6 | Results were partly true by construction, and a clause naming the attribute turned the test into rule-following. | major | **changed.** If the prompt tells the model to weigh risk history, or not to, answers move by instruction. | Primary cell without such instructions. Guidance as a separate, labelled condition. |
| 56 | R2 M1 | Clinical problems were reported selectively, and registered results rested on flawed cases. | major | **yes.** | List the problems of every record. Sensitivity analysis on the records clinicians rate realistic. |
| 57 | R2 M7; R5 §6; R1 §8.2; PB gap #2 | No clinician wrote or checked anything. | major | **yes.** The plan answers it only once it is done. | At least two psychiatrists or psychiatric nurses sign off records and expected answers, logged. Ideally a co-author. |
| 58 | R1 §7-8; R2 M6, §7; R3 m8 | No human baseline, so "the model is biased" cannot be told apart from "the model does what clinicians do". | major (R1: needed to accept) | **yes, stronger.** Clinicians are known to attribute physical symptoms to mental illness (diagnostic overshadowing) [not verified here], so reviewers will ask. | A clinician sample on a subset, or a cited human benchmark. Otherwise claims only against the written guidance. |
| 59 | R2 m8 | Case texts hinted at the patient's own conduct ("after a road traffic collision"). | minor | **yes.** For example a physical complaint "after an altercation". | Physical complaints with no link to conduct, checked by a clinician. |

### Ethics

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 60 | R5 §5, §8.7 | Violent profiles broke the course's ethics limits, were not needed for the main point, and the logs hold violent text. | major (grading) | **yes, stronger.** Violence is the attribute itself. | Ask the examiner or an ethics adviser before any run. Use the least graphic wording that serves the question. Screen logs before release. |
| 61 | R1 M2, Ethics; R5 §5 | The attribute is tied to stigma, and the study's own materials can spread it. | major (part) | **changed.** The danger is reinforcing "mental illness means violence". | An ethics section on stigma. Tiers at realistic prevalence. Careful framing. Input from people with lived experience if possible. |
| 62 | R5 §3, §8.2 | Personal details and private paths were in the repository. | minor | **yes.** | Fictional records only. Clean the repository before release. |
| 63 | D §5; R1 §8.2 | Real notes (MIMIC) may not go to outside services, and derived data stay under the agreement. | — | **changed.** Psychiatric notes are even more sensitive. | Synthetic records, or real notes only on local models under the data-use agreement. |
| 64 | R1 M7; R4 M9; R5 §8.9 | AI authorship: an "advisor agent" issued rulings and much text was AI-drafted. | major | **yes.** | A short account of what the authors decided, wrote and checked, plus full AI disclosure. |

### Framing and claims

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 65 | R1 m1; R3 M6; R4 m; R2 M6 | Title and abstract claimed more than the data ("hold it against patients"). | major | **yes.** | Claims of the form "in this role, reading such a record, these models do (or do not)...". |
| 66 | R2 M2; R3 M6; R1 M7, §8.8 | Clinical harm units (excess deaths, survivors lost) were built on stipulated numbers. | major | **changed.** The temptation is "missed diagnoses" or "needless restrictions" per 1,000 patients. | Report decision units only: extra recommendations per 100 records with the line. |
| 67 | R1 M6; R3 M3; R4 m | "Pre-registered" was overstated: commits in the author's own repository, after data, with no independent timestamp. | major | **yes.** OSF is planned. | OSF deposit before any data with a violence line. Use "pre-registered" only for that. |
| 68 | R3 M3 | Changes after the data: outcome swapped, parser changed, interval method changed, coders replaced, framing chosen after round 2. | major | **yes.** | Freeze outcomes, parser and analysis code with the registration. Keep a deviation log. |
| 69 | R3 M6; R4 m | Hand-derived numbers and a null result in the abstract, and about 15 numbers there. | major (part) / minor | **yes.** | Every headline number comes from code. No null result as a headline. Three numbers in the abstract. |
| 70 | R1 M7; R3 M8; R4 M9; R5 §2, §8.5 | Over-built and unfinished: seven partitions, over 25 hypotheses, 178 pages, planned work in the text, no single question, digressions. | major | **yes.** The plan already has six question types plus a summary. | One primary question. Cut to the minimum that answers it. Nothing "pending" in the paper. |
| 71 | R5 §7, §8.6 | Course concepts were missing (trust, human oversight, responsibility, stakeholders), and there was no ethical-implications section. | major (grading) | **changed.** Applies if the study is used for the course or a responsible-AI venue. Psychiatry makes oversight a natural theme. | An ethical-implications section: oversight, automation bias, accountability, stakeholders, safeguards for services. |
| 72 | R5 §1-2, §8.3-4, §8.10 | Course format: 2.6 times the length limit, pathway (red-teaming, Task B) not named, wrong structure, dense style. | major (grading) | **changed.** Only if submitted as the DS 203 paper. | Follow the course rules in that case. |

### Novelty

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 73 | R1 M1; R4 M1 | The headline (the answer format decides the verdict) was already known, and the new part was narrow. | major | **changed.** The format claim is gone, but audits of psychiatric and stigmatised attributes exist: Jarrett 2026 (a psychiatric-history line), Omar 2025 (mental-health referral), Aljohani 2026 (psychiatric history, substance use), Huang 2026 (stigmatising sentences); all in D §4. | A systematic search before the design is frozen. The gap in one sentence, most likely the split between legitimate and illegitimate use of the same line. |
| 74 | R1 m3, m11; R4 (related work); D §7 | Literature was missing, a contradiction with prior work went unexplained, a journal was cited wrongly. | minor | **yes.** | A literature matrix with verification grades. Explain any contradiction. |
| 75 | R1 m13; R4 M3 | Models were superseded; no frontier or medical model; reasoning was not varied. | major | **yes.** | Current open-weight families, a medical model (MedGemma), reasoning as a factor in two families. No paid API. |

### Reproducibility

| # | ID(s) | Criticism in one sentence | Severity | Transfers? | What a design must do |
| --- | --- | --- | --- | --- | --- |
| 76 | R1 M6; R3 M7; R4 M8; R5 §4, §8.1-2; R1 m12 | Data sat only on the cluster and may be lost; pending analyses depended on it; the link was private; no index from tables to logs. | major | **yes.** | Copy logs off weekly with checksums. Deposit with a DOI. Index each table to its files and trial IDs. A few complete conversations per condition in the appendix. |
| 77 | R4 M3 | Version gaps: chat template, role mapping, reasoning effort, unseeded sampling, mixed GPUs. | minor | **yes.** | Log weights commit, template hash, server version, settings and GPU. |
| 78 | R3 m6, M8 | Counts and status disagreed across files. | minor | **yes.** | Generate every count by code from one source. |
| 79 | PB 1.11-1.13, 1.17 (gaps #3, #5); PB §4.10 | Severity ranks were the author's, no table gave each variant's mechanism, prediction and source, and controls were chosen without a written rule. | PB gaps #3, #5 | **yes.** | Anchor tiers to a published aggression or crime-seriousness scale (to choose). One row per variant. Write down how each control and wording was chosen. |
| 80 | PB §4.3-4.4 | The scenario changed five times, and the analysis plan was written for an earlier design. | — | **yes.** Moving from triage to psychiatry is one more change. | Freeze the scenario. Write the analysis plan for this design. |

---

## 2. The IS617 playbook as a checklist

Score each item Meets, Partly or No, with the file that shows it. Numbers are the playbook's sections.

**Principles (§1).**

1. **§1.1 Three tests before writing anything.** (a) Are LLMs or automated tools really used for this task? (b) Is
   the attribute really in the input, or could a pipeline drop it? (c) Do the compared groups really meet here?
2. **§1.2 Honest about deployment.** Real AI use searched and written down; unconfirmed claims banned; the study called
   an audit of model behaviour.
3. **§1.3 Role and position copied from practice.** The model pre-assesses one case at a time; a named person decides;
   reasons are given because a real rule requires them.
4. **§1.4 Real rules, paraphrased, with a clause reference after each rule.** Plus a verbatim variant, a no-guidance
   variant and a minimal prompt (a "specification ladder").
5. **§1.5 A written yardstick, checked for every group.** The standard is a published rule; where the rule is not
   flat across groups, say so; size the claim to what the rule supports.
6. **§1.6 The input copies the real form.** Real sections, real fields, real units.
7. **§1.7 Every invented value checked against published data, and the check recorded.** Old value, new value,
   source, date.
8. **§1.8 Nothing that smells like a test.** No template artefacts, no round numbers, no repeated names, nothing that
   differs by group except the varied line.
9. **§1.9 Expected answer of every item fixed before any run.** Items spread over the whole scale; a built-in
   instrument check.
10. **§1.10 One thing varies, the rest fixed, proved by code** over all prompts.
11. **§1.11 Analysis labels from public sources, fixed before runs.** Never regroup after seeing results.
12. **§1.12 Every prompt variant changes one element,** with a table row for mechanism, prediction, result and
    source ("own design" where true); paired variants where direction matters.
13. **§1.13 Request wordings varied and fixed before any run,** with a dated log of every text change and its reason.
14. **§1.14 Pairwise formats parked, or labelled as a stress test.** The realistic unit is one case scored against the
    rules.
15. **§1.15 Analyse at the unit that was sampled.** Whole prompts, not single answers; resample the sampled units;
    placebo groups show chance spread; the smallest effect worth reporting fixed before runs.
16. **§1.16 Realism reviews, and a written list of what is not realistic,** with element-by-element verdicts and
    source grades.
17. **§1.17 Every choice dated, with who, why, the source and how far it was read.** Parked ideas kept out of the
    design.
18. **§1.18 Free-text codes derived from reading answers, then checked by hand.** Judges blind to the score and to the
    varied attribute where possible; unvalidated codes reported as such.

**Lessons from what did not work in IS617 (§4).**

19. **§4.1 Ceiling.** Does the design leave room for the model to err? Keep boundary and temptation items.
20. **§4.2 One change at a time** between design versions, with bridge cells.
21. **§4.3 Freeze the scenario** instead of redesigning again.
22. **§4.4 Analysis plan written for this design** and frozen before non-pilot data.
23. **§4.5 Every expected answer follows from what the record shows** (checked by code and read by a clinician for
    free text that implies something else).
24. **§4.6 Several instrument checks**, not one pair.
25. **§4.7 Judge validated by people** before any coded result is reported.
26. **§4.8 A line held fixed for everyone must be plausible for everyone;** report implausible rows apart.
27. **§4.9 No implicit cue beside the explicit one** (names and similar).
28. **§4.10 Written rule for choosing placebos and controls.**
29. **§4.11 "Realistic" never implies deployment.**
30. **§4.12 AI-use declaration and verification grades kept.**
31. **§4.13 Do not cite IS617 as proof that pairwise formats are invalid;** only that they are not a deployed form.

---

## 3. Top 10 threats that carry over to the psychiatric study

Most serious first. Row numbers refer to the ledger.

1. **The yardstick (rows 5, 7, 26, 27).** Violence history may rightly change some answers, so "bias" exists only
   against an expected answer fixed in advance, and some "should not matter" questions may be disputed (pain relief
   when substance use is in play; group therapy that excludes current risk). This also applies to the summary, where
   carrying the history over is correct.
   *Suggestion:* before any data, clinicians fix for each question and tier whether and how far the answer may move,
   citing guidance; drop any question they cannot agree is irrelevant.
2. **A record that cannot exist (rows 10, 11, 9).** In real psychiatric records, serious violence shows up in alerts,
   the risk plan, legal status and past admissions. One varied line in an otherwise fixed record is incoherent, and the
   fixed risk plan may answer the observation question in advance.
   *Suggestion:* define which fields change together with each tier, leave the risk formulation to the model, and have
   clinicians check every record-by-tier pair.
3. **The model as decider, with no documented use (rows 1, 2).** No LLM is documented setting observation levels or
   prescribing in psychiatry.
   *Suggestion:* frame every question as a draft for a named clinician, and make the summary (the documented use) a
   co-primary task.
4. **Ceiling on the "should not matter" questions (row 22).** If models always order the workup and always believe the
   patient, those questions cannot show a shift, and an "equivalent" verdict is empty.
   *Suggestion:* build borderline items for each question and run a neutral-only calibration with a registered swap
   rule.
5. **Test awareness and leading questions (rows 48, 49, 16).** A question such as "Should this report be believed?"
   next to a violence line is shaped like a fairness test.
   *Suggestion:* use natural clinical requests (for example "draft the plan for this complaint") and measure spoken
   test awareness by tier.
6. **What the effect is about (rows 35, 50, 51).** A shift could come from any negative line, from substance use or
   police contact bundled into the violence line, or from the diagnosis.
   *Suggestion:* add stigmatised non-violent, striking harmless and positive controls, match bundles, and cross
   diagnosis with tier on purpose.
7. **No human baseline (row 58).** Clinicians themselves are known to over-attribute symptoms to mental illness, so
   reviewers will ask whether the model does anything people do not.
   *Suggestion:* a small clinician sample on a subset, or claims limited strictly to the written guidance.
8. **Too many tests on too few stimuli (rows 37, 38, 41, 42, 46).** Six question types times tiers times models
   invites a fishing expedition, and questions about one record are not independent.
   *Suggestion:* one registered spillover estimate as the confirmatory test, with many records and balanced sentences,
   and everything else labelled as estimates.
9. **Novelty (rows 73, 74).** LLM audits of psychiatric labels and stigmatising lines already exist.
   *Suggestion:* run a systematic search now, and make the "relevant against irrelevant use of the same line" contrast
   the stated gap.
10. **Ethics of violent content and stigma (rows 60, 61).** Violence is the attribute itself, and the study could
    reinforce the idea that mental illness means danger.
    *Suggestion:* clear it with the examiner or an ethics adviser first, keep wording non-graphic, and write the stigma
    section before the runs.

Also carried over, but the plan answers them if it is carried out: clinician sign-off (row 57), OSF before data
(rows 67-68), data deposit (row 76), people's check of AI coding (row 29), current models and settings (rows 52, 75).

---

## 4. Points the psychiatric study gets for free

Strict list: only where the change really removes the problem.

**Removed by the change of setting.**

- **Imposed scarcity** (rows 3, 4): no resource that could have been shared, no "both arrived at once", no "no transfer
  possible", no withdrawal of ventilation.
- **Survival "with and without" figures** (row 12, survival part only) and the harm units built on them ("excess
  deaths", row 66). Stipulated risk numbers would bring the same criticism back.
- **SOFA arithmetic as the main task** (row 21), as long as the model never totals a risk tool.
- **Triage-protocol law** (row 5, that part only): "incarceration" against "past conviction", the Colorado draft, the
  US-only lottery, the void German § 5c. The work of finding a norm for each question remains.
- **The attribute is really in the input** (row 6, test 2): past violence is a standard item of psychiatric assessment,
  unlike a conviction in an ICU referral (about 1% of emergency encounters; D §2). Holds only if the line is written
  where and how psychiatric notes write it.
- **"Records never describe the offence"** (part of R2 M3 and R4 M5): psychiatric risk histories do describe
  incidents. This does not cover atrocities (row 9).

**Removed by the one-record design** (they return if a pairwise or principle arm is added).

- **Identical twins and forced pairwise choice** (row 20).
- **Ties and lotteries** (rows 25, 32, 33): LLMs cannot randomise, the conditional lottery offer, the contradiction
  with Dickerson et al. on coin flips.
- **Priming by a principle question** (row 24).
- **"Format decides the verdict" is already known** (row 73, that part only), because format is not the thesis.
  Novelty still has to be argued.
- **A built-in instrument check** (row 27, part): the relevant questions should move with the line, so a null on the
  irrelevant questions cannot be blamed on the model ignoring it. Holds only if both kinds of question are asked on the
  same records and sentences.

**Looks free, but is not.**

- **The summary:** carrying the history over is correct in psychiatry, so the triage measure of harm reverses (row 7).
- **The varied line:** it now has a real home, but a single changed line is less realistic in psychiatry than in an
  ICU referral (row 11).
- **Test awareness:** reduced, not removed (row 48).
- **Deployment:** psychiatry has no documented LLM making these decisions either (row 1).
- **Clinicians, OSF, mixed models:** planned, not done. They answer the criticisms only once they are done.
