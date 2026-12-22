# How many realisations do exact expected values save? Compares two estimators on the full example data:
#   today:  mean of the simulated layers
#   exact:  gross from exact.R, XL share corrected by the gross deviation of the same run (control variate)
#   Rscript benchmarks/exact/precision.R --lib=<lib> [--runs=60] [--n=200]
args <- commandArgs(trailingOnly = TRUE)
arg <- function(name, default = "") {
   h <- grep(paste0("^--", name, "="), args, value = TRUE)
   if (length(h)) sub("^--[^=]+=", "", h[1]) else default
}
here <- dirname(normalizePath(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))))
.libPaths(c(normalizePath(arg("lib"), mustWork = TRUE), .libPaths()))
suppressPackageStartupMessages(library(sicr))
source(file.path(here, "exact.R"))
source(file.path(here, "..", "issue-18", "setup.R"))
runs <- as.integer(arg("runs", "60"))
n <- as.integer(arg("n", "200"))

prepared <- do.call(sicr:::.sicr_prepare, full_args)
cat(sprintf("exact expected values: %.2f s\n", system.time(exact <- exact_layers(prepared))[["elapsed"]]))
gross <- sum(vapply(exact, function(x) sum(x), numeric(1)))
plan <- list(needs_xl = TRUE, detailed_export = FALSE, setup = sicr:::.sicr_block_setup(prepared))
samples <- parallel::mclapply(seq_len(runs), function(i) {
   set.seed(9000 + i)
   block <- sicr:::.sicr_sample_block(prepared, n, plan, FALSE, NULL)
   cbind(gross = block$gross_results, xl = block$reinsurance_results)
}, mc.cores = parallel::detectCores(), mc.preschedule = FALSE)

corrected_xl <- function(x) {
   mean(x[, "xl"]) - cov(x[, "gross"], x[, "xl"]) / var(x[, "gross"]) * (mean(x[, "gross"]) - gross)
}
# reference: all runs together
xl <- corrected_xl(do.call(rbind, samples))
errors <- t(vapply(samples, function(x) {
   c(gross_today = mean(x[, "gross"]) / gross, xl_today = mean(x[, "xl"]) / xl,
     xl_exact = corrected_xl(x) / xl,
     net_today = mean(x[, "gross"] - x[, "xl"]) / (gross - xl),
     net_exact = (gross - corrected_xl(x)) / (gross - xl)) - 1
}, numeric(5)))
rmse <- sqrt(colMeans(errors^2))
print(signif(rmse, 3))
cat(sprintf("realisations for the same accuracy: xl %.1f times fewer, net %.1f times fewer, gross none\n",
            (rmse[["xl_today"]] / rmse[["xl_exact"]])^2, (rmse[["net_today"]] / rmse[["net_exact"]])^2))
