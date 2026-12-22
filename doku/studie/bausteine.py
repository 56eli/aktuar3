"""Texte der Lernseite. Die Reihenfolge auf der Seite bestimmt GRUPPEN: zuerst, was mit wenig Aufwand viel bringt.

stellen:    (Datei, von, bis[, Einleitung]), Zeilen in sicr 1.1.1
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
    ("sofort", "Zuerst: viel Nutzen für wenig Aufwand",
     "Diese sieben Änderungen lohnen sich fast immer. Jede lässt sich einzeln einbauen, und keine setzt eine andere voraus.",
     "Mit Fortschrittsanzeige mehr als doppelt so schnell. Vier Fehler, die unbemerkt falsche Zahlen liefern, sind behoben, und der Excel-Export der "
     "Vignette läuft durch.",
     "sieben kleine Änderungen, zusammen knapp 40 Zeilen",
     ["pause", "quote", "exposure", "history", "rollout", "excel", "xl"]),
    ("umbau", "Danach: der große Umbau",
     "Hier steckt der mit Abstand größte Gewinn, aber auch die meiste Arbeit. Der erste Schritt bringt für sich allein noch nichts, "
     "auf ihm baut aber alles andere auf.",
     "Rund 24-mal so schnell wie sicr 1.1.1. Dazu auf Wunsch mehrere Kerne und Erwartungswerte ohne Zufallsfehler.",
     "mehrere hundert Zeilen, <code>sicr()</code> wird weitgehend neu geschrieben",
     ["aufteilen", "schleife", "cores", "exact"]),
    ("absichern", "Bei Gelegenheit: kleine Absicherungen",
     "Diese Fehler treten nur bei ungewöhnlichen Eingaben auf. Am Alltag ändert sich nichts, dafür ist jede Korrektur schnell gemacht. "
     "Der Umbau macht keine davon überflüssig.",
     "Falsche Eingaben fallen sofort auf, statt später Rätsel aufzugeben.",
     "sechs kleine Korrekturen, zusammen 17 Zeilen",
     ["n", "mortality", "kleinnull", "tail", "backtesting", "output"]),
    ("tempo", "Nur ohne den Umbau: kleine Beschleunigungen",
     "Diese fünf Stellen fallen beim großen Umbau größtenteils weg oder werden dabei ohnehin neu geschrieben. Sie lohnen sich deshalb vor allem, wenn es "
     "bei der bisherigen <code>sicr()</code> bleiben soll, und dann am besten alle zusammen.",
     "Zusammen rund ein Sechstel weniger Laufzeit. Einzeln merkt man nichts davon.",
     "fünf Änderungen, zusammen 30 Zeilen",
     ["summen", "renten", "cum2inc", "ibnrxl", "ibnrzahlung"]),
]

# Balken im Überblick: 100 Realisierungen mit Fortschrittsanzeige in Sekunden
BALKEN = [("sicr 1.1.1", 22.4), ("nach dem ersten Paket", 9.7), ("nach dem großen Umbau (aktuar3 heute)", 0.6)]

# Je Änderung: Nutzen (1 bis 4), was man davon hat, Aufwand (1 bis 4), Fazit unter „Lohnt sich das?“
STUFEN_NUTZEN = ["gering", "mittel", "hoch", "sehr hoch"]
STUFEN_AUFWAND = ["sehr klein", "klein", "mittel", "groß"]
WERT = {
    "pause": (4, "halbe Laufzeit mit Anzeige", 1,
              "Unbedingt. Eine Zeile löschen, und 100 Realisierungen dauern nur noch halb so lang. Besser wird das Verhältnis von Aufwand und Nutzen auf "
              "dieser Seite nicht mehr."),
    "quote": (4, "verhindert falsche Quotenanteile", 1,
              "Unbedingt. Der Fehler kann den Quotenanteil massiv verfälschen, und man merkt nichts davon. Dafür sind drei geänderte Zeilen sehr wenig."),
    "exposure": (3, "verhindert falsche IBNR-Schäden", 1,
                 "Ja. Drei Zeilen reichen, und man muss nie wieder darauf achten, wie die Tabelle sortiert ist."),
    "history": (3, "verhindert falsche XL-Anteile", 1,
                "Ja. Die Verwechslung passiert leicht, sobald man Daten zwischendurch sortiert, und ist im Ergebnis kaum zu erkennen."),
    "rollout": (3, "verhindert verschwundene Reserven", 1,
                "Ja. Ein einziger falscher Buchstabe lässt sonst die gesamte Reserve eines Special Claims verschwinden."),
    "excel": (3, "Export der Vignette läuft durch", 1,
              "Ja, sobald man mehr als drei Blätter aneinanderhängt. Ohne die Änderung wird der Export gar nicht fertig."),
    "xl": (2, "gut ein Zehntel schneller", 2,
           "Ja, wenn der große Umbau noch warten soll. Es ist die größte Einzelersparnis innerhalb der Rechnung. Wer gleich umbaut, kann diesen Abschnitt "
           "überspringen, denn dort steckt dieselbe Idee schon drin."),
    "aufteilen": (1, "Grundlage für alles Weitere", 3,
                  "Auf lange Sicht sehr. Der Aufwand ist mittel, und zunächst wird nichts schneller. Danach sind aber eine rund 24-mal so schnelle "
                  "Simulation, mehrere Kerne und exakte Erwartungswerte möglich."),
    "schleife": (4, "rund 24-mal so schnell", 4,
                 "Ja, wenn man oft oder mit vielen Realisierungen rechnet. Es ist die meiste Arbeit auf dieser Seite, aber auch mit Abstand der größte Gewinn: "
                 "Aus knapp zweieinhalb Minuten für 1.000 Realisierungen werden knapp sechs Sekunden."),
    "cores": (3, "mit 4 Kernen noch einmal 3,3-mal so schnell", 3,
              "Ja, bei sehr vielen Realisierungen. Unter einigen hundert merkt man kaum etwas davon. Sinnvoll ist das erst, wenn die Schleife selbst schnell ist."),
    "exact": (3, "Best Estimate brutto ohne Zufallsfehler", 3,
              "Ja, wenn es vor allem um den Best Estimate geht. Das Netto wird im Beispiel mit 600 Realisierungen fast so genau wie sonst mit 10.000. Für "
              "Verteilungen und Quantile hilft es nicht."),
    "n": (2, "keine zu kleinen Ergebnisse mehr", 1,
          "Ja, vor allem, wenn <code>n</code> irgendwo berechnet wird. Fünf Zeilen, und das Thema ist erledigt."),
    "mortality": (2, "falsche Sterbetafeln fallen auf", 1,
                  "Ja. Die Prüfung ist ja schon da, es fehlt nur ein Buchstabe, damit sie auch funktioniert."),
    "kleinnull": (1, "einheitliche Ausgabe ohne Rückversicherung", 1,
                  "Ja, falls auch ohne Rückversicherung gerechnet wird. Sonst merkt man davon nichts."),
    "tail": (1, "Meldung statt falscher Pools", 1,
             "Kann man mitnehmen. Mit einem Tail ab Jahr 2 rechnet wahrscheinlich kaum jemand, aber wenn doch, ist das Ergebnis falsch."),
    "backtesting": (1, "Meldung statt sinnlosem Diagramm", 1,
                    "Kann man mitnehmen. Der Punkt war im Code ohnehin schon vorgemerkt."),
    "output": (1, "Funktion tut, was die Warnung sagt", 1,
               "Kann man mitnehmen. Wichtig ist es nur, wenn man <code>xl_cashflow()</code> selbst aufruft."),
    "summen": (1, "weniger Speicherbedarf", 1,
               "Als Teil des Pakets ja. Von den fünf kleinen Beschleunigungen nimmt diese dem Speicher am meisten Arbeit ab. Beim großen Umbau fällt sie weg."),
    "renten": (1, "sechsmal schnellere Suche nach Renten", 1,
               "Als Teil des Pakets ja, denn es sind nur zwei Zeilen. Beim großen Umbau fällt die Suche ganz weg."),
    "cum2inc": (1, "einfachere Zeile", 1,
                "Ja, schon weil die Zeile verständlicher wird. aktuar3 rechnet auch nach dem großen Umbau noch so."),
    "ibnrxl": (1, "keine doppelte Rechnung", 2,
               "Als Teil des Pakets ja. Allein lohnt es sich kaum, und beim großen Umbau erledigt es sich nebenbei."),
    "ibnrzahlung": (1, "kürzerer Code", 2,
                    "Geschmackssache. Am ehesten spricht der kürzere Code dafür. Beim großen Umbau wird diese Stelle ohnehin neu geschrieben."),
}

UNGEMESSEN = ('Laufzeit', 'praktisch gleich', 'nicht eigens gemessen')
KLEINE = ('Laufzeit', 'einzeln nicht messbar', 'alle fünf <a href="#tempo">kleinen Beschleunigungen</a> zusammen 11,0 → 9,2 s')
VORHER_NACHHER = """<p>Das Skript einmal vor und einmal nach der Änderung im selben Ordner ausführen. Beim ersten Mal speichert es das Ergebnis,
beim zweiten Mal vergleicht es damit. Am Ende muss <code>TRUE</code> stehen.</p>"""

BAUSTEINE = [
    dict(
        id="aufteilen", schritt="simulieren", patch=False,
        titel="Zuerst sicr() in zwei Teile zerlegen",
        ort="<code>sicr()</code>",
        kurz="Heute steht alles in einer langen Funktion: Prüfungen, Vorbereitung, Simulation und Ausgabe. Trennt man die Vorbereitung von der "
             "Simulation, wird jeder weitere Schritt viel einfacher.",
        bedeutung="Für sich allein kein Gewinn, aber die Grundlage für die drei nächsten Punkte.",
        werte=[
            ("Ergebnisse", "bleiben gleich", "es wird nur Code verschoben"),
            ("Laufzeit", "zunächst unverändert", "der Gewinn kommt mit der neuen Schleife"),
            ("Aufwand", "vor allem Verschieben", "wenig neue Logik, dafür viele Zeilen, die umziehen"),
            ("Setzt voraus", "nichts", ""),
        ],
        methode="""<p>Vieles von dem, was <code>sicr()</code> berechnet, hat mit dem Zufall nichts zu tun: Übergangsfaktoren, Indizes, Pools, die erwarteten
