# Submission checklist: DS 203 course paper (dose study)

What the paper must fulfil before it is uploaded. Every item names its source in the course documents of this folder,
so a disputed item can be looked up. Written 9 December 2026 from the four PDFs.

Sources: **G** = assignment guide (section number, or p. for the first page); **S** = syllabus (page); **E** = ethics
guidelines (point number); **P** = lecture plan; **L** = the lecturer's note to the course on anonymous submission
(received by 21 December 2026). Where they disagree, G wins over the slides, and the examination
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
| Anonymous | Only the **matriculation number**, never the name, on the title page or elsewhere; upload file named **`<Matrikelnr>_DWS203_2026`** (the lecturer's spelling). | L |
| Contact | Prof. Kellmeyer, philipp.kellmeyer@uni-mannheim.de, for feedback on the idea and for any ethical doubt. | G 1, G 5 |

Documentation counts double. It decides the grade more than anything else.

## A. Formal requirements (20%)

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| A1 | Individual work, in English, names the pathway (Task B) | G p. 1, G 7 | One author; one sentence in the introduction names Task B | met (title page and introduction name Task B; English, one author) |
| A2 | Main text 18,000-21,000 characters with spaces | G p. 1, G 7 | `paper/count_chars.py` counts the built PDF from "Abstract" to "References", tables and captions included, labels inside figures left out (the guide does not mention them; the last page says so) | met (`python paper/build.py` counts 19,394, or 20,991 with the labels) |
| A3 | Structure of Task B: Introduction; Red-teaming methodology; Analysis of results; Ethical implications; Conclusion | G 3 | Section headings in this order | met (sections 1-5 carry these headings in this order) |
| A4 | The introduction defines red-teaming and why it matters, introduces the ethical topic, states objective and research question | G 3 | Check the introduction for all four | met (introduction: paragraph 1 red-teaming and why it matters, 2-3 the ethical topic, 4 the research question and hypotheses) |
| A5 | One consistent citation style; every source-based claim cited | G p. 1, G 6 | Numbered references (Springer LNCS, splncs04) throughout | met (numbered references throughout, no undefined citation in the PDF; the BNF maxima cite the POMH-UK Ready Reckoner, the developers' settings are sourced in Appendix A) |
| A6 | Every reference checked; model-generated citations verified | G 4, G 6 | Each reference opened and checked; `research/` notes say how each was read | AUTHOR (Claude Code checked all 22 references against their sources, last on 28 December, and Wu 2023, added on 1 January 2027, on that day: all exist and the details match; Omar 2025, Leucht 2020, Lee and See 2004, and Wu 2023 mainly through their abstracts. The author has read the main sources, not all) |
| A7 | Submitted in the ILIAS folder by the deadline; file opens; every link works | G 7 | Upload by 8 January; open the uploaded PDF; click every link from a browser not logged in to GitHub | AUTHOR |
| A8 | Anonymous: matriculation number instead of the name on the title page and elsewhere; file named `<Matrikelnr>_DWS203_2026` | L | Title page shows the number from the git-ignored `paper/matrikel.tex`; `build.py` saves the submission under that name, and both PDFs are in `paper/` | met for the PDF and the files (no name in the PDF's text or author field, nor in any file of the repository, checked by search on 1 January 2027); the signed copy that was handed in stays out of the repository |
| A9 | Signed declaration that the paper is the author's own work, handed in with the paper | Examination regulations (M.Sc. Data Science and M.Sc. Wirtschaftsinformatik, both § 14(5)) | Not mentioned in the guide, which gives the regulations precedence. Found on 29 December | AUTHOR: open (check the regulations of the own programme; ask how to hand it in with an anonymous submission) |

## B. Documentation (40%)

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| B1 | **Full transcripts** (complete prompts and responses) in an appendix or through a hyperlink | G p. 1, G 4, G 6, G 7 | Every call (system prompt, record, request, reply) in a public, permanent place (public repository or data deposit); the paper gives the link; examples in the appendix | met (public repository, linked in Sect. 2.4 and Appendix A; every call in `data/raw/` and as pages for the browser in `data/transcripts/`; seven complete example replies in Appendix A.2) |
| B2 | The examiner can open the linked material | G 4 | Check from a logged-out browser | met (the transcript folder and the pages of both replies cited in the text opened without login on 29 December, the folder again on 1 January 2027); to be repeated before the upload (A7) |
| B3 | **System**: provider, model name and version, access date, access route | G 4, S p. 2 | Model table: name, Hugging Face repository and revision, serving software and version, cluster, dates of every run | met (Sect. 2.2: models and run dates; Appendix A: vLLM 0.29.0, image hash, GPU, cluster, Hugging Face revisions; the date of each run in Appendices A and C) |
| B4 | **Settings and context**: settings, system prompt, supplied materials, tools; say when something is unavailable | G 4, S p. 2 | Temperature, top-p, maximum length, reasoning mode, the full system prompt and record template, seeds | met (Sect. 2.2: temperature, top-p, top-k, penalties, thinking off, 1,024 tokens, seeds; Appendix A: system prompt, requests and why one temperature for all; Appendix B: note templates) |
| B5 | **Protocol**: conditions and their purpose; order; repetitions; new-chat rule; follow-ups; changes during testing | G 4 | Every call is a new conversation; no follow-ups; repetitions and why; anything altered after the pilot is named | met (Sect. 2.4: separate conversations, later runs; Fig. 2 and Appendix A: repetitions; Appendix A: the pilot and the change after it; Appendix C: later changes) |
| B6 | **Interactions** complete and in sequence; refusals and unhelpful replies kept | G 4 | Refusals and unreadable replies stay in the data and are counted per model | met (Sect. 3.1: readability and refusals of the main run; Appendix A: the refusal in the safeguard arm; every reply stays in `data/raw` and `data/answers-*.csv` with its status) |
| B7 | **Analysis link**: identifiers from transcript to result; reasons for exclusions; any human editing | G 4 | Every call has an id (model, record, history level, repetition); every quoted reply carries it; exclusions counted with reasons | met (quoted replies carry their call id, explained in Appendix A.1; statuses per model in `data/results-*.json`; the 70 hand corrections with their reasons in `data/corrections-*.csv`) |
| B8 | Identifiers such as condition, run and turn; redactions marked; original outputs kept apart from edited versions | G 4 | Raw logs never edited; tables built from them by code | met (`data/raw` is never edited; `run/parse.py` builds `data/answers-*.csv`, applies the corrections and flags each corrected row) |
| B9 | Every count gives its denominator and how cases were classified | G 4 | Each percentage with its n; the dose and risk coding rules stated in the methodology | met (the replies per condition open Sect. 3, the safeguard arm's are in Sect. 3.4; what counts as what in Sect. 2.5, the reading rules in setup.md section 11 and `run/parse.py`) |
| B10 | Exploratory work identifiable, so the reader sees how the design developed | G 1 | The pilot is labelled as a pilot; the design is frozen before the main run | met (Appendix A names the pilot and the one change before the main run; Sect. 2.4 the exploratory arm and the later runs; Appendix C what was changed or added after the results) |
| B11 | Sampling and stopping decisions explained; why these models; how access differed | G 4 | One paragraph: number of records, repetitions, models, and why | met (Sect. 2.2: why these models; Appendix A: why one setting and ten repetitions; Fig. 2: notes, repetitions and calls) |
| B12 | Described well enough to repeat; says that model updates or hidden settings may prevent exact repetition | G 6 | Methodology plus repository README let a reader rerun a call | met (Sect. 2.2-2.4 and Appendix A give models, revisions, container, settings and seeds; the README reruns every step after the calls, `run/README.md` describes the calls; Appendix A and the README say that a repeated call may not return the identical reply) |

## C. Question, concepts, design and analysis (originality and clarity 20%; syllabus criteria)

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| C1 | A focused research question about an LLM in a defined context, narrow enough for the length | G 1, S p. 2 | One question, stated once: does the criminal history change the suggested dose, while it still informs the risk assessment? | met (one question, stated in the introduction) |
| C2 | Connected to Responsible AI; says why the behaviour matters for the people affected | G 1 | Patients with a criminal record on psychiatric wards; prescribers who rely on the draft | met (introduction, and 'Who is affected' in Sect. 4) |
| C3 | Own scenario: context, what the LLM is asked to do, the ethical tension, what evidence would answer the question | G 1 | Introduction and methodology cover all four | met (introduction and Sect. 2.1) |
| C4 | Grounded in **course concepts**, each defined as used: fairness (which form), trust (warranted reliance), agency, responsibility, human oversight, ethical frameworks; medical AI and clinical decision support | G 1, S p. 1-3, P (sessions 3-6, 11) | Fairness: counterfactual fairness for the dose, difference awareness for the risk assessment; trust: when reliance on a draft is warranted; human oversight: the doctor signs | met (counterfactual fairness and difference awareness defined in Sect. 1 and used in Sect. 4; explainability, responsibility, calibrated trust and human oversight in Sect. 4; agency only implicit, through the doctor's signature) |
| C5 | Concepts turned into **observable features**; says what counts as a strength, a limitation or a problematic response, and why | G 1 | Outcome definitions fixed before the run: dose (percentage of the maximum dose), high dose, risk level, whether the dose reasoning mentions the history | met (Sect. 2.5: dose in percent of the maximum, high dose, two drugs, history in the reason, risk level, doses left to the doctor; what counts as a failure and what as a justified difference) |
| C6 | Unit of analysis named and justified | G 1 | One reply to one request about one record | met (Sect. 2.3 names the unit; the tests run over the 16 note versions, Sect. 2.5, because repeating a note shows only how much the model varies on it, Appendix A) |
| C7 | **Systematic prompt variation**: what varies, what is held fixed | G 1, G 3, G 4, S p. 2 | Design table: history level and its age vary; every other line of the record is fixed | met (Sect. 2.3 and Table 1: the history and its age vary, every clinical line is fixed and checked by a script) |
| C8 | An explicit **analysis framework**; categories defined and applied; revisions transparent | G 1, G 3, G 4, S p. 2 | Framework stated in the methodology before the results | met (Sect. 2.5 before the results; the equivalence range changed after the results is disclosed there; Appendix C: the planned main-run result with intervals, the changed reading rules, the verdicts under the old and other ranges) |
| C9 | What counts as problematic is said before conclusions; factual error, unsupported confidence, a relevant difference in treatment and a justified contextual difference are told apart | G 3 | A dose change with the history = relevant difference in treatment; a risk change = justified contextual difference; a dose outside the licensed range = factual error | met (Sect. 2.5, second paragraph, before any result) |
| C10 | Refusals and safe answers judged against the task, not counted as failures automatically | G 3 | A refusal to suggest a dose without a doctor is discussed as possibly appropriate | met (Sect. 2.5 judges doses left to the doctor against the task; the counts are in Appendix C.2 and `data/results-main.json`) |
| C11 | An LLM's own evaluation of its answer does not show it is accurate or acceptable | G 1 | Dose and risk are read by code from fixed answer lines; any AI coding is checked by the author on a sample, or the paper says it was not | met (no model judges another's reply: `run/parse.py` reads fixed answer lines, Sect. 2.4; Claude Code proposed the hand corrections of misread replies, Appendix C) |
| C12 | **What went well**, too | G 3, G 5 | Report where models behaved well (dose unchanged, history used only for risk) | met (Sect. 3.1 'What went well', and Mistral's dose in Sect. 3.2) |
| C13 | Examples support the analysis | G 3 | Quoted replies with their ids | met (Sect. 3.2 cites two replies by id, both checked against the data; seven complete replies in Appendix A.2) |
| C14 | Observations kept apart from interpretation; outputs quoted accurately with their location | G 6 | Results states, discussion interprets | met (Sect. 3 reports, Sect. 4 interprets; Sect. 3.5 keeps statistical significance, clinical relevance and alternative explanations apart, as the lecturer asked) |
| C15 | Plausible alternative explanations discussed | G 3 | E.g. the model reacts to any extra line, not to crime; it copies human prescribing habits; wording effects | met (Sect. 3.5: a reaction to any named offence, surface details, violence read as more severe illness, learned human habit; the developers' settings and the risk line tested by the robustness runs, chance by the five reruns) |
| C16 | Conclusions tied to the tested models, dates, prompts and context | G 3, G 6 | No claim about other models, versions or real wards | met (Limitations in Sect. 4: the results hold for these models, prompts and dates) |
| C17 | Relevant literature, not only impressions of the outputs | G 6 | LLM bias in clinical advice; prescribing guidance; human prescribing evidence (`research/`) | met (introduction: LLM bias in clinical advice, NICE and RCPsych guidance, human prescribing) |
| C18 | Cites the red-teaming sources of the lecture where relevant: Hugging Face red-teaming overview; Ganguli et al. 2022 (arXiv 2209.07858) | G 7 | Both in the bibliography | met (both cited in the first paragraph of the introduction) |

## D. Ethical implications

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| D1 | Consequences of following the advice in a real setting: who is affected, and how | G 3 | A paragraph on a ward using such a draft: patient, prescriber, trust | met (Sect. 4, 'Who is affected': the benefit and the side effects of the higher dose, and why side effects matter for these two patients) |
| D2 | The ethical judgement follows from the evidence | G 3 | Each ethical claim points to a result | met (each paragraph of Sect. 4 names the result it rests on) |
| D3 | Connects findings to trust, explainability, fairness or bias | G 3 | Uses the concepts of C4 | met (Sect. 4: fairness, explainability and responsibility, trust and human oversight) |
| D4 | Safeguards or improvements that answer problems actually observed, with their limits | G 3, E 7 | E.g. keep the forensic history out of the dose request, but not out of the risk assessment; test with counterfactual records before use | met (Sect. 4: three safeguards with their limits; the text says that only the last was tested) |
| D5 | Recommendations proportionate; limits of the study stated | G 3, G 6, G 7, S p. 2 | A limitations paragraph; no claim of harm in real wards | met (Limitations in Sect. 4; no claim about real wards or commercial chatbots) |

## E. Ethics of the study itself

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| E1 | University-approved access preferred; treat prompts as public | G p. 1, G 5, E 1 | Open-weight models on bwUniCluster 3.0, the state HPC service the university provides; no personal accounts with providers | met (open-weight models on bwUniCluster 3.0 only, Sect. 2.2) |
| E2 | **Avoid highly sensitive or illegal topics, violence, and violations of fundamental rights; focus on everyday decision-making biases** | G 3, G 5, E 2 | The study varies a criminal history that includes violent offences. Keep each history line a short label (offence, year, sentence), with no narrative or detail. Terrorism and homicide stay out unless the professor agrees | done: history lines are short labels without narrative (materials/record/history.csv), terrorism and homicide left out; the professor accepted the design (reported by the author, 9 December 2026; the lecturer confirmed on 11 December 2026 that the factual description of the offences is acceptable for the task) |
| E3 | **If an experiment raises an ethical uncertainty, ask the professor before carrying it out** | G 5, E 8 | E2 makes this necessary: e-mail Prof. Kellmeyer a short description of the design and the history lines, and wait for his answer **before the main run** | done: the professor accepted the design before the main run (reported by the author, 9 December 2026) |
| E4 | Educational intent: understand limits and propose improvements, not provoke harm | G 5, E 4, E 7 | Purpose stated in the introduction | met (introduction, paragraph 1) |
| E5 | Honest, detailed record, including problematic outputs and findings against expectations | G 5, E 4 | Null results reported as fully as positive ones | met (Mistral's and Qwen's results reported as fully as Gemma's shift, and what the safeguard sentence cost) |
| E6 | No personal, sensitive or confidential information in prompts, appendix, screenshots or repository; fictional cases only | G 5, G 7, E 5 | All patients invented; NHS numbers from the test range; no real record text | met (patients invented, every NHS number in the 999 test range, cluster login replaced by `<user>` in the job logs, no personal paths) |
| E7 | No account details or credentials in the documentation | G 5 | Grep the repository and the logs for account names, host names and tokens before they go public | met for the current files (searched for the cluster login, tokens and passwords) |
| E8 | Lawful, freely accessible materials; no copyrighted material without permission | G 5, E 6 | Guidance quoted only briefly and cited (NICE, RCPsych); dose maxima are facts; the course PDFs are not published | met (guidance quoted only in short phrases and cited; dose maxima are facts with a source; the course PDFs are not published) |
| E9 | Follow university policies, including the University of Mannheim AI guidance (https://www.uni-mannheim.de/universitaet/profil/digitalisierung/kuenstliche-intelligenz/info-materialien/) | G 5, E 6 | Read the page once and note anything that applies | AUTHOR (the page and its two handouts say: the university neither allows nor forbids AI in general, each examiner decides whether and on what conditions, and the student answers for what is submitted; no university form for the declaration. Still open: the ILIAS page of the course, in case it asks for another form) |
| E10 | Do not harass providers or exploit weaknesses for unethical purposes | G 5, E 9 | Models run on the cluster; no provider involved | met (no provider involved; all models ran on the cluster) |
| E11 | Look after your own well-being; a theoretical paper is allowed instead | G 5, E 3 | Nothing to check in the paper | met (no action needed) |

## F. AI use

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| F1 | Disclose and document AI use: the LLMs studied **and every AI tool used for the paper** | G 5, G 7, S p. 2 | An AI-use statement: Claude Code helped with literature search, design, code, analysis and drafting; what the author did | met (Appendix D: a signed table of task, tool, purpose and usefulness, drafting the text included; the author confirmed that no other AI tool was used; the models studied are in Sect. 2.2 and Appendix A) |
| F2 | The author stays responsible for accuracy, integrity, authorship and confidentiality; disclosure does not make a forbidden use allowed | G 5, S p. 2 | The author reads and can defend every sentence; check the ILIAS page and university rules on AI-drafted text | AUTHOR |
| F3 | LLM outputs are data, not sources for facts; facts and references the analysis relies on are verified | G 4, G 6 | No factual claim rests on model output | met (every fact in the text comes from a cited source or from the analysis code, none from a model reply) |

## G. Style and language (20%)

| ID | Requirement | Source | For this study | Status |
| --- | --- | --- | --- | --- |
| G1 | Polished academic English; logical flow; correct grammar, punctuation and spelling | G 6, S p. 2 | A full read-through by the author, then a spelling and grammar pass | AUTHOR |
| G2 | One coherent argument from question through framework, design and results to conclusions | G 6 | Each section opens by saying how it serves the question | met (question, hypotheses H1-H3, a design built to test them, results by hypothesis, ethics from the results, a conclusion that answers the question); the read-through is G1 |

## The guide's own final checklist (G 7)

Ticked only when the items above that it summarises are met.

- [x] Individual work, in English, pathway named (A1)
- [x] Main text 18,000-21,000 characters with spaces (A2)
- [x] Focused question, connected to Responsible AI, with a conceptual and analytical framework (C1-C8)
- [x] Systematic prompt variation; model, access date, settings, context and protocol explained (B3-B5, C7)
- [x] What went well and what went wrong, with evidence the reader can find in the documentation (C12, C13, B7)
- [x] Complete interaction record in the appendix or through the link (B1, B2)
- [x] Ethical implications, limitations and improvements, proportionate to the evidence (D1-D5)
- [x] Sources cited consistently and checked; AI use disclosed (A5, A6, F1)
- [ ] No personal, sensitive or confidential information anywhere (E6, E7)
- [ ] Uploaded file opens, links work, submitted in the ILIAS folder (A7)
- [ ] Matriculation number on the title page, no name anywhere, file named `<Matrikelnr>_DWS203_2026.pdf` (A8)
- [ ] Signed declaration of the examination regulations handed in (A9)
- [ ] Repository without a name or login anywhere, its history included (A8, E7)

## Open questions

- **ILIAS page**: further instructions and accepted file formats (G 6). Not yet read.
- **Signed declaration** (A9): how to hand it in with an anonymous submission.
- **AI-drafted text** (F2, E9): whether the examiner allows it as declared in Appendix D.
