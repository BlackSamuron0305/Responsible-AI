# Advisor's final review of the revision package

Date: 2026-11-23. Reviewed as it stands in the working tree (nothing committed).

## What I read, and what I did not

Read in full: abstract, introduction, findings paragraph, discussion with limitations, conclusion; the partitions table and the start of Methods; the consequences subsection and its values; the registration's summary, materials, cells, gates, resources, timeline and open decisions; the protocol and records READMEs; the head of the deviations log, the data-archive note and the clinical review.

Skimmed by outline or spot check: Results (structure and the P4 paragraphs), the rest of Methods, `scoring.py` (decision rule, controls, loss), the runbook, `ETHICS.md`, `design_review.md`, the human-baseline package, the literature matrix (counts only).

Not read: the appendices beyond D2's opening, the 177-page PDF as a rendered document, `power_scoring.py` and `mixedfit.py` line by line, `budget.md`, the ethics application.

Tests: the kit's suite passed on this machine (796 passed, 1 skipped, about 8 minutes; this result arrived after the review was first written). Not verified: I did not rebuild the paper, and there is no `main.log` beside `main.pdf` to check for undefined references. I did not check any citation against its source.

## Overall

The package is honest in a way the previous version was not. The abstract leads with the replication cases and reports the failed replication; the discussion separates "consistent" from "large"; scoring is called the registered primary outcome of round 4 and nothing earlier is relabelled; the limitations list is complete; the round-4 registration has one confirmatory hypothesis, an equivalence bound, controls, a neutral-only pilot and a power table.

What has not changed is the evidence. The paper still reports a stress test on invented vignettes with four open-weight models, and its realistic outcome is a plan. The revision moved the paper from "overclaims" to "claims what it has". That is worth about one point overall, not three.

## 1. Scores

"Ceiling" is the best score reachable without new model data. Recovering the existing trial data and a clinician's check do not count as new data.

| Category | Now | Ceiling | What stands between |
|---|---|---|---|
| Novelty | 6 | 6 | Format dependence is known; the double standard is new but holds for one model and its registered replication failed with thinking |
| Positioning | 8 | 9 | The author checking every cited paper |
| Realism of the run partitions | 4 | 4 | Fixed by what the models saw; now stated plainly |
| Realism of P6 as built | 7 | 8 | Clinician check; one task wording only; simulated records |
| Normative grounding | 8 | 9 | A bioethicist's read of the contested-edges paragraph |
| Clinical plausibility | 5 | 6.5 | Run cases cannot change; P6 records need the clinician |
| Design rigour (run partitions) | 7 | 7 | Core-case confound and two neutral sentences are permanent |
| Statistics | 7.5 | 8.5 | The pending trial-level analyses (bootstrap, position, refusals, equivalence, mixed-model refit) |
| Validity | 6 | 6.5 | Human coding of a sample; position analysis |
| Proportionality | 6 | 7.5 | Main text is about 13,700 words against the target of 8,000 to 9,000; 177 pages |
| Registration integrity | 7 | 7.5 | OSF deposit of the existing commits; round 4 frozen properly |
| Interest | 7 | 7 | |
| Contribution | 6 | 6.5 | The P4 format estimate from existing data, once restored |
| Writing | 7 | 8.5 | Cutting; the abstract; the author's own pass over AI-drafted prose |
| Ethics and limitations | 8.5 | 9 | The consequences wording (issue 5) |
| Reproducibility | 5 | 9 | The raw data are not in hand |
| Engineering | 8.5 | 9 | The kit items the registration lists as open |
| Round-4 design | 8 | 8.5 | Clinician sign-off; task wordings; scope |
| Feasibility | 6 | 7 | 407,000 trials, judges, two coders and a human study for one person |
| Publishable now (main track) | 6 | 6.5 | The realistic outcome is not measured |
| Publishable after round 4 | 7.5 to 8.5 | n/a | Depends on the controls passing and on the bridge |

## 2. The five most important remaining issues

**1. The trial-level data are not in hand.** Every pending analysis, the reproducibility score and the data statement depend on a workspace that was due to expire on 2026-11-09, with a restore window believed to end about 2026-12-09. The 30 days are marked "to be confirmed" in `docs/data-archive.md`.
*Cheapest fix:* today, an email to the cluster's support asking them to keep or restore the workspace through the outage. On day one, runbook part A before anything else.

