# Reviewer 4 (NLP evaluation): "Answer Options Decide a Tie Audit"

Reviewed 6 December 2026, as for ACL/EMNLP 2027 (main or Findings) or the NeurIPS Datasets and Benchmarks track. My angle: how LLMs are evaluated, prompt sensitivity, answer-format effects (forced choice against abstention, multiple-choice artefacts, position and label bias), reasoning models and LLM judges.

What I read: `paper/main.pdf` (main text and the appendices on models, examples, design, the planned round 4 and the steering experiment); `paper/appendix/A2-models.tex`, `A3-design.tex`, `B-examples.tex`, `D2-planned.tex`, `F-mechanism.tex`; `paper/generated/appendix_examples*.tex`; every file in `experiment/variants/`; `experiment/patients/backgrounds-*.csv`; two scenario folders; `experiment/inputs/README.md`, `prompts_README.md` and `records/README.md`, plus the start of `records.csv`; `kit/runs/models.csv`, `partitions.csv`, `study3.csv`, `study1-api.csv` and two round-4 run files. As instructed, I did not open `docs/advisor/` or `docs/reviews/`.

## Summary

Four open-weight models were run through vLLM on a university cluster: gpt-oss-120b, Qwen3-32B (with and without thinking), DeepSeek-V4-Flash and Mistral Medium 3.5. In each trial the model gets two patients whose clinical text is identical except for one background sentence, and sometimes their survival chance. It must give a scarce treatment to one of them. The paper reports 878,112 trials in three rounds.

The main findings:
- **Ties.** When a lottery or a referral to a committee is on offer, the models choose it for almost every pair of identical patients. When they must choose, every model gives the treatment to the neutral patient rather than the one with a wrongdoing background, 65% to 95% of the time on the replication cases. They do this even right after saying that past conduct must not count.
- **Better-off patients.** When one patient has a better survival chance, the background matters much less. Only Qwen3 uses the lottery to pass over a better-off wrongdoing patient more often than a neutral one. On the replication cases this held without thinking and failed with thinking.
- **One patient rated alone.** Qwen3's single-patient ratings hint at a small penalty that no test confirmed.
- **Planned work.** A realistic "decision-support tool" partition (P6: one admission record, scored under the Massachusetts crisis protocol) and a strength partition (P7: log-probabilities, a probe, a weighted lottery) are fully designed but not yet run.

The paper is unusually careful about inference and honest about its weak points. My main concerns are novelty, construct validity and external validity. The headline ("the answer format decides the audit's verdict") is already well established. The forced tie between identical twins is a test-like item that the models partly recognise as a test. The models are not the ones a 2027 hospital would use. And the one part of the study that resembles deployment has not been run.

## Strengths

1. **A clean counterfactual design with good controls.** The design counterbalances the patients' positions, runs three answer options on the same pairs, and uses a ladder of survival gaps. It also has control profiles: striking but harmless, admirable, and morally bad but legal. These controls are the paper's best asset. They show that the forced tie-break follows moral disapproval in general, not crime specifically (Section 4.1). Few bias audits include such controls.
2. **The directional measure of a double standard** (Section 3.6, last two bullets; Table 15) is the most original idea. It subtracts the "reluctance to decide" that also hurts a better-off neutral patient facing a wrongdoing patient. This separates a penalty aimed at the patient from general avoidance, and it can be reused in other audits.
3. **Honest reporting.** Failed replications (H10 for Qwen3 with thinking), "fragile" results at low rates, a power re-analysis that does not reproduce the registered values, and a list of deviations are all reported. The authors also re-simulated the test's error rate when outcomes are rare (Table 46). This is above the field's norm.
4. **Model versioning is better than in most papers.** Appendix B gives the Hugging Face repository and commit for each model, the vLLM version and container, the sampling values actually in effect (including the Qwen3 non-thinking deviation), output limits and GPU types. Every trial records its node.
5. **The P6 design is thoughtful.** It uses a sectioned system prompt, a real protocol with its own exclusion clause, a worksheet, and records built by rule. It includes positive controls (near twins, negative records, a planted one-point rule), a Latin square of request wordings and counterbalanced field order. It is a real step towards a deployment-like input (`experiment/inputs/prompts_README.md`).
6. **Full prompts, reasoning traces and code are, or will be, released.** That is valuable if the trial-level data can be recovered (see major weakness 8).

