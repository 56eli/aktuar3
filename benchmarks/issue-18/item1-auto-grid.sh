#!/bin/bash
# item1-auto-grid.sh <lib> <rounds> <tag> <configs...>   (configs: Kernzahlen oder "auto")
# Umgebung: BENCH_WORK = Arbeitsordner mit den Libraries (<lib> relativ dazu), dem Klon
# unter aktuar3/ und rlib/ (testthat usw.); NS = Liste der n (Standard 1 5 10 20 50 100 200).
# Je Lauf ein frischer Rscript-Prozess; Reihenfolge der Configs je (Runde + n) umgedreht.
# Ergebnis: $BENCH_WORK/bench/results/<tag>.tsv und rds/<tag>/ (für item1-auto-analyse.R).
set -u
W=${BENCH_WORK:?BENCH_WORK setzen}; HERE=$(cd "$(dirname "$0")" && pwd)
LIB=$1; ROUNDS=$2; TAG=$3; shift 3; CFG=("$@")
mkdir -p $W/bench/results $W/bench/rds/$TAG; OUT=$W/bench/results/$TAG.tsv
echo -e "round\tn\tcores\twall_s\tload1\tpeak_rss_mb" > $OUT
for r in $(seq 1 $ROUNDS); do
  for n in ${NS:-1 5 10 20 50 100 200}; do
    if (( (r + n) % 2 == 0 )); then order=("${CFG[@]}"); else order=($(printf '%s\n' "${CFG[@]}" | tac)); fi
    for c in "${order[@]}"; do
      res=$(R_LIBS=$W/$LIB:$W/rlib python3 $HERE/item1-auto-sampler.py Rscript $HERE/item1-auto-run1.R $W/$LIB $n $c $W/bench/rds/$TAG/n${n}_c${c}_r${r}.rds $W/aktuar3) || { echo "FAIL r=$r n=$n c=$c: $res"; continue; }
      set -- $res; echo -e "$r\t$n\t$c\t$2\t$4\t$6" >> $OUT
      echo "r=$r n=$n c=$c $res"
    done
  done
done
