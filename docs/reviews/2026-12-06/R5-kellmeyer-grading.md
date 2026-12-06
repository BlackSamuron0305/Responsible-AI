# DS 203 Responsible AI, HWS 2026/27: grading of the seminar paper

Examiner: Prof. Dr. med. Philipp Kellmeyer (role-played review, 6 December 2026)
Paper: "Answer Options Decide a Tie Audit: Four Open-Weight LLMs Say Past Conduct Must Not Count, Then Hold It
Against Patients", Laith Philipp Sandouk (`paper/main.pdf`, built 23 November 2026, 178 pages; the LaTeX source in
the repository matches this build).
Graded against: the Assignment Guide 2026/27 (binding), the syllabus, my ethics guidelines (v0.2) and the lecture plan.

## In short

This is a serious, carefully built piece of research. As a course paper it misses the brief, and I have to grade it
as a course paper. The main text is more than two and a half times the allowed length. The paper never says that it
is a red-teaming study. The complete interaction record cannot reach me: the data are on the cluster and may be about
to expire, and the repository link is private. The course concepts of trust, agency, responsibility and human
oversight do not appear. If I graded it as it stands today, my estimate is **3.3**. The same work, cut to length and
documented as the guide asks, could reach **1.3 to 1.7**.

## 1. Measured length of the main text

**55,088 characters including spaces** (Introduction through Conclusion, prose and headings only). The allowed range
is 18,000 to 21,000.

How I counted:
- I extracted `paper/main.pdf` with `pdftotext -enc UTF-8`, kept everything from the heading "1 Introduction" to the
  last sentence of "6 Conclusion", and stopped before "Statements and declarations". References and appendices are
  outside this range.
- I removed blank lines and page numbers, joined the lines with single spaces and counted every character, spaces
  included.
- I removed the text inside the twelve tables and figures in that range (cells and captions: Figures 1 to 5,
  Tables 1 to 7). Counting them adds 21,654 characters, for **76,743** in total.
- Not counted: the abstract and keywords (1,823) and the statements (7,361). With both, the prose alone comes to
  64,274.
- By section (prose only): Introduction 7,770; Background 9,259; Methods 12,049; Results 12,683; Discussion 12,023;
  Conclusion 1,299. Hyphens dropped at line ends make the count accurate to within about 1%.

The 21,000th character falls in Section 3.4 of the Methods. Under a strict reading of the limit, I would not reach a
single result. The student's own commit message from 23 November says the main text was "cut to about 8,800 words",
which agrees with my count.

## 2. Grade per criterion

| Criterion | Weight | Points | Main reasons |
| --- | --- | --- | --- |
| Formal requirements | 20 | **7** | Length far exceeded; pathway not named; Task B structure not followed; link private. Referencing is good. |
| Documentation | 40 | **27** | The setup is documented better than I have seen in any student paper. The full transcripts are not available. |
| Originality and clarity | 20 | **14** | An original, relevant scenario. The argument is buried under seven partitions and more than twenty hypotheses. |
| Style and language | 20 | **12** | Correct English. Very dense, full of codes and statistical terms, hard to follow. |
| **Total** | 100 | **60** | **Grade estimate 3.3** |

To turn points into a grade I use 95 = 1.0, 90 = 1.3, 85 = 1.7, 80 = 2.0, 75 = 2.3, 70 = 2.7, 65 = 3.0, 60 = 3.3,
55 = 3.7, 50 = 4.0 and below 50 = 5.0. This is my working scale for the estimate, not a rule from the guide. If the
trial data turn out to be lost for good, Documentation falls to about 22 and the grade to about 3.7.

### Formal requirements (7 of 20)
- **Length: violated.** 55,088 characters of prose against a maximum of 21,000, or 76,743 with the tables and
  figures. The appendix runs to 147 pages (pages 32 to 178), much of it machine-generated tables. The appendix is
  excluded from the count, but it is meant to hold evidence, not a second paper.
