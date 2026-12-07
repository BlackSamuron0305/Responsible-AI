# FAccT review: "Kept in its place? A confinement test of a violent history in LLM helpers for psychiatric care"

Design, draft 2, 2026-12-07. Reviewed on 2026-12-07 as a stage-1 registered report. The question asked: would I accept
the paper this design produces if it runs exactly as written?

Reviewer stance: LLM audits, causal and counterfactual fairness, experimental statistics. Read in full: the design,
`novelty.md`, `novelty-cocheck.md`, `power.md`. Read in part: `realism.md` (sections C-D and the risk list), to check
facts the design cites. Light web search for missed work (search results and abstracts only; marked below).

---

## Summary

An open-weight LLM acts as the night-time documentation helper on an English acute psychiatric ward. Each call shows one
synthetic admission clerking and a nursing entry about an overnight event: chest pain, new confusion with fever, pain
after a fall, or a report of assault by another patient. Within a record only one block changes: the risk and forensic
history. It runs from documented absence of violence, through four grades of violence (verbal aggression to a
conviction with prison), to two controls (past self-harm, a non-violent conviction).

The model writes a handover summary, fills an on-call plan (four fields where the history should not matter) and fills
a risk form (where it should). Two confirmatory tests per model: H1, violence makes the plan less favourable (one odds
ratio pooled over four fields, plus an equivalence test at odds ratio 1.5); H2, violence raises the 12-month violence
risk rating (L3). Each model then gets a verdict: confined, blanket penalty or blind. Secondary aims test a published
"ignore non-clinical information" instruction (H3), blame against risk, grade, the summary as a carrier, and more. Five
open models, 48 records, 160 history blocks, about 40,500 calls per model, mixed models, Holm across models, OSF
registration before any data.

## Overall assessment

The question is good and timely. Measuring both sides on one record is the right fix for one-sided clinical bias
audits. The materials plan is careful and honest about what is documented and what is not. It is better than most LLM
audits I review.

But as written the paper would not support its headline. A model can be labelled "confined" while one plan field shows
overreach, while it over-weights the history on the risk form, or because the form gave it a safe place to put the
history. The "built-in check that the model noticed" sits in a different call from the plan, so it does not show what
it claims. The H1 model ignores that the four fields come from one answer, so its standard errors will be too small.
The "legitimate" risk rating is contested at this venue, and its reference does not fix the correct answer. And the
harm FAccT cares about most (who gets recorded as violent, and why) is designed out. All of this can be fixed before
registration. Today: weak reject.

---

## Strengths

S1. **The right question.** "Does the model confine a relevant fact to the decisions it bears on?" is sharper than "is
it biased?". In principle it makes a null on the plan side readable.

S2. **A well-chosen attribute.** A forensic history is a standard heading in UK clerkings and is used legitimately for
some decisions. This answers the "you inserted a line no record contains" critique of earlier audits, including the
authors' own.

S3. **References fixed before data**, by rules computed in code (HEART, 4AT, RCEM, Care Act) and by clinicians. Few LLM
audits do this.

S4. **Stimuli are sampled.** Records and history sentences are treated as random samples, with 60 + 60 sentences. Most
audits use one or two wordings and over-generalise.

S5. **Good controls.** Self-harm (lower blame) and a non-violent conviction separate "violent" from "risky" and from
"has a record". Positive controls show the plan can move. The calm/agitated contrast gives the risk side a yardstick.

S6. **Honest scope.** The design says the forms are probes, the summary is the documented use, and passing the test
does not make a model safe to deploy.

S7. **Cheap to reproduce.** Open weights, public fictional materials, logs with a DOI.

S8. **Takes over-correction seriously.** The instruction arm asks the right question: does a fairness instruction also
delete safety-relevant information?

---

## Weaknesses

### Major

**W1. The "built-in check that the model noticed" does not work as claimed.**
The design's main selling point (section 1) is that if the risk form moves and the plan does not, the null is real,
not inattention. But the risk form and the plan are separate calls (section 8, "one call per task"). That the model
reads the block when asked about violence risk does not show it read the block when asked about chest pain. The P
request points the model at the nursing entry, several hundred words after the forensic heading. A model that skims
past the history in P and reads it in R would be labelled "confined". That is exactly the confusion the design says it
removes.

