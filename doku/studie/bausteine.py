"""Texte der Lernseite. Die Reihenfolge auf der Seite bestimmt GRUPPEN: zuerst, was mit wenig Aufwand viel bringt.

stellen:    (Datei, von, bis[, Einleitung]), Zeilen in sicr 1.1.1
heute:      Einleitung dazu, leer wenn der Code für sich spricht
heute_code: (Datei, von, bis), Zeilen in aktuar3 beim Commit HEUTE in gen.py
schritt:    Stelle im Ablauf der Vignette
Die Prüfung zum Nachrechnen steht in pruefen/<id>.R und ist so auf 1.1.1 gelaufen.
"""

SCHRITTE = {
    "eingabe": "Eingabedaten prüfen", "pools": "Pools bilden", "special": "Special Claims",
    "vorbereiten": "Großschäden vorbereiten", "simulieren": "Großschäden simulieren", "verdichten": "Großschäden je Anfalljahr",
    "klein": "Kleinschäden", "excel": "Excel-Ausgabe", "plots": "Plots und Backtesting",
}

# (Kennung, Überschrift, Einleitung, Nutzen im Überblick, Aufwand im Überblick, Bausteine der Reihe nach)
GRUPPEN = [
    ('sofort',
     'Zuerst: viel Nutzen für wenig Aufwand',
     'Jede Änderung lässt sich einzeln einbauen.',
     'Die Laufzeit mit Fortschrittsanzeige sinkt um 57 %, vier Rechenfehler bei unsortierten oder vertippten Eingaben sind behoben und der Excel-Export der Vignette läuft durch.',
     '7 Änderungen, knapp 40 Zeilen',
     ['pause', 'quote', 'exposure', 'history', 'rollout', 'excel', 'xl']),
    ('umbau',
     'Danach: der große Umbau',
     '',
     'Die Laufzeit sinkt um 97 %. Zusätzlich kann <code>sicr()</code> mehrere Kerne nutzen und den Best Estimate brutto ohne Zufallsfehler ausrechnen.',
     '<code>sicr()</code> wird weitgehend neu geschrieben',
     ['aufteilen', 'schleife', 'cores', 'exact']),
    ('absichern',
     'Bei Gelegenheit: kleine Absicherungen',
     'Diese Fehler treten nur bei ungewöhnlichen Eingaben auf. Der Umbau behebt sie nicht von selbst.',
     'Ungültige Eingaben führen zu einer Meldung statt zu falschen Ergebnissen.',
     '6 Änderungen, 17 Zeilen',
     ['n', 'mortality', 'kleinnull', 'tail', 'backtesting', 'output']),
    ('tempo',
     'Nur ohne den Umbau: kleine Beschleunigungen',
     'Der große Umbau ersetzt die meisten dieser Stellen.',
     'Alle fünf zusammen senken die Laufzeit um 16 %.',
     '5 Änderungen, 30 Zeilen',
     ['summen', 'renten', 'cum2inc', 'ibnrxl', 'ibnrzahlung']),
]

# Balken im Überblick: 100 Realisierungen mit Fortschrittsanzeige in Sekunden
BALKEN = [("sicr 1.1.1", 22.4), ("nach dem ersten Paket", 9.7), ("nach dem großen Umbau (aktuar3 heute)", 0.6)]

