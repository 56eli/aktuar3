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
pruefen)  # Ergebnisse gegen 1.1.1, unabhängig von der Last. JOBS Läufe gleichzeitig, je Lauf ein Kern
   export R_DATATABLE_NUM_THREADS=1 OMP_NUM_THREADS=1 D
   {
      for v in base xl pause quote; do
         echo "wf-$v-vignette workflow.R $v --only=vignette"
         echo "wf-$v-varianten workflow.R $v --only=varianten"
         for s in 1 2; do echo "run-$v-$s run.R $v --seeds=$s"; done
      done
      echo "zaehl $M/zaehl.R"; for v in base quote; do echo "quote-$v $M/quote.R $v"; done
   } | xargs -P "${JOBS:-4}" -L1 bash -c '
      n=$0; s=$1; shift
      case $n in
      wf-*|run-*) v=$1; shift; set -- "$D/$s" --lib="$ZIEL/lib-$v" --out="$ZIEL/$n.rds" "$@" ;;
      *) set -- "$s" "$@" ;;
      esac
      Rscript "$@" >"$ZIEL/$n.log" 2>&1 || echo "$n abgebrochen, siehe $ZIEL/$n.log"'
   cat "$ZIEL/zaehl.log" "$ZIEL/quote-base.log" "$ZIEL/quote-quote.log"
   # Toleranz 0: nur bitgleiche Zahlen gelten als gleich
   for v in xl pause quote; do for t in run:1 run:2 wf:vignette wf:varianten; do echo "$v ${t/:/ }"; done; done |
      xargs -P "${JOBS:-4}" -L1 bash -c 'echo "$1-$0-$2: $(Rscript $D/compare.R "$ZIEL/$1-base-$2.rds" "$ZIEL/$1-$0-$2.rds" --tol=0 | grep "^SUMMARY")"' ;;
zeiten)   # n = 100, abwechselnd, nur auf einer ruhigen Maschine
   for i in 1 2 3 4; do for v in "base 100 FALSE" "xl 100 FALSE" "base 100 TRUE" "pause 100 TRUE"; do
      echo "Last $(cut -d' ' -f1 /proc/loadavg) $(Rscript $M/zeit.R $v)"
   done; done
   # xl: mehr Läufe in wechselnder Reihenfolge, weil der Effekt klein ist
   for i in 1 2 3 4; do for v in base xl xl base; do Rscript $M/anteil.R $v 100; done; done ;;
*) echo "bauen, pruefen oder zeiten angeben"; exit 2 ;;
esac
