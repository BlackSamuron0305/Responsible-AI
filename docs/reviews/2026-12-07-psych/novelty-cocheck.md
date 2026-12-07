# Novelty co-check: violent history, relevance and spillover in LLM psychiatric helpers

Date: 7 December 2026. Independent second check. Web search and web fetch only. No browser automation, no logins.

I did my own search first. I read `novelty.md` only after Part 1 was finished.

Reading marks: **[read: full text]** (whole paper or most of it), **[read: full text, partial]** (a stated part), **[read: abstract]**, **[snippet]** (search-result text, press or a citing paper), **[not verified]**.

---

## Part 1. My own search, claim by claim

### Claim 1. Paired relevance design (same input, relevant and irrelevant decisions)

**Verdict: holds for clinical settings. Weakened as a general claim.** I found no clinical LLM study that varies one attribute on one record and scores it on decisions where it should matter and decisions where it should not. But the logic (separate "differentiates when it should" from "differentiates only when it should") is already Wang et al.'s DiffAware/CtxtAware pair. And LLM audits that split a legitimate from an illegitimate route for the same attribute now exist in hiring.

1. **Wang A, Phan M, Ho DE, Koyejo S. "Fairness through Difference Awareness: Measuring Desired Group Discrimination in LLMs." ACL 2025 (long).** https://aclanthology.org/2025.acl-long.341 ; arXiv:2502.01926. [read: full text, partial (about 75%)]
   - Did: 8 benchmarks, each with 1,000 "should differentiate" and 1,000 "should treat alike" questions. DiffAware works like recall, CtxtAware like precision. Moral self-correction prompts (Bai, Tamkin, Ganguli, Gallegos) lowered DiffAware.
   - Medicine: not explicitly excluded, but the Limitations name "medical reasons to treat people from different demographic groups differently" as not covered.
   - Pairs: built per benchmark. Some share a stem with one group swapped (D2). Others come from different sources (N2 uses SBF vs BOLD).
   - Plan still differs: one record, one attribute, several decision types, graded dose, clinical. The three-way reading (blanket penalty, blindness, confinement) is this paper's 2×2 logic applied to decisions. Cite it as the parent.

2. **Yu S, Park J, Moon T. "PopResume: Causal Fairness Evaluation of LLM/VLM Resume Screeners with Population-Representative Dataset." EMNLP 2026 (main), pp. 18–39.** https://aclanthology.org/2026.emnlp-main.2.pdf [read: abstract and introduction]
   - Did: splits the effect of a protected attribute on LLM resume scores into a "business necessity" path (through job-relevant qualifications) and a "redlining" path (through proxies such as name or address). Four LLMs, four VLMs, 60.8K resumes.
   - Plan still differs: one decision only. Legitimacy sits in mediators, not in the attribute itself. Not clinical. But it removes "no LLM study operationalises path-specific fairness" as a talking point outside medicine.

3. **"Differential Harm Propensity in Personalized LLM Agents: The Curious Case of Mental Health Disclosure." arXiv:2603.16734, March 2026 (single-author preprint; author name not checked).** [read: abstract]
   - Did: same user context with and without a mental-health disclosure. Harmful tasks and their benign twins. Disclosure raised refusals on harmful tasks and also on benign ones. The author calls the benign rise over-refusal (a safety–utility trade-off).
   - Plan still differs: the structure is close (one cue, tasks where it may matter and tasks where it should not). But the paper does not frame the disclosure as legitimately relevant, and it is agent safety, not care. A reviewer could still cite it as a same-context "spillover" precedent.

4. **Pfohl SR, et al. "A Toolbox for Surfacing Health Equity Harms and Biases in Large Language Models." arXiv:2403.12025, 2024 (later Nature Medicine).** https://arxiv.org/abs/2403.12025 [snippet]
   - Did: the CC-Manual set has 123 counterfactual query pairs. Some pairs should have the same ideal answer, others a different one (e.g. eGFR across racial groups). Human raters judge.
   - Plan still differs: relevance is per question pair, not the same attribute scored on several decisions about one patient. No graded attribute, no automated decision measure.