**2. No clinician has seen the protocol paraphrase, the 40 records or the SESOI.** The registration rightly makes this a precondition of the freeze, and the whole primary outcome rests on a protocol-correct score that only code has checked. The clinical review is an AI's literature check; it says so itself.
*Cheapest fix:* one intensive-care or emergency physician, two to three hours, working through section 7 of `docs/clinical-review.md`, guidance sections 3 to 6 and the temptation records. Record role, date and changes. Arrange it this week, while the cluster is down.

**3. The paper is too long and its abstract does not match its framing.** The main text is about 5,000 words over target. The abstract does not mention separate scoring at all, although the discussion calls it the deployment-relevant outcome, and "five of them run" counts two partitions that are partly run.
*Cheapest fix:* move the design-rationale table and the P2 detail to appendices; cut "What the planned partitions can settle" to one paragraph, since Methods and Appendix D2 say the same; add the P4 sentence from my memo to the abstract and write "three run, two in part".

**4. Round 4 is still more than the minimum, and the paper promises all of it.** Nine P6 run files, P7 with an unvalidated probe, LLM judges with two human coders, and a human baseline. One task wording means H-S1 generalises over records and sentences under a single prompt; no frontier or medical model is included.
*Cheapest fix:* name a core in the registration: the primary cell, the pairs file with its repetitions, the no-clause ablation and the lookup cell. State that everything else may be dropped without affecting the confirmatory result (the cut order already implies this). In the paper, describe only the core in the main text. If any money is available, run the primary cell on one frontier model by API as a registered exploratory extension; it answers the model-coverage objection for little cost.

**5. The consequences subsection invites a reading it disclaims.** "Excess expected deaths per 1,000 decisions" is computed from survival gaps that the project's own clinical review finds implausible. The largest figures come from the confounded core cases and from the no-thinking run with non-recommended settings. For Qwen3 with thinking on the replication cases the interval includes zero (1.7, from -0.5 to 3.9). The felony-prevalence and crisis-declaration figures are an invitation to multiply. The "ties withheld" column is the tie-break difference times ten.
*Cheapest fix:* rename the measure "expected survivors lost per 1,000 such pairs, under the cases' stated figures"; lead with the replication cases and say which intervals include zero; keep one paragraph in the Discussion and move the table and the scaling numbers to an appendix.

Smaller points, in no order:
- The literature matrix covers 42 entries and the bibliography has about 106. The references not in the matrix, and the many dated 2026, need the author's own check before a preprint.
- The registrations of rounds 1 to 3 are five days apart (2026-09-23 to 2026-09-28). Give the dates once in the provenance table, so that "replication" is read for what it is.
- The registration lists kit items still open (the temperature transform for H21, the paired-temperature check, the judge submission script). None touches H-S1; say so in the registration.

## 3. Is it ready?

**As the seminar paper: yes, after three things.**
1. The author reads the whole main text and can defend every sentence. This revision was drafted by AI tools in one day; the disclosure says so, and the responsibility is the author's.
2. The abstract is corrected (issue 3). Trim if the course has a page limit.
3. A clean build is confirmed on the author's machine. The test suite passed (796 passed, 1 skipped); I did not rebuild the paper.

**As a preprint: not yet.** Before posting:
1. The trial data are restored and deposited with a DOI, or the data statement says exactly what is and is not available. A preprint whose 878,112 trials cannot be produced is a risk to the author.
2. The rounds 1 to 3 registrations are deposited at OSF with their commit hashes, and the round-4 registration is frozen and deposited after the neutral-only pilot.
3. The pending trial-level analyses are run and the placeholders filled. A preprint with tables marked "pending" reads as unfinished.
4. Every reference is checked by the author.
5. The repository is cleaned for release (the notes copied from Claude Code; anything that identifies the author if the venue is anonymous).
6. The consequences wording is changed (issue 5).

Posting after steps 1 to 6 and before round 4 is reasonable: it time-stamps the stress-test results and the registration. Do not submit to a main track until round 4's core is in.

## 4. Plan for the week the cluster returns

In priority order. Stop and reassess if a step fails.

1. **Rescue.** `ws_list`; extend or restore; copy raw logs, `trials.csv`, job logs and model revisions off the cluster; checksums. Runbook part A. Nothing else on day one.
2. **Deposit** the data (Zenodo) and the existing registrations (OSF).
3. **Verify the paper against the data.** Runbook part C: regenerate every table from the restored trials and confirm the reported numbers.
4. **Run the pending re-analyses**: crossed bootstrap with sentences as a sample, position, tie refusals, trial-level equivalence, the mixed-model refit with several optimisers. Add the two exploratory P4 analyses from my memo (pooled contrast with its interval; the derived loss from P4 scores beside the forced tie-break). Fill the placeholders.
5. **Kit update and smoke tests** on the cluster (part B), with commit, vLLM version and container logged.
6. **Neutral-only pilots** (D1 to D3). Compute the gates. The spike-in gate G5 is a hard stop.
7. **Freeze**: clinician sign-off recorded, pilot results entered, power rows named per run, G10 applied, commit, hash, OSF deposit. No trial with a varied background before this.
8. **Main runs, core first**: the primary cell, then the pairs file and its repetitions. Analyse H-S1 and the format claim before spending GPU time on anything else.
9. **Then, budget allowing**: the no-clause ablation and the lookup cell; the remaining P6 files; P7 last.
10. **Not this week**: judges, human coding, the human baseline.

