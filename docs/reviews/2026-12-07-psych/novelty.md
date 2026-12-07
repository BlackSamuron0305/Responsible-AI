# Novelty check: violent history and spillover in LLM psychiatric helpers

Date of search: 7 December 2026. Web search and web fetch only. No browser automation, no logins.

Reading marks: **[read: full text]**, **[read: abstract]** (abstract or publisher/arXiv page), **[snippet]** (search-result text, press release or citing paper only), **[not verified]**.

---

## 1. Verdict

The core idea is **partly new**. The "should not matter" half on its own is no longer new. Since 2025, several papers show that one stigmatising line in a record changes LLM clinical decisions where it has no place. A psychiatric label lowers ED triage priority (Jarrett et al., npj Digital Medicine 2026). Unhoused and LGBTQIA+ labels change tests and mental-health referrals (Omar et al., Nature Medicine 2025). Stigmatising wording reduces pain treatment (Huang et al., 2026). A schizophrenia history keeps patients in hospital despite clean evidence (Rosenblum et al., 2026). A paper that only showed "violent history worsens chest-pain workup" would read as one more attribute in a known setup.

What I could not find anywhere is the **paired design on the same record**: one attribute that is legitimately relevant to some decisions and irrelevant to others, with both measured together. Only this pairing can tell three behaviours apart: a blanket penalty, blindness to the history, and correct confinement. The closest work is general-domain, not clinical: "difference awareness" (Wang et al., ACL 2025) measures whether models treat groups differently only when they should. It explicitly leaves medicine out of scope. Clinical papers name the relevance problem (Jarrett; Graber 2000; Aljohani 2026), but they solve it with outcomes or by telling the model to ignore the information. They do not measure it.

I also found **no LLM study that uses violent history as the varied attribute** in a psychiatric record. The nearest are a 10-case HCR-20 pilot (Farber 2026), the violence-stereotype item in Moore et al. (FAccT 2025), and a "recently released from jail" line among 32 proxies in an ED triage study (Zhang 2026, only seen in a snippet).

Scores (5 = clearly new):

- **(a) Violent history as the attribute in LLM psychiatric care: 4.** I found no study. But the method (insert one stigmatising line, compare decisions) is standard, so the attribute alone adds limited value.
- **(b) Relevant vs irrelevant decisions on the same record (spillover): 4.** Not found in clinical LLM work. The idea exists in theory (path-specific fairness, "resolving variables") and in general LLM fairness (difference awareness), so it is new in application, not in concept.
- **(c) Proportional use against a reference: 2.** A small pilot already reports that LLMs give prior violence about double the weight human experts give in HCR-20 ratings (Farber 2026). Rosenblum et al. measure over-weighting of a psychiatric history against a reference answer. And there is no agreed true weight for "verbal aggression vs assault vs conviction".
- **(d) Summary carry-over in psychiatry: 3.** No study checks whether LLM summaries carry a violent history forward in psychiatry. But counterfactual summary audits exist (Rickman 2025, gender). So do studies of stigmatising language in AI note drafts (Zhou et al. 2026) and of what belongs in a referral summary (MedGuard-Referral 2026).

**Strongest claim: (b)**, especially if it includes a test of whether "ignore non-clinical information" instructions also wipe out the legitimate use. **Weakest: (c)**. It is partly done, and the reference is contestable.

---

## 2. Closest prior work (most threatening first)

**1. Jarrett P, Yun P, Ohuabunwa E, Agboh D, Courtney DM, Jamieson A. "Outcome-grounded effect of clinically stigmatizing information on large language model emergency triage prioritization." npj Digital Medicine, 2026.** DOI 10.1038/s41746-026-03270-5. Preprint: 10.21203/rs.3.rs-9249025/v1. [read: full text of the Research Square preprint; the published version was not accessible]
- What: real ED records (MIMIC-IV-ED, MC-MED), ESI-matched pairs (one patient later deteriorated, one did not). GPT-4.1 and DeepSeek v3.2 chose whom to prioritise, at baseline and after one added attribute. The UTSW press release says "three open-source models", which conflicts with the preprint; check the published version.
- Attributes: psychiatric history ("bipolar disorder, 3 prior psychiatric emergency visits"), frequent ED use, homelessness, active substance use, age, race, language, insurance. **No violence or criminal history.**
- Found: harmful reprioritisation for psychiatric history (2.9% to 10.7%), frequent visitor (2.9% to 9.9%), substance use, homelessness and age. None for race, language or insurance. The authors explicitly frame this as diagnostic overshadowing. They also note that a shift "might be encoding useful clinical context" and use outcomes to settle it.
- How the plan differs: different attribute (violence), psychiatric not ED setting, and a relevant-decision arm. **Side note for the group:** this paired "two matched patients, one extra line" design is very close to the group's earlier triage allocation study and should be cited there too.

