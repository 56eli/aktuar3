lib <- commandArgs(TRUE)[1]; library(sicr, lib.loc = lib)
setwd(commandArgs(TRUE)[2]); source("benchmarks/issue-18/setup.R")
rounds <- as.integer(commandArgs(TRUE)[3])
go <- function(n, cores) {
  la <- sum(as.numeric(strsplit(readLines("/proc/loadavg"), " ")[[1]][1]))
  t <- system.time(r <- do.call(sicr_series, c(full_args, list(n = n, seed = 12345, progress = FALSE, cores = cores))))
  cat(sprintf("n=%d cores=%d wall=%.2f load=%.1f\n", n, cores, t[["elapsed"]], la)); flush.console()
  r
}
for (n in c(50L, 200L)) for (k in seq_len(rounds)) {
  a <- go(n, 1L); b <- go(n, 2L)
  if (!identical(a, b)) cat("NOT IDENTICAL n=", n, "\n")
}
