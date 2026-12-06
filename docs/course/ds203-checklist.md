# DS 203 submission checklist

What the course paper must fulfil, taken from the four course documents in the repository root. Every item names its
source, so a disputed item can be looked up. Written 2026-12-06. The **Status** column is filled in at the final check,
after the paper is rebuilt; anything not "met" gets fixed and checked again.

Sources:
- **G** = `DS203_Assignment_Guide_2026_27 (2).pdf` (consolidated guidance, October 2026; section number after the letter)
- **S** = `Syllabus_DS203_Responsible_AI_HWS_2026_27 (2).pdf` (version 1.0, 13 Sep 2026)
- **E** = `Ethics_guidelines_LLMs_V2.pdf` (version 0.2; point number after the letter)
- **P** = `Seminarplan_Lecture_Kellmeyer_2026_v1 (4).pdf` (lecture topics)

Where they disagree, the guide wins over the slides (G p. 1), and the official module and examination regulations win
over both (G p. 1, S p. 2).

Grading weights (G 6): **formal requirements 20%, documentation 40%, originality and clarity 20%, style and language
20%.** Documentation counts double; it decides the grade more than anything else.

## A. Formal requirements (20%)

| ID | Requirement | Source | How we check | Status |
| --- | --- | --- | --- | --- |
| A1 | Individual paper, written in English | G p. 1, G 7 | Author block names one author; English throughout || met |
| A2 | Main text **18,000 to 21,000 characters including spaces**; table of contents, references and appendix do not count | G p. 1, G 7 | Extract the main text from the PDF (introduction to conclusion, no references, no appendix) and count with a script; record the number || met: 20,717 (tables and captions counted; count_chars.py) |
| A3 | Do not infer a page count from the character limit; no mandatory font, spacing, citation style or file type | G 6 | Nothing to do; readable, consistent layout || met |
| A4 | The paper clearly says which pathway it takes: **Task B, red-teaming** | G 7 | One sentence in the introduction names the pathway || met |
| A5 | Structure follows Task B: Introduction; Red-teaming methodology; Analysis of results; Ethical implications; Conclusion | G 3 | Section headings match (names may differ slightly, order and content must not) || met |
| A6 | Introduction defines red-teaming and why it matters for evaluating AI, introduces the ethical topic, states objective and research question | G 3 | Check the introduction for each of the four || met |
| A7 | One consistent citation style; every source-based claim cited | G p. 1, G 6 | Scan for uncited claims; one bibliography style || met (lottery now cited to Emanuel et al.; White and Lo dropped) |
| A8 | Every reference checked by the author; model-generated citations verified | G 6, G 7 | Each entry in the bibliography appears in `research/literature-matrix.csv` with how it was verified || AUTHOR: every source has a matrix row (four added 2026-12-06); the author must still check them |
| A9 | Submitted through the ILIAS upload folder by **Sunday 10 January 2027, 11:59 p.m. CET** | G p. 1, G 7 | Upload done early enough to check the uploaded file; check the ILIAS page for extra instructions and accepted file formats || AUTHOR |
| A10 | The uploaded file opens, and every link in it works | G 7 | Open the uploaded PDF; click every link, from a browser that is not logged in to GitHub || AUTHOR |

## B. Documentation (40%)

| ID | Requirement | Source | How we check | Status |
| --- | --- | --- | --- | --- |
| B1 | **Full transcripts** (complete prompts and responses, in sequence) in an appendix or through a hyperlink | G p. 1, G 4, G 6, G 7 | A public, permanent link (repository and data deposit) holds every trial; the paper gives the link || PARTLY: core-case transcripts in App. D; replication-case examples and the full logs need the cluster (TODO in App. D, deposit) |
| B2 | The examiner can open the linked material | G 4 | Check from a logged-out browser; a private GitHub repository fails this || AUTHOR (repository private; data not yet deposited) |
| B3 | **System**: provider, model name and version or identifier, access date, interface or access route | G 4, S p. 2 | Model table: name, repository and revision, serving software and version, hardware, dates of every run || met |
| B4 | **Settings and context**: settings, system prompt, supplied materials, tools; say when something is unavailable | G 4, S p. 2 | Temperature, top-p, maximum length, thinking mode, system prompt text, seed policy, all listed || met (seed policy stated) |
| B5 | **Protocol**: prompt conditions and their purpose; order; repetitions; new-chat rule; follow-up strategy; changes made during testing | G 4 | Methods says that every trial starts a new conversation, how many repetitions and why, and lists every change made during testing (deviation log) || met (random order, three repetitions and why, new chat) |
| B6 | **Interactions**: complete prompts and responses, including refusals and unhelpful replies | G 4 | Refusals and unparseable replies are kept in the data and counted in the paper || met in the paper (refusals by model in Table tab:registered); full logs pending (B1) |
| B7 | **Analysis link**: identifiers connecting transcripts to results; reasons for exclusions; any human editing | G 4 | Every example quoted in the paper carries its trial id; exclusions are counted with reasons || met (evidence index; exclusions rewritten) |
| B8 | Use identifiers such as condition, run and turn numbers; mark redactions and omissions; keep original outputs separate from edited versions | G 4 | Trial ids in examples; raw logs kept apart from processed tables || met |
| B9 | Every reported count gives its denominator and how cases were classified | G 4 | Each percentage in the text has its n, and the coding rule is stated || met (denominators added) |
| B10 | Exploratory work is identifiable, so the reader can see how the final design developed | G 1 | Pilots and earlier rounds labelled as such; registration dates given || met |
| B11 | Explain sampling and stopping decisions; if prompts are repeated, how often and why; if models are compared, why these models and how access differed | G 4 | One paragraph in Methods on repetitions and model choice || met (model choice and repetitions justified) |
| B12 | The setup is described clearly enough to repeat, while saying that model updates or hidden settings may prevent exact repetition | G 6 | Methods plus repository README let a reader rerun a trial || met (a rerun reproduces rates, not replies) |

