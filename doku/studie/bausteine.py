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
]

BAUSTEINE = [
    dict(
        id="pause", schritt="simulieren", rang=2,
        titel="Die Pause hinter der Fortschrittsanzeige",
        ort="Großschäden simulieren, in <code>sicr()</code>",
        kurz="Nach jeder Realisierung wartet <code>sicr()</code> eine Zehntelsekunde. Die Anzeige braucht diese Pause nicht.",
        bedeutung="Ergebnisse bleiben gleich. Mit Fortschrittsanzeige fällt je Realisierung eine Zehntelsekunde Wartezeit weg.",
        werte=[
            ("Ergebnisse", "unverändert", "bitgleich mit 1.1.1"),
            ("Laufzeit", "24,7 → 16,1 s", "100 Realisierungen mit Anzeige, Median aus je 4 Läufen"),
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
        id="xl", schritt="simulieren", rang=3,
        titel="XL nur für Schäden rechnen, die die Priorität erreichen können",
        ort="Großschäden simulieren, in <code>sicr()</code>",
        kurz="Die meisten Großschäden kommen nie an die Priorität. Für sie steht der XL-Anteil schon vorher fest: 0.",
        bedeutung="Ergebnisse bleiben gleich. Im Beispielbestand fällt gut ein Zehntel der Rechenzeit weg.",
        werte=[
            ("Ergebnisse", "unverändert", "bitgleich mit 1.1.1"),
            ("Laufzeit", "14,8 → 13,1 s", "100 Realisierungen ohne Anzeige, Median aus je 12 Läufen"),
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
jeder Realisierung. Das ist deutlich mehr Umbau und wird ein eigener Abschnitt.</p>""",
        heute_code=[("R/reinsurance.R", 409, 421)],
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
]
