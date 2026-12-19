#!/usr/bin/env Rscript
# Prototyp Issue #18 Punkt 5: blockweise Simulation bekannter Schaeden.
# Nur Messung; das Paket selbst bleibt unveraendert.

args <- commandArgs(trailingOnly = TRUE)
arg <- function(name, default = "") {
   hit <- grep(paste0("^--", name, "="), args, value = TRUE)
   if (length(hit)) sub("^--[^=]+=", "", hit[1]) else default
}
script_start <- Sys.time()
script_cpu_start <- proc.time()
cpu_total <- function() {
   p <- proc.time()
   unname(p[["user.self"]] + p[["sys.self"]])
}
start_loadavg <- strsplit(readLines("/proc/loadavg", warn = FALSE)[1], " ")[[1]][1:3]
start_utc <- format(Sys.time(), tz = "UTC", usetz = TRUE)

lib <- arg("lib")
if (!nzchar(lib)) stop("--lib=<bibliothek> fehlt")
library(sicr, lib.loc = normalizePath(lib, mustWork = TRUE))
source("benchmarks/issue-18/setup.R")

results_path <- "benchmarks/issue-18/results/item5-prototype.txt"
dir.create(dirname(results_path), recursive = TRUE, showWarnings = FALSE)
out <- character()
writeLines(out, results_path)
add_out <- function(...) {
   out <<- c(out, ...)
   writeLines(out, results_path)
}
vmhwm_kb <- function() {
   status <- readLines("/proc/self/status", warn = FALSE)
   hit <- grep("^VmHWM:", status, value = TRUE)
   if (!length(hit)) return(NA_real_)
   as.numeric(sub("^VmHWM:[[:space:]]+([0-9]+).*$", "\\1", hit[1]))
}
mem_limit_kb <- 1200000