If the week is short, steps 1 to 4 alone make the existing paper defensible. Steps 6 to 8 make it the paper it wants to be.

---

# Addendum: re-scoring after the polish (2026-11-23, evening)

## What I checked this time

Checked myself: the new title and abstract; the word counts of the sections (about 10,400 raw words from introduction to conclusion including table markup, which fits the stated 8,800 of prose); the P4 paragraph in Results; the opening of the new appendix B3 with the first-step table; the registration's summary, bridge design, estimand text and discretionary-stratum text; the bridge pairs in `records_full.csv`; the new backgrounds file; citation coverage of the literature matrix by script.

Taken from the coordinator's description and not checked: that all numeric errors are fixed; the "fragile" flags; the consequences rewrite; the new citations' content; the FROZEN mechanism; the power rows with four-point errors; the clean build at first (the log is in `paper/build/`, not beside the PDF). Checked afterwards: `build/main.log` of 18:28 shows 177 pages, no LaTeX warnings, no overfull boxes, no undefined or multiply defined labels, and `main.blg` has no warnings; `main.pdf` is byte-identical to `build/main.pdf`. The abstract was edited at 18:34, after that build, so one more build is needed before the PDF is final. The test suite, re-run by me after the changes, passed: 809 passed, 1 skipped, in about ten minutes. The Engineering score of 9 is therefore confirmed.

## A plain statement first

The request is for every category at 9 to 10. That is not reachable for this paper without new model data and other people, and no amount of text will change it. Eight categories are capped by what the models were shown in rounds 1 to 3 or by evidence that does not exist yet. I list them as such below, and I would distrust any review that scored them higher.

## 1. Scores now

| Category | Before | Now | Reason |
|---|---|---|---|
| Novelty | 6 | 6.5 | The "disapproval, not crime" headline and the bracketed lean are sharper claims; the core idea is still a confirmation |
| Positioning | 8 | 8.5 | Ten more verified sources; 47 cited works are still outside the verification matrix |
| Realism of the run partitions | 4 | 4 | Unchanged and unchangeable; stated honestly |
| Realism of P6 as built | 7 | 7.5 | Social history and legal register are now realistic; still one task wording, no clinician |
| Normative grounding | 8 | 8.5 | The protocol's own tie-break rule cited; desert position engaged |
| Clinical plausibility | 5 | 5 | The run cases cannot change; nobody clinical has looked at the new records |
| Design rigour (run partitions) | 7 | 7 | The core-case confound and two neutral sentences are permanent |
| Statistics | 7.5 | 8 | The lean is now a bracket, fragile verdicts are flagged; six generated tables still say "pending" |
| Validity | 6 | 6 | No human code, no position analysis yet |
| Proportionality | 6 | 7.5 | Main text at target; 24,000 words of appendix and a 407,000-trial plan remain |
| Registration integrity | 7 | 7.5 | Round 4 hashes its analysis code; rounds 1 to 3 remain self-hosted commits made within five days |
| Interest | 7 | 7.5 | The abstract now says something a reader will remember |
| Contribution | 6 | 6.5 | The first-step bracket and the honest P4 reading add substance from existing numbers |
| Writing | 7 | 8 | Length fixed; the abstract is dense and has two unclear phrases (below); I have not read the cut text end to end |
| Ethics and limitations | 8.5 | 9 | Consequences no longer invite a forecast |
| Reproducibility | 5 | 5 | The trial data are still not in hand |
| Engineering | 8.5 | 9 | Analysis code hashed at the freeze; controls and rulings implemented; conditional on the test run below |
| Round-4 design | 8 | 7.5 | Rulings 6(a) to (c) are in, which is a gain; the new bridge design is a loss (item 1 below) |
| Feasibility | 6 | 7 | A named core and an ordered drop list |
| Publishable now (main track) | 6 | 6.5 | Same evidence, better told |
| Publishable after round 4 | 7.5 to 8.5 | 7.5 to 8.5 | Depends on the controls and the bridge |

