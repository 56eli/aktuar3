# Exakte Erwartungswerte (Versuch, nicht Teil des Pakets)

Ohne den XL-Anteil ist jede Schicht von `sicr()` linear in den Ziehungen. Ihr Erwartungswert, also das Ergebnis für
n gegen unendlich, lässt sich ohne Zufallszahlen berechnen: Die Reserveklasse eines Schadens ist eine Markow-Kette über
die Pools, Renten zählen mit ihrer Überlebenswahrscheinlichkeit, ein Spätschaden ist das Mittel der Schäden seines Pools.
Nur der XL-Anteil hängt vom ganzen Verlauf ab und braucht die Simulation.

```sh
Rscript benchmarks/exact/check.R --lib=<lib>       # sicr() gegen die exakten Werte, 38 Portfolios, etwa 1,5 Minuten
Rscript benchmarks/exact/precision.R --lib=<lib>   # wie viele Realisationen das spart, etwa 1 Minute
```

## Ergebnis (2026-12-22 UTC, Cloud-VM, 4 Kerne, R 4.3.3)

- Rechenzeit der exakten Werte für den vollen Beispieldatensatz: 0,13 s, unabhängig von n.
- `check.R`: 137 Schichten, n = 2.000: größte Abweichung 2,7 Standardfehler, Streuung der z-Werte 1,09 (erwartet 1).
  Viele Portfolios ziehen dieselben Zufallszahlen, die Werte sind also nicht unabhängig.
- `precision.R`, relativer Fehler der Gesamtsumme bei n = 200 (Wurzel des mittleren quadratischen Fehlers, 60 Läufe):

| | heute | mit exakten Werten | Realisationen für gleiche Genauigkeit |
|---|---:|---:|---:|
| Brutto | 0,45 % | 0 | keine |
| XL-Anteil | 1,74 % | 1,14 % | 2,3-mal weniger |
| Netto | 0,39 % | 0,10 % | 14-mal weniger |

- Gilt für die Gesamtsummen. Je Anfalljahr oder Zelle ist die Korrektur des XL-Anteils nicht gemessen.
- Quantile und `sicr_series()` brauchen weiter einzelne Realisationen.

## Weitere Versuche

- 10 Realisationen der bekannten Schäden gemeinsam und Ereignisse geschlossener Schäden direkt gezogen: 1,8 statt 2,6 ms je
  Realisation für diesen Schritt, rund 15 % der Gesamtzeit. Andere Zufallszahlen, gleiche Verteilung (z unter 1,4 bei
  2.000 Realisationen). Nicht übernommen: wenig Gewinn für geänderte Ergebnisse je Seed.