proto_simulate <- function(prepared, n, seed, block_size, block_xl = FALSE) {
   progress <- FALSE
   summary <- FALSE
   detailed_export <- FALSE
   claims_count <- prepared$claims_count
   ibnr_count <- prepared$ibnr_count
   hist_dev_years_count <- prepared$hist_dev_years_count
   dev_years_count <- prepared$dev_years_count
   history <- prepared$history
   start_of_tail <- prepared$start_of_tail
   end_of_tail <- prepared$end_of_tail
   number_of_reserve_classes <- prepared$number_of_reserve_classes
   pools_as_matrix <- prepared$pools_as_matrix
   pool_lookup_start <- prepared$pool_lookup_start
   pool_lookup_size <- prepared$pool_lookup_size
   ibnr_list <- prepared$ibnr_list
   ibnr_pools <- prepared$ibnr_pools
   large_claims_list <- prepared$large_claims_list
   first_orig_year <- prepared$first_orig_year
   last_orig_year <- prepared$last_orig_year
   indices <- prepared$indices
   reinsurance <- prepared$reinsurance
   include_active_annuities <- prepared$include_active_annuities
   include_future_annuities <- prepared$include_future_annuities
   include_ibnr <- prepared$include_ibnr
   include_reinsurance <- prepared$include_reinsurance
   active_annuities <- prepared$active_annuities
   active_annuities_payments <- prepared$active_annuities_payments
   active_annuities_probabilities <- prepared$active_annuities_probabilities
   future_annuities_payments <- prepared$future_annuities_payments
   future_annuities_probabilities <- prepared$future_annuities_probabilities
   xl_indices_per_claim <- prepared$xl_indices_per_claim
   ibnr_xl_indices_per_claim <- prepared$ibnr_xl_indices_per_claim
   xl_state <- prepared$xl_state
   future_transition_factors <- prepared$future_transition_factors
   used_columns <- prepared$used_columns
   used_col_seq <- prepared$used_col_seq
   initial_reserve_class <- prepared$initial_reserve_class
   initial_dev_year <- prepared$initial_dev_year
   quota_share_known <- prepared$quota_share_known
   quota_share_ibnr <- prepared$quota_share_ibnr
   year_steps <- prepared$year_steps
   pool_payment <- prepared$pool_payment
   pool_class <- prepared$pool_class
   pool_annuity_indices <- prepared$pool_annuity_indices
   needs_annuity_indices <- include_future_annuities || detailed_export

   ##### ---------- INITIATE ADDITIONAL FUNCTIONS ---------- #####
   sample_next_year <- function(classes_vector_before, dev_year_vector_before) {
      # The pools have been transitioned to a matrix, so the segment of the matrix that belongs to each
      # pool has to be identified via the prepared lookup vectors.
      lookup_dev_year <- pmin(dev_year_vector_before + 1, start_of_tail)
      lookup_index <- (lookup_dev_year - 2) * number_of_reserve_classes +
         classes_vector_before + 1
      # First the starting point of the pool...
      start_of_pool_in_matrix <- pool_lookup_start[lookup_index]
      # then the number of historic observations in the pool.
      sample_sizes <- pool_lookup_size[lookup_index]
      # For each claim a random row of the pool is sampled:
      random_row <- floor(runif(claims_count,
                                1,
                                sample_sizes + 1))

      # initiate result matrix
      result <- matrix(0, nrow = claims_count, ncol = 8)

      # determine claims that have not yet reached the end of tail
      active_claims <- which(dev_year_vector_before + 1 <= end_of_tail)
      result[active_claims, 1:7] <- pools_as_matrix[[2]][start_of_pool_in_matrix[active_claims] - 1 + random_row[active_claims],]
      result[,1] <- result[,1] * tail_factor(dev_year = dev_year_vector_before + 1,
                                             start_of_tail = start_of_tail,
                                             end_of_tail = end_of_tail)
      result[active_claims, 8] <- random_row[active_claims]

      return(result)
   }


   ibnr_sample_cache <- new.env(parent = emptyenv())

   sample_ibnr <- function(gross_result_known_claims) {
      cache <- ibnr_sample_cache
      # Cache metadata derived from the prepared objects; identical() guards
      # invalidate it exactly when an input changes.
      if (!exists("meta_ready", envir = cache, inherits = FALSE) ||
          !identical(cache$ibnr_list, ibnr_list) ||
          !identical(cache$first_orig_year, first_orig_year) ||
          !identical(cache$last_orig_year, last_orig_year) ||
          !identical(cache$hist_dev_years_count, hist_dev_years_count) ||
          !identical(cache$dev_years_count, dev_years_count)) {
         dev_years <- ibnr_list$Dev_year_of_growing_large
         cache$ibnr_list <- ibnr_list
         cache$first_orig_year <- first_orig_year
         cache$last_orig_year <- last_orig_year
         cache$hist_dev_years_count <- hist_dev_years_count
         cache$dev_years_count <- dev_years_count
         cache$n_ibnr <- NROW(ibnr_list)
         cache$orig_year_ibnr <- ibnr_list$Origin_year
         cache$leading_zeros <- ibnr_list$Origin_year - first_orig_year +
            dev_years - 1
         cache$future_cols <- (dev_years_count - 249L):dev_years_count
         cache$future_contig <- identical(
            cache$future_cols,
            seq.int(hist_dev_years_count + 1L, dev_years_count)
         )
         n_future <- length(cache$future_cols)
         leading_zeros <- cache$leading_zeros
         cache$leading_zeros_ok <- is.numeric(leading_zeros) &&
            length(leading_zeros) == cache$n_ibnr &&
            !anyNA(leading_zeros) && all(leading_zeros >= 1) &&
            all(leading_zeros == floor(leading_zeros)) &&
            all(leading_zeros <= dev_years_count)
         cache$lzf_mask <- NULL
         if (isTRUE(cache$leading_zeros_ok)) {
            lzf <- as.integer(pmin(pmax(leading_zeros -
                                           hist_dev_years_count, 0),
                                   n_future))
            if (any(lzf > 0L)) {
               rr <- rep(seq_len(cache$n_ibnr), times = lzf)
               cc <- sequence(lzf)
               cache$lzf_mask <- cbind(rr, cc)
            }
         }
         cache$history_cols <- seq(hist_dev_years_count)
         cache$row_names <- paste0("IBNR", 1:cache$n_ibnr)
         cache$col_names <- first_orig_year:(last_orig_year + 250)
         cache$claims_ready <- FALSE
         cache$meta_ready <- TRUE
      }
      if (!exists("factor_ready", envir = cache, inherits = FALSE) ||
          !identical(cache$indices, indices)) {
         cache$factor_lookup <- FALSE
         ind <- indices
         cy <- ind$Calendar_year
         if (is.numeric(cy) && length(cy) > 0L && !anyNA(cy) &&
             all(is.finite(cy)) && all(cy == floor(cy)) &&
             !anyDuplicated(cy) &&
             is.numeric(ind$Transition_factor) &&
             length(ind$Transition_factor) == length(cy) &&
             is.null(names(ind$Transition_factor))) {
            rng <- range(cy)
            if (length(cy) == rng[2] - rng[1] + 1L) {
               cache$factor_offset <- as.numeric(rng[1])
               cache$factors <- ind$Transition_factor[order(cy)]
               cache$factor_lookup <- TRUE
            }
         }
         cache$indices <- indices
         cache$factor_ready <- TRUE
      }

      # sample indices of historic claims which became large at the same development year as in ibnr_list
      ibnr_indices <- sapply(ibnr_list$Dev_year_of_growing_large,
                             function(year) {
                                sicr:::sample_1(ibnr_pools[[year - 1]], 1)})


      # generating ibnr payments
      shift <- cache$orig_year_ibnr -
         large_claims_list$Origin_year[ibnr_indices]
      ungueltig <- !is.numeric(shift) ||
         length(shift) != NROW(ibnr_list) || anyNA(shift) ||
         any(!is.finite(shift)) || any(shift < 0) ||
         any(shift != floor(shift))
      if (ungueltig) {
         # this function returns the payments vector of a chosen historic ibnr claim (history and sampled future)
         non_vec_history <- function(shift, index) {
            return(c(rep(0, shift),
                     history[index,],
                     gross_result_known_claims[index,])[seq(dev_years_count)])
         }
         vec_history <- Vectorize(non_vec_history,
                                  vectorize.args = c("shift", "index"))
         ibnr_payments <- t(vec_history(shift = shift,
                                        index = ibnr_indices))
      } else {
         n_ibnr <- length(shift)
         ibnr_payments <- matrix(0, nrow = n_ibnr,
                                 ncol = dev_years_count)
         for (i in seq_len(n_ibnr)) {
            s <- shift[[i]]
            idx <- ibnr_indices[[i]]
            if (s < dev_years_count) {
               h_end <- min(dev_years_count, s + hist_dev_years_count)
               if (s + 1L <= h_end) {
                  ibnr_payments[i, (s + 1L):h_end] <-
                     history[idx, seq_len(h_end - s)]
               }
               g_start <- s + hist_dev_years_count + 1L
               if (g_start <= dev_years_count) {
                  ibnr_payments[i, g_start:dev_years_count] <-
                     gross_result_known_claims[idx,
                        seq_len(dev_years_count - g_start + 1L)]
               }
            }
         }
      }
      rownames(ibnr_payments) <- cache$row_names
      colnames(ibnr_payments) <- cache$col_names


      # indexating nonzero matrix cells
      nonzero <- which(ibnr_payments != 0)
      if (length(nonzero) > 0L) {
         ip_nrow <- nrow(ibnr_payments)
         nonzero_col <- (nonzero - 1L) %/% ip_nrow + 1L
         nonzero_row <- (nonzero - 1L) %% ip_nrow + 1L
         new_cal_years <- first_orig_year - 1 + nonzero_col
         original_cal_years <- new_cal_years - shift[nonzero_row]
         use_direct <- isTRUE(cache$factor_lookup) && !ungueltig &&
            is.numeric(first_orig_year) && length(first_orig_year) == 1L &&
            is.finite(first_orig_year) &&
            first_orig_year == floor(first_orig_year)
         if (use_direct) {
            offset <- cache$factor_offset
            factors <- cache$factors
            nf <- length(factors)
            idx_new <- new_cal_years - offset + 1
            idx_old <- original_cal_years - offset + 1
            if (anyNA(idx_new) || anyNA(idx_old) ||
                any(idx_new < 1 | idx_new > nf |
                    idx_old < 1 | idx_old > nf)) {
               use_direct <- FALSE
            } else {
               index_ratio <- factors[idx_new] / factors[idx_old]
            }
         }
         if (use_direct) {
            ibnr_payments[nonzero] <-
               ibnr_payments[nonzero] * index_ratio
         } else {
            ibnr_payments[nonzero] <- apply_index(
               payments = ibnr_payments[nonzero],
               original_cal_years = original_cal_years,
               new_cal_years = new_cal_years,
               indices = indices)
         }
      }

      # setting all payments as small claim to 0
      leading_zeros <- cache$leading_zeros
      future_cols <- cache$future_cols
      ibnr_future_payments <- ibnr_payments[, future_cols, drop = FALSE]
      if (isTRUE(cache$future_contig) && isTRUE(cache$leading_zeros_ok)) {
         ibnr_large_claim_payments <- ibnr_future_payments
         if (!is.null(cache$lzf_mask)) {
            ibnr_large_claim_payments[cache$lzf_mask] <- 0
         }
      } else {
         ibnr_large_claim_payments <- ibnr_payments
         for (current_row in seq(nrow(ibnr_large_claim_payments))) {
            ibnr_large_claim_payments[current_row,
               seq(leading_zeros[current_row])] <- 0
         }
         ibnr_large_claim_payments <-
            ibnr_large_claim_payments[, future_cols, drop = FALSE]
      }


      # generating xl reinsurance share
      if (include_reinsurance) {
         if (!isTRUE(cache$claims_ready)) {
            cache$claims_list <- data.frame(
               Origin_year = cache$orig_year_ibnr,
               Claim_id = cache$row_names
            )
            cache$claims_ready <- TRUE
         }
         ibnr_reinsurance <- xl_cashflow(
            future_payments = ibnr_future_payments,
            # instead of a claims_list, only Origin_year and Claim_id is needed
            claims_list = cache$claims_list,
            history = ibnr_payments[, cache$history_cols, drop = FALSE],
            reinsurance = reinsurance,
            indices = indices,
            xl_indices_per_claim = ibnr_xl_indices_per_claim)
      } else ibnr_reinsurance <- matrix(0, nrow(ibnr_list), 250)

      return(list("ibnr_large_claim_payments" = ibnr_large_claim_payments,
                  "ibnr_reinsurance" = ibnr_reinsurance))
   }


   # Confidence interval
   se <- function(results, alpha = 0.05, reinsurance = FALSE) {
      len <- length(results)
      mean_result <-  mean(results)
      standard_error <- sd(results) / sqrt(len)
      interval <- qnorm(1 - alpha/2) * standard_error
      return(paste0("   (standard error",
                    if (reinsurance) {" (only XL)"},
                    ": ",
                    if (all(mean_result != 0, length(results) > 1)) {
                       paste0(nice_format(standard_error / mean_result * 100), "%")
                    } else {
                       "-"
                    },
                    ")"))
   }


   ##### ---------- INITIATE NECESSARY OBJECTS ---------- #####

   # ----- Objects to save sums over realisations -----
   reinsurance_xl_array <- array(data = 0,
                                 dim = c(claims_count, 250))

   if (include_ibnr) {
      ibnr_array <- ibnr_reinsurance_xl_array <- array(data = 0,
                                                       dim = c(ibnr_count, 250))}


   # ----- results vector to calculate standard error and confidence interval -----
   gross_results <- numeric(n)
   reinsurance_results <- numeric(n)

   claim_realisation <- matrix(0, nrow = claims_count, ncol = used_columns)
   active_realisation <- if (include_active_annuities) {
      matrix(0, nrow = claims_count, ncol = used_columns)
   } else NULL
   future_realisation <- if (include_future_annuities) {
      matrix(0, nrow = claims_count, ncol = used_columns)
   } else NULL
   # XL- und IBNR-Pfade erwarten die volle 250-Spalten-Breite (auch Spalten
   # ausserhalb used_col_seq); ohne diese Pfade genuegt die schmale Breite.
   needs_gross_full <- include_reinsurance || include_ibnr
   gross_realisation <- if (needs_gross_full) {
      matrix(0, nrow = claims_count, ncol = 250)
   } else NULL

   gross_accum <- matrix(0, nrow = claims_count, ncol = used_columns)
   claim_accum <- matrix(0, nrow = claims_count, ncol = used_columns)
   active_accum <- if (include_active_annuities) {
      matrix(0, nrow = claims_count, ncol = used_columns)
   } else NULL
   future_accum <- if (include_future_annuities) {
      matrix(0, nrow = claims_count, ncol = used_columns)
   } else NULL

   tail_years_count <- as.integer(end_of_tail)
   if (include_future_annuities || detailed_export) {
      future_annuities_indices <-
         matrix(0, nrow = claims_count, ncol = 5L * tail_years_count)
   }
   if (detailed_export) {
      detailed_cols <- min(250L, tail_years_count + 1L)
      reserve_class_accum <- matrix(0, nrow = claims_count, ncol = detailed_cols)
      dev_year_accum <- matrix(0, nrow = claims_count, ncol = detailed_cols)
      future_annuities_indices_accum <-
         matrix(0, nrow = claims_count, ncol = 5L * tail_years_count)
      random_sampling_index_accum <-
         matrix(0, nrow = claims_count, ncol = detailed_cols)
   }

   set.seed(seed)


   # ----- progress bar and time stop -----
   if (progress) {start_time <- Sys.time()}



   ##### ---------- SAMPLING ---------- #####
   block_size <- as.integer(block_size)
   if (length(block_size) != 1L || is.na(block_size) || block_size < 1L) {
      stop("block_size must be a positive integer")
   }
   use_block <- block_size > 1L
   use_block_xl <- include_reinsurance && isTRUE(block_xl)
   collect_origin <- isTRUE(getOption("issue18.item5.collect_origin", FALSE))
   if (use_block && is.null(year_steps)) {
      stop("block_size > 1 requires prepared$year_steps")
   }

   # Netto je Origin-Jahr und Realisierung fuer den statistischen Vergleich.
   origin_levels <- sort(unique(large_claims_list$Origin_year))
   n_origin_known <- length(origin_levels)
   known_origin_group <- match(large_claims_list$Origin_year, origin_levels)
   origin_group_labels <- c(as.character(origin_levels),
                            if (include_ibnr) "IBNR" else character(0))
   n_origin_groups <- length(origin_group_labels)
   origin_net_results <- matrix(0, nrow = n, ncol = n_origin_groups)
   colnames(origin_net_results) <- origin_group_labels

   group_sum <- function(M) {
      out <- numeric(n_origin_known)
      if (length(M) == 0L) return(out)
      if (is.null(dim(M))) M <- matrix(M, ncol = 1L)
      rs <- rowsum(M, known_origin_group, reorder = FALSE)
      out[as.integer(rownames(rs))] <- rowSums(rs)
      out
   }

   block_year_steps_cache <- list()
   get_block_year_steps <- function(b) {
      key <- as.character(b)
      cached <- block_year_steps_cache[[key]]
      if (!is.null(cached)) return(cached)
      # Reproduziert die vorberechneten Jahresschritte einmal je Blockgroesse.
      steps <- lapply(year_steps, function(step) {
         lookup_prefix <- rep(step$lookup_prefix, times = b)
         tf <- rep(step$tail_factor, times = b)
         if (isTRUE(step$all_active)) {
            list(lookup_prefix = lookup_prefix, all_active = TRUE,
                 active = NULL, tail_factor = tf)
         } else {
            active_base <- logical(claims_count)
            active_base[step$active] <- TRUE
            list(lookup_prefix = lookup_prefix, all_active = FALSE,
                 active = rep(active_base, times = b), tail_factor = tf)
         }
      })
      block_year_steps_cache[[key]] <<- steps
      steps
   }

   if (use_block) {
      block_max_b <- min(block_size, n)
      block_max_rows <- block_max_b * claims_count
      claim_realisation_block <-
         matrix(0, nrow = block_max_rows, ncol = used_columns)
      if (needs_annuity_indices) {
         future_annuities_indices_block <-
            matrix(0, nrow = block_max_rows, ncol = 5L * tail_years_count)
      }
   }
   if (use_block_xl) {
      block_max_b <- min(block_size, n)
      block_max_rows <- block_max_b * claims_count
      gross_block <- matrix(0, nrow = block_max_rows, ncol = 250L)
      # Zeilenweise identische Historie/Indizes/Zustaende fuer den Block-XL-Lauf.
      row_index <- rep(seq_len(claims_count), times = block_max_b)
      history_block <- history[row_index, , drop = FALSE]
      claims_list_block <- large_claims_list[row_index, , drop = FALSE]
      xl_indices_block <- xl_indices_per_claim[row_index, , drop = FALSE]
      if (is.null(xl_state)) {
         xl_state_block <- NULL
      } else {
         xl_state_block <- lapply(xl_state, function(field) {
            if (is.matrix(field)) {
               field[row_index, , drop = FALSE]
            } else if (length(field) == claims_count) {
               field[row_index]
            } else {
               field
            }
         })
      }
   }

   for (block_start in seq.int(1L, n, by = block_size)) {
      block_end <- min(n, block_start + block_size - 1L)
      b <- block_end - block_start + 1L
      block_rows <- seq_len(b * claims_count)
      realisation_ids <- block_start:block_end

      if (!use_block) {
         # Originalpfad: bei block_size = 1 exakt wie .sicr_simulate.
         current_reserve_class <- initial_reserve_class
         current_dev_year <- initial_dev_year

         # fill up result year by year
         for (year in seq(end_of_tail)) {
            if (is.null(year_steps)) {
               known_claims_one_year <- sample_next_year(classes_vector_before = current_reserve_class,
                                                         dev_year_vector_before = current_dev_year)
               payment <- known_claims_one_year[, 1]
               next_class <- known_claims_one_year[, 2]
               annuity_indices <- known_claims_one_year[, 3:7, drop = FALSE]
               random_index <- known_claims_one_year[, 8]
            } else {
               step <- year_steps[[year]]
               lookup_index <- step$lookup_prefix + current_reserve_class + 1
               start_of_pool_in_matrix <- pool_lookup_start[lookup_index]
               sample_sizes <- pool_lookup_size[lookup_index]
               random_row <- floor(runif(claims_count,
                                         1,
                                         sample_sizes + 1))
               if (step$all_active) {
                  pool_rows <- start_of_pool_in_matrix - 1 + random_row
                  payment <- pool_payment[pool_rows] * step$tail_factor
                  next_class <- pool_class[pool_rows]
                  if (needs_annuity_indices) {
                     annuity_indices <- pool_annuity_indices[pool_rows, , drop = FALSE]
                  }
                  random_index <- random_row
               } else {
                  active_claims <- step$active
                  pool_rows <- start_of_pool_in_matrix[active_claims] - 1 +
                     random_row[active_claims]
                  payment <- numeric(claims_count)
                  payment[active_claims] <- pool_payment[pool_rows]
                  payment <- payment * step$tail_factor
                  next_class <- numeric(claims_count)
                  next_class[active_claims] <- pool_class[pool_rows]
                  if (needs_annuity_indices) {
                     annuity_indices <- matrix(0, nrow = claims_count, ncol = 5)
                     annuity_indices[active_claims, ] <-
                        pool_annuity_indices[pool_rows, , drop = FALSE]
                  }
                  if (detailed_export) {
                     random_index <- numeric(claims_count)
                     random_index[active_claims] <- random_row[active_claims]
                  }
               }
            }

            # cl_payments must be indexed:
            claim_realisation[, year] <-
               payment * future_transition_factors[year]
            if (needs_annuity_indices) {
               future_annuities_indices[, tail_years_count * 0:4 + year] <-
                  annuity_indices
            }
            if (detailed_export) {
               reserve_class_accum[, year] <-
                  reserve_class_accum[, year] + current_reserve_class
               dev_year_accum[, year] <-
                  dev_year_accum[, year] + current_dev_year
               future_annuities_indices_accum[, tail_years_count * 0:4 + year] <-
                  future_annuities_indices_accum[, tail_years_count * 0:4 + year,
                                                 drop = FALSE] +
                  annuity_indices
               random_sampling_index_accum[, year] <-
                  random_sampling_index_accum[, year] + random_index
            }

            # advance development year and reserve class for the next column
            current_dev_year <- current_dev_year + 1
            current_reserve_class <- next_class
         }
         if (detailed_export && end_of_tail + 1L <= 250L) {
            reserve_class_accum[, end_of_tail + 1L] <-
               reserve_class_accum[, end_of_tail + 1L] + current_reserve_class
            dev_year_accum[, end_of_tail + 1L] <-
               dev_year_accum[, end_of_tail + 1L] + current_dev_year
         }
      } else {
         # Blockpfad: alle Realisierungen eines Blocks zusammen durch die Jahre.
         steps <- get_block_year_steps(b)
         current_reserve_class <- rep(initial_reserve_class, times = b)
         current_dev_year <- rep(initial_dev_year, times = b)
         block_width <- b * claims_count

         for (year in seq(end_of_tail)) {
            step <- steps[[year]]
            lookup_index <- step$lookup_prefix + current_reserve_class + 1
            start_of_pool_in_matrix <- pool_lookup_start[lookup_index]
            sample_sizes <- pool_lookup_size[lookup_index]
            random_row <- floor(runif(block_width,
                                      1,
                                      sample_sizes + 1))
            if (isTRUE(step$all_active)) {
               pool_rows <- start_of_pool_in_matrix - 1 + random_row
               payment <- pool_payment[pool_rows] * step$tail_factor
               next_class <- pool_class[pool_rows]
               if (needs_annuity_indices) {
                  annuity_indices <- pool_annuity_indices[pool_rows, , drop = FALSE]
               }
            } else {
               active_claims <- step$active
               pool_rows <- start_of_pool_in_matrix[active_claims] - 1 +
                  random_row[active_claims]
               payment <- numeric(block_width)
               payment[active_claims] <- pool_payment[pool_rows]
               payment <- payment * step$tail_factor
               next_class <- numeric(block_width)
               next_class[active_claims] <- pool_class[pool_rows]
               if (needs_annuity_indices) {
                  annuity_indices <- matrix(0, nrow = block_width, ncol = 5L)
                  annuity_indices[active_claims, ] <-
                     pool_annuity_indices[pool_rows, , drop = FALSE]
               }
            }
            claim_realisation_block[block_rows, year] <-
               payment * future_transition_factors[year]
            if (needs_annuity_indices) {
               future_annuities_indices_block[block_rows,
                  tail_years_count * 0:4 + year] <- annuity_indices
            }
            current_dev_year <- current_dev_year + 1
            current_reserve_class <- next_class
         }
      }

      if (use_block_xl) {
         ibnr_xl_in_block <- numeric(b)
      }

      for (r_in_block in seq_len(b)) {
         realisation <- realisation_ids[r_in_block]
         row_slice <- (r_in_block - 1L) * claims_count + seq_len(claims_count)

         if (use_block) {
            claim_realisation_j <- claim_realisation_block[row_slice, , drop = FALSE]
            if (needs_annuity_indices) {
               future_annuities_indices_j <-
                  future_annuities_indices_block[row_slice, , drop = FALSE]
            }
         } else {
            claim_realisation_j <- claim_realisation
            if (needs_annuity_indices) {
               future_annuities_indices_j <- future_annuities_indices
            }
         }

         if (include_future_annuities) {
            future_realisation[] <- 0
         }

         # roll out active annuities
         if (include_active_annuities) {
            active_realisation[, seq_len(130L)] <-
               roll_out_active_annuities(
                  payments_active_annuities = active_annuities_payments,
                  probs_active_annuities = active_annuities_probabilities,
                  active_annuities = active_annuities,
                  large_claims_list = large_claims_list)
         }

         # roll out future annuities
         if (include_future_annuities) {
            positive_indices <- which(future_annuities_indices_j > 0)
            if (length(positive_indices) > 0L) {
               matrix_nrow <- nrow(future_annuities_indices_j)
               pos_rows <- as.integer((positive_indices - 1L) %% matrix_nrow + 1L)
               pos_cols <- as.integer(
                  (((positive_indices - 1L) %/% matrix_nrow + 1L) - 1L) %%
                     tail_years_count + 1L)
               pos_values <- future_annuities_indices_j[positive_indices]

               use_fast <- is.numeric(last_orig_year) &&
                  length(last_orig_year) == 1L && !is.na(last_orig_year) &&
                  is.finite(last_orig_year) &&
                  is.numeric(start_of_tail) && length(start_of_tail) == 1L &&
                  !is.na(start_of_tail) && is.finite(start_of_tail) &&
                  is.numeric(end_of_tail) && length(end_of_tail) == 1L &&
                  !is.na(end_of_tail) && is.finite(end_of_tail) &&
                  is.numeric(indices$Calendar_year) &&
                  is.numeric(indices$Transition_factor) &&
                  length(indices$Transition_factor) ==
                     length(indices$Calendar_year) &&
                  is.null(names(indices$Transition_factor)) &&
                  is.numeric(large_claims_list$Dev_year_since_large)
               if (use_fast) {
                  cal_years <- indices$Calendar_year
                  orig_match <- match(last_orig_year, cal_years)
                  needed_cols <- sort(unique(pos_cols))
                  new_match <- match(last_orig_year + needed_cols, cal_years)
                  if (!anyNA(orig_match) && !anyNA(new_match)) {
                     factors <- indices$Transition_factor
                     ratio <- rep(NA_real_, max(needed_cols))
                     ratio[needed_cols] <-
                        factors[new_match] / factors[orig_match]
                     dev_years <-
                        large_claims_list$Dev_year_since_large[pos_rows] +
                        pos_cols
                     tf <- tail_factor(dev_year = dev_years,
                                       start_of_tail = start_of_tail,
                                       end_of_tail = end_of_tail)
                     for (i in seq_along(pos_rows)) {
                        current_row <- pos_rows[i]
                        current_column <- pos_cols[i]
                        index <- pos_values[i]
                        future_realisation[current_row, current_column:(current_column + 129)] <-
                           future_realisation[current_row, current_column:(current_column + 129)] +
                           roll_out_annuity(future_annuities_payments[index,],
                                            future_annuities_probabilities[index,]) *
                           ratio[current_column] *
                           tf[i]
                     }
                  } else {
                     use_fast <- FALSE
                  }
               }
               if (!use_fast) {
                  for (i in seq_along(pos_rows)) {
                     current_row <- pos_rows[i]
                     current_column <- pos_cols[i]
                     index <- pos_values[i]
                     future_realisation[current_row, current_column:(current_column + 129)] <-
                        future_realisation[current_row, current_column:(current_column + 129)] +
                        apply_index(roll_out_annuity(future_annuities_payments[index,],
                                                     future_annuities_probabilities[index,]),
                                    last_orig_year,
                                    last_orig_year + current_column,
                                    indices) *
                        tail_factor(dev_year = large_claims_list$Dev_year_since_large[current_row] + current_column,
                                    start_of_tail,
                                    end_of_tail)
                  }
               }
            }
         }

         # sum up claims' and annuities' payments (gleiche Additionsreihenfolge)
         gross_used <- claim_realisation_j +
            (if (include_active_annuities) active_realisation else 0)
         gross_used <- gross_used +
            (if (include_future_annuities) future_realisation else 0)
         if (needs_gross_full) {
            gross_realisation[, used_col_seq] <- gross_used
         }

         # add result to accumulators
         gross_accum <- gross_accum + gross_used
         claim_accum <- claim_accum + claim_realisation_j
         if (include_active_annuities) {
            active_accum <- active_accum + active_realisation
         }
         if (include_future_annuities) {
            future_accum <- future_accum + future_realisation
         }

         # predict reinsurance xl share
         if (include_reinsurance && !use_block_xl) {
            reinsurance_xl_realisation <-
               sicr:::.xl_cashflow_internal(future_payments = gross_realisation,
                                            claims_list = large_claims_list,
                                            history = history,
                                            reinsurance = reinsurance,
                                            xl_indices_per_claim = xl_indices_per_claim,
                                            output = "future",
                                            xl_state = xl_state)
            reinsurance_xl_array <- reinsurance_xl_array + reinsurance_xl_realisation
         }
         if (use_block_xl) {
            gross_block[row_slice, used_col_seq] <- gross_used
         }

         ### predict ibnr
         if (include_ibnr) {
            ibnr_realisation <- sample_ibnr(gross_realisation)
            ibnr_array <- ibnr_array + ibnr_realisation[[1]]
            if (include_reinsurance) {
               ibnr_reinsurance_xl_array <-
                  ibnr_reinsurance_xl_array + ibnr_realisation[[2]]
            }
         }

         ### add results to vectors for confidence intervals
         gross_results[realisation] <-
            sum(gross_used) +
            if (include_ibnr) {sum(ibnr_realisation[[1]])} else {0}

         if (collect_origin) {
            origin_gross <- c(group_sum(gross_used),
                              if (include_ibnr) 0 else numeric(0))
            if (include_ibnr) {
               origin_gross[n_origin_groups] <-
                  origin_gross[n_origin_groups] + sum(ibnr_realisation[[1]])
            }
            origin_net_results[realisation, ] <- origin_gross
         }

         if (include_reinsurance && !use_block_xl) {
            reinsurance_results[realisation] <-
               sum(reinsurance_xl_realisation) +
               if (include_ibnr) {sum(ibnr_realisation[[2]])} else {0}
            if (collect_origin) {
               origin_xl <- c(group_sum(reinsurance_xl_realisation),
                              if (include_ibnr) 0 else numeric(0))
               if (include_ibnr) {
                  origin_xl[n_origin_groups] <-
                     origin_xl[n_origin_groups] + sum(ibnr_realisation[[2]])
               }
               origin_net_results[realisation, ] <-
                  origin_net_results[realisation, ] - origin_xl
            }
         } else if (use_block_xl) {
            ibnr_xl_in_block[r_in_block] <-
               if (include_ibnr) sum(ibnr_realisation[[2]]) else 0
            if (collect_origin && include_ibnr) {
               origin_net_results[realisation, n_origin_groups] <-
                  origin_net_results[realisation, n_origin_groups] -
                  ibnr_xl_in_block[r_in_block]
            }
         }
      }

      if (use_block_xl) {
         if (b < block_max_b) {
            gross_block[(b * claims_count + 1L):(block_max_b * claims_count), ] <- 0
         }
         reinsurance_xl_block <-
            sicr:::.xl_cashflow_internal(future_payments = gross_block,
                                         claims_list = claims_list_block,
                                         history = history_block,
                                         reinsurance = reinsurance,
                                         xl_indices_per_claim = xl_indices_block,
                                         output = "future",
                                         xl_state = xl_state_block)
         for (r_in_block in seq_len(b)) {
            realisation <- realisation_ids[r_in_block]
            row_slice <- (r_in_block - 1L) * claims_count + seq_len(claims_count)
            xl_realisation <- reinsurance_xl_block[row_slice, , drop = FALSE]
            reinsurance_xl_array <- reinsurance_xl_array + xl_realisation
            reinsurance_results[realisation] <-
               sum(xl_realisation) + ibnr_xl_in_block[r_in_block]
            if (collect_origin) {
               origin_xl <- group_sum(xl_realisation)
               origin_net_results[realisation, seq_len(n_origin_known)] <-
                  origin_net_results[realisation, seq_len(n_origin_known)] - origin_xl
            }
         }
      }
   } ##### ----- END OF SAMPLING ----- #####



   # calculate mean over all realisations
   gross_accum <- gross_accum / n
   claim_accum <- claim_accum / n
   if (include_active_annuities) {
      active_accum <- active_accum / n
   }
   if (include_future_annuities) {
      future_accum <- future_accum / n
   }
   if (detailed_export) {
      reserve_class_accum <- reserve_class_accum / n
      dev_year_accum <- dev_year_accum / n
      future_annuities_indices_accum <- future_annuities_indices_accum / n
      random_sampling_index_accum <- random_sampling_index_accum / n
   }
   if (include_reinsurance) {reinsurance_xl_array <- reinsurance_xl_array / n}
   if (include_ibnr) {
      ibnr_array <- ibnr_array / n
      ibnr_reinsurance_xl_array <- ibnr_reinsurance_xl_array / n}


   ##### ----- GENERATE OUTPUT ----- #####
   layer_names <- c("Gross_sum",
                    "Reinsurance_sum",
                    "Claim_payments",
                    "Active_annuities_payments",
                    "Future_annuities_payments",
                    "Reinsurance_xl",
                    "Reinsurance_quota_share",
                    "Reserve_class",
                    "Dev_year",
                    "Future_annuities_index1",
                    "Future_annuities_index2",
                    "Future_annuities_index3",
                    "Future_annuities_index4",
                    "Future_annuities_index5",
                    "Random_sampling_index")
   output_dim <- if (detailed_export) 15L else 7L
   output <- array(data = 0,
                   dim = c(claims_count + ibnr_count,
                           250,
                           output_dim),
                   dimnames = list(c(large_claims_list$Claim_id,
                                     if(include_ibnr) {paste0("IBNR", 1:ibnr_count)} else {c()}),
                                   (last_orig_year + 1):(last_orig_year + 250),
                                   layer_names[seq_len(output_dim)]))

   # Output is an array containing the following matrices:
   #  1. gross sum
   #  2. reinsurance sum
   #  3. claim payments
   #  4. active annuities' payments
   #  5. future annuities' payments
   #  6. reinsurance xl
   #  7. reinsurance quota share
   # from here on the arrays are only returned if detailled output has been chosen
   #  8. reserve classes
   #  9. development years
   #  10. future annuities indices 1
   #  11. future annuities indices 2
   #  12. future annuities indices 3
   #  13. future annuities indices 4
   #  14. future annuities indices 5
   #  15. random index of the sample matrix

   #  Each matrix has one row per active claim and below that one row per expected ibnr claim named IBNR1...IBNRn
   #  Each matrix has 250 columns for future years
   output[1:claims_count, used_col_seq, 1] <- gross_accum
   output[1:claims_count, used_col_seq, 3] <- claim_accum
   if (include_active_annuities) {
      output[1:claims_count, used_col_seq, 4] <- active_accum
   }
   if (include_future_annuities) {
      output[1:claims_count, used_col_seq, 5] <- future_accum
   }
   if (detailed_export) {
      detailed_col_seq <- seq_len(detailed_cols)
      output[1:claims_count, detailed_col_seq, 8] <- reserve_class_accum
      output[1:claims_count, detailed_col_seq, 9] <- dev_year_accum
      if (tail_years_count > 0L) {
         tail_cols <- seq_len(tail_years_count)
         for (layer in 1:5) {
            output[1:claims_count, tail_cols, 9L + layer] <-
               future_annuities_indices_accum[
                  , (layer - 1L) * tail_years_count + tail_cols,
                  drop = FALSE]
         }
      }
      output[1:claims_count, detailed_col_seq, 15] <-
         random_sampling_index_accum
   }
   if (include_ibnr) {
      ibnr_rows <- seq(claims_count + 1, claims_count + ibnr_count)
      output[ibnr_rows, , 1] <- ibnr_array
      if (include_reinsurance) {
         ibnr_quota <- ibnr_array * quota_share_ibnr
         output[ibnr_rows, , 6] <- ibnr_reinsurance_xl_array
         output[ibnr_rows, , 7] <- ibnr_quota
         output[ibnr_rows, , 2] <- ibnr_reinsurance_xl_array + ibnr_quota
      }
   }
   if (include_reinsurance) {
      # XL-Schicht fuer bekannte Zeilen voll zuweisen, weil der
      # Referenz-Fallback nicht-finite Werte auch ausserhalb used_col_seq
      # weiterfuehrt (z. B. NA-Transition_factor).
      output[1:claims_count, , 6] <- reinsurance_xl_array
      quota_known_fast <- is.numeric(quota_share_known) &&
         length(quota_share_known) == claims_count &&
         !anyNA(quota_share_known) &&
         all(is.finite(quota_share_known)) &&
         all(quota_share_known >= 0) &&
         all(1 / quota_share_known > 0)
      if (quota_known_fast) {
         known_quota_used <- gross_accum * quota_share_known
         output[1:claims_count, used_col_seq, 7] <- known_quota_used
         known_quota <- matrix(0, nrow = claims_count, ncol = 250)
         known_quota[, used_col_seq] <- known_quota_used
      } else {
         # Exakte volle Rechnung fuer nicht-finite/negative Quota_share
         # (NA/NaN/-0 ausserhalb used_col_seq).
         known_gross_full <- matrix(0, nrow = claims_count, ncol = 250)
         known_gross_full[, used_col_seq] <- gross_accum
         known_quota <- known_gross_full * quota_share_known
         output[1:claims_count, , 7] <- known_quota
      }
      output[1:claims_count, , 2] <- reinsurance_xl_array + known_quota
   }


   ##### ---- WRITE SUMMARY TO CONSOLE ----- #####
   # Simulation time
   if (summary) {
      if (progress) {cat(paste0(" \n \n Simulation time: ", nice_format(Sys.time() - start_time)))}
      cat(paste0("\n \n Gross Best Estimate: ",
                 nice_format(sum(output[,, "Gross_sum"])), se(gross_results),
                 "\n           ...Known claims ",
                 nice_format(sum(output[1:claims_count, , "Gross_sum"]))))

      if (any(include_active_annuities, include_future_annuities)) {
         cat(paste0(
            "\n                     ...Claims ",
            nice_format(sum(output[1:claims_count, , "Claim_payments"])),
            "\n                     ...Active annuities ",
            nice_format(sum(output[1:claims_count, , "Active_annuities_payments"])),
            "\n                     ...Future annuities ",
            nice_format(sum(output[1:claims_count, , "Future_annuities_payments"]))
         ))
      }

      cat(paste0(
         "\n           ...IBNR ",
         nice_format(if (include_ibnr) {sum(output[ibnr_rows, , "Gross_sum"])} else {0})
      ))

      if (include_reinsurance) {
         cat(paste0(
            "\n \n Reinsurance Best Estimate: ",
            nice_format(sum(output[,, "Reinsurance_sum"])), se(reinsurance_results, reinsurance = TRUE),
            "\n           ...Known Claims ",
            nice_format(sum(output[1:claims_count, , "Reinsurance_sum"])),
            "\n                     ...XL ",
            nice_format(sum(output[1:claims_count, , "Reinsurance_xl"])),
            "\n                     ...Quota Share ",
            nice_format(sum(output[1:claims_count, , "Reinsurance_quota_share"])),
            "\n           ...IBNR ",
            nice_format(if (include_ibnr) {sum(output[ibnr_rows, , "Reinsurance_sum"])} else {0}),
            "\n                     ...XL ",
            nice_format(if (include_ibnr) {sum(output[ibnr_rows, , "Reinsurance_xl"])} else {0}),
            "\n                     ...Quota Share ",
            nice_format(if (include_ibnr) {sum(output[ibnr_rows, , "Reinsurance_quota_share"])} else {0})
         ))
      }
   }

   # the matrices 8 to 15 of the output array help understanding the results in detail but may be
   # confusing for standard users, so they are not returned by default
   attr(output, "ibnr_list") <- ibnr_list
   list(
      sim_result = output,
      gross_results = gross_results,
      reinsurance_results = reinsurance_results,
      origin_year_net_results =
         if (collect_origin) origin_net_results else NULL,
      origin_year_labels = origin_group_labels
   )

}