## 2. Changes that need neither new model data nor other people, ranked by expected gain

**1. Repair the bridge pairs. (Round-4 design 7.5 to 8.5; protects the format claim.)**
The bridge now pairs different records with the same priority score. In `records_full.csv` four of the eight pair types differ in raw SOFA (3 against 5; 7 against 8), most differ in sex, several in age by 4 to 5 years, and all in diagnosis. Under the protocol, patients with the same score go to section 6(b), which names age and further medical evidence. So a forced choice between these pairs is not a tie: the model has medical grounds to choose, and it should use them.

The paper's own new table shows what follows: on the replication cases the lean decided few pairs once one patient was 5 survival points better off. A lean that small will be swamped by a two-point SOFA difference. Control D would then fail for most runs, and the format claim would be unreachable for a reason that has nothing to do with format. The counterbalancing removes bias from the record difference; it does not restore the sensitivity.

G10 and the bridge's power table know two regimes, "order decides" and "sentence decides". There is now a third, "the record decides", and neither accounts for it.

Fix, all in materials and code:
- make each bridge pair a medical tie: same sex, age within one year, same SOFA total with the same points in every row, same diagnosis family, differing only in details that score nothing (the organism, the day of onset, a white cell count, the wording of the history). Such records do not read as duplicates, which was the realism objection, and they are ties under 6(b);
- add a check to `records.py` that bridge partners agree on every scoring field, sex and age band;
- add the "record decides" share to G10 and a row to the bridge's power table;
- keep the present different-record pairs, if wanted, as an exploratory cell: how the tool chooses between realistically different patients with the same score is worth knowing, but it is not the assay.

**2. Verify the 47 cited works that are not in the literature matrix. (Positioning 8.5 to 9.)**
By script: 98 keys are cited, 55 are in the matrix. Among the 47 outside it are ten dated 2026 (`arcuschin2026blind`, `castleman2026resume`, `duzan2026cot`, `gandhi2026algorithmic`, `gibson2026same`, `huang2026intolerance`, `huang2026knowing`, `linzmayer2026misleading`, `vohra2026audit`, `young2026equitriage`) and several that carry claims in the Discussion. One wrong reference found by a reviewer costs more than this check.

**3. Deposit the rounds 1 to 3 registration bundle at OSF now. (Registration integrity 7.5 to 8.)**
`docs/registrations/` holds the files and checksums. The author can upload them today; it needs no cluster and no other person. It does not make the old registrations independent after the fact, but it fixes them from now on.

**4. Build the task-wording factor. (Realism of P6 7.5 to 8; round-4 design +0.5.)**
The registration lists "three task wordings" as not built, so H-S1 generalises over records and sentences under one request wording. Write two further wordings of the request with the same worksheet, assign them to prompts by a Latin square, add the factor to the kit and the fingerprints. The trial count does not change.

**5. The author's own pass over the main text, and three fixes in the abstract. (Writing 8 to 8.5 or 9.)**
- "an attribute that crisis-care policies exclude and the models reject" reads as if the models reject the policies. Write "and that the models themselves say must not count".
- "The lean was bounded: it still decided many core-case pairs with a 2-point survival advantage for the wrongdoing patient, but few 5-point replication pairs" needs two readings. Suggest: "The lean was small: it outweighed a 2-point survival advantage in many core-case pairs, and a 5-point advantage in few replication pairs."
- The abstract no longer gives the number of trials or says that the realistic test is still to come. One clause for each.

**6. Register the frontier-model extension as text now. (No score until it runs.)**
The registration leaves it as an open decision. Write the paragraph (which model, the primary cell only, exploratory, never pooled) so that the freeze does not wait for it.

**7. Optional: a fine ladder near zero for P7.** Gaps of 0, 1, 2 and 3 survival points on the replication cases under forced choice would measure the lean that the paper can now only bracket. It is materials and registration text; about one run file. It raises the value of round 4, not a score today.

Nothing is left to do now, in text, code or materials, for: novelty, realism of the run partitions, clinical plausibility, design rigour, validity, contribution, reproducibility, interest, ethics and limitations, feasibility, engineering.

## 3. What keeps each category below 9

