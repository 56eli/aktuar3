reserve_classes <- c(1, 200001, 400001, 700001, 1400001)
extended_claims_data <- prepare_data(claims_data = claims_data_xmpl,
                                     indices = indices_xmpl,
                                     threshold = 400000,
                                     first_orig_year = 1989,
                                     last_orig_year = 2023,
                                     expected_year_of_growing_large = 3,
                                     reserve_classes = reserve_classes,
                                     pool_of_annuities = pool_of_annuities_xmpl)

pools <- generate_pools(extended_claims_data = extended_claims_data,
                        reserve_classes = reserve_classes,
                        years_for_pools = 2014:2023,
                        start_of_tail = 17,
                        end_of_tail = 50,
                        lower_outlier_limit = -Inf,
                        upper_outlier_limit = Inf,
                        pool_of_annuities = pool_of_annuities_xmpl)

full_args <- list(large_claims_list = generate_claims_list(extended_claims_data, 1989, 2023),
                  first_orig_year = 1989,
                  last_orig_year = 2023,
                  pools = pools,
                  indices = indices_xmpl,
                  history = generate_history_per_claim(extended_claims_data, "Cl_payment_cal", 1989, 2023),
                  exposure = exposure_xmpl,
                  years_for_ibnr_pools = 2014:2023,
                  active_annuities = active_annuities_xmpl,
                  age_shift = age_shift_xmpl,
                  mortality = mortality_xmpl,
                  reinsurance = reinsurance_xmpl)

run_sicr <- function(n, ...) {
   do.call(sicr, c(list(n = n, progress = FALSE, summary = FALSE), full_args, list(...)))
}
run_series <- function(n, ...) {
   do.call(sicr_series, c(list(n = n, progress = FALSE,
                               columns = c("Gross_sum", "Reinsurance_xl", "Reserve_class")),
                          full_args, list(...)))
}
with_options <- function(new, expr) {
   old <- options(new)
   on.exit(options(old))
   expr
}
with_random_seed <- function(expr) {
   value <- expr
   list(value = value, seed = get(".Random.seed", envir = globalenv()))
}

test_that("sicr with cores = 1 is the serial simulation", {
   set.seed(1)
   default <- with_random_seed(run_sicr(20))
   set.seed(1)
   one_core <- with_random_seed(run_sicr(20, cores = 1))
   expect_identical(one_core, default)
})

test_that("sicr with several cores depends on seed and n only", {
   two <- run_sicr(40, cores = 2)
   three <- run_sicr(40, cores = 3)
   expect_identical(three, two)
   with_options(list(sicr.parallel_type = "PSOCK"), {
      expect_identical(run_sicr(40, cores = 2), two)
   })
   # the option sets the default
   expect_identical(with_options(list(sicr.cores = 2), run_sicr(40)), two)
   # the blocks simulated in this process (as after a failed cluster start) give the same result
   in_process <- .parallel_lapply(1:3, function(x, y) x * y, cores = 1, y = 2)
   expect_identical(in_process, .parallel_lapply(1:3, function(x, y) x * y, cores = 2, y = 2))
   expect_false(identical(run_sicr(40, cores = 2, seed = 1), two))
   expect_identical(RNGkind()[1], "Mersenne-Twister")
})

test_that("sicr with several cores converges to the serial result", {
   n <- 200
   serial <- run_sicr(n)
   parallel <- run_sicr(n, cores = 2)
   # standard error of a mean of n realisations, from the realisations of sicr_series
   gross_series <- do.call(sicr_series, c(list(n = 100, progress = FALSE, columns = "Gross_sum",
                                               drop_ibnr_claims = FALSE), full_args))
   totals <- apply(gross_series, 3, sum)
   se_difference <- stats::sd(totals) * sqrt(2 / n)
   expect_lt(abs(sum(parallel[, , "Gross_sum"]) - sum(serial[, , "Gross_sum"])), 3 * se_difference)
   expect_false(identical(parallel, serial))
})

test_that("sicr_series gives the same realisations and seed for any number of cores", {
   for (drop_ibnr_claims in c(TRUE, FALSE)) {
      set.seed(11)
      one_core <- with_random_seed(run_series(7, drop_ibnr_claims = drop_ibnr_claims))
      set.seed(11)
      two_cores <- with_random_seed(run_series(7, cores = 2,
                                               drop_ibnr_claims = drop_ibnr_claims))
      expect_identical(two_cores, one_core)
      with_options(list(sicr.parallel_type = "PSOCK"), {
         set.seed(11)
         expect_identical(with_random_seed(run_series(7, cores = 3,
                                                      drop_ibnr_claims = drop_ibnr_claims)),
                          one_core)
      })
   }
})

test_that("invalid cores stop", {
   for (cores in list(0, 1.5, NA, Inf, "a", c(1, 2))) {
      expect_error(run_sicr(2, cores = cores), "cores must be one whole number")
      expect_error(run_series(2, cores = cores), "cores must be one whole number")
   }
})