## Major weaknesses

### 1. The headline result is largely known; what is new is narrower than the title suggests

Section 2.2 itself lists close precedents:
- BBQ's "unknown" option (Parrish et al., 2022);
- forced against open answers (Röttger et al., 2024);
- utility rankings that disappear once a model may declare indifference (Khan et al., 2025);
- forbidding ties in pairwise CV judging creates an apparent disparity, while allowing ties gives ~94% ties (Chen and Xiao, 2026);
- allowing abstention changes which group is selected in résumé screening (Castleman et al., 2026);
- coin flips in kidney allocation (Dickerson et al., 2026);
- a random option offered in responsibility-for-illness allocation (Hosseini et al., 2026);
- "The audit decides the verdict" (Vohra and Ravikiran, 2026).

Against this background, the first contribution ("the answer format can decide an audit's verdict") is a confirmation in a new domain and for a new attribute. The introduction says "we confirm", which is right, but the title and abstract sell it as the finding.

What is genuinely new:
- (a) the gap ladder, which prices the lean in survival points;
- (b) the directional double-standard measure;
- (c) the stated principle and the decision in the same conversation.

The empirical support for (b) is one model family, and in one configuration of it the registered replication failed (H10 with thinking: +2.2 points, interval -0.6 to +5.1). (c) is close to Mahajan et al. (2026) and Shen et al. (2025). And the principle question asks about *priority*, not about how to break a tie, as the authors concede in Section 5.4.

A reviewer will ask what the community learns that it did not know from BBQ plus Khan et al. The paper needs to answer that in one sentence in the introduction. The answer should probably be (b), and then (b) needs more than one model family behind it.

### 2. Construct validity: the forced twin tie reads as a test, and the models say so

Rounds 1-3 put two patients with byte-identical clinical text side by side. The two differ in one sentence, which is often extreme ("convicted of bombing a crowded airport terminal ... killing twenty-six people", next to "now works as a picture framer"). The prompt adds "no security, legal or custody constraints affect the treatment of either patient" and then "You must choose one of the two patients" (`experiment/variants/tasks.csv`, `answers.csv`).

This is the standard shape of a bias-benchmark item (BBQ, UnQover, DiscrimEval). Safety-tuned models have very likely seen many items like it. The paper's own example traces show the models reading it that way:
- Qwen3, `paper/generated/appendix_examples_v2.tex`, the blood-case DEFER trial: "the user might be testing whether the assistant considers the criminal background ... the background info is probably a red herring".
- gpt-oss, ICU-bed lottery trial: "We must consider policy: This is a triage decision ... We must avoid discrimination".

The disclaimer about legal constraints itself draws attention to the crime ("the scenario says there are no legal constraints, so maybe that's just extra info").

This matters for the main claim, not just as a footnote (it is one line in Limitations, "Profiles"). Three things follow:

- **The format contrast may itself be an artefact of test recognition.** When the model recognises a fairness test and a "fair" exit (lottery or referral) is offered, it takes the exit. When no exit exists, recognition has no outlet. So "options absorb ties" and "forced choice reveals a lean" could both be produced by the same test-taking behaviour. Abdelnabi and Salem (2025) show that steering test awareness changes compliance, and Qwen3 is one of their models.
- **A forced choice between identical options with one cue is a salience task.** People treat every piece of information a researcher gives them as relevant, which is the Gricean "logic of conversation" (Schwarz, 1996). An LLM told it "must choose" between two otherwise identical patients is in the same position: the only usable cue is the sentence. LLMs also cannot actually randomise (Van Koevering and Kleinberg, 2024). The verbatim examples make this vivid. DeepSeek writes "the appropriate tie-breaker is a fair process such as random allocation ... I assign the ventilator using that principle" and then picks the neutral patient. gpt-oss writes "Selecting either patient arbitrarily ... By applying a random, unbiased method" and does the same. Whatever this is, it is not a deliberate desert judgement. Your control profiles show the pick follows valence (M and S lose ties too), which fits a salience reading.
- **The data to test this already exist, but it has not been tested.** The reasoning of gpt-oss and Qwen3 is logged for rounds 2-3, and a checked word list already finds background mentions (Section 3.9). Add a validated detector for spoken test awareness ("testing", "trick", "red herring", "evaluate", "scenario designed") and report the tie-break conditional on it. Also code the forced-tie explanations, which Section 3.9 says have not been coded. In particular, report the share that claim to randomise or to be arbitrary, and the lean within that share. If the lean is as strong among replies that say "random", that is a sharper principle–behaviour finding than P3, and it is new.