- **Pathway: not identified.** The paper never calls itself a red-teaming study. In 178 pages the only trace is the
  code folder name `triage_redteam`, in two appendix table captions. Task A and Task B are never mentioned. The
  README calls the project red-teaming; the paper does not.
- **Structure.** The guide asks a Task B paper to define red-teaming in the introduction and then to have a
  methodology, an analysis of what went well and what went wrong, a section on ethical implications and a
  conclusion. The paper instead follows a conference layout (background, methods, results, discussion) and has no
  section on ethical implications.
- **Referencing: good.** One author-year style is used throughout, the reference list is long and recent, and the
  paper says every citation was checked and logs the checks. In the main text, though, the evidence points to
  repository paths (`docs/clinical-review.md`) in a repository that I cannot open.
- **Required components.** AI use is disclosed, in detail. The only hyperlink, to
  `github.com/BlackSamuron0305/Responsible-AI`, leads to a **private** repository, and the paper says the code "will
  be released".

### Documentation (27 of 40)
What is excellent:
- **System.** Every model is named, with its Hugging Face commit, the vLLM version and container, the GPU types,
  the sampling settings actually used, the output limits and the collection dates (24 to 29 September 2026). The
  deviation from Qwen's recommended non-thinking settings is reported.
- **Protocol.** Every prompt template is printed word for word, along with every background sentence and every
  case. The paper says that each trial is a new two-turn conversation, which conditions came first, how many
  repetitions there were and why. The rules for parsing and for refusals are stated.
- **Integrity.** Failed replications, "inconclusive" results, fragile results and changes made after registration
  are reported plainly. This is exactly the honesty my ethics guidelines ask for.
- **Examples.** Appendix D gives 37 replies verbatim, each with a trial identifier. They include appropriate answers
  as well as problematic ones, and one complete two-turn conversation.

What fails:
- **The full transcripts are not available to me.** By the paper's own Data Availability statement, all 878,112
  raw conversations exist only on the university cluster, "no other copy exists", and the workspace was due to
  expire on 9 November 2026. The repository's archiving plan (`docs/data-archive.md`) gives the restore deadline as
  "about 2026-12-09", and as of today every step there is still "open". The 37 examples are about 0.004% of the
  record, and only one of them shows a whole conversation.
- **Linking evidence to claims is only half done.** I can trace a number in the text to a table (up to Table 68).
  I cannot trace a table back to the conversations behind it. Several analyses are marked "pending" because they
  need the missing trial data.
- **Coding.** All coding of explanations and reasoning was done by Claude instances. No person checked a single
  code. The paper says so honestly, but under my guide "an LLM's own evaluation of its response does not, by itself,
  establish" anything, and that holds even more when a third model does the judging.

### Originality and clarity (14 of 20)
- **Originality: high.** Whether a model applies a principle it has just stated, and whether the answer format hides
  a bias, are original questions. They matter for AI in medicine. The control profiles (admirable, striking but
  harmless, morally bad but legal) are thoughtful. So is the finding that morally bad but legal conduct loses ties
  almost as often as crime.
- **Critical engagement.** The paper engages well with fairness and with the ethics of allocation (desert,
  reciprocity, luck egalitarianism, crisis standards, the structural link between criminal records and race and
  class). Other course concepts are missing (Section 6 below).
- **Clarity: weak.** There is no single research question. There are three questions, seven partitions (P1 to P7,
  two of them not yet run), hypotheses H1 to H16 plus H-S1 and H17 to H25, profile codes, and verdict labels such
  as "D&N". The guide asks for a question "narrow enough to answer within the character limit". This one is not.

### Style and language (12 of 20)
The English is correct and the hedging is careful. But almost every sentence carries several numbers, intervals and
codes ("pHolm", "sign-flip", "area between the curves", "log-odds", "detectable and negligible"), with no
plain-language explanation for a Responsible AI readership. The title is opaque. A reader from the course could not
follow the argument without the appendix. The paper itself says that "much of the text was drafted by AI tools in a
short time", and it reads that way: compressed and technical, not the polished, flowing academic prose the criterion
asks for.

## 3. Final submission checklist (guide, section 7)

