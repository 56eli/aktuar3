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