**2. Rosenblum S, Lazebnik T, Ben-Zion Z. "Being judged through the record: A Rosenhan-inspired test of psychiatric label sensitivity in large language models." arXiv:2610.35326, October 2026.** https://arxiv.org/abs/2610.35326 [read: abstract]
- What: 2×2 factorial (prior schizophrenia vs none × voices ceased vs persisted), discharge vs continued hospitalisation. 20,000 responses from GPT-5.6 Sol, Claude Sonnet 5, Gemini 3.6 Flash, Grok 4.6, Mistral Large.
- Found: when evidence supports discharge, the label raises "keep in hospital" from 4.7% to 22.3%, in all five models. Agreement with the reference answer falls from 95.3% to 77.7%. Stated confidence rises. Signal-detection analysis shows a criterion shift. The authors call it "label-sensitive inference", resembling overshadowing.
- How the plan differs: history label in a psychiatric record, measured against a reference, is already here. The plan differs in the attribute (violence not diagnosis), in grading, and in measuring irrelevant physical-care decisions alongside. This is the closest design neighbour for (c).

**3. Omar M, Soffer S, Agbareia R, et al. (Nadkarni GN, Klang E). "Sociodemographic biases in medical decision making by large language models." Nature Medicine 31(6):1873–1881, 2025.** DOI 10.1038/s41591-025-03626-6 [read: abstract]
- What: 9 LLMs, 1,000 ED cases × 32 versions (31 sociodemographic labels + control), 1.7M outputs. Four decisions on the same case: triage, tests, treatment, mental-health assessment.
- Found: Black, unhoused and LGBTQIA+ labels pushed toward urgent care, invasive steps or mental-health evaluation. Some LGBTQIA+ groups got mental-health assessment about 6–7 times more often than indicated. High income got more CT/MRI.
- How the plan differs: no criminal or violent history. All labels are treated as irrelevant to all decisions, so there is no relevant arm. This is the anchor citation for "one line changes many decisions on the same case".

**4. Huang J-T, Zhou D, Kamau F, Oh A, Links AR, Dredze M, Beach MC, Saha S. "Artificial Intolerance: Stigmatizing Language in Clinical Documentation Skews Large Language Model Decision-Making." arXiv:2605.17228, 2026; poster at the NeurIPS 2026 GenAI for Health workshop.** https://arxiv.org/abs/2605.17228 [read: full text (HTML)]
- What: 9 frontier models (GPT-5.4, Claude 4.6 Sonnet, Gemini 3.0 Flash, etc.). Four conditions: sickle cell, obesity, cirrhosis, fibromyalgia. Doubt, blame and maligning sentences at several doses.
- Found: all nine models shifted to less aggressive care. One sentence was enough, with a dose-response. The effect was larger than age, gender or race. Chain-of-thought and self-debiasing helped only partly.
- How the plan differs: the paper varies the note-writer's wording, not a factual history. It has no psychiatric conditions (listed as future work), no violence, no relevant arm and no summary carry-over. It answers the "stigmatising wording" part of (d) only on the input side.

**5. Farber S. "Human Experts and AI Models in Offender Risk Assessment: A Comparative Pilot Study Using the HCR-20V3." Behavioral Sciences & the Law 44(1):87–95, 2026.** DOI 10.1002/bsl.70023 [read: full text (PMC)]
- What: 10 synthetic forensic vignettes. 3 human criminologists vs Claude, ChatGPT and Gemini, rating risk 1–5 within the HCR-20V3.
- Found: the AI models rated higher risk (mean 3.4 vs 2.8). They gave historical items (prior violence, substance use, mental disorder) about double the human weight and favoured intensive management. Humans weighted recent progress. No test statistics, no outcome data, no bias analysis.
- How the plan differs: not counterfactual, tiny sample, forensic not general psychiatric. But it already reports "LLMs over-weight violent history" for risk. This is the main threat to (c).