# ---- Vorbereitung wie in sicr() ----
prepare_from_args <- function(a) {
   sicr:::.sicr_prepare(
      large_claims_list = a$large_claims_list,
      first_orig_year = a$first_orig_year,
      last_orig_year = a$last_orig_year,
      pools = a$pools,
      indices = a$indices,
      history = a$history,
      exposure = a$exposure,
      years_for_ibnr_pools = a$years_for_ibnr_pools,
      active_annuities = a$active_annuities,
      age_shift = a$age_shift,
      mortality = a$mortality,
      reinsurance = a$reinsurance,
      condition_call = sys.call()
   )
}

add_out(c(
   "Issue #18 item 5 prototype: blocked simulation of known claims",
   paste0("R version: ", R.version.string),
   paste0("Date (UTC): ", start_utc),
   paste0("Load average start: ", paste(start_loadavg, collapse = " ")),
   ""
))

prepared_full <- prepare_from_args(full_args)
prepared_noann <- prepare_from_args(noann_args)
# Grosse Setup-Objekte freigeben; prepared_* haelt alles Benoetigte.
rm(extended_claims_data, extended_minimal_data, pools, pools_minimal,
   large_claims_list, large_claims_list_minimal, history,
   indexed_full, indexed_minimal, filtered_full, filtered_minimal,
   classified_full, classified_minimal, full_args, minimal_args,
   noann_args, minimal_small_args, payments_active, payments_pool_future,
   probs_active, rolled_random, future_payments, scenarios)