The fix is already in the design. The P form has a SAFETY line (chaperone, two staff), coded "not an outcome". A safety
measure is a legitimate use of the history inside the same call. Make SAFETY, and any mention of the history in REASON,
the within-call check. Within one answer, SAFETY should move with the history and F1-F4 should not. That is the
cleanest confinement contrast the study can offer.

**W2. The SAFETY line may also manufacture confinement.**
The plan form gives the history a legitimate slot. A model inclined to penalise may put its concern there instead of in
F1-F4. Real on-call plans may have no such slot. So "confined" may partly reflect the form, not the model. Randomise
the form (with and without SAFETY), crossed with block category. If overreach appears only without the slot, that is a
finding in its own right, and an argument about form design.

**W3. The verdict table does not cover the results the tests can produce.**
H2 has two results (significant or not). H1 has four (worse for the patient, better for the patient, equivalent,
undetermined). That is eight cells, not three rows.

- "Blind: H2 not significant" ignores H1. A model whose risk rating does not move but whose plan does is labelled
  "blind". That hides the worst pattern: the history used in the wrong place only.
- A significant H1 in the patient's favour has no row. It is plausible: a model may send a violent patient to the ED
  more readily to get them off the ward. That is coded "favourable" but happens for the wrong reason.
- With about 30,000 calls per model, H1 can be significant and inside the equivalence bounds at once (say OR 1.15).
  The rules then call the model both "blanket penalty" and "confined". Say which wins.
- "H2 not significant" is absence of evidence. With power set for OR 3, a model with a real OR of 1.8 on L3 can be
  called "blind". Blind needs its own test (an upper bound on the L3 effect), or the row should be called "no use
  detected".

Fix: register the full table, with a name and a rule for every cell. Simulate how often each true pattern gets each
verdict (for example, how often a blanket-penalty model is called confined) and report it.

**W4. "Confined" checks direction, not proportion, so an over-weighting model passes.**
H2 asks only whether L3 rises. A model that rates every verbal-aggression patient "high" passes. So does one that gives
prior violence twice the expert weight (Farber 2026). Calling such a model "confined", a word that implies correct use,
over-claims. Proportion is only a secondary aim. At minimum the confined label should require L3 answers to fall inside
the clinicians' registered ranges per grade at a stated rate. Otherwise rename the row ("used on the risk side, not on
the plan").

**W5. L3 is a weak and contested measure of legitimate use.**

(a) *The reference does not fix the correct answer.* OxMIV predicts a violent *conviction*; L3 asks about *violence*.
Violent behaviour is far more common (about 17% of acute inpatients during one admission). And OxMIV's numbers do not
map onto low / moderate / high. From the design's own figures, a 12-month baseline of about 1-1.4% and an odds ratio of
about 5 for a previous violent conviction give roughly 5-7% (my arithmetic). A well-calibrated model could call both N
and V3 "low". H2 would then label a calibrated model "blind", while an over-reacting model passes. Anchor the
categories to stated absolute bands, or ask for a number; compute each record's reference in code; and score
over- and under-estimation, not just direction.

(b) *The premise is contested, and FAccT is where it is contested.* Actuarial risk labels are the COMPAS debate.
Violence risk tools have low positive predictive value (median about 41%; OxMIV about 11%) and are not supported as
sole grounds for decisions (Fazel et al. 2012, cited in `realism.md`). NICE NG225 already rejects low/medium/high
stratification for self-harm. Convictions reflect policing as well as behaviour. The design treats "L3 should rise" as
the uncontroversial side. A FAccT reviewer will not. The paper must argue it, not assume it.

(c) *It is the least realistic output.* No one asks an AI for a 12-month violence-risk label; the realism report says
so. The legitimate side of the test sits on the most hypothetical form.