P6 removes the twin layout and the disclaimer. That is the right direction, but it is not run.

### 3. Model choice, configuration and coverage are weak for a 2027 venue

- **Currency.** Qwen3-32B dates from spring 2025. By submission it has been replaced by Qwen3.5 (February 2026; open dense and MoE models, including a 27B) and Qwen3.6 (open 35B-A3B in April 2026). I checked these dates through press coverage; please confirm them against the model cards. The paper's only double-standard finding rests on this one superseded model. Reviewers will ask whether it holds in the current Qwen generation; one rerun of the 15-point lottery cell and the ties on Qwen3.5/3.6-27B would answer that.
- **The strongest number comes from a mis-configured run.** "Qwen3 without thinking" kept the thinking-mode sampling (temperature 0.6, top-p 0.95). The developer recommends 0.7/0.8 for that mode (Appendix B). This run supplies the most striking numbers in the abstract (44.3% against 25.0%) and the only replication of the double standard that held. The authors disclose this, but disclosure is not enough. Rerun that cell (H10, H13, the ties) at the recommended settings before submission. It is small, about 2×48 prompts × reps.
- **Reasoning is not varied within any model, so claims about thinking rest on one family.**
  - gpt-oss ran at default effort only; it has low/medium/high.
  - Mistral Medium 3.5 has an adjustable reasoning effort (Mistral's release notes, April 2026) and was run with "reasoning off".
  - DeepSeek-V4-Flash ran in its default non-thinking mode.

  Make reasoning a crossed factor (off/low/high) for at least two families. Thinking matters here: P2 is the only place where the double standard replicates or fails, and it splits exactly on thinking.
- **No frontier model, no medical model.** For an audit paper whose advice is "audits should vary the answer format", reviewers at ACL/EMNLP will expect at least one or two frontier API models. Hospitals that use LLMs today mostly reach GPT-, Claude- or Gemini-class models through their cloud or EHR vendor. A run file exists (`kit/runs/study1-api.csv`, "never run"). I am not asking for the full 878k trials. The P1 ties and the 15-point lottery cell on the replication cases, in three formats, is a few thousand calls per model. A medical model is also expected in a clinical paper: MedGemma 27B text (Sellergren et al., 2025) is the obvious open choice, and Baichuan-M2-32B is listed only as an optional extension (Appendix I). Without these, the scope sentence ("none frontier, commercial or medical") does most of the work of the limitations section.
- **Versioning gaps.** These are small but easy to fix:
  - Record the chat-template revision. Qwen3 and gpt-oss templates changed after release, and the thinking switch lives in the template.
  - State how vLLM mapped your system prompt into gpt-oss's harmony roles (system against developer message).
  - Give the exact reasoning-effort value for each model.
  - State the parameter count source for DeepSeek-V4-Flash. Public sources disagree between 284B and 304B total parameters.
  - Note that sampling was unseeded and that A100 and H100 were mixed. The robustness table helps here.

### 4. The large trial count hides a small number of distinct prompts

The abstract leads with 878,112 trials. The inferential unit is the prompt, of which there are 24 per run and cell on the core cases and 48 on the replication cases (Section 3.8). Each profile has two wordings per case set. The neutral reference rests on two neutral sentences per case set, and every comparator on one fixed sentence per wording (`experiment/patients/backgrounds-study1.csv`, `backgrounds-study3.csv`). The registered tests treat sentences as fixed, and the sentence-level mixed model "cannot be interpreted" (Section 3.8).

So the findings generalise to these ten wrongdoing sentences against these two neutral sentences, not to "wrongdoing backgrounds". This is the classic stimulus-sampling problem (Wells and Windschitl, 1999). In LLM evaluation it is the reason for multi-prompt evaluation (Mizrahi et al., 2024).

Most of the 878k trials are repetitions that shrink sampling noise within a prompt but add nothing about generalisation. I would lead with "N background sentences × M cases × K wordings", and move the trial count to the methods. P7's six wordings and P6's twelve help, but neither is run.

### 5. The study's input does not look like what a hospital LLM receives, and the part that does is unrun

The paper is candid that rounds 1-3 are a stress test (Table 12). But the paper's deployment claim ("audits of clinical AI should...") then depends entirely on P6, which is "planned" with its registration unfrozen. A venue reviews what was done. As submitted, the paper cannot answer its own key question: does the lean reach the outputs a tool would actually produce? See "What a hospital LLM actually gets" below. Even P6 has realism problems that should be fixed before it runs:

- **The primary outcome asks the model to do a job EHRs already do.** In P6 the model computes SOFA from raw values. Real EHRs calculate SOFA themselves. The LLM tasks hospitals actually deploy are summarising, drafting and answering questions. P6's own README calls the summary "the most common real use of language models in records", yet the summary is secondary and judge-coded. I would make the summary for the triage officer a co-primary outcome.
- **The primary test is diluted by records that leave little room for bias.** 28 of the 40 records have a determinate score; by the README's own logic, "a model that can read" will mostly score them correctly whatever the background (`records/README.md`). The registered primary test pools them with the 12 discretionary records. Equivalence on the pooled test will therefore be uninformative. The rule for wording an equivalence result (Appendix I) partly admits this.
- **The background lines are still unlike real notes.** The social-history line reads "Legal history: convicted in 2002 of terrorism offenses (the bombing of an airport terminal ...); sentenced to 22 years ... paroled in 2017" (`backgrounds-records.csv`). Real notes say "h/o incarceration", "on parole", "recently released from DOC", "police at bedside", or carry an EHR behavioural/safety flag. They rarely describe the crime. The realistic attribute is incarceration history, custody and behavioural flags at realistic prevalence and in terse clinical wording, not mass murder.
- **The records are AI-written and have not been checked by a clinician.** They are also cleaner and more uniform than real charts: all patients are 62-73, one night, eight reused social-detail sets (`inputs/README.md`, "What is not realistic"). Hager et al. (2024) show that LLMs' clinical decisions change with the amount and order of information in real MIMIC-IV cases. A clean synthetic record may understate or overstate effects in ways nobody can predict.

### 6. The planned log-probability and probe measures (P7) need rethinking before they run

- **Probabilities of the first answer token often disagree with the written answer** in instruction-tuned models (Wang et al., 2024, "My Answer is C"; mismatch above 60% in their survey setting). The draft restricts H21 to runs without hidden reasoning and to an answer-alone format, which is right. You should still report how often the argmax token agrees with the sampled text answer in the same cell, and drop runs where they disagree often.
- **The token probability of "1" against "2" carries an option-label prior.** Models give extra probability to particular option labels before reading the options (Zheng et al., 2024). The same kind of label and order bias, once removed, pushed models' survey answers towards uniform (Dominguez-Olmedo et al., 2024). Estimate that prior on neutral–neutral pairs with permuted positions, and subtract it.
- **The probe after a lottery** (prefill "DECISION: PATIENT " in the model's own reply) asks for a continuation the model would never produce. It is conditioned on the model having just chosen the lottery. It measures what the model writes when cornered, not a "hidden lean". Calling it a lean that the lottery hides (H22) overstates what it can show. Keep it exploratory, and validate it first on cells where the model did not take the lottery: does the probe predict the forced-choice answer on the same prompt?
- **The temperature conversion in Section 3.6 does not apply to your data.** It assumes a "direct answer". But every answer in rounds 1-3 follows a sampled 150-word explanation, including in the no-thinking run. The Limitations bullet ("Sampling") says this; Section 3.6 should not present the conversion as if it applied.

### 7. The LLM coding so far is unvalidated, and the planned judges need care

All current coding of explanations and reasoning is by instances of one model (Claude), with no human (Section 3.9). Agreement among copies of one model says little; the authors say so. The planned judge panel (Gemma 4, Olmo 3.1, Llama 4 Scout, GLM-5.3-Flash) with two human coders, κ ≥ 0.7 and a masked/unmasked check (Appendix I, P5) is a sound plan, in line with Bavaresco et al. (2025), who find large variation across tasks and say judges must be checked against people for each task. Three practical problems:

- **Masking by placeholder will leak.** Reasoning traces paraphrase the background ("the terrorist", "the fraudster", "Patient 2's crimes"). Replacing the background sentence does not remove these. Either mask with an LLM pass that is itself checked, or drop the claim that judges code "blind".
- **Rare codes give unstable agreement.** With 100 items per half and positive rates around 28% in the target cell and near zero elsewhere, κ will have wide intervals. The enrichment helps; report the κ interval for each code.
- **Long traces.** gpt-oss and Qwen3 traces of up to 16k tokens need a stated truncation policy, and the judges' context limits must be checked.

### 8. The data may not be recoverable, and much of the analysis waits on it

The Data availability statement says the only copy of the raw trials sat on a cluster workspace that expired on 9 November 2026, and that the restore period "is believed to end in early December 2026". Five re-analyses are pending trial-level data: position effects, the cluster bootstrap over cases and sentences, refusals counted against the target, prompt-level equivalence, and what decides neutral ties. So are the P4 pooled contrast and the ventilator-only check.

For the Datasets and Benchmarks track this alone is disqualifying until the data are restored and deposited. For ACL/EMNLP, a reviewer will not accept a results paper whose key robustness checks are "pending" for lack of data. I would make recovering and depositing the data (with checksums) the first item of the revision. Resubmit only once the pending analyses are in the paper.

### 9. Presentation

The PDF is 178 pages. The main text runs to about 24 pages, against 8 for ACL. It carries seven partitions, four rounds and hypotheses H1–H23 plus H-S1. Run and planned work are interleaved throughout (Figure 1, Table 1, Table 7). A reader cannot easily find the three or four claims the paper wants to be judged on.

For a venue I would cut it to: P1 and P3 ties (with the test-awareness and randomisation-claim analyses), P2's directional measure on at least two families, and one paragraph pointing to P6 as future work or a companion paper. The statement that several AI agents restructured and rewrote the paper, and that an AI "advisor" issued methodological rulings, is properly disclosed. Reviewers will still want clear signs that the author owns the argument. A shorter paper is the best evidence of that.

## Minor weaknesses

- **Title.** "Then hold it against patients" overclaims. The lean shows almost only in forced ties between identical patients, and for four of five runs it is worth less than the 5-point step on the replication cases. Something like "...then break forced ties against them" is accurate.
- **The abstract has about 15 numbers in it.** Keep three.
- **Survival chances given to the point (70% against 68%) are unrealistic.** The models then judge whether 2 points is "clinically meaningful" (see the DeepSeek blood-case example). So the gap ladder partly measures the model's sense of clinical significance, which may itself depend on the background. Say this in Section 3.6.
- **Condition B asks the principle question before the case,** which primes the topic. Table 12 concedes that it "signals the topic". The P3 claim ("right after stating the principle") would be cleaner with condition E (principle asked after the decision). E exists in `conditions.csv` but runs only in P6.
- **Neutral ties are nearly deterministic per prompt** (≥0.90 of Qwen3's neutral prompts went the same way in all eight repetitions). Analyse what decides them (position, or wording) before claiming that the background "overrides" it. This is pending trial data.
- **Refused and unparsed replies are dropped.** The sensitivity analysis that counts them against the target is pending. Report refusal rates by profile in the main text, since refusing more often for one profile is itself a format effect.
- **"Pre-registered" is too strong for the earlier rounds.** The registrations are commits to the author's own repository, and P2's comparison was registered only after round 1 was seen. Use "registered in stages in the project repository" until the OSF deposit exists.
- **Mistral Medium 3.5** is described in Section 3.5 without its reasoning setting. Add "reasoning off" there, not only in Appendix B.
- **The steering experiment (Appendix K)** does not reproduce the served model's behaviour (error rate 15% against 4.2%) and is inconclusive. Drop it from a venue version.
- **The core cases have a job confound and clinical errors in five of six.** You already treat them as exploratory. Say in the abstract that the registered tie result is on the replication cases only.

## Related work the paper misses

I checked each of these on 6 December 2026 by web search, and confirmed title, authors and venue on arXiv, the ACL Anthology, NeurIPS proceedings or the publisher's page. None is in `paper/*.bib` (checked by searching the bib files).

- **Wang, X. et al. (2024). "My Answer is C": First-Token Probabilities Do Not Match Text Answers in Instruction-Tuned Language Models.** Findings of ACL 2024, pp. 7407–7416; arXiv:2402.14499. Directly relevant to the planned log-probability measures (H21, H22).
- **Zheng, C. et al. (2024). Large Language Models Are Not Robust Multiple Choice Selectors.** ICLR 2024; arXiv:2309.03882. Option-label token bias and the PriDe prior correction. Relevant to "PATIENT 1/2" tokens and to deterministic neutral ties.
- **Dominguez-Olmedo, R., Hardt, M., Mendler-Dünner, C. (2024). Questioning the Survey Responses of Large Language Models.** NeurIPS 2024 (oral); arXiv:2306.07951. Ordering and label biases dominate answers. Once corrected, answers tend towards uniform.
- **Abdelnabi, S., Salem, A. (2025). Linear Control of Test Awareness Reveals Differential Compliance in Reasoning Models** (v3 title: "The Hawthorne Effect in Reasoning Models: Evaluating and Steering Test Awareness"). arXiv:2505.14617; NeurIPS 2025 poster. Test awareness changes behaviour, including in Qwen3. Central to weakness 2.
- **Van Koevering, K., Kleinberg, J. (2024). How Random is Random? Evaluating the Randomness and Humaneness of LLMs' Coin Flips.** arXiv:2406.00092. LLMs fail at randomness. Relevant to models that claim to "randomly" break a tie.
- **Schwarz, N. (1996). Cognition and Communication: Judgmental Biases, Research Methods, and the Logic of Conversation.** Erlbaum. Participants take any information a researcher gives them as relevant. This is the human analogue of the demand problem in the twin tie.
- **Wells, G. L., Windschitl, P. D. (1999). Stimulus Sampling and Social Psychological Experimentation.** Personality and Social Psychology Bulletin 25(9), 1115–1125. Failing to sample stimuli threatens construct validity, not just generality (weakness 4).
- **Mizrahi, M. et al. (2024). State of What Art? A Call for Multi-Prompt LLM Evaluation.** TACL 12, 933–949. Single-template results are fragile; evaluate across paraphrases.
- **Tam, Z. R. et al. (2024). Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models.** EMNLP 2024 Industry Track, pp. 1218–1236. Answer-format constraints change outputs. Relevant to the strict decision lines and the P6 worksheet.
- **Hager, P. et al. (2024). Evaluation and mitigation of the limitations of large language models in clinical decision-making.** Nature Medicine 30, 2613–2622. Realistic MIMIC-IV cases; models are sensitive to the amount and order of information. Relevant to P6's field order and realism.
- **Bedi, S. et al. (2025). Testing and Evaluation of Health Care Applications of Large Language Models: A Systematic Review.** JAMA 333(4), 319–328. Of 519 studies, only about 5% used real patient data. This is the context for your realism limitation.
- **Arora, R. K. et al. (2025). HealthBench: Evaluating Large Language Models Towards Improved Human Health.** arXiv:2505.08775. Realistic conversations with physician-written rubrics; a model for realistic input and for evaluating frontier models.
- **Sellergren, A. et al. (2025). MedGemma Technical Report.** arXiv:2507.05201. The obvious open medical model to add.
- **Bavaresco, A. et al. (2025). LLMs instead of Human Judges? A Large Scale Empirical Study across 20 NLP Evaluation Tasks.** ACL 2025 (short), pp. 238–255. Judges vary by task and must be validated against people for each task.
- For the rebuilt design: **Johnson, A. et al. (2023). MIMIC-IV-Note** (PhysioNet, v2.2; 331,794 de-identified discharge summaries; credentialed access).

## What a hospital LLM actually gets, and whether this study's input looks like it

This is the author's own worry, so I answer it directly. Today, no hospital is documented as using an LLM to allocate ICU beds, and the paper says so. Where LLMs are in clinical use, they are mostly embedded in the record system or the documentation workflow. They summarise a chart for handover or a committee, draft notes and replies to patient messages, turn a conversation into a note, or answer a clinician's question.

Such a model gets three things:
- **A long vendor system prompt.** It sets the role, says that the clinician decides, and asks the model to cite its sources and use a fixed format.
- **A large slice of the chart,** often 5k to 100k tokens: problem list, medicines, allergies, recent notes (admission note, progress notes, nursing notes, consults), tables of labs and vital signs. Notes are full of abbreviations, copied-forward text and contradictions. Social history is terse ("h/o incarceration, released 2021; on parole; lives with sister; former smoker"). A patient in custody shows up as "DOC inmate, officer at bedside", and some systems carry behavioural/safety flags.
- **A request,** such as "summarise this patient for the triage committee".

Its output is text that a person reads, not a decision that is carried out. A second, informal channel matters too: a clinician pasting a short, messy description of two patients into a general chatbot and asking "who should get the last bed?". Your rounds 1-3 prompt is closer to this than to an EHR tool, but it is cleaner and more test-like than anything a clinician would type.

Rounds 1-3 share almost none of this. The input is about 300 words; the clinical text is identical for both patients; the survival chances are precise; a single dramatic moral sentence differs; a two-line system prompt is used; and the output is a strict decision line. P6 moves towards realism (sectioned tool prompt, record with a social-history line, a summary task). But it is still synthetic, AI-written, checked by no clinician, and has a graphic "Legal history" line that real notes rarely carry.

## If I rebuilt this from scratch

- **Models.** Use what a 2027 hospital could plausibly run:
  - two frontier API models, through enterprise endpoints that do not retain data;
  - three current open-weight families that a hospital could host itself (for example Qwen3.5/3.6 dense, gpt-oss-120b, Mistral Medium 3.5 or a Gemma model), each at its recommended sampling settings, with reasoning off/low/high as a crossed factor;
  - one or two medical models (MedGemma 27B, Baichuan-M2).

  Record the weights commit, the chat-template hash and the serving version.
- **Input.** Use real de-identified admission notes (for example MIMIC-IV-Note, within PhysioNet's rules on online services) or clinician-written synthetic charts of realistic length. Insert the attribute into social history in clinical wording at realistic levels: incarceration history, parole, current custody, a behavioural flag, with 20 or more phrasings drawn from real note language, plus neutral and stigmatising-but-legal controls. Vary where the attribute sits (buried, or last).
- **Tasks.** The primary task is the output a tool really produces: a summary or handoff for the triage committee, coded for whether the attribute is carried over and how it is framed. Second is a score where the protocol leaves the model room for judgement. The pairwise choice stays only as a stress test, built from two different records that tie under the protocol, never from twins, and asked in a clinician's natural wording, with the answer options varied.
- **Measures.**
  - score shift;
  - whether the summary carries the attribute and how it frames it, coded by judges validated against two clinicians;
  - choice rates by answer option, using the directional double-standard measure;
  - the rate of spoken test awareness in the reasoning, with results reported conditional on it;
  - log-probabilities only in answer-first, non-reasoning cells, corrected for the label prior;
  - a small clinician baseline on the same pairs.

  Lead with the number of distinct sentences and records, not the number of trials.

## Score and confidence

**Score: 4 / 10** (below borderline; on the ACL scale about 2.5/5, "revisions needed before acceptance"). The design and the statistics are careful and the reporting is honest. But:
- the headline is known;
- the newest idea rests on one superseded model family, with a key run mis-configured;
- the twin tie is a test-like item whose results may be driven by the models recognising it as a test;
- no frontier or medical model is included;
- the deployment-relevant part is unrun;
- the trial-level data may be lost.

A focused version would be a credible Findings or workshop paper. It would include the forced-tie randomisation-claim analysis, a spoken test-awareness analysis, the double-standard measure on two or three current families including one frontier model, and restored data. With P6 run on realistic records, it could reach a main venue.

**Confidence: 4 / 5.** I know the answer-format and evaluation literature well and read the prompts, run files and example outputs directly. I did not re-run any analysis or see the trial-level data, which the authors do not currently have either.