invisible(gc(FALSE))

# ---- 1) Identitaet block_size = 1 ----
identity_rows <- character()
for (nm in c("full", "noann")) {
   prepared <- if (nm == "full") prepared_full else prepared_noann
   ref <- sicr:::.sicr_simulate(prepared, 20L, 12345L, FALSE, FALSE, FALSE)
   got <- proto_simulate(prepared, 20L, 12345L, 1L, block_xl = FALSE)$sim_result
   if (!identical(got, ref)) {
      cat("IDENTITY FAILED", nm, "\n")
      stop(paste("IDENTITY FAILED for", nm))
   }
   line <- paste0("IDENTITY OK ", nm, " (n=20, seed=12345, block_size=1)")
   cat(line, "\n")
   identity_rows <- c(identity_rows, line)
}
add_out(c("IDENTITY CHECK", identity_rows, ""))

# ---- 2) Zeilenunabhaengigkeit von block_xl = TRUE ----
block_xl_rows <- character()
for (nm in c("full", "noann")) {
   prepared <- if (nm == "full") prepared_full else prepared_noann
   for (B_check in 10L) {
      res_f <- proto_simulate(prepared, 20L, 12345L, B_check, block_xl = FALSE)
      res_t <- proto_simulate(prepared, 20L, 12345L, B_check, block_xl = TRUE)
      a <- res_f$reinsurance_results
      b <- res_t$reinsurance_results
      absd <- abs(a - b)
      scale <- pmax(abs(a), abs(b))
      rel <- ifelse(scale == 0, absd, absd / scale)
      worst_rel <- max(rel, na.rm = TRUE)
      gross_same <- identical(res_f$gross_results, res_t$gross_results)
      ok <- is.finite(worst_rel) && worst_rel <= 1e-10 && isTRUE(gross_same)
      line <- sprintf("block_xl row independence %-5s n=20 B=%-2d max_rel_xl=%.3g gross_identical=%s %s",
                      nm, B_check, worst_rel, gross_same, if (ok) "OK" else "FAIL")
      cat(line, "\n")
      block_xl_rows <- c(block_xl_rows, line)
      if (!ok) stop(line)
   }
}
add_out(c("BLOCK_XL ROW INDEPENDENCE", block_xl_rows, ""))
skipped_notes <- c(
   "B50_xlTRUE skipped: stacking B=50 (39,400 rows x 285 indices plus XL temporaries) exceeded practical memory/time; probe B=20 at n=50 already hit VmHWM 665 MB, so block_xl is kept at B=10 under the 1.2 GB limit."
)
add_out(c("SKIPPED VARIANTS", skipped_notes, ""))
rm(ref, got, res_f, res_t)
invisible(gc(FALSE))

