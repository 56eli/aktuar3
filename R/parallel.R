##### ---------- PARALLEL SIMULATION (cores > 1) ---------- #####
# sicr(): the n realisations are split into a fixed number of blocks, each with its own random stream
# (L'Ecuyer-CMRG). The blocks run on the cores and their sums are added in block order, so the result
# depends on seed and n only, never on the number of cores. It differs from cores = 1, which draws all
# realisations from one stream, but both converge to the same values for larger n.
# sicr_series(): every realisation sets its own seed, so the realisations are split over the cores and
# the result is identical to cores = 1.

# number of blocks for sicr(): enough to keep up to 32 cores busy, independent of the cores used
.parallel_block_count <- 32L


# check the cores argument
.check_cores <- function(cores) {
   if (!is.numeric(cores) || length(cores) != 1L || !is.finite(cores) || cores < 1 ||
       cores != floor(cores)) {
      stop("cores must be one whole number >= 1")
   }
   as.integer(cores)
}


# realisations per block: k nearly equal sizes that add up to n
.block_sizes <- function(n, k) {
   k <- min(n, k)
   as.integer(diff(round(seq(0, n, length.out = k + 1L))))
}


# one independent random stream per block, all derived from seed
.rng_streams <- function(seed, count) {
   set.seed(seed, kind = "L'Ecuyer-CMRG")
   streams <- vector("list", count)
   streams[[1]] <- get(".Random.seed", envir = globalenv())
   if (count > 1L) {
      for (i in 2:count) {streams[[i]] <- parallel::nextRNGStream(streams[[i - 1L]])}
   }
   streams
}


# one block of sicr() realisations (runs on a worker)
.sicr_run_block <- function(block, prepared, block_sizes, streams, plan) {
   assign(".Random.seed", streams[[block]], envir = globalenv())
   .sicr_sample_block(prepared, block_sizes[block], plan, progress = FALSE, start_time = NULL)
}


# sums over n realisations, computed in blocks on several cores
.sicr_parallel_sums <- function(prepared, n, seed, plan, cores, progress) {
   # the streams switch the random number generator to L'Ecuyer-CMRG; switch back afterwards
   old_kind <- RNGkind()
   on.exit(suppressWarnings(set.seed(seed, kind = old_kind[1], normal.kind = old_kind[2],
                                     sample.kind = old_kind[3])))

   block_sizes <- .block_sizes(n, .parallel_block_count)
   blocks <- length(block_sizes)
   streams <- .rng_streams(seed, blocks)
   used_cores <- min(cores, blocks)
   if (progress) {
      cat(" ", n, " realisations in ", blocks, " blocks on ", used_cores, " cores ...", sep = "")
      flush.console()
   }

   block_sums <- .parallel_lapply(seq_len(blocks), .sicr_run_block, cores,
                                  prepared = prepared, block_sizes = block_sizes,
                                  streams = streams, plan = plan)

   # add up in block order; NULL entries (layers not simulated) stay NULL
   sums <- block_sums[[1]]
   if (blocks > 1L) {
      for (block in 2:blocks) {
         for (name in names(sums)) {
            if (is.null(sums[[name]])) {next}
            if (name %in% c("gross_results", "reinsurance_results")) {
               sums[[name]] <- c(sums[[name]], block_sums[[block]][[name]])
            } else {
               sums[[name]] <- sums[[name]] + block_sums[[block]][[name]]
            }
         }
      }
   }
   if (progress) {cat(" done\n")}
   sums
}


# runs task on a worker and keeps its warnings, so the main process can repeat them in order
.parallel_task <- function(x, task, ...) {
   warnings <- list()
   value <- withCallingHandlers(
      task(x, ...),
      warning = function(w) {
         warnings[[length(warnings) + 1L]] <<- w
         invokeRestart("muffleWarning")
      })
   list(value = value, warnings = warnings)
}


# lapply over X on up to cores processes: forked processes (Linux, macOS) or a socket cluster (Windows,
# or options(sicr.parallel_type = "PSOCK")); the results are the same with both
.parallel_lapply <- function(X, FUN, cores, ...) {
   cores <- min(cores, length(X))
   type <- getOption("sicr.parallel_type",
                     if (.Platform$OS.type == "windows") "PSOCK" else "FORK")

   if (cores <= 1L) {
      results <- lapply(X, .parallel_task, task = FUN, ...)
   } else if (type == "FORK") {
      results <- parallel::mclapply(X, .parallel_task, task = FUN, ...,
                                    mc.cores = cores, mc.set.seed = FALSE)
   } else {
      cluster <- tryCatch(parallel::makePSOCKcluster(cores), error = function(e) e)
      if (inherits(cluster, "error")) {
         warning("no worker processes could be started (", conditionMessage(cluster),
                 "); simulating in this process with the same results")
         results <- lapply(X, .parallel_task, task = FUN, ...)
      } else {
         on.exit(parallel::stopCluster(cluster))
         # the workers load sicr from the same library as this process; the function lives in globalenv
         # so that sending it does not need sicr on the worker yet
         load_sicr <- function(paths) {
            .libPaths(paths)
            loadNamespace("sicr")
            NULL
         }
         environment(load_sicr) <- globalenv()
         parallel::clusterCall(cluster, load_sicr, .libPaths())
         results <- parallel::parLapply(cluster, X, .parallel_task, task = FUN, ...)
      }
   }

   # a failed worker returns a try-error, a killed one (for example out of memory) NULL
   for (result in results) {
      if (inherits(result, "try-error")) {
         condition <- attr(result, "condition")
         stop(if (is.null(condition)) result else conditionMessage(condition), call. = FALSE)
      }
      if (is.null(result)) {
         stop("a worker process ended without result (out of memory?); try fewer cores", call. = FALSE)
      }
   }
   for (result in results) {
      for (w in result$warnings) {warning(w)}
   }
   lapply(results, `[[`, "value")
}
