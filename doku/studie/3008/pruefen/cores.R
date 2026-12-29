library(sicr)
example(sicr, echo = FALSE)   # legt die Objekte des Beispiels an

rechnen <- function(cores) {
   ergebnis <- sicr(n = 100, large_claims_list = large_claims_list,
                    first_orig_year = 1989, last_orig_year = 2023,
                    pools = pools, indices = indices_xmpl, history = history,
                    exposure = exposure_xmpl, years_for_ibnr_pools = 2014:2023,
                    active_annuities = active_annuities_xmpl,
                    age_shift = age_shift_xmpl, mortality = mortality_xmpl,
                    reinsurance = reinsurance_xmpl,
                    progress = FALSE, summary = FALSE, cores = cores)
   list(ergebnis = ergebnis, seed = .Random.seed)
}
system.time(ein_kern <- rechnen(1))
system.time(zwei_kerne <- rechnen(2))
system.time(vier_kerne <- rechnen(4))
identical(ein_kern$ergebnis, zwei_kerne$ergebnis)
identical(ein_kern$ergebnis, vier_kerne$ergebnis)
identical(ein_kern$seed, zwei_kerne$seed)
identical(ein_kern$seed, vier_kerne$seed)
sum(ein_kern$ergebnis[, , "Gross_sum"])