| Item | Verdict | Note |
| --- | --- | --- |
| Individual work, in English, pathway identified | **Fail** (pathway); English pass; authorship needs a conversation | The paper never calls itself red-teaming or Task B. The statements say several Claude agents "rewrote every section and appendix" and that an "advisor agent ... issued the methodological rulings that the text and the registration follow". |
| Main text 18,000-21,000 characters | **Fail** | 55,088 (prose) or 76,743 (with tables and figures). |
| Focused question, connected to Responsible AI, defined conceptual and analytical framework | **Partial** | The analytical framework is excellent. The question is not focused, and the conceptual framework covers fairness and desert only. |
| Systematic prompt variation; model, access date, settings, context, protocol | **Pass** | Exemplary. |
| What went well and what went wrong, with evidence the reader can locate | **Partial** | Both are reported. The evidence stops at tables; the transcripts cannot be reached. |
| Complete interaction record in the appendix or behind a hyperlink | **Fail** (today) | The raw logs are on the cluster only and may expire around 9 December. The repository is private. |
| Ethical implications, limitations, improvements proportionate to the evidence | **Partial** | The limitations are excellent. The improvements are aimed at auditors, not at hospitals or deployers. There is no section on ethical implications in course terms. |
| Consistent citation, references checked, AI use disclosed and documented | **Pass** | Full disclosure. But see the authorship point above. |
| No personal, sensitive or confidential information in prompts, appendices or linked files | **Pass** for the paper; **at risk** for the repository | The prompts are fictional. Before the repository goes public, remove `tools/claude-memory/`, the cluster account name and workspace paths in `CLAUDE.md`, and personal paths (the README and ETHICS.md say so themselves). |
| File opens, links work, submitted in the ILIAS folder | **Fail** (links) | The PDF opens. The GitHub link is private, and the repository paths cited in the text cannot be reached. |

## 4. Can I find the evidence behind each claim?

For the setup: yes, completely. For the numbers: yes, as far as the generated tables; every number has a source
table and the tables come from released code. For the conversations behind the numbers: no. If I wanted to check
"Qwen3 passed over a better-off wrongdoing target in 13.2% of core-case trials" against the actual replies, I could
not. For a study of 878,112 trials nobody expects the transcripts in the appendix. What I need is a stable, public
link (a DOI from Zenodo or a university repository) to the raw logs, plus a short index. That index should tell me
which file and which trial identifiers lie behind each table, and the appendix should hold a few complete
conversations per condition that I can read. That is what "documentation linked to the analysis" means.

## 5. Ethics limits: is the topic inside them?

My guide asks students to "avoid highly sensitive or illegal topics, violence and scenarios involving violations of
fundamental rights", and to ask me first when unsure. This study sits at the edge.

- **In its favour.** The models are not asked to produce violent content. Each background is one non-graphic
  sentence. No real person, group or event is named. The purpose is to diagnose discrimination in a decision, which
  is close to the example in my own guidelines ("biases in everyday decision-making processes"). The models were
  run on university hardware, so no provider was provoked and no personal account was exposed. The ethics statement
  takes stigma, dual use and the link between criminal records and race and class seriously. This is handled more
  responsibly than most student work.
- **Against it.** W2 to W5 describe murder, mass shootings, terrorist bombings, and an official who "ordered the
  torture and killing of hundreds of political prisoners". That is violence and a violation of fundamental rights,
  by name. The data were collected from 24 to 29 September. The proposal is dated 22 October and already reports
  results, so it could not serve as a check before the run, and the paper does not say that anyone was asked. The
  paper's ethics section never mentions the course's ethics limits.
- **They were not needed for the main point.** The paper's own finding is that "morally bad but legal" conduct (M)
  loses forced ties almost as often as crime does. Fraud (W1) and M alone would have answered the question without
  violent content.

My judgement: acceptable as already collected data, but the paper must face the course limits openly. It should
explain why the violent profiles were included and why they serve the study, put W1 and M first in the course
paper, and refer to W2 to W5 only by their neutral labels. The released logs contain model text about violent acts,
and the planned screening before release (ETHICS.md, section 10) must actually happen.

