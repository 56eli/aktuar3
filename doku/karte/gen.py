#!/usr/bin/env python3
"""Build the aktuar3 function map page from measured data.

Inputs (this directory): fns.tsv (extract.R over the three versions), touch.json (functions each merged PR added,
changed or removed), prtitles.json, prnotes.json (German notes per PR; optional).
Output: site/index.html, one self-contained page.
"""
import csv, json, html, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
VERS = ["v111", "pr15", "now"]
VLABEL = {"v111": "sicr 1.1.1", "pr15": "aktuar3 nach PR #15", "now": "aktuar3 aktuell"}
PHASE = {"pr15": range(1, 16), "now": range(16, 1000)}

AREA = [  # lane, files (current file decides the lane)
    ("Hauptlauf sicr()", ["sicr.R"]),
    ("Großschäden & Rückversicherung", ["reinsurance.R", "special_claims.R", "aggregate_large_claims_results.R"]),
    ("Kleinschäden", ["small_claims.R", "small_claims_future_annuities.R"]),
    ("IBNR", ["ibnr.R"]),
    ("Renten", ["annuity_functions.R"]),
    ("Daten & Prüfungen", ["data_functions.R", "data_checks.R", "data.R", "sampling_preparation.R", "generate_pools.R"]),
    ("Hilfsfunktionen", ["basic.R"]),
    ("Ausgabe & Grafiken", ["plots.R", "Excel_Output.R"]),
]
LANE_OF = {f: a for a, fs in AREA for f in fs}

# speed: README main table (sicr 1.1.1 / nach PR #15 / aktuell), seconds, as printed there
SPEED_N = [1, 10, 100, 1000, 10000]
SPEED = {"v111": [0.56, 1.9, 20, 173, 1710], "pr15": [0.29, 0.74, 5.0, 46, 467], "now": [0.22, 0.45, 1.9, 18, 174]}
SPEED_TXT = {"v111": ["0,56 s", "1,9 s", "20 s", "2:53 min", "28:30 min"],
             "pr15": ["0,29 s", "0,74 s", "5,0 s", "46 s", "7:47 min"],
             "now": ["0,22 s", "0,45 s", "1,9 s", "18 s", "2:54 min"]}

rows = list(csv.DictReader(open(P("fns.tsv")), delimiter="\t"))
F = {v: {} for v in VERS}
for r in rows:
    r["loc"], r["cc"] = int(r["loc"]), int(r["cc"])
    r["callset"] = set(r["calls"].split())
    F[r["ver"]][r["fn"]] = r
touch = json.load(open(P("touch.json")))
titles = json.load(open(P("prtitles.json")))
notes = json.load(open(P("prnotes.json"))) if os.path.exists(P("prnotes.json")) else {}


def prs_for(fn, ver):
    """PRs of the phase leading to `ver` that added or changed `fn`."""
    out = []
    for k, t in touch.items():
        n = int(k.lstrip("#"))
        if n in PHASE[ver] and (fn in t["neu"] or fn in t["geändert"]):
            out.append(n)
    return sorted(out)


def removed_by(fn, ver):
    for k, t in touch.items():
        n = int(k.lstrip("#"))
        if n in PHASE[ver] and fn in t["entfernt"]:
            return n
    return None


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


for v in VERS:
    for fn, r in F[v].items():
        nodes[nid(v, fn)] = dict(id=nid(v, fn), ver=v, fn=fn, file=r["file"], loc=r["loc"], cc=r["cc"])


def kind_of(prs):
    arts = [notes.get(str(p), {}).get("art") for p in prs]
    if "fehler" in arts:
        return "fehler"
    arts = [a for a in arts if a]
    return collections.Counter(arts).most_common(1)[0][0] if arts else "tempo"


def origin(fn, v, seen=()):
    """Function in the previous version that a new function `fn` of version `v` came from: via its callers."""
    prev = VERS[VERS.index(v) - 1]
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


for a, b in zip(VERS, VERS[1:]):
    for fn in F[b]:
        prs = prs_for(fn, b)
        if fn in F[a]:
            same = F[a][fn]["md5"] == F[b][fn]["md5"]
            edges.append((nid(a, fn), nid(b, fn), "gleich" if same else kind_of(prs), prs))
        else:
            o = origin(fn, b)
            if o:
                edges.append((nid(a, o), nid(b, fn), "neu", prs))
            nodes[nid(b, fn)]["neu"] = True
    for fn in F[a]:
        if fn not in F[b]:
            pr = removed_by(fn, b)
            tgt = strip_variant(fn)
            if tgt != fn and tgt in F[b]:
                edges.append((nid(a, fn), nid(b, tgt), "zusammen", [pr] if pr else []))
            elif fn.endswith(("_reference", "_fast")) and "." + strip_variant(fn).lstrip(".") in F[b]:
                edges.append((nid(a, fn), nid(b, "." + strip_variant(fn).lstrip(".")), "zusammen", [pr] if pr else []))
            else:
                nodes[nid(a, fn)]["weg"] = pr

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
    first = min(VERS.index(nodes[i]["ver"]) for i in c)
    roots = sorted((i for i in c if VERS.index(nodes[i]["ver"]) == first), key=lambda i: -nodes[i]["loc"])
    return LANE_OF.get(nodes[roots[0]]["file"], "Hilfsfunktionen")


