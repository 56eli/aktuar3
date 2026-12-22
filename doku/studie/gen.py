#!/usr/bin/env python3
"""Baut die Lernseite: sicr 1.1.1 im Vergleich, ein Baustein je Änderung.

Eingaben: bausteine.py (Texte), funktionen.py (Notizen zur Funktionsübersicht), aenderungen/<id>.patch (die Änderung allein, gegen sicr 1.1.1),
pruefen/<id>.R (zum Nachrechnen), seite.html (Vorlage).
Der gezeigte Code kommt aus dem 1.1.1-Commit in diesem Repository und dem Patch, nichts davon ist abgetippt.
Aufruf: python3 doku/studie/gen.py docs/studie/index.html
"""
import difflib, html, json, os, re, subprocess, sys, tempfile
from bausteine import ALLE, BAUSTEINE, SCHRITTE
from funktionen import ERSATZ, NOTIZ

HERE = os.path.dirname(os.path.abspath(__file__))
V111 = "84014856a61ba36bab255d11fbbf1dcc43a441ee"
HEUTE = "223d937f320337a5d47bc39f639ddd6d4fc1392b"  # Stand von aktuar3, aus dem die Ausschnitte unter "heute" kommen
GH = "https://github.com/56eli/aktuar3"
E = html.escape


def git(*a):
    return subprocess.run(["git", "-C", HERE, *a], check=True, capture_output=True, text=True).stdout


def versions(bid):
    """{Datei: (Zeilen in 1.1.1, Zeilen mit der Änderung)}; bricht ab, wenn der Patch nicht passt."""
    patch = os.path.join(HERE, "aenderungen", bid + ".patch")
    files = re.findall(r"^\+\+\+ b/(\S+)", open(patch).read(), re.M)
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for f in files:
            os.makedirs(os.path.dirname(f"{d}/{f}"), exist_ok=True)
            open(f"{d}/{f}", "w").write(git("show", f"{V111}:{f}"))
        subprocess.run(["patch", "-s", "-F0", "-p1", "-d", d, "-i", patch], check=True)
        for f in files:
            out[f] = (git("show", f"{V111}:{f}").splitlines(), open(f"{d}/{f}").read().splitlines())
    return out


def line(no, text, cls):
    code = re.sub(r"(#.*)$", r'<i>\1</i>', E(text, quote=False)) if "#" in text else E(text, quote=False)
    return f'<div class="l {cls}"><b>{no}</b><span>{code or " "}</span></div>'


def snippet(datei, von, bis, vers):
    """Ausschnitt von..bis (Zeilen in 1.1.1) links, dieselbe Stelle mit der Änderung rechts."""
    old, new = vers[datei]
    links, rechts, n_neu = [], [], 0
    rand = min(len(l) - len(l.lstrip()) for l in old[von - 1:bis] if l.strip())
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(a0, a1):
                if von - 1 <= k < bis:
                    links.append(line(k + 1, old[k][rand:], ""))
                    rechts.append(line(b0 + k - a0 + 1, new[b0 + k - a0][rand:], ""))
        elif von - 1 <= a0 <= bis:
            links += [line(k + 1, old[k][rand:], "weg") for k in range(a0, a1)]
            rechts += [line(k + 1, new[k][rand:], "neu") for k in range(b0, b1)]
            n_neu += 1
            leer = '<div class="l leer"><b></b><span> </span></div>'
            while len(links) < len(rechts): links.append(leer)
            while len(rechts) < len(links): rechts.append(leer)
    if not n_neu:
        sys.exit(f"{datei}:{von}-{bis} zeigt keine Änderung")
    url = f"{GH}/blob/{V111}/{datei}#L{von}-L{bis}"
    return (f'<div class="paar"><div class="code"><div class="kopf">sicr 1.1.1 · <a href="{url}">{datei}, Zeile {von}–{bis}</a></div>'
            f'<div class="z">{"".join(links)}</div></div><div class="code"><div class="kopf">1.1.1 mit dieser Änderung</div>'
            f'<div class="z">{"".join(rechts)}</div></div></div>')


def heute(datei, von, bis):
    zeilen = git("show", f"{HEUTE}:{datei}").splitlines()[von - 1:bis]
    return (f'<div class="code"><div class="kopf">aktuar3 · <a href="{GH}/blob/{HEUTE}/{datei}#L{von}-L{bis}">{datei}, Zeile {von}–{bis}</a></div>'
            f'<div class="z">{"".join(line(von + k, t, "") for k, t in enumerate(zeilen))}</div></div>')


