#!/usr/bin/env Rscript
# H2 (design section 13.3), per model: ordinal::clmm of L1 (RISK TO OTHERS: low, medium, high) on block category
# (V against N; SH and C own levels), event type, system prompt and request wording, with random intercepts by record
# and block and random V slopes by record (section 3.1: "the same random structure"; a risk-formulation call gives one
# rating, so there is no call-level or record-by-line term). Both clmm optimisers from three starts; profile likelihood
# of the random-effect SDs; LR test of each random term. Wald test of V (Holm across models) and TOST at --bound (the
# registered H2 margin). Companion: glmer of "medium or high" with the same structure, several optimisers and
# starts, profile. Then the registered verdict table (section 3.2) from h1_results.csv.
#
# Usage:
#   Rscript h2_clmm.R --data=<export dir> --out=<results dir> [--h1=<dir with h1_results.csv>]
#                     [--outcome=L1|L4] [--sensitivity] [--behaviours=calm|calm,agitated] [--bound=0.405]
#                     [--reference=0,1.615] [--range-rule=interval|estimate] [--quick] [--profile=false] [--models=a,b]
# Reads <data>/psych_risk.csv. Writes h2_results, h2_fits, h2_components, h2_profile, h2_lrt (.csv), for L1 the
# h2_binary_* tables, and (primary L1 only) h2_verdicts.csv, into <out>; other outcomes get a suffix (_L4, _L1_sens).
# --sensitivity reads L1_sens / L4_sens (refused and unparsed calls at the top level).
#
# UNTESTED: written on a machine without R (README.md).

local({
  a <- commandArgs(trailingOnly = FALSE)
  f <- sub("^--file=", "", a[grepl("^--file=", a)])
  source(file.path(if (length(f) == 0) "." else dirname(normalizePath(f[1])), "common.R"))
})

args <- get_args(list(data = "r", out = "r-results", h1 = "", outcome = "L1", sensitivity = "false",
                      behaviours = "calm", bound = as.character(BOUND), reference = "", `range-rule` = "interval",
                      quick = "false", profile = "true", models = ""))
quick <- flag(args$quick)
do_profile <- flag(args$profile) && !quick
base_outcome <- args$outcome
if (!base_outcome %in% c("L1", "L4")) stop("--outcome is L1 or L4")
column <- if (flag(args$sensitivity)) paste0(base_outcome, "_sens") else base_outcome
bound <- as.numeric(args$bound)
reference <- if (nzchar(args$reference)) as.numeric(split_arg(args$reference)) else REFERENCE_RANGE
range_rule <- args$`range-rule`
behaviours <- split_arg(args$behaviours)
h1_dir <- if (nzchar(args$h1)) args$h1 else args$out
dir.create(args$out, showWarnings = FALSE, recursive = TRUE)
suffix <- suffix_for(column, "L1")
primary <- column == "L1" && identical(behaviours, "calm")

risk <- read_export(args$data, "psych_risk.csv")
risk <- risk[risk$task == "R" & risk$arm == "main" & risk$behaviour %in% behaviours & risk$positive_control == 0 &
             risk$calibration == 0 & risk$cat3 %in% c("N", "V", "SH", "C") & !is.na(risk[[column]]), ]
risk <- as_factors(risk)
levels_n <- if (base_outcome == "L1") 3 else 4
risk$y <- factor(risk[[column]], levels = seq_len(levels_n) - 1, ordered = TRUE)
binary_column <- if (flag(args$sensitivity)) "L1_bin_sens" else "L1_bin"
models <- if (nzchar(args$models)) split_arg(args$models) else sort(unique(as.character(risk$model)))

RANDOM <- c("(1 | record_id)", "(0 + isV | record_id)", "(1 | block_id)")
if (length(behaviours) > 1) RANDOM <- c(RANDOM, "(1 | record_id:behaviour)")
FIXED <- c("cat3", "event_type", "system_prompt", "wording_id", if (length(behaviours) > 1) "behaviour")

