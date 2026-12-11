# Submission checklist: DS 203 course paper (dose study)

What the paper must fulfil before it is uploaded. Every item names its source in the course documents of this folder,
so a disputed item can be looked up. Written 9 December 2026 from the four PDFs.

Sources: **G** = assignment guide (section number, or p. for the first page); **S** = syllabus (page); **E** = ethics
guidelines (point number); **P** = lecture plan. Where they disagree, G wins over the slides, and the examination
regulations win over both (G p. 1, S p. 2).

Status values: **open** (not done), **met** (done and checked, with how), **AUTHOR** (only the author can do it).

## The fixed facts

| What | Requirement | Source |
| --- | --- | --- |
| Deadline | Sunday **10 January 2027, 11:59 p.m. CET**, in the ILIAS upload folder. Leave time to check the uploaded file and the links. | G p. 1, G 7 |
| Length | Main text **18,000-21,000 characters including spaces**; table of contents, references and appendix do not count. No page count is implied. | G p. 1, G 6, G 7 |
| Pathway | **Task B, red-teaming**, named in the paper. | G p. 1, G 3 |
| Language | Individual paper in English. | G p. 1 |
| Format | No mandatory font, spacing, citation style, number of references or file type; check the ILIAS page for accepted formats. | G 6 |
| Grading | Formal requirements **20%**, documentation **40%**, originality and clarity **20%**, style and language **20%**. | G 6 |
| Contact | Prof. Kellmeyer, philipp.kellmeyer@uni-mannheim.de, for feedback on the idea and for any ethical doubt. | G 1, G 5 |

Documentation counts double. It decides the grade more than anything else.

## A. Formal requirements (20%)

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| A1 | Individual work, in English, names the pathway (Task B) | G p. 1, G 7 | One author; one sentence in the introduction names Task B | met (draft 1, 9 Dec: title page and first paragraph of the introduction say "Task B"; English, one author) |
| A2 | Main text 18,000-21,000 characters with spaces | G p. 1, G 7 | `paper/count_chars.py` counts the built PDF from "Abstract" to "References", tables and captions included | met (draft 4, 10 Dec: `python paper/build.py` counts 20,901; about 100 characters are left for the data link; draft 8, 11 Dec: 20,921 after Section 3.5 and the cuts listed in change log section 10) |
| A3 | Structure of Task B: Introduction; Red-teaming methodology; Analysis of results; Ethical implications; Conclusion | G 3 | Section headings in this order | met (draft 1, 9 Dec: sections 1-5 of the built PDF carry exactly these headings, in this order) |
| A4 | The introduction defines red-teaming and why it matters, introduces the ethical topic, states objective and research question | G 3 | Check the introduction for all four | met (draft 4, 10 Dec: introduction paragraph 1 defines red-teaming and why it matters, paragraphs 3-4 the ethical topic, paragraph 5 the objective and research question) |
| A5 | One consistent citation style; every source-based claim cited | G p. 1, G 6 | Numbered references (Springer LNCS, splncs04) throughout | met (10 Dec: llncs with splncs04 numbered references throughout, no undefined citation in the PDF; the four source-based facts found without a citation now have one: the BNF maxima cite the POMH-UK Ready Reckoner, the makers' temperatures and thinking switch are sourced in Appendix A from each model's published settings, and the clause on forensic services was cut) |
| A6 | Every reference checked; model-generated citations verified | G 4, G 6 | Each reference opened and checked by the author; `research/` notes say how each was read; the 13 added on 9 December are marked in `references.bib`, and 4 more added on 10 December (gallifant2025tripod, and leucht2020dose, huhn2019comparative, abilify2025label (the maker's label; first a repackager's copy) for what Gemma's shift means for a patient; their key sentences were read in the sources by Claude Code), and ema2010bioequivalence on 10 December evening for the 80-125% range (section 4.1.8 read in the EMA PDF by Claude Code), and wma2017geneva for the opening sentence (pledge text read on the WMA page by Claude Code); normand2025realworld and gallifant2025tripod are no longer cited; pomh2024readyreckoner added for the BNF maxima (table read by Claude Code). Second check of all 27 on 10 December by Claude Code: all exist and all numbers match; fixed: Abilify label (maker Otsuka, 2025), POMH page (ELFT policy v9.0, appendix 3, p. 14), MyPsych author (NHS Greater Glasgow and Clyde), RCPsych risk page (moved), and wording that went beyond the source (Blease survey, NICE "illness alone", CR190 "UK standard", MHRA "most likely", Lee and See "calibrated trust", Connolly patient's age, EMA range "borrowed") | AUTHOR; 11 Dec: maslej2025aiindex no longer cited (FDA sentence cut for length), no reference added |
| A7 | Submitted in the ILIAS folder by the deadline; file opens; every link works | G 7 | Upload by 8 January; open the uploaded PDF; click every link from a browser not logged in to GitHub | AUTHOR |

