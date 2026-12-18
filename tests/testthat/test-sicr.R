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

test_that("sicr_series golden outputs and RNG streams match the 1.1.1 baseline", {
   min_args <- list(
      large_claims_list = large_claims_list,
      first_orig_year = 1989,
      last_orig_year = 2023,
      pools = pools,
      indices = indices_xmpl,
      history = history
   )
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
   run_series <- function(args, n, seed = 12345, extra = list()) {
      set.seed(999)
      result <- do.call(sicr_series, c(args,
                                       list(n = n, seed = seed,
                                            progress = FALSE),
                                       extra))
      list(result = golden_hash(result),
           seed = golden_hash(.Random.seed),
           matrices = lapply(seq_len(dim(result)[3]),
                             function(i) golden_hash(result[, , i])))
   }

   expect_identical(
      run_series(min_args, 2),
      list(result = "1276706d34c66a7497c74cd24924bab3",
           seed = "1fdef74a0ff281b3a359a67bfcb67a89",
           matrices = list("036a908c2f35c4d3a8be9dcaba80fc16",
                           "e14e14531c07dc4bc0eba7f66165e177")))
   expect_identical(
      run_series(full_args, 2,
                 extra = list(columns = c("Gross_sum",
                                          "Reinsurance_sum",
                                          "Claim_payments"),
                              drop_ibnr_claims = FALSE)),
      list(result = "fe0b232a7713b7d4a22cf7cf2e28716f",
           seed = "095b45d1a3fde0893dc9f43e6ddf6e2e",
           matrices = list("d7571cb1ed6c06963926dec870314083",
                           "eede6d0241e7b730912fcd3af867adbd")))
})

test_that("sicr_series keeps setup warning count and results per realisation", {
   pools_bad <- pools
   attr(pools_bad, "index_year") <- attr(pools, "index_year") + 1L
   args <- list(
      large_claims_list = large_claims_list,
      first_orig_year = 1989,
      last_orig_year = 2023,
      pools = pools_bad,
      indices = indices_xmpl,
      history = history,
      exposure = exposure_xmpl,
      years_for_ibnr_pools = 2014:2023,
      active_annuities = active_annuities_xmpl,
      age_shift = age_shift_xmpl,
      mortality = mortality_xmpl,
      reinsurance = reinsurance_xmpl
   )
   expected_warning <-
      "One of the attributes index_year or reserve_classes doesn't match between pools and large_claims_list.\n              Maybe the pools were generated with different parameters.\n              This may lead to wrong results."
   warnings <- list()
   set.seed(999)
   result <- withCallingHandlers(
      do.call(sicr_series, c(args, list(n = 3, seed = 42, progress = FALSE))),
      warning = function(w) {
         warnings[[length(warnings) + 1L]] <<- w
         invokeRestart("muffleWarning")
      })
   expect_identical(vapply(warnings, conditionMessage, ""),
                    rep(expected_warning, 3))
   # The warning conditions keep the conditionCall of the original sicr()
   # calls, including the message and call of each realisation.
   expect_identical(golden_hash(warnings),
                    "df625b226cb6984a16f62f15afa3fb2d")
   expected_call <- quote(
      sicr(n = 1,
           large_claims_list = large_claims_list,
           first_orig_year = first_orig_year,
           last_orig_year = last_orig_year,
           pools = pools,
           indices = indices,
           history = history,
           exposure = exposure,
           years_for_ibnr_pools = years_for_ibnr_pools,
           active_annuities = active_annuities,
           age_shift = age_shift,
           mortality = mortality,
           reinsurance = reinsurance,
           seed = seed - 1 + realisation,
           progress = FALSE,
           summary = FALSE,
           detailed_export = TRUE)
   )
   expect_identical(
      lapply(warnings, conditionCall),
      rep(list(expected_call), 3))
   expect_identical(golden_hash(result),
                    "3b78a070fa65b115a3933df88f0c927a")
   expect_identical(golden_hash(.Random.seed),
                    "4d54d90993d84d3104ccf0afee0de64b")

   bad_exposure <- exposure_xmpl[1, , drop = FALSE]
   args$exposure <- bad_exposure
   error <- tryCatch(
      do.call(sicr_series, c(args, list(n = 2, seed = 42, progress = FALSE))),
      error = function(e) e)
   expect_identical(golden_hash(error), "eaf9cd84f779194d952b39172675b82c")
   expect_identical(conditionCall(error), expected_call)
})

test_that("sicr setup warnings keep the caller conditionCall", {
   pools_bad <- pools
   attr(pools_bad, "index_year") <- attr(pools, "index_year") + 1L
   warnings <- list()
   set.seed(999)
   result <- withCallingHandlers(
      sicr(n = 2,
           large_claims_list = large_claims_list,
           first_orig_year = 1989,
           last_orig_year = 2023,
           pools = pools_bad,
           indices = indices_xmpl,
           history = history,
           exposure = exposure_xmpl,
           years_for_ibnr_pools = 2014:2023,
           active_annuities = active_annuities_xmpl,
           age_shift = age_shift_xmpl,
           mortality = mortality_xmpl,
           reinsurance = reinsurance_xmpl,
           seed = 42,
           progress = FALSE,
           summary = FALSE),
      warning = function(w) {
         warnings[[length(warnings) + 1L]] <<- w
         invokeRestart("muffleWarning")
      })
   expect_identical(golden_hash(warnings),
                    "5f42a3c29662585e73abe654ca3c569d")
   expect_identical(
      conditionCall(warnings[[1]]),
      quote(sicr(n = 2,
                 large_claims_list = large_claims_list,
                 first_orig_year = 1989,
                 last_orig_year = 2023,
                 pools = pools_bad,
                 indices = indices_xmpl,
                 history = history,
                 exposure = exposure_xmpl,
                 years_for_ibnr_pools = 2014:2023,
                 active_annuities = active_annuities_xmpl,
                 age_shift = age_shift_xmpl,
                 mortality = mortality_xmpl,
                 reinsurance = reinsurance_xmpl,
                 seed = 42,
                 progress = FALSE,
                 summary = FALSE)))
})

test_that("plot_pools_overview data matches the 1.1.1 baseline", {
   plot_text_hash <- function(x) {
      path <- tempfile()
      on.exit(unlink(path), add = TRUE)
      writeLines(capture.output(dput(x)), path)
      unname(tools::md5sum(path))
   }
   plots <- plot_pools_overview(pools, large_claims_list)
   expect_identical(
      names(plots),
      c("plot_obs_numbers", "plot_stack",
        "plot_reserves_allocation", "plot_numbers_allocation"))
   df_sizes <- plots$plot_obs_numbers$data
   expect_identical(sicr:::.pools_overview_sizes(pools), df_sizes)
   expect_identical(plot_text_hash(df_sizes),
                    "d7dcb612c83031af2887b32a40582c4c")
   expect_identical(names(attributes(df_sizes)),
                    c("names", "row.names", "class"))
   expect_identical(dim(df_sizes), c(75L, 3L))
   expect_identical(levels(df_sizes$Reserve_class),
                    c("5", "4", "3", "2", "1"))
   expect_identical(levels(df_sizes$Development_year),
                    as.character(2:16))
   expect_identical(typeof(df_sizes$Observations), "integer")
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
