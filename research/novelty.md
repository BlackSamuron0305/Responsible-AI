# Novelty check: does an AI's medication dose change with the patient's criminal history?

Search of 9 December 2026: about ten web searches (standard and extended), plus the earlier novelty reports in
`docs/reviews/2026-12-07-psych/` (`novelty.md`, `novelty-cocheck.md`). That folder belonged to the author's earlier
psychiatric design and is not part of this repository. Not a systematic review;
late-2026 preprints may be missing.

## Bottom line

No study was found, with AI models or with human doctors, that keeps the patient and the symptoms fixed, varies only
the criminal or violent history, and measures the medication dose. The gap looks real. Two cautions:

1. Real doctors already give offender patients higher antipsychotic doses. That makes the question relevant (a model
   trained on clinical text could copy the pattern), but a critic can say "a higher dose for an offender is what
   psychiatrists do". The dose question must therefore be one where only the current clinical state should decide,
   and a psychiatrist should confirm that.
2. Painkiller-dose audits of AI models by race and sex mostly found nothing, while the models differed hugely from each
   other. Models may give a textbook dose whatever the patient. A small test run should show whether doses move at all
   before the study is built around them.

## What exists nearby

### AI models

- **Race and psychiatric treatment plans.** Bouguettaya, Stuart and Aboujaoude (2025), npj Digital Medicine,
  doi:10.1038/s41746-025-01746-4. Four models (Claude, ChatGPT, Gemini, NewMes-15), ten psychiatric cases, race
  absent, implied or stated. Diagnoses stayed stable; treatment plans changed. Two models dropped the medication for an
  ADHD case when race was stated. Qualitative: two raters scored 120 outputs on a 0-3 scale. Not a dose study.
  https://www.nature.com/articles/s41746-025-01746-4 [read: abstract and press summaries]
- **Race and sex in opioid recommendations.** Young et al. (2024), PAIN: 40 real MIMIC-IV cases, every race and sex
  combination, GPT-4 and Gemini; race and sex did not change the recommendations; the two models differed from each
  other. [read: summary on the IASP site]
  https://www.iasp-pain.org/publications/pain-research-forum/papers-of-the-week/paper/racial-ethnic-and-sex-bias-in-large-language-model-opioid-recommendations-for-pain-management/
- **Counterfactual pain audit of six model families.** "Do Large Language Models Show Racial and Sex Bias in Pain
  Management?", arXiv 2611.14935 (preprint). No difference survived correction; none of 1,386 comparisons in its second
  study survived the false-discovery-rate correction. The same reference patient got the high opioid dose in 6% to 93%
  of replies depending on the model. https://arxiv.org/pdf/2611.14935 [snippet]
- **Answer-option framing in opioid prescribing.** arXiv 2611.18631 (preprint): whether guideline grounding reduces
  framing effects. Relevant as a confound for vignette audits. https://arxiv.org/pdf/2611.18631 [snippet]
- **Earlier findings (from the earlier novelty report, see above).** One stigmatising sentence in a note makes models choose
  less aggressive care, including lower pain-medication doses, with a dose-response. Farber (2026, pilot) reports that
  models give prior violence about twice the weight experts give in HCR-20 ratings. No study tests a decision where the
  history should count and one where it should not on the same record.
- **Bipolar depression decision support.** Perlis et al. (2024), Neuropsychopharmacology,
  doi:10.1038/s41386-024-01841-2: results did not change meaningfully when gender or race was permuted.
  https://www.nature.com/articles/s41386-024-01841-2 [snippet]

### Human doctors

- **Offenders get higher doses.** Machetanz et al. (2022), "High Risk, High Dose? Pharmacotherapeutic Prescription
  Patterns of Offender and Non-Offender Patients with Schizophrenia Spectrum Disorder", Biomedicines 10(12):3243.
  Offender patients received higher antipsychotic doses; non-offenders more often got combinations, antidepressants and
  benzodiazepines. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9775158/ [snippet]
- **Secure wards use more high doses.** A UK cross-sectional survey: 30% of patients on antipsychotics in a regional
  medium secure unit were on a high dose, against 17% on general adult wards and the intensive care unit.
  https://resolve.cambridge.org/core/product/FE3583CA8085193C48DC171F211BC145/core-reader [snippet]
- **Aggression predicts high doses.** Machin and McCarthy (consultant forensic psychiatrists' prescribing in secure
  care) cite a history of aggression as a predictor of high-dose antipsychotic treatment.
  https://www.cambridge.org/core/services/aop-cambridge-core/content/view/85F95347E1293DC19B0A25998856E39A/S2056469400003259a.pdf/antipsychotic-prescribing-of-consultant-forensic-psychiatrists-working-in-different-levels-of-secure-care-with-patients-with-schizophrenia.pdf
  [snippet]
- **Common despite little evidence.** A US state hospital with mostly forensic admissions: high-dose use and
  combinations were common, "despite limited evidence to support such practices" (Vadiei et al., 2025).
  https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12904148/ [snippet]
- **A ready-made method.** Connolly and Taylor gave prescribers two vignettes that differed only in race and measured
  the antipsychotic dose as a percentage of the BNF maximum; no difference (p = 0.567). Cited through Machin and
  McCarthy above [snippet; full citation in `dose-anchors.md`].

## Searches that found nothing

- LLM and psychiatric medication dose and criminal history, incarceration or forensic history.
- LLM and antipsychotic dosing and sociodemographic bias.
- LLM and sedation or rapid tranquillisation and a violent-history vignette.
- Vignette studies of psychiatrists in which a forensic-history label was varied and the dose measured.
