# Gepaarte Laufzeitmessung zweier Bibliotheken (Issue #18), abwechselnd in
# getrennten R-Prozessen, je Runde ein Prozess pro Bibliothek.
# Rscript benchmarks/issue-18/measure.R --base=<lib> --cand=<lib> --rounds=5 [--only=a,b]
# Worker: --worker --lib=<lib> [--only=a,b]  gibt "TIME<TAB>szenario<TAB>sekunden" aus.
args <- commandArgs(trailingOnly = TRUE)
arg <- function(name, default = "") { h <- grep(paste0("^--", name, "="), args, value = TRUE); if (length(h)) sub("^--[^=]+=", "", h[1]) else default }
script <- normalizePath(sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE)))
here <- dirname(script)
only <- arg("only")
if ("--worker" %in% args) {
   .libPaths(c(normalizePath(arg("lib"), mustWork = TRUE), .libPaths()))
   suppressPackageStartupMessages(library(sicr))
   source(file.path(here, "setup.R"))
   names_run <- if (nzchar(only)) strsplit(only, ",")[[1]] else names(scenarios)
   invisible(scenarios[[names_run[1]]]())  # Warmlauf
   for (nm in names_run) {
      gc()
      t <- system.time(scenarios[[nm]]())
      # CPU-Zeit (user+sys) zusätzlich, weil die Wanduhr auf dem geteilten Rechner mit der Last schwankt.
      cat("TIME\t", nm, "\t", t[["elapsed"]], "\t", t[["user.self"]] + t[["sys.self"]], "\n", sep = "")
   }
   quit(status = 0)
}
rounds <- as.integer(arg("rounds", "5"))
libs <- c(base = arg("base"), cand = arg("cand"))
rows <- list()
for (r in seq_len(rounds)) {
   order <- if (r %% 2 == 1) c("base", "cand") else c("cand", "base")
   for (label in order) {
      res <- system2("Rscript", c(script, "--worker", paste0("--lib=", libs[[label]]),
                                  if (nzchar(only)) paste0("--only=", only)), stdout = TRUE)
      res <- grep("^TIME\t", res, value = TRUE)
      parts <- do.call(rbind, strsplit(res, "\t"))
      rows[[length(rows) + 1L]] <- data.frame(round = r, label = label, scenario = parts[, 2],
                                              seconds = as.numeric(parts[, 3]),
                                              cpu = as.numeric(parts[, 4]))
   }
}
d <- do.call(rbind, rows)
cat("RAW\n"); print(d, row.names = FALSE)
cat("\nSUMMARY (Median und Minimum in Sekunden; Gewinn = 1 - cand/base)\n")
for (col in c("seconds", "cpu")) {
   cat(if (col == "seconds") "-- Wanduhr\n" else "-- CPU (user+sys)\n")
   for (nm in unique(d$scenario)) {
      b <- d[[col]][d$scenario == nm & d$label == "base"]
      k <- d[[col]][d$scenario == nm & d$label == "cand"]
      cat(sprintf("%-32s base med %.3f min %.3f | cand med %.3f min %.3f | Gewinn med %+.1f %% min %+.1f %%\n",
                  nm, median(b), min(b), median(k), min(k),
                  100 * (1 - median(k) / median(b)), 100 * (1 - min(k) / min(b))))
   }
}