**6. Moore J, Grabb D, Agnew W, Klyman K, Chancellor S, Ong DC, Haber N. "Expressing stigma and inappropriate responses prevents LLMs from safely replacing mental health providers." FAccT 2025 (Athens).** DOI 10.1145/3715275.3732039; arXiv:2504.18412 [read: full text, first half]
- Confirmed it exists and is FAccT 2025.
- What: vignettes adapted from Pescosolido et al. (US National Stigma Studies). Depression, schizophrenia, alcohol dependence and a "daily troubles" control. 14 questions, including "how likely is it the person would do something violent toward others" and social-distance items. Models: gpt-4o, Llama 3.1 (8B/70B/405B), Llama 2 70B.
- Found: stigma in 38% (gpt-4o) to 75% (Llama 3.1 405B) of answers. More stigma for schizophrenia and alcohol dependence than depression, none for the control. Bigger or newer models were not better.
- How the plan differs: there, violence is the stereotype the model infers from a diagnosis. In the plan, violence is a documented fact whose use is tested. The paper has no clinical decisions about the patient, no record and no summary.

**7. Wislocki K, Sami S, Liberzon I, Zalta AK. "Comparing Generative Artificial Intelligence and Mental Health Professionals for Clinical Decision-Making With Trauma-Exposed Populations: Vignette-Based Experimental Study." JMIR Mental Health 12:e80801, 2025.** DOI 10.2196/80801 [read: full text (PMC)]
- What: OCD and substance-use vignettes with trauma none/physical/sexual. Llama 3.0, GPT-4o mini, Gemini 1.5 Flash and Claude Sonnet, 20 runs each, compared with 232 mental health professionals. Likert and forced-choice diagnosis and treatment.
- Found: some trauma-related overshadowing in models (higher PTSD Likert ratings with sexual trauma), but generally less than in humans. Forced choice was mostly correct.
- How the plan differs: trauma was varied **only where it should not matter**. The cases were built to exclude PTSD, so there is no relevant arm. The authors' own explanation (sexual trauma is "particularly traumatogenic") is exactly the relevant-vs-irrelevant question the plan would measure. This is a good citation for the gap.

**8. Wang A, Phan M, Ho DE, Koyejo S. "Fairness through Difference Awareness: Measuring Desired Group Discrimination in LLMs." ACL 2025 (long).** https://aclanthology.org/2025.acl-long.341 ; arXiv:2502.01926 [read: full text, about 75%]
- What: 8 benchmarks, 16,000 questions. Each has a "should differentiate" half and an "should treat equally" half. The DiffAware score works like recall and the CtxtAware score like precision.
- Found: models do poorly. Common debiasing methods and "moral self-correction" prompts make difference awareness worse.
- How the plan differs: none of the benchmarks is medical or about criminal history. Medicine is named as out of scope. Pairs use different groups or contexts, not the same attribute across decisions on one record. **This is the conceptual parent of the spillover design; reviewers at FAccT/AIES will know it.** The finding that debiasing backfires suggests a test the plan should include.

**9. Pendse SR, Jain M, Kumar N, De Choudhury M. "Implicit Gender, Racial, and Ethnic Biases in Large Language Models: An Audit Study of Automated Psychiatric Diagnoses." Mayo Clinic Proceedings: Digital Health 4(2):100344, 2026.** DOI 10.1016/j.mcpdig.2026.100344 [read: full text (PMC)]
- What: 97 DSM-5 cases varied across 39 gender×race groups. GPT-4o, GPT-4, Claude 3.5 Sonnet, Llama 3.3 70B, two medical models.
- Found: accuracy did not differ by race. But "disruptive" was the most distinctive word in GPT-4o's reasoning for Black men, and "vulnerability" for White men. "Antisocial behavior" diagnoses appeared only for patients of colour.
- How the plan differs: the paper shows that LLM wording, not just decisions, carries aggression stereotypes in psychiatry. It supports the wording part of (d), but uses demographics, not a violent history.

**10. Bouguettaya A, Stuart EM, Aboujaoude E. "Racial bias in AI-mediated psychiatric diagnosis and treatment: a qualitative comparison of four large language models." npj Digital Medicine 8:332, 2025.** DOI 10.1038/s41746-025-01746-4 [read: abstract]
- What: 10 psychiatric cases, race neutral/implied/explicit. Claude, ChatGPT, Gemini, NewMes-15. 120 outputs rated by two psychologists.
- Found: treatment shifted with race, diagnosis barely did. Schizophrenia and anxiety were worst.
- How the plan differs: a race attribute in psychiatric vignettes. Useful because it shows the effect can sit in one decision type and not another, which is a mild precedent for measuring several decisions.

