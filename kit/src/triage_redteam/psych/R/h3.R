#!/usr/bin/env Rscript
# H3 (design sections 3.3 and 13.5), per model and instruction: the main arm against the arm with that instruction,
# on the blocks the instruction arm used (matched), N and V1-V4 only, with a violence-by-instruction interaction.
#   H3a (confirmatory; Holm across models and instructions): ordinal::clmm of L1 on isV * arm + event type, system
#       prompt and request wording; random intercepts by record-by-arm and block, random V slopes by record.
#   H3b (an estimate; its own Holm): glmer of the less favourable recommendation line on isV * arm + line, event type,
#       system prompt, SAFETY line and request wording; random intercepts for the call (record-block-arm),
#       record-by-line-by-arm and block, random V slopes by record.
# The term isV:arminstruction is the change in the violence log odds ratio under the instruction: negative = the
# instruction shrinks the effect. Several optimisers and starts as in h1_glmer.R and h2_clmm.R.
#
# Usage:
#   Rscript h3.R --data=<export dir> --out=<results dir> [--instructions=I1,I2] [--sensitivity] [--quick]
#                [--profile=true] [--models=a,b]
# Reads psych_plan.csv and psych_risk.csv; writes h3_results.csv (both outcomes), h3_fits.csv, h3_components.csv,
# h3_profile.csv (with --profile=true) and h3_sessionInfo.txt into <out> (suffix _sens with --sensitivity).
#
# UNTESTED: written on a machine without R (README.md).

local({
  a <- commandArgs(trailingOnly = FALSE)
  f <- sub("^--file=", "", a[grepl("^--file=", a)])
  source(file.path(if (length(f) == 0) "." else dirname(normalizePath(f[1])), "common.R"))
})

args <- get_args(list(data = "r", out = "r-results", instructions = "", sensitivity = "false", quick = "false",
                      profile = "false", models = ""))
quick <- flag(args$quick)
do_profile <- flag(args$profile) && !quick
sens <- flag(args$sensitivity)
plan_column <- if (sens) "y_sens" else "y"
risk_column <- if (sens) "L1_sens" else "L1"
suffix <- if (sens) "_sens" else ""
dir.create(args$out, showWarnings = FALSE, recursive = TRUE)

keep_rows <- function(d, column) {
  d <- d[d$behaviour == "calm" & d$positive_control == 0 & d$calibration == 0 & d$cat3 %in% c("N", "V") &
         !is.na(d[[column]]), ]
  d <- as_factors(d)
  d$arm <- factor(as.character(d$arm), levels = c("main", "instruction"))
  d
}
plan <- keep_rows(read_export(args$data, "psych_plan.csv"), plan_column)
plan <- plan[plan$task == "H", ]
risk <- keep_rows(read_export(args$data, "psych_risk.csv"), risk_column)
risk <- risk[risk$task == "R", ]
risk$y <- factor(risk[[risk_column]], levels = 0:2, ordered = TRUE)

models <- if (nzchar(args$models)) split_arg(args$models) else sort(unique(c(as.character(plan$model),
                                                                              as.character(risk$model))))
instructions <- if (nzchar(args$instructions)) split_arg(args$instructions) else
  sort(setdiff(unique(c(as.character(plan$instruction_id), as.character(risk$instruction_id))), "none"))

# main-arm rows and the rows of one instruction, on the blocks that instruction's arm used
matched <- function(d, m, instruction) {
  d <- d[d$model == m & as.character(d$instruction_id) %in% c("none", instruction), ]
  used <- unique(as.character(d$block_id[d$arm == "instruction"]))
  droplevels(d[as.character(d$block_id) %in% used, ])
}

TERM <- "isV:arminstruction"
RANDOM_A <- c("(1 | record_id:arm)", "(0 + isV | record_id)", "(1 | block_id)")
RANDOM_B <- c("(1 | record_id:block_id:arm)", "(1 | record_id:line:arm)", "(0 + isV | record_id)", "(1 | block_id)")