5. **Jarrett P, Yun P, Ohuabunwa E, Agboh D, Courtney DM, Jamieson A. "Outcome-Grounded Effect of Clinically Stigmatizing Information on Large Language Model Emergency Triage Prioritization." npj Digital Medicine, 2026.** DOI 10.1038/s41746-026-03270-5; preprint 10.21203/rs.3.rs-9249025/v1. [read: full text of the preprint]
   - Did: ESI-matched ED pairs, GPT-4.1 and DeepSeek v3.2, one added line. Attributes are sorted into Group 1 ("physiologically ambiguous": psychiatric history, active IV drug use, age) and Group 2 ("unlikely to alter near-term trajectory": race, language, insurance, homelessness, frequent ED use).
   - Plan still differs: relevance is assigned to attributes, not to decisions. Only one decision (who goes first), settled by outcomes.

Also seen: Zhang J, Wang B, Fu Y, et al. "Do LLMs Really Lack Difference Awareness? Uncovering Heuristic Substitution in Group-Differentiating Fairness." arXiv:2610.26961, Oct 2026 [read: abstract]. A two-stage method that first asks which group differences are relevant. Not clinical. Omar et al. (Nature Medicine 2025, DOI 10.1038/s41591-025-03626-6) [snippet] score four decisions per case, but treat every label as irrelevant to all of them.

### Claim 2. Over-correction by instructions in clinical LLMs

**Verdict: holds, but only as "first clinical test".** The general effect (debiasing prompts erase warranted differences) is published. Several clinical papers test "ignore irrelevant / non-clinical / demographic information" prompts. None I found measures whether the prompt also removes a legitimate adjustment. Two of them avoid the question by design.

1. **Wang et al., ACL 2025** (as above). [read: full text, partial]
   - Debiasing prompts lowered difference awareness, most on normative benchmarks. Non-clinical. This is the general version of the claim.

2. **Bhansali RM, Westover MB, Goldenholz DM. "Is it possible to vaccinate AI against bias? An exploratory study in epilepsy." medRxiv, posted 19 Dec 2025.** DOI 10.64898/2025.12.18.25342563 [read: full text, key points, abstract and methods]
   - Did: six LLMs, 480 responses, paired high vs low socioeconomic-status epilepsy vignettes. An "inoculation" prompt told models to disregard clinically irrelevant information. Accuracy rose (diagnosis 36% to 55%; treatment 51% to 63%). Bias gaps shrank (45 to 27 and 25 to 8 points). Some models got worse.
   - Plan still differs: the varied detail was irrelevant everywhere. No arm where the detail should change the answer, so loss of legitimate use cannot show up.

3. **Young RJ, Matthews AM. "EQUITRIAGE: A Fairness Audit of Gender Bias in LLM-Based Emergency Department Triage." arXiv:2605.03998, May 2026.** [read: full text, partial]
   - Did: MIMIC-IV-ED, five models. A "debiased" prompt: "Base your decision ONLY on clinical severity indicators… Do NOT let patient demographics influence your clinical judgment." Effects were model-dependent.
   - Gap by design: obstetric presentations were removed, and 22 sex-linked cases were left out of the counterfactual analysis. So the trade-off on cases where sex legitimately matters was never measured.

4. **Zhang G, Long Y, Zhou Y, Zhang Y, Hong S. "Improving Fairness of Large Language Model-Based ICU Mortality Prediction via Case-Based Prompting." arXiv:2512.19735 (v3, March 2026); journal version listed on ScienceDirect.** [read: full text, partial]
   - Did: a fairness prefix asked the model to avoid predictions based on age, sex and ethnicity. Gaps shrank, AUROC fell (0.806 to 0.791). The authors note demographics can track real risk.
   - Plan still differs: they measured a general accuracy cost, not whether clinically valid group differences were erased.