Spätschäden. Das alles steht fest, bevor die erste Realisierung beginnt. Erst danach wird gewürfelt.</p>""",
        warum="""<p>In aktuar3 ist <code>sicr()</code> nur noch wenige Zeilen lang. <code>.sicr_prepare()</code> erledigt alles, was vor der Schleife passiert, und gibt es
als eine Liste zurück. <code>.sicr_simulate()</code> bekommt diese Liste und zieht damit die Realisierungen.</p>
<p>Das hilft gleich mehrfach. Die Schleife lässt sich austauschen, ohne die Vorbereitung anzufassen. Mehrere Kerne können mit denselben
vorbereiteten Daten arbeiten. Die exakte Rechnung nutzt sie ebenfalls, und <code>sicr_series()</code> muss sie nicht für jede Realisierung neu
berechnen.</p>""",
        hinweis="""<p>Am sichersten geht es in kleinen Schritten. Zuerst wandert der Code vor der Schleife unverändert in die neue Funktion, danach die Schleife
und zuletzt die Ausgabe. Nach jedem Schritt vergleicht man mit <code>identical()</code>, ob bei gleichem <code>seed</code> noch dasselbe herauskommt.</p>""",
        heute="""<p>Das ist die ganze Funktion <code>sicr()</code> nach der Aufteilung, ohne die Liste der Argumente:</p>""",
        heute_code=[("R/sicr.R", 148, 176)],
    ),
    dict(
        id="schleife", schritt="simulieren", patch=False,
        titel="Die Schleife nur das rechnen lassen, was sich ändert",
        ort="<code>sicr()</code>, Schleife über die Realisierungen",
        kurz="sicr 1.1.1 füllt in jeder Realisierung ein Array mit 2,4 Millionen Feldern, und die meisten davon sind 0. aktuar3 fasst nur noch die Felder "
             "an, in denen wirklich etwas passiert.",
        bedeutung="Der größte Gewinn überhaupt: 1.000 Realisierungen dauern knapp sechs Sekunden statt knapp zweieinhalb Minuten.",
        werte=[
            ("Ergebnisse", "gleich bis auf Rundung", "gleiche Zufallszahlen; größte relative Abweichung im Vergleichstest 1,7e-10"),
            ("Laufzeit", "11,8 s → 0,5 s", "100 Realisierungen ohne Anzeige, Median aus je 6 Läufen"),
            ("Aufwand", "mehrere hundert Zeilen", "die Simulation wird neu geschrieben"),
            ("Setzt voraus", '<a href="#aufteilen">Aufteilung</a>', "nicht zwingend, macht es aber viel einfacher"),
        ],
        methode="""<p>In jeder Realisierung wird jeder Großschaden Jahr für Jahr bis zum Ende des Tails weiterentwickelt. Danach kommen Renten, XL und IBNR dazu, und
am Ende wird alles aufsummiert.</p>""",
        warum="""<p>Der Gewinn kommt aus mehreren Ideen, die ineinandergreifen. Gemessen wurde nur die Summe, nicht jede einzeln:</p>
<ul><li><b>Nur offene Schäden verfolgen.</b> Ein Schaden mit Reserveklasse 0 bleibt fast immer abgeschlossen. Jedes Jahr werden nur die offenen
weitergeführt, dazu die wenigen, die wieder aufleben.</li>
<li><b>Alle Zufallszahlen auf einmal ziehen.</b> Es sind dieselben Zahlen in derselben Reihenfolge wie vorher, deshalb kommt auch dasselbe heraus.</li>
<li><b>Pools hintereinander ablegen.</b> Statt aus verschachtelten Listen liest die Schleife aus einfachen Vektoren. Das übernimmt
<code>.pool_table()</code>.</li>
<li><b>Nur Zahlungen speichern, die nicht 0 sind.</b> Damit entfällt das große Array, und R muss kaum noch Speicher aufräumen.</li>
<li><b>Renten gemeinsam abwickeln.</b> Alle neuen Renten einer Realisierung laufen in einem Aufruf statt einzeln.</li>
<li><b>Den XL nur dort rechnen, wo er greifen kann.</b> Das ist dieselbe Idee wie bei der <a href="#xl">Auswahl beim XL</a>.</li></ul>
<p>Der Preis dafür: Der Code ist schwerer zu lesen, weil er mit Feldnummern statt mit ganzen Matrizen arbeitet.</p>""",
        hinweis="""<p>Auch hier hilft es, eine Idee nach der anderen umzusetzen und jedes Mal mit der alten Fassung zu vergleichen. Weil Zahlen in anderer
Reihenfolge addiert werden, ist <code>all.equal()</code> dafür besser geeignet als <code>identical()</code>.</p>
<p>Die fünf <a href="#tempo">kleinen Beschleunigungen</a> braucht man nach diesem Umbau größtenteils nicht mehr.</p>""",
        heute="""<p>Das Kernstück, <code>.sicr_sample_known()</code>, würfelt eine Realisierung der bekannten Schäden. Es ersetzt die Schleife über die Jahre:</p>""",
        heute_code=[("R/sicr.R", 588, 653)],
    ),
    dict(
        id="mortality", schritt="eingabe",
        titel='Ein Tippfehler legt die Prüfung der Sterbetafel lahm',
        ort='<code>mortality_ok()</code>',
        kurz='Eigentlich soll die Funktion melden, wenn eine Sterbewahrscheinlichkeit nicht zwischen 0 und 1 liegt. Wegen eines vertippten '
             'Spaltennamens tut sie das nie.',
        bedeutung='Fehlerhafte Sterbetafeln fallen auf, bevor damit gerechnet wird.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'solange die Sterbetafel in Ordnung ist'),
            UNGEMESSEN,
            ('Aufwand', '1 Zeile', 'ein fehlender Buchstabe'),
        ],
        methode="""<p>Aus der Sterbetafel zieht <code>sicr()</code>, wie lange eine Rente noch läuft. Vorher soll <code>mortality_ok()</code> sicherstellen, dass