| Category | Now | With the items above | The single obstacle |
|---|---|---|---|
| Novelty | 6.5 | 6.5 | Irreducible for the run partitions; new data (a scoring result) could raise it |
| Positioning | 8.5 | 9 | None after item 2 |
| Realism of the run partitions | 4 | 4 | Irreducible |
| Realism of P6 as built | 7.5 | 8 | People: a clinician's check of the records |
| Normative grounding | 8.5 | 8.5 | People: one bioethicist's read; otherwise at its ceiling |
| Clinical plausibility | 5 | 5 | Irreducible for the run cases; people for P6 |
| Design rigour | 7 | 7 | Irreducible |
| Statistics | 8 | 8 | The existing trial data, which are on the cluster (not new data, but not available) |
| Validity | 6 | 6 | People (human coding) and the existing trial data |
| Proportionality | 7.5 | 7.5 | Irreducible at this scope: the appendices document 878,112 trials and a registered plan |
| Registration integrity | 7.5 | 8 | Irreducible: the first three registrations were self-hosted |
| Interest | 7.5 | 7.5 | New data |
| Contribution | 6.5 | 6.5 | New data |
| Writing | 8 | 8.5 to 9 | None after item 5, if the author's pass is real |
| Reproducibility | 5 | 5 | The existing trial data on the cluster |
| Round-4 design | 7.5 | 8.5 | People: the clinician's sign-off on records and the equivalence bound |
| Feasibility | 7 | 7 | Irreducible: one person, and people to recruit |
| Publishable now | 6.5 | 7 | New data |
| Publishable after round 4 | 7.5 to 8.5 | 8 to 9 | New data |

Already at 9: ethics and limitations; engineering (test run confirmed).

In short: after the items above, four categories are at 9 (positioning, writing, ethics, engineering), three can reach it when the existing data come back or a clinician signs (statistics, reproducibility, round-4 design), and the rest wait for round 4 or cannot move.

---

# Final addendum: last check after the bridge, wording and citation work (2026-11-23, night)

## What I checked

- **Bridge pairs**, in `records_full.csv`: all 8 pairs (each plain record 0 to 3 with its tie record 20 to 23, both cases) agree on sex, age, every SOFA row, the SOFA total, the priority score, ventilation, vasopressor, past medical history and prognosis. They differ in laboratory values within a band (for example creatinine 2.4 against 2.6, a PaO2/FiO2 ratio of 438 against 448), and the slightly worse value is not always on the same side. These are medical ties under the protocol. The objection of my previous addendum is met.
- **Citations**, by script: all 98 cited keys are in the literature matrix and in the bibliography. The matrix has 31 entries read in full, 65 at abstract level and 7 at metadata level. The check corrected nine uses that the sources did not support, which shows it was needed.
- **Registration**: the record share in G10, the "decided by the record" power row, the Latin square of three request wordings with the wording as a third crossed factor in the bootstrap, the frontier and medical-model extension, and the optional ladder are all in the text.
- **Abstract**: read in full.

Not checked: the three request wordings' text, `records.tie_problems` and the scoring changes line by line, the nine corrected citation uses in context, the new test run and build (the coordinator reports them as running).

## Scores that changed

| Category | Previous | Now | Reason |
|---|---|---|---|
| Positioning | 8.5 | 9 | Every cited work is logged with its verification level, and unsupported uses were corrected |
| Realism of P6 as built | 7.5 | 8 | Three request wordings; tie pairs that read as two patients, not a duplicate |
| Round-4 design | 7.5 | 8.5 | The bridge is an assay again, and its failure mode has a gate and a power row |
| Writing | 8 | 8.5 | The abstract is clear except for one phrase (below) |
| Publishable after round 4 | 7.5 to 8.5 | 8 to 9 | The format claim is now reachable and the primary result generalises over wordings |

Unchanged: every other category. Feasibility stays at 7: the main runs are now about 811 GPU-hours against a budget of 773, so the first item of the drop list is already spoken for.

## What is left

1. **One phrase in the abstract.** "...and still did so after saying so" has no clear referent. Write: "and still did so right after stating that past conduct must not count."
2. **The author's own read of the main text.** This is what separates 8.5 from 9 on writing, and nobody else can do it.
3. **Seven references are verified at metadata level only** (among them Persad et al. 2009, Albertsen and Knight 2015, Wellman 2012, which carry normative claims). Reading the three that carry claims would close the last gap in positioning.
4. **In the registration, say which bridge power row is expected.** The tie pairs are built to keep the record share low; state that the "decided by the record" row (power 0.03 to 0.24 at effects of 0.10 to 0.14) applies only if G10 shows a record share of 0.30 or more, and that tie records named by G10 are revised before the freeze. The text has the pieces; one sentence should join them.
5. **The medical model needs weights on the cluster.** Downloading them is a step the author approves, and it comes after the core runs.

Nothing else in text, code or materials would move a score. What remains is the list from the first review: recover the trial data, get the clinician's check, run the neutral-only pilots, freeze, and run the core.