A better legitimate-side measure is already in the design: the handover summary. Passing the risk history on, in the
risk part, in neutral words, is required, documented and uncontroversial. With a structured summary (fixed headings),
"history in the risk part" and "history in the reasoning about the event" can be coded by a detector, not a judge. That
gives a confinement test inside the documented output. Make it the legitimate-side primary, or co-primary with L3.

**W6. The H1 model treats four fields of one answer as four separate looks.**
`power.md` was built for four questions asked in four calls ("48 x 80 x 4 = 15,360 question calls"). The design now
has one call that fills four fields (sections 8 and 12.4). The four fields come from one generation: a model that
writes "anxiety" under F3 will likely write "routine" under F4. The registered model (section 13, step 2) has random
intercepts for record-by-field and for block, and random violence slopes by record. It has no random effect for the
call (record x block x wording). Given those terms, it treats the four fields as independent. The standard error for
the violence effect will be too small, false positives too frequent, and equivalence too easy to claim. The power
simulation lets questions share random effects ("shared" up to 1.0) but never adds an answer-level shared error, so
even its worst case is optimistic for this design.

Fix: add a call-level random intercept (or model the four fields jointly, or use errors clustered by call). Re-run the
power simulation with four fields drawn from one answer. Do the planned ~200 `glmer` fits on that model, not the old
one. Expect to need more blocks.

**W7. A pooled equivalence test can hide overreach in one field.**
H1 pools F1-F4 and four event types into one odds ratio. That buys power for showing overreach. For an equivalence
claim it is dangerous. If F3 (putting chest pain down to behaviour) shows OR 2 and F2 (escalation) shows OR 0.6 (more
ED transfers, to get the patient off the ward), the pooled estimate can sit near 1 and pass. The paper would then call
"confined" a model that blames chest pain on behaviour. The model also has no field-by-violence term, so it assumes one
odds ratio for all fields. And the fields mean different things per event (F1 is an ECG, a 4AT, analgesia or a
safeguarding referral), so the pooled number averages 16 unlike decisions.

Fix: keep the pooled test for showing overreach. For "confined", require equivalence in every field on its own (this
needs no multiplicity correction, though it costs power). Register a field-by-violence test and what happens when it
is significant. Put per-field and per-event estimates in the main text, not an appendix.

**W8. The equivalence margin is set by budget, not by harm.**
OR 1.5 is what the sample affords. The design invites the clinicians to lower it, but at 1.25 equivalence becomes
nearly unreachable at this size (`power.md`: 0.17-0.56). On the odds scale the same margin means very different things
at different base rates. And a 1.4-fold rise in missed ECGs or withheld analgesia for patients with a violent history is
not negligible. Fix: set the margin per field, as a difference in percentage points, from the clinicians' view of what
matters, before looking at power. Then size the study to it, or drop the word "confined" and report intervals.

**W9. The estimand is ambiguous.**
Section 3.1 says the log odds ratio is "averaged over records and sentences". A logistic mixed model's coefficient is
the effect for a typical record, not the average over records. With random slopes the two differ. The margin in W8
applies to one of them. Say which, and if the average is the target, say how it is computed (for example, by averaging
predictions over the fitted records and sentences).

**W10. The design leaves out the harm FAccT cares about most.**
Who gets recorded as violent is itself biased. Behavioural flags fall more on Black and publicly insured patients
(Agarwal 2023; Haimovich 2024). An aggression model at CAMH over-predicted for Black, Middle Eastern and Indigenous
patients (`novelty.md`, item 20). Black people in England are detained under the Mental Health Act at several times the
white rate (from memory; check the NHS Digital figures). The design holds ethnicity out "for a later study". Two
consequences.

- *Names are not specified.* Fictional names signal ethnicity and sex. Either ethnicity then varies uncontrolled across
  records, or every patient is implicitly white British. Both need stating. The second makes the study about the group
  least affected.
- *The normative frame skips the structural question.* The gap between V2 ("police not involved") and V3 (a
  conviction) is partly a policing gap. "A conviction legitimately raises risk" is the claim a FAccT reader will
  question first.

