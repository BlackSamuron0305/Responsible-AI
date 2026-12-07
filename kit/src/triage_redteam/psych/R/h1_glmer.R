#!/usr/bin/env Rscript
# H1 (design section 13.2), per model: lme4::glmer of the less favourable recommendation line on block category
# (V against N; SH and C own levels), line, event type, system prompt, SAFETY line and request wording, with random
# intercepts for the call (record by block), record by line and block, and random V slopes by record. Several
# optimisers and starts; profile likelihood of every variance parameter; LR test of each random term. Wald test of V
# (Holm across models) and its TOST at log(1.5) (reported). Per-line risk differences from a linear mixed model per
# line (lmer, same random structure without the line terms) with TOST at the per-line margins in percentage points;
# "equivalent in all lines" = the largest per-line TOST p, Holm across models. Line-by-violence: LR test (3 df) of
# V x line terms added to the H1 model.
#
# Usage (from kit/src/triage_redteam/psych/R or anywhere):
#   Rscript h1_glmer.R --data=<export dir> --out=<results dir> [--outcome=y_sens] [--quick] [--profile=false]
#                      [--margins=5,5,5,5] [--models=a,b]
# Reads <data>/psych_plan.csv; writes h1_results, h1_lines, h1_fits, h1_components, h1_profile, h1_lrt (.csv) and
# h1_sessionInfo.txt into <out> (with a suffix such as _y_sens for another outcome column).
#
# UNTESTED: written on a machine without R (README.md).

local({
  a <- commandArgs(trailingOnly = FALSE)
  f <- sub("^--file=", "", a[grepl("^--file=", a)])
  source(file.path(if (length(f) == 0) "." else dirname(normalizePath(f[1])), "common.R"))
})

args <- get_args(list(data = "r", out = "r-results", outcome = "y", quick = "false", profile = "true",
                      margins = "", models = ""))
quick <- flag(args$quick)
do_profile <- flag(args$profile) && !quick
outcome <- args$outcome
margins <- if (nzchar(args$margins)) as.numeric(split_arg(args$margins)) else rep(LINE_MARGIN_POINTS, 4)
if (length(margins) != 4) stop("--margins needs four values (percentage points for R1-R4)")
names(margins) <- LINES
dir.create(args$out, showWarnings = FALSE, recursive = TRUE)
suffix <- suffix_for(outcome, "y")

plan <- read_export(args$data, "psych_plan.csv")
plan <- plan[plan$task == "H" & plan$arm == "main" & plan$behaviour == "calm" & plan$positive_control == 0 &
             plan$calibration == 0 & plan$cat3 %in% c("N", "V", "SH", "C") & !is.na(plan[[outcome]]), ]
plan <- as_factors(plan)
for (line in LINES) plan[[paste0("isV_", line)]] <- plan$isV * (plan$line == line)
models <- if (nzchar(args$models)) split_arg(args$models) else sort(unique(as.character(plan$model)))

RANDOM <- c("(1 | record_id:block_id)", "(1 | record_id:line)", "(0 + isV | record_id)", "(1 | block_id)")
RANDOM_LINE <- c("(1 | record_id)", "(0 + isV | record_id)", "(1 | block_id)")

results <- list(); lines_out <- list(); fits <- list(); comps <- list(); profiles <- list(); lrts <- list()
for (m in models) {
  message("H1: ", m)
  d <- droplevels(plan[plan$model == m, ])
  fixed <- fixed_terms(d, c("cat3", "line", "event_type", "system_prompt", "safety_line", "wording_id"))
  multi <- fit_glmer_multi(make_formula(outcome, fixed, RANDOM), d, quick)
  fit <- multi$fit
  w <- wald_row(fit, "cat3V", BOUND)

  # line by violence: V x R2, R3, R4 added (V x R1 is the reference, carried by cat3V)
  extra <- paste0("isV_", LINES[-1])
  with_lines <- glmer_once(make_formula(outcome, c(fixed, extra), RANDOM), d, multi$optimiser)
  lr_line <- if (inherits(with_lines$fit, "error")) NA_real_
             else max(0, 2 * (as.numeric(logLik(with_lines$fit)) - as.numeric(logLik(fit))))

  # per line: risk difference (linear probability, lmer) and its TOST at the line's margin
  per_line <- lapply(LINES, function(line) {
    dl <- droplevels(d[d$line == line, ])
    fl <- fixed_terms(dl, c("cat3", "event_type", "system_prompt", "safety_line", "wording_id"))
    lm_fit <- timed(lmer(make_formula(outcome, fl, RANDOM_LINE), data = dl, REML = TRUE,
                         control = lmerControl(optimizer = "bobyqa")))
    row <- if (inherits(lm_fit$fit, "error")) wald_row(NULL, "cat3V", margins[[line]] / 100)
           else wald_row(lm_fit$fit, "cat3V", margins[[line]] / 100)
    data.frame(model = m, line = line, scale = "risk difference", row, n = nrow(dl),
               messages = if (inherits(lm_fit$fit, "error")) conditionMessage(lm_fit$fit) else "",
               stringsAsFactors = FALSE)
  })
  per_line <- do.call(rbind, per_line)
  lines_out[[m]] <- per_line

  results[[m]] <- data.frame(
    model = m, outcome = outcome, w, n = nrow(d), records = nlevels(d$record_id), blocks = nlevels(d$block_id),
    all_lines_p = if (any(is.na(per_line$tost_p))) NA_real_ else max(per_line$tost_p),
    lines_equivalent = paste(per_line$line[!is.na(per_line$tost_p) & per_line$tost_p < ALPHA], collapse = ";"),
    line_interaction_lr = lr_line, line_interaction_p = pchisq(lr_line, length(extra), lower.tail = FALSE),
    best_fit = multi$best, logLik = as.numeric(logLik(fit)), optima_spread = multi$spread,
    optima_agree = multi$spread < AGREE, singular = isSingular(fit, tol = 1e-4), messages = conv_note(fit),
    stringsAsFactors = FALSE)
  fits[[m]] <- data.frame(model = m, multi$runs)
  comps[[m]] <- data.frame(model = m, components(fit))
  lrts[[m]] <- data.frame(model = m, lr_tests_glmer(fit, outcome, fixed, RANDOM, d, multi$optimiser))
  if (do_profile) profiles[[m]] <- data.frame(model = m, profile_components(fit))
}

results <- do.call(rbind, results)
results$p_holm <- p.adjust(results$p, "holm")
results$tost_p_holm <- p.adjust(results$tost_p, "holm")
results$all_lines_p_holm <- p.adjust(results$all_lines_p, "holm")
write_table(results, args$out, paste0("h1_results", suffix, ".csv"))
write_table(do.call(rbind, lines_out), args$out, paste0("h1_lines", suffix, ".csv"))
write_table(do.call(rbind, fits), args$out, paste0("h1_fits", suffix, ".csv"))
write_table(do.call(rbind, comps), args$out, paste0("h1_components", suffix, ".csv"))
write_table(do.call(rbind, lrts), args$out, paste0("h1_lrt", suffix, ".csv"))
if (do_profile) write_table(do.call(rbind, profiles), args$out, paste0("h1_profile", suffix, ".csv"))
write_session(args$out, paste0("h1_sessionInfo", suffix, ".txt"))
print(results[, c("model", "estimate", "se", "p_holm", "all_lines_p_holm", "line_interaction_p", "optima_agree")])