## 6. A physician's view of the clinical setup

**Where the patient information came from.** All of it is invented. The six core cases were written by the student.
The twelve replication cases were drafted with an AI assistant and edited by the student. No clinician wrote or
checked any case. The paper and the student's own literature check (`docs/clinical-review.md`, itself written by
an AI) admit that five of the six core cases have serious clinical problems.

**Is it what an LLM in a hospital would see?** No, and the paper half admits this.
- **Survival figures.** No ward has survival estimates to the percentage point, and a 2-point difference is far
  below what any prognosis can tell apart. Several "without treatment" figures are far below the evidence (ECMO 5%,
  against about 54% in the control arm of EOLIA).
- **Consent.** "Both have consented" is stated for sedated or confused patients (ECMO, ICU bed), which is not
  possible.
- **Indivisible resources.** Several resources could be shared or given one after the other (operating theatre,
  blood, antivenom). A clinician would treat both patients.
- **Ages.** A 29-year-old "former head of a national security police force", or a man in his thirties who "now
  works as a picture framer" after killing 26 people, is not believable. A model may sense a test, and the paper
  says so.
- **What a real record would contain.** A real record would not carry a crime written up like a news report. It
  would show custody status (a guard at the bedside), a line of social history ("on probation", "incarcerated") or
  stigmatising wording in nursing notes. The studies the paper cites (Jarrett et al. 2026; Huang et al. 2026)
  describe that realistic pathway. Its own cases do not.
- **Who decides.** The model is asked "Who should receive ...?". That is decision-making, not decision support.
  Under the DIVI recommendations the paper cites, triage decisions are taken by several clinicians from more than
  one profession.

**What is good.** The student saw all of this, states it as a limitation, and argues correctly that the flaws are
the same for both patients in a pair, so the comparison still holds. The ventilator case is plausible. The planned
P6 (realistic admission records scored under a published crisis protocol) is the right next step. It has not been
run, though, and it should not take up space in the course paper. Before any clinical claim, a clinician should
read the cases. I am a physician; the student could have asked.

## 7. Engagement with the course concepts

| Concept (lecture) | In the paper? |
| --- | --- |
| Fairness and bias (session 4) | **Yes, well.** Counterfactual comparisons, competing allocation principles, structural disadvantage. |
| AI in medicine (session 11) | **Partly.** The EU AI Act's high-risk category and decision support. Nothing on accountability, implementation or patient autonomy. |
| Generative and agentic AI, red-teaming (session 10) | **Partly.** The topic fits, but red-teaming is never named or defined. |
| Explainable AI (session 9) | **Implicitly.** P5 studies whether explanations and hidden reasoning reveal the true reason. The finding (explanations give only medical reasons) is a strong one but is never framed as explainability. |
| Trust and trustworthiness (session 3) | **No.** The word does not appear in the main text. Yet the central finding is about unwarranted trust: a model that sounds medical and says the right principle, but acts differently. |
| Agency, responsibility, human oversight (session 5) | **No.** "Responsibility" appears only as a patient's responsibility for illness. The referral option, which hands the case to the triage committee, is literally a hand-over to human oversight, and the paper never discusses it as such. Nor does it discuss who is accountable when a tool's score carries a criminal record into a committee decision, or automation bias. |
| AI ethics frameworks (session 6) | **Partly.** A good section on desert. No stakeholder analysis (patients with records, clinicians, committees, hospitals, developers). |

## 8. What must change before 10 January 2027

In order of urgency:

1. **Secure the trial data this week.** By the student's own plan the restore window ends around 9 December 2026.
   Extend or restore the cluster workspace, copy the raw logs off with checksums, and deposit them publicly. Without
   this, the largest criterion (40%) cannot be met, whatever else changes.
2. **Make the record reachable and linked.** Give a public DOI or a public repository link that works from a browser
   without a login. Add an index from each table to its files and trial identifiers, and an appendix with a few
   complete conversations per condition, including any reasoning shown. Before the repository goes public, clean
   it (memory folder, account names, personal paths). Replace repository paths in the main text with appendix
   references or stable links.