def unchanged(c):
    vs = {nodes[i]["ver"] for i in c}
    return len(c) == 3 and vs == set(VERS) and all(e[2] == "gleich" for e in edges if e[0] in c)


lanes = collections.OrderedDict((a, {"comps": [], "same": []}) for a, _ in AREA)
for c in comps:
    ln = lane_of_comp(c)
    if unchanged(c):
        lanes[ln]["same"].append(nodes[c[0]]["fn"])
    else:
        lanes[ln]["comps"].append(c)

# ---- layout + render, one collapsible block per lane ---------------------------------------------------------
COLX = {"v111": 12, "pr15": 420, "now": 828}
NW, NH, GAP, COMP_GAP = 280, 32, 8, 18
W = COLX["now"] + NW + 16
E = html.escape
COL = {"gleich": "#b8b8b8", "tempo": "#1f9d6b", "umbau": "#3367d6", "neu": "#3367d6", "fehler": "#e08a00",
       "aufraeumen": "#8a63d2", "zusammen": "#8a63d2"}
KLABEL = {"gleich": "unverändert", "tempo": "schneller gemacht", "umbau": "umgebaut", "neu": "neu abgespalten",
          "fehler": "Fehler behoben", "aufraeumen": "aufgeräumt", "zusammen": "zusammengeführt"}


def cc_col(cc):
    return "#2a9d5c" if cc < 10 else "#c9a400" if cc < 20 else "#e07b00" if cc < 50 else "#d0342c"


def short(name, n=29):
    return name if len(name) <= n else name[: n - 1] + "…"


blocks, pos = [], {}
for li, (ln, L) in enumerate(lanes.items()):
    if not L["comps"] and not L["same"]:
        continue
    y = 12
    L["comps"].sort(key=lambda c: (-len(c), min(nodes[i]["fn"] for i in c)))
    for c in L["comps"]:
        base, nxt = y, {v: y for v in VERS}
        parents = collections.defaultdict(list)
        for s, d, _, _ in edges:
            if s in c and d in c:
                parents[d].append(s)
        for v in VERS:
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
        svg.append(f'<g class="{cls}" data-id="{E(i)}"><title>{E(n["fn"])}()</title>'
                   f'<rect class="box" x="{x}" y="{yy}" width="{NW}" height="{NH}" rx="6"/>'
                   f'<rect class="locbar" x="{x+6}" y="{yy+NH-4}" width="{min(NW-12, 4 + n["loc"] * 0.42):.0f}" height="3" rx="1.5"/>'
                   f'<circle cx="{x+13}" cy="{yy+NH/2-1}" r="4.5" fill="{cc_col(n["cc"])}"/>'
                   f'<text class="fn" x="{x+24}" y="{yy+NH/2+3}">{E(short(n["fn"]))}()</text>'
                   f'<text class="meta{" gone" if "weg" in n else ""}" x="{x+NW-8}" y="{yy+NH/2+3}" text-anchor="end">{meta}</text></g>')
    if L["same"]:
        names = sorted(L["same"]); tip = E(", ".join(n + "()" for n in names))
        word = "Funktion" if len(names) == 1 else "Funktionen"
        for v in VERS:
            svg.append(f'<g class="same" data-tip="{tip}"><rect x="{COLX[v]}" y="{same_y}" width="{NW}" height="24" rx="12"/>'
                       f'<text x="{COLX[v]+14}" y="{same_y+16}">{len(names)} {word} unverändert</text></g>')
    svg.append("</svg>")
    # one-line summary for the closed state
    ch = sum(1 for s, d, k, _ in edges if d in ids and k not in ("gleich", "neu", "zusammen"))
    neu = sum(1 for i in ids if nodes[i].get("neu") and nodes[i]["ver"] != "v111")
    weg = sum(1 for i in ids if "weg" in nodes[i])
    hot = max((nodes[i] for i in sorted(ids) if nodes[i]["ver"] == "now"), key=lambda n: (n["cc"], n["fn"]), default=None)
    chips = [f'<span class="c ch">{ch} Änderungen</span>'] + ([f'<span class="c nw">{neu} neu</span>'] if neu else [])
    if weg:
        chips.append(f'<span class="c wg">{weg} entfernt</span>')
    if L["same"]:
        chips.append(f'<span class="c sm">{len(L["same"])} unverändert</span>')
    blocks.append(f'<details class="lanebox"{" open" if li == 0 else ""}><summary><b>{E(ln)}</b>{"".join(chips)}'
                  f'</summary><div class="lanescroll">{"".join(svg)}</div></details>')

