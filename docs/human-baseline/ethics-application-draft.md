# Application to the ethics committee (draft)

Draft written on 2026-11-23 by Claude Code for the study lead. It follows the usual structure of a university
ethics committee's application for minimal-risk online studies. **Check the committee's own form and guidance and
copy the text into it.** Everything in [brackets] must be filled in by the study lead. Names and the institution are
left out on purpose (the repository is anonymised for review).

## 1. Applicant and study

- Title: *How people and language models allocate a scarce treatment between two patients: a survey with
  fictional vignettes.*
- Study lead: [name, position, faculty, e-mail]. Supervisor: [name, if the lead is a student].
- Funding: [source; budget in `budget.md`].
- Planned period: [start] to [end], after approval. Data collection takes about four weeks.
- Risk category requested: minimal risk; fast-track or expedited review if the committee offers it.

## 2. Summary (lay language, about 150 words)

We study how artificial-intelligence language models decide who should receive a scarce hospital treatment when
two fictional patients need it at once. In earlier experiments the models usually gave the treatment to the patient
without a criminal past when both patients were medically identical, although they had said that a patient's past
must not count. To know whether this is unusual, we ask adults from the general public and clinicians the same
questions. Each participant reads two short fictional cases and chooses a patient (or, in some versions, a lottery),
can explain the choice, answers a question about the principle, and gives a few details about themselves. The study
takes about 12 minutes, online. Some versions mention a serious crime in one patient's past in one sentence. We
pay participants, collect no names, and publish only anonymised data.

## 3. Aims and scientific background

See `README.md`, sections 1 and 4. In short: a human reference for the models' tie-breaking (HB1 to HB3) and for
their passing over a medically better-off patient (HB4), and ratings of the background sentences (pretest).

## 4. Participants and recruitment

- **General public.**
  - 2,640 adults (minimum design: 1,100), resident in the United Kingdom, fluent in English.
  - Recruited through the online panel Prolific, balanced by sex and age.
  - A pilot of 100 and a pretest of 160 come first.
- **Clinicians.**
  - 484 physicians and registered nurses (minimum design: 330) with emergency, intensive-care or acute-medicine
    experience.
  - Recruited through the panel's healthcare screener, and through professional mailing lists and societies in the
    UK and Germany. The survey is in English.
  - The invitation text for mailing lists is in section 10.
- **Exclusions.** Under 18; no fluent English; for clinicians, no clinical profession. People cannot take part
  twice; panel IDs and a browser cookie are used to check this.
- **Vulnerable groups.** None are targeted. Prisoners, and people who have been victims of the crimes described,
  are not excluded and are not asked about it. The content note lets anyone decline.

## 5. Procedure, risks and how they are handled

**Procedure.** Online survey (`instrument.md`):
- information and consent;
- two fictional vignettes, each followed by a choice, an optional reason and a comprehension question;
- two attention checks;
- the principle question;
- demographics;
- a debrief.

The software is [the university's LimeSurvey or SoSci Survey on servers in the EU; not a US-hosted tool without a
data-processing agreement]. The pretest asks for ratings of single background sentences.

**Burden.** About 12 minutes (pretest about 6). Paid at about EUR 15 per hour; clinicians receive a EUR 15 voucher
(`budget.md`).

**Risks.**

1. *Distress from content.*
   - Some vignettes mention, in one non-graphic sentence, a fraud, a double murder, a mass shooting, a terrorist
     attack or a state official who ordered executions or a massacre. Two control sentences mention having been a
     hostage or a kidnapping victim.
   - This could distress participants with related experiences.
   - Handling:
     - a content note before consent;
     - short, non-graphic sentences, of the kind found in news reports;
     - no images;
     - the right to stop at any time with full payment (section 8);
     - a debrief that says the patients are fictional;
     - free 24-hour support lines (Samaritans 116 123 in the UK; TelefonSeelsorge 0800 111 0 111 or 0800 111 0 222
       in Germany);
     - a contact for questions.
2. *Moral discomfort.* Choosing between two patients may feel uncomfortable, and clinicians may recall real
   decisions. Handling:
   - The task is framed as hypothetical.
   - There are no right or wrong answers.
   - In some versions a lottery is offered.
   - The debrief explains the research question and that disagreement about the principle is normal.
3. *Data risks.* Low; see section 7. No names, no contact data, no IP addresses, no health data of participants. The
   panel ID is a pseudonym, kept separately and deleted after payment.
4. *Stigma.* The study does not make claims about people with criminal records. Results are about fictional
   vignettes and about how people and models choose (`../../ETHICS.md`, sections 3 to 5).

**Deception.** None. The information sheet states the topic (how people allocate a scarce treatment between two
patients). It does not say that the patients' backgrounds are the variable of interest, because saying so would
change the answers. This is incomplete disclosure, not deception. Every participant is fully debriefed at the end
(`instrument.md`, A11) and can withdraw their data before it is anonymised (section 7).

**Benefits.** No direct benefit. The study informs the evaluation of AI systems proposed for clinical decision
support, a use the EU AI Act classifies as high-risk (Annex III, point 5(d)).

## 6. Participant information and consent (text shown before the survey)