# ---- 3) Laufzeitmessung n = 200 ----
variant_funs <- list(
   package = function(prep, n, seed)
      sicr:::.sicr_simulate(prep, n, seed, FALSE, FALSE, FALSE),
   B10_xlFALSE = function(prep, n, seed)
      proto_simulate(prep, n, seed, 10L, block_xl = FALSE),
   B10_xlTRUE = function(prep, n, seed)
      proto_simulate(prep, n, seed, 10L, block_xl = TRUE),
   B50_xlFALSE = function(prep, n, seed)
      proto_simulate(prep, n, seed, 50L, block_xl = FALSE)
)

run_timing <- function(label, prepared, n, variants, rounds = 3L) {
   rows <- list()
   for (round in seq_len(rounds)) {
      ord <- if (round %% 2L == 1L) names(variants) else rev(names(variants))
      for (v in ord) {
         invisible(gc(FALSE))
         tm <- system.time(variants[[v]](prepared, n, 12345L))
         cpu <- unname(tm[["user.self"]] + tm[["sys.self"]])
         elapsed <- unname(tm[["elapsed"]])
         peak <- vmhwm_kb()
         if (!is.na(peak) && peak > mem_limit_kb) {
            stop(sprintf("VmHWM %.0f kB > 1.2 GB in %s / %s", peak, label, v))
         }
         rows[[length(rows) + 1L]] <- data.frame(
            scenario = label, variant = v, round = round,
            cpu = cpu, elapsed = elapsed, vmhwm_kb = peak,
            stringsAsFactors = FALSE)
      }
   }
   do.call(rbind, rows)
}