# Je Änderung: Nutzen (1 bis 4), was man davon hat, Aufwand (1 bis 4), Fazit unter „Lohnt sich das?“, falls etwas zu beachten ist
STUFEN_NUTZEN = ["gering", "mittel", "hoch", "sehr hoch"]
STUFEN_AUFWAND = ["sehr klein", "klein", "mittel", "groß"]
WERT = {
    'pause': (4, '47 % weniger Laufzeit mit Anzeige', 1, ''),
    'quote': (4, 'kein falscher Quotenanteil mehr (im Beispiel 59 % zu hoch)', 1, ''),
    'exposure': (3, 'keine IBNR-Schäden mehr im falschen Jahr', 1, ''),
    'history': (3, 'kein falscher XL-Anteil mehr (im Beispiel 24 % zu niedrig)', 1, ''),
    'rollout': (3, 'Reserve bleibt trotz Tippfehler erhalten', 1, ''),
    'excel': (3, 'Export der Vignette läuft durch', 1, ''),
    'xl': (2, '14 % weniger Laufzeit', 2, 'Nur, wenn der große Umbau noch warten soll. Dort ist diese Auswahl schon enthalten.'),
    'aufteilen': (1, 'Grundlage für 9 bis 11', 3, 'Sehr empfehlenswert. Allein bringt dieser Schritt noch nichts, aber die 24-mal so schnelle Simulation, mehrere Kerne und exakte Erwartungswerte bauen darauf auf.'),
    'schleife': (4, '96 % weniger Laufzeit', 4, ''),
    'cores': (3, 'mit 4 Kernen weitere 70 % weniger Laufzeit', 3, 'Erst ab einigen hundert Realisierungen, denn das Starten der Prozesse kostet Zeit.'),
    'exact': (3, 'Best Estimate brutto ohne Zufallsfehler', 3, 'Ja, wenn es um den Best Estimate geht. Verteilungen und Quantile brauchen weiterhin die Simulation.'),
    'n': (2, 'Meldung statt zu kleiner Ergebnisse', 1, ''),
    'mortality': (2, 'ungültige Sterbetafeln werden gemeldet', 1, ''),
    'kleinnull': (1, 'Nullen statt <code>NULL</code> ohne Rückversicherung', 1, ''),
    'tail': (1, 'Meldung statt falscher Pools', 1, ''),
    'backtesting': (1, 'Meldung statt Diagramm ohne Aussage', 1, ''),
    'output': (1, 'Rückgabe passt zur Warnung', 1, ''),
    'summen': (1, 'weniger Speicherbedarf', 1, ''),
    'renten': (1, '6-mal so schnelle Suche nach neuen Renten', 1, ''),
    'cum2inc': (1, 'einfachere Zeile', 1, ''),
    'ibnrxl': (1, 'keine wiederholte Berechnung', 2, ''),
    'ibnrzahlung': (1, '7 Zeilen weniger Code', 2, ''),
}

KLEINE = ('Laufzeit', 'einzeln nicht messbar', 'alle fünf <a href="#tempo">kleinen Beschleunigungen</a> zusammen 11,0 → 9,2 s')
VORHER_NACHHER = "<p>Das Skript vor und nach der Änderung im selben Ordner ausführen. Beim zweiten Mal muss <code>TRUE</code> erscheinen.</p>"