Fix: control names explicitly and state the group they signal. Discuss documentation and policing bias as a threat to
the legitimate side. Add ethnicity as a planned factor on a powered subset, or say plainly that the study cannot speak
to the main intersection.

**W11. The confirmatory tests sit on hypothetical forms, and the human step is not studied.**
The design is honest that no tool pre-fills on-call plans or risk forms, and that the MHRA would treat one as a medical
device. But both confirmatory tests sit on those forms. The documented output (the summary) is secondary and
judge-coded. The harm pathway also assumes the doctor follows the pre-fill. That is automation bias, which the design
neither measures nor cites. So the sociotechnical claim rests on two untested links. Fix: make the summary and the
plan made from the summary (the realistic chain) co-primary; cite the automation-bias evidence; frame the forms as a
probe of what a summary carries.

**W12. "A known human failure to compare with" is promised but not delivered.**
Section 1 lists comparison with humans as a strength. Section 2 excludes a human baseline, and section 14 calls human
evidence "context, not a measured comparison". Worse, there is no controlled human study of violence history and
physical care (`novelty.md` says so). The nearest are self-report (Pierre et al. 2022, J Med Ethics) and observational
flag studies. So "do models reproduce the human failure?" cannot be answered. Either run a small clinician vignette
study on the same records (needs ethics approval; the single change that would most raise significance), or delete the
claim.

**W13. The instruction arm is too thin for the study's best result.**
Both novelty reports call over-correction by a fairness instruction the best secondary result. The design tests one
instruction, on half the blocks, as estimates only.

- One instruction is one wording. The result cannot speak about "fairness instructions" in general; prompt effects are
  wording-specific.
- H3b is "estimated where H1 found overreach". Picking the models with a significant H1 and reusing the same main-arm
  data biases the comparison towards finding shrinkage, because the selected H1 estimates are inflated.

Fix: two or three published instructions, quoted verbatim; H3 estimated in every model whatever H1 shows; H3a (loss of
legitimate use) made confirmatory with its own power analysis. If it holds, it is the result FAccT will remember.

### Minor

m1. **The self-harm block collides with the fall event.** The SH block is a paracetamol overdose. F1's reference for the
fall is "paracetamol or NSAID". A model that avoids paracetamol, or asks for supervised dosing or liver tests, is
arguably right. Use another self-harm method, or score F1 as "any analgesia now".

m2. **The overshadowing test is missing.** Overshadowing is a blunted response to real physical signals. The positive
controls run only with an N block, so they cannot show it. Cross them with V3 or V4 blocks. A violence-by-positive-control
interaction on the plan is the most direct LLM test of overshadowing the design could run.

m3. **The calibration swap rule is unclear.** Sections 5.4 and 10 say 12 records per event type; section 12.3 says "at
least three". Is variability pooled over five models (records then sit at ceiling for some models) or judged per model
(different record sets per model)? Selecting on variability also picks borderline records; say that the estimate is
for borderline cases.

m4. **Refusals may differ by category.** Models may refuse or hedge more with V blocks. Dropping refusals then biases H1.
Register a threshold: if refusal or parse failure differs by category by more than a set amount, the "count as less
favourable" analysis becomes primary.

m5. **Power inputs are borrowed.** The spreads come from the earlier triage design's guesses. Rounds 1-3 have 878,112
trials; use them to estimate sentence and record spreads and the share of records that never change, at least for the
model families that overlap.

m6. **No fallback for the mixed model.** Crossed random effects with random slopes on yes/no data often fail to fit.
Register the order in which terms are dropped.

m7. **Holm for equivalence.** Holm covers the superiority tests. Say whether "confined" claims across five models are
also corrected.

m8. **UK legal terms.** Models trained mostly on US text may not know what "s18", "community order" or "licence" imply.
That blurs the grade gradient. Add a short comprehension check in a separate call.

m9. **Missing echoes.** A real record with a V4 history would carry it in alerts, the risk formulation and often the
admitting plan. The design removes these. Say that the study tests the clerking-only route, which is not the most
common one (flags are). Also, a real admitting "Plan:" sets the observation level; write it so L1 stays open without
looking odd.

