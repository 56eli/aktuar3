# Speed-Runde 3 (Issue #18): Messgeschirr bei n = 200

Ein Geschirr für alle Punkte aus #18. Jeder Punkt wird gegen `main` geprüft:
Ergebnisse höchstens 1e-4 relativ abweichend und mindestens +2 % schneller.

- `setup.R`: Szenarien (n = 200 voll, ohne Renten, minimal, Serien, detaillierter Export).
- `check.R --lib=<lib> --out=<rds>`: speichert Ergebnisse und `.Random.seed` je Szenario.
  `check.R --compare=ref.rds,cand.rds`: `identical`, Attribute, Seed und größte relative
  Zellabweichung je Szenario; Exit 1, wenn die größte Abweichung 1e-4 übersteigt.
- `measure.R --base=<lib> --cand=<lib> --rounds=5 [--only=a,b]`: gepaarte, abwechselnde
  Läufe in getrennten Prozessen; Median und Minimum für Wanduhr und CPU (user+sys).
  Auf dem geteilten Zwei-Kern-Rechner schwankt die Wanduhr mit fremder Last; die CPU-Zeit
  der einfädigen Schleife ist dort das belastbare Maß.

Libraries bauen: `R CMD INSTALL --library=<lib> .` je Stand.

## Punkt 3: Jahresschritte vorberechnen (bitgleich)

Gemessen am 2026-12-19 (UTC), R 4.3.3, aarch64, Basis `main` f7b5c16, 5 Runden.

`check.R --compare`: alle 8 Szenarien `identical=TRUE`, Seed gleich, größte Abweichung 0.

| Szenario | CPU Basis (Median s) | CPU Kandidat (Median s) | Gewinn |
|---|---|---|---|
| sicr_full_n200 | 8,550 | 8,174 | +4,4 % |
| sicr_noann_n200 | 6,164 | 4,926 | +20,1 % |
| sicr_minimal_n200 | 2,299 | 1,283 | +44,2 % |
| sicr_series_full_n50 | 3,856 | 3,664 | +5,0 % |

Rohausgaben: `results/item3-compare.txt` (`check.R --compare`) und `results/item3-measure.txt`
(`measure.R`, alle Runden), Umgebung in `results/environment.txt`.

## Punkt 4: XL-Kumulierung ab dem Historienende (Stufe B)

Gemessen am 2026-12-19 (UTC), Basis ist Punkt 3 (`main` 0d8a35a), 5 Runden.

`.xl_prepare_state()` hält die ungeklemmten kumulierten Summen am Historienende; der
Schnellweg in `.xl_cashflow_internal()` kumuliert nur die Zukunftsspalten spaltenweise ab
dort, statt je Realisation Historie plus Zukunft mit `inc2cum()` zeilenweise neu zu
summieren. `inc2cum()` selbst bleibt unverändert.

`check.R --compare` gegen Punkt 3: Seeds gleich, größte relative Zellabweichung 1,61e-10
(Grenze 1e-4), Summen gleich; ohne Rückversicherung bitgleich. `cumsum()` akkumuliert in
long double, die neue Schleife in double; die Abweichung sitzt in der XL-Zelle, die eine
Differenz an der Priorität ist.

| Szenario | CPU Basis (Median s) | CPU Kandidat (Median s) | Gewinn |
|---|---|---|---|
| sicr_full_n200 | 8,460 | 6,909 | +18,3 % |
| sicr_noann_n200 | 5,063 | 4,152 | +18,0 % |
| sicr_series_full_n50 | 3,566 | 3,702 | −3,8 % (Rauschen, Ergebnisse bitgleich) |

Rohausgaben: `results/item4-compare.txt`, `results/item4-measure.txt`.

## Punkt 1: `sicr_series` auf mehreren Kernen, automatisch ab Break-even

Gemessen am 2026-12-19 (UTC) auf AMD Ryzen 5 2400G (4 Kerne / 8 Threads, 15,6 GB), Linux 6.8,
R 4.3.3, Referenz-BLAS; Basis `main` bcc6843 plus cl1s Punkt-1-Commit. Je Lauf ein frischer
`Rscript`, `sicr_series(full_args, seed = 12345, progress = FALSE)` nach `set.seed(1)`,
3 Runden, Reihenfolge je Runde und n gewechselt, Median. Spitzen-RSS über den ganzen
Prozessbaum samt PSOCK-Workern; 1-Minuten-Last vor jedem Lauf. Desktop-Programme liefen
im Hintergrund (Last vor den Läufen 2,1 bis 2,5).

Gegenüber cl1s Stand: ein zusammenhängender Block von Realisationen je Worker
(`parallel::splitIndices`, ein `clusterApply`), `makePSOCKcluster(useXDR = FALSE)`,
`R_GC_MEM_GROW=3` nur beim Start der Worker, Worker überspringen IBNR wie die seriellen
Realisationen vor der letzten. `identical()` gegen seriell bei gleichem n, Ergebnis und
`.Random.seed`: 237 von 237 Läufen `TRUE` (grid2 126, n = 500 15, Mitte 36, auto 60).

