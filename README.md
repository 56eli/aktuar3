# aktuar3: sicr 1.1.1 in schnellerem R

**Status: abgeschlossen.** Grundlage von [aktuar4](https://github.com/56eli/aktuar4) (C++-Kern); wie die
aktuar-Repositories zusammenhängen, steht in der
[Projektkarte](https://github.com/56eli/aktuar4/blob/main/doku/PROJEKTKARTE.md).
Abgeglichen am 2026-12-20 mit `main` `89fb516`.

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

Dieselbe Messung am 20.12.2026 mit aktuar3 `main`
([`89fb516`](https://github.com/56eli/aktuar3/commit/89fb516); R-Code seit PR #31 unverändert), vor den
Mehrkern-Arbeiten aus Issue #18. Gemessen auf br1 wie oben, beide Stände in einer Sitzung abwechselnd, Median aus
7 Läufen (1 bis 100 Simulationen) und aus 2 Läufen (1.000 und 10.000). Rohdaten:
[`readme-br1-2026-12-20.txt`](benchmarks/issue-18/results/readme-br1-2026-12-20.txt).

| Simulationen | aktuar3 `f5a48ed` | aktuar3 `89fb516` | Ersparnis |
|---:|---:|---:|---:|
| 1 | 0,29 s | 0,29 s | −2 % |
| 10 | 0,74 s | 0,51 s | 31 % |
| 100 | 4,9 s | 2,9 s | 41 % |
| 1.000 | 46 s | 24 s | 48 % |
| 10.000 | 7 Min. 42 s | 3 Min. 56 s | 49 % |

Bei einer einzelnen Simulation sind beide Stände gleich schnell: der Unterschied von 5 ms liegt in der Streuung der
Läufe (0,23 bis 0,39 s). Die absoluten Zeiten schwanken mit der Auslastung von br1 um einige Prozent; verglichen
wird deshalb nur innerhalb einer Sitzung.

## Weiterlesen

| Datei | Inhalt |
|---|---|
| [`doku/GESCHWINDIGKEIT.md`](doku/GESCHWINDIGKEIT.md) | Schritte 1–5 aus Issue #10, Abschlussmessung, Verlauf aus Issue #3 |
| [`doku/CPP-NOTIZ.md`](doku/CPP-NOTIZ.md) | C++-Abwägung aus Issue #16, Auftrag für aktuar4 |
| [`benchmarks/issue-10/final/`](benchmarks/issue-10/final/README.md) | Rohdaten und Vergleichsskript der Abschlussmessung |

Lizenz wie sicr: [LICENSE.md](LICENSE.md).
