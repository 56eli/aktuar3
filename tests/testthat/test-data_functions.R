library(dplyr)
test_that("reduce_data works", {
   minimal_claims_data_xmpl %>%
      reduce_data(indices_xmpl, 400000) %>%
      pull(Claim_id) %>%
      unique() %>%
      length() %>%
      expect_equal(30)
})


test_that("add_missing_years works", {
   minimal_claims_data_xmpl %>%
      reduce_data(indices_xmpl, 400000) %>%
      add_missing_years(2023) %>%
      NROW() %>%
      expect_equal(662)
})


test_that("add_columns works", {
   data <- minimal_claims_data_xmpl %>%
      reduce_data(indices_xmpl, 400000) %>%
      add_missing_years(2023) %>%
      add_columns()
   data %>% NCOL() %>% expect_equal(19)
   c("Cl_incurred", "Payment_cum", "Entry_an_reserve") %in%
      colnames(data) %>% all() %>% expect_true()
})


test_that("add_indexed_columns works", {
   minimal_claims_data_xmpl %>%
      reduce_data(indices_xmpl, 400000) %>%
      add_missing_years(2023) %>%
      add_columns() %>%
      add_indexed_columns(indices_xmpl) %>%
      NCOL() %>%
      expect_equal(34)
})


test_that("filter_large_claims works", {
   minimal_claims_data_xmpl %>%
      reduce_data(indices_xmpl, 400000) %>%
      add_missing_years(2023) %>%
      add_columns() %>%
      add_indexed_columns(indices_xmpl) %>%
      filter_large_claims(400000, 1989, 3) %>%
      pull(Claim_id) %>%
      unique() %>%
      length() %>%
      expect_equal(19)
})


test_that("add_classes works", {
   minimal_claims_data_xmpl %>%
      reduce_data(indices_xmpl, 400000) %>%
      add_missing_years(2023) %>%
      add_columns() %>%
      add_indexed_columns(indices_xmpl) %>%
      filter_large_claims(400000, 1989, 3) %>%
      add_classes(c(1, 200001, 400001, 700001, 1400001)) %>%
      colnames() %>%
      expect_in(c("Entry_reserve_class"), .)
})


test_that("attach_future_annuities works", {
   data <- minimal_claims_data_xmpl %>%
      reduce_data(indices_xmpl, 400000) %>%
      add_missing_years(2023) %>%
      add_columns() %>%
      add_indexed_columns(indices_xmpl) %>%
      filter_large_claims(400000, 1989, 3) %>%
      add_classes(c(1, 200001, 400001, 700001, 1400001)) %>%
      attach_future_annuities(minimal_pool_of_annuities_xmpl)
      data %>% colnames() %>% expect_in(c("New_annuity_5"), .)
      data %>% select(starts_with("New_Annuity_")) %>% sum() %>% expect_equal(15)
})


test_that("prepare_data works", {
   new_data <- prepare_data(claims_data = minimal_claims_data_xmpl,
                            indices = indices_xmpl,
                            threshold = 400000,
                            first_orig_year = 1989,
                            last_orig_year = 2023,
                            expected_year_of_growing_large = 3,
                            reserve_classes = c(1, 200001, 400001, 700001, 1400001),
                            pool_of_annuities = minimal_pool_of_annuities_xmpl)
   expect_equal(NCOL(new_data), 44)
   expect_equal(NROW(new_data), 469)
   new_data_without_annuities <- prepare_data(claims_data = minimal_claims_data_xmpl,
                            indices = indices_xmpl,
                            threshold = 400000,
                            first_orig_year = 1989,
                            last_orig_year = 2023,
                            expected_year_of_growing_large = 3,
                            reserve_classes = c(1, 200001, 400001, 700001, 1400001))
   expect_equal(NCOL(new_data_without_annuities), 44)
   expect_equal(NROW(new_data_without_annuities), 469)
   expect_equal(sum(new_data_without_annuities$New_Annuity_1), 0)
   expect_equal(new_data_without_annuities[,1:39], new_data[,1:39])

})


test_that("data preparation helpers preserve golden outputs including attributes", {
   reduced <- reduce_data(minimal_claims_data_xmpl, indices_xmpl, 400000)
   missing <- add_missing_years(reduced, 2023)
   expect_identical(golden_hash(missing), "9e2a12154c2579af4b7bae1b4a3363f7")
   expect_identical(names(attributes(missing)), c("row.names", "names", "class"))

   columns <- add_columns(missing)
   expect_identical(golden_hash(columns), "826e078a0aab846f98c2574863d15202")
   expect_identical(names(attributes(columns)), c("names", "row.names", "class"))

   indexed <- add_indexed_columns(columns, indices_xmpl)
   expect_identical(golden_hash(indexed), "b88a61fecc8ea2d673be02560ece61e8")
   expect_identical(names(attributes(indexed)),
                    c("names", "row.names", "class", "index_year"))
   expect_identical(attr(indexed, "index_year"), attr(indices_xmpl, "index_year"))

   set.seed(42)
   shuffled <- missing[sample(nrow(missing)), ]
   expect_identical(add_columns(shuffled), columns)
   expect_identical(add_indexed_columns(add_columns(shuffled), indices_xmpl), indexed)

   prepared <- prepare_data(claims_data = minimal_claims_data_xmpl,
                            indices = indices_xmpl,
                            threshold = 400000,
                            first_orig_year = 1989,
                            last_orig_year = 2023,
                            expected_year_of_growing_large = 3,
                            reserve_classes = c(1, 200001, 400001, 700001, 1400001),
                            pool_of_annuities = minimal_pool_of_annuities_xmpl)
   expect_identical(golden_hash(prepared), "635a7c749c7ab301087b8b86520eb659")
   # duplicate keys stay on the fallback path and duplicate rows as before
   duplicated_rows <- rbind(missing[1, ], missing[1, ], missing[2, ])
   fallback <- add_missing_years(duplicated_rows, 2023)
   expect_equal(sum(fallback$Origin_year == missing$Origin_year[1] &
                       fallback$Claim_id == missing$Claim_id[1] &
                       fallback$Calendar_year == missing$Calendar_year[1]),
                2)
})


test_that("add_missing_years keeps multiple Origin_years per Claim_id distinct", {
   multi_origin <- data.frame(
      Claim_id = c("Claim#1", "Claim#1", "Claim#1"),
      Origin_year = c(2010, 2010, 2012),
      Calendar_year = c(2010, 2011, 2012),
      Cl_payment_cal = c(10, 20, 30),
      Cl_reserve = c(1, 2, 3),
      An_payment_cal = c(0, 0, 0),
      An_reserve = c(0, 0, 0))
   missing <- add_missing_years(multi_origin, 2014)
   expect_identical(golden_hash(missing), "7803fc948e78c51e56eeae717a2cbade")
   expect_equal(nrow(missing), 8)
   expect_equal(missing$Cl_payment_cal[missing$Origin_year == 2010 &
                                         missing$Calendar_year == 2010], 10)
   expect_equal(missing$Cl_payment_cal[missing$Origin_year == 2012 &
                                         missing$Calendar_year == 2012], 30)
   expect_equal(missing$Cl_payment_cal[missing$Origin_year == 2010 &
                                         missing$Calendar_year == 2012], 0)

   columns <- add_columns(missing)
   expect_identical(golden_hash(columns), "b6c16cc92410d7a8d838bd34aa8551e3")
   indexed <- add_indexed_columns(columns, indices_xmpl)
   expect_identical(golden_hash(indexed), "a3bdb2ce2533b8e657175a1964eae26f")
})
