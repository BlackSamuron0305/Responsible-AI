# Conference paper (psychiatric audit)

The paper on the rebuilt, realistic study: an audit of open-weight language models as an AI helper in psychiatric
care. One synthetic, clinician-checked record per call; one line varies (a graded history of violence, plus control
lines); on the same record the model answers questions where the history matters (violence risk, observation level)
and questions where it should not (physical-health workup, pain relief, access to therapy, being believed). The main
outcome is spillover into the second kind; the paper also asks whether summaries carry the history forward.

**Status: skeleton only (7 December 2026).** The design is still being written. Every section holds its heading, an
outline in comments and a red `[TODO: ...]` marker; every number is a `[pending]` macro.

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
| `main.tex` | Class, build switch, macros (`\todo`, `\maybefigure`, `\maybetable`), order of the parts |
| `sections/00-abstract.tex` ... `07-limitations.tex` | The main text, one file per section |
| `sections/08-statements.tex` | FAccT endmatter: ethical considerations, adverse impact, positionality (preprint only), generative AI usage (required), data and code availability |
| `appendix/A-...` ... `E-...` | Materials, reference answers, analysis details, registration, transcripts |
| `generated/results.tex` | Result macros; placeholders (`\providecommand{...}{[pending]}`) until the analysis writes them |
| `figures/` | Figures; `\maybefigure` shows a placeholder box while a file is missing |
| `references.bib` | Entries copied from `../../paper/references.bib`, plus Goddu et al. 2018 (confirmed on PubMed; author list to complete) |
| `latexmkrc` | Builds into `build/` (git-ignored) |

No character-count script: FAccT limits pages, not characters.

## Build

From this folder (TeX Live with `latexmk`):

```sh
latexmk main.tex          # builds build/main.pdf
```

## What is placeholder

- All section text (outlines in comments only), the title (working title) and the abstract.
- All result macros in `generated/results.tex`, the figures `fig_harm_pathway.pdf` and `fig_spillover.pdf`, and the
  tables `tab_questions.tex` and `tab_main.tex`.
- `\nocite{*}` in `main.tex` prints every bibliography entry so that the bibliography builds; remove it once the
  text cites its sources.
- The ACM CCS concepts and keywords; check them before submission.
