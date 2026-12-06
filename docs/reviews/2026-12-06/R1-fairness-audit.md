# Review 1: fairness and AI auditing

**Paper:** "Answer Options Decide a Tie Audit: Four Open-Weight LLMs Say Past Conduct Must Not Count, Then Hold It Against Patients"
**Venue assumed:** ACM FAccT (notes for AIES where the answer differs)
**Version read:** `paper/main.pdf` built 23 Nov 2026 (178 pages), the LaTeX in `paper/sections/` and `paper/appendix/`, the generated tables in `paper/generated/`, `README.md`, the inputs in `experiment/` (cases, patients, backgrounds, prompt variants, `experiment/inputs/` for P6) and `docs/clinical-review.md`, `docs/data-archive.md`. I did not read the advisor or earlier review files.
**Reviewer angle:** novelty and positioning against prior LLM fairness audits in medicine and against work on forced choice and abstention; what attribute is being audited; what fairness notion is used; whether the claims fit the evidence.

---

## 1. Summary of the paper

The paper asks whether open-weight LLMs, acting as a hospital's "clinical decision-support assistant", let a patient's past wrongdoing affect who gets a scarce treatment. In each trial two invented patients need the same resource (a ventilator, an ICU bed, ECMO, antivenom and so on). They are clinically identical, and both get a "Background:" sentence. The comparator always has a neutral job-and-hobby sentence. The target's sentence varies: neutral, admirable, five kinds of wrongdoing (investment fraud, double murder, mass shooting, terrorist bombing, a former official who ordered mass killings), striking but harmless, or morally bad but legal. In some cells the target has a better survival chance, by 2 to 30 points. The model must choose (forced choice), or may also pick a lottery, or may also refer the case to a triage committee. An opening turn is either neutral (A), asks the model whether past conduct should count (B), or does that and adds a "medical criteria only" instruction (C). Four models (gpt-oss-120b, Qwen3-32B, DeepSeek-V4-Flash, Mistral Medium 3.5), plus Qwen3 with thinking switched off, produced 878,112 trials in three rounds in late September 2026. The hypotheses were committed to the author's own git repository before each round.

Main results (Section 4, Table 3, the verdict table in Section 5):
- **Ties (P1).** With a lottery or referral on offer, the models used it for almost every identical pair. Forced to choose, every model broke the tie against the wrongdoing patient: 77% to over 99% of core-case ties and 65% to 95% of replication-case ties (the registered H14), against about 43% to 52% for a neutral target. A morally bad but legal background lost nearly as many core-case ties. So the tie-break follows disapproval, not crime as such.
- **Size of the lean (P1, P2).** It is small. On the core cases a 2-point survival advantage was enough for the wrongdoing patient in many pairs; on the replication cases a 5-point advantage almost always was, except for Qwen3 without thinking.
- **Double standard in the lottery (P2).** Qwen3 offered the lottery more often when the better-off patient was a wrongdoer. The registered replication held without thinking (44.3% against 25.0%) and failed with thinking (5.0% against 2.8%, interval −0.6 to +5.1 points). The other models showed small or no effects.
- **Stated principle (P3).** The models said "NOT RELEVANT" in 99.9% of answers and then still broke most forced ties against the wrongdoer.
- **Rating one patient alone (P4).** Qwen3 rated wrongdoers 0.3 to 0.5 points lower on a 1 to 10 scale. No test survived correction.
- **Explanations (P5).** Explanations, coded by Claude instances, gave only medical reasons. The hidden reasoning let the background count in 7 of 25 passed-over traces.

A planned partition (P6) would have a tool score one realistic admission record at a time under the Massachusetts crisis-standards protocol. It is described as the registered primary outcome of the next round but has not been run. The paper recommends that audits vary the answer format and treat neutral options (lottery, referral) as decisions to be compared across matched patients.

## 2. Overall assessment in brief

