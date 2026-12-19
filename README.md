# aktuar3: sicr 1.1.1 in schnellerem R

**Status: abgeschlossen.** Grundlage von [aktuar4](https://github.com/56eli/aktuar4) (C++-Kern); wie die
aktuar-Repositories zusammenhängen, steht in der
[Projektkarte](https://github.com/56eli/aktuar4/blob/main/doku/PROJEKTKARTE.md).
Abgeglichen am 2026-12-19 mit `main` `f5a48ed`.

aktuar3 ist das R-Paket [sicr](https://github.com/dskowasch/sicr) 1.1.1 (Commit `c0ad2ad`, stochastische
Einzelschadenreservierung nach Skowasch/Grabarz), in reinem R beschleunigt. Die Ergebnisse sind **bitgleich**
zu sicr 1.1.1: gleiche Werte, Attribute, Zufallszahlenströme, Warnungen und Fehlertexte (82 Vergleichsszenarien).
Aufruf und Benutzung wie im Original, siehe die [Vignette](https://dskowasch.github.io/sicr/articles/sicr.html).

## Installation

```r
# install.packages("remotes")
remotes::install_github("56eli/aktuar3", dependencies = TRUE)
```

Das Paket heißt wie das Original `sicr` und ersetzt es beim Installieren.

## Geschwindigkeit

`sicr()` auf dem vollen Beispieldatensatz, Seed 12345, gemessen am 18.12.2026 in aktuar4:

| Simulationen | sicr 1.1.1 | aktuar3 | aktuar4 (C++) |
|---:|---:|---:|---:|
| 1.000 | 2 Min. 53 s | 53 s | 4,2 s |
| 10.000 | 28 Min. 30 s | 8 Min. 5 s | 38 s |

## Weiterlesen

| Datei | Inhalt |
|---|---|
| [`doku/GESCHWINDIGKEIT.md`](doku/GESCHWINDIGKEIT.md) | Schritte 1–5 aus Issue #10, Abschlussmessung, Verlauf aus Issue #3 |
| [`doku/CPP-NOTIZ.md`](doku/CPP-NOTIZ.md) | C++-Abwägung aus Issue #16, Auftrag für aktuar4 |
| [`benchmarks/issue-10/final/`](benchmarks/issue-10/final/README.md) | Rohdaten und Vergleichsskript der Abschlussmessung |

Lizenz wie sicr: [LICENSE.md](LICENSE.md).