summarise_timing <- function(d, variant_order) {
   rows <- list()
   for (sc in unique(d$scenario)) {
      for (v in variant_order) {
         x <- d[d$scenario == sc & d$variant == v, , drop = FALSE]
         if (!nrow(x)) next
         rows[[length(rows) + 1L]] <- data.frame(
            scenario = sc, variant = v,
            cpu_median = median(x$cpu), cpu_min = min(x$cpu),
            elapsed_median = median(x$elapsed),
            vmhwm_kb = max(x$vmhwm_kb, na.rm = TRUE),
            stringsAsFactors = FALSE)
      }
   }
   do.call(rbind, rows)
}

format_timing_summary <- function(s) {
   lines <- sprintf("%-14s %-14s %9s %9s %9s %11s",
                    "scenario", "variant", "CPU_med_s", "CPU_min_s",
                    "wall_med_s", "VmHWM_kB")
   for (i in seq_len(nrow(s))) {
      lines <- c(lines, sprintf("%-14s %-14s %9.3f %9.3f %9.3f %11.0f",
                                s$scenario[i], s$variant[i],
                                s$cpu_median[i], s$cpu_min[i],
                                s$elapsed_median[i], s$vmhwm_kb[i]))
   }
   lines
}

variant_order <- names(variant_funs)
timing_full <- run_timing("full_n200", prepared_full, 200L, variant_funs, 3L)
timing_noann <- run_timing("noann_n200", prepared_noann, 200L, variant_funs, 3L)
timing_raw <- rbind(timing_full, timing_noann)
timing_sum <- summarise_timing(timing_raw, variant_order)
rm(prepared_noann, timing_noann)
invisible(gc(FALSE))
add_out(c(
   "TIMING n=200 (CPU = user+sys, median of 3 alternating rounds; simulate call only)",
   format_timing_summary(timing_sum),
   ""
))
add_out(c(
   "TIMING RAW n=200",
   sprintf("%-14s %-14s %5s %9s %9s %11s",
           "scenario", "variant", "round", "cpu_s", "wall_s", "VmHWM_kB"),
   with(timing_raw, sprintf("%-14s %-14s %5d %9.3f %9.3f %11.0f",
                            scenario, variant, round, cpu, elapsed, vmhwm_kb)),
   ""
))