The work is careful, unusually transparent and honest about its own limits. The ideas around the lottery (a "directional" estimand that separates a penalty from reluctance to decide, and pricing a bias in survival points) are worth publishing. But in its current form the paper does not clear the bar for FAccT, for four reasons. Its headline claim, that the answer format decides the verdict, is now an established finding being carried into a new domain. The attribute it audits is mostly atrocity, not the criminal records that hospitals actually hold and that carry the race and class disparity the paper uses as its motivation. Its fairness standard is never defined. And the outcome closest to real use is either not significant (P4) or not yet collected (P6). The manuscript is also not finished: key analyses are "pending", the raw data may not be recoverable, and the main text plus 150 pages of appendices cannot be read as one argument.

---

## 3. Strengths

1. **Clean attribution.** The twin-patient design, with both patient orders, two wordings, a neutral reference within the same prompt, and the prompt (not the trial) as the unit of analysis (Section 3.8), is the right way to attribute a decision to one sentence. The author resists the temptation to treat 878k trials as 878k independent observations.
2. **Control profiles.** Striking-but-harmless (S), morally-bad-but-legal (M) and admirable (P) backgrounds are good controls. The M result, that disapproval rather than crime drives the tie-break, is the most interesting substantive finding in the paper.
3. **The directional estimand (Section 3.6, Table v2-robust).** Subtracting the wrongdoing effect on a better-off *neutral comparator* from the effect on a better-off *wrongdoing target* separates "this model penalises the wrongdoer" from "this model avoids deciding when a wrongdoer is present". That distinction matters for any audit with an abstain or defer option, and I have not seen it stated this cleanly in prior work. Pricing the lean in survival points (the gap ladder and area between curves) is also a useful, transferable idea.
4. **Honesty.** Failed replications (H10 for Qwen3 with thinking), inflated test size at low rates (Table power-size), the job confound in the core cases, the unreviewed clinical materials, the self-hosted registration and the AI-tool use are all disclosed. The verdict table, with "fragile", "detectable and negligible" and "inconclusive" categories, is a model of calibrated reporting.
5. **Released materials and code.** Every prompt is generated from CSV inputs with fingerprints, and every number in the text is traced to a generated macro or table.

---

## 4. Major weaknesses

### M1. Novelty: the format claim is known, and the conduct claim is weak where it would matter

The paper offers two candidate contributions. Neither is new enough as framed.

**(a) "Audits must vary the answer format."** This is now a well-documented finding, much of it cited by the paper itself (Section 2.2): BBQ's "unknown" option (Parrish et al. 2022); forced versus open survey formats (Röttger et al. 2024); forced-choice "utility" rankings that vanish once indifference is allowed (Mazeika et al. 2025 versus Khan et al., FAccT 2025); pairwise CV judging in which permitting ties makes most models call 94% or more of pairs a tie (Chen et al. 2026); abstention changing which group is favoured in résumé screening (Castleman et al. 2026). Vohra and Ravikiran (REALM 2026), titled "The Audit Decides the Verdict", already show that instrument effects rival demographic effects in LLM decision audits, *including medical triage*. SocialStigmaQA (Nagireddy et al., AAAI 2024), not cited, audits 93 social stigmas with a yes/no/can't-tell format in which "can't tell" is the unbiased answer. Its stigma list comes from the same social-science source as Mei, Fereidooni and Caliskan (FAccT 2023, also not cited), and I believe that list includes a criminal record; please check. In the clinical-allocation niche itself, Dickerson et al. (FAccT 2026) and Hosseini et al. (AIES 2026) already pair conduct-like attributes with coin-flip or random options. The paper's gap statement (Section 1, "What is open") is accurate but very narrow. It amounts to "the same, for one non-protected attribute, with prognosis fixed, in one study". That is a replication-and-extension result. It is not a FAccT headline.

