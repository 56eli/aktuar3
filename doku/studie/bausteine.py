"""Texte der Lernseite. Ein Eintrag je Änderung, in der Reihenfolge der Vignette.

stellen:    (Datei, von, bis[, Einleitung]), Zeilen in sicr 1.1.1
heute_code: (Datei, von, bis), Zeilen in aktuar3 beim Commit HEUTE in gen.py
rang:       Platz in der Liste nach Bedeutung
Die Prüfung zum Nachrechnen steht in pruefen/<id>.R und ist so auf 1.1.1 gelaufen.
"""

SCHRITTE = [
    ("parameter", "Allgemeine Parameter"),
    ("eingabe", "Eingabedaten und ihre Prüfung"),
    ("daten", "extended_claims_data"),
    ("pools", "Pools"),
    ("special", "Special Claims"),
    ("vorbereiten", "Großschäden: Simulation vorbereiten"),
    ("simulieren", "Großschäden: simulieren"),
    ("verdichten", "Großschäden: auf Anfalljahre verdichten"),
    ("klein", "Kleinschäden"),
    ("excel", "Ausgabe nach Excel"),
    ("plots", "Plots und Backtesting"),
    ("groesser", "Größere Neuerungen, nicht als einzelne Änderung"),
]

# Absatz unter „Alle zusammen“
ALLE = """<p>Eine Fassung von 1.1.1 mit allen achtzehn Änderungen rechnet im Beispiel weiterhin bitgleich. 100 Realisierungen dauern damit
7,0 statt 11,1 s, mit Fortschrittsanzeige 7,2 statt 21,6 s (Median aus je 6 und je 4 Läufen).</p>
<p>Mit Anzeige bringt die gestrichene <a href="#pause">Pause</a> den größten Teil. Ohne Anzeige tragen die
<a href="#xl">Auswahl beim XL</a> und die fünf kleinen Beschleunigungen ähnlich viel bei. Diese fünf (<a href="#renten">Renten</a>, <a href="#summen">Summen</a>, <a href="#cum2inc">cum2inc()</a>, <a href="#ibnrxl">XL-Indizes</a> und
<a href="#ibnrzahlung">IBNR-Zahlungen</a>) gehen einzeln in der Streuung der Läufe unter. Zusammen kommen sie auf 9,2 statt 11,0 s. Das liegt
am Speicher: Etwa ein Drittel der Laufzeit braucht R in 1.1.1, um nicht mehr benötigte Matrizen wieder freizugeben. Legt eine einzelne
Stelle weniger davon an, verschiebt sich dieses Aufräumen oft nur an eine andere. Erst mehrere Änderungen zusammen
senken es spürbar.</p>
<p>Wer nur wenig ändern möchte, fängt am besten oben in der Liste nach Bedeutung an. Die fünf kleinen lohnen sich vor allem als Paket.</p>"""