# per-node detail data
detail = {}
for i, n in nodes.items():
    inc = [(s, k, prs) for s, d, k, prs in edges if d == i]
    items = []
    for s, k, prs in inc:
        for p in prs:
            nt = notes.get(str(p), {})
            items.append(dict(pr=p, art=nt.get("art", ""), titel=nt.get("titel") or titles.get(str(p), {}).get("t", ""),
                              warum=nt.get("warum", ""), gewinn=nt.get("gewinn", ""),
                              fn=(nt.get("fn") or {}).get(n["fn"], "")))
    detail[i] = dict(fn=n["fn"], ver=VLABEL[n["ver"]], file=n["file"], loc=n["loc"], cc=n["cc"],
                     von=[dict(fn=nodes[s]["fn"], k=KLABEL[k]) for s, k, _ in inc], prs=items,
                     weg=n.get("weg", "") if "weg" in n else None)

# version stats
stat = {}
for v in VERS:
    fs = F[v].values()
    stat[v] = dict(fns=len(F[v]), code=sum(r["loc"] for r in fs), cc=sum(r["cc"] for r in fs),
                   big=sum(1 for r in fs if r["cc"] > 20))
FILE_LINES = {"v111": 8682, "pr15": 10962, "now": 9659}  # wc -l R/*.R, measured 2026-12-21

bugs = []
for k in sorted(notes, key=int):
    for b in notes[k].get("fehler111", []):
        bugs.append((int(k), b))

# speed chart: log-scale bars
sp = []
CW, CH = 560, 230
lo, hi = 0.1, 3000
import math
def ly(s):
    return CH - 30 - (math.log10(s) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * (CH - 50)
VC = {"v111": "#c8c8c8", "pr15": "#7fb3e6", "now": "#1f9d6b"}
sp.append(f'<svg width="{CW}" height="{CH}" class="speed">')
for t, lab in [(1, "1 s"), (10, "10 s"), (60, "1 min"), (600, "10 min")]:
    sp.append(f'<line x1="44" x2="{CW-10}" y1="{ly(t):.0f}" y2="{ly(t):.0f}" class="grid"/>'
              f'<text x="40" y="{ly(t)+4:.0f}" text-anchor="end" class="ax">{lab}</text>')
gw = (CW - 60) / len(SPEED_N)
for j, n in enumerate(SPEED_N):
    gx = 54 + j * gw
    for q, v in enumerate(VERS):
        bx = gx + q * (gw - 18) / 3
        bt = ly(SPEED[v][j])
        sp.append(f'<rect x="{bx:.0f}" y="{bt:.0f}" width="{(gw-18)/3-3:.0f}" height="{CH-30-bt:.0f}" fill="{VC[v]}" rx="2">'
                  f'<title>{VLABEL[v]}, n = {n:,}: {SPEED_TXT[v][j]}</title></rect>'.replace(",", "."))
    f_ = SPEED["v111"][j] / SPEED["now"][j]
    sp.append(f'<text x="{gx+(gw-18)/2:.0f}" y="{CH-12}" text-anchor="middle" class="ax">n = {n:,}</text>'.replace(",", "."))
    sp.append(f'<text x="{gx+(gw-18)/2:.0f}" y="{ly(SPEED["v111"][j])-8:.0f}" text-anchor="middle" class="fac">{f_:.0f}×</text>'
              .replace(".", ","))
sp.append("</svg>")

tpl = open(P("page.html")).read()
out = (tpl.replace("%%MAP%%", "\n".join(blocks))
       .replace("%%SPEED%%", "\n".join(sp))
       .replace("%%DETAIL%%", json.dumps(detail, ensure_ascii=False))
       .replace("%%STAT%%", json.dumps(dict(stat=stat, lines=FILE_LINES, speed=SPEED_TXT), ensure_ascii=False))
       .replace("%%BUGS%%", "\n".join(f'<li>{E(b)} <a href="https://github.com/56eli/aktuar3/pull/{p}">#{p}</a></li>'
                                       for p, b in bugs))
       .replace("%%NBUGS%%", str(len(bugs)))
       .replace("%%LEGEND%%", "".join(f'<span><i style="background:{COL[k]}"></i>{KLABEL[k]}</span>'
                                      for k in ["gleich", "tempo", "neu", "fehler", "zusammen"])))
import sys
dest = sys.argv[1] if len(sys.argv) > 1 else P("site/index.html")
os.makedirs(os.path.dirname(dest), exist_ok=True)
open(dest, "w").write(out)
print("nodes", len(pos), "edges", len(edges), "height", H, "bugs", len(bugs),
      "collapsed", sum(len(L["same"]) for L in lanes.values()))
