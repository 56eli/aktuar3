#!/bin/bash
# Prüft und misst jede Änderung einzeln gegen sicr 1.1.1. Aus dem Wurzelordner des Repositorys aufrufen:
#   ZIEL=/tmp/studie bash doku/studie/messen/messen.sh bauen|pruefen|zeiten
set -eu
export ZIEL=${ZIEL:-/tmp/studie}
M=doku/studie/messen; D=benchmarks/differential
V111=84014856a61ba36bab255d11fbbf1dcc43a441ee
mkdir -p "$ZIEL"
case "${1:-}" in
bauen)    # 1.1.1 und je Änderung eine Kopie installieren
   for v in base pause xl quote; do
      rm -rf "$ZIEL/$v" "$ZIEL/lib-$v"; mkdir -p "$ZIEL/$v" "$ZIEL/lib-$v"
      git archive $V111 DESCRIPTION NAMESPACE R man data | tar x -C "$ZIEL/$v"
      [ $v = base ] || patch -s -F0 -p1 -d "$ZIEL/$v" -i "$PWD/doku/studie/aenderungen/$v.patch"
      R CMD INSTALL --no-docs --library="$ZIEL/lib-$v" "$ZIEL/$v" >"$ZIEL/install-$v.log" 2>&1 || { tail "$ZIEL/install-$v.log"; exit 1; }
      echo "$v installiert"
   done ;;
pruefen)  # Ergebnisse gegen 1.1.1, unabhängig von der Last
   Rscript $M/zaehl.R
   for v in base quote; do Rscript $M/quote.R $v; done
   for v in base xl pause quote; do
      Rscript $D/run.R --lib="$ZIEL/lib-$v" --out="$ZIEL/run-$v.rds" >"$ZIEL/run-$v.log" 2>&1
      Rscript $D/workflow.R --lib="$ZIEL/lib-$v" --out="$ZIEL/wf-$v.rds" >"$ZIEL/wf-$v.log" 2>&1
      [ $v = base ] && continue
      echo "== run base/$v"; Rscript $D/compare.R "$ZIEL/run-base.rds" "$ZIEL/run-$v.rds" | tail -4 || true
      echo "== workflow base/$v"; Rscript $D/compare.R "$ZIEL/wf-base.rds" "$ZIEL/wf-$v.rds" | tail -4 || true
   done ;;
zeiten)   # n = 100, abwechselnd, nur auf einer ruhigen Maschine
   for i in 1 2 3 4; do for v in "base 100 FALSE" "xl 100 FALSE" "base 100 TRUE" "pause 100 TRUE"; do
      echo "Last $(cut -d' ' -f1 /proc/loadavg) $(Rscript $M/zeit.R $v)"
   done; done ;;
*) echo "bauen, pruefen oder zeiten angeben"; exit 2 ;;
esac
