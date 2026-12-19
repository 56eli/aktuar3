# Ein Lauf (von item1-auto-grid.sh): lib n cores(int|auto) out.rds repo
a <- commandArgs(TRUE)
library(sicr, lib.loc = a[1]); setwd(a[5]); source("benchmarks/issue-18/setup.R")
n <- as.integer(a[2])
extra <- if (a[3] == "auto") list() else list(cores = as.integer(a[3]))
load1 <- as.numeric(strsplit(readLines("/proc/loadavg"), " ")[[1]][1])
cat("READY\n"); flush(stdout())
set.seed(1)  # gleicher globaler Zustand vor jedem Lauf
t <- system.time(r <- do.call(sicr_series, c(full_args, list(n = n, seed = 12345, progress = FALSE), extra)))
saveRDS(list(result = r, seed = .Random.seed), a[4])
cat(sprintf("WALL %.3f LOAD %.2f\n", t[["elapsed"]], load1))