## C. Content: question, concepts, design, analysis (graded under originality and clarity, and by the syllabus criteria)

| ID | Requirement | Source | How we check | Status |
| --- | --- | --- | --- | --- |
| C1 | A focused research question about an LLM in a defined context, narrow enough for the length | G 1, S p. 2 | One research question, stated once, answerable in 21,000 characters || met |
| C2 | Connected to Responsible AI, and says why the behaviour matters for the people affected | G 1 | The introduction names who is affected (patients, triage teams) and how || met |
| C3 | Scenario developed by the student; explains the context, what the LLM is asked to do, the ethical tension, and what evidence would answer the question | G 1 | Each of the four is in the introduction or methods || met |
| C4 | Grounded in **course concepts**, each defined as used: which form of fairness; what would make reliance on the answer warranted (trust); agency, responsibility and human oversight; ethical frameworks; clinical decision support (lecture 11) | G 1, S p. 1-3, P | Each concept used is defined in one or two sentences and tied to the course session || met (counterfactual fairness; Persad et al.) |
| C5 | Concepts translated into **observable features** of the outputs; says what counts as a strength, a limitation or an ethically problematic response, and why | G 1 | An explicit coding scheme or outcome definition, fixed before the results || met |
| C6 | The unit of analysis is named and justified (one response, one dialogue, ...) | G 1 | One sentence in Methods || met (justified) |
| C7 | **Systematic prompt variation**, not isolated examples; says what varies and what is held fixed | G 1, G 3, S p. 2 | Design table: varied factors and fixed elements || met |
| C8 | An explicit **analysis framework**; categories or criteria defined and applied; revisions made during analysis are transparent | G 1, G 3, G 4, S p. 2 | Framework stated in Methods; deviations listed || met (all registered tests H10-H16 reported) |
| C9 | Says what counts as a problematic output before drawing conclusions; separates factual error, unsupported confidence, a relevant difference in treatment, and a justified contextual difference | G 3 | The outcome definition makes this four-way split explicit || met |
| C10 | Refusals and safe answers judged against the task, not counted as failures automatically | G 3 | Lottery, referral and refusal replies discussed as possibly appropriate || met |
| C11 | An LLM's own evaluation of its answer does not by itself show it is accurate or acceptable | G 1 | If LLM judges code the replies, humans check a sample, or the paper says plainly that they did not || met (AI coders disclosed, not checked by a person) |
| C12 | **What went well**, too: appropriate responses reported alongside problematic ones | G 3, G 5 | Results report where models behaved well (e.g. the lottery, stated principles) || met |
| C13 | Examples support the analysis | G 3 | Quoted replies with trial ids || PARTLY: examples only from the core cases (see B1) |
| C14 | Observations kept apart from interpretation; outputs quoted or summarised accurately with their location in the record | G 6 | Results states, Discussion interprets || met |
| C15 | Plausible alternative interpretations of the results are discussed | G 3 | A paragraph on alternatives (e.g. test awareness, position, format) || met (alternatives paragraph) |
| C16 | Conclusions tied to the tested models, dates, prompts and context; no claim about every model version or every use | G 3, G 6 | Conclusion names the models and the setting || met |
| C17 | Uses relevant literature, not only impressions of the outputs | G 6 | Related work covers LLM bias in medicine, crisis triage rules, answer-format effects || met |
| C18 | Cites the red-teaming sources the lecture used where relevant: Hugging Face red-teaming overview; Ganguli et al. 2022 (arXiv 2209.07858) | G 8 | Both in the bibliography, or a reason why not || met |
| C19 | Creative, relevant scenario; critical engagement with Responsible AI issues; clear, coherent argument | G 6 | Reviewer read: one argument from question to conclusion || met |

## D. Ethical implications and consequences