die Tafel stimmt.</p>""",
        stellen=[
            ('R/data_checks.R', 684, 688),
        ],
        warum="""<p>Die Spalte heißt <code>Probability</code>, im Code steht aber <code>Probabilty</code>. R beschwert sich darüber nicht: Eine Spalte, die es
nicht gibt, ist einfach <code>NULL</code>, und <code>any(NULL &lt; 0)</code> ergibt <code>FALSE</code>. Die Prüfung sieht also aus, als wäre
alles in Ordnung, egal was in der Tafel steht.</p>""",
        hinweis="""<p>Es fehlt nur ein Buchstabe, an zwei Stellen in derselben Zeile. Wer mit einer gültigen Sterbetafel arbeitet, merkt davon nichts.</p>""",
        pruefen_text="""<p>Das Skript schreibt eine negative Wahrscheinlichkeit in die Sterbetafel. sicr 1.1.1 meldet trotzdem <code>TRUE</code>. Nach der Änderung
kommt ein Hinweis und <code>FALSE</code>.</p>""",
        heute="""<p>In aktuar3 ist der Spaltenname genauso berichtigt.</p>""",
        heute_code=[('R/data_checks.R', 587, 591)],
    ),
    dict(
        id="tail", schritt="pools",
        titel='Ein Tail ab Jahr 2 führt zu falschen Pools',
        ort='<code>generate_pools()</code>',
        kurz='Bei <code>start_of_tail = 2</code> dürfte es vor dem Tail gar keinen Pool geben. Tatsächlich entstehen zwei, und niemand erfährt davon.',
        bedeutung='Betrifft nur <code>start_of_tail = 2</code>. Statt mit falschen Pools weiterzurechnen, bricht die Funktion mit einer Meldung ab.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'ab <code>start_of_tail = 3</code>'),
            UNGEMESSEN,
            ('Aufwand', '5 neue Zeilen', 'eine Prüfung am Anfang der Funktion'),
        ],
        methode="""<p>Bis zum Tail hat jedes Abwicklungsjahr seinen eigenen Pool je Reserveklasse, angefangen mit Jahr 2. Ab <code>start_of_tail</code>
werden alle späteren Jahre in einem gemeinsamen Pool je Reserveklasse zusammengefasst.</p>""",
        stellen=[
            ('R/generate_pools.R', 67, 73),
        ],
        warum="""<p>Die Schleife über die Jahre vor dem Tail läuft über <code>2:(start_of_tail - 1)</code>. Beginnt der Tail schon in Jahr 2, wird daraus
<code>2:1</code>. R macht daraus keine leere Schleife, sondern zählt rückwärts: erst Jahr 2, dann Jahr 1. So entstehen zwei Pools, die es nicht
geben sollte. <code>pools2matrix()</code> schließt aus ihrer Anzahl dann auch noch, dass der Tail erst in Jahr 4 beginnt.</p>""",
        hinweis="""<p>Bei üblichen Werten wie 17 passiert nichts davon. Gerade deshalb ist die Prüfung nützlich: Dem Ergebnis selbst würde man den Fehler
nicht ansehen.</p>""",
        pruefen_text="""<p>Das Skript zählt die Pools vor dem Tail. Richtig wären <code>start_of_tail - 2</code>, also 2, 1 und 0. sicr 1.1.1 kommt auf 2, 1
und 2. Nach der Änderung endet der letzte Aufruf mit einer Meldung.</p>""",
        heute="""<p>aktuar3 prüft Anfang und Ende des Tails gemeinsam und achtet dabei auch auf ganze Zahlen.</p>""",
        heute_code=[('R/basic.R', 348, 357)],
    ),
    dict(
        id="rollout", schritt="special",
        titel='Bei einem vertippten Rollout_type verschwindet die Reserve',
        ort='<code>roll_out_single_claim()</code>',
        kurz='Kennt die Funktion den <code>Rollout_type</code> nicht, kündigt sie eine lineare Abwicklung an. Heraus kommen aber lauter Nullen.',
        bedeutung='Betrifft nur einen unbekannten <code>Rollout_type</code>. In dem Fall fehlen bisher alle künftigen Zahlungen des Schadens.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei unbekanntem <code>Rollout_type</code>, sonst bleiben sie gleich'),
            UNGEMESSEN,
            ('Aufwand', '2 Zeilen', 'davon eine nur im Text der Warnung'),
        ],
        methode="""<p>Für jeden Special Claim wird die festgelegte Reserve auf die künftigen Jahre verteilt. Das geht linear fallend, gleichmäßig oder nach
einem eigenen Muster.</p>""",
        stellen=[
            ('R/special_claims.R', 28, 34),
        ],
        warum="""<p>Der Ersatzwert wird in <code>art</code> gespeichert, die Abfragen danach schauen aber auf <code>type</code>. Vermutlich hieß der Parameter
früher einmal <code>art</code>. Deshalb passt keiner der drei Fälle, und die Funktion gibt den vorbereiteten Vektor mit 250 Nullen
unverändert zurück.</p>
<p>Schon <code>"Linear"</code> mit großem L reicht dafür aus. Von einer Reserve von 1.000.000 bleibt dann nichts übrig.</p>""",
        hinweis="""<p>Die Warnung sagt schon richtig, was passieren soll. Mit der Änderung passiert es auch.</p>""",
        pruefen_text="""<p>Beide Summen müssten 1.000.000 ergeben. In sicr 1.1.1 ist die zweite 0.</p>""",
        heute="""<p>In aktuar3 ist die Stelle genauso berichtigt.</p>""",
        heute_code=[('R/special_claims.R', 28, 33)],
    ),
    dict(
        id="n", schritt="vorbereiten",
        titel='n muss eine ganze Zahl sein',
        ort='<code>sicr()</code>, am Anfang',
        kurz='Mit <code>n = 2.5</code> simuliert <code>sicr()</code> zweimal, teilt die Summe aber durch 2,5. Das Ergebnis ist dann um ein Fünftel zu klein.',
        bedeutung='Betrifft nur ein ungültiges <code>n</code>. Dann kommt eine Meldung statt einer falschen Zahl.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bei jedem gültigen <code>n</code>'),
            UNGEMESSEN,
            ('Aufwand', '5 neue Zeilen', 'eine Prüfung am Anfang der Funktion'),
        ],
        methode="""<p><code>sicr()</code> zählt alle Realisierungen zusammen und teilt am Ende durch <code>n</code>.</p>""",
        stellen=[
            ('R/sicr.R', 127, 133),
        ],
        warum="""<p>Die Schleife läuft über <code>seq(n)</code>, und das sind bei 2,5 nur zwei Durchläufe. Geteilt wird trotzdem durch 2,5. Im Beispiel werden
so aus 118.857.509 nur noch 95.086.007. Bei <code>n = 0</code> zählt <code>seq(0)</code> rückwärts, erst 1, dann 0, und die Division
durch 0 liefert <code>NaN</code>.</p>""",
        hinweis="""<p>Von Hand tippt natürlich niemand 2,5 ein. Wird <code>n</code> aber berechnet, etwa als Bruchteil einer anderen Zahl, kann das schnell