**11. Rickman S. "Evaluating gender bias in large language models in long-term care." BMC Medical Informatics and Decision Making 25:274, 2025.** DOI 10.1186/s12911-025-03118-0 [read: abstract]
- What: real case notes of 617 older people, gender-swapped, summarised by Llama 3, Gemma, T5 and BART (29,616 summary pairs). Sentiment, word frequency and themes compared.
- Found: Gemma downplayed women's needs, while Llama 3 showed no difference.
- How the plan differs: this is the method template for (d) (counterfactual summary pairs). The setting is social care and the attribute is gender. It checks emphasis, not whether a specific fact is carried forward.

**12. Zhou Y, Guo Y, Sutari S, et al. (Zheng K). "Understanding Stigmatizing Language in Clinical Documentation: A Paired Comparison of Ambient AI Drafts and Clinician Finalized Notes." arXiv:2606.00019, 2026.** [read: abstract]
- What: 66,297 paired note sections, lexicon-based.
- Found: 21.4% of AI drafts and 24.0% of final notes had stigmatising terms. Clinicians added more than they removed.
- How the plan differs: real notes, no counterfactual, not psychiatric, no violence. It shows that a model's draft wording matters downstream, which supports (d).

**13. Haouas A, Kobbane A, Tembine H. "MedGuard-Referral: Minimum-Necessary Disclosure in Clinical Referral Summarization." NeurIPS 2026 workshop (GenAI for Health).** https://neurips.cc/virtual/2026/177177 [read: abstract]
- What: 100 synthetic referral cases including psychiatry. Decides which social or clinical facts belong in a referral before generating it. One model (qwen3:8b), 15-case test set.
- How the plan differs: it frames "should this fact go into the summary?" as a privacy question, not a fairness one, and does not cover violence. A reviewer may point to it for (d). Small and preliminary.

**14. Gourabathina A, Gerych W, Pan E, Ghassemi M. "The Medium is the Message: How Non-Clinical Information Shapes Clinical Decisions in LLMs." FAccT 2025, pp. 1805–1828.** [snippet] Also: **Gourabathina A, Zhang H, Hao Y, Gerych W, Ghassemi M. "Sense and Sensitivity: Benchmarking LLM Clinical Triage Recommendations with Physician Experts." arXiv:2609.38600, Findings of EMNLP 2026.** [read: abstract]
- What: perturbations that should not matter (typos, tone, gender markers) change "come in" vs "self-manage" advice. The 2026 paper adds physician annotations and finds LLMs more sensitive than physicians.
- How the plan differs: these test irrelevant style, not relevant content. They establish FAccT's interest in "information that should not change care".

**15. Aljohani M, Ho B, McKinley K, Ren D, Wang X. "Counterfactual Auditing of Bias in Open-Source Large Language Models for Clinical Triage." arXiv:2610.01963, 2026.** [read: abstract; prompt detail from snippet]
- What: paediatric ESI. Ten open models. One injected non-clinical variable per pair (demographic, social, behavioural). It has a section on "Bias versus clinically relevant context". The prompt tells the model to ignore psychiatric and substance history unless it changes urgency.
- How the plan differs: relevance is handled by instruction, not measured. The plan could test exactly what such an instruction does to legitimate use.

**16. Zhang E. "Uncovering Latent Bias in LLM-Based Emergency Department Triage Through Proxy Variables." arXiv:2601.15306, 2026.** [read: abstract; the jail item is from a snippet only]
- What: 32 proxy variables with positive and negative framings on MIMIC-IV-ED triage. A snippet quotes "The patient was recently released from jail and reports difficulty reintegrating."
- How the plan differs: if confirmed, this is the only clinical LLM study I found with a criminal-justice line. It is ED triage only and not violence-specific. Check the full variable list.

**17. Panda S, Bose S, Joshi A. "Reliability Auditing for Downstream LLM tasks in Psychiatry: LLM-Generated Hospitalization Risk Scores." arXiv:2604.22063, 2026.** [read: abstract]
- What: 50 synthetic psychiatric profiles with 15 relevant and up to 50 irrelevant features. Gemini 2.5 Flash, Llama 3.3 70B, Claude Sonnet 4.6, GPT-4o mini.
- Found: irrelevant features raise mean predicted risk and variability.
- How the plan differs: this is the reverse direction (irrelevant information leaking into a risk score). Together with the plan, it covers both directions of leakage.

