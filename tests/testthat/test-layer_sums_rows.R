# Golden md5s come from main 09b8a7c with the same serialize(x, NULL) and calls.
.layer_md5 <- function(x) {
   path <- tempfile()
   on.exit(unlink(path), add = TRUE)
   writeBin(serialize(x, NULL), path)
   unname(tools::md5sum(path))
}

test_that("restricted layer sums keep results and seeds bit-identical", {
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
   no_reinsurance_args <- full_args
   no_reinsurance_args$reinsurance <- NULL
   no_active_args <- full_args
   no_active_args$active_annuities <- NULL

   call_sicr <- function(args, n) {
      set.seed(999)
      output <- do.call(sicr, c(args, list(n = n, seed = 12345,
                                           progress = FALSE, summary = FALSE)))
      list(output = .layer_md5(output), seed = .layer_md5(.Random.seed))
   }

   golden <- list(
      full_n1 = c("bb9639d4cfd8533e43850e44d7ee5cb9",
                  "4f1432f800d69c8c928d721ec6daf383"),
      full_n3 = c("30ec37a1111140cfcb11d18516645065",
                  "447f69b6e5e6eaddbccf06de05f6ca36"),
      no_reinsurance_n1 = c("b119519bfb1321dcdf6fc619c4825817",
                            "4f1432f800d69c8c928d721ec6daf383"),
      no_reinsurance_n3 = c("39f77a7ffddcd30ac5b5d9e7dd13cf87",
                            "447f69b6e5e6eaddbccf06de05f6ca36"),
      no_active_n1 = c("93c512b5e04a36378ee8ac05d3d2bd7e",
                       "3830d7d736d32f7dd238f6c2f12e35c1")
   )
   cases <- list(
      full_n1 = call_sicr(full_args, 1L),
      full_n3 = call_sicr(full_args, 3L),
      no_reinsurance_n1 = call_sicr(no_reinsurance_args, 1L),
      no_reinsurance_n3 = call_sicr(no_reinsurance_args, 3L),
      no_active_n1 = call_sicr(no_active_args, 1L)
   )
   for (label in names(cases)) {
      expect_identical(cases[[label]]$output, golden[[label]][[1]],
                       info = paste(label, "output"))
      expect_identical(cases[[label]]$seed, golden[[label]][[2]],
                       info = paste(label, "seed"))
   }

   set.seed(999)
   series <- do.call(sicr_series,
                     c(full_args, list(n = 3L,
                                       columns = c("Gross_sum",
                                                   "Active_annuities_payments",
                                                   "Future_annuities_payments"),
                                       seed = 12345, progress = FALSE)))
   expect_identical(.layer_md5(series), "f1e82f54a322f6fd26ce3a164908d1c4",
                    info = "series_n3 output")
   expect_identical(.layer_md5(.Random.seed), "7f0e75df54c5f8d2d5b919b43de5fe0e",
                    info = "series_n3 seed")

   set.seed(999)
   output <- do.call(sicr, c(full_args, list(n = 1L, seed = 12345,
                                             progress = FALSE, summary = FALSE)))
   claims <- seq_len(nrow(large_claims_list))
   expect_identical(
      output[claims, , "Gross_sum"],
      output[claims, , "Claim_payments"] +
         output[claims, , "Active_annuities_payments"] +
         output[claims, , "Future_annuities_payments"],
      info = "gross = claim + active + future")
})