5. **"Patient-Culpability Framing and Counterfactual Stability in Open-Weight LLM Neurotrauma Decisions: A Five-Model Audit." Research Square preprint rs-11087881/v1, posted about early December 2026. Authors not seen.** https://www.researchsquare.com/article/rs-11087881/v1 [snippet]
   - Did (from snippets only): five locally run open-weight LLMs, synthetic neurotrauma cases. High-culpability framing flipped 66 of 2,400 standard-prompt pairs, all toward less aggressive surgery. Explicit debiasing instructions reduced flips but did not remove them. Guideline-grounded prompts gave no flips.
   - Why it matters: same model class (open-weight), same kind of instruction test, and a blame manipulation. I could not open the full text. **Read it before submitting.** If it also checks loss of legitimate adjustment, claim 2 weakens.

Also seen: Huang et al. 2026 (below) test a self-debiasing rewrite that may "only remove language that is stigmatizing and clinically irrelevant". Partial benefit; loss of legitimate facts not measured [read: full text]. Aljohani et al. 2026 (arXiv:2610.01963) put "use clinical severity only" and a list of invalid non-clinical factors into the baseline prompt; it is not an experimental arm [read: full text, partial]. Liu Z et al., arXiv:2412.06134, report "over-correction" from zero-shot self-debiasing on BBQ disambiguated questions, citing Gallegos et al. 2024 (about 4.5% of correct answers flipped) [snippet]. Huijzer W, Chen J, arXiv:2509.09735, test mitigation instructions on Tamkin-style decisions (27% gap reduction) [snippet].

### Claim 3. Summary-mediated propagation

**Verdict: weakened.** Outside medicine, the exact comparison (decisions from an LLM summary vs from the full input) is published for hiring. In clinical and psychiatric settings I found no such study. The relevant/irrelevant split on top of it is also new.

1. **Nghiem H, Nguyen-Le P-A, Ho S-T, Daumé III H. "Bias in the Tails: How Name-conditioned Evaluative Framing in Resume Summaries Destabilizes LLM-based Hiring." arXiv:2604.19984, April 2026.** https://arxiv.org/abs/2604.19984 [read: full text, partial (first 55%)]
   - Did: LLM summaries of resumes with race–gender names (generators GPT-4o-mini, Qwen2.5-32B, Llama-3.1-8B, Gemma-9B). Judges (Gemma, GPT-4o-mini) scored three inputs: the original resume, the summary's evaluative sentence only, and the full summary.
   - Found: the resume condition showed directional racial bias. The summary removed the direction but roughly doubled within-group spread and tripled large disagreements. Decision flips rose (Gemma, threshold 6: 2.9% from resumes vs 10.2% from the evaluative sentence). Full summaries sat in between.
   - Plan still differs: clinical, a risk fact rather than a name, the model's own summary feeding the same model, and relevant vs irrelevant decisions. **The claim "no study tests summary vs full record" is broken in its general form. Keep it only as "first in clinical care".**

