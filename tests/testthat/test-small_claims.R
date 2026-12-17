test_that("cl_factor works", {
   mat <- matrix(c(1000, 800, 1200, 1200, 900, 1200, 1300, 900, 1200), 3)
   expect_equal(cl_factor(mat, 1), 1.1667, tolerance = 1e-3)
   expect_equal(cl_factor(mat, 1, 5), 1.1667, tolerance = 1e-3)
   expect_equal(cl_factor(mat, 1, 1), 1.125, tolerance = 1e-3)
   expect_equal(cl_factor(mat, 2), 1.0833, tolerance = 1e-3)
   expect_warning(cl_factor(mat, 3), "no data available for this dev_year, development factor is set to 1")
   })


test_that("generate_pattern works", {
   mat <- matrix(c(1000, 800, 1200, 1200, 900, 1200, 1300, 900, 1200), 3)
   expect_equal(generate_pattern(mat), c(1.1667, 1.0833), tolerance = 1e-3)
   expect_equal(generate_pattern(triangle = matrix(c(1000, 800, 1200, 1200, 900, 1350, 1300, 950, 1400), 3),
                                 volume = 1,
                                 external_pattern = c(1.2, 1.1, 1.05, 1.01),
                                 int2ext_transition = 3),
                c(1.125, 1.0833, 1.05, 1.01), tolerance = 1e-3)

})


test_that("fill_up_triangle works", {
   mat <- matrix(c(1000, 800, 1200, 1200, 900, 1200, 1300, 900, 1200), 3)
   pattern <- c(1.2, 1.1, 1.05, 1.01)
   expect_equal(sum(fill_up_triangle(mat)), 10291.67, tolerance = 1e-1)
   expect_equal(sum(fill_up_triangle(mat, pattern)), 18590.08, tolerance = 1e-1)
})


test_that("result2best_estimate works", {
   paid <- matrix(c(1000, 800, 1200, 1200, 900, 1200, 1300, 900, 1200), 3)
   ultimate <- c(1300, 975, 1516.667)
   filled_triangle <- matrix(c(1000, 800, 1200, 1200, 900, 1400, 1300, 975, 1516.667), 3)
   expect_equal(result2best_estimate(ultimate, paid), c(0, 75, 316.667), tolerance = 1e-1)
   expect_equal(result2best_estimate(filled_triangle, paid), c(0, 75, 316.667), tolerance = 1e-1)
})


test_that("merge_results works", {
   pai <- c(100, 200, 300)
   filled_paid <- matrix(c(70, 150, 220, 90, 180, 270, 100, 200, 300), 3)
   inc <- c(110, 190, 290)
   expect_equal(merge_results(pai, inc, 1, 1), c(105, 195, 295))
   expect_equal(merge_results(pai, inc, c(2,1,0), 1), c(103.333, 195, 290), tolerance = 1e-1)
   expect_equal(merge_results(filled_paid, inc, c(2,1,0), 1), c(103.333, 195, 290), tolerance = 1e-1)
   expect_error(merge_results(pai, inc[1:2], 1, 1), "same number of rows")
   expect_error(merge_results(pai, inc, c(2, 1), 1), "length 1 or number")
   expect_error(merge_results(pai, inc, 1, c(2,1)), "length 1 or number")
})


test_that("compute_small_claims matches the 1.1.1 baseline golden result", {
   first_orig_year <- 2010
   last_orig_year <- 2012
   all_claims_paid <- matrix(c(1000, 800, 1200,
                               200, 100, 0,
                               100, 0, 0), nrow = 3, byrow = TRUE,
                             dimnames = list(as.character(2010:2012),
                                             as.character(2010:2012)))
   all_claims_reserved <- matrix(c(0, 50, 100,
                                   0, 20, 50,
                                   0, 0, 10), nrow = 3, byrow = TRUE,
                                 dimnames = dimnames(all_claims_paid))
   z <- matrix(0, 3, 3, dimnames = dimnames(all_claims_paid))
   indices <- data.frame(Calendar_year = 2000:2030,
                         Index_gross = 0, Index_re = 0, Transition_factor = 1)
   attr(indices, "index_year") <- 2010
   large_claims_list <- data.frame(Claim_id = character(0))
   special_claims <- data.frame(Claim_id = character(0))
   large_claims_results <- list(large_claims_payments = z,
                                large_claims_reserved = z,
                                large_known_annuities_payments = z,
                                large_annuities_reserved = z)
   special_claims_results <- list(special_claims_payments = z,
                                  special_claims_reserved = z,
                                  special_annuities_payments = z,
                                  special_annuities_reserved = z)
   reinsurance <- data.frame(Origin_year = 2010:2012,
                             Quota_share = c(0, 0, 0))

   result <- compute_small_claims(first_orig_year = first_orig_year,
                                  last_orig_year = last_orig_year,
                                  indices = indices,
                                  all_claims_paid = all_claims_paid,
                                  all_claims_reserved = all_claims_reserved,
                                  large_claims_list = large_claims_list,
                                  large_claims_results = large_claims_results,
                                  special_claims = special_claims,
                                  special_claims_results = special_claims_results,
                                  reinsurance = reinsurance)

   expect_identical(golden_hash(result), "2d2af3d739e18b71e79e7bc6af0af92f")
   expect_equal(result$small_claims_payments["2011", "2013"], 243.24324, tolerance = 1e-5)
   expect_equal(result$small_claims_payments["2012", "2013"], 68.44327, tolerance = 1e-5)
})
