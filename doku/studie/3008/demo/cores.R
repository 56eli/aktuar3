ceiling(100 / 32)                          # 100 Realisierungen in 4 Blöcken
diff(round(seq(0, 100, length.out = 4 + 1)))
sapply(1:3, function(r) {set.seed(12345 - 1 + r); runif(1)})
set.seed(12345 - 1 + 2); runif(1)          # Realisation 2 setzt denselben Seed