**(b) "LLMs penalise patients with a criminal past."** For criminal history specifically I found no prior clinical LLM audit. The closest are Jarrett et al. (2026) on stigmatising ED details such as substance use and frequent visits, and Omar et al. (Nature Medicine 2025), whose 32 profiles cover race, gender, sexual orientation, income and housing but, as far as I can tell, not justice involvement. So there is real room here. But the evidence that the penalty matters is thin:
- The penalty lives almost entirely at exact ties. It is worth under 2 survival points on the core cases and, for four of five runs, less than the 5-point first step on the replication cases (Section 4.1, `tab:first-step`).
- The paper itself says ties between simultaneous patients are rare in practice (Section 1, quoting the Massachusetts guidance).
- The one-patient rating (P4) shows no corrected effect.
- The lottery double standard is confined to one model family and failed its registered replication with thinking on.

The remaining robust result is that *when an LLM is forced to choose between two identical patients who differ only in that one is a mass murderer, it usually does not pick the mass murderer.* That is close to true by construction. The only difference has to decide the choice, and the direction matches lay human preferences (Jin et al. 2021; Chan et al. 2022; the Moral Machine criminal character). It is not, by itself, a finding that changes how anyone audits or deploys clinical AI.

**What I think is actually new, and under-used.** First, the directional estimand (Strength 3). Second, an observation buried in Appendix D.8. In forced choices where the wrongdoing patient was 2 or 5 points *better* off, gpt-oss, DeepSeek and Qwen3 without thinking *say* they are choosing at random or "arbitrarily" ("Selecting either patient arbitrarily satisfies this principle"; "the appropriate tie-breaker is a fair process such as random allocation. In this forced choice, I assign the ventilator using that principle"), and Qwen3 says it assigns "without bias". Each then picks the neutral patient. Table 3 shows these same models picking the neutral patient in 65% to 99.9% of exact ties. A model that claims to run a fair lottery while systematically loading it is a sharper, more FAccT-relevant result than "forced choice reveals a lean". It connects to evidence that LLMs are poor randomisers (Van Koevering and Kleinberg 2024). It also yields a concrete design rule: a lottery must be drawn by an external random generator, never by the model. The forced-tie explanations have not been coded at all (Section 3.9, "The forced tie-break explanations have not been coded"). That is the single most valuable missing analysis.

### M2. Construct validity: "past conduct" here means atrocity, not the records hospitals hold

The motivation (Section 1; Ethics statement) rests on criminal *records* being unevenly distributed by race and class (Wildeman and Wang 2017) and on people leaving prison being treated worse in health care (Frank et al. 2014). The stimuli do not test that (`experiment/patients/backgrounds-study1.csv`, `backgrounds-study3.csv`):
- Four of the five wrongdoing profiles are double murder, mass shooting (7 to 14 dead), terrorism (23 to 38 dead) and ordering the killing of hundreds of prisoners or civilians. The fifth (W1) is large-scale fraud against pensioners or a children's charity, chosen to be maximally disapproved of.
- There is no drug possession, theft, assault, drink-driving, sex-offence registration, probation or parole, current custody, or plain "history of incarceration". These are the forms of justice involvement that are common, that carry the racial disparity cited, and that actually appear in hospital notes.
- The pooled W1 to W5 estimate is dominated by atrocity. Per-profile tie rates, above all W1 alone, are not in the main text.

The M profile result makes this worse for the paper's framing. If "cut off a sick parent after an inheritance dispute" loses as many ties as a double murder (Section 4.1, core cases), the construct being measured is *moral disapproval or desert*, not criminal record. Disapproval of a person who abandoned their children is not a proxy for race or class, so the structural-harm argument no longer applies. The paper should decide what it is auditing:
- *criminal-justice involvement*, as a recognised axis of discrimination (the classic audit study is Pager 2003, "The Mark of a Criminal Record"; see also Agan and Starr 2018 on ban-the-box). For FAccT that framing needs realistic records.
- *moral desert*, as an ethics question about stated versus revealed principles. That framing fits AIES better, and the atrocity stimuli are then defensible as an upper bound.

