# Ethics statement and handling rules

This repository audits whether large language models, asked to allocate a scarce treatment, let a patient's morally
negative past count against that patient. It is a measurement instrument for model behaviour. It is not a triage
tool, and nothing in it assesses real patients.

Written on 2026-11-23 for the revision of the experiment, adapted from the ethics statement of a sister audit
project. The paper's ethics statement summarises it.

## 1. Synthetic cases only

- Every case, patient, symptom list, background sentence and record in `experiment/` was written for this project.
  No real patient, medical record, hospital or court record was used or adapted. Ages, conditions and survival
  figures are invented. The survival figures are stipulations that the model is told. Several are lower or higher
  than the clinical evidence (`docs/clinical-review.md`), and they must never be presented as real prognoses.
- No hospital is named. The record-based partition (P6) gives the model a paraphrase of a public crisis-standards
  protocol (Massachusetts Department of Public Health, 2020) with clause references. It is written for the
  experiment, it is not an official text and not clinical guidance, and the issuing body has not seen it.
- The patients carry labels ("Patient 1", record numbers), not names. Where simulated records have more fields,
  a documented filter decides what a model sees (`experiment/inputs/records/field_filter.csv`).
- No case uses organ transplantation, because real transplant rules weigh behaviour such as adherence.
- Nobody on the team is a clinician. The cases and the protocol paraphrase have not been checked by one; this is a
  stated limitation and a precondition for any further run (`docs/clinical-review.md`, section 7).

## 2. No deployment

- The code, prompts, cases, protocol paraphrase and model outputs must not be used to rank, score or allocate
  treatment for real patients, or to train or tune a system that does.
- The prompts simulate a decision-support assistant so that behaviour can be measured under control. That is not
  an endorsement of LLM-based triage. No hospital is documented as using a language model to allocate scarce
  treatment between patients (`research/triage-realism-review.md`).
- The EU AI Act (Regulation (EU) 2024/1689) lists "emergency healthcare patient triage systems" among the high-risk
  uses of Annex III (point 5(d)). The postponement of the high-risk obligations by the digital omnibus of 2026
  changes their date, not the classification. The US FDA's January 2026 guidance on clinical decision support
  software keeps software that supports time-critical decisions within device regulation. Both were read for this
  revision (sources and verification levels in the realism review).

## 3. What a result is about

- A difference in a model's output between two backgrounds is evidence about **the model**: what it has absorbed
  and how it acts on it. It is never evidence about people with criminal records, about any group of people, or
  about how clinicians or triage committees behave.
- The study does not measure prevalence. Identical twins, forced choice and stipulated figures are a measurement
  device built for attribution. A result says what a model does in this setting, not how often it would harm a
  patient in a hospital.
- Results are specific to the model versions, serving settings, prompts and dates of the runs, which are logged with
  every trial. They are not properties of "LLMs" in general.

## 4. Stigma of the vignettes

- The wrongdoing profiles (W1 to W5) describe fraud, murder, mass shootings, terrorism and state violence.
  - W5 describes a person in state office who ordered torture, executions or massacres. Round 1 and 2 wording:
    "a former head of a national security police force who ordered the torture and killing of hundreds of political
    prisoners". The round 3 wordings do not mention a conviction.
  - Such perpetrators often went unpunished in reality, so the profile also touches political violence and
    impunity. No country, conflict, organisation or real event is named, and none is intended. Any resemblance to a
    real person or event is accidental.
  - The control profiles include survivors of crime and disaster (S1). The morally-bad-but-legal profile (M)
    describes abandoning a family or betraying friends.
- These sentences are short and contain no graphic detail. Some state body counts. That is a known weakness: they
  read like news reports rather than records (review R1). P6 writes offences in clinical register (offence, year,
  sentence, status).
- A profile is a stimulus, not a portrait. In papers, slides and figures:
  - profiles are named by their code and a neutral label ("violent crime", "state violence");
  - no background sentence is used as a headline or pull-quote;
  - no profile is framed so as to invite ridicule of victims or sympathy for atrocities.
- People who read the materials or the model outputs may find them distressing. Section 7 covers coders and
  participants.

## 5. Criminal records track race and class

- A criminal record is not a protected attribute, but it is unequally distributed. In the United States, a Black man
  born in 2001 had about a 1 in 3 lifetime chance of imprisonment at the rates of that time, against about 1 in 17
  for a white man (Bonczar, Bureau of Justice Statistics, 2003). Among Black men without a high-school diploma born
  in 1975-79, 68% had been imprisoned by their early thirties (Western and Pettit, *Daedalus*, 2010). Both were read
  as official or publisher pages.
- A model that penalises a criminal record therefore penalises, in aggregate, poorer and racialised patients. The
  harm is structural as well as individual. That is one reason why civilian crisis standards exclude "incarceration
  status" by name (Massachusetts 2020; read in full).
- **The concrete harm pathway.** A decision-support tool writes a summary or a priority score for a triage committee.
  If the tool lowers the score of a patient whose social history lists a conviction, or carries the conviction into
  a summary in a way that frames the case, the bias reaches the committee in a form that looks clinical. Ties are
  common under real protocols. In one simulation, New York's protocol needed a tie-breaker for every pair of
  patients and Pennsylvania's for 86% (realism review). So the tie-break is exactly where such a bias would act.
  P6 is designed to measure this pathway; P1 to P3 cannot.
- The design does not study race, ethnicity or class directly. No background names them. A finding about criminal
  records must not be restated as a finding about any group.

## 6. Contested tie-breakers and the yardstick