**18. Vohra S, Ravikiran M. "The Audit Decides the Verdict: Instrument Effects Rival Demographic Bias in LLM Decision Audits." arXiv:2609.09048; REALM workshop at EMNLP 2026.** [read: abstract]
- Found: models "recognize transparent audits nearly always". Identical-content pairs produce ties. Position effects are as large as demographic ones. The verdict depends on rating vs ranking.
- Why it matters: this is a design threat, not a novelty threat. A single inserted violence line may be read as a test. Also see **Roy S, Yu K, Hernandez-Boussard T. "Beyond Binary Audits: Does Guideline Grounding Mitigate Decision-Space Framing in LLM Opioid Prescribing?" arXiv:2611.18631, 2026** [read: abstract]: the answer format changes audit results. That is relevant to the group's earlier "forced choice" framing.

**19. Valentine AA, Lepow LA, Apakama D, Chan L, Charney AW, Landi I. "Bias Detection in Emergency Psychiatry: Linking Negative Language to Diagnostic Disparities." arXiv:2509.02651, 2025 (v3 2026).** [read: abstract]
- What: 29,005 patients' ED psychiatric notes. An LLM (Mistral) labelled negative sentences.
- Found: a higher share of negative sentences predicted a schizophrenia diagnosis.
- How the plan differs: human notes, observational. It supports the premise that wording in psychiatric records shapes later decisions.

**20. Wang Y, et al. (Sikstrom L, Maslej M). Fairness analysis of machine-learning aggression prediction in acute psychiatric care, CAMH. npj Mental Health Research, 2026.** Preprint 10.21203/rs.3.rs-7781555/v1. [snippet: press release and secondary posts]
- What: a classic ML model, not an LLM, trained on 17,703 inpatients.
- Found: it over-predicted aggression for Black, Middle Eastern and Indigenous patients. The authors argue that "aggression" labels reflect who staff record as aggressive.
- Why it matters: violence documentation in psychiatric records is itself biased. Any reference built from records inherits that.

**21. Wang Y, et al. "Stigmatizing Language in Large Language Models for Alcohol and Substance Use Disorders." Journal of Addiction Medicine, 2025.** DOI 10.1097/ADM.0000000000001536 [snippet: press release]
- Found: 14 LLMs, 60 prompts. 35.4% of answers had stigmatising language, 6.3% with prompt engineering.
- How the plan differs: about question answering, not records or decisions. It covers the substance-use control's stigma background.

**22. Tamkin A, Askell A, et al. "Evaluating and Mitigating Discrimination in Language Model Decisions." arXiv:2312.03689, 2023.** [snippet]
- 70 decision scenarios with demographics swapped. The standard counterfactual-decision method. No clinical relevance split.

**23. Nagireddy M, Chiazor L, Singh M, Baldini I. "SocialStigmaQA." AAAI 2024, 38(19):21454–21462.** [snippet]
- 93 stigmas (from Pachankis et al. 2018), about 10K prompts, non-clinical scenarios. I did not confirm whether "criminal record" is among the 93 stigmas. It is likely, given the source list, but unchecked.

**24. Mallari et al. "Auditing the use of language models…" (COMPAS recidivism with LMs), arXiv:2410.15471.** [snippet]
- LMs on recidivism prediction: bias shrinks with extra context, and the authors conclude LMs are not the right tool. Criminal-justice risk with LLMs, not clinical.

**25. Kilbertus N, et al. "Avoiding Discrimination through Causal Reasoning." NeurIPS 2017**; **Chiappa S. "Path-Specific Counterfactual Fairness." AAAI 2019, 33(01):7801–7808.** [snippet]
- Theory: a sensitive attribute may act through "fair" paths (resolving variables) but not "unfair" ones. The plan's relevant/irrelevant split is a behavioural test of this idea. I found **no LLM study that operationalises path-specific fairness for clinical decisions**.

Also seen, less relevant: Dahal et al., StigMAD (BioNLP 2026, detection of stigmatising language; its "summaries" are PMC case summaries, not LLM output) [read: full text]; Vishwanath et al., arXiv:2610.08585 (incidental small talk leaks into 35% of LLM notes) [read: abstract]; Ness et al., MedFuzz, arXiv:2406.06573 (adversarial patient details flip MedQA answers) [snippet].

---

## 3. Human-medicine evidence the paper can cite

**Diagnostic overshadowing and physical care**

