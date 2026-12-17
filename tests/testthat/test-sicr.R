extended_claims_data <- prepare_data(claims_data = claims_data_xmpl,
                                     indices = indices_xmpl,
                                     threshold = 400000,
                                     first_orig_year = 1989,
                                     last_orig_year = 2023,
                                     expected_year_of_growing_large = 3,
                                     reserve_classes = c(1, 200001, 400001, 700001, 1400001),
                                     pool_of_annuities = pool_of_annuities_xmpl)

pools <- generate_pools(extended_claims_data = extended_claims_data,
                        reserve_classes = c(1, 200001, 400001, 700001, 1400001),
                        years_for_pools = 2014:2023,
                        start_of_tail = 17,
                        end_of_tail = 50,
                        lower_outlier_limit = -Inf,
                        upper_outlier_limit = Inf,
                        pool_of_annuities = pool_of_annuities_xmpl)

large_claims_list <- generate_claims_list(extended_claims_data = extended_claims_data,
                                          first_orig_year = 1989,
                                          last_orig_year = 2023)

history <- generate_history_per_claim(data = extended_claims_data,
                                      column = "Cl_payment_cal",
                                      first_orig_year = 1989,
                                      last_orig_year = 2023)

test_that("sicr works for full example", {
   result <- sicr(n = 1,
                  large_claims_list = large_claims_list,
                  first_orig_year = 1989,
                  last_orig_year = 2023,
                  pools = pools,
                  indices = indices_xmpl,
                  history = history,
                  exposure = exposure_xmpl,
                  years_for_ibnr_pools = 2014:2023,
                  active_annuities = active_annuities_xmpl,
                  age_shift = age_shift_xmpl,
                  mortality = mortality_xmpl,
                  reinsurance = reinsurance_xmpl,
                  progress = FALSE,
                  summary = FALSE)
   expect_equal(dim(result), c(831, 250, 7))
   expect_equal(sum(result[,,1]), 123645823)
   expect_equal(sum(result[,,2]), 48425537)
})

test_that("sicr works with only one claim", {
   large_claims_list_1 <- large_claims_list[700,]
   history_1 <- history[700,, drop = FALSE]
   result <- sicr(n = 1,
                  large_claims_list = large_claims_list_1,
                  first_orig_year = 1989,
                  last_orig_year = 2023,
                  pools = pools,
                  indices = indices_xmpl,
                  history = history_1,
                  exposure = exposure_xmpl,
                  years_for_ibnr_pools = 2014:2023,
                  active_annuities = active_annuities_xmpl,
                  age_shift = age_shift_xmpl,
                  mortality = mortality_xmpl,
                  reinsurance = reinsurance_xmpl,
                  progress = FALSE,
                  summary = FALSE)
   expect_equal(sum(result[,,1]), 1558905.662)
})

test_that("sicr works with only one ibnr claim in history", {
   nn <- which(large_claims_list$Dev_year_of_growing_large == 7)
   large_claims_list_1 <- large_claims_list[nn[1],]
   history_1 <- history[nn[1],, drop = FALSE]
   result <- sicr(n = 1,
                  large_claims_list = large_claims_list_1,
                  first_orig_year = 1989,
                  last_orig_year = 2023,
                  pools = pools,
                  indices = indices_xmpl,
                  history = history_1,
                  exposure = exposure_xmpl,
                  years_for_ibnr_pools = NULL,
                  active_annuities = active_annuities_xmpl,
                  age_shift = age_shift_xmpl,
                  mortality = mortality_xmpl,
                  reinsurance = reinsurance_xmpl,
                  progress = FALSE,
                  summary = FALSE)
   expect_equal(nrow(result), 1)
})

test_that("sicr works with no ibnr claim in history", {
   nn <- which(large_claims_list$Dev_year_of_growing_large == 1)
   large_claims_list_1 <- large_claims_list[nn,]
   history_1 <- history[nn,, drop = FALSE]
   result <- sicr(n = 1,
                  large_claims_list = large_claims_list_1,
                  first_orig_year = 1989,
                  last_orig_year = 2023,
                  pools = pools,
                  indices = indices_xmpl,
                  history = history_1,
                  exposure = exposure_xmpl,
                  years_for_ibnr_pools = NULL,
                  active_annuities = active_annuities_xmpl,
                  age_shift = age_shift_xmpl,
                  mortality = mortality_xmpl,
                  reinsurance = reinsurance_xmpl,
                  progress = FALSE,
                  summary = FALSE)
   expect_equal(dim(result), c(NROW(large_claims_list_1), 250, 7))
})


