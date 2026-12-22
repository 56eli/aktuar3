# aktuar3: sicr 1.1.1 in schnellerem R

**Status: aktiv.** Grundlage von [aktuar4](https://github.com/56eli/aktuar4) (C++-Kern); wie die
aktuar-Repositories zusammenhängen, steht in der
[Projektkarte](https://github.com/56eli/aktuar4/blob/main/doku/PROJEKTKARTE.md).
Abgeglichen am 2026-12-22 (UTC) mit `main` `43b0e8d`.

aktuar3 ist das R-Paket [sicr](https://github.com/dskowasch/sicr) 1.1.1 (Commit `c0ad2ad`, stochastische
Einzelschadenreservierung nach Skowasch/Grabarz), in reinem R beschleunigt und von Fehlern bereinigt. Aufruf und
Benutzung wie im Original, siehe die [Vignette](https://dskowasch.github.io/sicr/articles/sicr.html).

## Installation

```r
# install.packages("remotes")
remotes::install_github("56eli/aktuar3", dependencies = TRUE)
```

Das Paket heißt wie das Original `sicr` und ersetzt es beim Installieren. Welches installiert ist, zeigt
`packageVersion("sicr")`: `1.1.1` ist das Original oder ein älterer aktuar3-Stand, `1.1.1.3001` und höher ist aktuar3.

## Unterschiede zu sicr 1.1.1

- **Ergebnisse:** Bei gültigen Eingaben und gleichem Seed dieselben Zahlen bis auf Rundung. Geprüft mit 40
  Portfolios und dem ganzen Ablauf der Vignette samt Diagrammen und Excel-Export, größte relative Abweichung
  1,7e-10 ([Differentialtest](benchmarks/differential/README.md)). Zugesagt sind höchstens 1e-4.
- **Behobene Fehler:** Drei davon ändern Ergebnisse. Ein vertippter `Rollout_type` ergab künftige Zahlungen von 0
  und wird jetzt linear abgewickelt; Kleinschäden ohne Rückversicherung liefern eine Nullmatrix statt eines leeren
  Vektors; Rückversicherung, Exposure und Historie werden nach Anfalljahr oder Schaden zugeordnet, eine andere
  Zeilenreihenfolge ergab vorher ohne Meldung falsche Werte. Außerdem wird der Excel-Export aus der Vignette jetzt fertig.
- **Strengere Eingaben:** `start_of_tail` muss mindestens 3 sein, und ungültige Daten brechen mit einer klaren Meldung
  ab, statt stillschweigend NA zu ergeben.

Alle Punkte einzeln in [`NEWS.md`](NEWS.md), die Änderungen je Funktion in der
[Funktionskarte](https://56eli.github.io/aktuar3/).

## Geschwindigkeit

`sicr()` auf dem vollen Beispieldatensatz, Seed 12345, `summary = TRUE`, auf br1 (aarch64 Neoverse-N1, 2 Kerne),
ein R-Prozess je Lauf mit Aufwärmlauf (n = 2), Wanduhrzeit:

| Simulationen | sicr 1.1.1 | aktuar3 nach PR #15 | aktuar3 nach PR #69 (aktuell) | aktuar4 (C++) |
|---:|---:|---:|---:|---:|
| 1 | 0,56 s | 0,30 s | 0,13 s | 0,25 s |
| 10 | 1,9 s | 0,78 s | 0,19 s | 0,29 s |
| 100 | 20 s | 5,0 s | 0,92 s | 0,60 s |
| 1.000 | 2 Min. 53 s | 47 s | 7,2 s | 3,8 s |
| 10.000 | 28 Min. 30 s | 7 Min. 55 s | 1 Min. 11 s | 37 s |

Die drei rechten Spalten stammen aus einer Sitzung am 22.12.2026 (10:38 bis 11:11 UTC), die Stände abwechselnd,
Median aus 7 Läufen (1 bis 100 Simulationen) und aus 2 Läufen (1.000 und 10.000). Rohdaten:
[`readme-br1-2026-12-22-pr69.txt`](benchmarks/issue-18/results/readme-br1-2026-12-22-pr69.txt). Die Spalte
sicr 1.1.1 ist nicht neu gemessen: 1.000 und 10.000 am 18.12.2026 in aktuar4, 1 bis 100 am 19.12.2026
([`readme-small-n.txt`](benchmarks/issue-18/results/readme-small-n.txt), dort mehrere Läufe in einem Prozess).
Bei 10.000 Simulationen ist aktuar3 damit etwa 24-mal so schnell wie sicr 1.1.1.

### Mit mehreren Kernen

`sicr()` und `sicr_series()` rechnen auf Wunsch auf mehreren Kernen: `sicr(..., cores = 4)` oder einmal je Sitzung
`options(sicr.cores = 4)`. Voreingestellt ist ein Kern. Wanduhrzeit von `sicr()` wie oben, aber auf einem anderen
Rechner (Cloud-VM, Xeon 2,1 GHz, 4 Kerne), weil br1 nur 2 Kerne hat. Vergleichbar sind deshalb nur die Spalten
dieser Tabelle; in Klammern der Faktor gegenüber einem Kern:

| Simulationen | 1 Kern | 2 Kerne | 3 Kerne | 4 Kerne |
|---:|---:|---:|---:|---:|
| 1 | 0,12 s | 0,12 s (1,0) | 0,12 s (1,0) | 0,12 s (1,0) |
| 10 | 0,23 s | 0,28 s (0,8) | 0,26 s (0,9) | 0,28 s (0,8) |
| 100 | 1,4 s | 1,5 s (0,9) | 1,4 s (1,0) | 1,1 s (1,3) |
| 1.000 | 12 s | 8,3 s (1,5) | 5,9 s (2,1) | 4,6 s (2,7) |
| 10.000 | 2 Min. 18 s | 1 Min. 13 s (1,9) | 50 s (2,8) | 41 s (3,3) |

Mehrere Kerne lohnen sich also ab einigen hundert Simulationen. `sicr()` zieht ab 2 Kernen andere Zufallszahlen als
mit einem; das Ergebnis hängt dann nur von `seed` und der Zahl der Simulationen ab, nicht von der Kernzahl.
`sicr_series()` liefert mit jeder Kernzahl dieselben Werte. Gemessen am 22.12.2026 mit Version 1.1.1.3004, Median aus 7
Läufen (1 bis 100 Simulationen), 3 (1.000) und 2 (10.000):
[`readme-cores-cloud4.txt`](benchmarks/multicore/results/readme-cores-cloud4.txt).

### Mit weniger Simulationen

Wer nur Erwartungswerte braucht, kommt mit `exact = TRUE` mit weit weniger Simulationen aus, siehe
[Crashkurs: exakter Modus](#crashkurs-exakter-modus).

### Meilensteine

Jede Zeile ist der Stand nach dem genannten PR. Die absoluten Zeiten schwanken mit der Auslastung von br1 um einige
Prozent, deshalb hat jede Sitzung auch den Stand nach PR #15 gemessen; die Zahl in Klammern ist der Faktor gegenüber
PR #15 in derselben Sitzung (größer als 1 = schneller).

| Stand | Sitzung | 1 | 10 | 100 | 1.000 | 10.000 |
|---|---|---:|---:|---:|---:|---:|
| sicr 1.1.1 | 18./19.12. | 0,56 s (0,42) | 1,9 s (0,40) | 20 s (0,30) | 2 Min. 53 s (0,31) | 28 Min. 30 s (0,28) |
| nach PR #15 ([`f5a48ed`](https://github.com/56eli/aktuar3/commit/f5a48ed)) | 18./19.12. | 0,24 s (1) | 0,76 s (1) | 5,9 s (1) | 53 s (1) | 8 Min. 5 s (1) |
| nach PR #23 ([`8375cdf`](https://github.com/56eli/aktuar3/commit/8375cdf)) | 19.12. | 0,27 s (0,87) | 0,49 s (1,54) | 4,1 s (1,46) | 31 s (1,63) | 4 Min. 44 s (1,73) |
| nach PR #31 ([`f628890`](https://github.com/56eli/aktuar3/commit/f628890)) | 20.12. | 0,29 s (0,98) | 0,51 s (1,44) | 2,9 s (1,69) | 24 s (1,92) | 3 Min. 56 s (1,96) |
| nach PR #37/#38 ([`e23a012`](https://github.com/56eli/aktuar3/commit/e23a012)) | 20.12. | 0,22 s (1,38) | 0,49 s (1,52) | 2,7 s (1,85) | 22 s (2,11) | 3 Min. 30 s (2,19) |
| nach PR #53 ([`82c1bf3`](https://github.com/56eli/aktuar3/commit/82c1bf3)) | 21.12. | 0,22 s (1,30) | 0,45 s (1,65) | 1,9 s (2,59) | 18 s (2,65) | 2 Min. 54 s (2,69) |
| nach PR #69 ([`905354b`](https://github.com/56eli/aktuar3/commit/905354b)) | 22.12. | 0,13 s (2,31) | 0,19 s (4,15) | 0,92 s (5,40) | 7,2 s (6,58) | 1 Min. 11 s (6,70) |

Rohdaten: PR #23 in [`readme-tables.txt`](benchmarks/issue-18/results/readme-tables.txt) (1.000 und 10.000, je ein
Lauf) und [`readme-small-n.txt`](benchmarks/issue-18/results/readme-small-n.txt) (1 bis 100); PR #31 (gemessen an `89fb516`, gleicher R-Code) in
[`readme-br1-2026-12-20.txt`](benchmarks/issue-18/results/readme-br1-2026-12-20.txt). Zwischen PR #31 und PR #37
hat sich der R-Code nicht geändert. PR #37/#38 in
[`readme-br1-2026-12-20-pr38.txt`](benchmarks/issue-18/results/readme-br1-2026-12-20-pr38.txt), PR #53 (Stand nach den
PRs #46 bis #53) in [`readme-br1-2026-12-21-pr53.txt`](benchmarks/issue-18/results/readme-br1-2026-12-21-pr53.txt),
PR #69 (Stand nach den PRs #55 bis #69, ein Kern, ohne `exact`) in
[`readme-br1-2026-12-22-pr69.txt`](benchmarks/issue-18/results/readme-br1-2026-12-22-pr69.txt).
Bei einer einzelnen Simulation liegen die Unterschiede bis PR #31 in der Streuung der Läufe.

## Crashkurs: exakter Modus

`sicr(..., exact = TRUE)` rechnet dasselbe Modell wie sonst, aber Erwartungswerte, die sich ausrechnen lassen, werden
nicht mehr simuliert. Voreingestellt ist `exact = FALSE`.

### Wie?

Ein Argument mehr, sonst bleibt der Aufruf wie in der
[Vignette](https://dskowasch.github.io/sicr/articles/sicr.html):

```r
result <- sicr(n = 600,
               large_claims_list = large_claims_list,
               first_orig_year = first_orig_year,
               last_orig_year = last_orig_year,
               pools = pools,
               indices = indices,
               history = history,
               exposure = exposure,
               years_for_ibnr_pools = 2014:2023,
               active_annuities = active_annuities,
               age_shift = age_shift,
               mortality = mortality,
               reinsurance = reinsurance,
               exact = TRUE)
```

Das Ergebnis hat dasselbe Format wie sonst. In der Zusammenfassung steht beim Brutto `(exact)` statt eines
Standardfehlers; beim XL-Anteil steht weiter einer. Beispieldatensatz, n = 600:

```
Gross Best Estimate: 124.660.506,39   (exact)
Reinsurance Best Estimate: 47.507.660,42   (standard error (only XL): 0,41%)
```

**Welches `n`?** 600 Simulationen sind beim Netto rechnerisch etwa so genau wie sonst 10.000 (Beispieldatensatz). Ist der
Standardfehler des XL-Anteils noch zu groß, `n` erhöhen: viermal so viele Simulationen halbieren ihn. Ohne
Rückversicherung (`reinsurance = NULL`) wird nichts simuliert, dann genügt `n = 1`.

### Warum?

Ein Mittelwert braucht keinen Würfel. Liegen in einem Pool die Zahlungen 0, 0 und 300, ergeben 10.000 Ziehungen im
Mittel ungefähr 100, Zusammenzählen und Teilen genau 100. So wird jeder Teil behandelt:

| Teil | mit `exact = TRUE` |
|---|---|
| Schadenzahlungen | exakt: statt einer gezogenen Reserveklasse wird die Wahrscheinlichkeit jeder Klasse fortgeschrieben |
| Renten | exakt: Zahlung mal Überlebenswahrscheinlichkeit |
| IBNR | exakt: Mittel über alle Schäden des Pools |
| Quotenanteil | exakt |
| XL-Anteil | simuliert, denn Priorität und Limit hängen vom ganzen Verlauf eines Schadens ab; danach korrigiert |

Zur Korrektur: Lag das simulierte Brutto eines Schadens über dem exakten Wert, war meist auch sein XL-Anteil zu hoch und
wird entsprechend gesenkt, und umgekehrt.

Mittlerer Fehler bei 200 Simulationen, voller Beispieldatensatz, 100 Läufe. Netto heißt hier Brutto minus XL-Anteil:

| | Brutto | XL-Anteil | Netto | Netto je Anfalljahr |
|---|---:|---:|---:|---:|
| `exact = FALSE` | 0,38 % | 1,9 % | 0,34 % | 1,8 % |
| `exact = TRUE` | 0 | 0,93 % | 0,08 % | 0,24 % |

Für die gleiche Genauigkeit braucht das Netto damit rund 17-mal weniger Simulationen, der XL-Anteil rund 4-mal weniger. Der
Fehler je Anfalljahr ist über die Jahre summiert und auf die Gesamtsumme bezogen. Messung:
[`benchmarks/exact`](benchmarks/exact/README.md).

### Wann?

| Aufgabe | Empfehlung |
|---|---|
| Best Estimate, Cashflow, Reserve je Anfalljahr oder Schaden | `exact = TRUE` |
| Varianten vergleichen (Pools, Tail, Indizes, Rückversicherung) | `exact = TRUE`: Unterschiede im Brutto sind echt, kein Zufall |
| Portfolio ohne Rückversicherung | `exact = TRUE`, das Ergebnis steht sofort fest |
| Verteilung, Quantile, Value at Risk | `sicr_series()`, dort gibt es `exact` nicht |
| Zahlen aus sicr 1.1.1 mit gleichem Seed nachrechnen | `exact = FALSE` |

### Vor- und Nachteile

**Vorteile**

- Brutto und Quotenanteil sind frei von Zufallsfehlern und hängen weder von `seed` noch von `n` ab.
- Viel weniger Simulationen für die gleiche Genauigkeit, am deutlichsten je Anfalljahr und je Schaden.
- Die exakten Werte kosten unter 0,1 s, unabhängig von `n`.
- Mit der Simulation überprüfbar: `exact = FALSE` nähert sich mit wachsendem `n` denselben Werten.

**Nachteile**

- Nur Erwartungswerte, keine Aussage über die Streuung.
- Der XL-Anteil bleibt eine Schätzung mit Zufallsfehler. Je größer er im Portfolio ist, desto kleiner der Gewinn; der
  Faktor 17 gilt für den Beispieldatensatz.
- Bei gleichem `n` und mit Rückversicherung dauert ein Lauf rund ein Zehntel länger; der Gewinn kommt aus dem kleineren `n`.
- Die Zahlen weichen von einem Lauf mit `exact = FALSE` ab, auch bei gleichem Seed, denn dieser enthält noch den Zufallsfehler.
- „Exakt“ heißt exakt im Modell. Passen die Pools oder Annahmen nicht zum Portfolio, ändert `exact` daran nichts.
- Geprüft gegen die Simulation an 38 Portfolios, die meisten davon Varianten des Beispieldatensatzes. Bei einem ganz anderen
  Portfolio lohnt sich einmal der Vergleich mit `exact = FALSE` und großem `n`.

## Weiterlesen

| Datei | Inhalt |
|---|---|
| [`NEWS.md`](NEWS.md) | Versionen, behobene Fehler, strengere Eingaben |
| [Funktionskarte](https://56eli.github.io/aktuar3/) | Jede Funktion in sicr 1.1.1, nach PR #15 und heute |
| [`benchmarks/differential/`](benchmarks/differential/README.md) | Vergleich mit sicr 1.1.1 auf 40 Portfolios |
| [`benchmarks/multicore/`](benchmarks/multicore/README.md) | Testsatz, Speicher und Konvergenz mit mehreren Kernen |
| [`doku/GESCHWINDIGKEIT.md`](doku/GESCHWINDIGKEIT.md) | Schritte 1–5 aus Issue #10, Abschlussmessung, Verlauf aus Issue #3 |
| [`doku/CPP-NOTIZ.md`](doku/CPP-NOTIZ.md) | C++-Abwägung aus Issue #16, Auftrag für aktuar4 |
| [`benchmarks/issue-10/final/`](benchmarks/issue-10/final/README.md) | Rohdaten und Vergleichsskript der Abschlussmessung |

Lizenz wie sicr: [LICENSE.md](LICENSE.md).