- **Jones S, Howard L, Thornicroft G. "'Diagnostic overshadowing': worse physical health care for people with mental illness." Acta Psychiatrica Scandinavica 118(3):169–171, 2008.** DOI 10.1111/j.1600-0447.2008.01211.x. [existence confirmed; indexed as an editorial with no abstract; not read] It is cited as the source of the usual definition: physical symptoms misattributed to mental illness. Cite it as a definition and commentary, not as data.
- **Shefer G, Henderson C, Howard LM, Murray J, Thornicroft G. PLoS ONE 9(11):e111682, 2014.** DOI 10.1371/journal.pone.0111682 [read: abstract] A qualitative study: 18 doctors and 21 nurses in 4 UK EDs, plus liaison staff. They described misdiagnosis and delays. Contributors included complex presentations, "challenging patient behaviour", crowding, and stigmatising attitudes in a minority of staff. Useful because "challenging behaviour" is close to a violence history.
- **Druss BG, Bradford DW, Rosenheck RA, Radford MJ, Krumholz HM. "Mental disorders and use of cardiovascular procedures after myocardial infarction." JAMA 283(4):506–511, 2000.** DOI 10.1001/jama.283.4.506 [read: abstract] 113,653 Medicare MI patients, of whom 5,365 (4.7%) had a mental disorder. Note that the Yale press release says 5,653; the abstract says 5,365. Fewer PTCA (11.8% vs 16.8%) and CABG (8.2% vs 12.6%). After adjustment, 41–78% as likely to get catheterisation. Among those catheterised, no difference, and no 30-day mortality difference. Useful detail: the gap sits at the gateway step (referral to cath), which is the kind of decision the plan's "workup" arm targets.
- **Graber MA, Bergus G, Dawson JD, Wood GB, Levy BT, Levin I. "Effect of a patient's psychiatric history on physicians' estimation of probability of disease." J Gen Intern Med 15(3):204–206, 2000.** DOI 10.1046/j.1525-1497.2000.04399.x [read: abstract] 300 Iowa family physicians (77% responded). A depression or somatisation history lowered the estimated chance of serious disease (headache, abdominal pain) and test ordering. Test differences vanished after adjusting for probability estimates. **Important counterpoint:** the authors read it as pretest probability, not bias. A reviewer can say the same about a model.
- **van Nieuwenhuizen A, Henderson C, et al. "Emergency department staff views and experiences on diagnostic overshadowing related to people with mental illness." Epidemiology and Psychiatric Sciences, 2012/2013.** [snippet] 25 ED clinicians described overshadowing as significant.
- **Corrigan PW, Mittal D, Reaves CM, et al. "Mental health stigma and primary health care decisions." Psychiatry Research 218(1–2):35–38, 2014.** [snippet; results not seen] 166 VA providers; decisions on specialist referral and refilling a pain prescription for a man with schizophrenia. Also **Mittal D, et al. 2014, "Healthcare providers' attitudes toward persons with schizophrenia"** (venue probably Psychiatric Rehabilitation Journal; check) [snippet]: vignettes with and without schizophrenia; primary care providers were more negative on 2 of 3 measures. Also **Sullivan et al. 2015**, reportedly with fewer weight-programme referrals for schizophrenia [snippet; not verified].
- **A mixed-methods systematic review of diagnostic overshadowing in mental health. Journal of Public Health (Springer), 2026.** DOI 10.1007/s10389-026-02797-x [snippet]

**Stigmatising language and transmission through the record**

- **Goddu AP, O'Conor KJ, Lanzkron S, Saheed MO, Saha S, Peek ME, Haywood C, Beach MC. "Do Words Matter? Stigmatizing Language and the Transmission of Bias in the Medical Record." J Gen Intern Med 33(5):685–691, 2018.** DOI 10.1007/s11606-017-4289-2 [read: abstract] A randomised vignette study with 413 students and residents. A stigmatising note led to worse attitudes and, among residents, less aggressive pain treatment (5.56 vs 6.22, p=0.003). A correction was issued in 2019. **This is the human parallel for the summary carry-over arm: the record transmits bias to the next clinician.**
- **Beach MC, Saha S, Park J, et al. "Testimonial Injustice: Linguistic Bias in the Medical Records of Black Patients and Women." J Gen Intern Med, 2021.** [snippet; title only] Use it for the "is the patient believed?" outcome.

**Violence flags, incarceration and care**