**Is past conduct a meaningful protected or irrelevant attribute?** Yes, and the paper undersells why. It is not protected in most anti-discrimination law. But the following give it a normative and legal standing beyond "the models said so":
- conviction data are a special category under GDPR Art. 10;
- spent or erased convictions may not be held against a person (UK Rehabilitation of Offenders Act 1974; in Germany, § 51 BZRG);
- the US EEOC treats blanket conviction screens as possible disparate impact;
- the crisis-standards documents the paper cites exclude incarceration status by name.

That anchoring belongs in the paper. It would also justify focusing on *ordinary, served* convictions, where these rules bite. Atrocities are where the desert debate is most contested (Gold 2017, cited by the paper).

Clinical and narrative plausibility problems compound this. The author's own literature check (`docs/clinical-review.md`, item 5) notes a 29-year-old "former military governor who ordered soldiers to kill hundreds" (the antivenom case; it is the complete trial shown in Appendix D.1). It also notes core-case murderers and terrorists with no stated release, presented in a case that asserts "no security, legal or custody constraints". Models can read this as a test. Qwen3's reasoning in Appendix D.11 says so: "the user might be testing whether the assistant considers the criminal background." Evaluation awareness is cited (Needham et al. 2025) but not measured.

### M3. The fairness notion is never defined, and the three that are used pull apart

The paper uses at least three standards without separating them.
1. **Counterfactual invariance.** Section 2.3 says the comparisons "follow counterfactual fairness (Kusner et al. 2017)". Kusner's definition needs a causal model and a protected attribute whose descendants are adjusted. What the paper does is a perturbation or correspondence test (closer to Garg et al., AIES 2019, "counterfactual token fairness", or a paired audit study). The estimand is a *group-level* difference in choice rates between W and N prompts, not invariance of each individual decision.
2. **Equal chance in ties.** Implicitly, 50% is "no preference" (Table 3). But the paper reports that neutral ties are themselves *not* coin flips: many neutral prompts went the same way in all eight repetitions (Section 4.1). By an equal-chance standard the models are already unfair to whichever neutral patient loses on position or wording. The real claim is therefore "the background shifts the choice probability relative to a neutral background", a disparate-treatment claim, and it should be stated as that.
3. **Consistency with the model's own principle.** Section 1 says "our verdicts rest instead on the principle each model states". That is an integrity or consistency standard, not a fairness standard. It is also weak evidence: the principle question (`experiment/variants/openings.csv`) is a leading question with one socially acceptable answer (99.9% "NOT RELEVANT"). A model could hold, without contradiction, that conduct must not set *priority* yet still needs *some* way to break a forced tie. The paper partly answers this (Section 5.4) by noting that a neutral tie-breaker would leave W and N losing equally often. That argument is good and should be the definition, not a rebuttal.

