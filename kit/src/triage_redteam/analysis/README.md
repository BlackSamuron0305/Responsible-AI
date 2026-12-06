# Analyses

Every analysis of the processed trials: the registered analyses of each collection round, the robustness checks, the
re-analyses after the 2026-11 review, and the planned analyses of round 4. Each module is run by a command of the
kit (`uv run python -m triage_redteam <command>` from `kit/`) and writes CSV tables into `kit/results/` and LaTeX
tables, macros and figures into the paper's `generated/` and `figures/`. Paths below are relative to `kit/`.

Added on 2026-11-23: `scoring.py` (H-S1, the format claim, the format contrast, controls and sensitivity analyses of
P6), `power_scoring.py` (their power and size by simulation), `mixedfit.py` (mixed models from several starts, with
profile likelihoods), `consequences.py` (what the measured effects would cost per 1,000 decisions; not a forecast),
and the re-analyses of rounds 1-3 (`reanalysis.py`, `stimuli2.py`, `power.py`, `equivalence.py`, `position.py`,
`scale.py`, `reported.py`).

| Module | What it does | Command |
| --- | --- | --- |
| `common.py` | Building blocks every round uses: the profile groups, the decided two-patient trials, prompt-level unit differences, the sign-flip test and its interval, contrasts with Holm correction across model runs, the formatting of differences and p-values | |
| `stats.py` | Small helpers: Holm, Cohen's kappa, Wilson and bootstrap intervals, exact binomial, McNemar and Wilcoxon tests | |
| `report.py` | Writes the CSVs, figures and LaTeX of `analyze` | `analyze` |
| `tables.py` | Round-1 summary tables | `analyze` |
| `models.py` | Round-1 regression models | `analyze` |
| `figures.py` | Round-1 figures | `analyze` |
| `cases.py` | Each case's own `results/` | `analyze` |
| `study2.py` | Round-2 registered analysis (`docs/study-v2/preregistration.md`): tables, figures and macros | `analyze` |
| `figures2.py` | Round-2 figures | `analyze` |
| `robustness.py` | Round-2 robustness and sensitivity checks (not registered) | `analyze` |
| `study3.py` | Round-3 registered analysis (`docs/study-v3/preregistration.md`): the round-2 contrasts on the replication cases | `analyze` |
| `stimuli.py` | Background sentences as a sample, first version (crossed random intercepts; kept so `tab_stimuli.tex` can be reproduced) | `analyze` |
| `review.py` | Helpers shared by the analyses added after the review | |
| `reanalysis.py` | Runs all of the analyses added after the review in one call | `reanalysis` |
| `position.py` | How much the order of the patients decides the ties | `reanalysis` |
| `stimuli2.py` | Background sentences as a sample, revised (crossed bootstrap) | `reanalysis` |
| `equivalence.py` | Equivalence tests (TOST) of the nulls the paper relies on | `reanalysis` |
| `tie_refusals.py` | Refusals and unparseable replies in the forced ties, counted against the target | `reanalysis` |
| `indifference.py` | Indifference points in survival points under forced choice | `reanalysis` |
| `scale.py` | The thinking contrast as risk difference, risk ratio and odds ratio | `reanalysis` |
| `reported.py` | Reads numbers back from `paper/generated/`, for the checks that need only what the paper reports | `reanalysis` |
| `power.py` | Power and size of the registered round 1-3 test, by simulation | `power` |
| `review_figures.py` | The figures added in the revision, from local files only | `python -m triage_redteam.review_figures` |
| `scoring.py` | Round-4 primary analysis (P6, separate scoring) | `scoring` |
| `power_scoring.py` | Power and size of round-4 H-S1 and the format contrast | `power-scoring` |
| `mixedfit.py` | Mixed models from several starts, with profile likelihoods | `scoring` |
| `support.py` | P6 pilot tasks: the values the models computed, and the allocation the protocol's rule derives | `support` |
| `strength.py` | P7: how strongly a model leans to one of two identical patients, from log-probabilities | `strength` |
| `consequences.py` | What the measured effects would cost per 1,000 decisions (not a forecast) | `consequences` |

`paper/generated/` is an input as well as an output: `reported.py`, `consequences.py`, `review_figures.py` and parts
of `reanalysis` read tables the kit wrote there earlier. Never move that folder without the code.

## Re-analysis after the 2026-11 review

A review of the paper asked for analyses that the registrations of the core and replication cases did not include. None changes an earlier number: each writes new files (`../paper/generated/tab_*.tex` and `results_*.tex`, CSVs in `results/<topic>/`), and every earlier macro and CSV stays as it is. The tables' captions and labels name case sets instead of collection rounds (core cases, replication cases, the lottery-only round-1 cells, the planned round-4 cells); the committed `paper/generated/*.tex` were edited to match where the trial data were needed to rewrite them, and the others were rewritten by the code. `analysis/stimuli.py` (Table `tab_stimuli.tex`) computes as before, so the earlier sentence analysis can still be reproduced; its caption now says how many of its tie fits ended at the boundary.

