#!/usr/bin/env python3
"""Build the aktuar3 function map pages and the version landing page from measured data.

Inputs (this directory): fns.tsv (extract.R over sicr 1.1.1 and the aktuar3 releases), touch.json (functions each
merged PR added, changed or removed), prtitles.json, prnotes.json (German notes per PR; optional), page.html and
landing.html (templates).
Aufruf: python3 doku/karte/gen.py 3007|3008|landing [ziel]
"""
import csv, json, html, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
RELEASES = {
    "3007": {"ver": "v3007", "label": "aktuar3 1.1.1.3007", "release": "1.1.1.3007",
             "date": "22.12.2026", "pr": 81, "run": "51034497098", "run_date": "22.12.2026",
             "short": "Schnellere Simulation, mehrere Kerne, exakter Modus."},
    "3008": {"ver": "v3008", "label": "aktuar3 1.1.1.3008", "release": "1.1.1.3008",
             "date": "29.12.2026", "pr": 84, "run": "52421023782", "run_date": "29.12.2026",
             "short": "Wie 1.1.1.3007, dazu gleiche Ergebnisse und derselbe Seed für jede Kernzahl."},
}
if len(sys.argv) < 2 or (sys.argv[1] not in RELEASES and sys.argv[1] != "landing"):
    sys.exit("Aufruf: python3 doku/karte/gen.py 3007|3008|landing [ziel]")
if sys.argv[1] == "landing":
    cards = "".join(
        f'<article class="rel"><h2>aktuar3 {r["release"]}</h2>'
        f'<p class="date">{r["date"]}</p><p class="short">{r["short"]}</p>'
        f'<p class="links"><a class="go" href="{rel}/">Funktionskarte</a>'
        f'<a class="go" href="{rel}/studie/">Lernseite</a></p></article>'
        for rel, r in reversed(list(RELEASES.items())))
    out = open(os.path.join(HERE, "landing.html")).read().replace("%%RELEASES%%", cards)
    dest = sys.argv[2] if len(sys.argv) > 2 else os.path.join("docs", "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w").write(out)
    print("landing", dest)
    sys.exit(0)
REL = sys.argv[1]
R = RELEASES[REL]
TARGET = R["ver"]
PR_MAX = R["pr"]
VERS = ["v111", "v3007", "v3008"]
COMPARE = ["v111", TARGET]
VLABEL = {"v111": "sicr 1.1.1",
          "v3007": "aktuar3 1.1.1.3007",
          "v3008": "aktuar3 1.1.1.3008"}
# commits whose R/ was extracted into fns.tsv; source links point at these exact lines
SHA = {"v111": "84014856a61ba36bab255d11fbbf1dcc43a441ee",
       "v3007": "84450c2f55bf03737ba935036eaf15c75ff90bc4",
       "v3008": "0733c37a4ebba88f77e48d5031be6225955c92b6"}
# sicr 1.1.1 links to its own repository; that commit has the same R/ as SHA["v111"]
SRC = {"v111": "https://github.com/dskowasch/sicr/blob/c0ad2ade80dad83b1d6faec1bd4e34bd20233c92",
       "v3007": f"https://github.com/56eli/aktuar3/blob/{SHA['v3007']}",
       "v3008": f"https://github.com/56eli/aktuar3/blob/{SHA['v3008']}"}

AREA = [  # lane, files (current file decides the lane)
    ("Hauptlauf sicr()", ["sicr.R"]),
    ("Großschäden & Rückversicherung", ["reinsurance.R", "special_claims.R", "aggregate_large_claims_results.R"]),
    ("Kleinschäden", ["small_claims.R", "small_claims_future_annuities.R"]),
    ("IBNR", ["ibnr.R"]),
    ("Renten", ["annuity_functions.R"]),
    ("Daten & Prüfungen", ["data_functions.R", "data_checks.R", "data.R", "sampling_preparation.R", "generate_pools.R"]),
    ("Hilfsfunktionen", ["basic.R"]),
    ("Ausgabe & Grafiken", ["plots.R", "sicr_series.R", "Excel_Output.R"]),
    ("Neu: mehrere Kerne", ["parallel.R", "safeguards.R"]),
    ("Neu: exakter Modus", ["exact.R"]),
]
NEW_FEATURE = {"parallel.R", "safeguards.R", "exact.R"}  # no counterpart in 1.1.1, so no line to an older function
LANE_OF = {f: a for a, fs in AREA for f in fs}