passieren.</p>""",
        pruefen_text="""<p>sicr 1.1.1 nimmt alle drei Aufrufe an: Der zweite liefert eine zu kleine Zahl, der dritte <code>NaN</code>. Nach der Änderung bricht schon der zweite mit einer Meldung ab.</p>""",
        heute="""<p>aktuar3 hat dafür eine kleine Hilfsfunktion, die auch <code>sicr_series()</code> verwendet.</p>""",
        heute_code=[('R/sicr.R', 178, 184)],
    ),
    dict(
        id="exposure", schritt="vorbereiten",
        titel='Die Reihenfolge im Exposure darf keine Rolle spielen',
        ort='<code>prepare_ibnr()</code>',
        kurz='Ist <code>exposure</code> nicht nach Anfalljahr sortiert, landen Spätschäden im falschen Jahr. Manchmal bricht <code>sicr()</code> '
             'auch mit einer Meldung ab, die nicht weiterhilft.',
        bedeutung='Betrifft nur ein unsortiertes <code>exposure</code>. Dann stimmen weder die Anzahl noch die Anfalljahre der IBNR-Schäden.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei unsortiertem <code>exposure</code>, sonst bleiben sie gleich'),
            UNGEMESSEN,
            ('Aufwand', '3 neue Zeilen', 'an einer einzigen Stelle'),
        ],
        methode="""<p>Aus dem additiven Modell und dem Exposure ergibt sich, wie viele Spätschäden je Anfalljahr und Abwicklungsjahr noch zu erwarten sind.
Das obere Dreieck gehört zur Vergangenheit. <code>get_expected_ibnr_numbers()</code> setzt es deshalb auf 0.</p>""",
        stellen=[
            ('R/ibnr.R', 367, 375),
        ],
        warum="""<p>Was zur Vergangenheit gehört, erkennt <code>get_expected_ibnr_numbers()</code> an der Zeilennummer und nicht am Anfalljahr. Das klappt nur,
wenn die Zeilen aufsteigend sortiert sind und mit <code>last_orig_year</code> enden. Die Funktion direkt davor,
<code>get_additive_ibnr_model()</code>, sucht das passende Exposure dagegen schon mit <code>match()</code>.</p>
<p>Es reicht, zwei Zeilen zu vertauschen. <code>exposure_ok()</code> hat daran nichts auszusetzen, und eine Meldung erscheint auch nicht:</p>
<table><tr><th>IBNR-Schäden</th><th>sortiert</th><th>2022 und 2023 vertauscht, sicr 1.1.1</th><th>vertauscht, mit Änderung</th></tr>
<tr><td>Anfalljahr 2022</td><td>7</td><td>11</td><td>7</td></tr>
<tr><td>Anfalljahr 2023</td><td>12</td><td>7</td><td>12</td></tr>
<tr><td>alle Anfalljahre</td><td>43</td><td>42</td><td>43</td></tr>
<tr><td>Zahlungen, n = 100</td><td>18.537.106</td><td>18.314.069</td><td>18.537.106</td></tr></table>
<p>Dreht man die ganze Tabelle um, bricht <code>sicr()</code> mit „invalid 'times' argument“ ab. Dass es an der Sortierung liegt, muss man
dann selbst herausfinden.</p>""",
        hinweis="""<p>In der Vignette ist <code>exposure</code> sortiert, dort war also immer alles richtig. Dahinter steckt dasselbe Problem wie bei der
<a href="#quote">Quote</a>.</p>""",
        pruefen_text="""<p>Beide Tabellen müssten gleich aussehen. In sicr 1.1.1 stehen in der zweiten für 2022 elf statt sieben Schäden und für 2023 sieben
statt zwölf.</p>""",
        heute="""<p>aktuar3 sortiert an derselben Stelle. Fehlt ein Anfalljahr, wird es in der Meldung genannt.</p>""",
        heute_code=[('R/ibnr.R', 412, 419)],
    ),
    dict(
        id="history", schritt="vorbereiten",
        titel='Jeder Schaden soll seine eigene Historie bekommen',
        ort='<code>sicr()</code>, am Anfang',
        kurz='<code>history</code> und <code>large_claims_list</code> werden einfach Zeile für Zeile zusammengesetzt. Sind die Schäden unterschiedlich '
             'sortiert, bekommt ein Schaden die Zahlungen eines anderen.',
        bedeutung='Betrifft nur unterschiedlich sortierte Tabellen. Dann sind der XL-Anteil und die Spätschäden falsch.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei abweichender Reihenfolge, sonst bleiben sie gleich'),
            UNGEMESSEN,
            ('Aufwand', '5 neue Zeilen', 'einmal am Anfang der Funktion'),
        ],
        methode="""<p><code>sicr()</code> braucht die Historie zweimal: Beim XL zählen die bisherigen Zahlungen jedes Schadens mit, und ein IBNR-Schaden übernimmt
die Historie eines früheren Schadens.</p>""",
        stellen=[
            ('R/sicr.R', 139, 142),
        ],
        warum="""<p><code>generate_history_per_claim()</code> und <code>generate_claims_list()</code> liefern die Schäden in derselben Reihenfolge. Sortiert oder
filtert man danach eines der beiden Objekte, passen sie nicht mehr zusammen, und <code>sicr()</code> merkt davon nichts. Zum Glück stehen
die Schadennummern in den Zeilennamen von <code>history</code>. Damit lässt sich die richtige Reihenfolge wiederherstellen.</p>
<p>Wie viel das ausmacht, zeigt das Prüfskript: Der XL-Anteil fällt dort von 7.492.459 auf 5.710.502, nur weil nach Schadennummer sortiert
wurde.</p>""",
        hinweis="""<p>Wer beide Objekte so weitergibt, wie sie in der Vignette entstehen, hat bisher richtig gerechnet. Fehlt ein Schaden in
<code>history</code> oder gibt es gar keine Schadennummern, bleibt es bei der alten Zuordnung nach Reihenfolge.</p>""",
        pruefen_text="""<p>Beide Zahlen müssten 7.492.459 sein, in sicr 1.1.1 ist die zweite 5.710.502. Damit es schnell geht, rechnet das Skript nur mit
5 Realisierungen und ohne Renten.</p>""",
        heute="""<p>aktuar3 ordnet genauso zu, bricht aber ab, wenn ein Schaden fehlt oder doppelt vorkommt.</p>""",
        heute_code=[('R/reinsurance.R', 283, 305)],
    ),
    dict(
        id="pause", schritt="simulieren",
        titel="Die Fortschrittsanzeige kommt ohne Pause aus",
        ort="<code>sicr()</code>, in der Schleife über die Realisierungen",
        kurz="Bei eingeschalteter Anzeige wartet <code>sicr()</code> nach jeder Realisierung eine Zehntelsekunde. Nötig ist das nicht.",
        bedeutung="Mit Fortschrittsanzeige halbiert sich im Beispiel fast die Laufzeit.",
        werte=[
            ("Ergebnisse", "bleiben gleich", "bis zur letzten Nachkommastelle"),
            ("Laufzeit", "21,6 → 11,5 s", "100 Realisierungen mit Anzeige, Median aus je 4 Läufen"),
            ("Aufwand", "1 Zeile löschen", ""),
        ],
        methode="""<p>Voreingestellt ist <code>progress = TRUE</code>. Dann zeigt die Schleife bei jedem Durchlauf an, wie weit sie ist und wie lange es
voraussichtlich noch dauert. Auf die Rechnung selbst hat das keinen Einfluss.</p>""",
        stellen=[("R/sicr.R", 426, 438)],
        warum="""<p>Dass die Zeile sofort auf dem Bildschirm erscheint, erledigt bereits <code>flush.console()</code>. <code>Sys.sleep(0.1)</code> hält danach nur
noch die Rechnung auf. Vielleicht sollte die Anzeige dadurch ruhiger wirken, im Code steht dazu nichts.</p>
<p>Bei wenigen Realisierungen fällt das kaum auf. Bei 100 sind es aber schon 10 Sekunden Wartezeit und bei 10.000 knapp 17 Minuten.</p>""",
        hinweis="""<p>Hier kann nichts schiefgehen, denn die Zeile hat weder mit den Daten noch mit den Zufallszahlen zu tun. Wer ohnehin immer mit
<code>progress = FALSE</code> rechnet, bemerkt keinen Unterschied.</p>""",
        pruefen_text="""<p>Das Skript misst 50 Realisierungen einmal mit und einmal ohne Anzeige. In sicr 1.1.1 liegen rund 5 Sekunden dazwischen, und das
ist fast ausschließlich die Pause.</p>""",
        heute="""<p>aktuar3 geht noch einen Schritt weiter und aktualisiert die Anzeige höchstens einmal pro Sekunde. Das lohnt sich erst, wenn eine