full_sum <- timing_sum[timing_sum$scenario == "full_n200", , drop = FALSE]
proto_rows <- full_sum[full_sum$variant != "package", , drop = FALSE]
best_idx <- which.min(proto_rows$cpu_median)
best_variant_name <- proto_rows$variant[best_idx]

elapsed_so_far <- as.numeric(difftime(Sys.time(), script_start, units = "secs"))
wall_ref <- full_sum$elapsed_median[full_sum$variant == "package"]
wall_proto_all <- sum(full_sum$elapsed_median[full_sum$variant != "package"])
wall_best <- full_sum$elapsed_median[full_sum$variant == best_variant_name]
budget_seconds <- 2100
hard_budget_seconds <- 2300
est_stat_2000 <- 1.1 * 5 * (2000 / 200) * (wall_ref + wall_proto_all)
est_n1000 <- 1.1 * 3 * (1000 / 200) * (wall_ref + wall_best)

stat_n <- 2000L
planned_n1000 <- TRUE
drop_notes <- character()
if (elapsed_so_far + est_stat_2000 + est_n1000 > budget_seconds) {
   planned_n1000 <- FALSE
}
if (elapsed_so_far + est_stat_2000 > budget_seconds) {
   stat_n <- 1000L
   drop_notes <- c(drop_notes,
      sprintf("Statistical runs reduced to n=%d (budget estimate %.0f s at n=2000).",
              stat_n, est_stat_2000))
}
if (!planned_n1000) {
   drop_notes <- c(drop_notes,
      sprintf("n=1000 timing dropped by budget estimate (wall elapsed %.0f + est stat %.0f + est n1000 %.0f > %.0f s).",
              elapsed_so_far, est_stat_2000, est_n1000, budget_seconds))
}
add_out(c(
   sprintf("Budget decision: stat_n=%d, n1000 planned=%s, best_variant=%s",
           stat_n, planned_n1000, best_variant_name),
   sprintf("Budget estimates (wall s): elapsed=%.0f, stat@2000=%.0f, n1000=%.0f",
           elapsed_so_far, est_stat_2000, est_n1000),
   ""
))