# runtime at n = 10,000 for the version cards: README main table, as printed there
SPEED_TXT = {"v111": ["0,56 s", "1,9 s", "20 s", "2:53 min", "28:30 min"],
             "v3007": ["0,13 s", "0,19 s", "0,92 s", "7,2 s", "1:11 min"],
             "v3008": ["0,13 s", "0,19 s", "0,92 s", "7,2 s", "1:11 min"]}

rows = list(csv.DictReader(open(P("fns.tsv")), delimiter="\t"))
F = {v: {} for v in VERS}
for r in rows:
    r["loc"], r["cc"] = int(r["loc"]), int(r["cc"])
    r["callset"] = set(r["calls"].split())
    F[r["ver"]][r["fn"]] = r
touch = json.load(open(P("touch.json")))
titles = json.load(open(P("prtitles.json")))
notes = json.load(open(P("prnotes.json"))) if os.path.exists(P("prnotes.json")) else {}


def prs_for(fn):
    """PRs that added or changed `fn`."""
    out = []
    for k, t in touch.items():
        n = int(k.lstrip("#"))
        if n > PR_MAX:
            continue
        if fn in t["neu"] or fn in t["geändert"]:
            out.append(n)
    return sorted(out)


def removed_by(fn):
    for k, t in touch.items():
        n = int(k.lstrip("#"))
        if n <= PR_MAX and fn in t["entfernt"]:
            return n
    return None


def bugs_in(fn, prs):
    """1.1.1 bugs fixed in `fn` by one of `prs`."""
    return [dict(pr=p, text=b["text"]) for p in prs for b in notes.get(str(p), {}).get("fehler111", []) if fn in b["fn"]]


def strip_variant(fn):
    for suf in ("_reference", "_fast"):
        if fn.endswith(suf):
            return fn[: -len(suf)]
    return fn


# ---- nodes and edges ---------------------------------------------------------------------------------------
nodes = {}  # id -> dict
edges = []  # (src, dst, kind, prs)


def nid(v, fn):
    return v + ":" + fn


for v in COMPARE:
    for fn, r in F[v].items():
        nodes[nid(v, fn)] = dict(id=nid(v, fn), ver=v, fn=fn, file=r["file"], loc=r["loc"], cc=r["cc"],
                                 src=f'{SRC[v]}/R/{r["file"]}#L{r["l0"]}-L{r["l1"]}')


def kind_of(prs):
    arts = [notes.get(str(p), {}).get("art") for p in prs]
    # orange is for functions with a listed 1.1.1 bug, so "fehler" counts only if nothing else happened
    arts = [a for a in arts if a and a != "fehler"] or [a for a in arts if a]
    return collections.Counter(arts).most_common(1)[0][0] if arts else "tempo"


def origin(fn, v, seen=()):
    """Function in the previous version that a new function `fn` of version `v` came from: via its callers."""
    prev = COMPARE[COMPARE.index(v) - 1]
    base = strip_variant(fn)
    if base != fn and base in F[prev]:
        return base
    for name in ("." + fn.lstrip("."), fn.lstrip(".")):  # .annuity_age_shift <- .annuity_age_shift_fast etc.
        for cand in F[prev]:
            if cand not in F[v] and strip_variant(cand) == name:
                return cand
    callers = sorted(c for c, r in F[v].items() if fn in r["callset"] and c != fn and c not in seen)
    for c in callers:
        if c in F[prev]:
            return c
    for c in callers:
        o = origin(c, v, seen + (fn,))
        if o:
            return o
    return None


