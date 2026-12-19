# aktuar3: sicr 1.1.1 in schnellerem R

**Status: abgeschlossen.** Grundlage von [aktuar4](https://github.com/56eli/aktuar4) (C++-Kern); wie die
aktuar-Repositories zusammenhängen, steht in der
[Projektkarte](https://github.com/56eli/aktuar4/blob/main/doku/PROJEKTKARTE.md).
Abgeglichen am 2026-12-19 mit `main` `8375cdf`.

aktuar3 ist das R-Paket [sicr](https://github.com/dskowasch/sicr) 1.1.1 (Commit `c0ad2ad`, stochastische
Einzelschadenreservierung nach Skowasch/Grabarz), in reinem R beschleunigt. Bis Stand
[`f5a48ed`](https://github.com/56eli/aktuar3/commit/f5a48ed) waren die Ergebnisse **bitgleich** zu sicr 1.1.1:
gleiche Werte, Attribute, Zufallszahlenströme, Warnungen und Fehlertexte (82 Vergleichsszenarien). Die
Beschleunigungen aus [Issue #18](https://github.com/56eli/aktuar3/issues/18) dürfen Werte um höchstens 1e-4
relativ verschieben; gemessen am 19.12.2026 mit `sicr()` auf dem vollen Beispieldatensatz: höchstens 1,9e-10.
Aufruf und Benutzung wie im Original, siehe die [Vignette](https://dskowasch.github.io/sicr/articles/sicr.html).

## Installation

```r
# install.packages("remotes")
remotes::install_github("56eli/aktuar3", dependencies = TRUE)
```

Das Paket heißt wie das Original `sicr` und ersetzt es beim Installieren.

## Geschwindigkeit

`sicr()` auf dem vollen Beispieldatensatz, Seed 12345, gemessen am 18.12.2026 in aktuar4 (Zeilen 1 bis 100
am 19.12.2026, Median aus 6 bis 90 Läufen):

| Simulationen | sicr 1.1.1 | aktuar3 | aktuar4 (C++) |
|---:|---:|---:|---:|
| 1 | 0,56 s | 0,24 s | 0,23 s |
| 10 | 1,9 s | 0,76 s | 0,25 s |
| 100 | 20 s | 5,9 s | 0,57 s |
| 1.000 | 2 Min. 53 s | 53 s | 4,2 s |
| 10.000 | 28 Min. 30 s | 8 Min. 5 s | 38 s |

Gemessener aktuar3-Stand: [`f5a48ed`](https://github.com/56eli/aktuar3/commit/f5a48ed).

Dieselbe Messung am 19.12.2026 mit aktuar3 nach PR #23
([`8375cdf`](https://github.com/56eli/aktuar3/commit/8375cdf)), beide Stände in einer Sitzung abwechselnd
gemessen:

| Simulationen | aktuar3 `f5a48ed` | aktuar3 `8375cdf` | Ersparnis |
|---:|---:|---:|---:|
| 1 | 0,24 s | 0,27 s | −10 % |
| 10 | 0,76 s | 0,49 s | 35 % |
| 100 | 5,9 s | 4,1 s | 32 % |
| 1.000 | 50 s | 31 s | 39 % |
| 10.000 | 8 Min. 11 s | 4 Min. 44 s | 42 % |

Bei einer einzelnen Simulation ist `8375cdf` langsamer, vermutlich weil die Vorberechnungen aus Issue #18 je Aufruf eine
feste Zeit kosten, die sich erst ab etwa 10 Simulationen auszahlt (Ursache nicht gemessen).

## Weiterlesen

| Datei | Inhalt |
|---|---|
| [`doku/GESCHWINDIGKEIT.md`](doku/GESCHWINDIGKEIT.md) | Schritte 1–5 aus Issue #10, Abschlussmessung, Verlauf aus Issue #3 |
| [`doku/CPP-NOTIZ.md`](doku/CPP-NOTIZ.md) | C++-Abwägung aus Issue #16, Auftrag für aktuar4 |
| [`benchmarks/issue-10/final/`](benchmarks/issue-10/final/README.md) | Rohdaten und Vergleichsskript der Abschlussmessung |

Lizenz wie sicr: [LICENSE.md](LICENSE.md).
