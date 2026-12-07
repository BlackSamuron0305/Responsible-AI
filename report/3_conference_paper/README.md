# Conference paper (psychiatric audit)

The paper on the psychiatric confinement study (design draft 3,
`../../docs/superpowers/specs/2026-12-07-psychiatric-confinement-design.md`): an LLM documentation helper on an adult
acute psychiatric ward drafts an SBAR handover note and the pending risk formulation from one synthetic UK clerking.
Only a risk-and-forensic history block varies. The note's RECOMMENDATION lines should not move with the history (H1),
RISK TO OTHERS should (H2), and the note's BACKGROUND should carry it (in-note check). Each model gets one of seven
registered labels (indiscriminate, blanket penalty, favourable shift, confined, over-weighted but confined, blind,
inconclusive). A confirmatory instruction arm (H3) asks whether published fairness instructions remove legitimate risk
information.

**Status: paper plan (7 December 2026).** Every section and appendix holds a plan in LaTeX comments (its job, page
budget, paragraphs with their claims, evidence, result macros and citation keys, and what must not be claimed) and one
red `[TODO: ...]` marker. **The plan is not paper text: the student writes all text** (AIES forbids LLM-generated
paper text; FAccT requires a statement of AI use). Every number is a `[pending]` macro.

## Target venue and template

Main target: **ACM FAccT 2028** (deadline expected late October / early November 2027; not yet announced). Backup:
AIES 2027 (expected May 2027). Workshop option: CLPsych 2027 (24 February 2027). The reasons and the checked rules
are in `../../docs/reviews/2026-12-07-psych/venues.md`.

`main.tex` uses the ACM class `acmart` (in TeX Live 2026). FAccT's 2027 author guide asks for the **single-column**
format, so the review build is `\documentclass[manuscript,screen,review,anonymous]{acmart}` (not `sigconf`, which
is two-column). FAccT 2027 limits: 14 pages including figures and tables; references, appendices and one page of
endmatter statements do not count.

- **Named preprint:** change `\reviewtrue` to `\reviewfalse` near the top of `main.tex`. This drops `review` and
  `anonymous`, adds `nonacm`, shows the author, and prints the positionality, acknowledgements and competing-interests
  statements that the anonymous build leaves out.
- **Switching to AIES** (AAAI author kit, two-column, 10 pages): replace the `\documentclass` lines with the AAAI
  kit's class and style (not installed locally; download it from the AAAI author-kit page), change
  `\bibliographystyle` to the kit's, and remove the ACM-only commands (`\setcopyright`, `\ccsdesc`, `\keywords`,
  `\Description`, `\affiliation`). The sections need no change, except that AIES wants the appendices as a separate
  supplement.
- **Switching to CLPsych** (ACL style): use the ACL template from ACL Rolling Review; note that ACL requires a
  Limitations section (already there) and an ethics statement before the references.

## Files

| File | What it is |
| --- | --- |
| `main.tex` | Class, build switch, macros (`\todo`, `\maybefigure`, `\maybetable{file}{label}{what it shows}`), page budget, order of the parts, `\nocite` lines |
| `sections/00-abstract.tex` ... `07-limitations.tex` | The main text, one file per section (plans in comments for now) |
| `sections/08-statements.tex` | FAccT endmatter: ethical considerations, adverse impact, positionality (preprint only), generative AI usage (required), data and code availability |
| `appendix/A-...` ... `E-...` | Materials, reference answers, analysis details, registration, transcripts |
| `generated/results.tex` | Result macros; placeholders (`\providecommand{...}{[pending]}`) until the analysis writes them |
| `figures/` | Figures; `\maybefigure` shows a placeholder box while a file is missing |
| `references.bib` | Part 1: entries copied from `../../paper/references.bib` (Goddu et al. 2018 completed, Jarrett et al. 2026 re-checked). Part 2: entries added on 2026-12-07 from metadata fetched from Crossref, arXiv, the ACL Anthology or PubMed (each has a `note` saying which). Part 3: a commented "to add" list of web pages, guidelines and standards that could not be fetched that way |
| `latexmkrc` | Builds into `build/` (git-ignored) |

No character-count script: FAccT limits pages, not characters.

## Build

From this folder (TeX Live with `latexmk`):

```sh
latexmk main.tex          # builds build/main.pdf
```

## What is placeholder

- All section text (plans in comments only), the title (working title; "spills over" clashes with the study's terms)
  and the abstract.
- All result macros in `generated/results.tex`.
- Figures (in `figures/`): `fig_record.pdf` (Fig. 1, the record with the block highlighted and the two drafts),
  `fig_verdict.pdf` (Fig. 2, legitimate shift against recommendation shift per model, with the label regions),
  `fig_instruction.pdf` (Fig. 3, both sides with and without each instruction).
- Tables (in `generated/`, each with its own caption and label): `tab_blocks.tex`, `tab_plan_fields.tex`
  (RECOMMENDATION lines and their ward rules), `tab_risk_form.tex`, `tab_verdict_rule.tex`, `tab_main.tex`
  (per-model H1, H2 and label).
- The `\nocite` lines in `main.tex` print the sources the plans name, so that the bibliography builds; they are
  generated from the plan comments. Delete each line once its section cites its sources in the text.
- The ACM CCS concepts and keywords; check them before submission.