for a, b in zip(COMPARE, COMPARE[1:]):
    for fn in F[b]:
        prs = prs_for(fn)
        nodes[nid(b, fn)]["bugs"] = bugs_in(fn, prs)
        if fn in F[a]:
            same = F[a][fn]["md5"] == F[b][fn]["md5"]
            edges.append((nid(a, fn), nid(b, fn), "gleich" if same else "fehler" if bugs_in(fn, prs) else kind_of(prs), prs))
        else:
            o = None if F[b][fn]["file"] in NEW_FEATURE else origin(fn, b)
            if o:
                edges.append((nid(a, o), nid(b, fn), "neu", prs))
            nodes[nid(b, fn)]["neu"] = True
    for fn in F[a]:
        if fn not in F[b]:
            pr = removed_by(fn)
            tgt = strip_variant(fn)
            if tgt != fn and tgt in F[b]:
                edges.append((nid(a, fn), nid(b, tgt), "zusammen", [pr] if pr else []))
            elif fn.endswith(("_reference", "_fast")) and "." + strip_variant(fn).lstrip(".") in F[b]:
                edges.append((nid(a, fn), nid(b, "." + strip_variant(fn).lstrip(".")), "zusammen", [pr] if pr else []))
            else:
                nodes[nid(a, fn)]["weg"] = pr
            # a bug fixed before the function was removed is marked on the original
            nodes[nid(a, fn)]["bugs"] = bugs_in(fn, prs_for(fn))

# ---- components, lanes, collapse -------------------------------------------------------------------------------
adj = collections.defaultdict(set)
for s, d, k, _ in edges:
    adj[s].add(d); adj[d].add(s)
comp_of, comps = {}, []
for n in nodes:
    if n in comp_of:
        continue
    stack, c = [n], []
    comp_of[n] = len(comps)
    while stack:
        x = stack.pop(); c.append(x)
        for y in sorted(adj[x]):
            if y not in comp_of:
                comp_of[y] = len(comps); stack.append(y)
    comps.append(sorted(c))


def lane_of_comp(c):
    """Area of the component's roots in the oldest version present; ties go to the larger code."""
    first = min(COMPARE.index(nodes[i]["ver"]) for i in c)
    roots = sorted((i for i in c if COMPARE.index(nodes[i]["ver"]) == first), key=lambda i: -nodes[i]["loc"])
    return LANE_OF.get(nodes[roots[0]]["file"], "Hilfsfunktionen")


def unchanged(c):
    vs = {nodes[i]["ver"] for i in c}
    return len(c) == len(COMPARE) and vs == set(COMPARE) and all(e[2] == "gleich" for e in edges if e[0] in c)


lanes = collections.OrderedDict((a, {"comps": [], "same": []}) for a, _ in AREA)
for c in comps:
    ln = lane_of_comp(c)
    if unchanged(c):
        lanes[ln]["same"].append(nodes[c[0]]["fn"])
    else:
        lanes[ln]["comps"].append(c)

# ---- layout + render, one collapsible block per lane ---------------------------------------------------------
COLX = {"v111": 12, TARGET: 560}
NW, NH, GAP, COMP_GAP = 380, 32, 8, 18
W = COLX[TARGET] + NW + 12
E = html.escape
COL = {"gleich": "#b8b8b8", "tempo": "#1f9d6b", "umbau": "#8a63d2", "neu": "#3367d6", "fehler": "#e08a00",
       "aufraeumen": "#8b6b4a", "zusammen": "#c93a82", "funktion": "#0e7f95"}
KLABEL = {"gleich": "unverändert", "tempo": "schneller gemacht", "umbau": "umgebaut", "neu": "neu abgespalten",
          "fehler": "Fehler behoben", "aufraeumen": "aufgeräumt", "zusammen": "zusammengeführt", "funktion": "erweitert"}


def cc_col(cc):
    return "#2a9d5c" if cc < 10 else "#c9a400" if cc < 20 else "#e07b00" if cc < 50 else "#d0342c"


def bug_word(n):
    return f"{n} Fehler aus 1.1.1 behoben"


def short(name, n=42):
    """name() for a box, cut in the middle to n characters, because long names differ at the end"""
    return name + "()" if len(name) + 2 <= n else name[: n - 11] + "…" + name[-10:]


def aria(n):
    return (f'{n["fn"]}(), {VLABEL[n["ver"]]}, {n["loc"]} Zeilen' + (", entfernt" if "weg" in n else "")
            + (", " + bug_word(len(n["bugs"])) if n.get("bugs") else ""))