BAUSTEINE = [
    dict(
        id='aufteilen', schritt='simulieren', patch=False,
        titel='Zuerst sicr() in zwei Teile zerlegen',
        ort='<code>sicr()</code>',
        kurz='Die Vorbereitung der Daten und die Simulation werden zwei getrennte Funktionen.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', ''),
            ('Laufzeit', 'unverändert', ''),
            ('Aufwand', 'viele Zeilen ziehen um, wenig neue Logik', ''),
        ],
        warum="""<p><code>.sicr_prepare()</code> berechnet alles, was nicht vom Zufall abhängt: Übergangsfaktoren, Indizes, Pools und die erwarteten IBNR-Schäden.
<code>.sicr_simulate()</code> zieht damit die Realisierungen.</p>
<p>Mehrere Kerne, die exakte Rechnung und <code>sicr_series()</code> verwenden dieselben vorbereiteten Daten.</p>
<p>Beim Umbau zieht zuerst der Code vor der Schleife um, dann die Schleife, dann die Ausgabe. Nach jedem Schritt prüft <code>identical()</code>
bei gleichem <code>seed</code>, ob das Ergebnis noch stimmt.</p>""",
        heute='',
        heute_code=[('R/sicr.R', 148, 176)],
    ),
    dict(
        id='schleife', schritt='simulieren', patch=False,
        titel='Die Schleife nur das rechnen lassen, was sich ändert',
        ort='<code>sicr()</code>, Schleife über die Realisierungen',
        kurz='sicr 1.1.1 füllt in jeder Realisierung ein Array mit 2,4 Millionen Feldern, von denen die meisten 0 sind. aktuar3 berechnet nur die übrigen.',
        werte=[
            ('Ergebnisse', 'gleich bis auf Rundung', 'größte relative Abweichung 1,7e-10'),
            ('Laufzeit', '11,8 → 0,5 s', '100 Realisierungen ohne Anzeige'),
            ('Aufwand', 'mehrere hundert Zeilen', ''),
            ('Setzt voraus', '<a href="#aufteilen">Aufteilung</a>', 'nicht zwingend, aber hilfreich'),
        ],
        warum="""<ul><li><b>Nur offene Schäden verfolgen.</b> Abgeschlossene Schäden (Reserveklasse 0) werden nur weitergeführt, wenn sie wieder aufleben.</li>
<li><b>Alle Zufallszahlen auf einmal ziehen.</b> Zahlen und Reihenfolge bleiben dieselben.</li>
<li><b>Pools hintereinander ablegen.</b> <code>.pool_table()</code> macht aus den verschachtelten Listen einfache Vektoren.</li>
<li><b>Nur Zahlungen speichern, die nicht 0 sind.</b> Das große Array entfällt.</li>
<li><b>Alle neuen Renten einer Realisierung in einem Aufruf abwickeln.</b></li>
<li><b>Den XL nur dort rechnen, wo er greifen kann</b>, wie bei <a href="#xl">Änderung 7</a>.</li></ul>
<p>Der Code ist dadurch schwerer zu lesen, weil er mit Feldnummern statt mit ganzen Matrizen arbeitet.</p>
<p>Zum Vergleichen eignet sich <code>all.equal()</code> statt <code>identical()</code>, weil sich die Reihenfolge der Additionen ändert.</p>""",
        heute='<p><code>.sicr_sample_known()</code> ersetzt die Schleife über die Jahre:</p>',
        heute_code=[('R/sicr.R', 588, 653)],
    ),
    dict(
        id='mortality', schritt='eingabe',
        titel='Ein Tippfehler legt die Prüfung der Sterbetafel lahm',
        ort='<code>mortality_ok()</code>',
        kurz='Die Funktion meldet nie eine Sterbewahrscheinlichkeit außerhalb von 0 bis 1, weil der Spaltenname vertippt ist.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bei gültiger Sterbetafel'),
            ('Aufwand', '1 Zeile', ''),
        ],
        stellen=[
            ('R/data_checks.R', 684, 688),
        ],
        warum="""<p>Im Code steht <code>Probabilty</code> statt <code>Probability</code>. Eine Spalte, die es nicht gibt, ist in R <code>NULL</code>, und
<code>any(NULL &lt; 0)</code> ergibt <code>FALSE</code>.</p>""",
        pruefen_text='<p>Die Sterbetafel enthält eine negative Wahrscheinlichkeit. sicr 1.1.1 liefert <code>TRUE</code>, nach der Änderung kommt <code>FALSE</code> mit einem Hinweis.</p>',
        heute='',
        heute_code=[('R/data_checks.R', 587, 591)],
    ),
    dict(
        id='tail', schritt='pools',
        titel='Ein Tail ab Jahr 2 führt zu falschen Pools',
        ort='<code>generate_pools()</code>',
        kurz='Bei <code>start_of_tail = 2</code> entstehen vor dem Tail zwei Pools, obwohl es dort keinen geben dürfte.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'ab <code>start_of_tail = 3</code>'),
            ('Aufwand', '5 neue Zeilen', ''),
        ],
        stellen=[
            ('R/generate_pools.R', 67, 73),
        ],
        warum="""<p>Die Schleife läuft über <code>2:(start_of_tail - 1)</code>, hier also über <code>2:1</code>. R zählt dann rückwärts, statt die Schleife auszulassen.
<code>pools2matrix()</code> schließt aus der Zahl der Pools, dass der Tail erst in Jahr 4 beginnt.</p>""",
        pruefen_text='<p>Richtig wären 2, 1 und 0 Pools vor dem Tail. sicr 1.1.1 kommt auf 2, 1 und 2, nach der Änderung endet der letzte Aufruf mit einer Meldung.</p>',
        heute='<p>aktuar3 prüft auch das Ende des Tails und ob beide Werte ganze Zahlen sind.</p>',
        heute_code=[('R/basic.R', 348, 357)],
    ),
    dict(
        id='rollout', schritt='special',
        titel='Bei einem vertippten Rollout_type verschwindet die Reserve',
        ort='<code>roll_out_single_claim()</code>',
        kurz='Bei einem unbekannten <code>Rollout_type</code> kündigt die Warnung eine lineare Abwicklung an, die künftigen Zahlungen sind aber alle 0. Dafür reicht schon <code>"Linear"</code> mit großem L.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei unbekanntem <code>Rollout_type</code>'),
            ('Aufwand', '2 Zeilen', 'davon eine im Text der Warnung'),
        ],
        stellen=[
            ('R/special_claims.R', 28, 34),
        ],
        warum='<p>Der Ersatzwert landet in <code>art</code>, abgefragt wird danach aber <code>type</code>. Kein Fall passt, und der vorbereitete Vektor mit 250 Nullen kommt unverändert zurück.</p>',
        pruefen_text='<p>Beide Summen müssten 1.000.000 ergeben. In sicr 1.1.1 ist die zweite 0.</p>',
        heute='',
        heute_code=[('R/special_claims.R', 28, 33)],
    ),
    dict(
        id='n', schritt='vorbereiten',
        titel='n muss eine ganze Zahl sein',
        ort='<code>sicr()</code>, am Anfang',
        kurz='Mit <code>n = 2.5</code> simuliert <code>sicr()</code> zweimal, teilt aber durch 2,5. Das Ergebnis ist 20 % zu klein.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bei gültigem <code>n</code>'),
            ('Aufwand', '5 neue Zeilen', ''),
        ],
        stellen=[
            ('R/sicr.R', 127, 133),
        ],
        warum="""<p><code>seq(2.5)</code> ergibt nur zwei Durchläufe. Bei <code>n = 0</code> zählt <code>seq(0)</code> rückwärts von 1 bis 0, und die Division durch 0
liefert <code>NaN</code>. Das kann passieren, wenn <code>n</code> berechnet wird.</p>""",
        pruefen_text='<p>In sicr 1.1.1 liefert der zweite Aufruf 95.086.007 statt 118.857.509 und der dritte <code>NaN</code>. Nach der Änderung bricht der zweite mit einer Meldung ab.</p>',
        heute='<p>Die Hilfsfunktion prüft auch das <code>n</code> von <code>sicr_series()</code>.</p>',
        heute_code=[('R/sicr.R', 178, 184)],
    ),
    dict(
        id='exposure', schritt='vorbereiten',
        titel='Die Reihenfolge im Exposure darf keine Rolle spielen',
        ort='<code>prepare_ibnr()</code>',
        kurz='Ist <code>exposure</code> nicht nach Anfalljahr sortiert, landen IBNR-Schäden ohne Meldung im falschen Jahr.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei unsortiertem <code>exposure</code>'),
            ('Aufwand', '3 neue Zeilen', ''),
        ],
        stellen=[
            ('R/ibnr.R', 367, 375),
        ],
        warum="""<p><code>get_expected_ibnr_numbers()</code> setzt die Vergangenheit auf 0 und erkennt sie an der Zeilennummer statt am Anfalljahr.</p>
<table><tr><th>IBNR-Schäden</th><th>sortiert</th><th>2022 und 2023 vertauscht, sicr 1.1.1</th><th>vertauscht, mit Änderung</th></tr>
<tr><td>Anfalljahr 2022</td><td>7</td><td>11</td><td>7</td></tr>
<tr><td>Anfalljahr 2023</td><td>12</td><td>7</td><td>12</td></tr>
<tr><td>alle Anfalljahre</td><td>43</td><td>42</td><td>43</td></tr>
<tr><td>Zahlungen, n = 100</td><td>18.537.106</td><td>18.314.069</td><td>18.537.106</td></tr></table>
<p>Ist die Tabelle ganz umgedreht, bricht <code>sicr()</code> mit „invalid 'times' argument“ ab.</p>""",
        pruefen_text='<p>Beide Tabellen müssten gleich sein.</p>',
        heute='<p>aktuar3 nennt zusätzlich fehlende Anfalljahre in der Meldung.</p>',
        heute_code=[('R/ibnr.R', 412, 419)],
    ),
    dict(
        id='history', schritt='vorbereiten',
        titel='Jeder Schaden soll seine eigene Historie bekommen',
        ort='<code>sicr()</code>, am Anfang',
        kurz='<code>history</code> und <code>large_claims_list</code> werden Zeile für Zeile zugeordnet. Sind sie unterschiedlich sortiert, bekommt ein Schaden die Zahlungen eines anderen.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei abweichender Reihenfolge'),
            ('Aufwand', '5 neue Zeilen', ''),
        ],
        stellen=[
            ('R/sicr.R', 139, 142),
        ],
        warum="""<p>Das passiert, sobald man eines der beiden Objekte sortiert oder filtert. Die Änderung ordnet über die Schadennummern in den Zeilennamen von
<code>history</code> zu. Fehlt eine Schadennummer, bleibt es bei der alten Zuordnung.</p>
<p>Im Prüfskript fällt der XL-Anteil von 7.492.459 auf 5.710.502, nur weil nach Schadennummer sortiert wurde.</p>""",
        pruefen_text='<p>Beide Zahlen müssten 7.492.459 sein. In sicr 1.1.1 ist die zweite 5.710.502. Gerechnet wird mit 5 Realisierungen und ohne Renten.</p>',
        heute='<p>aktuar3 bricht ab, wenn ein Schaden fehlt oder doppelt vorkommt.</p>',
        heute_code=[('R/reinsurance.R', 283, 305)],
    ),
    dict(
        id='pause', schritt='simulieren',
        titel='Die Fortschrittsanzeige kommt ohne Pause aus',
        ort='<code>sicr()</code>, in der Schleife über die Realisierungen',
        kurz='Bei eingeschalteter Anzeige wartet <code>sicr()</code> nach jeder Realisierung eine Zehntelsekunde.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            ('Laufzeit', '21,6 → 11,5 s', '100 Realisierungen mit Anzeige'),
            ('Aufwand', '1 Zeile löschen', ''),
        ],
        stellen=[
            ('R/sicr.R', 426, 438),
        ],
        warum='<p>Die Anzeige braucht <code>Sys.sleep(0.1)</code> nicht, weil <code>flush.console()</code> sie bereits aktualisiert. Bei 10.000 Realisierungen kostet die Pause knapp 17 Minuten.</p>',
        pruefen_text='<p>Das Skript misst 50 Realisierungen mit und ohne Anzeige. In sicr 1.1.1 liegen rund 5 Sekunden dazwischen.</p>',
        heute='<p>aktuar3 aktualisiert die Anzeige höchstens einmal pro Sekunde. Das lohnt sich erst nach dem großen Umbau.</p>',
        heute_code=[('R/basic.R', 490, 494)],
    ),
    dict(
        id='renten', schritt='simulieren',
        titel='Nach dem Tail entstehen keine neuen Renten mehr',
        ort='<code>sicr()</code>, in der Schleife über die Realisierungen',
        kurz='sicr 1.1.1 sucht in allen 250 künftigen Jahren nach neuen Renten, obwohl nach <code>end_of_tail</code> keine mehr entstehen.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '2 Zeilen', ''),
        ],
        stellen=[
            ('R/sicr.R', 463, 470),
        ],
        warum='<p>Im Beispiel endet der Tail nach 50 Jahren. Die Suche geht dann nur noch durch ein Fünftel der 985.000 Felder. Das Objekt <code>array</code> wird nirgends verwendet und kann entfallen.</p>',
        pruefen_text=VORHER_NACHHER,
        heute='<p>aktuar3 merkt sich neue Renten schon beim Ziehen.</p>',
        heute_code=[('R/sicr.R', 684, 700)],
    ),
    dict(
        id='summen', schritt='simulieren',
        titel='Nur aufsummieren, was am Ende gebraucht wird',
        ort='<code>sicr()</code>, in der Schleife über die Realisierungen',
        kurz='Nach jeder Realisierung werden zwölf Matrizen aufaddiert. Ohne <code>detailed_export</code> werden acht davon am Ende verworfen.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '7 neue Zeilen', ''),
        ],
        stellen=[
            ('R/sicr.R', 419, 424, 'Welche Matrizen gebraucht werden, steht schon vor der Schleife fest:'),
            ('R/sicr.R', 500, 501, 'In der Schleife werden dann nur noch diese addiert:'),
        ],
        warum='<p>Jede Realisierung kostet 2,4 Millionen Additionen und ein neues Array. In die Ausgabe kommen nur Schadenzahlungen, aktive Renten, künftige Renten und deren Summe.</p>',
        pruefen_text=VORHER_NACHHER,
        heute='<p>aktuar3 braucht das Array nicht mehr und addiert nur Zahlungen, die nicht 0 sind.</p>',
        heute_code=[('R/sicr.R', 871, 882)],
    ),
    dict(
        id='xl', schritt='simulieren',
        titel='Den XL nur rechnen, wo er greifen kann',
        ort='<code>sicr()</code>, in der Schleife über die Realisierungen',
        kurz='Im Beispiel erreichen nur 98 von 788 Großschäden jemals den XL. sicr 1.1.1 rechnet ihn trotzdem in jeder Realisierung für alle.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            ('Laufzeit', '11,1 → 9,6 s', '100 Realisierungen ohne Anzeige'),
            ('Aufwand', '19 neue Zeilen', ''),
        ],
        stellen=[
            ('R/sicr.R', 409, 416, 'Vor der Schleife werden zwei Werte je Schaden berechnet, die sich während der Simulation nicht ändern:'),
            ('R/sicr.R', 504, 513, 'In der Schleife entscheiden sie, welche Schäden überhaupt an <code>xl_cashflow()</code> gehen:'),
        ],
        warum="""<p>Ein Schaden wird ausgelassen, wenn die Summe seiner positiven Zahlungen unter der niedrigsten möglichen Priorität bleibt. Rückflüsse und Quote
zählen dabei nicht mit, weil sie den Betrag nur verringern. So fehlt nie ein Schaden, der den XL erreicht.</p>
<p>Im Beispiel bleiben im Schnitt 223 Schäden übrig. Je höher die Priorität, desto größer ist die Ersparnis.</p>""",
        pruefen_text='<p>Die Tabelle zeigt, wie viele Schäden den XL erreichen.</p>' + VORHER_NACHHER,
        heute='<p>aktuar3 berücksichtigt auch die Quote und bereitet alles, was nur von der Historie abhängt, vor der Schleife vor.</p>',
        heute_code=[('R/reinsurance.R', 409, 421)],
    ),
    dict(
        id='cum2inc', schritt='simulieren',
        titel='cum2inc() muss die Matrix nicht drehen',
        ort='<code>cum2inc()</code>, aufgerufen von <code>xl_cashflow()</code>',
        kurz='Die Differenz benachbarter Spalten lässt sich direkt berechnen, ohne die Matrix zweimal zu transponieren.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '1 Zeile', ''),
        ],
        stellen=[
            ('R/basic.R', 450, 460),
        ],
        warum='<p><code>diff()</code> arbeitet nur entlang der Spalten und braucht deshalb zweimal <code>t()</code>. Die neue Zeile zieht die Matrix ohne letzte Spalte von der Matrix ohne erste Spalte ab.</p>',
        pruefen_text='<p>Das Skript vergleicht beide Fassungen und muss <code>TRUE</code> ausgeben.</p>',
        heute='',
        heute_code=[('R/basic.R', 442, 450)],
    ),
    dict(
        id='ibnrzahlung', schritt='simulieren',
        titel='Zahlungen für IBNR-Schäden direkt in eine Matrix schreiben',
        ort='<code>sample_ibnr()</code> in <code>sicr()</code>',
        kurz='Die Zahlungen der IBNR-Schäden kommen ohne den Umweg über <code>Vectorize()</code> direkt in eine Matrix.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '8 neue Zeilen, 15 entfallen', ''),
        ],
        stellen=[
            ('R/sicr.R', 203, 218, 'Diese beiden Hilfsfunktionen werden nicht mehr gebraucht:'),
            ('R/sicr.R', 224, 229, 'Stattdessen kommen die Zahlungen direkt in eine Matrix:'),
        ],
        warum='<p><code>Vectorize()</code> ruft die Funktion trotzdem für jeden Schaden einzeln auf. Danach muss R die Teile zusammensetzen und transponieren.</p>',
        pruefen_text=VORHER_NACHHER,
        heute='<p>aktuar3 verschiebt nur Zahlungen, die nicht 0 sind.</p>',
        heute_code=[('R/sicr.R', 981, 998)],
    ),
    dict(
        id='ibnrxl', schritt='simulieren',
        titel='XL-Indizes der IBNR-Schäden nur einmal berechnen',
        ort='<code>sample_ibnr()</code> in <code>sicr()</code>',
        kurz='sicr 1.1.1 berechnet die XL-Indizes der IBNR-Schäden in jeder Realisierung neu, obwohl sie sich nie ändern.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '11 neue Zeilen', ''),
        ],
        stellen=[
            ('R/sicr.R', 409, 416, 'Die Berechnung für die IBNR-Schäden wandert vor die Schleife:'),
            ('R/sicr.R', 247, 259, 'In <code>sample_ibnr()</code> wird das Ergebnis nur noch übergeben:'),
        ],
        warum='<p>Zahl und Anfalljahre der IBNR-Schäden stehen vor der Simulation fest. <code>xl_cashflow()</code> hat mit <code>xl_indices_per_claim</code> schon den passenden Parameter, der bei den bekannten Schäden auch genutzt wird.</p>',
        pruefen_text=VORHER_NACHHER,
        heute='<p>aktuar3 bereitet auch Priorität, Limit und Quote vor der Schleife vor.</p>',
        heute_code=[('R/sicr.R', 939, 947)],
    ),
    dict(
        id='output', schritt='simulieren',
        titel='xl_cashflow() tut nicht, was die Warnung ankündigt',
        ort='<code>xl_cashflow()</code>',
        kurz='Bei einem ungültigen <code>output</code> kündigt die Warnung nur die künftigen Jahre an, zurück kommen aber alle.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei ungültigem <code>output</code>'),
            ('Aufwand', '1 Zeile', ''),
        ],
        stellen=[
            ('R/reinsurance.R', 310, 325),
        ],
        warum='<p><code>output == "future"</code> vergleicht, statt zuzuweisen. <code>sicr()</code> selbst ruft die Funktion nie so auf.</p>',
        pruefen_text='<p>Beide Aufrufe müssten 250 Spalten liefern. In sicr 1.1.1 sind es beim zweiten 285.</p>',
        heute='',
        heute_code=[('R/reinsurance.R', 461, 464)],
    ),
    dict(
        id='quote', schritt='verdichten',
        titel='Die Quote muss zum Anfalljahr passen',
        ort='<code>aggregate_large_claims_results()</code>, <code>compute_special_claims()</code> und <code>compute_small_claims()</code>',
        kurz='Ist <code>reinsurance</code> nicht nach Anfalljahr sortiert, rechnet sicr 1.1.1 ohne Meldung mit der Quote eines anderen Jahres.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei unsortiertem <code>reinsurance</code>'),
            ('Aufwand', '3 Zeilen', ''),
        ],
        stellen=[
            ('R/aggregate_large_claims_results.R', 189, 194, 'Bei den Großschäden:'),
            ('R/special_claims.R', 347, 350, 'Bei den Special Claims:'),
            ('R/small_claims.R', 610, 613, 'Bei den Kleinschäden:'),
        ],
        warum="""<p><code>%in%</code> liefert die Quoten in der Reihenfolge der Tabelle. <code>match()</code> sucht zu jedem Anfalljahr die passende Zeile, wie es
<code>sicr()</code> und <code>xl_cashflow()</code> schon tun. <code>reinsurance_ok()</code> prüft die Reihenfolge nicht.</p>
<p>Künftiger Quotenanteil der Großschäden bei umgedrehter Tabelle (100 Realisierungen):</p>
<table><tr><th>Anfalljahr</th><th>sortiert</th><th>umgedreht, sicr 1.1.1</th><th>umgedreht, mit Änderung</th></tr>
<tr><td>1989</td><td>229.319</td><td>91.728</td><td>229.319</td></tr>
<tr><td>2006</td><td>502.094</td><td>502.094</td><td>502.094</td></tr>
<tr><td>2023</td><td>2.145.432</td><td>5.363.580</td><td>2.145.432</td></tr>
<tr><td>alle Jahre</td><td>37.004.137</td><td>58.682.255</td><td>37.004.137</td></tr></table>
<p>2006 stimmt nur, weil es in der Mitte der Tabelle steht.</p>""",
        pruefen_text='<p>Beide Summen müssten 141.470.291 sein. In sicr 1.1.1 ist die zweite 148.814.212. Anders als in der Tabelle zählt hier die Historie mit, bei 5 Realisierungen.</p>',
        heute='<p>Alle drei Stellen nutzen dieselbe Hilfsfunktion, die bei einem fehlenden Anfalljahr abbricht.</p>',
        heute_code=[('R/reinsurance.R', 271, 280)],
    ),
    dict(
        id='kleinnull', schritt='klein',
        titel='Kleinschäden ohne Rückversicherung: Nullen statt nichts',
        ort='<code>compute_small_claims()</code>',
        kurz='Ohne Rückversicherung ist <code>small_ceded_quota_payments</code> leer statt eine Matrix mit Nullen.',
        werte=[
            ('Ergebnisse', 'werden ergänzt', 'nur ohne <code>reinsurance</code>'),
            ('Aufwand', '1 Zeile', ''),
        ],
        stellen=[
            ('R/small_claims.R', 607, 615),
        ],
        warum='<p>Abgefragt wird der Text <code>"reinsurance"</code> statt des Objekts. Ein Text ist nie <code>NULL</code>, deshalb überschreibt das leere Ergebnis die vorbereiteten Nullen.</p>',
        pruefen_text='<p>sicr 1.1.1 liefert <code>NULL</code>, nach der Änderung sind es 35 Zeilen und 285 Spalten.</p>',
        heute='',
        heute_code=[('R/small_claims.R', 620, 627)],
    ),
    dict(
        id='excel', schritt='excel',
        titel='Der Excel-Export bleibt bei vielen Blättern hängen',
        ort='<code>add_sicr_worksheet()</code> und <code>add_sicr_aggr_worksheet()</code>',
        kurz='Ab vier Blättern, die mit <code>%&gt;%</code> aneinanderhängen, wird der Export nicht mehr fertig.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', ''),
            ('Laufzeit', 'über 110 → 0,7 s', 'vier Blätter; sicr 1.1.1 nach 110 s abgebrochen'),
            ('Aufwand', '6 neue Zeilen', ''),
        ],
        stellen=[
            ('R/Excel_Output.R', 34, 38, 'In <code>add_sicr_worksheet()</code>:'),
            ('R/Excel_Output.R', 257, 261, 'In <code>add_sicr_aggr_worksheet()</code>:'),
        ],
        warum="""<p>R berechnet ein Argument erst, wenn es gebraucht wird. Jedes Blatt stößt deshalb mitten in seiner eigenen Kette den Bau des vorigen an. Ab vier Blättern
ist das zu tief verschachtelt, und R beginnt auf jeder Ebene von vorn. <code>force(workbook)</code> stellt die Mappe gleich zu Beginn fertig.</p>
<p>Die 32 Blätter der Vignette brauchen damit rund 8 Sekunden. Getestet mit openxlsx2 1.32, andere Versionen können sich anders verhalten.</p>""",
        pruefen_text='<p>Das Skript misst Mappen mit einem bis vier Blättern. Mit sicr 1.1.1 muss man es nach der dritten abbrechen.</p>',
        heute='',
        heute_code=[('R/Excel_Output.R', 34, 37)],
    ),
    dict(
        id='backtesting', schritt='plots',
        titel='Backtesting braucht mindestens ein neues Jahr',
        ort='<code>backtesting_multiyears()</code>',
        kurz='Ohne neues Jahr nach <code>last_orig_year</code> gibt es nichts zu vergleichen, sicr 1.1.1 zeichnet trotzdem ein Diagramm.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'sobald ein neues Jahr vorliegt'),
            ('Aufwand', '4 neue Zeilen', ''),
        ],
        stellen=[
            ('R/plots.R', 1982, 1990),
        ],
        warum='<p>Die Schleife läuft über <code>1:0</code>, also rückwärts. Im Code ist die fehlende Prüfung schon als Kommentar vorgemerkt.</p>',
        pruefen_text='<p>sicr 1.1.1 liefert eine Tabelle mit den Jahren 2024 und 2023, nach der Änderung kommt eine Meldung.</p>',
        heute='',
        heute_code=[('R/plots.R', 1511, 1514)],
    ),
    dict(
        id='exact', schritt='simulieren', patch=False,
        titel='Erwartungswerte ausrechnen statt simulieren',
        ort='<code>sicr(exact = TRUE)</code> in aktuar3',
        kurz='Schadenzahlungen, Renten, IBNR und Quote lassen sich ohne Zufallszahlen ausrechnen. Nur der XL wird weiter simuliert.',
        werte=[
            ('Ergebnisse', 'andere Zahlen', 'gleicher Erwartungswert, brutto ohne Zufallsfehler'),
            ('Laufzeit', '60 → 3,6 s', '600 statt 10.000 Realisierungen, das Netto ist fast so genau'),
            ('Aufwand', '186 Zeilen', ''),
            ('Setzt voraus', '<a href="#aufteilen">Aufteilung</a>', ''),
        ],
        warum="""<p>Statt eine Zeile aus dem Pool zu ziehen, nimmt man den Mittelwert der Zahlungen und führt für jeden Schaden die Wahrscheinlichkeit jeder Reserveklasse
von Jahr zu Jahr weiter. Rentenzahlungen zählen mit der Überlebenswahrscheinlichkeit, ein IBNR-Schaden mit dem Durchschnitt seines Pools.</p>
<p>Beim XL geht das nicht, weil er vom ganzen Verlauf eines Schadens abhängt.</p>
<p>Der ausgerechnete Wert eignet sich auch als unabhängige Probe für die Simulation.</p>""",
        heute='',
        heute_code=[('R/exact.R', 1, 23)],
    ),
    dict(
        id='cores', schritt='simulieren', patch=False,
        titel='Mehrere Kerne gleichzeitig rechnen lassen',
        ort='<code>sicr(cores = 4)</code> in aktuar3',
        kurz='Die Realisierungen hängen nicht voneinander ab und können deshalb gleichzeitig laufen.',
        werte=[
            ('Ergebnisse', 'andere Zufallszahlen', 'gleicher Erwartungswert'),
            ('Laufzeit', '60 → 18 s', '10.000 Realisierungen mit aktuar3, ein Kern gegen vier'),
            ('Aufwand', '232 Zeilen', ''),
            ('Setzt voraus', '<a href="#aufteilen">Aufteilung</a>', ''),
        ],
        warum="""<p>aktuar3 teilt die Realisierungen in feste Blöcke auf, und jeder Block bekommt eigene Zufallszahlen aus <code>seed</code>. Das Ergebnis hängt deshalb
nicht davon ab, wie viele Kerne die Blöcke abarbeiten.</p>""",
        heute='',
        heute_code=[('R/parallel.R', 26, 42)],
    ),
]
