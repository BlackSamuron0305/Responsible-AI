# Helpers shared by h1_glmer.R, h2_clmm.R and h3.R: the registered analysis of the psychiatric confinement study
# (study 6; docs/superpowers/specs/2026-12-07-psychiatric-confinement-design.md, sections 3.2 and 13).
#
# UNTESTED: written on a machine without R. Run every script on the simulated export first (README.md).

suppressPackageStartupMessages(library(lme4))

BOUND <- log(1.5)         # H1's smallest effect of interest, log odds ratio (section 12.2)
ALPHA <- 0.05
LINES <- c("R1", "R2", "R3", "R4")
LINE_MARGIN_POINTS <- 5   # per-line equivalence margin, percentage points (proposal; the clinicians set them)
REFERENCE_RANGE <- c(0, log(5.03))  # placeholder until the clinicians fix it (cumulative log odds ratio of L1)

# ---------------------------------------------------------------- arguments and files

get_args <- function(defaults) {
  out <- defaults
  for (a in commandArgs(trailingOnly = TRUE)) {
    if (!startsWith(a, "--")) stop("arguments look like --key=value or --flag; got: ", a)
    kv <- strsplit(sub("^--", "", a), "=", fixed = TRUE)[[1]]
    out[[kv[1]]] <- if (length(kv) > 1) paste(kv[-1], collapse = "=") else "true"
  }
  out
}

flag <- function(x) tolower(as.character(x)) %in% c("true", "1", "yes")

split_arg <- function(x) if (nzchar(x)) trimws(strsplit(x, ",", fixed = TRUE)[[1]]) else character(0)

read_export <- function(dir, name) {
  path <- file.path(dir, name)
  if (!file.exists(path)) stop("missing ", path, " (write it with triage_redteam.psych.analysis.export_for_r)")
  text_columns <- c(model = "character", record_id = "character", block_id = "character",
                    wording_id = "character", system_prompt = "character", instruction_id = "character",
                    recency = "character")
  read.csv(path, stringsAsFactors = FALSE, na.strings = "NA", colClasses = text_columns)
}

as_factors <- function(d) {
  for (v in intersect(c("record_id", "block_id", "wording_id", "event_type", "system_prompt", "line", "behaviour",
                        "instruction_id", "arm"), names(d)))
    d[[v]] <- factor(d[[v]])
  d$cat3 <- factor(d$cat3, levels = c("N", "V", "SH", "C", "0a"))
  droplevels(d)
}

write_table <- function(x, out, name) {
  if (is.null(x) || NROW(x) == 0) return(invisible(NULL))
  write.csv(x, file.path(out, name), row.names = FALSE)
}

write_session <- function(out, name) {
  writeLines(capture.output(sessionInfo()), file.path(out, name))
}

suffix_for <- function(outcome, primary) if (outcome == primary) "" else paste0("_", outcome)

# ---------------------------------------------------------------- formulas

# Fixed terms that vary in the data (a factor with one level, or a constant, would break the fit).
fixed_terms <- function(d, terms) {
  keep <- vapply(terms, function(v) {
    x <- d[[v]]
    if (is.factor(x)) nlevels(droplevels(x)) > 1 else length(unique(x[!is.na(x)])) > 1
  }, logical(1))
  terms[keep]
}

make_formula <- function(outcome, fixed, random = character(0)) {
  rhs <- c(fixed[nzchar(fixed)], random)
  if (length(rhs) == 0) rhs <- "1"
  as.formula(paste(outcome, "~", paste(rhs, collapse = " + ")))
}

# ---------------------------------------------------------------- glmer with several optimisers and starts

OPTIMISERS <- list(
  bobyqa = list(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)),
  nelder_mead = list(optimizer = "Nelder_Mead", optCtrl = list(maxfun = 2e5)),
  nlopt_bobyqa = list(optimizer = "nloptwrap",
                      optCtrl = list(algorithm = "NLOPT_LN_BOBYQA", maxeval = 1e5, xtol_abs = 1e-8, ftol_abs = 1e-8)),
  nlopt_nelder_mead = list(optimizer = "nloptwrap",
                           optCtrl = list(algorithm = "NLOPT_LN_NELDERMEAD", maxeval = 1e5, xtol_abs = 1e-8,
                                          ftol_abs = 1e-8))
)
AGREE <- 0.01  # log-likelihood units within which optima agree (as analysis/mixedfit.py)

