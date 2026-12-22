# Testsatz für mehrere Kerne (`cores > 1`, PR #44)

Prüft `sicr()` und `sicr_series()` mit mehreren Kernen; die Zeiten misst `benchmarks/issue-18/multicore.R`.

```sh
R CMD INSTALL --library=<lib> .
Rscript benchmarks/multicore/testset.R --lib=<lib>   # Exit 1 bei einem Fehler
Rscript benchmarks/multicore/memory.R --lib=<lib> --n=300 [--series|--detailed]
```

`testset.R --parts=` wählt Teile aus:

- `portfolios`: die 38 gültigen Portfolios des Differentialtests. `sicr_series()` ist mit 2, 4 und 8 Kernen
  identisch zu 1 Kern, `sicr()` mit 3, 4 und 8 identisch zu 2 (n = 1, 5, 50); dazu FORK gegen PSOCK. Verglichen
  werden Werte, Warnungen, `.Random.seed` und `RNGkind()`.
- `statistics`: 200 Seeds je Seite, `sicr()` mit 1 gegen 2 Kerne: gleicher Mittelwert, gleiche Varianz.
- `faults`: Fehler und Abbruch eines Workers, belegter Port, andere Zufallsgeneratoren, Aufruf in `mclapply`.

## Ergebnis (2026-12-21, Cloud-VM, Xeon 2,1 GHz, 4 Kerne, 16 GB, R 4.3.3)

- 713 Prüfungen, 0 Fehler, 330 s: `results/testset-cloud4.txt`.
- Der Satz kann fehlschlagen: sechs absichtlich falsche Stände (gleicher Zufallsstrom für alle Blöcke, letzter Block
  fehlt, Blockzahl hängt von den Kernen ab, falscher Serien-Seed, Generator nicht zurückgesetzt, abgebrochener Worker
  nicht gemeldet) wurden alle erkannt.
- Spitzenspeicher bei n = 300, volle Daten, 1 / 2 / 4 Kerne: `sicr()` 256 / 1279 / 1441 MB, mit `detailed_export`
  261 / 1371 / 1623 MB, `sicr_series()` 847 / 1900 / 2363 MB.
- PSOCK: Aufrufe, die gleichzeitig mit demselben Seed starten, wählen denselben Port. Einer rechnet parallel, die
  anderen seriell mit Warnung; die Ergebnisse bleiben gleich.

Zeitmessung mit n bis 10.000: noch offen.