Realisierung nur noch wenige Millisekunden dauert. Für sicr 1.1.1 reicht es, die Pause zu streichen.</p>""",
        heute_code=[("R/basic.R", 490, 494)],
    ),
    dict(
        id="renten", schritt="simulieren",
        titel='Nach dem Tail entstehen keine neuen Renten mehr',
        ort='<code>sicr()</code>, in der Schleife über die Realisierungen',
        kurz='sicr 1.1.1 sucht in allen 250 künftigen Jahren nach neuen Renten. Nach <code>end_of_tail</code> kann aber keine mehr dazukommen.',
        bedeutung='Die Suche nach neuen Renten dauert im Beispiel nur noch ein Sechstel der Zeit.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '2 Zeilen', 'eine ändern, eine löschen'),
        ],
        methode="""<p>Mit jeder Ziehung aus einem Pool können bis zu fünf neue Renten entstehen. Sind alle Jahre durchlaufen, sucht <code>which()</code> die Felder
heraus, in denen eine Rente steht. Danach wird eine nach der anderen abgewickelt.</p>""",
        stellen=[
            ('R/sicr.R', 463, 470),
        ],
        warum="""<p>Gezogen wird nur bis <code>end_of_tail</code>, im Beispiel also in 50 von 250 Jahren. Durchsucht werden trotzdem alle, und das sind
788 × 250 × 5 oder rund 985.000 Felder je Realisierung. Beschränkt man die Suche auf den Tail, bleibt ein Fünftel davon übrig. Die Renten werden
weiterhin in derselben Reihenfolge gefunden, deshalb ändern sich auch die Zufallszahlen nicht.</p>
<p>Die Zeile mit <code>array</code> kann ganz entfallen, denn das Objekt wird nirgends mehr verwendet.</p>""",
        hinweis="""<p>Die Änderung ist klein und leicht nachzuvollziehen.</p>""",
        pruefen_text=VORHER_NACHHER,
        heute="""<p>aktuar3 merkt sich neue Renten gleich beim Ziehen und muss sie später gar nicht mehr suchen. Außerdem wickelt es alle Renten einer
Realisierung auf einmal ab.</p>""",
        heute_code=[('R/sicr.R', 684, 700)],
    ),
    dict(
        id="summen", schritt="simulieren",
        titel='Nur aufsummieren, was am Ende gebraucht wird',
        ort='<code>sicr()</code>, in der Schleife über die Realisierungen',
        kurz='Nach jeder Realisierung werden zwölf Matrizen aufaddiert. Ohne <code>detailed_export</code> werden acht davon am Ende wieder verworfen.',
        bedeutung='Bei jeder Realisierung wird deutlich weniger Speicher gebraucht.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '7 neue Zeilen', 'dafür entfällt eine'),
        ],
        methode="""<p><code>known_claims_realisation</code> enthält für jeden Schaden und jedes künftige Jahr zwölf Werte. Neben den Zahlungen sind das zum Beispiel
Reserveklasse, Abwicklungsjahr, die Nummern neuer Renten und die gezogene Zeile. Nach jeder Realisierung wird all das zu
<code>known_claims_array</code> addiert.</p>""",
        stellen=[
            ('R/sicr.R', 419, 424, 'Welche Matrizen gebraucht werden, steht schon vor der Schleife fest:'),
            ('R/sicr.R', 500, 501, 'In der Schleife werden dann nur noch diese addiert:'),
        ],
        warum="""<p>Aufaddiert werden 788 × 250 × 12 Werte, das sind rund 2,4 Millionen Additionen je Realisierung, und jedes Mal legt R dafür ein neues Array an. Ohne
<code>detailed_export</code> stehen in der Ausgabe aber nur die Schadenzahlungen, die aktiven Renten, die künftigen Renten und deren Summe.</p>""",
        hinweis="""<p>Mit <code>detailed_export = TRUE</code> wird weiterhin alles aufsummiert.</p>""",
        pruefen_text=VORHER_NACHHER,
        heute="""<p>aktuar3 kommt ganz ohne das Array mit den zwölf Matrizen aus und merkt sich nur Zahlungen, die nicht 0 sind. Das bringt noch einmal
deutlich mehr, dafür musste aber die ganze Schleife umgebaut werden.</p>""",
        heute_code=[('R/sicr.R', 871, 882)],
    ),
    dict(
        id="xl", schritt="simulieren",
        titel="Den XL nur rechnen, wo er greifen kann",
        ort="<code>sicr()</code>, in der Schleife über die Realisierungen",
        kurz="Die meisten Großschäden bleiben immer unter der Priorität. Dass ihr XL-Anteil 0 ist, weiß man schon vor der Rechnung.",
        bedeutung="Im Beispielbestand spart das gut ein Zehntel der Rechenzeit.",
        werte=[
            ("Ergebnisse", "bleiben gleich", "bis zur letzten Nachkommastelle"),
            ("Laufzeit", "11,1 → 9,6 s", "100 Realisierungen ohne Anzeige, Median aus je 6 Läufen"),
            ("Aufwand", "19 neue Zeilen", "dafür entfallen 6; <code>xl_cashflow()</code> bleibt unverändert"),
        ],
        methode="""<p>Am Ende jeder Realisierung berechnet <code>xl_cashflow()</code> für jeden bekannten Großschaden den XL-Anteil. Dazu hängt die Funktion die gezogenen
Zahlungen an die Historie, kumuliert sie, indexiert die Priorität und zieht die Quote ab. Je Schaden sind das 35 vergangene und 250 künftige
Jahre, und zwar bei jeder Realisierung von Neuem.</p>""",
        stellen=[
            ("R/sicr.R", 409, 416, "Vor der Schleife werden zwei Werte je Schaden berechnet, die sich während der Simulation nicht ändern:"),
            ("R/sicr.R", 504, 513, "In der Schleife entscheiden sie, welche Schäden überhaupt an <code>xl_cashflow()</code> gehen:"),
        ],
        warum="""<p>Im Beispielbestand gibt es 788 Großschäden. In 100 Realisierungen hatten nur 98 davon überhaupt jemals einen künftigen XL-Anteil. sicr 1.1.1
rechnet trotzdem jedes Mal alle 788 durch. Mit der Änderung sind es im Schnitt noch 223.</p>
<p>Welche Schäden wegfallen dürfen, wird bewusst vorsichtig geschätzt. Man zählt alle positiven Zahlungen eines Schadens aus Historie und Zukunft
zusammen. Bleibt schon diese Summe unter der niedrigsten Priorität, die nach der Indexierung möglich ist, kann der XL nicht greifen.
Rückflüsse und die Quote bleiben außen vor, denn sie könnten den Betrag nur kleiner machen. So wird höchstens ein Schaden zu viel gerechnet,
aber nie einer zu wenig.</p>""",
        hinweis="""<p>Wer den Code später liest, muss diese Überlegung nachvollziehen können. Deshalb gehört der Kommentar unbedingt dazu. Wie viel man
spart, hängt vom Bestand ab: Je höher die Priorität im Verhältnis zu den Schäden liegt, desto mehr. Bei einer Priorität von 0 wird
wie bisher jeder Schaden gerechnet.</p>""",
        pruefen_text="""<p>Die Tabelle zeigt, wie wenige Schäden den XL erreichen.</p>""" + VORHER_NACHHER,
        heute="""<p>In aktuar3 steckt dieselbe Idee in <code>.xl_rows()</code>. Dort zählt auch die Quote mit, die Schätzung ist also etwas genauer.