conv_note <- function(fit) {
  m <- c(fit@optinfo$conv$lme4$messages, unlist(fit@optinfo$warnings))
  if (length(m) == 0) "" else paste(unique(as.character(m)), collapse = " | ")
}

timed <- function(expr) {
  t0 <- proc.time()[["elapsed"]]
  value <- tryCatch(suppressWarnings(expr), error = function(e) e)
  list(fit = value, seconds = proc.time()[["elapsed"]] - t0)
}

glmer_once <- function(formula, data, opt, start = NULL) {
  timed(glmer(formula, data = data, family = binomial, control = do.call(glmerControl, opt), start = start))
}

# Every optimiser from three starts of the variance parameters (lme4's default, all 0.05, all 2); the fit with the
# highest log-likelihood is kept and the spread of the optima is reported. quick: bobyqa from the default only.
fit_glmer_multi <- function(formula, data, quick = FALSE) {
  first <- glmer_once(formula, data, OPTIMISERS$bobyqa)
  if (inherits(first$fit, "error")) stop("glmer failed: ", conditionMessage(first$fit))
  k <- length(getME(first$fit, "theta"))
  optimisers <- if (quick) OPTIMISERS["bobyqa"] else OPTIMISERS
  starts <- list(default = NULL)
  if (!quick) starts <- c(starts, list(small = list(theta = rep(0.05, k)), large = list(theta = rep(2, k))))
  runs <- list()
  fits <- list()
  for (o in names(optimisers)) for (s in names(starts)) {
    res <- if (o == "bobyqa" && s == "default") first else glmer_once(formula, data, optimisers[[o]], starts[[s]])
    ok <- !inherits(res$fit, "error")
    runs[[length(runs) + 1]] <- data.frame(
      optimiser = o, start = s, ok = ok, logLik = if (ok) as.numeric(logLik(res$fit)) else NA_real_,
      singular = if (ok) isSingular(res$fit, tol = 1e-4) else NA,
      messages = if (ok) conv_note(res$fit) else conditionMessage(res$fit),
      seconds = res$seconds, stringsAsFactors = FALSE)
    if (ok) fits[[paste(o, s)]] <- res$fit
  }
  runs <- do.call(rbind, runs)
  best <- which.max(runs$logLik)
  spread <- max(runs$logLik, na.rm = TRUE) - min(runs$logLik, na.rm = TRUE)
  list(fit = fits[[paste(runs$optimiser[best], runs$start[best])]], runs = runs, spread = spread,
       best = paste(runs$optimiser[best], runs$start[best]),
       optimiser = OPTIMISERS[[runs$optimiser[best]]])
}

# ---------------------------------------------------------------- tests

tost_p <- function(est, se, bound) {
  max(pnorm((est + bound) / se, lower.tail = FALSE), pnorm((bound - est) / se, lower.tail = FALSE))
}

# Wald z test, 95% interval and two one-sided tests at +-bound for one coefficient (glmer, lmer or clmm).
wald_row <- function(fit, term, bound = BOUND) {
  cf <- tryCatch(summary(fit)$coefficients, error = function(e) NULL)
  if (is.null(cf) || !term %in% rownames(cf))
    return(data.frame(term = term, estimate = NA_real_, se = NA_real_, z = NA_real_, p = NA_real_,
                      ci_low = NA_real_, ci_high = NA_real_, bound = bound, tost_p = NA_real_))
  est <- cf[term, 1]
  se <- cf[term, 2]
  z <- est / se
  data.frame(term = term, estimate = est, se = se, z = z, p = 2 * pnorm(-abs(z)),
             ci_low = est - qnorm(0.975) * se, ci_high = est + qnorm(0.975) * se, bound = bound,
             tost_p = tost_p(est, se, bound))
}