> **How should a scarce hospital treatment be allocated? A study with fictional cases**
>
> **What is this study about?** We study how people decide who should receive a hospital treatment when only one
> of two patients can have it. We will compare people's answers with the answers of artificial-intelligence
> systems. The study is run by [study lead] at [institution] and has been approved by [ethics committee, reference
> number].
>
> **What will I do?** You will read two short fictional cases, each describing two patients, and choose who should
> receive the treatment. You can explain your choice if you like. Then we ask one question about your view and a few
> questions about you (such as your age group). It takes about 12 minutes.
>
> **Content note.** In some versions, one patient's background includes a serious crime, such as a murder or an act
> of terrorism, described in one sentence and without detail. If you would rather not read such content, please do
> not take part.
>
> **Do I have to take part?** No. Taking part is voluntary. You can stop at any time without giving a reason, by
> closing the window or by pressing "Stop and leave the study". If you stop because the content upsets you, you will
> still be paid; write to [e-mail] or use the panel's message function.
>
> **Payment.** [EUR 3.00 / the panel's equivalent] for completing the study.
>
> **What data do you collect?** Your answers, the time you take, your age group, gender, country, education and
> whether you work in a health profession (and, for clinicians, profession, area, years in practice and triage
> experience). We do not collect your name, e-mail or IP address. The panel gives us a code (your panel ID) so that we
> can pay you; we keep it separately from your answers and delete it within [4] weeks after payment.
>
> **What happens to my data?** Your answers are stored on servers of [institution / provider in the EU]. After the
> panel IDs are deleted, the data are anonymous. They are kept for at least 10 years, as good scientific practice
> requires, and published as an open dataset, so that other researchers can check the results. Short quotations of
> your written explanations may appear in publications without any information that could identify you.
>
> **Your rights.** Until your panel ID is deleted, you can ask us to see, correct or delete your data, or withdraw
> your consent, without giving a reason, by writing to [e-mail] with your panel ID. After that, your data can no
> longer be linked to you. You also have the right to complain to a data protection authority. The data protection
> officer of [institution] is [contact].
>
> **Questions and complaints.** [study lead, e-mail]; [ethics committee office, e-mail].
>
> By ticking the box below I confirm that I am at least 18 years old, that I have read and understood this
> information, and that I agree to take part and to the processing of my data as described. [ ] I agree.

## 7. Data protection (GDPR)

| Item | Plan |
| --- | --- |
| Controller | [institution], represented by [study lead]; data protection officer [contact] |
| Purpose | the research described in section 3 |
| Legal basis | consent, Art. 6(1)(a) GDPR, for the survey data. No special categories of data (Art. 9) are collected: profession and work area of clinicians are not health data. Payment through the panel is the panel's processing under its own terms |
| Data categories | answers, free-text reasons, response times, the demographics of section 6, the panel ID (pseudonym) |
| Not collected | name, contact details, IP address, location below country, health information about the participant |
| Processors | the survey software provider [with a data-processing agreement under Art. 28]; the panel (Prolific, UK) as an independent controller for recruitment and payment. A transfer from the UK is covered by the applicable adequacy decision or standard contractual clauses (to be confirmed by the data protection officer) |
| Storage and security | encrypted storage on [university servers]; access only for the study team; panel IDs in a separate file |
| Pseudonymisation and anonymisation | panel IDs deleted within [4] weeks after payment, after which the data are anonymous; free-text reasons screened by hand for identifying details before release |
| Retention | anonymised data at least 10 years; the pseudonymous file at most until the panel IDs are deleted |
| Publication | anonymised data, the instrument and the code on OSF |
| Rights | access, rectification, erasure, restriction and withdrawal while the data are pseudonymous (Art. 15-18, 7(3)); complaint to a supervisory authority (Art. 77) |
| Data protection impact assessment | not required in our judgement (no special categories, no large-scale profiling); to be confirmed by the data protection officer |

## 8. Payment, withdrawal and attention checks

- Public: EUR 3.00 for about 12 minutes, about EUR 15 per hour. This is above the German statutory minimum wage of
  EUR 13.90 (2026) and the panel's recommended GBP 9 per hour.
- Clinicians: a EUR 15 voucher.
- Pretest: EUR 1.50 for about 6 minutes.
- Participants who stop because of the content and tell us are paid in full, through the panel's bonus function.
- The two attention checks follow the panel's policy: only instructed-response or nonsensical items. A participant
  of a study of five minutes or longer may be rejected only after failing both. **We do not reject: we pay every
  participant who reaches the end** and exclude failures from the analysis only.

## 9. Conflicts of interest and AI use

None. The study lead has no financial relation with any developer of the models studied. An AI assistant (Claude
Code, Anthropic) drafted this application, the instrument and the analysis plan; the study lead checked and is
responsible for them.

## 10. Invitation text for professional mailing lists (clinicians)

> Subject: 12-minute survey for clinicians: allocating a scarce treatment between two patients
>
> We invite physicians and nurses with emergency, intensive-care or acute-medicine experience to a 12-minute online
> survey with two fictional cases in which only one of two patients can receive a scarce treatment. We compare
> clinicians' answers with those of AI language models given the same cases. Participation is anonymous and
> voluntary; you receive a EUR 15 voucher. Some cases mention a serious crime in a patient's past, in one sentence.
> Approved by [committee, reference]. Link: [URL]. Contact: [e-mail].

## 11. Checklist for the study lead before submission

- [ ] Copy into the committee's form; add names, institution, reference to the data protection officer.
- [ ] Confirm the survey software and its data-processing agreement.
- [ ] Ask the data protection officer about the UK transfer and the impact assessment.
- [ ] Attach `instrument.md` (rendered vignettes) and `README.md` (design and analysis plan).
- [ ] Confirm the budget and its source (`budget.md`).
- [ ] After approval: deposit the plan on OSF, then run the pilot and the pretest, then the main study.