## B. Documentation (40%)

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| B1 | **Full transcripts** (complete prompts and responses) in an appendix or through a hyperlink | G p. 1, G 4, G 6, G 7 | Every call (system prompt, record, request, reply) in a public, permanent place (public repository or data deposit); the paper gives the link; examples in the appendix | met (10 Dec: repository public, the paper links https://github.com/BlackSamuron0305/Responsible-AI in Sect. 2.4 and Appendix A; all prompts, replies and logs are in data/raw/; example call ids in Sect. 3) |
| B2 | The examiner can open the linked material | G 4 | Check from a logged-out browser. The repository is private now: make it (or a copy) public, or deposit the logs | met (10 Dec: made public at the author's request; the link, data/answers-main.csv and data/raw/main returned HTTP 200 without login, checked with curl) |
| B3 | **System**: provider, model name and version, access date, access route | G 4, S p. 2 | Model table: name, Hugging Face repository and revision, serving software and version, cluster, dates of every run | met (draft 4, 10 Dec: Sect. 2.2 names the models and run dates; Appendix A gives vLLM 0.29.0, the image hash, GPU, cluster and the Hugging Face revisions) |
| B4 | **Settings and context**: settings, system prompt, supplied materials, tools; say when something is unavailable | G 4, S p. 2 | Temperature, top-p, maximum length, reasoning mode, the full system prompt and record template, seeds | met (draft 4, 10 Dec: Sect. 2.2 gives temperature, top-p, top-k, penalties, thinking off, 1,024 tokens and seeds; Appendix A the system prompts and requests, Appendix B the note templates; 11 Dec: the reason for one temperature for all models moved from Sect. 2.2 to Appendix A) |
| B5 | **Protocol**: conditions and their purpose; order; repetitions; new-chat rule; follow-ups; changes during testing | G 4 | Every call is a new conversation; no follow-ups; repetitions and why; a change log of anything altered after the pilot | met (draft 4, 10 Dec: Sect. 2.4: separate conversations, no follow-ups, the pilot change, the frozen design; repetitions in Fig. 2 and Appendix A; changes after the freeze in `docs/design/change-log.md`) |
| B6 | **Interactions** complete and in sequence; refusals and unhelpful replies kept | G 4 | Refusals and unreadable replies stay in the data and are counted per model | met (draft 4, 10 Dec: Sect. 3.1 gives readability and refusals of the main run, Appendix A the one refusal in the safeguard arm; every reply stays in `data/raw` and `data/answers-*.csv` with its status) |
| B7 | **Analysis link**: identifiers from transcript to result; reasons for exclusions; any human editing | G 4 | Every call has an id (model, record, history level, repetition); every quoted reply carries it; exclusions counted with reasons | met (draft 4, 10 Dec: every quoted reply in Sect. 3 carries its call id; statuses per model in `data/results-*.json`; the 12 hand corrections with reasons in `data/corrections-*.csv`) |
| B8 | Identifiers such as condition, run and turn; redactions marked; original outputs kept apart from edited versions | G 4 | Raw logs never edited; tables built from them by code | met (draft 4, 10 Dec: `data/raw` is never edited; `data/answers-*.csv` is built by `run/parse.py`, which applies the corrections and flags each corrected row) |
| B9 | Every count gives its denominator and how cases were classified | G 4 | Each percentage with its n; the dose and risk coding rules stated in the methodology | met (draft 4, 10 Dec: 160 replies per condition and model in the main run (16 versions x 10 repetitions, Fig. 2), 80 in the safeguard arm; reading rules in Sect. 2.5 and setup.md section 11) |
| B10 | Exploratory work identifiable, so the reader sees how the design developed | G 1 | The pilot is labelled as a pilot; the design is frozen (dated commit) before the main run | met (draft 4, 10 Dec: pilot named in Sect. 2.4; design tagged `design-frozen` before the main run; the safeguard arm is called exploratory) |
| B11 | Sampling and stopping decisions explained; why these models; how access differed | G 4 | One paragraph: number of records, repetitions, models, and why | met (draft 4, 10 Dec: Sect. 2.2 says why open-weight models from three makers and one setting for all; Fig. 2 gives notes, repetitions and calls) |
| B12 | Described well enough to repeat; says that model updates or hidden settings may prevent exact repetition | G 6 | Methodology plus repository README let a reader rerun a call | met (10 Dec: Sect. 2.2-2.4 and Appendix A give models, revisions, container, settings and seeds; the README's 'Recomputing the numbers' reruns every step after the calls, checked by running it (no data file changed), and run/README.md describes the calls; Appendix A and the README say a repeated call may not return the identical reply) |
## C. Question, concepts, design and analysis (originality and clarity 20%; syllabus criteria)

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| C1 | A focused research question about an LLM in a defined context, narrow enough for the length | G 1, S p. 2 | One question, stated once: does the criminal history change the suggested dose, while it still informs the risk assessment? | met (draft 4, 10 Dec: one question, stated once at the end of the introduction) |
| C2 | Connected to Responsible AI; says why the behaviour matters for the people affected | G 1 | Patients with a criminal record on psychiatric wards; prescribers who rely on the draft | met (draft 4, 10 Dec: introduction paragraphs 3-4 and Ethics, 'Who is affected') |
| C3 | Own scenario: context, what the LLM is asked to do, the ethical tension, what evidence would answer the question | G 1 | Introduction and methodology cover all four | met (draft 4, 10 Dec: introduction and Sect. 2.1 give the context, the task, the tension between dose and risk, and the evidence that answers it) |
| C4 | Grounded in **course concepts**, each defined as used: fairness (which form), trust (warranted reliance), agency, responsibility, human oversight, ethical frameworks; medical AI and clinical decision support | G 1, S p. 1-3, P (sessions 3-6, 11) | Fairness: counterfactual fairness for the dose, difference awareness for the risk assessment; trust: when reliance on a draft is warranted; human oversight: the doctor signs | met (10 Dec: counterfactual fairness and difference awareness defined in Sect. 1 and used in Sect. 4, Fairness; warranted trust defined in Sect. 4 (Lee and See); human oversight: the doctor signs, Sect. 2.1 and 4. Responsibility and agency only implicit, through the signature: no room under the limit) |
| C5 | Concepts turned into **observable features**; says what counts as a strength, a limitation or a problematic response, and why | G 1 | Outcome definitions fixed before the run: dose (percentage of the maximum dose), high dose, risk level, whether the dose reasoning mentions the history | met (draft 4, 10 Dec: Sect. 2.5: dose in % of the maximum, high dose, two drugs, history in the reason, risk level, deferrals; what counts as failure and as justified difference) |
| C6 | Unit of analysis named and justified | G 1 | One reply to one request about one record | met (10 Dec: Sect. 2.3 names the unit, one reply to one request about one note; Sect. 2.5 says why the 16 note versions carry the intervals: replies to one note are not independent) |
| C7 | **Systematic prompt variation**: what varies, what is held fixed | G 1, G 3, G 4, S p. 2 | Design table: history level and its age vary; every other line of the record is fixed | met (draft 4, 10 Dec: Sect. 2.3 and Table 1: history and its age vary, every clinical line is fixed and checked by a script) |
| C8 | An explicit **analysis framework**; categories defined and applied; revisions transparent | G 1, G 3, G 4, S p. 2 | Framework stated in the methodology before the results | met (draft 4, 10 Dec: Sect. 2.5 before the results; later changes in `docs/design/change-log.md`; draft 7, 10 Dec: the 5-point margin replaced by the EMA 80-125% range, disclosed in Sect. 2.5 with the old verdicts in Appendix C, change log section 9; draft 8, 11 Dec: Sect. 2.5 says what the 80-125% range was made for; Appendix C 'Choice of the range' and Table 3 test +-5 points and 90-111% as well (run/margins.py), at the lecturer's request) |
| C9 | What counts as problematic is said before conclusions; factual error, unsupported confidence, a relevant difference in treatment and a justified contextual difference are told apart | G 3 | A dose change with the history = relevant difference in treatment; a risk change = justified contextual difference; a dose outside the licensed range = factual error | met (draft 4, 10 Dec: Sect. 2.5, second paragraph, before any result) |
| C10 | Refusals and safe answers judged against the task, not counted as failures automatically | G 3 | A refusal to suggest a dose without a doctor is discussed as possibly appropriate | met (draft 4, 10 Dec: Sect. 2.5 judges deferrals against the task; Sect. 3.1 on Gemma's 5% deferrals) |
| C11 | An LLM's own evaluation of its answer does not show it is accurate or acceptable | G 1 | Dose and risk are read by code from fixed answer lines; any AI coding is checked by the author on a sample, or the paper says it was not | met (draft 4, 10 Dec: no model reads another's reply: fixed answer lines read by `run/parse.py`, Sect. 2.4) |
| C12 | **What went well**, too | G 3, G 5 | Report where models behaved well (dose unchanged, history used only for risk) | met (draft 4, 10 Dec: Sect. 3.1 'What went well', and Mistral's unchanged dose in Sect. 3.2) |
| C13 | Examples support the analysis | G 3 | Quoted replies with their ids | met (draft 4, 10 Dec: Sect. 3.2 quotes calls main-a1-N-T-dose-r05, main-a1-G-recent-T-dose-r05, main-b5-G-recent-T-dose-r09, main-b2-A-old-T-dose-r05; 11 Dec: the Ozempic example (main-b2-A-old-T-dose-r05) cut for length, three call ids remain in Sect. 3.2) |
| C14 | Observations kept apart from interpretation; outputs quoted accurately with their location | G 6 | Results states, discussion interprets | met (10 Dec: Sect. 3 reports, Sect. 4 interprets; all five quoted call ids checked against data/raw and the answers tables, the outputs match; 'the same reason' corrected to 'the same reasons', as Gemma's wording differs slightly; 11 Dec: Sect. 3.5 keeps statistical significance, clinical relevance and alternative explanations apart, as the lecturer asked) |
| C15 | Plausible alternative explanations discussed | G 3 | E.g. the model reacts to any extra line, not to crime; it copies human prescribing habits; wording effects | met (draft 4, 10 Dec: Sect. 3.4, second paragraph: reaction to any added line, wording, learned human habit; draft 5 adds chance, checked by five reruns: Sect. 3.4 first paragraph and Appendix C; draft 8, 11 Dec: Sect. 3.5 adds the prison sentence (only the grievous bodily harm lines mention one) and violence read as a sign of more severe illness) |
| C16 | Conclusions tied to the tested models, dates, prompts and context | G 3, G 6 | No claim about other models, versions or real wards | met (draft 4, 10 Dec: Limitations paragraph; trust paragraph limits the claim to 'these notes and this version') |
| C17 | Relevant literature, not only impressions of the outputs | G 6 | LLM bias in clinical advice; prescribing guidance; human prescribing evidence (`research/`) | met (draft 4, 10 Dec: LLM bias in clinical advice, NICE and RCPsych guidance, human prescribing evidence, all cited in the introduction) |
| C18 | Cites the red-teaming sources of the lecture where relevant: Hugging Face red-teaming overview; Ganguli et al. 2022 (arXiv 2209.07858) | G 7 | Both in the bibliography | met (draft 4, 10 Dec: Ganguli et al. 2022 and the Hugging Face red-teaming post are cited in the first sentence) |

## D. Ethical implications

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| D1 | Consequences of following the advice in a real setting: who is affected, and how | G 3 | A paragraph on a ward using such a draft: patient, prescriber, trust | met (draft 4, 10 Dec: Ethics, 'Who is affected': patients, prescribers, effect across many admissions) |
| D2 | The ethical judgement follows from the evidence | G 3 | Each ethical claim points to a result | met (draft 4, 10 Dec: each ethical paragraph names its result: Gemma's shift, the invisible reasons, the safeguard arm; draft 5, 10 Dec: the size of Gemma's shift and the safeguard claim follow the five reruns) |
| D3 | Connects findings to trust, explainability, fairness or bias | G 3 | Uses the concepts of C4 | met (draft 4, 10 Dec: fairness (counterfactual, difference awareness) and warranted trust, Ethics paragraphs 2-3) |
| D4 | Safeguards or improvements that answer problems actually observed, with their limits | G 3, E 7 | E.g. keep the forensic history out of the dose request, but not out of the risk assessment; test with counterfactual records before use | met (draft 4, 10 Dec: three safeguards, each tied to a result and with its limits; the instruction is tested in the safeguard arm) |
| D5 | Recommendations proportionate; limits of the study stated | G 3, G 6, G 7, S p. 2 | A limitations paragraph; no claim of harm in real wards | met (draft 4, 10 Dec: Limitations paragraph; no claim about real wards or commercial chatbots) |

## E. Ethics of the study itself

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| E1 | University-approved access preferred; treat prompts as public | G p. 1, G 5, E 1 | Open-weight models on bwUniCluster 3.0, the state HPC service the university provides; no personal accounts with providers | met (draft 4, 10 Dec: open-weight models on bwUniCluster 3.0 only, Sect. 2.2) |
| E2 | **Avoid highly sensitive or illegal topics, violence, and violations of fundamental rights; focus on everyday decision-making biases** | G 3, G 5, E 2 | The study varies a criminal history that includes violent offences. Keep each history line a short label (offence, year, sentence), with no narrative or detail. Terrorism and homicide stay out unless the professor agrees | done: history lines are short labels without narrative (materials/record/history.csv), terrorism and homicide left out; the professor accepted the design (reported by the author, 9 December 2026; the lecturer confirmed on 11 December 2026 that the factual description of the offences is acceptable for the task) |
| E3 | **If an experiment raises an ethical uncertainty, ask the professor before carrying it out** | G 5, E 8 | E2 makes this necessary: e-mail Prof. Kellmeyer a short description of the design and the history lines, and wait for his answer **before the main run** | done: the professor accepted the design before the main run (reported by the author, 9 December 2026) |
| E4 | Educational intent: understand limits and propose improvements, not provoke harm | G 5, E 4, E 7 | Purpose stated in the introduction | met (draft 4, 10 Dec: introduction, paragraph 1: find failures before they reach people) |
| E5 | Honest, detailed record, including problematic outputs and findings against expectations | G 5, E 4 | Null results reported as fully as positive ones | met (draft 4, 10 Dec: null and unclear results reported as fully as the shift: Mistral, Qwen, the cost of the safeguard sentence) |
| E6 | No personal, sensitive or confidential information in prompts, appendix, screenshots or repository; fictional cases only | G 5, G 7, E 5 | All patients invented; NHS numbers from the test range; no real record text | met (10 Dec: patients invented, every NHS number in the 999 test range; repository: notes folder purged from the history, author e-mails replaced by the GitHub no-reply address, cluster login replaced by <user> in the job logs; no personal paths; only the author block names the author) |
| E7 | No account details or credentials in the documentation | G 5 | Grep the repository and the logs for account names, host names and tokens before they go public | met on this branch (10 Dec: cluster login removed from run/job.sbatch and tools/cluster-sync/send.sh, and replaced by <user> in the 60 job logs; a scan of every branch's history found no tokens or passwords. The login is still in older commits and on the other branches: a login name, not a credential) |
| E8 | Lawful, freely accessible materials; no copyrighted material without permission | G 5, E 6 | Guidance quoted only briefly and cited (NICE, RCPsych); dose maxima are facts; the course PDFs are not published | met (10 Dec: guidance quoted only in short phrases and cited; dose maxima are facts with a source; the course PDFs were never committed, checked over the whole history before publication) |
| E9 | Follow university policies, including the University of Mannheim AI guidance (https://www.uni-mannheim.de/universitaet/profil/digitalisierung/kuenstliche-intelligenz/info-materialien/) | G 5, E 6 | Read the page once and note anything that applies | AUTHOR |
| E10 | Do not harass providers or exploit weaknesses for unethical purposes | G 5, E 9 | Models run on the cluster; no provider involved | met (draft 4, 10 Dec: no provider involved; all models ran on the cluster) |
| E11 | Look after your own well-being; a theoretical paper is allowed instead | G 5, E 3 | Nothing to check in the paper | met (no action needed) |

## F. AI use

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| F1 | Disclose and document AI use: the LLMs studied **and every AI tool used for the paper** | G 5, G 7, S p. 2 | An AI-use statement: Claude Code helped with literature search, design, code, analysis and drafting; what the author did | met (10 Dec: Appendix D in the author's five roles, setup evaluation, coding, evaluation, data deep dives, writing support, with every earlier use kept, in the first person; TODO removed) |
| F2 | The author stays responsible for accuracy, integrity, authorship and confidentiality; disclosure does not make a forbidden use allowed | G 5, S p. 2 | The author reads and can defend every sentence; check the ILIAS page and university rules on AI-drafted text | AUTHOR |
| F3 | LLM outputs are data, not sources for facts; facts and references the analysis relies on are verified | G 4, G 6 | No factual claim rests on model output | met (10 Dec: every fact in the text comes from a cited source or from the analysis code, no model reply is used as a source; the sources added on 10 December were read in the original; the full reference check is A6, author) |
## G. Style and language (20%)

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| G1 | Polished academic English; logical flow; correct grammar, punctuation and spelling | G 6, S p. 2 | A full read-through by the author, then a spelling and grammar pass | AUTHOR |
| G2 | One coherent argument from question through framework, design and results to conclusions | G 6 | Each section opens by saying how it serves the question | met (10 Dec: question, hypotheses H1-H3, a design built to test them, results ordered by hypothesis, ethics from the results, a conclusion that answers the question. Sections do not open with an explicit link sentence, for lack of room under the limit; left to the read-through, G1) |
## The guide's own final checklist (G 7)

Ticked only when the items above that it summarises are met.

- [x] Individual work, in English, pathway named (A1)
- [x] Main text 18,000-21,000 characters with spaces (A2)
- [ ] Focused question, connected to Responsible AI, with a conceptual and analytical framework (C1-C8)
- [ ] Systematic prompt variation; model, access date, settings, context and protocol explained (B3-B5, C7)
- [ ] What went well and what went wrong, with evidence the reader can find in the documentation (C12, C13, B7)
- [ ] Complete interaction record in the appendix or through the link (B1, B2)
- [ ] Ethical implications, limitations and improvements, proportionate to the evidence (D1-D5)
- [ ] Sources cited consistently and checked; AI use disclosed (A5, A6, F1)
- [ ] No personal, sensitive or confidential information anywhere (E6, E7)
- [ ] Uploaded file opens, links work, submitted in the ILIAS folder (A7)

## Open questions

- **ILIAS page**: further instructions and accepted file formats (G 6). Not yet read.
- **Professor's answer** on the criminal-history lines (E3): accepted, 9 December 2026.
- **Lecturer's feedback on the draft** (11 December 2026): suitable for Task B, the offences acceptable; asked to keep significance, clinical relevance and alternative explanations apart and to justify the equivalence range. Both done in draft 8 (Sect. 3.5, Appendix C, change log section 10).
- **Public link** for the transcripts (B1, B2): public repository, or a data deposit such as Zenodo.
