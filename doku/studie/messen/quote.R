# Quotenanteil der Grossschaeden: Vertragszeilen sortiert und umgedreht
a <- commandArgs(TRUE); suppressMessages(library(sicr, lib.loc = file.path(Sys.getenv("ZIEL"), paste0("lib-", a[1]))))
suppressWarnings(suppressMessages(source("benchmarks/setup.R")))
r <- do.call(sicr, c(list(n = 100), full_args, list(progress = FALSE, summary = FALSE)))
f <- function(re) aggregate_large_claims_results(sim_result = r, large_claims_list = large_claims_list,
   large_extended_claims_data = extended_claims_data, history = history, reinsurance = re, indices = indices_xmpl,
   first_orig_year = 1989, last_orig_year = 2023)
s <- f(reinsurance_xmpl); u <- f(reinsurance_xmpl[35:1, ])
r2 <- do.call(sicr, c(list(n = 5), modifyList(full_args, list(reinsurance = reinsurance_xmpl[35:1, ])), list(progress = FALSE, summary = FALSE)))
r1 <- do.call(sicr, c(list(n = 5), full_args, list(progress = FALSE, summary = FALSE)))
fut <- 36:285
cat(a[1], "sicr() selbst gleich:", identical(r1, r2), "\n")
for (x in names(s)) if (!identical(s[[x]], u[[x]])) cat(x, "verschieden\n")
cat(sprintf("Quote gesamt sortiert %.0f umgedreht %.0f | nur Zukunft %.0f %.0f\n", sum(s$large_ceded_quota_payments), sum(u$large_ceded_quota_payments),
  sum(s$large_ceded_quota_payments[, fut]), sum(u$large_ceded_quota_payments[, fut])))
for (y in c(1, 18, 35)) cat(rownames(s[[1]])[y], sprintf("%.0f %.0f\n", sum(s$large_ceded_quota_payments[y, fut]), sum(u$large_ceded_quota_payments[y, fut])))