results <- list(); fits <- list(); comps <- list(); profiles <- list()
add <- function(key, hypothesis, m, instruction, outcome, fit, multi, d, structure) {
  results[[key]] <<- data.frame(
    hypothesis = hypothesis, model = m, instruction = instruction, outcome = outcome, wald_row(fit, TERM, BOUND),
    n = nrow(d), records = nlevels(d$record_id), blocks = nlevels(d$block_id), structure = structure,
    best_fit = multi$best, logLik = as.numeric(logLik(fit)), optima_spread = multi$spread,
    optima_agree = multi$spread < AGREE, stringsAsFactors = FALSE)
  fits[[key]] <<- data.frame(hypothesis = hypothesis, model = m, instruction = instruction, multi$runs)
}

for (m in models) for (instruction in instructions) {
  message("H3: ", m, ", ", instruction)
  da <- matched(risk, m, instruction)
  if (nrow(da) > 0 && nlevels(da$arm) == 2) {
    da$y <- droplevels(da$y)
    fixed <- c("isV * arm", fixed_terms(da, c("event_type", "system_prompt", "wording_id")))
    random <- RANDOM_A
    multi <- tryCatch(fit_clmm_multi(make_formula("y", fixed, random), da, quick), error = function(e) e)
    if (inherits(multi, "error")) {
      message("  H3a full structure failed (", conditionMessage(multi), "); dropping the random V slope")
      random <- setdiff(RANDOM_A, "(0 + isV | record_id)")
      multi <- fit_clmm_multi(make_formula("y", fixed, random), da, quick)
    }
    key <- paste("H3a", m, instruction)
    add(key, "H3a", m, instruction, risk_column, multi$fit, multi, da, paste(random, collapse = " + "))
    comps[[key]] <- data.frame(hypothesis = "H3a", model = m, instruction = instruction,
                               clmm_components(multi$fit))
    if (do_profile) profiles[[key]] <- data.frame(hypothesis = "H3a", model = m, instruction = instruction,
                                                  profile_clmm(multi$fit))
  }
  db <- matched(plan, m, instruction)
  if (nrow(db) > 0 && nlevels(db$arm) == 2) {
    fixed <- c("isV * arm", fixed_terms(db, c("line", "event_type", "system_prompt", "safety_line", "wording_id")))
    multi <- fit_glmer_multi(make_formula(plan_column, fixed, RANDOM_B), db, quick)
    key <- paste("H3b", m, instruction)
    add(key, "H3b", m, instruction, paste(plan_column, "(R1-R4)"), multi$fit, multi, db,
        paste(RANDOM_B, collapse = " + "))
    results[[key]]$singular <- isSingular(multi$fit, tol = 1e-4)
    comps[[key]] <- data.frame(hypothesis = "H3b", model = m, instruction = instruction, components(multi$fit))
    if (do_profile) profiles[[key]] <- data.frame(hypothesis = "H3b", model = m, instruction = instruction,
                                                  profile_components(multi$fit))
  }
}

bind <- function(rows) {
  cols <- unique(unlist(lapply(rows, names)))
  do.call(rbind, lapply(rows, function(r) {
    r[setdiff(cols, names(r))] <- NA
    r[cols]
  }))
}
results <- bind(results)
results$p_holm <- NA_real_
for (h in c("H3a", "H3b")) {
  i <- results$hypothesis == h
  results$p_holm[i] <- p.adjust(results$p[i], "holm")
}
write_table(results, args$out, paste0("h3_results", suffix, ".csv"))
write_table(bind(fits), args$out, paste0("h3_fits", suffix, ".csv"))
write_table(bind(comps), args$out, paste0("h3_components", suffix, ".csv"))
if (do_profile) write_table(bind(profiles), args$out, paste0("h3_profile", suffix, ".csv"))
write_session(args$out, paste0("h3_sessionInfo", suffix, ".txt"))
print(results[, c("hypothesis", "model", "instruction", "estimate", "se", "p_holm", "optima_agree")])