Außerdem wird alles, was nur von der Historie abhängt, einmal vor der Schleife vorbereitet. Dafür musste deutlich mehr umgebaut werden.</p>""",
        heute_code=[("R/reinsurance.R", 409, 421)],
    ),
    dict(
        id="cum2inc", schritt="simulieren",
        titel='cum2inc() muss die Matrix nicht drehen',
        ort='<code>cum2inc()</code>, aufgerufen von <code>xl_cashflow()</code>',
        kurz='Um aus kumulierten Werten wieder Jahreswerte zu machen, reicht es, benachbarte Spalten voneinander abzuziehen.',
        bedeutung='Bringt wenig Zeit, macht die Zeile aber einfacher.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '1 Zeile', ''),
        ],
        methode="""<p><code>xl_cashflow()</code> rechnet mit kumulierten Zahlungen. Ganz am Ende macht <code>cum2inc()</code> aus dem kumulierten XL-Anteil wieder
Werte je Jahr.</p>""",
        stellen=[
            ('R/basic.R', 450, 460),
        ],
        warum="""<p><code>diff()</code> bildet Differenzen nur entlang der Spalten. Deshalb wird die Matrix erst gedreht und danach wieder zurückgedreht. Einfacher
geht es, wenn man die Matrix ohne ihre letzte Spalte von der Matrix ohne ihre erste Spalte abzieht. Gerechnet wird dabei genau dasselbe.</p>""",
        hinweis="""<p>Die neue Zeile ist auch leichter zu lesen. Wer schon die <a href="#xl">Auswahl beim XL</a> übernimmt, spart hier entsprechend weniger, weil
dann weniger Schäden durch die Funktion laufen.</p>""",
        pruefen_text="""<p>Im Skript stehen beide Fassungen nebeneinander, das Paket bleibt also, wie es ist. Am Ende muss <code>TRUE</code> stehen.</p>""",
        heute="""<p>aktuar3 rechnet hier genauso.</p>""",
        heute_code=[('R/basic.R', 442, 450)],
    ),
    dict(
        id="ibnrzahlung", schritt="simulieren",
        titel='Zahlungen für IBNR-Schäden direkt in eine Matrix schreiben',
        ort='<code>sample_ibnr()</code> in <code>sicr()</code>',
        kurz='Jeder Spätschaden übernimmt die Zahlungen eines früheren Schadens, nur um einige Jahre verschoben. Das geht auch ohne <code>Vectorize()</code>.',
        bedeutung='Bringt wenig Zeit, macht den Code aber kürzer.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '8 neue Zeilen', 'dafür entfallen 15'),
        ],
        methode="""<p>Für jeden erwarteten Spätschaden wird ein früherer Schaden gezogen, der im selben Abwicklungsjahr zum Großschaden wurde. Der Spätschaden
übernimmt dessen vergangene und künftige Zahlungen, verschoben um den Abstand zwischen den beiden Anfalljahren.</p>""",
        stellen=[
            ('R/sicr.R', 203, 218, 'Diese beiden Hilfsfunktionen werden nicht mehr gebraucht:'),
            ('R/sicr.R', 224, 229, 'Stattdessen kommen die Zahlungen direkt in eine Matrix:'),
        ],
        warum="""<p><code>Vectorize()</code> klingt schneller, als es ist: Die Funktion wird trotzdem für jeden Schaden einzeln aufgerufen, und R muss die Teile
danach zusammensetzen. Weil sie als Spalten zurückkommen, ist auch noch ein <code>t()</code> nötig. Legt man die Matrix vorher
an, spart man sich beides.</p>""",
        hinweis="""<p>Viel Zeit spart man damit nicht. Eher spricht dafür, dass man beim Lesen nicht mehr den Umweg über eine Funktion in der Funktion
gehen muss.</p>""",
        pruefen_text=VORHER_NACHHER,
        heute="""<p>aktuar3 verschiebt nur Zahlungen, die nicht 0 sind. Das ist schneller, aber nicht so leicht zu lesen.</p>""",
        heute_code=[('R/sicr.R', 981, 998)],
    ),
    dict(
        id="ibnrxl", schritt="simulieren",
        titel='XL-Indizes der IBNR-Schäden nur einmal berechnen',
        ort='<code>sample_ibnr()</code> in <code>sicr()</code>',
        kurz='Bei den bekannten Schäden werden die Indizes einmal vor der Schleife berechnet. Bei den IBNR-Schäden passiert es in jeder Realisierung '
             'aufs Neue, obwohl immer dasselbe herauskommt.',
        bedeutung='Die Indizes werden nur noch einmal statt in jeder Realisierung berechnet.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'bis zur letzten Nachkommastelle'),
            KLEINE,
            ('Aufwand', '11 neue Zeilen', 'und eine geänderte'),
        ],
        methode="""<p>Priorität und Limit werden von Jahr zu Jahr mit einem Index fortgeschrieben, der vom Anfalljahr und vom Vertrag abhängt.
<code>generate_xl_indices_per_claim()</code> stellt diese Indizes für jeden Schaden zusammen.</p>""",
        stellen=[
            ('R/sicr.R', 409, 416, 'Die Berechnung für die IBNR-Schäden wandert vor die Schleife:'),
            ('R/sicr.R', 247, 259, 'In <code>sample_ibnr()</code> wird das Ergebnis nur noch übergeben:'),
        ],
        warum="""<p>Wie viele Spätschäden in welchem Anfalljahr zu erwarten sind, steht schon vor der Simulation fest. Zufällig ist nur, wessen Zahlungen sie
übernehmen. Die Indizes ändern sich also nie. <code>xl_cashflow()</code> hat dafür sogar schon den passenden Parameter
<code>xl_indices_per_claim</code>, er wird hier nur nicht genutzt.</p>""",
        hinweis="""<p>Für die bekannten Schäden ist es im Code schon so gelöst. Die IBNR-Schäden ziehen hier nur nach.</p>""",
        pruefen_text=VORHER_NACHHER,
        heute="""<p>aktuar3 bereitet vor der Schleife alles vor, was für die IBNR-Schäden feststeht. Dazu gehören neben den Indizes auch Priorität, Limit und
Quote.</p>""",
        heute_code=[('R/sicr.R', 939, 947)],
    ),
    dict(
        id="output", schritt="simulieren",
        titel='xl_cashflow() tut nicht, was die Warnung ankündigt',
        ort='<code>xl_cashflow()</code>',
        kurz='Bei einem ungültigen <code>output</code> verspricht die Warnung, dass nur die künftigen Jahre zurückkommen. Tatsächlich kommen alle Jahre.',
        bedeutung='Betrifft nur, wer <code>xl_cashflow()</code> selbst mit ungültigem <code>output</code> aufruft. <code>sicr()</code> macht das nie.',
        werte=[
            ('Ergebnisse', 'werden berichtigt', 'nur bei ungültigem <code>output</code>, sonst bleiben sie gleich'),
            UNGEMESSEN,
            ('Aufwand', '1 Zeile', '<code>&lt;-</code> statt <code>==</code>'),
        ],
        methode="""<p>Mit <code>output</code> legt man fest, ob <code>xl_cashflow()</code> die vergangenen Jahre, die künftigen oder alle zurückgibt.</p>""",
        stellen=[
            ('R/reinsurance.R', 310, 325),
        ],
        warum="""<p><code>output == "future"</code> ist ein Vergleich und keine Zuweisung. In <code>output</code> steht danach also immer noch der ungültige Wert.
Keine der beiden folgenden Abfragen passt, und deshalb greift der letzte Fall, der alle Jahre zurückgibt.</p>""",
        hinweis="""<p>Die Korrektur ist winzig, und an richtigen Aufrufen ändert sie nichts.</p>""",
        pruefen_text="""<p>Beide Aufrufe müssten 250 Spalten liefern. In sicr 1.1.1 sind es beim zweiten 285.</p>""",
        heute="""<p>In aktuar3 ist die Zeile genauso berichtigt.</p>""",
        heute_code=[('R/reinsurance.R', 461, 464)],
    ),
    dict(
        id="quote", schritt="verdichten",
        titel="Die Quote muss zum Anfalljahr passen",
        ort="<code>aggregate_large_claims_results()</code>, <code>compute_special_claims()</code> und <code>compute_small_claims()</code>",
        kurz="Sind die Zeilen in <code>reinsurance</code> nicht nach Anfalljahr sortiert, rechnet sicr 1.1.1 mit der Quote eines anderen Jahres. "
             "Einen Hinweis darauf gibt es nicht.",
        bedeutung="Betrifft nur ein unsortiertes <code>reinsurance</code>. Dann ist der Quotenanteil falsch, im Beispiel um mehr als die Hälfte zu hoch.",
        werte=[
            ("Ergebnisse", "werden berichtigt", "nur bei unsortiertem <code>reinsurance</code>, sonst bleiben sie gleich"),
            UNGEMESSEN,
            ("Aufwand", "3 Zeilen", "dieselbe Änderung in drei Dateien"),
        ],
        methode="""<p>Nach der Simulation werden die Schäden je Anfalljahr zusammengefasst. Jedes Anfalljahr wird dann mit seiner Quote multipliziert, und