BAUSTEINE = [
    dict(
        id="mortality", schritt="eingabe", rang=7,
        titel='Sterbewahrscheinlichkeiten wirklich prüfen',
        ort='Eingabeprüfung, <code>mortality_ok()</code>',
        kurz='Ein Tippfehler im Spaltennamen schaltet die Prüfung ab, ob jede Wahrscheinlichkeit zwischen 0 und 1 liegt.',
        bedeutung='Verändert Ergebnisse nicht, fängt aber falsche Sterbetafeln ab, die 1.1.1 durchlässt.',
        werte=[
            ('Ergebnisse', 'unverändert', 'bitgleich bei gültiger Sterbetafel'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '1 Zeile', 'ein fehlender Buchstabe, zweimal'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p><code>mortality_ok()</code> prüft die Sterbetafel, bevor <code>sicr()</code> daraus die Laufzeiten der Renten zieht.</p>""",
        stellen=[
            ('R/data_checks.R', 684, 688),
        ],
        warum="""<p>Die Spalte heißt <code>Probability</code>, abgefragt wird <code>Probabilty</code>. Eine Spalte, die es nicht gibt, liefert in R
<code>NULL</code>, und <code>any(NULL &lt; 0)</code> ist <code>FALSE</code>. Die Prüfung läuft deshalb ohne Fehlermeldung durch, findet aber nie etwas.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Eine Zeile, kein Risiko. Mit einer gültigen Sterbetafel ändert sich nichts.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. In 1.1.1 kommt <code>TRUE</code> heraus, mit der Änderung eine Meldung und <code>FALSE</code>.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Zeile mit dem richtigen Namen.</p>""",
        heute_code=[('R/data_checks.R', 587, 591)],
    ),
    dict(
        id="tail", schritt="pools", rang=5,
        titel='Der Tail beginnt frühestens in Abwicklungsjahr 3',
        ort='Pools bilden, <code>generate_pools()</code>',
        kurz='Mit <code>start_of_tail = 2</code> entstehen zwei Pools vor dem Tail statt keinem. Eine Meldung gibt es nicht.',
        bedeutung='Verändert Ergebnisse nur bei <code>start_of_tail = 2</code>. Statt mit falschen Pools zu rechnen, bricht die Funktion ab.',
        werte=[
            ('Ergebnisse', 'unverändert', 'ab <code>start_of_tail = 3</code> bitgleich'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '5 Zeilen dazu', 'eine Prüfung am Anfang'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Vor dem Tail gibt es je Reserveklasse und Abwicklungsjahr einen Pool, vom Jahr 2 bis zum Jahr vor dem Tail. Ab
<code>start_of_tail</code> gibt es nur noch einen gemeinsamen Pool je Reserveklasse.</p>""",
        stellen=[
            ('R/generate_pools.R', 67, 73),
        ],
        warum="""<p>Die Schleife läuft über <code>2:(start_of_tail - 1)</code>. Bei <code>start_of_tail = 2</code> ist das <code>2:1</code>, und R zählt
dann rückwärts: erst Jahr 2, dann Jahr 1. Statt keinem Pool entstehen zwei, und <code>pools2matrix()</code> leitet aus dieser Anzahl
ab, dass der Tail erst in Jahr 4 beginnt.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Übliche Werte wie 17 sind nicht betroffen. Die Prüfung kostet nichts und verhindert ein Ergebnis, dem man den Fehler nicht ansieht.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. Erwartet ist die Anzahl <code>start_of_tail - 2</code>, also 2, 1 und 0. 1.1.1 liefert 2, 1 und 2, mit der Änderung bricht
der letzte Aufruf mit einer Meldung ab.</p>""",
        heute="""<p>aktuar3 prüft beide Grenzen des Tails an einer Stelle, auch auf ganze Zahlen.</p>""",
        heute_code=[('R/basic.R', 348, 357)],
    ),
    dict(
        id="rollout", schritt="special", rang=4,
        titel='Ein Tippfehler im Rollout_type darf die Reserve nicht auf 0 setzen',
        ort='Special Claims, <code>roll_out_single_claim()</code>',
        kurz='Bei unbekanntem <code>Rollout_type</code> kündigt die Warnung eine lineare Abwicklung an. Gerechnet wird aber mit 0.',
        bedeutung='Verändert Ergebnisse, aber nur bei unbekanntem <code>Rollout_type</code>. Dann fehlen die künftigen Zahlungen des Schadens ganz.',
        werte=[
            ('Ergebnisse', 'berichtigt', 'nur bei unbekanntem <code>Rollout_type</code>, sonst bitgleich'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '2 Zeilen', 'eine davon nur der Text der Warnung'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Für jeden Special Claim wird die gewählte Reserve auf künftige Jahre verteilt: linear fallend, gleichmäßig oder nach einem
eigenen Muster.</p>""",
        stellen=[
            ('R/special_claims.R', 28, 34),
        ],
        warum="""<p>Der Ersatzwert landet in <code>art</code>, abgefragt wird danach aber <code>type</code>. Vermutlich hieß der Parameter früher einmal
<code>art</code>. So trifft keiner der drei Fälle zu, und der Vektor mit den 250 Nullen kommt unverändert zurück.</p>
<p>Es genügt schon <code>"Linear"</code> mit großem L. Aus einer Reserve von 1.000.000 werden dann künftige Zahlungen von 0.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Die Warnung beschreibt schon, was geschehen soll. Mit der Änderung geschieht es auch.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. Beide Summen müssten 1.000.000 sein. In 1.1.1 ist die zweite 0.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Korrektur.</p>""",
        heute_code=[('R/special_claims.R', 28, 33)],
    ),
    dict(
        id="n", schritt="vorbereiten", rang=6,
        titel='n muss eine ganze Zahl ab 1 sein',
        ort='Großschäden, Anfang von <code>sicr()</code>',
        kurz='Mit <code>n = 2.5</code> rechnet 1.1.1 zwei Realisierungen und teilt durch 2,5. Das Ergebnis ist um ein Fünftel zu klein.',
        bedeutung='Verändert Ergebnisse nur bei ungültigem <code>n</code>. Dann kommt eine Meldung statt einer falschen Zahl.',
        werte=[
            ('Ergebnisse', 'unverändert', 'bitgleich bei jedem gültigen <code>n</code>'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '5 Zeilen dazu', 'eine Prüfung am Anfang'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p><code>sicr()</code> summiert die Realisierungen auf und teilt am Ende durch <code>n</code>.</p>""",
        stellen=[
            ('R/sicr.R', 127, 133),
        ],
        warum="""<p>Die Schleife läuft über <code>seq(n)</code>. Bei 2,5 sind das zwei Durchläufe, geteilt wird trotzdem durch 2,5. Aus 118.857.509
werden so 95.086.007. Bei <code>n = 0</code> zählt <code>seq(0)</code> rückwärts über 1 und 0, und die Teilung durch 0 ergibt
<code>NaN</code>.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Von Hand gibt niemand 2,5 ein. Wird <code>n</code> aber ausgerechnet, etwa als Anteil einer anderen Zahl, kann das leicht vorkommen.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. In 1.1.1 kommen drei Zahlen heraus, mit der Änderung bricht der zweite Aufruf ab.</p>""",
        heute="""<p>aktuar3 prüft dasselbe in einer kleinen Hilfsfunktion, die auch <code>sicr_series()</code> nutzt.</p>""",
        heute_code=[('R/sicr.R', 178, 184)],
    ),
    dict(
        id="exposure", schritt="vorbereiten", rang=2,
        titel='Das Exposure dem richtigen Anfalljahr zuordnen',
        ort='Großschäden, <code>prepare_ibnr()</code>',
        kurz='Ist <code>exposure</code> nicht nach Anfalljahr sortiert, landen Spätschäden im falschen Anfalljahr, oder <code>sicr()</code> bricht mit einer unklaren Meldung ab.',
        bedeutung='Verändert Ergebnisse, aber nur bei unsortiertem <code>exposure</code>. Dann stimmen Anzahl und Anfalljahr der IBNR-Schäden nicht.',
        werte=[
            ('Ergebnisse', 'berichtigt', 'nur bei unsortiertem <code>exposure</code>, sonst bitgleich'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '3 Zeilen dazu', 'einmal in <code>prepare_ibnr()</code>'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Aus dem additiven Modell und dem Exposure ergibt sich je Anfalljahr und Abwicklungsjahr eine erwartete Anzahl künftiger
Spätschäden. <code>get_expected_ibnr_numbers()</code> setzt dazu das obere Dreieck auf 0, denn dort liegt die Vergangenheit.</p>""",
        stellen=[
            ('R/ibnr.R', 367, 375),
        ],
        warum="""<p>Welche Felder zur Vergangenheit gehören, liest <code>get_expected_ibnr_numbers()</code> an der Zeilennummer ab, nicht am
Anfalljahr. Das stimmt nur, wenn die Zeilen aufsteigend sortiert sind und mit <code>last_orig_year</code> enden. Die Funktion davor,
<code>get_additive_ibnr_model()</code>, sucht das Exposure bereits mit <code>match()</code> heraus.</p>
<p>Schon zwei vertauschte Zeilen genügen. <code>exposure_ok()</code> liefert dabei <code>TRUE</code>, und eine Meldung gibt es nicht:</p>
<table><tr><th>IBNR-Schäden</th><th>sortiert</th><th>2022 und 2023 vertauscht, 1.1.1</th><th>vertauscht, mit Änderung</th></tr>
<tr><td>Anfalljahr 2022</td><td>7</td><td>11</td><td>7</td></tr>
<tr><td>Anfalljahr 2023</td><td>12</td><td>7</td><td>12</td></tr>
<tr><td>alle Anfalljahre</td><td>43</td><td>42</td><td>43</td></tr>
<tr><td>Zahlungen, n = 100</td><td>18.537.106</td><td>18.314.069</td><td>18.537.106</td></tr></table>
<p>Ist die Tabelle ganz umgedreht, bricht <code>sicr()</code> mit „invalid 'times' argument“ ab. Woran es liegt, sagt die Meldung nicht.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Mit sortiertem <code>exposure</code>, wie in der Vignette, waren die Ergebnisse richtig und bleiben es. Es ist derselbe Gedanke wie bei der Quote.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. Beide Tabellen müssten gleich sein. In 1.1.1 stehen in der zweiten für 2022 elf statt sieben Schäden und für 2023 sieben statt zwölf.</p>""",
        heute="""<p>aktuar3 sortiert an derselben Stelle und nennt außerdem ein Anfalljahr, das fehlt.</p>""",
        heute_code=[('R/ibnr.R', 412, 419)],
    ),
    dict(
        id="history", schritt="vorbereiten", rang=3,
        titel='Die Historie über die Schadennummer zuordnen',
        ort='Großschäden, Anfang von <code>sicr()</code>',
        kurz='<code>history</code> und <code>large_claims_list</code> werden Zeile für Zeile verbunden. Stehen die Schäden in anderer Reihenfolge, bekommt jeder die Zahlungen eines anderen.',
        bedeutung='Verändert Ergebnisse, aber nur bei abweichender Reihenfolge. Dann sind XL-Anteil und Spätschäden falsch.',
        werte=[
            ('Ergebnisse', 'berichtigt', 'nur bei abweichender Reihenfolge, sonst bitgleich'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '5 Zeilen dazu', 'einmal am Anfang'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Die Historie braucht <code>sicr()</code> an zwei Stellen: Der XL rechnet mit den bisherigen Zahlungen jedes Schadens, und die
IBNR-Schäden kopieren die Historie eines früheren Schadens.</p>""",
        stellen=[
            ('R/sicr.R', 139, 142),
        ],
        warum="""<p>Aus <code>generate_history_per_claim()</code> und <code>generate_claims_list()</code> kommen beide Objekte in derselben Reihenfolge.
Wird eines davon zwischendurch sortiert oder gefiltert, passt es nicht mehr, und <code>sicr()</code> bemerkt das nicht. Die
Schadennummern stehen aber in den Zeilennamen von <code>history</code>, damit lässt sich die Reihenfolge wiederherstellen.</p>
<p>Im Beispiel unten sinkt der XL-Anteil allein durch das Sortieren nach Schadennummer von 7.492.459 auf 5.710.502.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Wer die Objekte unverändert weitergibt wie in der Vignette, hat richtige Ergebnisse. Fehlt ein Schaden in <code>history</code> oder
gibt es keine Schadennummern, bleibt es bei der bisherigen Zuordnung nach Reihenfolge.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. Beide Zahlen müssten 7.492.459 sein. In 1.1.1 ist die zweite 5.710.502. Gerechnet wird hier mit 5 Realisierungen und ohne Renten.</p>""",
        heute="""<p>aktuar3 ordnet genauso zu und bricht ab, wenn ein Schaden fehlt oder doppelt vorkommt.</p>""",
        heute_code=[('R/reinsurance.R', 283, 305)],
    ),
    dict(
        id="pause", schritt="simulieren", rang=11.5,
        titel="Die Pause hinter der Fortschrittsanzeige",
        ort="Großschäden simulieren, in <code>sicr()</code>",
        kurz="Nach jeder Realisierung wartet <code>sicr()</code> eine Zehntelsekunde. Die Anzeige braucht diese Pause nicht.",
        bedeutung="Ergebnisse bleiben gleich. Mit Fortschrittsanzeige fällt je Realisierung eine Zehntelsekunde Wartezeit weg.",
        werte=[
            ("Ergebnisse", "unverändert", "bitgleich mit 1.1.1"),
            ("Laufzeit", "21,6 → 11,5 s", "100 Realisierungen mit Anzeige, Median aus je 4 Läufen"),
            ("Aufwand", "1 Zeile löschen", "Der Code wird kürzer."),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Mit <code>progress = TRUE</code>, der Voreinstellung, schreibt die Schleife über die Realisierungen
bei jedem Durchlauf eine Zeile mit dem Stand und der geschätzten Restzeit. Mit dem Verfahren selbst hat das nichts zu tun.</p>""",
        stellen=[("R/sicr.R", 426, 438)],
        warum="""<p><code>flush.console()</code> sorgt schon dafür, dass die Zeile sofort erscheint. <code>Sys.sleep(0.1)</code> hält
danach nur noch die Rechnung an. Vermutlich sollte die Anzeige damit ruhiger laufen; ein Kommentar dazu steht nicht im Code.</p>
<p>Bei wenigen Realisierungen fällt das kaum auf, die Pause wächst aber mit <code>n</code>: 100 Realisierungen warten zusammen
10 Sekunden, 10.000 Realisierungen knapp 17 Minuten.</p>""",
        urteil="übernehmen",
        empfehlung="""<p>Am Ergebnis kann sich nichts ändern, weil die Zeile weder Daten noch Zufallszahlen berührt. Wer schon immer mit
<code>progress = FALSE</code> rechnet, merkt keinen Unterschied.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. Der Unterschied zwischen den beiden Zeiten ist bei 50 Realisierungen
fast ganz die Pause, also rund 5 Sekunden.</p>""",
        heute="""<p>aktuar3 geht einen Schritt weiter: Die Zeile wird bei der ersten und der letzten Realisierung geschrieben, dazwischen
höchstens einmal je Sekunde. Das lohnt sich erst, wenn eine Realisierung nur noch wenige Millisekunden dauert. Für 1.1.1 genügt es,
die Pause zu streichen.</p>""",
        heute_code=[("R/basic.R", 490, 494)],
    ),
    dict(
        id="renten", schritt="simulieren", rang=13,
        titel='Neue Renten nur bis zum Ende des Tails suchen',
        ort='Großschäden simulieren, in <code>sicr()</code>',
        kurz='1.1.1 sucht in allen 250 künftigen Jahren nach neuen Renten. Nach <code>end_of_tail</code> kann es keine mehr geben.',
        bedeutung='Ergebnisse bleiben gleich. Die Suche nach neuen Renten dauert im Beispiel nur noch ein Sechstel der Zeit.',
        werte=[
            ('Ergebnisse', 'unverändert', 'bitgleich mit 1.1.1'),
            ('Laufzeit', 'einzeln kaum messbar', 'alle <a href="#alle">fünf kleinen</a> zusammen: 11,0 → 9,2 s'),
            ('Aufwand', '2 Zeilen', 'eine geändert, eine gelöscht, ein Kommentar'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Bei jeder Ziehung aus einem Pool können bis zu fünf neue Renten mitkommen. Nach der Schleife über die Jahre sucht
<code>which()</code> alle Felder heraus, in denen eine Rente steht, und wickelt sie ab.</p>""",
        stellen=[
            ('R/sicr.R', 463, 470),
        ],
        warum="""<p>Gezogen wird nur bis <code>end_of_tail</code>, im Beispiel also in 50 von 250 Jahren. Durchsucht werden 788 × 250 × 5 Felder,
rund 985.000 je Realisierung. Mit der Änderung sind es ein Fünftel davon. Die Renten werden in derselben Reihenfolge gefunden, deshalb
bleiben auch die Zufallszahlen gleich.</p>
<p>Die Zeile mit <code>array</code> kann ganz weg. Das Objekt wird danach nirgends benutzt.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Eine kleine, leicht zu prüfende Änderung.</p>""",
        pruefen_text="""<p>Einmal vor und einmal nach dem Umbau ausführen, im selben Ordner. Die letzte Zeile muss <code>TRUE</code> ergeben.</p>""",
        heute="""<p>aktuar3 merkt sich neue Renten schon beim Ziehen und muss gar nicht mehr suchen. Außerdem werden alle Renten einer Realisierung
in einem Aufruf abgewickelt statt einzeln in einer Schleife.</p>""",
        heute_code=[('R/sicr.R', 684, 700)],
    ),
    dict(
        id="summen", schritt="simulieren", rang=14,
        titel='Nur die Matrizen aufsummieren, die ausgegeben werden',
        ort='Großschäden simulieren, in <code>sicr()</code>',
        kurz='Nach jeder Realisierung werden zwölf Matrizen aufsummiert. Ohne <code>detailed_export</code> werden davon acht am Ende verworfen.',
        bedeutung='Ergebnisse bleiben gleich. Es wird je Realisierung deutlich weniger Speicher angelegt.',
        werte=[
            ('Ergebnisse', 'unverändert', 'bitgleich mit 1.1.1'),
            ('Laufzeit', 'einzeln kaum messbar', 'alle <a href="#alle">fünf kleinen</a> zusammen: 11,0 → 9,2 s'),
            ('Aufwand', '7 Zeilen dazu, 1 weg', 'mit Kommentar'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p><code>known_claims_realisation</code> enthält für jeden Schaden und jedes künftige Jahr zwölf Werte: die Zahlungen, aber auch
Reserveklasse, Abwicklungsjahr, die Nummern neuer Renten und die gezogene Zeile. Nach jeder Realisierung wird alles auf
<code>known_claims_array</code> addiert.</p>""",
        stellen=[
            ('R/sicr.R', 419, 424, 'Vor der Schleife wird festgelegt, welche Matrizen gebraucht werden:'),
            ('R/sicr.R', 500, 501, 'In der Schleife werden nur diese addiert:'),
        ],
        warum="""<p>Das sind 788 × 250 × 12, also rund 2,4 Millionen Additionen je Realisierung, und jedes Mal legt R dafür ein neues Array an. In die
Ausgabe kommen ohne <code>detailed_export</code> nur Schadenzahlungen, aktive Renten, künftige Renten und deren Summe.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Mit <code>detailed_export = TRUE</code> wird wie bisher alles aufsummiert.</p>""",
        pruefen_text="""<p>Einmal vor und einmal nach dem Umbau ausführen, im selben Ordner. Die letzte Zeile muss <code>TRUE</code> ergeben.</p>""",
        heute="""<p>aktuar3 hat das Array mit den zwölf Matrizen ganz aufgegeben und führt nur noch die Zahlungen, die nicht 0 sind. Das bringt deutlich
mehr, ist aber ein Umbau der ganzen Schleife.</p>""",
        heute_code=[('R/sicr.R', 871, 882)],
    ),
    dict(
        id="xl", schritt="simulieren", rang=12.5,
        titel="XL nur für Schäden rechnen, die die Priorität erreichen können",
        ort="Großschäden simulieren, in <code>sicr()</code>",
        kurz="Die meisten Großschäden kommen nie an die Priorität. Für sie steht der XL-Anteil schon vorher fest: 0.",
        bedeutung="Ergebnisse bleiben gleich. Im Beispielbestand fällt gut ein Zehntel der Rechenzeit weg.",
        werte=[
            ("Ergebnisse", "unverändert", "bitgleich mit 1.1.1"),
            ("Laufzeit", "11,1 → 9,6 s", "100 Realisierungen ohne Anzeige, Median aus je 6 Läufen"),
            ("Aufwand", "19 Zeilen dazu, 6 weg", "<code>xl_cashflow()</code> selbst bleibt, wie es ist."),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Am Ende jeder Realisierung wird für jeden bekannten Großschaden der XL-Anteil gebildet.
<code>xl_cashflow()</code> hängt dazu die gezogenen Zahlungen an die Historie, kumuliert, indexiert die Priorität und zieht die Quote ab.
Das sind je Schaden 35 vergangene und 250 künftige Jahre, und zwar in jeder Realisierung neu.</p>""",
        stellen=[
            ("R/sicr.R", 409, 416, "Vor der Schleife kommen zwei Werte je Schaden dazu. Beide ändern sich während der Simulation nicht:"),
            ("R/sicr.R", 504, 513, "In der Schleife wird damit ausgewählt, welche Schäden an <code>xl_cashflow()</code> gehen:"),
        ],
        warum="""<p>Im Beispielbestand gibt es 788 Großschäden. In 100 Realisierungen hatten nur 98 davon überhaupt einmal einen
künftigen XL-Anteil. 1.1.1 rechnet trotzdem jedes Mal alle 788. Mit der Änderung sind es im Mittel 223.</p>
<p>Ausgewählt wird mit einer groben Abschätzung zur sicheren Seite. Gezählt werden alle positiven Zahlungen eines Schadens aus
Historie und Zukunft. Bleibt schon diese Summe unter der niedrigsten Priorität, die nach der Indexierung möglich ist, dann kann der XL
nicht zahlen. Rückflüsse und die Quote bleiben dabei außen vor. Beides könnte den Betrag nur senken, deshalb wird höchstens
ein Schaden zu viel gerechnet und keiner zu wenig.</p>""",
        urteil="übernehmen",
        empfehlung="""<p>Es kommt eine Überlegung hinzu, die man beim Lesen verstehen muss. Deshalb sollte der Kommentar mit in den Code.
Die Ersparnis hängt vom Bestand ab: Je höher die Priorität im Vergleich zu den Schäden liegt, desto mehr fällt weg. Liegt sie bei 0,
wird jeder Schaden gerechnet wie bisher.</p>""",
        pruefen_text="""<p>Einmal vor und einmal nach dem Umbau ausführen, im selben Ordner. Die Tabelle zeigt, wie wenige Schäden den XL
erreichen. Die letzte Zeile muss <code>TRUE</code> ergeben.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Idee in <code>.xl_rows()</code>. Die Abschätzung ist dort etwas schärfer, weil sie auch die
Quote berücksichtigt. Außerdem wird der Teil der Rechnung, der nur von der Historie abhängt, einmal vor der Schleife vorbereitet statt in
jeder Realisierung. Das ist deutlich mehr Umbau.</p>""",
        heute_code=[("R/reinsurance.R", 409, 421)],
    ),
    dict(
        id="cum2inc", schritt="simulieren", rang=15,
        titel='cum2inc() ohne Transponieren',
        ort='Hilfsfunktion, benutzt von <code>xl_cashflow()</code>',
        kurz='Aus kumulierten Werten werden Jahreswerte. Dafür genügt es, die Spalten voneinander abzuziehen.',
        bedeutung='Ergebnisse bleiben gleich. Der Gewinn an Zeit ist klein, die Zeile wird aber einfacher.',
        werte=[
            ('Ergebnisse', 'unverändert', 'bitgleich mit 1.1.1'),
            ('Laufzeit', 'einzeln kaum messbar', 'alle <a href="#alle">fünf kleinen</a> zusammen: 11,0 → 9,2 s'),
            ('Aufwand', '1 Zeile', ''),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p><code>xl_cashflow()</code> rechnet kumuliert und wandelt den XL-Anteil am Ende mit <code>cum2inc()</code> in Jahreswerte um.</p>""",
        stellen=[
            ('R/basic.R', 450, 460),
        ],
        warum="""<p><code>diff()</code> arbeitet spaltenweise. Die Matrix wird deshalb erst gedreht, dann werden Differenzen gebildet, dann wird zurückgedreht.
Zieht man stattdessen die Matrix ohne letzte Spalte von der Matrix ohne erste Spalte ab, entfällt das Drehen, und es wird genau
dieselbe Subtraktion gerechnet.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Eine Zeile, die auch leichter zu lesen ist. Zusammen mit der XL-Auswahl bleibt weniger davon übrig, weil dann weniger Schäden durch die Funktion laufen.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden, beide Fassungen stehen im Skript. Die letzte Zeile muss <code>TRUE</code> ergeben.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Subtraktion.</p>""",
        heute_code=[('R/basic.R', 442, 450)],
    ),
    dict(
        id="ibnrzahlung", schritt="simulieren", rang=17,
        titel='Die Zahlungen der IBNR-Schäden als Matrix kopieren',
        ort='Großschäden simulieren, <code>sample_ibnr()</code>',
        kurz='Für jeden Spätschaden wird ein früherer Schaden kopiert und verschoben. Das geht ohne <code>Vectorize()</code>.',
        bedeutung='Ergebnisse bleiben gleich. Der Gewinn an Zeit ist klein, der Code wird aber kürzer.',
        werte=[
            ('Ergebnisse', 'unverändert', 'bitgleich mit 1.1.1'),
            ('Laufzeit', 'einzeln kaum messbar', 'alle <a href="#alle">fünf kleinen</a> zusammen: 11,0 → 9,2 s'),
            ('Aufwand', '8 Zeilen dazu, 15 weg', 'Der Code wird kürzer.'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Jeder erwartete Spätschaden zieht aus seinem Pool einen früheren Schaden, der im selben Abwicklungsjahr zum Großschaden wurde. Dessen
Zahlungen aus Historie und Zukunft werden übernommen und um den Abstand der Anfalljahre nach hinten verschoben.</p>""",
        stellen=[
            ('R/sicr.R', 203, 218, 'Die beiden Hilfsfunktionen entfallen:'),
            ('R/sicr.R', 224, 229, 'Die Zahlungen werden stattdessen direkt in eine Matrix geschrieben:'),
        ],
        warum="""<p><code>Vectorize()</code> macht aus einer Funktion für einen Schaden eine Funktion für alle, ruft sie aber trotzdem einzeln auf und setzt die
Teile danach zusammen. Hinzu kommt das <code>t()</code>, weil die Ergebnisse als Spalten zurückkommen. Mit einer vorbereiteten Matrix
fällt beides weg.</p>""",
        urteil='nach Geschmack',
        empfehlung="""<p>Der Gewinn ist klein. Für die Änderung spricht eher, dass kein Umweg über eine Funktion in der Funktion mehr nötig ist.</p>""",
        pruefen_text="""<p>Einmal vor und einmal nach dem Umbau ausführen, im selben Ordner. Die letzte Zeile muss <code>TRUE</code> ergeben.</p>""",
        heute="""<p>aktuar3 verschiebt nur die Zahlungen, die nicht 0 sind. Das ist schneller, aber schwerer zu lesen.</p>""",
        heute_code=[('R/sicr.R', 981, 998)],
    ),
    dict(
        id="ibnrxl", schritt="simulieren", rang=16,
        titel='Die XL-Indizes der IBNR-Schäden einmal berechnen',
        ort='Großschäden simulieren, <code>sample_ibnr()</code>',
        kurz='Für die bekannten Schäden werden die Indizes einmal vor der Schleife berechnet, für die IBNR-Schäden in jeder Realisierung neu.',
        bedeutung='Ergebnisse bleiben gleich. Die Indizes werden einmal statt in jeder Realisierung berechnet.',
        werte=[
            ('Ergebnisse', 'unverändert', 'bitgleich mit 1.1.1'),
            ('Laufzeit', 'einzeln kaum messbar', 'alle <a href="#alle">fünf kleinen</a> zusammen: 11,0 → 9,2 s'),
            ('Aufwand', '12 Zeilen dazu, 1 geändert', ''),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Priorität und Limit werden über Indizes fortgeschrieben, die vom Anfalljahr und vom Vertrag abhängen.
<code>generate_xl_indices_per_claim()</code> stellt sie je Schaden zusammen.</p>""",
        stellen=[
            ('R/sicr.R', 409, 416, 'Vor der Schleife kommt die Berechnung für die IBNR-Schäden dazu:'),
            ('R/sicr.R', 247, 259, 'In <code>sample_ibnr()</code> wird sie nur noch übergeben:'),
        ],
        warum="""<p>Welche Spätschäden mit welchem Anfalljahr erwartet werden, steht vor der Simulation fest. Gezogen wird nur, wessen Zahlungen sie
kopieren. Die Indizes sind deshalb in jeder Realisierung dieselben. <code>xl_cashflow()</code> hat für diesen Fall schon den Parameter
<code>xl_indices_per_claim</code>, er wird hier nur nicht genutzt.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Die Änderung folgt dem Weg, der für die bekannten Schäden schon im Code steht.</p>""",
        pruefen_text="""<p>Einmal vor und einmal nach dem Umbau ausführen, im selben Ordner. Die letzte Zeile muss <code>TRUE</code> ergeben.</p>""",
        heute="""<p>aktuar3 legt vor der Schleife alles bereit, was für die IBNR-Schäden feststeht, neben den Indizes auch Priorität, Limit und Quote.</p>""",
        heute_code=[('R/sicr.R', 939, 947)],
    ),
    dict(
        id="output", schritt="simulieren", rang=9,
        titel='xl_cashflow() hält sich an die eigene Warnung',
        ort='Hilfsfunktion <code>xl_cashflow()</code>',
        kurz='Bei ungültigem <code>output</code> kündigt die Warnung die Zukunft an, zurück kommen aber Historie und Zukunft zusammen.',
        bedeutung='Verändert Ergebnisse nur bei einem eigenen Aufruf mit ungültigem <code>output</code>. <code>sicr()</code> selbst ist nicht betroffen.',
        werte=[
            ('Ergebnisse', 'berichtigt', 'nur bei ungültigem <code>output</code>, sonst bitgleich'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '1 Zeile', '<code>&lt;-</code> statt <code>==</code>'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p><code>output</code> legt fest, ob <code>xl_cashflow()</code> die vergangenen Jahre, die künftigen oder beide zurückgibt.</p>""",
        stellen=[
            ('R/reinsurance.R', 310, 325),
        ],
        warum="""<p><code>output == "future"</code> vergleicht nur und verwirft das Ergebnis. <code>output</code> behält also den ungültigen Wert, keine der
beiden Abfragen danach trifft zu, und es bleibt der letzte Fall mit allen Jahren.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Ein Zeichen, kein Risiko.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. Beide Male müssten es 250 Spalten sein. In 1.1.1 sind es beim zweiten Aufruf 285.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Korrektur.</p>""",
        heute_code=[('R/reinsurance.R', 461, 464)],
    ),
    dict(
        id="quote", schritt="verdichten", rang=1,
        titel="Die Quote dem richtigen Anfalljahr zuordnen",
        ort="Großschäden auf Anfalljahre verdichten, ebenso bei Special Claims und Kleinschäden",
        kurz="Sind die Zeilen in <code>reinsurance</code> nicht nach Anfalljahr sortiert, rechnet 1.1.1 mit der Quote eines anderen Jahres. "
             "Eine Meldung gibt es nicht.",
        bedeutung="Verändert Ergebnisse, aber nur bei unsortiertem <code>reinsurance</code>. Dann ist der Quotenanteil falsch.",
        werte=[
            ("Ergebnisse", "berichtigt", "nur bei unsortiertem <code>reinsurance</code>, sonst bitgleich"),
            ("Laufzeit", "ohne Bedeutung", "eine Zuordnung je Aufruf, außerhalb der Simulation; nicht eigens gemessen"),
            ("Aufwand", "3 Zeilen", "dieselbe Änderung in drei Dateien"),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Nach der Simulation werden die Schäden zu einer Zeile je Anfalljahr zusammengefasst, vom ersten bis zum letzten Jahr.
Jede Zeile wird mit der Quote ihres Anfalljahres multipliziert. Das ergibt <code>large_ceded_quota_payments</code>.</p>""",
        stellen=[
            ("R/aggregate_large_claims_results.R", 189, 194, "Bei den Großschäden:"),
            ("R/special_claims.R", 347, 350, "Bei den Special Claims:"),
            ("R/small_claims.R", 610, 613, "Bei den Kleinschäden:"),
        ],
        warum="""<p><code>%in%</code> beantwortet nur die Frage, <em>ob</em> ein Jahr im Zeitraum liegt. Die Quoten kommen deshalb in der
Reihenfolge heraus, in der sie in <code>reinsurance</code> stehen. <code>match()</code> sucht dagegen für jedes Anfalljahr die passende Zeile.
<code>sicr()</code> und <code>xl_cashflow()</code> machen es in 1.1.1 bereits so, nur diese drei Stellen nicht.</p>
<p>Zum Vergleich wurde der Beispielvertrag umgedreht, also das jüngste Jahr zuerst. Am Vertrag selbst ändert das nichts.
Künftiger Quotenanteil der Großschäden bei 100 Realisierungen:</p>
<table><tr><th>Anfalljahr</th><th>sortiert</th><th>umgedreht, 1.1.1</th><th>umgedreht, mit Änderung</th></tr>
<tr><td>1989</td><td>229.319</td><td>91.728</td><td>229.319</td></tr>
<tr><td>2006</td><td>502.094</td><td>502.094</td><td>502.094</td></tr>
<tr><td>2023</td><td>2.145.432</td><td>5.363.580</td><td>2.145.432</td></tr>
<tr><td>Alle Jahre</td><td>37.004.137</td><td>58.682.255</td><td>37.004.137</td></tr></table>
<p>2006 liegt genau in der Mitte des Zeitraums und trifft deshalb auch umgedreht die eigene Zeile.
Bei Special Claims und Kleinschäden tritt derselbe Fehler auf. Mit der Änderung liefern alle drei Stellen umgedreht bitgleich dasselbe
wie sortiert.</p>
<p><code>reinsurance_ok()</code> meldet dazu nichts. Die Funktion prüft, ob jedes Anfalljahr vorhanden ist, aber nicht die Reihenfolge.</p>""",
        urteil="übernehmen",
        empfehlung="""<p>Mit sortiertem <code>reinsurance</code>, wie in der Vignette, waren die bisherigen Ergebnisse richtig und bleiben es.
Die Änderung schützt für den Fall, dass die Tabelle einmal anders sortiert ankommt, etwa aus Excel.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. Die beiden Summen am Ende müssten gleich sein. In 1.1.1 sind sie
141.470.291 und 148.814.212, mit der Änderung zweimal 141.470.291. Hier ist die Historie enthalten, und es sind nur
5 Realisierungen, deshalb weichen die Zahlen von der Tabelle oben ab.</p>""",
        heute="""<p>aktuar3 hat dafür eine kleine Hilfsfunktion, die alle drei Stellen aufrufen. Sie bricht außerdem mit einer Meldung ab, wenn
ein Anfalljahr fehlt.</p>""",
        heute_code=[("R/reinsurance.R", 271, 280)],
    ),
    dict(
        id="kleinnull", schritt="klein", rang=8,
        titel='Kleinschäden auch ohne Rückversicherung vollständig ausgeben',
        ort='Kleinschäden, <code>compute_small_claims()</code>',
        kurz='Ohne <code>reinsurance</code> ist <code>small_ceded_quota_payments</code> leer statt eine Matrix mit Nullen.',
        bedeutung='Verändert nur die Form der Ausgabe ohne Rückversicherung. Der Excel-Export dieser Tabelle ist damit möglich.',
        werte=[
            ('Ergebnisse', 'ergänzt', 'nur ohne <code>reinsurance</code>, sonst bitgleich'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '1 Zeile', 'zwei Anführungszeichen weg'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>Am Ende wird der Quotenanteil der Kleinschäden berechnet, wenn es eine Rückversicherung gibt. Für den anderen Fall steht am Anfang
der Funktion schon eine Matrix mit Nullen bereit.</p>""",
        stellen=[
            ('R/small_claims.R', 607, 615),
        ],
        warum="""<p>Geprüft wird das Wort <code>"reinsurance"</code> und nicht das Objekt. Ein Wort ist nie <code>NULL</code>, deshalb wird immer gerechnet,
auch ohne Rückversicherung. Die Quote ist dann leer, und die vorbereitete Matrix wird mit einem leeren Ergebnis überschrieben.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>So hat die Ausgabe immer dieselbe Form, und nachfolgender Code braucht keinen Sonderfall.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. In 1.1.1 kommen <code>NULL</code> und 0 heraus, mit der Änderung 35 Zeilen und 285 Spalten.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Abfrage.</p>""",
        heute_code=[('R/small_claims.R', 620, 627)],
    ),
    dict(
        id="excel", schritt="excel", rang=10,
        titel='Lange Ketten beim Excel-Export',
        ort='Ausgabe nach Excel, <code>add_sicr_worksheet()</code>',
        kurz='Werden viele Blätter mit <code>%&gt;%</code> aneinandergehängt, wird der Export nicht mehr fertig.',
        bedeutung='Verändert keine Zahl. Lange Ketten wie die in der Vignette laufen damit überhaupt erst durch.',
        werte=[
            ('Ergebnisse', 'unverändert', 'dieselben Tabellenblätter'),
            ('Laufzeit', 'über 110 → 0,7 s', 'Mappe mit vier Blättern; in 1.1.1 nach 110 s abgebrochen'),
            ('Aufwand', '6 Zeilen dazu', 'dieselbe Zeile in zwei Funktionen'),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p>In der Vignette entsteht die Arbeitsmappe in einer Kette: Jedes <code>add_sicr_worksheet()</code> nimmt die Mappe entgegen, fügt ein Blatt hinzu
und gibt sie an den nächsten Schritt weiter.</p>""",
        stellen=[
            ('R/Excel_Output.R', 34, 38, 'In <code>add_sicr_worksheet()</code>:'),
            ('R/Excel_Output.R', 257, 261, 'In <code>add_sicr_aggr_worksheet()</code>:'),
        ],
        warum="""<p>R wertet Argumente erst aus, wenn sie gebraucht werden, und <code>%&gt;%</code> gibt sie genauso weiter. Die Mappe wird in
<code>add_sicr_worksheet()</code> erst tief in der eigenen langen Kette zum ersten Mal gebraucht. Dann beginnt die Auswertung des
vorigen Blatts, darin die des vorvorigen, und so weiter. Ab vier Blättern wird die Verschachtelung so tief, dass R an seine Grenze stößt. Dann wird auf jeder Ebene neu angesetzt, und der Export kommt nicht mehr zum Ende. Geprüft wurde das mit openxlsx2 1.32, mit älteren Fassungen kann es anders sein.</p>
<p><code>force(workbook)</code> wertet die Mappe gleich am Anfang aus. Danach liegt immer nur ein Schritt offen.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Die Kette aus der Vignette mit ihren 32 Blättern läuft damit in rund 8 Sekunden in einem Stück durch. Ohne die Änderung hilft es, die Mappe nach jedem Blatt einer Variablen zuzuweisen.</p>""",
        pruefen_text="""<p>Das Skript baut Mappen mit einem bis vier Blättern und zeigt jeweils die Zeit. In 1.1.1 erscheinen drei Zeiten, die vierte Mappe muss abgebrochen werden. Mit der Änderung erscheinen alle vier, jede um eine Sekunde oder darunter.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Zeile in beiden Funktionen.</p>""",
        heute_code=[('R/Excel_Output.R', 34, 37)],
    ),
    dict(
        id="backtesting", schritt="plots", rang=11,
        titel='Backtesting ohne neues Kalenderjahr abfangen',
        ort='Plots, <code>backtesting_multiyears()</code>',
        kurz='Enthalten die neuen Daten noch kein Jahr nach <code>last_orig_year</code>, zeichnet 1.1.1 trotzdem ein Diagramm.',
        bedeutung='Verändert Ergebnisse nicht. Statt eines Diagramms ohne Aussage kommt eine Meldung.',
        werte=[
            ('Ergebnisse', 'unverändert', 'bitgleich, sobald ein neues Jahr vorliegt'),
            ('Laufzeit', 'ohne Bedeutung', 'nicht eigens gemessen'),
            ('Aufwand', '4 Zeilen dazu, 1 weg', ''),
            ("Setzt voraus", "nichts", "geht für sich allein"),
        ],
        methode="""<p><code>backtesting_multiyears()</code> vergleicht für jedes Jahr nach der Reservierung die erwarteten mit den tatsächlichen Zahlungen.</p>""",
        stellen=[
            ('R/plots.R', 1982, 1990),
        ],
        warum="""<p>Im Code steht dazu schon ein Kommentar: „Fehler abfangen, dass years_count &lt; 1“. Die Abfrage selbst fehlt noch.
Ohne neues Jahr ist <code>n_years</code> gleich 0, die Schleife läuft über <code>1:0</code> und damit rückwärts. Das Diagramm zeigt dann zwei
Jahre, 2024 und 2023, mit demselben Erwartungswert.</p>""",
        urteil='übernehmen',
        empfehlung="""<p>Damit ist der offene Punkt aus dem Kommentar erledigt.</p>""",
        pruefen_text="""<p>Dafür muss am Paket nichts geändert werden. In 1.1.1 kommt eine Tabelle mit den Jahren 2024 und 2023 heraus, mit der Änderung eine Meldung.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Prüfung.</p>""",
        heute_code=[('R/plots.R', 1511, 1514)],
    ),
    dict(
        id="exact", schritt="groesser", rang=20, patch=False,
        titel="Erwartungswerte ausrechnen statt simulieren",
        ort="Großschäden simulieren, <code>sicr(exact = TRUE)</code> in aktuar3",
        kurz="Bis auf den XL-Anteil lässt sich der Best Estimate ohne Zufallszahlen ausrechnen. Simuliert wird dann nur noch der XL.",
        bedeutung="Eigene Rechenart, kein Ersatz. Der Best Estimate brutto hat dann keinen Zufallsfehler mehr.",
        werte=[
            ("Ergebnisse", "andere Zahlen", "derselbe Erwartungswert, ohne Zufallsfehler im Brutto"),
            ("Laufzeit", "nicht gemessen", "für den Vergleich mit 1.1.1 auf dieser Seite"),
            ("Aufwand", "groß", "186 Zeilen in einer eigenen Datei"),
            ("Setzt voraus", "einen Umbau", "in aktuar3 baut es auf der aufgeteilten <code>sicr()</code> auf"),
        ],
        methode="""<p>Die Simulation nähert sich mit wachsendem <code>n</code> einem Erwartungswert. Für Schadenzahlungen, Renten, IBNR und Quote
lässt sich dieser Wert direkt angeben, weil jede Zahlung nur einfach in die Summe eingeht.</p>
<p>Beim XL geht das nicht. Priorität und Limit hängen am ganzen Zahlungsverlauf eines Schadens, deshalb bleibt es dort bei der
Simulation.</p>""",
        warum="""<p>Aus einem Pool wird jede Zeile mit derselben Wahrscheinlichkeit gezogen. Statt einer Zeile nimmt man den Mittelwert der Zahlungen
und merkt sich für jeden Schaden, mit welcher Wahrscheinlichkeit er im nächsten Jahr in welcher Reserveklasse steht. So geht es Jahr für
Jahr bis zum Ende des Tails weiter. Renten werden mit ihrer Überlebenswahrscheinlichkeit gewichtet, ein IBNR-Schaden ist der Mittelwert
seines Pools.</p>
<p>Verteilungen und Quantile gibt es auf diesem Weg nicht. Dafür bleibt die Simulation nötig.</p>""",
        urteil="später ansehen",
        empfehlung="""<p>Die Methode bleibt dieselbe, es ist aber deutlich mehr als eine Korrektur. Als unabhängige Probe ist die Idee auch ohne Übernahme
nützlich: Mit großem <code>n</code> muss die Simulation auf den ausgerechneten Wert zulaufen.</p>""",
        heute="""<p>Der Ausschnitt zeigt den Einstieg. Die Schritte darunter stehen in derselben Datei.</p>""",
        heute_code=[("R/exact.R", 1, 23)],
    ),
    dict(
        id="cores", schritt="groesser", rang=21, patch=False,
        titel="Auf mehreren Kernen rechnen",
        ort="Großschäden simulieren, <code>sicr(cores = 4)</code> in aktuar3",
        kurz="Die Realisierungen hängen nicht voneinander ab. Sie lassen sich deshalb auf mehrere Kerne verteilen.",
        bedeutung="Spart Wartezeit bei großem <code>n</code>. Die gezogenen Zufallszahlen sind dann andere als auf einem Kern.",
        werte=[
            ("Ergebnisse", "andere Zufallszahlen", "gleiches Verfahren, gleicher Erwartungswert"),
            ("Laufzeit", "nicht gemessen", "für den Vergleich mit 1.1.1 auf dieser Seite"),
            ("Aufwand", "groß", "232 Zeilen in einer eigenen Datei"),
            ("Setzt voraus", "einen Umbau", "Vorbereitung und Schleife müssen getrennt sein"),
        ],
        methode="""<p><code>sicr()</code> zieht eine Realisierung nach der anderen und summiert auf. Keine braucht das Ergebnis der vorigen, nur die
Zufallszahlen laufen fortlaufend weiter.</p>""",
        warum="""<p>Damit das Ergebnis bei gleichem <code>seed</code> immer dasselbe ist, teilt aktuar3 die Realisierungen in feste Blöcke. Jeder Block bekommt
einen eigenen Zufallsstrom, der aus <code>seed</code> abgeleitet wird. Ob zwei oder vier Kerne die Blöcke abarbeiten, ändert dann nichts.</p>
<p>Aufwendig ist weniger das Rechnen als das Drumherum: Jeder Prozess braucht eigenen Speicher, und das Starten kostet Zeit. Bei kleinem
<code>n</code> lohnt es sich nicht.</p>""",
        urteil="später ansehen",
        empfehlung="""<p>Die einzelnen Beschleunigungen weiter oben sind einfacher und ändern keine Zahl. Sie kommen besser zuerst.</p>""",
        heute="""<p>Der Ausschnitt zeigt, wie die Realisierungen aufgeteilt werden und jeder Block seinen Zufallsstrom bekommt.</p>""",
        heute_code=[("R/parallel.R", 26, 42)],
    ),
]