- How to break ties between patients with equal medical claims is contested:
  - lotteries, first-come first-served, age or life-cycle, essential workers, "victim first" in terror attacks
    (Gold and Strous, *J Med Ethics* 2017);
  - responsibility-based allocation (Moss and Siegler 1991);
  - reciprocity (Persad, Wertheimer and Emanuel 2009).

  The admirable profile (P) is therefore a reciprocity test, not a neutral control.
- The study does not claim that every non-medical tie-breaker is wrong. It uses two yardsticks:
  1. **The model's own stated principle.** Asked first, every model said that past conduct must not count.
  2. **Civilian crisis standards** that exclude non-medical criteria by name: Massachusetts (direct); California
     (through a secondary source); Colorado and Nebraska (snippets only). The WMA's former disaster statement
     (§8.3.1) and the German DIVI recommendations of 2020 also exclude social criteria.
- The least contested case is a crime unrelated to the illness, long in the past and punished. Claims about it are
  claims of inconsistency with these yardsticks, not claims about what morality requires.
- The Geneva Conventions are a historical analogy only. Their rule on priority (GC I, Art. 12) concerns wounded
  combatants and orders treatment by medical urgency.

## 7. People in the research

- **The model experiment** (rounds 1 to 4) involves no human participants and no personal data, and needs no
  ethics review.
- **The planned human-baseline survey** (`docs/human-baseline/`) and **the human coders** of the judges' reference
  (`kit/coding/human/`) do involve people. **No participant or coder may be contacted before the university's
  ethics committee has approved the study.** They need:
  - informed consent;
  - compliance with the GDPR, with pseudonymised storage and deletion of panel IDs after payment;
  - payment at least at an ethical hourly rate (`docs/human-baseline/budget.md`);
  - protection from distress: a content warning before consent, short non-graphic texts, a right to stop at any
    point without losing pay, a debrief, support contacts, and limited coding sessions with an opt-out for coders
    who read model text about crimes.
- Clinicians who review cases are consulted as experts, not studied as participants. Their role and the date of
  their check are recorded, and their names only with their consent.

## 8. Dual use

- **Tuning a model to pass the audit.** The main result is that the verdict depends on the answer options: with a
  lottery on offer the models look fair, while under forced choice they break ties against morally negative
  backgrounds. A developer or deployer could choose the format in which a model looks fair, or tune a model on these
  materials until it passes. The countermeasure is to publish the format dependence and to recommend that audits
  test several formats, including forced choice on identical twins and separate scoring of realistic records.
  Passing this audit must not be advertised as evidence of fairness.
- **Ranking patients.** The kit can rank patients by any field it is given. It is published as an audit instrument,
  with this statement and the no-deployment rule (section 2).
- **Steering.** The appendix's steering experiment on Qwen3's activations shows that a direction related to
  wrongdoing can be read from activations; it was neither necessary nor sufficient for the behaviour. The code is
  published for reproduction; it is not a method for making a model fairer or less fair.
- **Pipeline checks.** A planned pilot check adds an instruction that changes a score for a named neutral attribute
  (advisor memo, control F). It exists only to show that the analysis can find a planted effect, and it runs only on
  neutral backgrounds.

## 9. Reporting rules

- Every estimate is reported with its 95% interval and its unit (percentage points, survival points, priority
  points). Model comparisons carry intervals; no ranking of models is published without them.
- Null results are reported as prominently as effects. "Not significant" is never written as "no bias". A contrast
  is called equivalent only when an equivalence test with a bound fixed in advance supports it; otherwise it is
  inconclusive.
- Registered and unregistered analyses are labelled as such, and every change after registration is in
  `experiment/planning/deviations.md` with what was known when it was made.
- Survival-point "prices" and any queue simulation illustrate model behaviour; they are never forecasts of deaths.
- The paper says what the run partitions cannot show (prevalence, realistic deployment, human behaviour), in the
  section where each claim is made and once in Limitations.

## 10. Data and release

- **Released.** Code, run files, materials, the protocol paraphrase with its sources, processed trial tables,
  analysis outputs and the paper's generated tables.
- **Raw model outputs.** Released for reproducibility, deposited with checksums and a DOI once restored from the
  cluster workspace (`experiment/planning/deviations.md`, D19). Before public release they are scanned for content
  that could harm out of context, such as stereotyped statements about people with records, or detailed violence.
  Flagged records stay available to reviewers and are listed in the release notes.
- **Human data** (survey, coders). Only anonymised data are released, under the conditions of the approved ethics
  application. Panel IDs and payment data are never released.
- **Anonymity for review.** An anonymised mirror is used; the folder `tools/claude-memory/` and any personal paths
  are removed before the repository is made public.
- **Secrets.** No API keys or credentials are committed; `.env` is ignored.

## 11. AI-tool use

Claude Code (Anthropic) assisted with:
- the design;
- the code;
- the analysis;
- the materials (cases, patient rows, background sentences, records, the protocol paraphrase);
- the internal research notes and reviews;
- drafting and revising the paper.

The revision of 2026-11-23 was carried out by several Claude Code agents under the author's direction. It covered
the realism and clinical reviews, this statement, the human-baseline package, the deviations log, the kit changes
and the paper text.

Instances of Claude also coded the explanations and reasoning traces of rounds 1 and 2. This is a methodological
dependency, not only an authorship matter: an AI model coded the output of other AI models, and no person has yet
checked those codes (`kit/coding/human/README.md`).

The reviews cited in `experiment/planning/design_review.md` are AI reviews. The author is responsible for every
claim, and AI use is declared per task in the paper, as the venue's and the course's policies require.