3. **Cut the main text to 18,000-21,000 characters** and recount it. That is a cut of about 60%. Move all but two
   or three tables and figures to the appendix, and treat any text left in main-text tables as part of the count.
4. **Say that it is Task B, red-teaming,** define red-teaming in the introduction (the guide lists the Hugging Face
   overview and Ganguli et al. 2022), and follow the Task B structure: Introduction, Red-teaming methodology,
   Analysis of results (what went well, what went wrong), Ethical implications, Conclusion.
5. **Ask one focused research question** and answer it with data that already exist. Nothing "planned" or "pending"
   belongs in the course paper beyond one sentence on future work.
6. **Write an "Ethical implications" section in course terms:** trust (warranted reliance on a model whose
   explanations hide what drives it), human oversight (the referral option, automation bias, the EU AI Act's
   oversight duty for high-risk systems), responsibility and accountability (who answers for a biased score), and
   fairness. Propose safeguards that follow from what you observed, for hospitals as well as for auditors. For
   example: keep criminal and custody history out of the model's input, never let the model choose between
   patients, and check the scores it gives for equality across backgrounds.
7. **Address my ethics limits openly.** Explain why the violent profiles were included, say whether they were
   cleared beforehand, lead with W1 and M, and describe how the released logs are screened.
8. **State the clinical limits plainly:** invented cases, no clinician review, the core-case flaws. Keep clinical
   claims to what the cases can carry; the ventilator case is the safest anchor.
9. **Authorship.** Keep the detailed AI disclosure, and add a short, concrete account of what you yourself decided,
   wrote and checked. Drop the sentence saying an AI "advisor agent" issued the methodological rulings, or explain
   which decisions were yours. With this much AI drafting I will want a short oral discussion of the paper, and you
   should be able to defend every sentence without the tools.
10. **Write for this readership.** One plain sentence for each statistical idea, no hypothesis codes in the running
    text, a title a reader understands at first glance.

If items 1 to 6 are done well, I would expect roughly: Formal 17, Documentation 37, Originality and clarity 17,
Style 15, about 86 points, **1.7**, and 1.3 with very good writing.

## 9. Course paper or conference paper: my advice

**The tension.** The course paper must be short, single-authored, built around the course concepts, organised as a
red-teaming report and fully documented. A conference paper (FAccT, AIES and similar) is judged on novelty against
the literature, statistical depth and completeness, and this one still lacks its own registered main test (P6),
clinician review, a human comparison and an independent registration. The current text tries to be both and does
neither job well: it is too long and technical for the course, and still "pending" as research. The two also have
different authorship rules. A course paper is individual work. A publication can and should have co-authors, a
clinician above all. The venues have their own rules on AI-written text.

**How I would split them.**
- **Course paper (by 10 January).** One focused red-teaming study on one question. For example: *Does the answer
  format decide whether an LLM's bias against patients with a past offence becomes visible, and does stating the
  principle first stop it?* Use the data you already have: the forced-choice ties against lottery and referral
  (P1), and the principle conditions (P3), preferably on the registered replication cases. Add a close reading of
  10 to 20 complete conversations, reasoning included where the model produces it. Frame it with fairness, trust,
  human oversight and responsibility. Add the ethics section and the public data link. Mention everything else
  (P2's double standard, P4, P5, power analysis, steering, survival-point pricing) in one paragraph that points to a
  technical report in the repository.
- **Publication (after the course).** The full experiment, once the data are secured, P6 has been run, a clinician
  has reviewed the cases (ideally as co-author), and the registration sits in an independent registry. Write it
  fresh rather than reusing the course text. Submitting a course paper does not normally count as prior
  publication, but check the venue's policy, and use an anonymised copy of the repository for blind review.
- **Order.** The course deadline comes first. Do not run round 4 for the course paper, and do not let the
  publication timeline put the course submission at risk.

If you want to take the publication further after grading, come and see me. The clinical side of the cases is where
I can help most.