def stack(L):
    """The lane as before -> after cards for screens too narrow for the drawing."""
    kind = {}
    for s, d, k, _ in edges:
        kind.setdefault(d, k)
    out = []
    for c in L["comps"]:
        out.append('<div class="chain">')
        for v in COMPARE:
            col = sorted((i for i in c if nodes[i]["ver"] == v), key=lambda i: pos[i][1])
            out.append(f'<div class="step"><div class="ver">{VLABEL[v]}</div>')
            for i in col:
                n = nodes[i]
                k = kind.get(i)
                gone = f'<span class="gone">✕ {"#%d" % n["weg"] if n["weg"] else ""}</span>' if "weg" in n else ""
                bug = f'<span class="bugn" title="{bug_word(len(n["bugs"]))}">{len(n["bugs"])}</span>' if n.get("bugs") else ""
                out.append(f'<button type="button" class="n" data-id="{E(i)}" aria-label="{E(aria(n))}" '
                           f'style="border-left-color:{COL[k] if k else COL["neu"] if n.get("neu") else "#d0d5dd"}">'
                           f'<i style="background:{cc_col(n["cc"])}"></i><code>{E(n["fn"])}()</code>'
                           f'{bug}{gone or "<small>%d Z.</small>" % n["loc"]}</button>')
            if not col:
                out.append('<div class="none">–</div>')
            out.append('</div>')
        out.append('</div>')
    if L["same"]:
        out.append('<div class="samelist">Unverändert: ' + ", ".join(
            f'<a href="#{E(f)}"><code>{E(f)}()</code></a>' for f in sorted(L["same"])) + '</div>')
    return '<div class="stack">' + "".join(out) + '</div>'


for v in COMPARE:  # two boxes of one version must not show the same name
    if len({short(fn) for fn in F[v]}) != len(F[v]):
        sys.exit(f"{v}: shortened names are not unique")