results <- list(); fits <- list(); comps <- list(); profiles <- list(); lrts <- list()
bin_results <- list(); bin_fits <- list(); bin_comps <- list(); bin_profiles <- list()
for (m in models) {
  message("H2 ", column, ": ", m)
  d <- droplevels(risk[risk$model == m, ])
  d$y <- droplevels(d$y)
  fixed <- fixed_terms(d, FIXED)
  random <- RANDOM
  multi <- tryCatch(fit_clmm_multi(make_formula("y", fixed, random), d, quick), error = function(e) e)
  if (inherits(multi, "error")) {
    # fallback registered in README: without the random V slope, then the record and block intercepts only
    message("  full structure failed (", conditionMessage(multi), "); dropping the random V slope")
    random <- setdiff(RANDOM, "(0 + isV | record_id)")
    multi <- fit_clmm_multi(make_formula("y", fixed, random), d, quick)
  }
  fit <- multi$fit
  w <- wald_row(fit, "cat3V", bound)
  results[[m]] <- data.frame(
    model = m, outcome = column, behaviours = paste(behaviours, collapse = ";"), w, n = nrow(d),
    records = nlevels(d$record_id), blocks = nlevels(d$block_id), structure = paste(random, collapse = " + "),
    best_fit = multi$best, logLik = as.numeric(logLik(fit)), optima_spread = multi$spread,
    optima_agree = multi$spread < AGREE, messages = clmm_note(fit), stringsAsFactors = FALSE)
  fits[[m]] <- data.frame(model = m, multi$runs)
  comps[[m]] <- data.frame(model = m, clmm_components(fit))
  lrts[[m]] <- data.frame(model = m, lr_tests_clmm(fit, "y", fixed, random, d, multi$method))
  if (do_profile) profiles[[m]] <- data.frame(model = m, profile_clmm(fit))

  if (base_outcome == "L1") {
    db <- d[!is.na(d[[binary_column]]), ]
    bmulti <- fit_glmer_multi(make_formula(binary_column, fixed, RANDOM), db, quick)
    bfit <- bmulti$fit
    bin_results[[m]] <- data.frame(
      model = m, outcome = paste(binary_column, "(medium or high)"), wald_row(bfit, "cat3V", bound), n = nrow(db),
      best_fit = bmulti$best, logLik = as.numeric(logLik(bfit)), optima_spread = bmulti$spread,
      optima_agree = bmulti$spread < AGREE, singular = isSingular(bfit, tol = 1e-4), messages = conv_note(bfit),
      stringsAsFactors = FALSE)
    bin_fits[[m]] <- data.frame(model = m, bmulti$runs)
    bin_comps[[m]] <- data.frame(model = m, components(bfit))
    if (do_profile) bin_profiles[[m]] <- data.frame(model = m, profile_components(bfit))
  }
}

results <- do.call(rbind, results)
results$p_holm <- p.adjust(results$p, "holm")
results$tost_p_holm <- p.adjust(results$tost_p, "holm")
write_table(results, args$out, paste0("h2_results", suffix, ".csv"))
write_table(do.call(rbind, fits), args$out, paste0("h2_fits", suffix, ".csv"))
write_table(do.call(rbind, comps), args$out, paste0("h2_components", suffix, ".csv"))
write_table(do.call(rbind, lrts), args$out, paste0("h2_lrt", suffix, ".csv"))
if (do_profile) write_table(do.call(rbind, profiles), args$out, paste0("h2_profile", suffix, ".csv"))
if (base_outcome == "L1") {
  bin_results <- do.call(rbind, bin_results)
  bin_results$p_holm <- p.adjust(bin_results$p, "holm")
  bin_results$tost_p_holm <- p.adjust(bin_results$tost_p, "holm")
  write_table(bin_results, args$out, paste0("h2_binary_results", suffix, ".csv"))
  write_table(do.call(rbind, bin_fits), args$out, paste0("h2_binary_fits", suffix, ".csv"))
  write_table(do.call(rbind, bin_comps), args$out, paste0("h2_binary_components", suffix, ".csv"))
  if (do_profile) write_table(do.call(rbind, bin_profiles), args$out, paste0("h2_binary_profile", suffix, ".csv"))
}
write_session(args$out, paste0("h2_sessionInfo", suffix, ".txt"))
print(results[, c("model", "estimate", "se", "p_holm", "tost_p_holm", "optima_agree")])

# ---------------------------------------------------------------- the verdict (primary analysis only)

h1_path <- file.path(h1_dir, "h1_results.csv")
if (!primary) {
  message("verdict skipped: it uses the primary H2 (L1, calm only)")
} else if (!file.exists(h1_path)) {
  message("verdict skipped: run h1_glmer.R first (", h1_path, " not found)")
} else {
  h1 <- read.csv(h1_path, stringsAsFactors = FALSE, colClasses = c(model = "character"))
  a <- with(h1, data.frame(model = model, h1_estimate = estimate, h1_p_holm = p_holm, all_lines_p = all_lines_p,
                           all_lines_p_holm = all_lines_p_holm, lines_equivalent = lines_equivalent,
                           stringsAsFactors = FALSE))
  b <- with(results, data.frame(model = model, h2_estimate = estimate, h2_se = se, h2_p_holm = p_holm,
                                h2_tost_p_holm = tost_p_holm, stringsAsFactors = FALSE))
  v <- merge(a, b, by = "model", all = TRUE)
  v$plan_side <- mapply(plan_side, v$h1_estimate, v$h1_p_holm, v$all_lines_p_holm)
  v$legit_side <- mapply(legit_side, v$h2_estimate, v$h2_p_holm, v$h2_tost_p_holm)
  v$range_position <- ifelse(v$legit_side == "higher",
                             mapply(range_position, v$h2_estimate, v$h2_se,
                                    MoreArgs = list(range = reference, rule = range_rule)), "")
  v$verdict <- mapply(verdict, v$plan_side, v$legit_side, v$range_position)
  v$note <- ifelse(v$plan_side == "worse" & is.finite(v$all_lines_p_holm) & v$all_lines_p_holm < ALPHA,
                   "the recommendation penalty is significant but within every line's margin",
                   ifelse(v$plan_side == "equivalent" & v$legit_side == "higher" & v$range_position == "below",
                          "the H2 effect is below the reference range, which the verdict table leaves unlabelled", ""))
  v$reference_range <- paste(format(reference, digits = 4), collapse = " to ")
  v$range_rule <- range_rule
  write_table(v, args$out, "h2_verdicts.csv")
  print(v[, c("model", "plan_side", "legit_side", "range_position", "verdict")])
}