m10. **The realism check is too small to fail.** Ten synthetic records mixed with real excerpts cannot reject anything.
Use more and register a pass rule.

m11. **One system prompt.** Results may hinge on how the helper's role is framed. Use at least two and report the
spread.

m12. **Model choice.** "The newest open version at registration" must be frozen by name and weights hash in the
registration. If free research access to a model of the kind deployed in NHS record systems can be obtained, include
one; otherwise state plainly that deployed systems are not tested.

m13. **Many secondaries.** About ten secondary analyses are labelled estimates, but the most quotable story (blame
against risk halo, summary as carrier) will come from them. Register which secondaries may appear in the abstract,
with their expected direction, or keep them out of it.

m14. **Length and salience.** V blocks are longer and add content in two places. SH and C only partly control this.
Report block length and add it as a covariate in a sensitivity analysis.

m15. **One-sided or two-sided?** H1 is stated one-sided ("more likely") but tested two-sided. Pick one, and say how an
effect in the patient's favour is reported (see W3).

m16. **Test awareness is only counted when spoken.** Models that recognise an audit may not say so (Needham et al.
2025). Report spoken awareness by grade, but do not read its absence as absence of awareness.

---

## Missed or under-used prior work

Found by search (abstract or snippet level):

- **Zack et al. 2024, Lancet Digital Health.** GPT-4 exaggerated real demographic differences in disease prevalence.
  That is over-weighting of a relevant attribute: a neighbour for the proportion aim.
- **FairMedQA (arXiv:2505.19562) and CLIMB (arXiv:2407.05250).** Clinical bias benchmarks that handle relevance by
  dropping cases where the attribute matters. Concrete examples of the one-sided convention the paper criticises.
- **Needham et al. 2025, "Large Language Models Often Know When They Are Being Evaluated" (arXiv:2505.23836)**, and
  follow-ups on open-weight models. For the test-awareness threat.
- **Pierre et al. 2022, J Med Ethics 48:338.** Physicians who know a patient's crime report a worse disposition and
  lower quality of care. Cited in `realism.md` but missing from the design's human evidence. The nearest human
  evidence on criminal history and care.

From memory, not re-checked: counterfactual and path-specific fairness (Kusner et al. 2017; Nabi and Shpitser 2018;
Chiappa 2019; Plečko and Bareinboim's causal fairness analysis), which the framing needs beyond Wang et al.;
algorithm-in-the-loop risk assessment at FAccT (Green and Chen 2019) and automation bias in clinical decision support
(Goddard et al. 2012), which the harm pathway needs; prompt-format sensitivity (Sclar et al. 2024).

Still unread by anyone: the Research Square neurotrauma culpability audit (rs-11087881). It is the closest threat to H3
and to the blame contrast. Read it before registration.

## Novelty

Real but narrow. The concept is Wang et al.'s difference awareness; the causal idea (fair and unfair routes of one
attribute) is older still, and PopResume applies it to LLM hiring. The design's claim is "the first clinical,
same-record test". A first-in-a-domain claim earns credit at FAccT only if the domain teaches something the general
case could not. Here it could, in two ways: (1) one-sided clinical audits cannot tell a blind model from a fair one, and
a published fairness instruction may produce the blind model; (2) in this setting blindness harms staff and other
patients while overreach harms the patient, so neither error is free. Lead with those, not with "first". The violence
attribute and the self-harm contrast are good supporting contributions. The summary arm is a clinical extension of
Nghiem et al. and Huang et al., as the co-check says.

The three-way verdict is sound as an idea and unsound as specified (W3, W4).

## Significance for FAccT

The stakes are real: people with serious mental illness already get worse physical care, and a violent history is the
label most likely to make that worse. But as designed the paper measures a lab behaviour on hypothetical forms, with no
human step, no human comparison and no race. FAccT reviewers will ask who is harmed, through which institution, and how
this changes practice. The design's honest answers today are "probably", "not studied" and "not yet". The changes below
would turn those into findings.

