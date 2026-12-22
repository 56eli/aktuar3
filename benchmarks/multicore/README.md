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
- `faults`: Fehler und Abbruch eines Workers, belegte Ports, andere Zufallsgeneratoren, Aufruf in `mclapply`.

Der Satz schaltet die Begrenzung der Kerne ab (`options(sicr.safeguards = FALSE)`), sonst liefe kleines n ohne Worker.
Die Begrenzung selbst prüft `tests/testthat/test-parallel.R`.

## Ergebnis (2026-12-22 UTC, Cloud-VM, Xeon 2,1 GHz, 4 Kerne, 16 GB, R 4.3.3, vor den Punkten aus #66)

- 714 Prüfungen, 0 Fehler, 249 s: `results/testset-cloud4.txt`.
- Der Satz kann fehlschlagen: sechs absichtlich falsche Stände von #44 (gleicher Zufallsstrom für alle Blöcke, letzter
  Block fehlt, Blockzahl hängt von den Kernen ab, falscher Serien-Seed, Generator nicht zurückgesetzt, abgebrochener
  Worker nicht gemeldet) wurden alle erkannt.
- Zeiten in s, volle Daten, Median aus 3 Läufen, bei n = 10.000 ein Lauf (`results/times-cloud4.txt`):

| | n | 1 Kern | 2 Kerne | 4 Kerne |
|---|---:|---:|---:|---:|
| `sicr()` | 100 | 1,09 | 1,07 | 0,77 |
| | 1.000 | 10,3 | 6,8 | 3,5 |
| | 10.000 | 104 | 56 | 31 |
| `sicr_series()` | 100 | 0,92 | 0,64 | 0,55 |
| | 1.000 | 7,9 | 4,9 | 3,0 |

- Spitzenspeicher in MB über alle Prozesse (`memory.R`), vorher = #44 `00d3f97` mit `main`:

| | n | 1 Kern | 2 Kerne vorher → jetzt | 4 Kerne vorher → jetzt |
|---|---:|---:|---:|---:|
| `sicr()` | 300 | 253 | 1279 → 585 | 1441 → 953 |
| `sicr_series()` | 300 | 847 | 1900 → 504 | 2363 → 783 |

- Mit echter Speichergrenze (cgroup) von 8000, 900 und 450 MB rechnet `sicr()` mit 4, 2 und 1 Worker; die Summen sind
  gleich. Ohne die Begrenzung beendete der Kernel bei 450 MB den Hauptprozess.
- PSOCK ist nur unter Linux geprüft, nicht unter Windows.