test_that("sicr works with only one future ibnr claim", {
   nn <- which(large_claims_list$Dev_year_of_growing_large == 7)
   large_claims_list_1 <- large_claims_list[nn[1:6],]
   history_1 <- history[nn[1:6],, drop = FALSE]
   result <- sicr(n = 1,
                  large_claims_list = large_claims_list_1,
                  first_orig_year = 1989,
                  last_orig_year = 2023,
                  pools = pools,
                  indices = indices_xmpl,
                  history = history_1,
                  exposure = exposure_xmpl,
                  years_for_ibnr_pools = NULL,
                  active_annuities = active_annuities_xmpl,
                  age_shift = age_shift_xmpl,
                  mortality = mortality_xmpl,
                  reinsurance = reinsurance_xmpl,
                  progress = FALSE,
                  summary = FALSE)
   expect_equal(nrow(result), 6)
})

test_that("sicr golden outputs and RNG streams match the 1.1.1 baseline", {
   full_args <- list(
      large_claims_list = large_claims_list,
      first_orig_year = 1989,
      last_orig_year = 2023,
      pools = pools,
      indices = indices_xmpl,
      history = history,
      exposure = exposure_xmpl,
      years_for_ibnr_pools = 2014:2023,
      active_annuities = active_annuities_xmpl,
      age_shift = age_shift_xmpl,
      mortality = mortality_xmpl,
      reinsurance = reinsurance_xmpl,
      summary = FALSE
   )
   min_args <- list(
      large_claims_list = large_claims_list,
      first_orig_year = 1989,
      last_orig_year = 2023,
      pools = pools,
      indices = indices_xmpl,
      history = history,
      summary = FALSE
   )
   run_golden <- function(args, n, seed = 12345, progress = FALSE,
                          detailed_export = FALSE) {
      set.seed(999)
      result <- do.call(sicr, c(args, list(n = n,
                                           seed = seed,
                                           progress = progress,
                                           detailed_export = detailed_export)))
      list(result = golden_hash(result), seed = golden_hash(.Random.seed))
   }

   expect_identical(run_golden(full_args, 1),
                    list(result = "662416d64b9bb7c95d3acfe166d8c5c3",
                         seed = "a511dd5df188a5c124ff634d09ec1c83"))
   expect_identical(run_golden(full_args, 1, detailed_export = TRUE),
                    list(result = "056f6decf414f14d8ef5b74d22c1d533",
                         seed = "a511dd5df188a5c124ff634d09ec1c83"))
   expect_identical(run_golden(full_args, 3),
                    list(result = "6c03ba217cf5e4c00f673723a4c46ecb",
                         seed = "63c432570f4fc30fd8f005972e906ad3"))
   expect_identical(run_golden(min_args, 1),
                    list(result = "c4e8a0bc179401576795dc247132b346",
                         seed = "0c54d1eb89ad262688761db8ef2256e9"))
   expect_identical(run_golden(min_args, 1, detailed_export = TRUE),
                    list(result = "d2a953f02e3d03099a4b13409a0f4f4a",
                         seed = "0c54d1eb89ad262688761db8ef2256e9"))
   expect_identical(run_golden(min_args, 3),
                    list(result = "87908c546fa6f83080531d0ea0d626d9",
                         seed = "5cdeeb4182774a79b3cdf6aa1c153317"))

   reinsurance_low <- reinsurance_xmpl
   reinsurance_low$Priority <- 0
   reinsurance_low$Limit <- 5e5
   reinsurance_low$Quota_share <- 0
   reinsurance_low$Margin_type <- "none"
   reinsurance_low$Base_year <- 0
   reinsurance_low$Margin <- 0
   full_low_args <- full_args
   full_low_args$reinsurance <- reinsurance_low
   expect_identical(run_golden(full_low_args, 1),
                    list(result = "8ac14ab85006054abec18269dd88d4c3",
                         seed = "a511dd5df188a5c124ff634d09ec1c83"))
})

test_that("sicr progress output is finite and does not change results", {
   min_args <- list(
      large_claims_list = large_claims_list,
      first_orig_year = 1989,
      last_orig_year = 2023,
      pools = pools,
      indices = indices_xmpl,
      history = history,
      summary = FALSE
   )
   result_quiet <- do.call(sicr, c(min_args, list(n = 2, seed = 12345,
                                                   progress = FALSE,
                                                   detailed_export = FALSE)))
   seed_quiet <- .Random.seed

   output <- capture.output({
      result_progress <- do.call(sicr, c(min_args, list(n = 2, seed = 12345,
                                                         progress = TRUE,
                                                         detailed_export = FALSE)))
      seed_progress <- .Random.seed
   }, type = "output")

   expect_false(any(grepl("NaN|Inf", output)))
   expect_true(any(grepl("1 of 2", output, fixed = TRUE)))
   expect_true(any(grepl("2 of 2", output, fixed = TRUE)))
   expect_identical(result_progress, result_quiet)
   expect_identical(seed_progress, seed_quiet)
})

