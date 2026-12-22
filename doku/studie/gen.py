#!/usr/bin/env python3
"""Baut die Lernseite: sicr 1.1.1 im Vergleich, ein Baustein je Änderung.

Eingaben: bausteine.py (Texte), aenderungen/<id>.patch (die Änderung allein, gegen sicr 1.1.1),
pruefen/<id>.R (zum Nachrechnen), seite.html (Vorlage).
Der gezeigte Code kommt aus dem 1.1.1-Commit in diesem Repository und dem Patch, nichts davon ist abgetippt.
Aufruf: python3 doku/studie/gen.py docs/studie/index.html
"""
import difflib, html, json, os, re, subprocess, sys, tempfile
from bausteine import BAUSTEINE, SCHRITTE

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


def baustein(b):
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
<div class="wahl" role="group" aria-label="Entscheidung zu {E(b["titel"])}"><span>Entscheidung</span>
<button type="button" data-w="ja" aria-pressed="false">Übernehmen</button><button type="button" data-w="spaeter" aria-pressed="false">Später</button>
<button type="button" data-w="nein" aria-pressed="false">Nicht übernehmen</button></div>
<label class="notiz">Notiz<textarea rows="2"></textarea></label></article>'''


def main(ziel):
    ids = [b["id"] for b in BAUSTEINE]
    weg = "".join(f'<li><b>{n}</b>' + ("".join(f'<a href="#{b["id"]}">{b["titel"]}</a>' for b in BAUSTEINE if b["schritt"] == k)
                  or '<span>folgt</span>') + '</li>' for k, n in SCHRITTE)
    if {b["schritt"] for b in BAUSTEINE} - {k for k, _ in SCHRITTE}:
        sys.exit("Baustein ohne gültigen Schritt")
    rang = sorted(BAUSTEINE, key=lambda b: b["rang"])
    bed = "".join(f'<li><a href="#{b["id"]}">{b["titel"]}</a><span>{b["bedeutung"]}</span></li>' for b in rang)
    out = open(os.path.join(HERE, "seite.html")).read()
    for k, v in {"%%WEG%%": weg, "%%BEDEUTUNG%%": bed, "%%BAUSTEINE%%": "\n".join(map(baustein, BAUSTEINE)),
                 "%%IDS%%": json.dumps(ids)}.items():
        out = out.replace(k, v)
    if "%%" in out.split("<script>")[0]:
        sys.exit("Platzhalter übrig")
    os.makedirs(os.path.dirname(ziel) or ".", exist_ok=True)
    open(ziel, "w").write(out)
    print(len(ids), "Bausteine,", len(out), "Zeichen")


main(sys.argv[1] if len(sys.argv) > 1 else "docs/studie/index.html")