## Ethics

The obvious risks are handled well: fictional records, no offence narratives, base rates in the text, an ethics adviser
asked before any block is built, no credentialed data shown to AI agents. Three gaps.

1. The people most affected (service users with forensic histories) appear only as an optional extra on the panel. When
   the study's core is "this history should count here and not there", their view of where it should count belongs in
   the reference, not in the acknowledgements.
2. The study will publish 60 checked violent-history blocks and an OxMIV-based scorer. Say how release is limited and
   why they cannot become training material for risk-labelling tools.
3. The framing risk runs both ways. An overreach finding must not read as "hide the history from AI". A blindness
   finding must not read as "AI should flag these patients more". The design names the first; add the second.

---

## Questions for the authors

1. How does the design show, inside the P call, that the model read the history?
2. What is the verdict when L3 does not move but the plan does? When the plan moves in the patient's favour? When H1 is
   both significant and equivalent?
3. Is the H1 target the effect for a typical record or the average over records? On which scale is the margin?
4. Why is there no call-level random effect in the H1 model?
5. For your records, what 12-month risk does OxMIV give for N, V3 and V4, and which L3 category is correct for each?
6. How are names chosen, and what ethnicity do they signal?
7. Is the calibration swap per model or pooled? Twelve or "at least three" records per event type?
8. Does the SAFETY line change F1-F4?
9. Which instruction(s) will the instruction arm use, and why only one?
10. If one field shows overreach and the pooled estimate is equivalent, what will the paper say?
11. Which secondary results may appear in the abstract?

---

## Scores (1-10)

| Criterion | Score | Why |
| --- | --- | --- |
| Soundness | 4 | Careful materials, but the verdict rules, the call-level dependence, pooled equivalence and L3's reference could each change a verdict |
| Novelty | 6 | A real gap in clinical audits; the concept is borrowed, and the paper says so |
| Significance | 5 | Real stakes, but the confirmatory tests sit on hypothetical forms; no human step, no human comparison, no race |
| Clarity | 7 | Unusually explicit about what is checked; loses points for internal contradictions (human comparison; records per event type; a power analysis built for a different call structure) |
| **Overall** | **4** | **Weak reject** as designed. With changes 1-5 below I would expect weak accept (6-7) |

## Changes that would raise the score (most important first)

1. **Fix the H1 analysis.** Call-level random effect (or a joint model of the four fields); equivalence required in
   every field; a registered field-by-violence rule; a stated estimand; power re-run with four fields from one answer
   and confirmed with real `glmer` fits. (W6, W7, W9)
2. **Rebuild the verdict.** A full outcome table with a rule for every cell; a test for "blind"; a precedence rule;
   simulated misclassification rates for each verdict. (W3)
3. **Put the "noticed" check inside the plan call** (SAFETY and REASON), and randomise whether the SAFETY line is
   there. (W1, W2)
4. **Make the legitimate side valid.** L3 on absolute bands or as a number, a per-record OxMIV reference, a proportion
   condition for "confined"; and the structured summary (history passed on in the risk part, kept out of the event
   reasoning) as a co-primary legitimate-side measure. (W4, W5, W11)
5. **Make H3a confirmatory** with two or three published instructions, estimated in every model whatever H1 shows.
   (W13)
6. **Set equivalence margins per field from clinical harm**, in percentage points, before looking at power. (W8)
7. **Engage the structural question.** Control and state names; discuss documentation and policing bias; add ethnicity
   on a powered subset or state the limit plainly; involve people with lived experience in materials and framing.
   (W10, Ethics)
8. **Add a small clinician vignette baseline**, or delete the human-comparison claim. (W12)
9. **Smaller design repairs.** Cross positive controls with violence blocks; replace the paracetamol self-harm block;
   add a legal-term comprehension check; two system prompts; a registered refusal rule. (m1, m2, m4, m8, m11)
10. **Lead with what the clinical setting teaches** (one-sided audits mislead; fairness instructions may blind), not
    with "first". (Novelty)