test_that("sicr summary output matches the 1.1.1 baseline", {
   full_args <- list(
      large_claims_list = large_claims_list,
      first_orig_year = 1989,
      last_orig_year = 2023,
      pools = pools,
      indices = indices_xmpl,
      history = history,
      exposure = exposure_xmpl,
      years_for_ibnr_pools = 2014:2023,
      active_annuities = active_annuities_xmpl,
      age_shift = age_shift_xmpl,
      mortality = mortality_xmpl,
      reinsurance = reinsurance_xmpl
   )
   output <- capture.output({
      result <- do.call(sicr, c(full_args, list(n = 2, seed = 12345,
                                                 progress = FALSE,
                                                 summary = TRUE,
                                                 detailed_export = FALSE)))
   }, type = "output")
   expect_identical(golden_hash(output), "28faf95e38a5f26faa881af759cba5a5")
})



test_that("sicr restructured simulation loop matches the 1.1.1 baseline", {
   full_args <- list(
      large_claims_list = large_claims_list,
      first_orig_year = 1989,
      last_orig_year = 2023,
      pools = pools,
      indices = indices_xmpl,
      history = history,
      exposure = exposure_xmpl,
      years_for_ibnr_pools = 2014:2023,
      active_annuities = active_annuities_xmpl,
      age_shift = age_shift_xmpl,
      mortality = mortality_xmpl,
      reinsurance = reinsurance_xmpl,
      summary = FALSE,
      progress = FALSE
   )
   run_s <- function(args, n, seed = 12345, detailed = FALSE) {
      set.seed(999)
      result <- do.call(sicr, c(args, list(n = n, seed = seed,
                                           detailed_export = detailed)))
      list(result = golden_hash(result), seed = golden_hash(.Random.seed))
   }

   expect_identical(golden_hash(run_s(full_args, 3, detailed = TRUE)),
                    "aec01fac960091e48d457f3140d86514")
   expect_identical(golden_hash(run_s(full_args, 2, detailed = TRUE)),
                    "fad128823da214a12db68563c82fcfc9")

   # without IBNR but with annuities and reinsurance
   no_ibnr_idx <- which(large_claims_list$Dev_year_of_growing_large == 1)
   no_ibnr_args <- full_args
   no_ibnr_args$large_claims_list <- large_claims_list[no_ibnr_idx, ]
   no_ibnr_args$history <- history[no_ibnr_idx, , drop = FALSE]
   no_ibnr_args$years_for_ibnr_pools <- NULL
   expect_identical(golden_hash(run_s(no_ibnr_args, 1, detailed = TRUE)),
                    "b15590f5c222c50a1483061f2688b59f")
   expect_identical(golden_hash(run_s(no_ibnr_args, 2)),
                    "e8a3bcf58b7561fc01c51660311db4e9")

   # without annuities but with IBNR and reinsurance
   no_annuity_args <- full_args
   no_annuity_args$active_annuities <- NULL
   no_annuity_args$age_shift <- NULL
   no_annuity_args$mortality <- NULL
   expect_identical(golden_hash(run_s(no_annuity_args, 1, detailed = TRUE)),
                    "7e205fa6caee76491f7070f85f009e86")
   expect_identical(golden_hash(run_s(no_annuity_args, 2)),
                    "db26985ad66c7da0a93cc5dadee39297")

   # without reinsurance but with annuities and IBNR
   no_reinsurance_args <- full_args
   no_reinsurance_args$reinsurance <- NULL
   expect_identical(golden_hash(run_s(no_reinsurance_args, 1)),
                    "c7d828d2ff5244077ff9f4c308855a9f")
   expect_identical(golden_hash(run_s(no_reinsurance_args, 2, detailed = TRUE)),
                    "05109807f614cc28a87f1ae5e016a33e")

   min_args <- list(
      large_claims_list = large_claims_list,
      first_orig_year = 1989,
      last_orig_year = 2023,
      pools = pools,
      indices = indices_xmpl,
      history = history,
      summary = FALSE,
      progress = FALSE
   )
   expect_identical(golden_hash(run_s(min_args, 3, detailed = TRUE)),
                    "6da14ab1466e890ea981a55f3df774e4")
})

test_that("data path golden outputs match the 1.1.1 baseline", {
   expect_identical(golden_hash(extended_claims_data), "7f4c05004d4c7d2b08ffaa311c4763e3")
   expect_identical(golden_hash(pools), "c4013cc0288dc2e3ae6a078ed71c93bd")
   expect_identical(golden_hash(pools2dataframe(pools)), "92ca6eeca1d160fed0541f6ad4433fec")
   expect_identical(golden_hash(pools2matrix(pools)), "ae963471d333050d355b1216ba1af7df")
   expect_identical(golden_hash(history), "9fc32b5a5153f3eb208df5f38f7ea797")
   expect_identical(
      golden_hash(generate_triangle(extended_claims_data, "Cl_payment_cal", 1989, 2023)),
      "54c567cc16acc7fad2adda4359e0cb99")
})
