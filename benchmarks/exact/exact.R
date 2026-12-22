# Exact expected values of sicr() without random numbers (prototype, not part of the package).
# Without the XL share every layer is linear in the draws: the reserve class of a claim is a Markov chain over
# the pools, an annuity is paid with its survival probability, an IBNR claim copies one of the claims of its
# pool with equal probability. The XL share depends on the whole payment history and still needs the simulation.
#   prepared: result of sicr:::.sicr_prepare()

exact_layers <- function(prepared) {
   claims_count <- prepared$claims_count
   used_columns <- prepared$used_columns
   classes <- prepared$number_of_reserve_classes
   steps <- prepared$known_steps
   table <- prepared$pool_table
   year_cells <- function(year) (year - 1L) * claims_count + seq_len(claims_count)

   # ----- mean payment and transition probabilities per pool -----
   pool <- rep(seq_along(table$size), table$size)
   pool_mean <- function(x) as.vector(rowsum(x, pool)) / table$size
   payment <- pool_mean(table$payment)
   transition <- vapply(seq_len(classes) - 1L, function(class) pool_mean(as.numeric(table$reserve_class == class)),
                        numeric(length(table$size)))

   # ----- mean annuity payments per pool and year since the draw -----
   annuity <- NULL
   if (prepared$include_future_annuities) {
      expected <- prepared$future_annuities_payments * (1 - prepared$future_annuities_probabilities)
      hits <- which(table$annuity_indices > 0)
      rows <- (hits - 1L) %% nrow(table$annuity_indices) + 1L
      annuity <- matrix(0, length(table$size), 130L)
      if (length(hits)) {
         sums <- rowsum(expected[table$annuity_indices[hits], , drop = FALSE], pool[rows])
         annuity[as.integer(rownames(sums)), ] <- sums
      }
      annuity <- annuity / table$size
   }

   # ----- known claims year by year -----
   claim <- active <- future <- matrix(0, claims_count, used_columns)
   state <- matrix(0, claims_count, classes)
   state[cbind(seq_len(claims_count), prepared$initial_reserve_class + 1L)] <- 1
   for (year in seq_len(prepared$end_of_tail)) {
      drawn <- steps$last_draw >= year
      class_0_pool <- steps$class_0_pool[year_cells(year)]
      tail_factor <- steps$tail_factor[year_cells(year)]
      next_state <- matrix(0, claims_count, classes)
      for (first_pool in unique(class_0_pool[drawn])) {
         rows <- which(drawn & class_0_pool == first_pool)
         pools <- first_pool - 1L + seq_len(classes)
         probability <- state[rows, , drop = FALSE]
         claim[rows, year] <- probability %*% payment[pools] * tail_factor[rows] *
            prepared$future_transition_factors[year]
         next_state[rows, ] <- probability %*% transition[pools, , drop = FALSE]
         if (!is.null(annuity)) {
            columns <- year + 0:129
            future[rows, columns] <- future[rows, columns] + probability %*% annuity[pools, , drop = FALSE] *
               (tail_factor[rows] * prepared$annuity_index_ratio[year])
         }
      }
      state <- next_state
   }

   # ----- active annuities -----
   if (prepared$include_active_annuities) {
      plan <- sicr:::.sicr_block_setup(prepared)$active_plan
      expected <- prepared$active_annuities_payments * (1 - prepared$active_annuities_probabilities)
      active[plan$rows, 1:130] <- rowsum(expected, plan$group, reorder = FALSE)[plan$source, ]
   }

   # ----- IBNR claims: mean of the claims in the pool, moved to the origin year -----
   gross <- claim + active + future
   ibnr <- NULL
   if (prepared$include_ibnr) {
      meta <- sicr:::.sicr_ibnr_meta(prepared)
      history_columns <- ncol(prepared$history)
      total <- cbind(prepared$history, gross)
      ibnr <- matrix(0, meta$n_ibnr, 250L)
      origin_years <- prepared$large_claims_list$Origin_year
      for (i in seq_len(meta$n_ibnr)) {
         for (claim_row in meta$pools[[i]]) {
            from <- seq_len(ncol(total))
            to <- from + meta$orig_year_ibnr[i] - origin_years[claim_row]
            keep <- to > history_columns & to <= history_columns + 250L
            from <- from[keep]
            to <- to[keep]
            ibnr[i, to - history_columns] <- ibnr[i, to - history_columns] + total[claim_row, from] *
               meta$factors[to] / meta$factors[from] / length(meta$pools[[i]])
         }
      }
      if (!is.null(meta$lzf_mask)) {ibnr[meta$lzf_mask] <- 0}
   }
   list(claim = claim, active = active, future = future, ibnr = ibnr)
}