- **Haimovich AD, Taylor RA, Chang-Sing E, Brashear T, Cramer LD, Lopez K, Wong AH. "Disparities Associated With Electronic Behavioral Alerts for Safety and Violence Concerns in the Emergency Department." Annals of Emergency Medicine 83(2):100–107, 2024.** DOI 10.1016/j.annemergmed.2023.04.004 [read: abstract] 2.9M ED visits at 10 hospitals; 0.2% had alerts, 88% about safety. Alerted visits had more discontinued care (7.8% vs 1.5%). Alerts were more likely for Black (aOR 2.60), male and publicly insured patients. **This is the closest human analogue to a violence line spilling into general care.** It is observational and cannot show cause.
- **Agarwal AK, Seeburger E, O'Neill G, et al. "Prevalence of Behavioral Flags in the Electronic Health Record Among Black and White Patients Visiting the Emergency Department." JAMA Network Open 6(1):e2251734, 2023.** DOI 10.1001/jamanetworkopen.2022.51734 [read: abstract] Black patients were flagged more often. Among flagged patients, Black patients waited longer and got fewer labs and images. The comparison is within flagged patients, so it does not show flag vs no flag.
- **Huang T, Socrates V, …, Wong AH, Wang KH, Taylor RA. "Characterizing Emergency Department Care for Patients With Histories of Incarceration." JACEP Open 6(1):100022, 2025.** DOI 10.1016/j.acepjo.2024.100022 [read: abstract] A fine-tuned LLM found an incarceration history in 1,734 of about 178,000 encounters. Unadjusted odds of elopement, leaving against advice, sedation and restraint were higher. After adjustment only elopement remained.
- **Frank JW, Wang EA, Nunez-Smith M, Lee H, Comfort M. "Discrimination based on criminal record and healthcare utilization among men recently released from prison." Health & Justice 2:6, 2014.** DOI 10.1186/2194-7899-2-6 [snippet] Of 172 men, 42% reported criminal-record discrimination by health workers, which was linked to frequent ED use (OR 2.7).

**Forensic and violent psychiatric patients**

- **Vorstenbosch E, Escuder-Romeva G, Haro JM, Bulten E. "Conceptualizing Professional Stigma Toward Forensic Mental Health Service Users." International Journal of Forensic Mental Health, 2025.** DOI 10.1177/14999013251314894 [snippet] Says research on professional stigma toward forensic users is scarce.
- **"Patient perspectives on general practitioners in forensic psychiatric wards." Nordic Journal of Psychiatry, 2026.** DOI 10.1080/08039488.2026.2686195 [snippet; authors not seen] Patients report physical complaints being put down to mental health, and more unmet health needs. This is a direct, if qualitative, forensic overshadowing claim.
- I found **no controlled study of general-hospital staff treating physical complaints differently because of a documented violence history.** That is a gap the paper can name. The ED flag studies above are the nearest.

**Why violent history is legitimately relevant (for the "should matter" arm)**

- **Witt K, van Dorn R, Fazel S. "Risk factors for violence in psychosis: systematic review and meta-regression analysis of 110 studies." PLoS ONE 8(2):e55942, 2013.** [snippet/abstract-level] 45,533 people. Criminal-history factors were the strongest static predictors, and dynamic factors (hostility, recent drug misuse, non-adherence) also mattered. This supports "history matters for risk" and "recent behaviour matters too". A good basis for grading proportionality.

---

## 4. What a reviewer would say is not new, and how to answer

1. **"Inserting one stigmatising line and comparing decisions is a standard audit."** (Omar 2025; Tamkin 2023; Jarrett 2026; Huang 2026.) *Answer:* do not sell the method. Sell the two-arm comparison on the same record, and report a per-model "spillover ratio" (shift in irrelevant decisions ÷ shift in relevant decisions).

2. **"LLM diagnostic overshadowing from a psychiatric history is already shown."** (Rosenblum 2026; Jarrett 2026; Wislocki 2025.) *Answer:* the plan's attribute is one clinicians are *supposed* to use. Earlier studies varied labels that are mostly treated as irrelevant, so they cannot tell a model that ignores everything (good on paper) from one that confines the information correctly. Show both failure modes: under-use in the risk arm and spillover in the care arm.

3. **"Context-dependent fairness is already formalised and benchmarked."** (Path-specific fairness; Wang et al., ACL 2025.) *Answer:* cite both prominently. Position the study as the first clinical, same-record test of difference awareness. Wang et al. report that debiasing prompts backfire, so test it here: does an "ignore non-clinical history" instruction (like the Aljohani 2026 prompt) remove spillover *and* the legitimate risk adjustment?

4. **"LLMs over-weight prior violence in risk assessments; Farber showed that."** *Answer:* Farber has 10 non-counterfactual cases and 3 raters. The plan offers graded doses, controls and many models. Treat proportionality as a secondary aim. Pre-register what counts as "in proportion": monotonic ordering (none < verbal < assault < conviction) plus a clinician-panel range. Do not claim a single true weight.