def funktionen(commit):
    """{Name: (Datei, erste Zeile, letzte Zeile, Quelltext ohne Kommentare und Leerraum)}, ohne ineinander liegende."""
    out = {}
    for f in git("ls-tree", "-r", "--name-only", "--full-tree", commit, "R/").split():
        if not f.endswith(".R"):
            continue
        z, i = git("show", f"{commit}:{f}").splitlines(), 0
        while i < len(z):
            m, j = re.match(r"([.\w]+) <- function", z[i]), i
            if m:
                if "{" in z[i] and z[i].count("{") == z[i].count("}"):
                    pass  # einzeilig
                else:
                    while j + 1 < len(z) and not z[j].startswith("}") and not re.match(r"#'|[.\w]+ <- function", z[j + 1]):
                        j += 1
                out[m[1]] = (f, i + 1, j + 1, "".join(re.sub(r"#.*|\s+", "", x) for x in z[i:j + 1]))
            i = j + 1
    return out


def uebersicht():
    """Alle Funktionen von 1.1.1 nach Dateien, daneben, was heute daraus geworden ist."""
    alt, neu = funktionen(V111), funktionen(HEUTE)
    link = lambda c, f, n: f'<a href="{GH}/blob/{c}/{f[0]}#L{f[1]}-L{f[2]}"><code>{n}</code></a>'
    seite = {}  # Funktion -> Bausteine auf dieser Seite, die sie ändern
    for b in BAUSTEINE:
        if b.get("patch", True):
            for datei, (z, _) in versions(b["id"]).items():
                for von in re.findall(r"^@@ -(\d+),(\d+)", patch_teil(b["id"], datei), re.M):
                    mitte = int(von[0]) + 3
                    for n, f in alt.items():
                        if f[0] == datei and f[1] <= mitte <= f[2]:
                            seite.setdefault(n, {})[b["id"]] = b["titel"]
    zeilen, datei, gleich = [], None, 0
    for n, f in alt.items():
        if f[0] != datei:
            datei = f[0]
            zeilen.append(f'<tr class="datei"><th colspan="2">{datei}</th></tr>')
        ziel = ERSATZ.get(n, n)
        if n in neu and neu[n][3] == f[3]:
            gleich += 1
            rechts = "unverändert"
        elif n not in NOTIZ:
            sys.exit(f"funktionen.py: Notiz für {n} fehlt")
        else:
            rechts = link(HEUTE, neu[ziel], ziel) + " " + E(NOTIZ[n], quote=False)
        rechts += "".join(f'<br><a href="#{i}">{t}</a>' for i, t in seite.get(n, {}).items())
        zeilen.append(f"<tr><td>{link(V111, f, n)}</td><td>{rechts}</td></tr>")
    if set(NOTIZ) - set(alt) or any(n in neu and neu[n][3] == alt[n][3] for n in NOTIZ):
        sys.exit("funktionen.py: Notiz für eine unbekannte oder unveränderte Funktion")
    return (f"<p>Links alle {len(alt)} Funktionen von sicr 1.1.1, rechts, was in aktuar3 daraus geworden ist. {gleich} sind bis auf "
            "Kommentare unverändert. Blaue Zeilen darunter führen zu den Abschnitten dieser Seite.</p>"
            '<table class="karte"><tr><th>sicr 1.1.1</th><th>aktuar3 heute</th></tr>' + "".join(zeilen) + "</table>")


def patch_teil(bid, datei):
    """Der Teil des Patches, der eine Datei betrifft."""
    p = open(os.path.join(HERE, "aenderungen", bid + ".patch")).read()
    return next(t for t in p.split("diff --git ") if t.startswith(f"a/{datei} "))


def idee(b):
    """Größere Neuerung ohne Patch für 1.1.1."""
    werte = "".join(f'<div><dt>{k}</dt><dd><b>{w}</b>{t}</dd></div>' for k, w, t in b["werte"])
    return f'''<article class="b" id="{b["id"]}" data-id="{b["id"]}" data-titel="{E(b["titel"])}">
<p class="ort">{b["ort"]}</p><h2>{b["titel"]}</h2><p class="kurz">{b["kurz"]}</p>
<dl class="werte">{werte}</dl>
<h3>Worum es geht</h3>{b["methode"]}
<h3>Was dahinter steckt</h3>{b["warum"]}
<h3>Empfehlung: {b["urteil"]}</h3>{b["empfehlung"]}
<details><summary>So steht es heute in aktuar3</summary>{b["heute"]}{"".join(heute(*h) for h in b["heute_code"])}</details>
{wahl(b)}</article>'''


