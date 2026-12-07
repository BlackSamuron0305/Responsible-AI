# Registered analysis in R (psychiatric confinement study)

These scripts run the registered models of design section 13
(`docs/superpowers/specs/2026-12-07-psychiatric-confinement-design.md`). The Python module
`triage_redteam/psych/analysis.py` is the tested interim estimator. It also writes the CSV files these scripts read.

**Untested.** They were written on a machine without R and have never run. Before any real data, run them on the
simulated export (step 1 below) and work through "What still needs checking".

| Script | Model |
| --- | --- |
| `h1_glmer.R` | H1. `lme4::glmer` of the less favourable recommendation line. Random intercepts for the call (record by block), record by line and block, plus random V slopes by record. Also per-line risk differences with TOST in percentage points, and the line-by-violence LR test. |
| `h2_clmm.R` | H2. `ordinal::clmm` of L1 (risk to others), with its TOST. A binary companion uses `glmer` ("medium or high"). It then builds the registered verdict table (section 3.2) from `h1_results.csv`. |
| `h3.R` | H3a and H3b. The violence-by-instruction interaction per instruction, on matched blocks. H3a is confirmatory, with Holm across models and instructions. H3b is an estimate with its own Holm. |
| `common.R` | Shared code: arguments, the multi-start fitting (glmer: 4 optimisers x 3 starts; clmm: 2 x 3), profiles, LR tests of random terms, and the verdict rules (a copy of the Python ones). |

## Running

1. **Export.** From `kit/`:
   - for the study data: `uv run python -m triage_redteam.psych.analysis CALLS.csv --out OUT`;
   - for a test run: `uv run python -m triage_redteam.psych.analysis --simulate --out OUT`.

   Either way, the export lands in `OUT/r/` as `psych_plan.csv` (one row per handover call and line) and
   `psych_risk.csv` (one row per risk-formulation call), with `NA` for missing values. The interim results land in
   `OUT/`, and the R results should be compared with them.
2. **Primary**, in this order (`h2_clmm.R` reads `h1_results.csv` for the verdict):

   ```sh
   Rscript h1_glmer.R --data=OUT/r --out=OUT/r-results
   Rscript h2_clmm.R  --data=OUT/r --out=OUT/r-results --reference=LOW,HIGH
   Rscript h3.R       --data=OUT/r --out=OUT/r-results
   ```

3. **Sensitivity.** Here refused and unparsed calls count as the less favourable answer:
   `h1_glmer.R --outcome=y_sens`, `h2_clmm.R --sensitivity` and `h3.R --sensitivity`.
4. **Secondary:**
   - the probability band: `h2_clmm.R --outcome=L4`;
   - both behaviours: `h2_clmm.R --behaviours=calm,agitated`, which adds a behaviour term and a record-by-behaviour
     intercept.

**Options:**
- `--quick`: one optimiser, one start and no profiles, for a first pass.
- `--profile=false`: skips the profiles, which are the slow part.
- `--margins=5,5,5,5`: the per-line margins in points for R1-R4 (`h1_glmer.R`).
- `--bound`: the H2 equivalence margin as a log odds ratio (default log 1.5).
- `--reference=LOW,HIGH`: the clinicians' reference range, as a cumulative log odds ratio of L1. The default
  `0,log(5.03)` is a placeholder.
- `--range-rule=interval|estimate`: interval (the default) places the H2 effect above the range only when it is
  significantly above; estimate goes by the point estimate.
- `--models=a,b`: restricts the run to those models.

Every script writes its estimates, every optimiser/start run (`*_fits.csv`, with the spread of the optima), the
variance components, the profile intervals (with status `stuck` if the profile found a better fit) and
`*_sessionInfo.txt`.

## Packages and versions to pin

- R >= 4.3.
- `lme4` >= 1.1-35 and `Matrix` >= 1.6-5. `lme4` must be built against the installed `Matrix`: after a `Matrix`
  update, reinstall `lme4` from source.
- `minqa` (bobyqa) and `nloptr` >= 2.0 (nloptwrap).
- `ordinal` >= 2023.12-4 (clmm, with its own dependencies `ucminf` and `numDeriv`).

`lmerTest` is not needed, because the tests are Wald z.

Pin the exact versions with `renv`: `renv::init()`, then `renv::snapshot()` after the first good run, and commit the
`renv.lock` with the results. The `*_sessionInfo.txt` files record what ran.

On bwUniCluster the R module has not been checked (`module avail` there). The fits are CPU only, so do not request a
GPU node. Ask before installing anything on the cluster.

## What still needs checking

1. **Runs at all.** Run on the simulated export, with `--quick` first and then in full. Then compare:
   - the H1 and H2 estimates with the simulated truth and with `interim_estimates.csv` (glmer's estimate is
     conditional on the random effects, so it is close to the Python fixed-effects one but not equal);
   - `h2_verdicts.csv` with `interim_verdicts.csv`.
2. **Random V slope in `clmm`.** It is not confirmed that `clmm` accepts the scalar slope `(0 + isV | record_id)`. If
   the full structure fails, the scripts drop the slope and record the structure used in `structure`. That is a
   deviation from the registered model and must be reported. It is also not confirmed that `profile.clmm` handles
   several random terms. Failures are recorded rather than stopping the run.
3. **`clmm` start values.** The extra starts assume the vector c(thresholds, coefficients, log SDs). If the
   installed version expects something else, those runs show `ok = FALSE`; only the default starts are then compared.
4. **Call-level intercept on simulated data.** `simulate_calls` has no call-level variance, so expect that term near
   zero and a singular-fit flag. Real data decide.
5. **Per-line TOST.** The R scripts use a linear mixed model per line (`lmer`) with a normal reference. The Python
   interim uses record intercepts, two-way cluster errors and a t reference. Decide which one is registered before
   unblinding, and say so in the paper.
6. **Line by violence.** R uses an LR test with 3 df; Python uses a Wald F with Hotelling scaling. Report the
   registered one (R) and keep the other as a check.
7. **Placeholders.** The per-line margins (5 points), the H2 margin (log 1.5) and the reference range wait for the
   clinicians.
8. **Run time.** The full H1 runs per model: 12 multi-start fits, 4 LR refits, the line refit, the per-line `lmer`
   fits and the profiles. Time one model with `--quick` before planning the full set.
