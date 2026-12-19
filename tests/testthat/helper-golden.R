# Stable, exact hash of an R object (including attributes) for golden tests.
# Reference hashes in the tests were captured from sicr 1.1.1 (commit 07870997)
# on R 4.3.3 with serialize(..., version = 2L).
#
# Tolerance for changes that only round differently (issue 18): results may
# move by up to 1e-4 relative. For each golden such a change has moved,
# golden-fingerprints.rds holds a compact fingerprint of the 1.1.1 object
# (written by benchmarks/issue-18/golden-fingerprints.R). When the exact hash
# is unknown, golden_hash() returns the 1.1.1 hash whose fingerprint matches
# within golden_tolerance, so the expectations keep naming 1.1.1 hashes.
# Everything else, including every .Random.seed, stays bit-exact.
golden_tolerance <- 1e-8

.golden_md5 <- function(x) {
   path <- tempfile()
   on.exit(unlink(path), add = TRUE)
   writeBin(serialize(x, NULL, version = 2L), path)
   unname(tools::md5sum(path))
}

# Structure (class, dims, names, attributes, positions and values of NA, NaN
# and Inf) exactly, finite values as
# 16 fixed weighted sums plus sum(abs(x)): a value change of relative size d
# moves the sums by about d * sum(abs(x)), as sensitive as all.equal().
golden_skeleton <- function(x) {
   skeleton <- x
   skeleton[is.finite(skeleton)] <- 0
   .golden_md5(skeleton)
}

golden_fingerprint <- function(x, skeleton = golden_skeleton(x)) {
   v <- as.vector(x)
   v[!is.finite(v)] <- 0
   i <- seq_along(v)
   weights <- sqrt(c(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53))
   list(skeleton = skeleton,
        scale = sum(abs(v)),
        sums = vapply(weights, function(a) sum(v * ((i * a) %% 1 - 0.5)), numeric(1)))
}

.golden_fingerprints <- local({
   cache <- NULL
   function() {
      if (is.null(cache)) {
         path <- testthat::test_path("golden-fingerprints.rds")
         cache <<- if (file.exists(path)) readRDS(path) else list()
      }
      cache
   }
})

golden_hash <- function(x) {
   h <- .golden_md5(x)
   refs <- .golden_fingerprints()
   if (length(refs) == 0L || h %in% names(refs) || !is.double(x)) return(h)
   # The skeleton is cheap; the sums are only worth computing on a match.
   skeleton <- golden_skeleton(x)
   candidates <- Filter(function(ref) identical(ref$skeleton, skeleton), refs)
   if (length(candidates) == 0L) return(h)
   fp <- golden_fingerprint(x, skeleton)
   for (ref_hash in names(candidates)) {
      ref <- candidates[[ref_hash]]
      limit <- golden_tolerance * max(ref$scale, .Machine$double.xmin)
      if (abs(fp$scale - ref$scale) <= limit &&
          all(abs(fp$sums - ref$sums) <= limit)) {
         return(ref_hash)
      }
   }
   h
}
