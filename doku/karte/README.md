# Funktionskarte und Versionsseiten (GitHub Pages)

`docs/` wird aus den Vorlagen und Daten in diesem Ordner gebaut:

```sh
python3 doku/karte/gen.py 3007 docs/3007/index.html
python3 doku/karte/gen.py 3008 docs/3008/index.html
python3 doku/karte/gen.py landing docs/index.html
python3 doku/studie/gen.py 3007 docs/3007/studie
python3 doku/studie/gen.py 3008 docs/3008/studie
```

`landing` baut die Versionsseite nach `docs/index.html` (Standardziel ohne Pfad), `3007` und `3008` je eine
Funktionskarte nach `docs/<release>/index.html`. Die Lernseite jeder Release liegt daneben unter
`docs/<release>/studie/`. `docs/studie/` enthält Weiterleitungen der alten Adressen auf `docs/3008/studie/`.

Eingaben in diesem Ordner:

- `fns.tsv`: alle Funktionen der drei Stände (sicr 1.1.1 `8401485`, aktuar3 1.1.1.3007 `84450c2`, aktuar3 1.1.1.3008
  `0733c37`), aus `extract.R` (Zeilen, Komplexität grob, Fingerabdruck des Funktionskörpers, aufgerufene Namen, erste
  und letzte Quelltextzeile für die GitHub-Links; die Commits stehen in `gen.py` unter `SHA`). Aufruf je Stand:
  `LC_ALL=C.utf8 Rscript doku/karte/extract.R v3008 <R-Ordner>`; eine UTF-8-Locale ist nötig, sonst ändern sich
  Fingerabdrücke.
- `touch.json`: je gemergtem PR die Funktionen, die er neu angelegt, geändert oder entfernt hat; gemessen durch
  `extract.R` an jedem Merge auf main und dem Vergleich mit dem Merge davor.
- `prtitles.json`: PR-Titel. `prnotes.json`: deutsche Kurznotizen je PR (Art, Grund, gemessener Gewinn mit Umfang und
  der Zeile im PR-Text, aus der er stammt). `fehler111`: behobene 1.1.1-Fehler mit Text und den Funktionen (`fn`), in
  denen sie behoben sind; daraus entstehen die orangen Linien und Zahlen;
  `ergebnis` markiert Fehler, die Ergebnisse änderten. `gen.py` bricht ab, wenn eine Funktion nicht auf der
  Karte steht oder der PR sie laut `touch.json` nicht berührt hat.
- `page.html`: Vorlage für die Funktionskarte; `landing.html`: Vorlage für die Versionsseite. Laufzeiten der
  Versionskarten: Tabelle „Geschwindigkeit“ im README, in `gen.py` unter `SPEED_TXT` je Release. Abschnitt „Stimmen
  die Ergebnisse noch?“ und „Neu in aktuar3“: fest in `gen.py` unter `PAGE`, Quelle
  `benchmarks/differential/README.md`; nach einem neuen Lauf dort anpassen. Release-Datum, PR, CI-Lauf und Kurztext
  stehen in `RELEASES` in `gen.py`.

Ab 1200 px Breite zeigt die Seite die gezeichnete Karte, darunter dieselben Funktionen als Karten „vorher → nachher“.
`#funktionsname` in der Adresse öffnet die neueste Fassung der Funktion.
