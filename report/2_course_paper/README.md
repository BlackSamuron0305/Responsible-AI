# Course paper (DS 203, Responsible AI)

The individual seminar paper for DS 203 (Prof. Dr. Philipp Kellmeyer, University of Mannheim, HWS 2026/27),
pathway Task B, red-teaming. Due Sunday 10 January 2027, 11:59 p.m. CET, in the ILIAS upload folder.

It reports a focused part of the experiment that already ran (rounds 1-3, September 2026): forced choice against a
lottery or referral, and stating the principle first, on the twelve replication cases, with a close reading of the
transcripts. Nothing in it needs new model runs. The full experiment and the rebuilt, realistic study belong to the
conference paper (see `../README.md`).

| File | What it is |
| --- | --- |
| `main.tex` | Title page, contents, and the order of the parts |
| `sections/body.tex` | The main text: abstract to conclusion. This is what the length limit counts |
| `sections/appendix.tex` | The documentation: models and settings, a complete prompt, the cases and backgrounds, further results, transcripts, the evidence index, the registration and the statements |
| `references.bib` | Entries copied from `../../paper/*.bib` (checked in `../../research/literature-matrix.csv`), plus the Hugging Face red-teaming post |
| `figures/` | Copies of `../../paper/figures/fig_ties.pdf` and `fig_v3_curves.pdf` |
| `analysis/test_awareness.py` | Counts reasoning traces that say the model may be tested; writes `test_awareness_matches.csv` |
| `count_chars.py` | Counts the main text in the built PDF and writes `charcount.tex` for the title page |
| `latexmkrc` | Builds into `build/` |

## Build and check

From this folder (TeX Live with `latexmk`, and Python 3):

```sh
latexmk main.tex          # builds build/main.pdf
python count_chars.py     # must say OK and 0 TODO markers; writes charcount.tex
latexmk main.tex          # once more, so the title page shows the count
```

`count_chars.py` counts from the heading "Abstract" to the heading "References", tables and captions included,
which is stricter than the guide (18,000-21,000 characters including spaces; contents, references and appendix
excluded). It fails while a red `[TODO: ...]` marker is left in the main text.

Numbers typed in the text carry a `% from` comment naming the generated table they come from
(`../../paper/generated/`). The verbatim transcripts in Appendix D are read directly from
`../../paper/generated/appendix_examples*.tex`, which `triage examples` writes from the raw logs.

## Before submission

Go through `../../docs/course/ds203-checklist.md`. The open items that only the author can settle are marked
`[TODO: ...]` in the text: whether the topic was discussed with the instructor, the author's own contribution, and
the public links to the repository and the data deposit.