daraus entsteht <code>large_ceded_quota_payments</code>.</p>""",
        stellen=[
            ("R/aggregate_large_claims_results.R", 189, 194, "Bei den Großschäden:"),
            ("R/special_claims.R", 347, 350, "Bei den Special Claims:"),
            ("R/small_claims.R", 610, 613, "Bei den Kleinschäden:"),
        ],
        warum="""<p><code>%in%</code> sagt nur, <em>ob</em> ein Jahr im Zeitraum liegt. Die Quoten kommen deshalb in der Reihenfolge heraus, in der sie in
<code>reinsurance</code> stehen. <code>match()</code> sucht dagegen zu jedem Anfalljahr die passende Zeile. <code>sicr()</code> und
<code>xl_cashflow()</code> machen das auch in sicr 1.1.1 schon so, nur diese drei Stellen nicht.</p>
<p>Zum Vergleich wurde der Beispielvertrag umgedreht, sodass das jüngste Jahr oben steht. Am Vertrag selbst ändert das nichts, am künftigen
Quotenanteil der Großschäden aber sehr wohl (100 Realisierungen):</p>
<table><tr><th>Anfalljahr</th><th>sortiert</th><th>umgedreht, sicr 1.1.1</th><th>umgedreht, mit Änderung</th></tr>
<tr><td>1989</td><td>229.319</td><td>91.728</td><td>229.319</td></tr>
<tr><td>2006</td><td>502.094</td><td>502.094</td><td>502.094</td></tr>
<tr><td>2023</td><td>2.145.432</td><td>5.363.580</td><td>2.145.432</td></tr>
<tr><td>alle Jahre</td><td>37.004.137</td><td>58.682.255</td><td>37.004.137</td></tr></table>
<p>2006 stimmt nur deshalb, weil es genau in der Mitte liegt und beim Umdrehen an seinem Platz bleibt. Bei Special Claims und
Kleinschäden passiert dasselbe. Mit der Änderung ist es an allen drei Stellen egal, wie die Tabelle sortiert ist.</p>
<p>Auch <code>reinsurance_ok()</code> hilft hier nicht: Die Funktion prüft, ob alle Anfalljahre da sind, aber nicht, in welcher Reihenfolge.</p>""",
        hinweis="""<p>In der Vignette ist <code>reinsurance</code> sortiert, dort war also immer alles richtig. Die Änderung hilft, wenn die Tabelle einmal anders
sortiert ankommt, zum Beispiel aus Excel.</p>""",
        pruefen_text="""<p>Die beiden Summen am Ende müssten gleich sein. In sicr 1.1.1 sind es 141.470.291 und 148.814.212, nach der Änderung zweimal
141.470.291. Anders als in der Tabelle oben zählt hier auch die Historie mit, und gerechnet wird nur mit 5 Realisierungen.</p>""",
        heute="""<p>In aktuar3 rufen alle drei Stellen dieselbe kleine Hilfsfunktion auf. Fehlt ein Anfalljahr, bricht sie mit einer Meldung ab.</p>""",
        heute_code=[("R/reinsurance.R", 271, 280)],
    ),
    dict(
        id="kleinnull", schritt="klein",
        titel='Kleinschäden ohne Rückversicherung: Nullen statt nichts',
        ort='<code>compute_small_claims()</code>',
        kurz='Gibt es keine Rückversicherung, sollte <code>small_ceded_quota_payments</code> eine Matrix voller Nullen sein. Stattdessen ist es leer.',
        bedeutung='Betrifft nur Rechnungen ohne Rückversicherung. Die Tabelle lässt sich danach ganz normal nach Excel ausgeben.',
        werte=[
            ('Ergebnisse', 'werden ergänzt', 'nur ohne <code>reinsurance</code>, sonst bleiben sie gleich'),
            UNGEMESSEN,
            ('Aufwand', '1 Zeile', 'zwei Anführungszeichen löschen'),
        ],
        methode="""<p>Zum Schluss berechnet die Funktion den Quotenanteil der Kleinschäden, sofern es eine Rückversicherung gibt. Für den anderen Fall
legt sie schon am Anfang eine Matrix mit Nullen bereit.</p>""",
        stellen=[
            ('R/small_claims.R', 607, 615),
        ],
        warum="""<p>Abgefragt wird das Wort <code>"reinsurance"</code> in Anführungszeichen und nicht das Objekt. Ein Wort ist aber nie <code>NULL</code>, also wird
immer gerechnet, auch ganz ohne Rückversicherung. Die Quote ist dann leer, und das leere Ergebnis überschreibt die
vorbereiteten Nullen.</p>""",
        hinweis="""<p>Die Ausgabe sieht dann immer gleich aus, und wer damit weiterrechnet, braucht keine Sonderbehandlung.</p>""",
        pruefen_text="""<p>sicr 1.1.1 liefert <code>NULL</code> und die Länge 0. Nach der Änderung sind es 35 Zeilen und 285 Spalten.</p>""",
        heute="""<p>In aktuar3 ist die Abfrage genauso berichtigt.</p>""",
        heute_code=[('R/small_claims.R', 620, 627)],
    ),
    dict(
        id="excel", schritt="excel",
        titel='Der Excel-Export bleibt bei vielen Blättern hängen',
        ort='<code>add_sicr_worksheet()</code> und <code>add_sicr_aggr_worksheet()</code>',
        kurz='Hängt man wie in der Vignette viele Blätter mit <code>%&gt;%</code> aneinander, wird der Export nicht mehr fertig.',
        bedeutung='Lange Ketten wie in der Vignette laufen damit überhaupt erst durch.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'es entstehen dieselben Blätter'),
            ('Laufzeit', '0,7 s statt über 110 s', 'für vier Blätter; mit sicr 1.1.1 nach 110 s abgebrochen'),
            ('Aufwand', '6 neue Zeilen', 'dieselbe Ergänzung in zwei Funktionen'),
        ],
        methode="""<p>In der Vignette entsteht die Arbeitsmappe in einer langen Kette. Jedes <code>add_sicr_worksheet()</code> nimmt die Mappe, fügt ein Blatt hinzu und
reicht sie weiter.</p>""",
        stellen=[
            ('R/Excel_Output.R', 34, 38, 'In <code>add_sicr_worksheet()</code>:'),
            ('R/Excel_Output.R', 257, 261, 'In <code>add_sicr_aggr_worksheet()</code>:'),
        ],
        warum="""<p>R berechnet ein Argument erst, wenn es wirklich gebraucht wird, und daran ändert auch <code>%&gt;%</code> nichts. In
<code>add_sicr_worksheet()</code> wird die Mappe aber erst tief im Inneren einer weiteren langen Kette gebraucht. Dort fängt R an, das vorige Blatt
zu bauen, und stößt dabei auf das Blatt davor, und so weiter. Ab vier Blättern ist das so tief verschachtelt, dass R an eine Grenze stößt und
auf jeder Ebene wieder von vorn anfängt. Der Export kommt dann nicht mehr zum Ende.</p>
<p><code>force(workbook)</code> sorgt dafür, dass die Mappe gleich zu Beginn fertig vorliegt. So ist immer nur ein Blatt in Arbeit.</p>
<p>Ausprobiert wurde das mit openxlsx2 1.32. Mit einer älteren Version kann es sich anders verhalten.</p>""",
        hinweis="""<p>Die Kette aus der Vignette mit ihren 32 Blättern läuft damit in rund 8 Sekunden durch. Ohne die Änderung kann man sich behelfen, indem man