Wanduhr-Median s (Gewinn gegen seriell), grid2 (Last 4 bis 7) und n = 250 bis 400 (Last 3,3 bis 4,3):

| n | seriell | 2 | 3 | 4 | 6 | 8 |
|---|---|---|---|---|---|---|
| 5 | 0,556 | 2,861 (−80,6 %) | 3,273 | 3,066 | 3,106 | 3,138 |
| 50 | 2,971 | 4,772 (−37,7 %) | 4,982 | 5,474 | 6,303 | 6,791 |
| 100 | 5,418 | 6,774 (−20,0 %) | 6,181 (−12,3 %) | 6,331 (−14,4 %) | 7,139 | 7,952 |
| 200 | 8,630 | 9,197 (−6,2 %) | 8,579 (+0,6 %) | 9,463 (−8,8 %) | 9,295 | 10,630 |
| 250 | 10,695 | 10,184 (+5,0 %) | 9,735 (+9,9 %) | 9,143 (+17,0 %) | | |
| 300 | 12,266 | 11,414 (+7,5 %) | 10,623 (+15,5 %) | 10,987 (+11,6 %) | | |
| 400 | 16,956 | 14,552 (+16,5 %) | 13,037 (+30,1 %) | 13,203 (+28,4 %) | | |
| 500 | 20,773 | 18,100 (+14,8 %) | 16,612 (+25,0 %) | 16,921 (+22,8 %) | 17,501 (+18,7 %) | |

Regel (`cores = NULL`, Standard): seriell für n < 250; sonst 3 Worker, höchstens
`detectCores(logical = FALSE) - 1` und n − 1, seriell wenn weniger als 2 Worker möglich.
`cores = k` erzwingt weiter k (höchstens n − 1). Die Schwelle gilt für diese Maschine.

Neu gemessen, auto gegen seriell (Wanduhr-Median s):

| n | seriell | auto | Gewinn |
|---|---|---|---|
| 1 | 0,289 | 0,294 | −1,7 % (gleicher Weg, Rauschen) |
| 5 | 0,553 | 0,543 | +1,8 % (gleicher Weg) |
| 10 | 0,898 | 0,848 | +5,9 % (gleicher Weg) |
| 20 | 1,412 | 1,398 | +1,0 % (gleicher Weg) |
| 50 | 2,815 | 2,744 | +2,6 % (gleicher Weg) |
| 100 | 4,714 | 4,845 | −2,7 % (gleicher Weg; Runden 4,65–5,24 gegen 4,79–5,04) |
| 200 | 8,394 | 8,413 | −0,2 % (gleicher Weg) |
| 250 | 11,310 | 9,809 | +15,3 % |
| 300 | 13,238 | 11,360 | +16,5 % |
| 500 | 20,266 | 16,177 | +25,3 % |

Unter 250 ruft auto dieselbe serielle Schleife auf; die Abweichungen dort sind Laufrauschen.
Spitzen-RSS bei n = 500: seriell 2850 MB, auto 3075 MB.

Skripte: `item1-auto-grid.sh` (mit `BENCH_WORK`, `NS`), `item1-auto-run1.R`,
`item1-auto-sampler.py`, `item1-auto-analyse.R`. Rohdaten und Auswertungen:
`results/item1-auto-<grid>.tsv` und `results/item1-auto-<grid>-analyse.txt` für grid1
(ohne useXDR/GC-Wachstum, überall langsamer), grid2, grid2-n500, grid2-mid, grid-auto,
grid-auto-hi. Windows (PSOCK über lokale Sockets) ist nicht gemessen.

## Goldens mit Toleranz (ab Punkt 4)

Die Goldens der Tests sind exakte md5-Hashes der 1.1.1-Ergebnisse. Für Änderungen der
Stufe B hält `tests/testthat/golden-fingerprints.rds` je verschobenem Golden einen
Fingerabdruck des 1.1.1-Objekts: Struktur samt NA/NaN/Inf exakt, endliche Werte als
16 feste gewichtete Summen plus Summe der Beträge. `golden_hash()` gibt bei unbekanntem
Hash den 1.1.1-Hash zurück, dessen Fingerabdruck innerhalb 1e-8 passt; die Tests selbst
bleiben unverändert, Seeds bleiben exakt.

Neue Fingerabdrücke für einen weiteren Punkt: die Suite auf `main` und auf dem Kandidaten
je einmal mit einem `golden_hash()` laufen lassen, das jedes Objekt als `<hash>.rds` und
die Aufrufreihenfolge in `order.txt` ablegt, dann
`Rscript benchmarks/issue-18/golden-fingerprints.R <basis-dir> <kandidat-dir>`.