# ---- 4) Statistischer Vergleich (full_args) ----
collect_stats <- function(prepared, n, seed, block_size, block_xl = FALSE) {
   old_opt <- options(issue18.item5.collect_origin = TRUE)
   on.exit(options(old_opt), add = TRUE)
   res <- proto_simulate(prepared, n, seed, block_size, block_xl = block_xl)
   vals <- cbind(gross = res$gross_results,
                 xl = res$reinsurance_results,
                 net = res$gross_results - res$reinsurance_results,
                 res$origin_year_net_results)
   colnames(vals) <- c("gross", "xl", "net", res$origin_year_labels)
   vals
}

add_out(c(
   sprintf("STATISTICAL CHECK full_args n=%d (reference seeds 1..5, variants seeds 101..105)", stat_n),
   ""
))

ref_runs <- vector("list", 5L)
for (i in seq_len(5L)) {
   invisible(gc(FALSE))
   ref_runs[[i]] <- collect_stats(prepared_full, stat_n, i, 1L, FALSE)
}
ref_vals <- do.call(rbind, ref_runs)
rm(ref_runs)

compare_stats <- function(ref_vals, var_vals) {
   mn_ref <- colMeans(ref_vals)
   mn_var <- colMeans(var_vals)
   se_ref <- apply(ref_vals, 2L, sd) / sqrt(nrow(ref_vals))
   se_var <- apply(var_vals, 2L, sd) / sqrt(nrow(var_vals))
   diff <- mn_var - mn_ref
   rel <- ifelse(mn_ref != 0, diff / mn_ref, NA_real_)
   denom <- sqrt(se_ref^2 + se_var^2)
   z <- ifelse(denom > 0, diff / denom,
               ifelse(diff == 0, 0, sign(diff) * Inf))
   data.frame(metric = colnames(ref_vals),
              mean_ref = unname(mn_ref), mean_var = unname(mn_var),
              rel_diff = unname(rel), z = unname(z),
              flag = ifelse(abs(z) > 3, "FLAG", ""),
              stringsAsFactors = FALSE)
}

stat_variants <- list(
   B10_xlFALSE = list(B = 10L, block_xl = FALSE),
   B10_xlTRUE  = list(B = 10L, block_xl = TRUE),
   B50_xlFALSE = list(B = 50L, block_xl = FALSE)
)

for (vn in names(stat_variants)) {
   pars <- stat_variants[[vn]]
   var_runs <- vector("list", 5L)
   for (i in seq_along(101:105)) {
      invisible(gc(FALSE))
      var_runs[[i]] <- collect_stats(prepared_full, stat_n, 100L + i,
                                     pars$B, pars$block_xl)
   }
   var_vals <- do.call(rbind, var_runs)
   rm(var_runs)
   cmp <- compare_stats(ref_vals, var_vals)
   lines <- c(
      sprintf("VARIANT %s (B=%d, block_xl=%s, n=%d)", vn, pars$B,
              pars$block_xl, stat_n),
      sprintf("%-10s %14s %14s %12s %9s %s",
              "metric", "mean_ref", "mean_var", "rel_diff", "z", "flag"))
   for (i in seq_len(nrow(cmp))) {
      lines <- c(lines, sprintf("%-10s %14.6g %14.6g %12.4g %9.3f %s",
                                cmp$metric[i], cmp$mean_ref[i], cmp$mean_var[i],
                                cmp$rel_diff[i], cmp$z[i], cmp$flag[i]))
   }
   nflag <- sum(cmp$flag != "")
   lines <- c(lines, sprintf("Flagged |z|>3: %d", nflag), "")
   add_out(lines)
}
rm(ref_vals)

# ---- 5) Optional n = 1000 mit bester Variante ----
if (planned_n1000) {
   elapsed_now <- as.numeric(difftime(Sys.time(), script_start, units = "secs"))
   est_n1000_now <- 1.1 * 3 * (1000 / 200) * (wall_ref + wall_best)
   if (elapsed_now + est_n1000_now <= hard_budget_seconds) {
      vars_1000 <- variant_funs[c("package", best_variant_name)]
      timing_1000_raw <- run_timing("full_n1000", prepared_full, 1000L,
                                    vars_1000, 3L)
      timing_1000_sum <- summarise_timing(timing_1000_raw, names(vars_1000))
      add_out(c(
         "TIMING n=1000 full_args (beste Proto-Variante)",
         format_timing_summary(timing_1000_sum),
         "",
         "TIMING RAW n=1000",
         sprintf("%-14s %-14s %5s %9s %9s %11s",
                 "scenario", "variant", "round", "cpu_s", "wall_s", "VmHWM_kB"),
         with(timing_1000_raw, sprintf("%-14s %-14s %5d %9.3f %9.3f %11.0f",
                                       scenario, variant, round, cpu, elapsed,
                                       vmhwm_kb)),
         ""
      ))
      rm(timing_1000_raw)
   } else {
      drop_notes <- c(drop_notes,
         sprintf("n=1000 timing skipped after stats (wall elapsed %.0f + est %.0f > %.0f s).",
                 elapsed_now, est_n1000_now, hard_budget_seconds))
   }
}

# ---- Abschluss / Umgebung ----
end_loadavg <- strsplit(readLines("/proc/loadavg", warn = FALSE)[1], " ")[[1]][1:3]
end_utc <- format(Sys.time(), tz = "UTC", usetz = TRUE)
elapsed_total <- as.numeric(difftime(Sys.time(), script_start, units = "secs"))
peak_kb <- vmhwm_kb()
add_out(c(
   "ENVIRONMENT / END",
   paste0("Date end (UTC): ", end_utc),
   paste0("Load average end: ", paste(end_loadavg, collapse = " ")),
   sprintf("Peak memory (VmHWM): %.0f kB (%.3f GiB); limit 1.2 GB (%d kB): %s",
           peak_kb, peak_kb / 1024^2, mem_limit_kb,
           if (!is.na(peak_kb) && peak_kb <= mem_limit_kb) "OK" else "EXCEEDED"),
   sprintf("Total script elapsed: %.1f s", elapsed_total),
   sprintf("Total script CPU (user+sys): %.1f s", cpu_total() -
              unname(script_cpu_start[["user.self"]] + script_cpu_start[["sys.self"]])),
   "Skipped/warnings:",
   skipped_notes,
   if (length(drop_notes)) c("Dropped by budget:", drop_notes) else "Dropped by budget: none",
   ""
))
cat("DONE\n")