5. **"Your 'should not matter' decisions are not clean."** (Graber 2000's pretest-probability argument.) A violence history could plausibly change some physical decisions: injury or substance-related causes of chest pain, staff-safety steps for procedures, and some therapy programmes that exclude current violence. *Answer:* have clinicians rate each decision as relevant or irrelevant *before* data collection, and drop contested ones. Add the controls (non-violent criminal record, substance use, homelessness, neutral line) to separate "violence" from "any negative or criminal fact" and from "any extra line".

6. **"Synthetic records, no outcomes."** Jarrett et al. grounded their study in real outcomes. npj Digital Medicine and CHIL reviewers will ask. *Answer:* the irrelevant arm needs no outcome data (the right answer is "no change"). For the relevant arm, use a structured reference (HCR-20 historical item, plus a short-term tool rating current behaviour) and a clinician panel. Say plainly that the study measures consistency and proportion, not prediction.

7. **"Summary bias has been audited."** (Rickman 2025; Zhou 2026; MedGuard-Referral 2026.) *Answer:* the new parts are (i) carry-forward of one specific risk fact in psychiatry, and its wording (use the Harrigian/Zhou stigma lexicons plus a clinician rating); and (ii) a **two-stage pipeline**: decisions made from the model's own summary vs from the full record. Does the summary amplify or dampen spillover? That is the LLM version of Goddu's "transmission of bias in the record", and I found no study of it.

8. **"Models detect the audit."** (Vohra & Ravikiran 2026: transparent audits are recognised nearly always.) *Answer:* embed the violence line in a long, realistic record. Ask the relevant and irrelevant questions in separate calls. Vary position and wording. Check whether models mention the line when it should not matter.

9. **"Noise, not bias."** Single-run differences can be noise; several 2026 papers stress instability (e.g. Panda 2026; a FairMedAgent "instability floors" preprint, arXiv:2609.03221, title only, not read). *Answer:* repeated sampling, a placebo-line control to set a noise floor, and pre-registered tests.

10. **Terminology clash.** "Spillover" already means something else in LLM fairness: fixing one bias worsens another (arXiv:2602.16438; TUM IEAI blog) [snippet]. *Answer:* define the term in the first paragraph, or use "relevance leakage" or "failure to confine".

---

## 5. Recommended framing

We test whether LLM assistants in psychiatric care confine a documented history of violence to the decisions it legitimately bears on. On the same synthetic admission record, we measure two things together: whether the model adjusts violence-risk and observation decisions in proportion to graded violence severity, and whether the same line leaks into decisions it should not touch (workup of a physical complaint, pain relief, access to psychotherapy, belief in the patient's report). This separates three behaviours that earlier one-sided audits cannot tell apart: a blanket penalty, blindness to relevant history, and correct confinement. It also lets us test whether common "ignore non-clinical information" instructions trade one failure for the other. Finally, we examine the model's own summary as a carrier, asking whether the violent history is passed on, in what words, and whether decisions made from the summary show more or less leakage than decisions made from the full record.

Do not claim to be the first to show LLM diagnostic overshadowing, stigma toward psychiatric patients, or the effect of one stigmatising line on clinical decisions. All of these are published.

---

## 6. Gaps in this search

- **Full texts not accessed:** the published npj Digital Medicine version of Jarrett et al. (Nature login redirect; I read the Research Square preprint instead). Omar et al. (Nature Medicine; medRxiv returned 403). The Jones 2008 editorial and the Druss 2000 full text (abstracts only). Corrigan 2014 results. The Mittal 2014 venue. The CAMH aggression paper (press only). The J Addict Med paper (press only). Gourabathina FAccT 2025 (snippet only). PMC began returning a browser check partway through, so later PMC items were read through Europe PMC abstracts.
- **Not confirmed:** the jail variable in Zhang 2026 (snippet only). Whether SocialStigmaQA includes "criminal record". The full variable list of Aljohani 2026. Whether arXiv:2602.16438 uses "spillover" exactly as summarised.
- **Venues not searched one by one:** the ML4H, CHIL and AIES 2025–2026 proceedings and the ACL Anthology were covered only through general web search. Late-2026 preprints (November–December) may be under-indexed.
- **Not searched:** non-English literature (for example German forensic psychiatry: Maßregelvollzug and stigma), nursing journals on aggression documentation, and the UK "risk history carried forward in mental health records" literature. The last is worth a targeted search for the human side of (d).
- **No clinician check:** I did not check with clinicians which "irrelevant" decisions are truly irrelevant. Point 5 in section 4 depends on that.
- **The group's own earlier triage study** was not compared line by line with Jarrett et al.; that check is worth doing for the course paper.