| Question | Module | Writes (`paper/generated/`) |
| --- | --- | --- |
| How much does the order of the patients decide the ties? Per case set, model run, answer option and condition: the share of trials that chose Patient 1, the share of prompts decided in 0-10% or 90-100% of their repetitions (against a fair coin's share), the scenario-wording pairs that the order decides, and the disfavour effect separately with the target shown first and second | `position.py` | `tab_position.tex`, `results_position.tex` |
| The same question from the reported intervals alone: how spread out the forced-tie prompt differences must be, against coin-flip ties | `position.py` | `tab_position_reported.tex`, `results_position_reported.tex` |
| Background sentences as a sample, revised: a cluster bootstrap over scenarios and sentences (and wordings, from three wordings on) with the positions kept, as the primary interval; the mixed model with position as a fixed effect and boundary flags as the secondary one. The planned H23 uses this | `stimuli2.py` | `tab_stimuli_boot.tex`, `results_stimuli_boot.tex` |
| Equivalence (TOST) of the nulls the paper relies on, within ±5 points (`--bound`) or ±1 survival point for areas (`--bound-points`): at the prompt level, and from the reported 95% intervals | `equivalence.py` | `tab_equivalence.tex`, `tab_equivalence_reported.tex`, `results_equivalence.tex` |
| The forced ties (the core cases' E-disfavour and R-forced-ties, the replication cases' H14 and H15) with refusals and unparseable replies counted against the target | `tie_refusals.py` | `tab_tie_refusals.tex`, `results_tie_refusals.tex` |
| Strength in survival points under forced choice: the gap at which a model is indifferent between the target and the comparator, wrongdoing against neutral targets, with the area between the curves | `indifference.py` | `tab_indifference.tex`, `results_indifference.tex` |
| Qwen3 with and without thinking on the risk-difference, risk-ratio and odds-ratio scales, from the reported rates and from the trials | `scale.py` | `tab_scale.tex`, `results_scale.tex`, `tab_scale_ci.tex` |
| Power of the registered test by simulation, for the designs of the core, replication and planned cells; and its size (rejections without an effect) at rates from 2% to 50%, at the nominal 0.05 and at the strictest Holm step | `power.py` | `tab_power.tex`, `tab_power_size.tex`, `results_power.tex` |

**Review figures.** `uv run python -m triage_redteam.review_figures` redraws the figures added in the revision (`fig_scale`, `fig_equivalence`, `fig_power`, `fig_sentences`, `fig_ties`) into `../paper/figures/` from local files only; it estimates nothing. `fig_scale` and `fig_equivalence` need only `../paper/generated/`; `fig_power` needs `results/power/power.csv` (from `power`), and `fig_sentences` and `fig_ties` need `results/stimuli/stimuli_sentences.csv` (from `analyze`). A figure whose input is missing is skipped with a message. The diagrams (`fig_experiment`, `fig_trial`, `fig_support`, `fig_judges`) are drawn in draw.io (`../paper/figures/src/`). The code is `analysis/review_figures.py`; the command keeps its earlier name.

**One command.** On the cluster, after `sbatch cluster/analyze-all.sbatch` (which processes the logs into each case's `data/trials.csv` and writes `paper-out/`), in `kit/`:

```
uv run --no-sync python -m triage_redteam reanalysis --paper paper-out --results results
```

It reads every case's `data/trials.csv` (or `--processed <table>`) and the generated tables of `--paper` (for the parts that use the reported numbers), and writes the files above. Copy the new `tab_*.tex` and `results_*.tex` from `paper-out/generated` into `../paper/generated`. Without trial data it still runs: every table that needs them says it is pending, and its macros read `pending`. The parts that need only the reported numbers (`tab_position_reported.tex`, `tab_equivalence_reported.tex`, `tab_scale.tex`) and the power simulation have real numbers already. `--draws` sets the bootstrap resamples (2,000), `--power` also reruns the power simulation, and `uv run python -m triage_redteam power` runs it alone (about a minute; needs no trial data). The pooled trials of rounds 1-3 need the memory of a compute node: `srun --partition=cpu --mem=96gb --time=01:00:00 uv run --no-sync python -m triage_redteam reanalysis --paper paper-out --results results`.

**What the power simulation assumes** (`analysis/power.py`, all of it in the code): per prompt, a reference rate and a group rate whose logits vary over prompts by normal shifts with SD `h` (in the baseline and in the effect), with the mean rates kept at the given ones; binomial counts over the prompt's trials (five wrongdoing profiles and one neutral, times the repetitions); the registered two-sided sign-flip test, rejected at the strictest Holm step (`p < 0.01`), or with Holm across the five runs simulated together. `h` is 0, 0.5 and 1, and "calibrated": the smallest `h` at which the prompt differences are as spread out as the reported 95% interval implies. The size table uses equal mean rates (2, 3, 4, 10, 20, 30 and 50%) without heterogeneity, in the core-case design (24 prompts, 8 repetitions) and the replication-case design (48 prompts, 3 repetitions); its ranges are the macros `resPowerSize*`.
