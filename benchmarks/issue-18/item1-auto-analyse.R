# item1-auto-analyse.R <tag> [ref_cores], im Ordner $BENCH_WORK/bench: Mediane je n x cores, identical() gegen seriell (Runde 1) gleicher n
a <- commandArgs(TRUE); tag <- a[1]; ref <- if (length(a) > 1) a[2] else "1"
d <- read.delim(file.path("results", paste0(tag, ".tsv")), colClasses = c(cores = "character"))
med <- aggregate(cbind(wall_s, load1, peak_rss_mb) ~ n + cores, d, median)
s <- med[med$cores == ref, c("n", "wall_s")]; names(s)[2] <- "serial"
med <- merge(med, s); med$gain_pct <- round(100 * (med$serial / med$wall_s - 1), 1)
med <- med[order(med$n, suppressWarnings(as.numeric(med$cores))), ]
cat("## Mediane\n"); print(med, row.names = FALSE)
cat("\n## Rohwerte wall_s (Runde 1/2/3)\n")
raw <- aggregate(wall_s ~ n + cores, d, function(x) paste(sprintf("%.3f", x), collapse = " / "))
print(raw[order(raw$n, suppressWarnings(as.numeric(raw$cores))), ], row.names = FALSE)
cat("\n## identical() gegen seriell, gleiche n (Ergebnis, .Random.seed)\n")
files <- list.files(file.path("rds", tag), full.names = TRUE)
key <- sub("_r[0-9]+\\.rds$", "", basename(files))
for (f in files) {
  n <- sub("^n([0-9]+)_.*", "\\1", basename(f)); r <- sub(".*_r([0-9]+)\\.rds$", "\\1", basename(f))
  s <- readRDS(file.path("rds", tag, sprintf("n%s_c%s_r1.rds", n, ref))); x <- readRDS(f)
  cat(basename(f), "result", identical(x$result, s$result), "seed", identical(x$seed, s$seed), "\n")
}