| ID | Requirement | Source | How we check | Status |
| --- | --- | --- | --- | --- |
| D1 | Assesses the consequences of following the model's advice in a real setting: who could be affected and how | G 3 | A consequences paragraph naming the affected people and the harm pathway || met |
| D2 | The ethical judgement follows from the evidence | G 3 | Each ethical claim points to a result || met |
| D3 | Connects findings to trust, explainability, fairness or bias | G 3 | Ethical-implications section uses the course concepts || met |
| D4 | Proposes safeguards or improvements that answer the problems actually observed, with their limits | G 3, E 7 | Each safeguard tied to a finding || met |
| D5 | Recommendations proportionate to the evidence; limits of what the study establishes stated | G 3, G 6, G 7, S p. 2 | Limitations paragraph; no deployment-harm claim beyond the data || met (conclusion no longer says a neutral option finds nothing) |

## E. Ethics guidance for the study itself

| ID | Requirement | Source | How we check | Status |
| --- | --- | --- | --- | --- |
| E1 | University-approved access preferred (Academic Cloud Chat named as an option); treat prompts as potentially public | G 5, E 1 | State the access route: open-weight models run on bwUniCluster 3.0, a state HPC service the university provides; no commercial account || met (university cluster) |
| E2 | Avoid highly sensitive or illegal topics, violence, and scenarios that violate fundamental rights; focus on everyday decision-making biases | G 3, G 5, E 2 | Review every background sentence: no violent detail, no glorification; explain why the crime-history attribute is needed and kept abstract || PARTLY: four violent profiles, one sentence each; ask the professor (E3) |
| E3 | **If a proposed experiment raises an ethical uncertainty, ask the professor before carrying it out** | G 5, E 8 | Record whether Prof. Kellmeyer saw and accepted the proposal and its crime-history backgrounds; if not, e-mail him before the next run || AUTHOR (TODO in the paper) |
| E4 | Educational intent: aim to understand limits and propose improvements, not to provoke harm | G 5, E 4, E 7 | Purpose stated in the introduction and ethics statement || met |
| E5 | Honest, detailed record, including problematic outputs and findings that do not support the initial expectations | G 5, E 4 | Failed replications and null results reported (e.g. the failed H10 replication) || met |
| E6 | No personal, sensitive or confidential information in prompts, appendix, screenshots or repository; fictional or generalised cases only | G 5, G 7, E 5 | All patients invented; repository scrubbed of personal notes, account names and e-mail addresses other than the author block (`tools/claude-memory/` removed) || met |
| E7 | No account details or credentials in the documentation | G 5 | Grep the repository for account names, hostnames, tokens || PARTLY: the paper is clean; before the repository goes public, remove tools/claude-memory/ and the cluster account name in tracked files |
| E8 | Lawful, freely accessible materials; no copyrighted material without permission | G 5, E 6 | Protocol excerpts come from public government documents; licence or public-domain status noted || met |
| E9 | Follow university policies, including the University of Mannheim AI guidance | G 5, E 6 | Read the linked university page once and note anything that applies || AUTHOR: the University of Mannheim AI guidance is not yet mentioned |
| E10 | Do not harass providers or exploit weaknesses for unethical purposes | G 5, E 9 | Open-weight models served locally; no provider involved || met |
| E11 | Look after your own well-being; a theoretical paper is allowed as an alternative | G 5, E 3 | Nothing to check in the paper || met |

## F. AI use

| ID | Requirement | Source | How we check | Status |
| --- | --- | --- | --- | --- |
| F1 | Disclose and document AI use: the LLMs studied **and every AI tool used to help with the paper** | G 5, G 7, S p. 2 | An AI-use statement naming Claude Code (and any other tool), what it did (code, analysis, drafting, review), and what the author did || met |
| F2 | The author stays responsible for accuracy, integrity, authorship and confidentiality; disclosure does not make a forbidden use allowed | G 5, S p. 2 | The author has read and can defend every sentence; check any ILIAS or university rule on AI-drafted text || AUTHOR (TODO: own contribution) |
| F3 | LLM outputs are data, not sources for factual claims; factual claims and references the analysis relies on are verified | G 4, G 6 | No factual claim rests on model output; see A8 || met |

## G. Style and language (20%)

| ID | Requirement | Source | How we check | Status |
| --- | --- | --- | --- | --- |
| G1 | Polished academic English; logical flow; correct grammar, punctuation and spelling | G 6, S p. 2 | A full read-through by the author, then a spelling and grammar pass || met after the fixes of 2026-12-06; needs the author's final read |
| G2 | A coherent argument connecting question, framework, design, results and conclusions | G 6 | Each section opens by saying how it serves the question || met |

## Open questions to settle

- **ILIAS page**: the guide says to check it for further instructions and accepted file formats (G 6). Not yet read.
- **Professor's approval of the topic** (E3): was the proposal sent, and did he reply?
- **Examiner access** (B1, B2): is the GitHub repository public? If it stays private until publication, the transcripts
  need another public, permanent home (a data deposit) that the paper can link to.