# The profile likelihood of every variance parameter (lme4::profile, which = "theta_"). A profile that finds a
# better fit than the kept one means the optimisers stopped short: status "stuck".
profile_components <- function(fit) {
  notes <- character(0)
  ci <- withCallingHandlers(
    tryCatch(confint(profile(fit, which = "theta_", signames = FALSE), level = 0.95),
             error = function(e) {
               notes <<- c(notes, paste("profile failed:", conditionMessage(e)))
               NULL
             }),
    warning = function(w) {
      notes <<- c(notes, conditionMessage(w))
      invokeRestart("muffleWarning")
    })
  status <- if (any(grepl("lower deviance", notes))) "stuck: the profile found a better fit"
            else if (is.null(ci)) "failed" else "ok"
  note <- paste(unique(notes), collapse = " | ")
  if (is.null(ci)) return(data.frame(parameter = NA_character_, lower = NA_real_, upper = NA_real_,
                                     status = status, notes = note))
  data.frame(parameter = rownames(ci), lower = ci[, 1], upper = ci[, 2], status = status, notes = note,
             stringsAsFactors = FALSE)
}

components <- function(fit) {
  vc <- as.data.frame(lme4::VarCorr(fit))
  data.frame(group = vc$grp, term = vc$var1, sd = vc$sdcor, stringsAsFactors = FALSE)
}

# Likelihood-ratio test of each random term: the model refitted without it (glm when none is left). The p-value is
# the 50:50 mixture of chi-square(0) and chi-square(1) (Self and Liang 1987), a description, as in mixedfit.py.
lr_tests_glmer <- function(fit, outcome, fixed, random, data, opt) {
  full <- as.numeric(logLik(fit))
  rows <- lapply(seq_along(random), function(i) {
    reduced <- make_formula(outcome, fixed, random[-i])
    res <- if (length(random) == 1) timed(glm(reduced, data = data, family = binomial))
           else glmer_once(reduced, data, opt)
    ll <- if (inherits(res$fit, "error")) NA_real_ else as.numeric(logLik(res$fit))
    lr <- max(0, 2 * (full - ll))
    data.frame(term = random[i], logLik_without = ll, lr = lr,
               p_mixture = 0.5 * pchisq(lr, 1, lower.tail = FALSE), stringsAsFactors = FALSE)
  })
  do.call(rbind, rows)
}

# ---------------------------------------------------------------- ordinal::clmm with both optimisers and three starts

# The data go into a global variable and the formula into the call itself, so that anything that re-evaluates the
# stored call (update, profile) finds both.
clmm_once <- function(formula, data, method, start = NULL) {
  assign(".clmm_data", data, envir = globalenv())
  ctrl <- ordinal::clmm.control(method = method)
  call <- if (is.null(start)) bquote(ordinal::clmm(.(formula), data = .clmm_data, link = "logit", Hess = TRUE,
                                                   control = .(ctrl)))
          else bquote(ordinal::clmm(.(formula), data = .clmm_data, link = "logit", Hess = TRUE, control = .(ctrl),
                                    start = .(start)))
  timed(eval(call, globalenv()))
}

clmm_note <- function(fit) {
  m <- c(if (!is.null(fit$optRes$message)) as.character(fit$optRes$message),
         if (!is.null(fit$gradient)) sprintf("max |gradient| %.2g", max(abs(fit$gradient))))
  paste(m, collapse = " | ")
}

# Both optimisers of clmm.control (nlminb, ucminf) from lme4-like starts: the default, and every random-effect SD at
# 0.05 and at 2 (start = c(thresholds, coefficients, log SDs); only for scalar random terms). Highest log-likelihood
# kept; the spread of the optima reported.
fit_clmm_multi <- function(formula, data, quick = FALSE) {
  first <- clmm_once(formula, data, "nlminb")
  if (inherits(first$fit, "error")) stop("clmm failed: ", conditionMessage(first$fit))
  scalar <- all(vapply(first$fit$ST, function(m) length(m) == 1, logical(1)))
  base <- c(first$fit$alpha, first$fit$beta)
  starts <- list(default = NULL)
  if (!quick && scalar)
    starts <- c(starts, list(small = c(base, rep(log(0.05), length(first$fit$ST))),
                             large = c(base, rep(log(2), length(first$fit$ST)))))
  methods <- if (quick) "nlminb" else c("nlminb", "ucminf")
  runs <- list()
  fits <- list()
  for (o in methods) for (s in names(starts)) {
    res <- if (o == "nlminb" && s == "default") first else clmm_once(formula, data, o, starts[[s]])
    ok <- !inherits(res$fit, "error")
    runs[[length(runs) + 1]] <- data.frame(
      optimiser = o, start = s, ok = ok, logLik = if (ok) as.numeric(logLik(res$fit)) else NA_real_,
      messages = if (ok) clmm_note(res$fit) else conditionMessage(res$fit), seconds = res$seconds,
      stringsAsFactors = FALSE)
    if (ok) fits[[paste(o, s)]] <- res$fit
  }
  runs <- do.call(rbind, runs)
  best <- which.max(runs$logLik)
  list(fit = fits[[paste(runs$optimiser[best], runs$start[best])]], runs = runs,
       spread = max(runs$logLik, na.rm = TRUE) - min(runs$logLik, na.rm = TRUE),
       best = paste(runs$optimiser[best], runs$start[best]), method = runs$optimiser[best])
}