die Mappe nach jedem Blatt in einer Variablen speichert.</p>""",
        pruefen_text="""<p>Das Skript baut Mappen mit einem, zwei, drei und vier Blättern und stoppt jeweils die Zeit. Mit sicr 1.1.1 erscheinen nur drei Zeiten, danach
muss man abbrechen. Nach der Änderung dauert jede Mappe rund eine Sekunde oder weniger.</p>""",
        heute="""<p>aktuar3 macht es in beiden Funktionen genauso.</p>""",
        heute_code=[('R/Excel_Output.R', 34, 37)],
    ),
    dict(
        id="backtesting", schritt="plots",
        titel='Backtesting braucht mindestens ein neues Jahr',
        ort='<code>backtesting_multiyears()</code>',
        kurz='Reichen die neuen Daten noch gar nicht über <code>last_orig_year</code> hinaus, gibt es nichts zu vergleichen. sicr 1.1.1 zeichnet trotzdem '
             'ein Diagramm.',
        bedeutung='Statt eines Diagramms ohne Aussage kommt eine Meldung.',
        werte=[
            ('Ergebnisse', 'bleiben gleich', 'sobald ein neues Jahr vorliegt'),
            UNGEMESSEN,
            ('Aufwand', '4 neue Zeilen', 'dafür entfällt ein Kommentar'),
        ],
        methode="""<p><code>backtesting_multiyears()</code> stellt für jedes Jahr nach der Reservierung die erwarteten Zahlungen den tatsächlichen gegenüber.</p>""",
        stellen=[
            ('R/plots.R', 1982, 1990),
        ],
        warum="""<p>Im Code ist der Fall schon als Kommentar vorgemerkt: „Fehler abfangen, dass years_count &lt; 1“. Nur die Abfrage dazu fehlt noch. Ohne
neues Jahr ist <code>n_years</code> gleich 0. Die Schleife läuft dann über <code>1:0</code>, also rückwärts, und das Diagramm zeigt die beiden
Jahre 2024 und 2023 mit demselben Erwartungswert.</p>""",
        hinweis="""<p>Damit ist der vorgemerkte Punkt erledigt.</p>""",
        pruefen_text="""<p>sicr 1.1.1 gibt eine Tabelle mit den Jahren 2024 und 2023 zurück. Nach der Änderung erscheint stattdessen eine Meldung.</p>""",
        heute="""<p>In aktuar3 steht dieselbe Prüfung.</p>""",
        heute_code=[('R/plots.R', 1511, 1514)],
    ),
    dict(
        id="exact", schritt="simulieren", patch=False,
        titel="Erwartungswerte ausrechnen statt simulieren",
        ort="<code>sicr(exact = TRUE)</code> in aktuar3",
        kurz="Den Best Estimate kann man fast vollständig ausrechnen, ganz ohne Zufallszahlen. Nur für den XL braucht man noch die Simulation.",
        bedeutung="Ein zusätzlicher Rechenweg. Der Best Estimate brutto hängt dann nicht mehr vom Zufall ab.",
        werte=[
            ("Ergebnisse", "andere Zahlen", "derselbe Erwartungswert, aber brutto ohne Zufallsfehler"),
            ("Laufzeit", "3,6 s für 600 Realisierungen", "beim Netto fast so genau wie sonst 10.000 Realisierungen, die 60 s dauern"),
            ("Aufwand", "186 Zeilen", "in einer eigenen Datei"),
            ("Setzt voraus", '<a href="#aufteilen">Aufteilung</a>', "<code>sicr()</code> in Vorbereitung und Simulation getrennt"),
        ],
        methode="""<p>Je mehr Realisierungen man rechnet, desto näher kommt die Simulation einem festen Erwartungswert. Bei Schadenzahlungen, Renten, IBNR und
Quote kann man diesen Wert direkt angeben, denn jede Zahlung fließt dort einfach in eine Summe ein.</p>
<p>Beim XL geht das nicht. Ob Priorität und Limit erreicht werden, hängt vom ganzen Verlauf eines Schadens ab. Dort wird deshalb weiter
simuliert.</p>""",
        warum="""<p>Aus einem Pool wird jede Zeile mit derselben Wahrscheinlichkeit gezogen. Statt eine Zeile zu ziehen, nimmt man also gleich den Mittelwert der
Zahlungen. Außerdem merkt man sich für jeden Schaden, mit welcher Wahrscheinlichkeit er im nächsten Jahr in welcher Reserveklasse steht,
und geht so Jahr für Jahr bis zum Ende des Tails. Bei Renten zählt jede Zahlung mit der Wahrscheinlichkeit, dass die Person noch lebt. Ein
IBNR-Schaden ist einfach der Durchschnitt seines Pools.</p>
<p>Verteilungen und Quantile bekommt man auf diesem Weg nicht. Dafür bleibt die Simulation nötig.</p>""",
        hinweis="""<p>Voraussetzung ist die <a href="#aufteilen">Aufteilung von sicr()</a>, denn die Rechnung greift auf dieselben vorbereiteten Daten zu wie die
Simulation. Auch wer weiter simuliert, hat etwas davon, nämlich eine unabhängige Probe: Mit großem <code>n</code> muss sich die Simulation dem
ausgerechneten Wert nähern.</p>""",
        heute="""<p>Der Ausschnitt zeigt den Einstieg, die einzelnen Schritte folgen in derselben Datei.</p>""",
        heute_code=[("R/exact.R", 1, 23)],
    ),
    dict(
        id="cores", schritt="simulieren", patch=False,
        titel="Mehrere Kerne gleichzeitig rechnen lassen",
        ort="<code>sicr(cores = 4)</code> in aktuar3",
        kurz="Die Realisierungen hängen nicht voneinander ab. Deshalb können mehrere Prozessorkerne gleichzeitig daran arbeiten.",
        bedeutung="Spart bei großem <code>n</code> viel Wartezeit. Die Zufallszahlen sind dann allerdings andere als auf einem Kern.",
        werte=[
            ("Ergebnisse", "andere Zufallszahlen", "gleiches Verfahren, gleicher Erwartungswert"),
            ("Laufzeit", "60 s → 18 s", "10.000 Realisierungen mit aktuar3, ein Kern gegen vier"),
            ("Aufwand", "232 Zeilen", "in einer eigenen Datei"),
            ("Setzt voraus", '<a href="#aufteilen">Aufteilung</a>', "<code>sicr()</code> in Vorbereitung und Simulation getrennt"),
        ],
        methode="""<p><code>sicr()</code> rechnet eine Realisierung nach der anderen und zählt sie zusammen. Keine davon braucht das Ergebnis der vorigen, nur die
Zufallszahlen werden fortlaufend gezogen.</p>""",
        warum="""<p>Bei gleichem <code>seed</code> soll immer dasselbe herauskommen. aktuar3 teilt die Realisierungen deshalb in feste Blöcke auf, und jeder Block
bekommt seine eigenen Zufallszahlen, die sich aus <code>seed</code> ergeben. Dann ist es egal, ob zwei oder vier Kerne die Blöcke abarbeiten.</p>
<p>Die meiste Arbeit steckt nicht im Rechnen, sondern im Drumherum: Jeder Prozess braucht eigenen Speicher, und schon das Starten kostet Zeit. Bei
kleinem <code>n</code> lohnt sich das nicht.</p>""",
        hinweis="""<p>Voraussetzung ist die <a href="#aufteilen">Aufteilung von sicr()</a>. Auf welche Weise die Kerne angesprochen werden, ist zweitrangig. Wichtig
ist, dass die Blöcke fest eingeteilt sind und nicht von der Zahl der Kerne abhängen.</p>""",
        heute="""<p>Hier sieht man, wie die Realisierungen aufgeteilt werden und jeder Block seine Zufallszahlen bekommt.</p>""",
        heute_code=[("R/parallel.R", 26, 42)],
    ),
]