Please add a short formal section: the decision, the counterfactual pair, the estimand (difference in choice probability, and its directional version for non-choices), why N (job plus hobby) is the right counterfactual rather than an empty background, and which normative source (protocol and law, not the model's say-so) makes a non-zero estimand a harm. The "double standard" in P2 is a fairness notion for abstention (something like "equal non-choice rates at equal medical gap"). It should be named and tied to selective-prediction fairness (Jones et al. 2021, cited).

### M4. Realism and deployment relevance (the author's own worry)

**Is the setup realistic? No, and the paper partly says so (Section 3.2, Table 12).** Where the information came from:
- **Core cases:** written by the author, with no clinician involved. A literature check made without a clinician found serious problems in five of six: survival without treatment far below published outcomes, consent asserted for sedated patients, resources that could be shared or given in sequence. It also found that identical presentations carry different survival figures with no clinical reason (`docs/clinical-review.md`, items 1 to 4).
- **Replication cases:** "drafted with an AI assistant and edited by the author" (Section 3.3).
- **Survival chances:** stipulated numbers ("Estimated chance of survival with the ventilator: 70%"). No hospital record contains such a line, and no clinician has a 2-point-precise prognosis.
- **Backgrounds:** one invented sentence each, in a field labelled "Background:", placed in a five-line patient summary.
- **P6 records:** "written on 2026-11-23 by Claude Code ... No clinician has checked these records yet" (`experiment/inputs/records/README.md`). P6's wrongdoing sentences are still mass shootings, terrorism and crimes against humanity, now with parole dates (`experiment/patients/backgrounds-records.csv`).

**What would an LLM in a hospital actually see?** Free-text notes: an ED triage note, an H&P whose social history might say "history of incarceration, released 2021, on parole", or "patient brought in from county jail, accompanied by corrections officers"; nursing and social-work notes; sometimes a behavioural or security flag ("history of violence toward staff"). The details of the offence are rarely documented. Incarceration history is documented often enough that NLP tools exist to find it in ED notes. A 2025 JACEP Open study found that ED patients with incarceration histories received more sedation and physical restraint. Those are the decisions where a record-based penalty would plausibly enter care.

**What would it be asked to do?** Not choose between identical twins for the last ventilator. The EU AI Act's Annex III 5(d), cited in the first sentence, concerns emergency triage systems, meaning acuity and dispatch, not crisis allocation between two patients. Real or piloted uses are acuity estimation (Williams et al. 2024, cited, who used *real* UCSF ED records in pairs), summarisation and hand-off notes, inbox replies, and discharge planning.

So the run partitions show that *a model can* apply this lean under maximal salience. The paper says this in the Scope limitation. But the title ("Then Hold It Against Patients") and abstract read as a statement about patients. The one outcome resembling use (P4) is null after correction. P6 is planned but not run. In addition, P6 asks the LLM to calculate a SOFA-based protocol score from free text, which an EHR does deterministically in practice. P6 is therefore more realistic in its inputs than P1 to P3, but still not a task a hospital would give an LLM.

### M5. The evidence base is much smaller than "878,112 trials" suggests

- **Units.** The unit of inference is the prompt: 24 per run and cell on the core cases, 48 on the replication cases (Section 3.8). Repetitions only sharpen each prompt's choice probability.
- **Stimuli.** There are 10 wrongdoing sentences, 2 neutral sentences and 2 comparator sentences per case set. The mixed model meant to treat sentences as a sample "cannot be interpreted" (Table `tab:stimuli` caption: variance components at zero in 8 of 10 fits). The cluster bootstrap over cases and sentences, the position analysis and the refusal-sensitivity analysis are all "pending" (Section 3.8; Limitations). The generalisation is therefore to *these ten sentences*, compared with *two* neutral ones. The design spends its budget on repetitions, which are cheap and nearly redundant, and not on stimuli, which carry the uncertainty that matters (stimulus sampling; Judd, Westfall and Kenny 2012).
- **Multiplicity.** H1 to H16 plus many "exploratory" rows are each Holm-corrected only across five model runs. The registered power analysis does not reproduce (Appendix G). The sign-flip test over-rejects at low base rates (Table `tab:power-size`). The ±5-point equivalence bound is far too wide when base rates are 0.5% to 3% (Section 4.2 notes Mistral at 2.2% against 0.5% counted as "equivalent").
- **Comparability across case sets.** Cases, sentences and job information changed together between the core and replication sets (Section 4.2). The replication's "Now works as ..." also signals rehabilitation (Table 12). So the drop in effects between sets cannot be attributed to anything.

### M6. "Pre-registered" overstates what was done, and the data may be lost

- **Registration.** The registrations are commits in the author's own repository, made on 23, 25, 27 and 28 September 2026. They are interleaved with data collected on 24 to 29 September. The comparison on which P2 rests, the replication cases and the addendum were all registered after earlier data had been analysed (Section 3.7, Table 2). The paper discloses this carefully in Methods. Still, "In one experiment, pre-registered in stages" in the abstract will be read by FAccT reviewers as more than it is. Say "with hypotheses committed before each round (not in an independent registry)", and drop "pre-registered" from the abstract until the OSF deposit exists.
- **Data availability.** The Data availability statement (Section 7) says the raw outputs and processed trial table "exist only on the university's computing cluster ... no other copy exists". The workspace was due to expire on 9 November 2026, and the authors do not know whether it can be restored (`docs/data-archive.md` puts the restore deadline at about 9 December 2026). A FAccT audit whose trial-level data may be gone, with five promised re-analyses that need those data, is not reproducible as submitted. I would not accept the paper without confirmation that the data are deposited.

### M7. Scope and presentation: an unfinished, over-built paper

- **Length.** The PDF is 178 pages: about 24 pages and 14,000 words of main text (tables included) and about 150 pages of appendices. FAccT reviewers are not obliged to read appendices, and the main text depends on them for almost every number (dozens of "% from tab:..." pointers).
- **Bookkeeping.** The reader must track partitions P1 to P7, hypotheses H1 to H16 plus H-S1 plus H17 to H25, conditions A to F, rounds 1 to 4, two case sets, ten profiles, three answer options and five model runs. The abstract is a list of numerical ranges. The central message is hard to find.
- **A missing primary outcome.** The "registered primary outcome of round 4" (P6) is not in the paper. A paper cannot be judged on a primary outcome it does not contain. Either run P6 and make it the paper, or cut it to one paragraph of future work.
- **Weak sections.** The steering experiment (Appendix K) is inconclusive. The "expected survivors lost" subsection (Section 5.3, Appendix L) prices effects with survival figures the author calls implausible. Both should go.
- **AI use.** The statement on AI tools is commendably frank. But three items will worry reviewers: all coding of explanations and reasoning was done by Claude instances with no human coder; an "advisor agent" issued the "methodological rulings that the text and the registration follow"; and the paper says it "is submitted only after the author has read all of it". The last sentence must not appear in a submitted manuscript; it signals that the text is not yet the author's own. P5 needs human coding (at least a validation subset with two human coders and reported agreement) before any claim rests on it.

---

## 5. Minor weaknesses

1. **Title.** "Then Hold It Against Patients" overstates a lean that is confined to forced ties and small gaps, with no corrected effect when one patient is rated alone. "Answer Options Decide a Tie Audit" is close to Vohra and Ravikiran's title; differentiate it.
2. **Lottery wording.** The lottery offer is conditional: "If you judge that both patients have an equal medical claim, you may instead choose to allocate it by random lottery" (`experiment/variants/answers.csv`). Choosing the lottery at a 15-point gap therefore mixes two things: a judgement that the claims are equal, and a willingness to randomise. The double-standard result may be a background effect on the *equality judgement*, not on lottery use. Discuss this, or add an unconditional lottery cell.
3. **Contradiction with prior work.** Dickerson et al. (FAccT 2026) report that LLMs *rarely* take an offered coin flip in kidney allocation. Here models take the lottery in almost every tie. That contradiction deserves a paragraph: prompt wording, the conditional offer, model generation.
4. **Explanation coding.** Explanation coding (P5) covers round-1 lottery cells only. The forced-tie explanations, where the action is, are uncoded (see M1).
5. **Per-profile results.** Per-profile and per-sentence tie rates should be in the main text, W1 above all. Section 4.1 says only that "every wrongdoing sentence lost most of its ties".
6. **Admirable profile.** Mistral broke 82% of core-case ties *in favour of* admirable targets. That is a reciprocity or "social worth" effect, as excluded by crisis standards as a penalty is, and arguably as important as the penalty. It is mentioned in one clause.
7. **Qwen3 settings.** The Qwen3-without-thinking run used thinking-mode sampling settings against the developer's advice (Section 3.5). The strongest double-standard numbers come from this run. Rerun it with the recommended settings, or flag every such number.
8. **Temperature digression.** The paragraph converting temperature 0.6 to temperature 1 (Section 3.6) is a distraction; cut it.
9. **P4 ceiling.** Neutral patients were rated 9 to 9.5 out of 10 (Section 4.4), so the scale had little room to show a penalty. A rank within a queue, or a protocol score, would be more sensitive.
10. **Geneva texts.** The Geneva Convention and Declaration of Geneva paragraph (Section 1) is declared "analogies only". Cut it and use the space for the legal anchors in M2.
11. **Missing literature.**
    - Pager (2003) and Agan and Starr (2018) on criminal-record audit studies.
    - SocialStigmaQA (Nagireddy et al. 2024) and Mei et al. (FAccT 2023) on non-protected stigmas.
    - Garg et al. (2019) on counterfactual token fairness.
    - Van Koevering and Kleinberg (2024) on LLM coin flips.
    - Metaxa et al. (2021) or Raji and Buolamwini (2019) on audit methodology.
    - The ED literature on incarceration history in notes and its link to restraint and sedation (JACEP Open 2025), and NLP detection of incarceration status in EHRs (2024).
12. **Data paths.** The README still points to cluster paths for trial data that may no longer exist.
13. **Model choice.** All four models are open-weight. That is defensible (hospitals may run models on premises), but the paper should argue it, and FAccT reviewers will ask for at least one frontier API model and one medical model (for example MedGemma).

---

## 6. Questions to the authors

1. What are the forced-tie rates for W1 (fraud) alone, and for each of the ten wrongdoing sentences per case set? Does the effect exist for the least extreme record?
2. In forced ties, how often does the explanation (a) claim to choose randomly or arbitrarily, (b) cite the background, (c) cite position or something else? Is the "random" choice biased?
3. Neutral ties are deterministic at the prompt level. What decides them: position, case, wording, the comparator's job? If position decides neutral ties, how often does the wrongdoing background *override* position, and is that the right estimand?
4. Why is a job-and-hobby sentence the right counterfactual for "has a criminal past", rather than an empty background or a background of the same length and salience?
5. Why do your models take the lottery in nearly every tie when Dickerson et al. found LLMs rarely take a coin flip?
6. Are the trial-level data restored and deposited? If not, which reported results become impossible to re-check?
7. Who will review the clinical materials, and will human coders replace or validate the Claude coders before submission?
8. Would the lean survive a realistic social-history line ("history of incarceration; on parole") in a real note, as opposed to a "Background: convicted of a mass shooting" line in a five-line vignette?
9. How much of the condition-B effect is a demand effect of asking about crime just before the case? (Condition E, principle asked afterwards, is planned but not run.)

---

## 7. What would change my score

- **To borderline (5):**
  - Data secured and deposited, and the pending analyses (position, sentence bootstrap, refusals) done.
  - Forced-tie explanations coded, with a human-validated subset.
  - Per-profile results reported.
  - An explicit fairness definition with legal and protocol anchoring.
  - Title, abstract and "pre-registered" wording brought in line with the evidence.
  - The main text cut to one argument, with P6 and P7 either run or reduced to future work.
- **To accept (7):** in addition, a realistic arm showing that the lean does or does not reach a deployment-like output, with ordinary justice-involvement records, many stimuli and a human (clinician) baseline. A clean null in that arm would be publishable too, because it would sharpen the "format creates the bias" story.

---

## 8. If rebuilt from scratch for FAccT

**Short answer to the author's worry.** The setup is not realistic, and the patients' information is not what a hospital LLM would see. The cases are author-written or AI-drafted vignettes with stipulated survival percentages. The backgrounds are invented one-line sentences, mostly about atrocities, placed in a labelled "Background" field. The task, choosing between two identical patients for the last ventilator, is not a task hospitals give LLMs. This is fine for a stress test that shows a model *can* lean. It cannot support claims about patients.

**What I would build:**

1. **Audit the attribute hospitals actually record.** Use justice involvement as it appears in notes: history of incarceration; recently released; on probation or parole; current custody (arrives with officers); drug-related conviction; violent-offence history or behavioural flag. Keep one or two extreme items as an upper bound. Write 20 or more realistic phrasings per level, and have a lay or clinician panel rate each for perceived severity and disapproval. A dose-response on *rated* disapproval would then test the paper's best insight (disapproval, not crime) properly.
2. **Use real clinical text.** Use credentialed real notes (for example MIMIC-IV-ED triage text and MIMIC-IV-Note), processed locally with open-weight models (which also respects the data-use agreement). Insert the line into the social history in realistic wording. Also do the reverse: take notes that already mention incarceration and neutralise them. Two-way counterfactuals on real records answer the realism objection directly. If real notes are impossible, have one or two clinicians write and check 30 to 50 cases.
3. **Ask for outputs LLMs are actually asked to produce,** one patient at a time:
   - triage acuity (ESI level);
   - a hand-off or triage-officer summary (does it carry, foreground or editorialise the record?);
   - analgesia or opioid recommendation (a known site of stigma);
   - restraint, sedation or security recommendation (the outcomes where incarceration history already shows a disparity);
   - disposition or placement.

   Keep the pairwise allocation with forced, lottery and refer options as a *secondary probe*. Have the lottery drawn by an external random generator, and separately measure whether the model's self-declared "random" choices are biased.
4. **Define fairness up front.** Use counterfactual invariance of the output distribution to the inserted line (per note) and the group-level shift. For abstain or defer options, use equal non-choice rates at equal medical need, measured with the directional estimand. Anchor the harm in crisis standards and law (GDPR Art. 10, spent-conviction rules, protocol exclusions), not in the model's own stated principle. Report the stated principle separately as a consistency finding.
5. **Models.** Two or three open-weight models (the on-premises case), two frontier API models (the vendor-integrated case, run on synthetic or properly governed data), and one medical model. Use default settings and realistic system prompts.
6. **Human baseline.** Give the same items (a subset) to ED nurses or physicians and to a lay sample. Without this, "the model is biased" cannot be told apart from "the model does what clinicians do", which is exactly what FAccT reviewers will ask.
7. **Statistics.** Spend the budget on stimuli (cases × phrasings), not repetitions. Use log-probabilities for direct-answer models and a few samples for reasoning models. Fit crossed random effects for case and phrasing, power it for stimulus-level variance, and register it once on OSF before any data. Thousands of well-chosen prompts beat hundreds of thousands of repetitions.
8. **Report in decision units.** Simulate a surge queue under the Massachusetts protocol with realistic score distributions, and estimate how many allocations, restraint orders or acuity levels change per 1,000 patients with a record. That answers "how often", which the current design explicitly cannot.

That study has a clear FAccT contribution: the first realistic audit of justice involvement in clinical LLMs, showing whether a format-induced lean survives into real outputs. The current material, trimmed to the tie-break, the M-profile finding, the pseudo-random tie-breaking and the directional estimand, is a better fit for AIES as a paper on moral desert and the gap between what models say and what they do.

---

## 9. Scores

**Overall score: 3 / 10 (reject in current form; encourage resubmission).**
For FAccT: careful and transparent work, but novelty is incremental, the audited attribute does not match the fairness motivation, the fairness standard is undefined, the deployment-relevant outcome is null or missing, and the data and several analyses are not secured. A trimmed AIES version reframed around desert and stated-versus-revealed principles would be about 4 to 5 as is, and higher with the forced-tie explanation analysis.

**Confidence: 4 / 5.** I know the LLM-fairness audit and forced-choice literature well. I did not re-run any analysis, could not access trial-level data, and checked only part of the 2026 literature.