blocks, pos = [], {}
for li, (ln, L) in enumerate(lanes.items()):
    if not L["comps"] and not L["same"]:
        continue
    y = 12
    L["comps"].sort(key=lambda c: (-len(c), min(nodes[i]["fn"] for i in c)))
    for c in L["comps"]:
        base, nxt = y, {v: y for v in COMPARE}
        parents = collections.defaultdict(list)
        for s, d, _, _ in edges:
            if s in c and d in c:
                parents[d].append(s)
        for v in COMPARE:
            col = [i for i in c if nodes[i]["ver"] == v]
            def key(i):
                ps = [p for p in parents[i] if p in pos]
                py = min([pos[p][1] for p in ps] or [0])
                same = any(nodes[p]["fn"] == nodes[i]["fn"] for p in ps)
                return (py, not same, nodes[i]["fn"])
            col.sort(key=key)
            for i in col:
                py = min([pos[p][1] for p in parents[i] if p in pos] or [base])
                yy = max(nxt[v], py)
                pos[i] = (COLX[v], yy)
                nxt[v] = yy + NH + GAP
        y = max(nxt.values()) + COMP_GAP - GAP
    same_y = y + 2 if L["same"] else None
    H = y + (34 if L["same"] else 0) + 4
    svg = [f'<svg class="lanesvg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    ids = {i for c in L["comps"] for i in c}
    for s, d, k, prs in edges:
        if s in ids and d in ids:
            x1, y1 = pos[s][0] + NW, pos[s][1] + NH / 2
            x2, y2 = pos[d][0], pos[d][1] + NH / 2
            mx = (x1 + x2) / 2
            dash = ' stroke-dasharray="5 4"' if k == "gleich" else ""
            svg.append(f'<path class="e" data-s="{s}" data-d="{d}" d="M{x1} {y1} C{mx} {y1} {mx} {y2} {x2} {y2}" '
                       f'stroke="{COL[k]}" stroke-width="{2 if k == "gleich" else 3}"{dash}/>')
    for i in sorted(ids):
        x, yy = pos[i]; n = nodes[i]
        cls = "n" + (" neu" if n.get("neu") else "") + (" weg" if "weg" in n else "")
        meta = f'✕ #{n["weg"]}' if n.get("weg") else ("✕" if "weg" in n else f'{n["loc"]} Z.')
        svg.append(f'<g class="{cls}" data-id="{E(i)}" tabindex="0" role="button" aria-label="{E(aria(n))}"><title>{E(n["fn"])}()</title>'
                   f'<rect class="box" x="{x}" y="{yy}" width="{NW}" height="{NH}" rx="6"/>'
                   f'<rect class="locbar" x="{x+6}" y="{yy+NH-4}" width="{min(NW-12, 4 + n["loc"] * 0.42):.0f}" height="3" rx="1.5"/>'
                   f'<circle cx="{x+13}" cy="{yy+NH/2-1}" r="4.5" fill="{cc_col(n["cc"])}"/>'
                   f'<text class="fn" x="{x+24}" y="{yy+NH/2+3}">{E(short(n["fn"]))}</text>'
                   f'<text class="meta{" gone" if "weg" in n else ""}" x="{x+NW-8}" y="{yy+NH/2+3}" text-anchor="end">{meta}</text>'
                   + (f'<g class="bug"><title>{bug_word(len(n["bugs"]))}</title><circle cx="{x+NW-4}" cy="{yy+1}" r="8"/>'
                      f'<text x="{x+NW-4}" y="{yy+5}" text-anchor="middle">{len(n["bugs"])}</text></g>' if n.get("bugs") else "") + '</g>')
    if L["same"]:
        names = sorted(L["same"]); tip = E(", ".join(n + "()" for n in names))
        word = "Funktion" if len(names) == 1 else "Funktionen"
        for v in COMPARE:
            svg.append(f'<g class="same" data-tip="{tip}"><rect x="{COLX[v]}" y="{same_y}" width="{NW}" height="24" rx="12"/>'
                       f'<text x="{COLX[v]+14}" y="{same_y+16}">{len(names)} {word} unverändert</text></g>')
    svg.append("</svg>")
    # one-line summary for the closed state
    ch = sum(1 for s, d, k, _ in edges if d in ids and k not in ("gleich", "neu", "zusammen"))
    neu = sum(1 for i in ids if nodes[i].get("neu") and nodes[i]["ver"] != "v111")
    weg = sum(1 for i in ids if "weg" in nodes[i])
    hot = max((nodes[i] for i in sorted(ids) if nodes[i]["ver"] == TARGET), key=lambda n: (n["cc"], n["fn"]), default=None)
    chips = ([f'<span class="c ch">{ch} {"Änderung" if ch == 1 else "Änderungen"}</span>'] if ch else []) + ([f'<span class="c nw">{neu} neu</span>'] if neu else [])
    if weg:
        chips.append(f'<span class="c wg">{weg} entfernt</span>')
    if L["same"]:
        chips.append(f'<span class="c sm">{len(L["same"])} unverändert</span>')
    blocks.append(f'<details class="lanebox" data-lane="{li}"{" open" if li == 0 else ""}><summary><b>{E(ln)}</b>{"".join(chips)}'
                  f'</summary><div class="lanescroll">{"".join(svg)}</div>{stack(L)}</details>')

# per-node detail data
LANE_IDX = {f: li for li, L in enumerate(lanes.values()) for f in L["same"]}
detail = {}
for i, n in nodes.items():
    inc = [(s, k, prs) for s, d, k, prs in edges if d == i]
    items = []
    for s, k, prs in inc or ([(None, "neu", prs_for(n["fn"]))] if n.get("neu") else []):
        for p in prs:
            nt = notes.get(str(p), {})
            items.append(dict(pr=p, art=nt.get("art", ""), titel=nt.get("titel") or titles.get(str(p), {}).get("t", ""),
                              warum=nt.get("warum", ""), gewinn=nt.get("gewinn", ""),
                              fn=(nt.get("fn") or {}).get(n["fn"], "")))
    detail[i] = dict(fn=n["fn"], ver=VLABEL[n["ver"]], v=n["ver"], src=n["src"], file=n["file"], loc=n["loc"], cc=n["cc"],
                     von=[dict(fn=nodes[s]["fn"], k=KLABEL[k]) for s, k, _ in inc], prs=items,
                     bugs=n.get("bugs", []), **({"lane": LANE_IDX[n["fn"]]} if n["fn"] in LANE_IDX else {}),
                     weg=n.get("weg", "") if "weg" in n else None)

# version stats
stat = {}
for v in COMPARE:
    fs = F[v].values()
    stat[v] = dict(fns=len(F[v]), code=sum(r["loc"] for r in fs), cc=sum(r["cc"] for r in fs),
                   big=sum(1 for r in fs if r["cc"] > 20))
FILE_LINES = {"v111": 8682, "v3007": 10065, "v3008": 10086}  # wc -l R/*.R

bugs = [(int(k), b) for k in sorted(notes, key=int) if int(k) <= PR_MAX for b in notes[k].get("fehler111", [])]
for p, b in bugs:  # every listed bug must have its marker on the map
    for f in b["fn"]:
        if not any(x["text"] == b["text"] for v in COMPARE if f in F[v] for x in nodes[nid(v, f)].get("bugs", [])):
            sys.exit(f"#{p}: no map marker for {f}(): {b['text']}")

big = max(F[TARGET].values(), key=lambda r: (r["cc"], r["fn"]))
o, c = stat["v111"], stat[TARGET]
price = (f'<b>Preis der Geschwindigkeit und der neuen Funktionen:</b> Der Code ist länger und verschachtelter als im Original. Komplexität {o["cc"]} → '
         f'{c["cc"]}, Codezeilen +{100 * (c["code"] / o["code"] - 1):.0f} %. Allein '
         f'<a href="#{E(big["fn"])}"><code>{E(big["fn"])}()</code></a> hat {big["cc"]} Punkte Komplexität auf {big["loc"]} Zeilen.')


def bug_list(changes_results):
    return "\n".join(f'<li>{E(b["text"])} <span class="where">'
                     + ", ".join(f'<a href="#{E(f)}"><code>{E(f)}()</code></a>' for f in b["fn"])
                     + f' · <a href="https://github.com/56eli/aktuar3/pull/{p}">#{p}</a></span></li>'
                     for p, b in bugs if bool(b.get("ergebnis")) == changes_results)


PAGE = {
    "3007": {
        "heading": "sicr 1.1.1 und aktuar3 1.1.1.3007",
        "lead": "Links das Original, rechts der Stand von aktuar3 1.1.1.3007 mit schnellerer Simulation, mehreren Kernen und exaktem Modus. Wer sicr 1.1.1 selbst pflegt, findet auf der <a href=\"studie/\">Lernseite</a> zu 21 Änderungen je eine Anleitung mit Code und Begründung.",
        "new": """<section><h2>Neu in aktuar3</h2>
<p class="lead">Beides ist voreingestellt aus; ohne die Argumente rechnet <code>sicr()</code> wie bisher.</p>
<div class="rules">
<div class="rule"><b>Mehrere Kerne: <code>cores = 4</code></b>10.000 Simulationen in 41 s statt 2:18 min auf einer Cloud-VM mit 4 Kernen. Lohnt sich ab einigen hundert Simulationen.<br><small><a href="https://github.com/56eli/aktuar3#mit-mehreren-kernen">README</a> · <a href="https://github.com/56eli/aktuar3/pull/44">#44</a></small></div>
<div class="rule"><b>Exakter Modus: <code>exact = TRUE</code></b>Brutto und Quotenanteil werden ausgerechnet, nur der XL-Anteil wird simuliert. Das Netto braucht im Beispieldatensatz rund 17-mal weniger Simulationen für die gleiche Genauigkeit.<br><small><a href="https://github.com/56eli/aktuar3#crashkurs-exakter-modus">Crashkurs</a> · <a href="https://github.com/56eli/aktuar3/pull/69">#69</a></small></div>
</div></section>""",
        "proof": """<section class="proof"><h2>Stimmen die Ergebnisse noch?</h2>
<p class="lead">Vergleich von sicr 1.1.1 mit aktuar3 1.1.1.3007 am 22.12.2026: 40 Portfolios mit je zwei Seeds (davon 2 absichtlich ungültig), dazu der ganze Ablauf der Vignette samt Diagrammen und Excel-Export und weitere Eingabevarianten.</p>
<div class="rules">
<div class="rule"><b>0 Abweichungen</b>über der Toleranz von 1e-4 in 209 Vergleichen (80 Portfolioläufe, 129 Schritte und Varianten).</div>
<div class="rule"><b>1,7e-10</b>größte relative Abweichung im Ergebnis.</div>
<div class="rule"><b>Exakt gleich</b>sind aufbereitete Daten, Pools, Schadenliste, Historie und Zufallszahlenstrom.</div>
<div class="rule"><b>4 von 80</b>Portfolioläufen waren absichtlich ungültig; beide Versionen lehnen sie mit derselben Meldung ab.</div>
</div>
<p class="price"><a href="https://github.com/56eli/aktuar3/tree/main/benchmarks/differential">Portfolios und Skripte</a> · <a href="https://github.com/56eli/aktuar3/actions/runs/51034497098">Lauf vom 22.12.2026</a></p></section>""",
        "rules": """<section><h2>Regeln der Entwicklung</h2>
<div class="rules">
<div class="rule" style="border-left-color:#8a63d2"><b>Gleich bis auf Rundung</b>Werte dürfen sich um höchstens 1e-4 relativ verschieben und müssen mit großem n konvergieren; gemessen: 1,7e-10.<br><small>README; Eigentümer 20.12.2026</small></div>
<div class="rule" style="border-left-color:#1f9d6b"><b>Große n zuerst</b>Gewinne bei 100 bis 10.000 Simulationen wiegen schwerer als kleine Verluste bei 1 bis 10.<br><small>Eigentümer 20.12.2026</small></div>
<div class="rule" style="border-left-color:#e08a00"><b>Fehler werden behoben</b>Ein Fehler aus 1.1.1 wird korrigiert, nicht nachgebaut.<br><small>Eigentümer 20.12.2026</small></div>
</div></section>""",
    },
    "3008": {
        "heading": "sicr 1.1.1 und aktuar3 1.1.1.3008",
        "lead": "Links das Original, rechts der Stand von aktuar3 1.1.1.3008 mit schnellerer Simulation, mehreren Kernen mit gleichem Ergebnis und exaktem Modus. Wer sicr 1.1.1 selbst pflegt, findet auf der <a href=\"studie/\">Lernseite</a> zu 21 Änderungen je eine Anleitung mit Code und Begründung.",
        "new": """<section><h2>Neu in aktuar3</h2>
<p class="lead">Mehrere Kerne und der exakte Modus sind voreingestellt aus. Mit <code>n = 1</code> rechnet <code>sicr()</code> wie bisher; mit <code>n &gt; 1</code> weicht das Ergebnis seit 1.1.1.3008 gewollt von sicr 1.1.1 ab.</p>
<div class="rules">
<div class="rule"><b>Mehrere Kerne: <code>cores = 4</code></b>Ergebnis und <code>.Random.seed</code> sind für jede Kernzahl identisch. Jede Realisation setzt ihren eigenen Seed (<code>seed - 1 + Realisation</code>), die Blocksummen werden in fester Reihenfolge addiert. 10.000 Simulationen in 41 s statt 2:18 min auf einer Cloud-VM mit 4 Kernen.<br><small><a href="https://github.com/56eli/aktuar3#mit-mehreren-kernen">README</a> · <a href="https://github.com/56eli/aktuar3/pull/44">#44</a> · <a href="https://github.com/56eli/aktuar3/pull/84">#84</a> · <a href="https://github.com/56eli/aktuar3/issues/85">Issue #85</a></small></div>
<div class="rule"><b>Exakter Modus: <code>exact = TRUE</code></b>Brutto und Quotenanteil werden ausgerechnet, nur der XL-Anteil wird simuliert. Das Netto braucht im Beispieldatensatz rund 17-mal weniger Simulationen für die gleiche Genauigkeit.<br><small><a href="https://github.com/56eli/aktuar3#crashkurs-exakter-modus">Crashkurs</a> · <a href="https://github.com/56eli/aktuar3/pull/69">#69</a></small></div>
<div class="rule"><b>Seed: eine ganze Zahl</b><code>seed</code> muss eine ganze Zahl im gültigen Bereich sein, damit <code>seed - 1 + n</code> nicht überläuft. Mit <code>n = 1</code> bleiben Ergebnis und <code>.Random.seed</code> wie in sicr 1.1.1.<br><small><a href="https://github.com/56eli/aktuar3/pull/84">#84</a> · <a href="https://github.com/56eli/aktuar3/issues/85">Issue #85</a></small></div>
</div></section>""",
        "proof": """<section class="proof"><h2>Stimmen die Ergebnisse noch?</h2>
<p class="lead">Vergleich von sicr 1.1.1 mit aktuar3 1.1.1.3008 am 29.12.2026 bei <code>n = 1</code>: 40 Portfolios mit je zwei Seeds (davon 2 absichtlich ungültig), dazu der ganze Ablauf der Vignette samt Diagrammen und Excel-Export und weitere Eingabevarianten. Mit <code>n &gt; 1</code> setzt <code>sicr()</code> seit 1.1.1.3008 je Realisation einen eigenen Seed und weicht deshalb gewollt von 1.1.1 ab.</p>
<div class="rules">
<div class="rule"><b>0 Abweichungen</b>über der Toleranz von 1e-4 in 209 Vergleichen (80 Portfolioläufe, 129 Schritte und Varianten).</div>
<div class="rule"><b>9,01e-11</b>größte relative Abweichung im Ergebnis (Portfolios 5,53e-11).</div>
<div class="rule"><b>Exakt gleich</b>sind aufbereitete Daten, Pools, Schadenliste, Historie und bei <code>n = 1</code> auch der Zufallszahlenstrom.</div>
<div class="rule"><b>4 von 80</b>Portfolioläufen waren absichtlich ungültig; beide Versionen lehnen sie mit derselben Meldung ab.</div>
</div>
<p class="price"><a href="https://github.com/56eli/aktuar3/tree/main/benchmarks/differential">Portfolios und Skripte</a> · <a href="https://github.com/56eli/aktuar3/actions/runs/52421023782">Lauf vom 29.12.2026</a></p></section>""",
        "rules": """<section><h2>Regeln der Entwicklung</h2>
<div class="rules">
<div class="rule" style="border-left-color:#8a63d2"><b>Gleich bis auf Rundung</b>Werte dürfen sich um höchstens 1e-4 relativ verschieben und müssen mit großem n konvergieren; gemessen: 9,01e-11 bei n = 1.<br><small>README; Eigentümer 20.12.2026</small></div>
<div class="rule" style="border-left-color:#1f9d6b"><b>Große n zuerst</b>Gewinne bei 100 bis 10.000 Simulationen wiegen schwerer als kleine Verluste bei 1 bis 10.<br><small>Eigentümer 20.12.2026</small></div>
<div class="rule" style="border-left-color:#e08a00"><b>Fehler werden behoben</b>Ein Fehler aus 1.1.1 wird korrigiert, nicht nachgebaut.<br><small>Eigentümer 20.12.2026</small></div>
</div></section>""",
    },
}
pg = PAGE[REL]
vl = {"v111": ["sicr 1.1.1", "Original, Commit c0ad2ad"],
      TARGET: [VLABEL[TARGET], f"Release {R['release']}, {R['date']}"]}
sv = {"v111": "sicr 1.1.1", TARGET: R["release"]}
tpl = open(P("page.html")).read()
out = (tpl.replace("%%MAP%%", "\n".join(blocks))
       .replace("%%DETAIL%%", json.dumps(detail, ensure_ascii=False))
       .replace("%%STAT%%", json.dumps(dict(stat=stat, lines=FILE_LINES, speed=SPEED_TXT), ensure_ascii=False))
       .replace("%%BUGS_ERG%%", bug_list(True)).replace("%%BUGS%%", bug_list(False))
       .replace("%%PRICE%%", price)
       .replace("%%HEADING%%", pg["heading"]).replace("%%LEAD%%", pg["lead"])
       .replace("%%NEW%%", pg["new"]).replace("%%PROOF%%", pg["proof"]).replace("%%RULES%%", pg["rules"])
       .replace("%%TARGET_HEAD%%", VLABEL[TARGET])
       .replace("%%VL%%", json.dumps(vl, ensure_ascii=False))
       .replace("%%SV%%", json.dumps(sv, ensure_ascii=False))
       .replace("%%NEWEST%%", json.dumps([TARGET, "v111"]))
       .replace("%%TARGET%%", json.dumps(TARGET))
       .replace("%%TARGET_LABEL%%", VLABEL[TARGET])
       .replace("%%LEGEND%%", "".join(f'<span><i style="background:{COL[k]}"></i>{KLABEL[k]}</span>'
                                      for k in ["gleich", "tempo", "umbau", "neu", "zusammen", "aufraeumen", "fehler", "funktion"]
                                      if any(e[2] == k for e in edges))))
dest = sys.argv[2] if len(sys.argv) > 2 else os.path.join("docs", REL, "index.html")
os.makedirs(os.path.dirname(dest), exist_ok=True)
open(dest, "w").write(out)
print("nodes", len(pos), "edges", len(edges), "height", H, "bugs", len(bugs),
      "collapsed", sum(len(L["same"]) for L in lanes.values()))