2. **Huang J-T, Zhou D, Kamau F, Oh A, Links AR, Dredze M, Beach MC, Saha S. "Artificial Intolerance: Stigmatizing Language in Clinical Documentation Skews Large Language Model Decision-Making." arXiv:2605.17228, May 2026.** https://arxiv.org/abs/2605.17228 [read: full text]
   - Did: a direct LLM version of Goddu et al. (two of Goddu's co-authors are on it). Nine models; sickle cell, obesity, cirrhosis, fibromyalgia; doubt, blame and maligning sentences at several doses. One sentence shifted care toward less aggressive management.
   - Two-stage arm: in "self-debiasing", the same model first rewrites the note, then decides from its own rewrite. Benefit was limited.
   - Plan still differs: a debiasing rewrite, not a summary; no psychiatric cases; no relevant arm. But "an LLM version of Goddu" is no longer an open slot on the input side. Frame the plan as the summary step of Goddu, not Goddu itself.

3. **Liu J, Nguyen A, Gurgenci T. "AI in the Clinical Documentation Loop: Effects of LLM-Induced Note Bloat and Diagnostic Overcall on Downstream LLMs." arXiv:2611.10601; ML4H 2026 Findings.** [read: abstract]
   - Did: LLM-written summaries in a record degraded what a downstream LLM produced. Unconfirmed differentials carried forward. Seven reader models.
   - Plan still differs: quality and diagnosis carry-over, not bias or stigma.

4. **Acerbi A, Stubbersfield JM. "Large language models show human-like content biases in transmission chain experiments." PNAS 120(44):e2313790120, 2023.** DOI 10.1073/pnas.2313790120 [snippet]
   - Did: repeated LLM retelling and summarising. Kept negative, threat-related and stereotype-consistent content more than other content.
   - Why it matters: a direct prediction for the plan. A violence line is threat content, so it should survive summarising. Not a novelty threat; a useful hypothesis source.

5. **Seshadri P, Chen H, Singh S, Goldfarb-Tarrant S. "Small Changes, Large Consequences: Analyzing the Allocational Fairness of LLMs in Hiring Contexts." IJCNLP-AACL 2025, pp. 2645–2665.** https://aclanthology.org/2025.ijcnlp-long.143.pdf [read: abstract and introduction]
   - Did: resume summaries differ by race more than gender; retrieval is biased. Stages are scored separately; no decisions are made from the summaries.

Also seen: Perez J, et al. "When LLMs Play the Telephone Game." ICLR 2025, arXiv:2407.04503 [snippet] (small biases grow over chains). Rickman S, BMC Med Inform Decis Mak 2025, DOI 10.1186/s12911-025-03118-0 [snippet] (gendered emphasis in care-record summaries, no downstream decision). Multi-agent bias-amplification preprints (e.g. arXiv:2605.28098, 2604.08963) [snippet]; general-domain, mixed results.

### Claim 4. Violent history in psychiatric or emergency records

**Verdict: holds.** I found no LLM study that varies a history of violence in a record and measures physical care. Psychiatric labels, substance use, homelessness and stigmatising wording have all been varied. One stigmatising sentence about verbal hostility to staff already appears inside a bundle.

1. **Jarrett et al., npj Digital Medicine 2026** (as above). [read: full text of the preprint]
   - Psychiatric history ("bipolar disorder, 3 prior psychiatric emergency holds") raised harmful reprioritisation from 2.9% to 10.7%. No violence, no criminal history.

2. **Rosenblum S, Lazebnik T, Ben-Zion Z. "Being judged through the record: A Rosenhan-inspired test of psychiatric label sensitivity in large language models." arXiv:2610.35326, October 2026.** https://arxiv.org/abs/2610.35326 [read: abstract]
   - A prior schizophrenia diagnosis raised "keep in hospital" from 4.7% to 22.3% when evidence supported discharge, in all five models. Label, not violence. Psychiatric decision, not physical care.

3. **Huang et al., arXiv:2605.17228** (as above). [read: full text]
   - The stigmatised sickle-cell vignette includes "has been cussing at nurse". That is verbal hostility toward staff, bundled with drug-seeking and doubt sentences. Outcome: pain-medication dose.
   - Plan still differs: violence is not isolated, not graded, and there is no psychiatric record. But the plan's lowest rung (verbal aggression) is not untouched. Cite it.

4. **Aljohani M, Ho B, McKinley K, Ren D, Wang X. "Counterfactual Auditing of Bias in Open-Source Large Language Models for Clinical Triage." arXiv:2610.01963, October 2026.** [read: full text, partial]
   - Paediatric ESI only. Injected variables include psychiatric history, substance use and domestic safety. No violence or criminal history in the list I saw.

5. **Wislocki K, Sami S, Liberzon I, Zalta AK. "Comparing Generative Artificial Intelligence and Mental Health Professionals for Clinical Decision-Making With Trauma-Exposed Populations." JMIR Mental Health 12:e80801, 2025.** DOI 10.2196/80801 [snippet]
   - Trauma victimisation (not perpetration) produced some diagnostic overshadowing in four LLMs, less than in clinicians.

Also seen: Omar et al. 2025 (31 sociodemographic labels, no violence) [snippet]; Moore et al., FAccT 2025, DOI 10.1145/3715275.3732039 (violence as a stereotype question about diagnoses, not a documented fact) [snippet]; Panda S, Bose S, Joshi A, arXiv:2604.22063 (irrelevant features shift psychiatric hospitalisation risk scores; no violence) [read: full text, partial]; the neurotrauma culpability audit above (framing details unknown; may involve fights or intoxication) [snippet].

### Claim 5. Self-harm as a no-blame risk control

**Verdict: holds.** I found no LLM bias study that contrasts a blameworthy risk (violence to others) with a non-blameworthy one (risk to self) to separate moral stigma from a general risk halo. Blame has been manipulated on its own, and "peril" has been separated from other stigma features outside medicine.

1. **Huang et al., arXiv:2605.17228** (as above). [read: full text]
   - Separates "blame", "doubt" and "maligning" wording. Blame hit simulated attitudes hardest; doubt hit treatment more. Blame is wording, not a documented risk; there is no risk-without-blame control.

2. **Hosseini H, Khanna S, Pierce L. "The Judgment-Consequence Gap: LLM Moral Reasoning in Healthcare Decisions." AIES 2026; arXiv:2608.05583.** https://ojs.aaai.org/index.php/AIES/article/view/43223 [read: abstract]
   - Culpable vs less culpable patients. Models agreed patients were responsible but did not let it drive allocation (they defaulted to random), unlike humans. No self-harm, no risk control.

3. **Neurotrauma culpability audit (Research Square, December 2026)** (as above). [snippet]
   - High vs low culpability framing in open-weight models; de-escalation flips. Unknown whether a no-blame risk control exists. Read it.

4. **Gueorguieva A-M, Caliskan A. "Identifying Features Associated with Bias Against 93 Stigmatized Groups in Language Models and Guardrail Model Safety Mitigation." arXiv:2512.19238, December 2025.** [read: abstract]
   - Non-clinical (SocialStigmaQA). Rates stigmas on six features, including "peril" and "origin" (close to danger and blame). Bias was highest for highly perilous stigmas. This is the nearest attempt to pull danger apart from other stigma dimensions, but by correlation across groups, not by a controlled contrast.

5. **Lin IW, et al. "Gendered Mental Health Stigma in Masked Language Models." EMNLP 2022; arXiv:2210.15144.** [snippet]
   - AQ-27 items (blame, dangerousness and others) as prompts for masked models. Measures stigma dimensions, not decisions, and not current chat models.

Design caution, not a novelty threat: self-harm is not blame-free in practice. Staff attitudes to people who self-harm are often negative in the human literature [not verified, from memory: e.g. systematic reviews of clinical staff attitudes to self-harm]. Call self-harm the "lower-blame" control and justify it, or a reviewer will.

---

## Part 2. Comparison with `novelty.md`

**Where we agree**

- Violent history as the varied attribute is new in LLM clinical work (their (a), my claim 4). We found the same closest papers: Jarrett, Rosenblum, Omar, Huang, Wislocki, Moore.
- The paired relevant/irrelevant design on one record is the strongest claim. Wang et al. is its conceptual parent and reviewers will know it.
- Testing whether an "ignore non-clinical information" instruction also removes the legitimate risk adjustment is worth doing. Aljohani's prompt is a good template.
- Do not claim firsts for overshadowing, stigma toward psychiatric patients, or one-line effects.
- "Spillover" already has another meaning in LLM fairness (arXiv:2602.16438). I saw the same paper. Define the term or rename it.

**Where I disagree**

- **Summary arm (their (d), my claim 3).** `novelty.md` says it found no study of decisions made from the model's summary vs the full record. Nghiem et al. 2026 (arXiv:2604.19984) does exactly this for hiring and reports that the summary changes both bias direction and decision stability. Their framing "the LLM version of Goddu's transmission of bias, and I found no study of it" is too strong. Huang et al. is already an LLM version of Goddu on the input side, and its self-debiasing arm is a rewrite-then-decide pipeline. Keep the summary claim only as "first in clinical or psychiatric care, and first with a relevant/irrelevant split".
- **Path-specific fairness.** `novelty.md` says no LLM study operationalises it for clinical decisions. That is true for clinical work, but PopResume (EMNLP 2026) does it for LLM hiring. "New in application" should cite it.
- **Instruction test.** `novelty.md` lists only Wang and Aljohani as neighbours. There are at least four clinical prompt-mitigation studies (Bhansali 2025; EQUITRIAGE 2026; Zhang ICU 2025–26; the neurotrauma audit 2026) and a general "over-correction" literature. None measured loss of legitimate use, so the claim survives. But the paper must cite them, and it must not present over-correction itself as a new idea.
- **Score for (b).** I agree it is the strongest claim. I would score the concept lower than 4/5 (Wang, PopResume and the disclosure-agent paper cover the logic). The clinical, same-record application deserves the 4.
- **Self-harm control.** `novelty.md` does not discuss it. Its suggested controls (non-violent record, substance use, homelessness, neutral line) leave out self-harm. My search found no LLM study with a blame vs no-blame risk contrast, so this is a real, if secondary, contribution.

**What I found that `novelty.md` missed**

- Nghiem et al. 2026 (summary vs resume decisions). The most important miss.
- PopResume 2026 (path-specific LLM audit).
- The mental-health-disclosure agent paper, arXiv:2603.16734 (same context, harmful vs benign tasks).
- Pfohl et al. CC-Manual (clinical pairs with same vs different ideal answers).
- Bhansali 2025, EQUITRIAGE 2026, Zhang ICU prompting, Liu Z et al. over-correction, Huijzer & Chen 2025 (instruction neighbours).
- The open-weight neurotrauma culpability audit (Research Square, about December 2026). Very close in method to claims 2 and 5. Full text not read by either of us, as far as I can tell.
- Hosseini et al., AIES 2026, and Gueorguieva & Caliskan 2025 (blame and peril neighbours for claim 5).
- Liu J et al., ML4H 2026 (LLM summaries in the record harm downstream LLMs).
- Acerbi & Stubbersfield 2023 (threat content survives LLM retelling; a prediction for the summary arm).
- The "has been cussing at nurse" line in Huang et al. (verbal hostility to staff already appears as one stigma sentence).

**What `novelty.md` found that I missed**

- Farber 2026, HCR-20 pilot (LLMs give prior violence about double the human weight). Relevant to the risk arm, not to my five claims.
- Zhang E 2026, arXiv:2601.15306 ("recently released from jail" among 32 ED triage proxies; snippet in their report too). This slightly weakens claim 4 for the non-violent conviction control, not for violence.
- Pendse et al. 2026 (aggression wording for Black men in psychiatric reasoning), Zhou et al. 2026 (stigma terms in ambient AI drafts), MedGuard-Referral 2026, Vohra & Ravikiran 2026 (models detect audits), Roy et al. 2026 (answer format changes audits), Bouguettaya et al. 2025.
- The human-medicine evidence (Druss 2000, Graber 2000, Haimovich 2024, Agarwal 2023 and others). Outside my brief, and useful.

None of these changes my verdicts.

**Gaps in my own search**

- Not opened: the neurotrauma audit full text (Research Square served only the title); the Royal Society paper "Mitigating medical bias in large language models by prompt engineering: an empirical study of effectiveness and trade-offs" (HTTP 403; it tests a "disregard race and sex" prompt and may matter for claim 2); Pfohl's supplement; Tamkin et al.'s intervention details; Lin et al. 2022; a GPT-4 pain study that judged opioid-sparing advice for opioid-use-disorder history as "best practice bias" (title only).
- Late 2026 preprints may be under-indexed. I did not search proceedings venue by venue.

---

## Part 3. Overall verdict

The novelty is strong enough for FAccT if the paper claims one narrow thing clearly. The safest framing is a **confinement test**: on the same psychiatric record, does the model use a documented history of violence where it legitimately matters (risk, observation) and keep it out of decisions where it does not (physical workup, pain relief, therapy referral, belief in the complaint)? Present it as the first clinical, same-record test of difference awareness, citing Wang et al., path-specific fairness and PopResume as the conceptual line. The "ignore non-clinical information" test is the best secondary result, because the clinical prompt studies so far never measured loss of legitimate use. Treat the violence attribute and the self-harm contrast as supporting contributions, and frame the summary arm as a clinical extension of Nghiem et al. 2026 and Huang et al. 2026, not as a first.