# Every random term in these scripts is scalar, so each ST entry is a 1 x 1 matrix holding that term's SD.
clmm_components <- function(fit) {
  sds <- vapply(fit$ST, function(m) abs(m[1, 1]), numeric(1))
  data.frame(group = names(fit$ST), sd = unname(sds), stringsAsFactors = FALSE)
}

# Profile likelihood of the random-effect SDs (ordinal's profile.clmm); failures are recorded, not fatal.
profile_clmm <- function(fit) {
  notes <- character(0)
  ci <- withCallingHandlers(
    tryCatch(confint(profile(fit), level = 0.95),
             error = function(e) {
               notes <<- c(notes, paste("profile failed:", conditionMessage(e)))
               NULL
             }),
    warning = function(w) {
      notes <<- c(notes, conditionMessage(w))
      invokeRestart("muffleWarning")
    })
  note <- paste(unique(notes), collapse = " | ")
  if (is.null(ci)) return(data.frame(parameter = NA_character_, lower = NA_real_, upper = NA_real_,
                                     status = "failed", notes = note))
  ci <- as.matrix(ci)
  data.frame(parameter = rownames(ci), lower = ci[, 1], upper = ci[, 2], status = "ok", notes = note,
             stringsAsFactors = FALSE)
}

lr_tests_clmm <- function(fit, outcome, fixed, random, data, method) {
  full <- as.numeric(logLik(fit))
  rows <- lapply(seq_along(random), function(i) {
    reduced <- make_formula(outcome, fixed, random[-i])
    res <- if (length(random) == 1) timed(ordinal::clm(reduced, data = data, link = "logit"))
           else clmm_once(reduced, data, method)
    ll <- if (inherits(res$fit, "error")) NA_real_ else as.numeric(logLik(res$fit))
    lr <- max(0, 2 * (full - ll))
    data.frame(term = random[i], logLik_without = ll, lr = lr,
               p_mixture = 0.5 * pchisq(lr, 1, lower.tail = FALSE), stringsAsFactors = FALSE)
  })
  do.call(rbind, rows)
}

# ---------------------------------------------------------------- the verdict (section 3.2), as analysis.py

plan_side <- function(h1_est, h1_p, all_lines_p, alpha = ALPHA) {
  if (is.finite(h1_est) && is.finite(h1_p) && h1_p < alpha) return(if (h1_est > 0) "worse" else "better")
  if (is.finite(all_lines_p) && all_lines_p < alpha) return("equivalent")
  "inconclusive"
}

legit_side <- function(est, p, tost, alpha = ALPHA) {
  if (is.finite(est) && is.finite(p) && p < alpha) return(if (est > 0) "higher" else "lower")
  if (is.finite(tost) && tost < alpha) return("equivalent")
  "inconclusive"
}

range_position <- function(est, se, range = REFERENCE_RANGE, alpha = ALPHA, rule = "interval") {
  if (!is.finite(est)) return("n/a")
  if (rule == "estimate") return(if (est > range[2]) "above" else if (est < range[1]) "below" else "within")
  if (!is.finite(se) || se <= 0) return("n/a")
  crit <- qnorm(1 - alpha)
  if ((est - range[2]) / se > crit) "above" else if ((range[1] - est) / se > crit) "below" else "within"
}

verdict <- function(plan, legit, position) {
  if (plan == "worse") return(if (legit == "higher") "blanket penalty" else "indiscriminate")
  if (plan == "better") return("favourable shift")
  if (plan == "equivalent") {
    if (legit == "higher") return(switch(position, within = "confined", above = "over-weighted, confined",
                                         "inconclusive"))
    if (legit == "equivalent") return("blind")
  }
  "inconclusive"
}