def wahl(b):
    return f'''<div class="wahl" role="group" aria-label="Entscheidung zu {E(b["titel"])}"><span>Entscheidung</span>
<button type="button" data-w="ja" aria-pressed="false">Übernehmen</button><button type="button" data-w="spaeter" aria-pressed="false">Später</button>
<button type="button" data-w="nein" aria-pressed="false">Nicht übernehmen</button></div>
<label class="notiz">Notiz<textarea rows="2"></textarea></label>'''


def baustein(b):
    if not b.get("patch", True):
        return idee(b)
    vers = versions(b["id"])
    teile = "".join((f'<p class="stelle">{s[3]}</p>' if len(s) > 3 else "") + snippet(s[0], s[1], s[2], vers) for s in b["stellen"])
    patch = open(os.path.join(HERE, "aenderungen", b["id"] + ".patch")).read()
    werte = "".join(f'<div><dt>{k}</dt><dd><b>{w}</b>{t}</dd></div>' for k, w, t in b["werte"])
    return f'''<article class="b" id="{b["id"]}" data-id="{b["id"]}" data-titel="{E(b["titel"])}">
<p class="ort">{b["ort"]}</p><h2>{b["titel"]}</h2><p class="kurz">{b["kurz"]}</p>
<dl class="werte">{werte}</dl>
<h3>Was diese Stelle tut</h3>{b["methode"]}
<h3>Der Code</h3>{teile}
<h3>Was anders ist und warum</h3>{b["warum"]}
<h3>Empfehlung: {b["urteil"]}</h3>{b["empfehlung"]}
<details><summary>Selbst nachprüfen</summary>{b["pruefen_text"]}<pre class="r">{E(open(os.path.join(HERE, "pruefen", b["id"] + ".R")).read())}</pre></details>
<details><summary>So steht es heute in aktuar3</summary>{b["heute"]}{"".join(heute(*h) for h in b["heute_code"])}</details>
<details><summary>Änderung als Patch für 1.1.1</summary><p>Im Quellordner von sicr 1.1.1 mit <code>git apply {b["id"]}.patch</code>
anwenden, <a download="{b["id"]}.patch" href="data:text/plain;charset=utf-8,{E(__import__("urllib.parse").parse.quote(patch))}">Datei herunterladen</a>.</p><pre>{E(patch)}</pre></details>
{wahl(b)}</article>'''


def main(ziel):
    ids = [b["id"] for b in BAUSTEINE]
    weg = "".join(f'<li><b>{n}</b><div>' + ("".join(f'<a href="#{b["id"]}">{b["titel"]}</a>' for b in BAUSTEINE if b["schritt"] == k)
                  or '<span>keine Änderung auf dieser Seite</span>') + '</div></li>' for k, n in SCHRITTE)
    if {b["schritt"] for b in BAUSTEINE} - {k for k, _ in SCHRITTE}:
        sys.exit("Baustein ohne gültigen Schritt")
    rang = sorted(BAUSTEINE, key=lambda b: b["rang"])
    bed = "".join(f'<li><a href="#{b["id"]}">{b["titel"]}</a><span>{b["bedeutung"]}</span></li>' for b in rang)
    out = open(os.path.join(HERE, "seite.html")).read()
    for k, v in {"%%WEG%%": weg, "%%BEDEUTUNG%%": bed, "%%BAUSTEINE%%": "\n".join(map(baustein, BAUSTEINE)),
                 "%%IDS%%": json.dumps(ids), "%%ALLE%%": ALLE, "%%KARTE%%": uebersicht()}.items():
        out = out.replace(k, v)
    if re.search(r"%%[A-Z]+%%|@[A-Z0-9]+@", out):
        sys.exit("Platzhalter übrig")
    os.makedirs(os.path.dirname(ziel) or ".", exist_ok=True)
    open(ziel, "w").write(out)
    print(len(ids), "Bausteine,", len(out), "Zeichen")


main(sys.argv[1] if len(sys.argv) > 1 else "docs/studie/index.html")
